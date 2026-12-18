package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SnowSoldier;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Le soldat de neige. Il sort du sol en grandissant. */
public class SnowSoldierRenderer extends EntityRenderer<SnowSoldier> {
    private static final ResourceLocation TEXTURE = ResourceLocation.withDefaultNamespace("textures/block/snow.png");

    public SnowSoldierRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.6F;
    }

    @Override
    public void render(SnowSoldier soldier, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = soldier.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partialTick, soldier.yBodyRotO, soldier.yBodyRot)));
        if (soldier.hurtTime > 0) pose.mulPose(Axis.ZP.rotationDegrees(Mth.sin(age * 3) * soldier.hurtTime * 0.5F));
        float grow = Mth.clamp(age / 10F, 0.05F, 1);
        pose.scale(1, grow, 1);
        SnowModels.soldier(pose, buffers, light, soldier.walkAnimation.position(partialTick), soldier.walkAnimation.speed(partialTick),
                soldier.getAttackAnim(partialTick), age, soldier.gear());
        pose.popPose();
        super.render(soldier, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(SnowSoldier soldier) { return TEXTURE; }
}
