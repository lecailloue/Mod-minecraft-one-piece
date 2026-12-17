package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.BiscuitSoldier;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Le soldat de biscuit. Il sort du sol en grandissant. */
public class BiscuitRenderer extends EntityRenderer<BiscuitSoldier> {
    public BiscuitRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.7F;
    }

    @Override
    public void render(BiscuitSoldier soldier, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = soldier.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partialTick, soldier.yBodyRotO, soldier.yBodyRot)));
        // touche, il tressaute
        if (soldier.hurtTime > 0) pose.mulPose(Axis.ZP.rotationDegrees(Mth.sin(age * 3) * soldier.hurtTime * 0.5F));
        float grow = Mth.clamp(age / 10F, 0.05F, 1);
        pose.scale(1, grow, 1);
        BisuModels.soldier(pose, buffers, light, soldier.walkAnimation.position(partialTick), soldier.walkAnimation.speed(partialTick),
                soldier.getAttackAnim(partialTick), age);
        pose.popPose();
        super.render(soldier, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(BiscuitSoldier soldier) { return BisuModels.BISCUIT; }
}
