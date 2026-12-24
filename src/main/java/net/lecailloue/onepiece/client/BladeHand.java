package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Powers;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

/** Mr. 1 : quand il frappe a mains nues, ses avant-bras deviennent des lames d'acier, puis redeviennent chair. */
public final class BladeHand {
    /** La lame reste un peu apres le dernier coup. */
    private static final int KEEP = 24;
    /** Par joueur : {ticks restants, ticks depuis la transformation}. */
    private static final Map<Integer, int[]> ACTIVE = new HashMap<>();

    private static final float P = 1 / 16F;
    /** Hauteur du bout de la main dans le repere du bras (y va de l'epaule vers la main). */
    private static final float HAND = 10;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ACTIVE.clear();
            return;
        }
        if (mc.isPaused()) return;
        ACTIVE.values().forEach(state -> {
            state[0]--;
            state[1]++;
        });
        for (AbstractClientPlayer player : mc.level.players()) {
            if (ClientState.fruit(player.getId()) != Fruit.SUPA || !player.getMainHandItem().isEmpty()) {
                ACTIVE.remove(player.getId());
                continue;
            }
            if (!player.swinging || Powers.disabled(player)) continue;
            int[] state = ACTIVE.get(player.getId());
            if (state == null) {
                ACTIVE.put(player.getId(), new int[]{KEEP, 0});
                mc.level.playLocalSound(player.getX(), player.getY() + 1, player.getZ(), SoundEvents.TRIDENT_HIT,
                        SoundSource.PLAYERS, 0.5F, 1.7F, false);
            } else {
                state[0] = KEEP;
            }
        }
        ACTIVE.values().removeIf(state -> state[0] <= 0);
    }

    /** L'acier gagne le bras depuis la main, le repere etant celui du bras. */
    private static void draw(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean slim,
                             int[] state, float partialTick) {
        float grow = Mth.clamp((state[1] + partialTick) / 4F, 0.15F, 1);
        // il redevient chair a la fin, de la meme facon
        grow = Math.min(grow, Mth.clamp((state[0] - partialTick) / 5F, 0, 1));
        pose.pushPose();
        pose.translate(0, HAND * P, 0);
        pose.scale(1, grow, 1);
        pose.translate(0, -HAND * P, 0);
        // le brassard et ses lames : un morceau de l'armure (modele blade_armor)
        new ZoanShot("blade_armor").on(pose, null, buffers, light, right ? "avant_bras_right" : "avant_bras_left");
        pose.popPose();
    }

    /** Vue a la troisieme personne : la lame suit le bras. */
    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            int[] state = ACTIVE.get(player.getId());
            if (state == null || player.isInvisible()) return;
            // les deux bras deviennent des lames
            for (boolean right : new boolean[]{true, false}) {
                var arm = right ? getParentModel().rightArm : getParentModel().leftArm;
                if (!arm.visible) continue;
                pose.pushPose();
                arm.translateAndRotate(pose);
                draw(pose, buffers, light, right, player.getSkin().model() == PlayerSkin.Model.SLIM, state, partialTick);
                pose.popPose();
            }
        }
    }

    /**
     * Vue a la premiere personne : le bras est redessine comme le jeu le fait, avec la lame au bout.
     *
     * @return true si la main a ete dessinee ici
     */
    static boolean firstPerson(RenderHandEvent event) {
        AbstractClientPlayer player = Minecraft.getInstance().player;
        int[] state = ACTIVE.get(player.getId());
        if (state == null || player.isInvisible()) return false;
        boolean right = player.getMainArm() == HumanoidArm.RIGHT;
        return bareHand(event, pose -> draw(pose, event.getMultiBufferSource(), event.getPackedLight(), right,
                player.getSkin().model() == PlayerSkin.Model.SLIM, state, event.getPartialTick()));
    }

    /** Dessine la main nue puis ce qui vient dessus, dans le repere du bras. */
    static boolean bareHand(RenderHandEvent event, Consumer<PoseStack> extra) {
        Minecraft mc = Minecraft.getInstance();
        AbstractClientPlayer player = mc.player;
        if (!(mc.getEntityRenderDispatcher().getRenderer(player) instanceof PlayerRenderer renderer)) return false;
        boolean right = player.getMainArm() == HumanoidArm.RIGHT;
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        reach(event, right);
        MultiBufferSource buffers = event.getMultiBufferSource();
        if (ClientState.has(player.getId(), ClientState.SKELETON)) SkeletonBody.arm(pose, buffers, event.getPackedLight(), right);
        else if (right) renderer.renderRightHand(pose, buffers, event.getPackedLight(), player);
        else renderer.renderLeftHand(pose, buffers, event.getPackedLight(), player);
        var arm = right ? renderer.getModel().rightArm : renderer.getModel().leftArm;
        arm.translateAndRotate(pose);
        extra.accept(pose);
        pose.popPose();
        return true;
    }

    /** Un autre bras a la place de celui du joueur, dans le meme repere : l'epaule a l'origine, la main vers +Y. */
    static void otherHand(RenderHandEvent event, Consumer<PoseStack> arm) {
        boolean right = Minecraft.getInstance().player.getMainArm() == HumanoidArm.RIGHT;
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        reach(event, right);
        pose.translate((right ? -5 : 5) / 16F, 2 / 16F, 0);
        pose.mulPose(Axis.ZP.rotation(right ? 0.1F : -0.1F));
        arm.accept(pose);
        pose.popPose();
    }

    /** Amene le repere la ou le jeu tient la main nue, avec les memes mouvements. */
    private static void reach(RenderHandEvent event, boolean right) {
        float side = right ? 1 : -1;
        float swing = event.getSwingProgress();
        float root = Mth.sqrt(swing);
        PoseStack pose = event.getPoseStack();
        pose.translate(side * (-0.3F * Mth.sin(root * Mth.PI) + 0.64000005F),
                0.4F * Mth.sin(root * Mth.TWO_PI) - 0.6F + event.getEquipProgress() * -0.6F,
                -0.4F * Mth.sin(swing * Mth.PI) - 0.71999997F);
        pose.mulPose(Axis.YP.rotationDegrees(side * 45));
        pose.mulPose(Axis.YP.rotationDegrees(side * Mth.sin(root * Mth.PI) * 70));
        pose.mulPose(Axis.ZP.rotationDegrees(side * Mth.sin(swing * swing * Mth.PI) * -20));
        pose.translate(side * -1, 3.6F, 3.5F);
        pose.mulPose(Axis.ZP.rotationDegrees(side * 120));
        pose.mulPose(Axis.XP.rotationDegrees(200));
        pose.mulPose(Axis.YP.rotationDegrees(side * -135));
        pose.translate(side * 5.6F, 0, 0);
    }

    private BladeHand() {}
}
