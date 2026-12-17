package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.ItoEntity;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Le bras tendu de Doflamingo : vers l'attache de son fil, ou devant lui quand il lance une technique. */
public final class ItoBody {

    /** La direction vers laquelle le bras droit pointe, ou null s'il reste au repos. */
    static Vec3 aim(AbstractClientPlayer player, float partialTick) {
        Vec3 aim = null;
        for (ItoEntity string : player.level().getEntitiesOfClass(ItoEntity.class, player.getBoundingBox().inflate(48),
                s -> s.ownerId() == player.getId())) {
            switch (string.kind()) {
                case SWING -> {
                    return string.anchor().subtract(player.getPosition(partialTick).add(0, 1.35, 0)).normalize();
                }
                case PARASITE -> aim = player.getViewVector(partialTick);
                case BULLET, CLAW, WHIP -> {
                    if (string.tickCount < 12) aim = player.getViewVector(partialTick);
                }
                default -> {}
            }
        }
        return aim;
    }

    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (player.isInvisible()) return;
            Vec3 aim = aim(player, partialTick);
            if (aim == null) return;
            float body = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
            float yaw = (float) (Mth.atan2(-aim.x, aim.z) * Mth.RAD_TO_DEG);
            float elevation = (float) Math.asin(Mth.clamp(aim.y, -1, 1));
            ModelPart arm = getParentModel().rightArm, sleeve = getParentModel().rightSleeve;
            float xRot = arm.xRot, yRot = arm.yRot, zRot = arm.zRot;
            boolean shown = arm.visible;
            // le bras du modele a ete cache : on le redessine tourne vers sa cible
            arm.setRotation(-Mth.HALF_PI - elevation, Mth.wrapDegrees(yaw - body) * Mth.DEG_TO_RAD, 0);
            arm.visible = sleeve.visible = true;
            sleeve.copyFrom(arm);
            VertexConsumer skin = buffers.getBuffer(RenderType.entityTranslucent(player.getSkin().texture()));
            arm.render(pose, skin, light, OverlayTexture.NO_OVERLAY);
            sleeve.render(pose, skin, light, OverlayTexture.NO_OVERLAY);
            arm.setRotation(xRot, yRot, zRot);
            sleeve.copyFrom(arm);
            arm.visible = sleeve.visible = shown;
        }
    }

    private ItoBody() {}
}
