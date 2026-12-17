package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.OnePieceMod;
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
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Mr. 1 : quand il frappe a mains nues, ses avant-bras deviennent des lames d'acier, puis redeviennent chair. */
public final class BladeHand {
    /** La lame reste un peu apres le dernier coup. */
    private static final int KEEP = 24;
    /** Par joueur : {ticks restants, ticks depuis la transformation}. */
    private static final Map<Integer, int[]> ACTIVE = new HashMap<>();

    private static final float P = 1 / 16F;
    private static final ResourceLocation ARM = OnePieceMod.id("textures/entity/blade_arm.png");
    private static final ResourceLocation STEEL = OnePieceMod.id("textures/entity/blade_steel.png");
    /** Hauteurs dans le repere du bras (y va de l'epaule vers la main, qui finit a 10). */
    private static final float ELBOW = 2.6F, HAND = 10;
    /** Le tranchant qui depasse du cote exterieur : {hauteur, bord colle au bras, fil de la lame}. */
    private static final float[][] EDGE = {{3.4F, 0, 0}, {4.6F, -0.3F, 1.5F}, {6.2F, -0.3F, 2.2F}, {10.4F, -0.3F, 2.5F},
            {12, -1.6F, 1.9F}, {14.4F, 0.4F, 0.45F}};

    private static final Mesh[] SLEEVE = {sleeve(2), sleeve(1.5F)};
    private static final Mesh[] CAP = {cap(2), cap(1.5F)};
    private static final Mesh FIN = fin();
    private static final Mesh SHINE = shine();

    private static Vector3f[] section(float half, float y) {
        float x = half * P, z = 2.36F * P;
        return new Vector3f[]{v(-x, y, z), v(x, y, z), v(x, y, -z), v(-x, y, -z)};
    }

    /** L'acier qui enveloppe l'avant-bras et la main, un peu plus large que la manche du skin. */
    private static Mesh sleeve(float halfWidth) {
        float half = halfWidth + 0.36F;
        Vector3f[][] rings = {section(half, ELBOW * P), section(half, (HAND + 0.36F) * P)};
        return Mesh.loft(rings, true, 4, 1);
    }

    /** Le bout de la main. */
    private static Mesh cap(float halfWidth) {
        Vector3f middle = v(0, (HAND + 0.5F) * P, 0);
        Vector3f[][] rings = {section(halfWidth + 0.36F, (HAND + 0.36F) * P), {middle, middle, middle, middle}};
        return Mesh.loft(rings, true, 4, 1);
    }

    /** La lame, dont x = 0 est la face exterieure du bras et +x s'en eloigne. */
    private static Mesh fin() {
        Vector3f[][] rings = new Vector3f[EDGE.length][4];
        for (int i = 0; i < EDGE.length; i++) {
            float y = EDGE[i][0] * P, inner = EDGE[i][1] * P, outer = EDGE[i][2] * P;
            float middle = (inner + outer) / 2, thick = (i == 0 ? 0 : 0.5F) * P;
            rings[i] = new Vector3f[]{v(inner, y, 0), v(middle, y, thick), v(outer, y, 0), v(middle, y, -thick)};
        }
        return Mesh.loft(rings, true, 2, 1);
    }

    /** Le reflet blanc le long du fil. */
    private static Mesh shine() {
        Vector3f[] path = new Vector3f[EDGE.length];
        float[] width = new float[EDGE.length];
        for (int i = 0; i < EDGE.length; i++) {
            path[i] = v(EDGE[i][2] * P, EDGE[i][0] * P, 0);
            width[i] = i == 0 || i == EDGE.length - 1 ? 0 : 0.2F * P;
        }
        return Mesh.blade(path, width, v(0, 0, 1), 0.65F * P);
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

    /** L'acier gagne le bras depuis la main, le repere etant celui du bras. */
    private static void draw(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean slim,
                             int[] state, float partialTick) {
        float grow = Mth.clamp((state[1] + partialTick) / 4F, 0.15F, 1);
        // il redevient chair a la fin, de la meme facon
        grow = Math.min(grow, Mth.clamp((state[0] - partialTick) / 5F, 0, 1));
        float outward = right ? -1 : 1;
        int size = slim ? 1 : 0;
        pose.pushPose();
        pose.translate(outward * (slim ? 0.5F : 1) * P, HAND * P, 0);
        pose.scale(1, grow, 1);
        pose.translate(0, -HAND * P, 0);
        Shapes.solid(SLEEVE[size], pose, buffers, ARM, light);
        Shapes.solid(CAP[size], pose, buffers, STEEL, light);
        pose.translate(outward * ((slim ? 1.5F : 2) + 0.36F) * P, 0, 0);
        pose.scale(outward, 1, 1);
        Shapes.solid(FIN, pose, buffers, STEEL, light);
        Shapes.shine(SHINE, pose, buffers, 0xF0F6FDFF);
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
        if (ClientState.has(player.getId(), ClientState.SKELETON)) SkeletonBody.arm(pose, buffers, event.getPackedLight(), right);
        else if (right) renderer.renderRightHand(pose, buffers, event.getPackedLight(), player);
        else renderer.renderLeftHand(pose, buffers, event.getPackedLight(), player);
        var arm = right ? renderer.getModel().rightArm : renderer.getModel().leftArm;
        arm.translateAndRotate(pose);
        extra.accept(pose);
        pose.popPose();
        return true;
    }

    private BladeHand() {}
}
