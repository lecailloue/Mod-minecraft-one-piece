package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.GuraEntity;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;

/** La posture de Barbe Blanche : la boule de seisme autour du poing, les bras ecartes qui agrippent l'air. */
public final class GuraBody {
    private static final float P = 1 / 16F;

    /** Ce que le joueur est en train de faire : bras ecartes, lumiere au poing droit, au poing gauche. */
    record State(boolean spread, float right, float left) {
        boolean none() { return !spread && right <= 0 && left <= 0; }
    }

    static State of(AbstractClientPlayer player, float partialTick) {
        boolean spread = false;
        float right = 0, left = 0;
        for (GuraEntity quake : player.level().getEntitiesOfClass(GuraEntity.class, player.getBoundingBox().inflate(32),
                q -> q.ownerId() == player.getId())) {
            float age = quake.tickCount + partialTick;
            switch (quake.kind()) {
                case PUNCH -> right = Math.max(right, 1 - age / 8);
                case SHOCK, FISSURE -> right = Math.max(right, Mth.clamp((14 - age) / 5, 0, 1));
                case BUBBLE -> right = Math.max(right, Mth.clamp((8 - age) / 4, 0, 1));
                case QUAKE -> {
                    float glow = Mth.clamp((30 - age) / 8, 0, 1);
                    right = Math.max(right, glow);
                    left = Math.max(left, glow);
                }
                case TILT -> {
                    if (age >= GuraEntity.TILT_SLAM) break;
                    spread = true;
                    right = left = 1;
                }
            }
        }
        return new State(spread, right, left);
    }

    /** La boule de lumiere au bout d'un bras, le repere etant celui de l'epaule. */
    static void fist(PoseStack pose, MultiBufferSource buffers, boolean right, float strength, float age) {
        if (strength <= 0) return;
        pose.pushPose();
        pose.translate((right ? -1 : 1) * P, 9 * P, 0);
        GuraRenderer.orb(pose, buffers, (0.27F + 0.015F * Mth.sin(age * 2.3F)) * Math.min(1, strength), age);
        pose.popPose();
    }

    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (player.isInvisible()) return;
            State state = of(player, partialTick);
            if (state.none()) return;
            PlayerModel<AbstractClientPlayer> model = getParentModel();
            for (boolean right : new boolean[]{true, false}) {
                ModelPart arm = right ? model.rightArm : model.leftArm;
                ModelPart sleeve = right ? model.rightSleeve : model.leftSleeve;
                float strength = right ? state.right : state.left;
                pose.pushPose();
                if (state.spread) {
                    // le bras est dessine a l'horizontale (celui du modele a ete cache)
                    float xRot = arm.xRot, yRot = arm.yRot, zRot = arm.zRot;
                    boolean shown = arm.visible;
                    arm.setRotation(0, 0, (right ? 1 : -1) * Mth.HALF_PI);
                    arm.visible = sleeve.visible = true;
                    sleeve.copyFrom(arm);
                    VertexConsumer skin = buffers.getBuffer(RenderType.entityTranslucent(player.getSkin().texture()));
                    arm.render(pose, skin, light, OverlayTexture.NO_OVERLAY);
                    sleeve.render(pose, skin, light, OverlayTexture.NO_OVERLAY);
                    arm.translateAndRotate(pose);
                    fist(pose, buffers, right, strength, age);
                    arm.setRotation(xRot, yRot, zRot);
                    sleeve.copyFrom(arm);
                    arm.visible = sleeve.visible = shown;
                } else if (arm.visible) {
                    arm.translateAndRotate(pose);
                    fist(pose, buffers, right, strength, age);
                }
                pose.popPose();
            }
        }
    }

    private GuraBody() {}
}
