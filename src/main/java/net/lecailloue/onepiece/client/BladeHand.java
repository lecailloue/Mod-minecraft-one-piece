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
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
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
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Mr. 1 : quand il frappe a mains nues, sa main devient une lame, puis redevient une main. */
public final class BladeHand {
    /** La lame reste un peu apres le dernier coup. */
    private static final int KEEP = 24;
    /** Par joueur : {ticks restants, ticks depuis la transformation}. */
    private static final Map<Integer, int[]> ACTIVE = new HashMap<>();

    private static final float P = 1 / 16F;
    /** La manchette d'acier qui remplace la main, dans le repere du bras (y vers la main). */
    private static final Mesh CUFF = cuff();
    /** La lame part du poignet, pointe legerement recourbee vers l'avant (-z). */
    private static final Mesh BLADE = Mesh.blade(new Vector3f[]{v(0, -P, 0), v(0, 5 * P, -0.1F * P), v(0, 10 * P, -0.7F * P),
            v(0, 13 * P, -1.5F * P), v(0, 16.5F * P, -2.8F * P)}, new float[]{1.9F * P, 2.2F * P, 2F * P, 1.5F * P, 0},
            v(1, 0, 0), 1.3F * P);
    private static final Mesh SHINE = Mesh.blade(new Vector3f[]{v(0, 0, -1.8F * P), v(0, 5 * P, -2.2F * P),
            v(0, 10 * P, -2.65F * P), v(0, 16.4F * P, -2.8F * P)}, new float[]{0, 0.22F * P, 0.22F * P, 0},
            v(1, 0, 0), 1.45F * P);

    private static Mesh cuff() {
        // {hauteur, demi-largeur}
        float[][] profile = {{4.6F, 0}, {4.6F, 2.2F}, {5.4F, 2.45F}, {6.2F, 2.2F}, {9.6F, 2.2F}, {10.6F, 1.5F}, {11.4F, 0}};
        Vector3f[][] rings = new Vector3f[profile.length][8];
        for (int i = 0; i < profile.length; i++) {
            float h = profile[i][1] * P;
            // un carre aux coins coupes, comme le bras
            float[][] corners = {{1, 0.6F}, {0.6F, 1}, {-0.6F, 1}, {-1, 0.6F}, {-1, -0.6F}, {-0.6F, -1}, {0.6F, -1}, {1, -0.6F}};
            for (int k = 0; k < 8; k++) rings[i][k] = v(corners[k][0] * h, profile[i][0] * P, -corners[k][1] * h);
        }
        return Mesh.loft(rings, true, 4, 3);
    }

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

    /** La manchette puis la lame qui sort, le repere etant celui du bras. */
    private static void draw(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean slim,
                             int[] state, float partialTick) {
        float grow = Mth.clamp((state[1] + partialTick) / 3F, 0.15F, 1);
        // elle rentre dans la main a la fin
        grow = Math.min(grow, Mth.clamp((state[0] - partialTick) / 4F, 0, 1));
        pose.pushPose();
        pose.translate((right ? -1 : 1) * (slim ? 0.5F : 1) * P, 0, 0);
        Shapes.solid(CUFF, pose, buffers, Shapes.STEEL, light);
        pose.translate(0, 10 * P, 0);
        pose.scale(1, grow, 1);
        Shapes.solid(BLADE, pose, buffers, Shapes.STEEL, light);
        Shapes.shine(SHINE, pose, buffers, 0xF0F4FCFF);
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
            boolean right = player.getMainArm() == HumanoidArm.RIGHT;
            var arm = right ? getParentModel().rightArm : getParentModel().leftArm;
            if (!arm.visible) return;
            pose.pushPose();
            arm.translateAndRotate(pose);
            draw(pose, buffers, light, right, player.getSkin().model() == PlayerSkin.Model.SLIM, state, partialTick);
            pose.popPose();
        }
    }

    /**
     * Vue a la premiere personne : le bras est redessine comme le jeu le fait, avec la lame au bout.
     *
     * @return true si la main a ete dessinee ici
     */
    static boolean firstPerson(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        AbstractClientPlayer player = mc.player;
        int[] state = ACTIVE.get(player.getId());
        if (state == null || player.isInvisible()) return false;
        if (!(mc.getEntityRenderDispatcher().getRenderer(player) instanceof PlayerRenderer renderer)) return false;
        boolean right = player.getMainArm() == HumanoidArm.RIGHT;
        float side = right ? 1 : -1;
        float swing = event.getSwingProgress();
        float root = Mth.sqrt(swing);
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        // les memes mouvements que la main nue du jeu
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
        MultiBufferSource buffers = event.getMultiBufferSource();
        if (right) renderer.renderRightHand(pose, buffers, event.getPackedLight(), player);
        else renderer.renderLeftHand(pose, buffers, event.getPackedLight(), player);
        var arm = right ? renderer.getModel().rightArm : renderer.getModel().leftArm;
        arm.translateAndRotate(pose);
        draw(pose, buffers, event.getPackedLight(), right, player.getSkin().model() == PlayerSkin.Model.SLIM, state,
                event.getPartialTick());
        pose.popPose();
        return true;
    }

    private BladeHand() {}
}
