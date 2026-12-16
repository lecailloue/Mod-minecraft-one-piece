package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.PartEntity;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

public class PartRenderer extends EntityRenderer<PartEntity> {
    public PartRenderer(EntityRendererProvider.Context context) {
        super(context);
        Limbs.bake(context);
    }

    @Override
    public void render(PartEntity part, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float yRot = Mth.rotLerp(partialTick, part.yRotO, part.getYRot());
        float xRot = Mth.rotLerp(partialTick, part.xRotO, part.getXRot());
        float age = part.tickCount + partialTick;
        pose.pushPose();
        pose.translate(0, 0.3, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        switch (part.kind()) {
            case SENBEI -> {
                // disque tournoyant
                pose.mulPose(Axis.YP.rotationDegrees(age * 55));
                pose.mulPose(Axis.XP.rotationDegrees(90));
            }
            case FESTIVAL -> pose.mulPose(Axis.XP.rotationDegrees(xRot));
            // le poing en avant
            default -> pose.mulPose(Axis.XP.rotationDegrees(xRot - 90));
        }
        Limbs.draw(part.limb(), Limbs.skin(part.level().getEntity(part.ownerId())), pose, buffers, light);
        pose.popPose();
        super.render(part, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(PartEntity part) {
        return part.level().getEntity(part.ownerId()) instanceof AbstractClientPlayer player
                ? player.getSkin().texture() : Limbs.skin(null).texture();
    }
}
