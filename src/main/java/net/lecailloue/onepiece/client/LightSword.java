package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Ama no Murakumo : l'epee de lumiere tenue a la main. */
final class LightSword extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final Mesh BLADE = Mesh.blade(new org.joml.Vector3f[]{v(0, 0.1F, 0), v(0, 0.35F, 0), v(0, 1.5F, 0), v(0, 1.95F, 0)},
            new float[]{0.06F, 0.1F, 0.085F, 0}, v(1, 0, 0), 0.05F);
    private static final Mesh GUARD = Mesh.blade(new org.joml.Vector3f[]{v(0, 0.14F, -0.28F), v(0, 0.14F, 0), v(0, 0.14F, 0.28F)},
            new float[]{0, 0.06F, 0}, v(1, 0, 0), 0.05F);
    private static final Mesh GRIP = Mesh.cone(v(0, -0.18F, 0), v(0, 0.14F, 0), 0.04F, 0.04F, 8, false);

    LightSword(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

    /** Dans le repere d'un bras (y vers le bas), la lame pointe vers l'avant. */
    static void draw(PoseStack pose, MultiBufferSource buffers, boolean right, float age, boolean firstPerson) {
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.56F, 0);
        if (firstPerson) {
            // dressee vers le milieu de l'ecran, et plus petite pour ne pas boucher la vue
            pose.mulPose(Axis.XP.rotationDegrees(-60));
            pose.mulPose(Axis.ZP.rotationDegrees(right ? 12 : -12));
            pose.scale(0.55F, 0.55F, 0.55F);
        } else {
            pose.mulPose(Axis.XP.rotationDegrees(-112));
        }
        for (Mesh part : new Mesh[]{BLADE, GUARD, GRIP}) Shapes.shine(part, pose, buffers, 0xFFFFFFF0);
        float breathe = 1 + 0.15F * Mth.sin(age * 0.9F);
        pose.pushPose();
        pose.scale(2.4F * breathe, 1.03F, 1.9F * breathe);
        Shapes.shine(BLADE, pose, buffers, 0x80FFE040);
        pose.scale(1.5F, 1.02F, 1.4F);
        Shapes.shine(BLADE, pose, buffers, 0x40FFC000);
        pose.popPose();
        pose.popPose();
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                       float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
        if (player.isInvisible() || !ClientState.has(player.getId(), ClientState.LIGHT_SWORD)) return;
        boolean right = player.getMainArm() == HumanoidArm.RIGHT;
        pose.pushPose();
        (right ? getParentModel().rightArm : getParentModel().leftArm).translateAndRotate(pose);
        draw(pose, buffers, right, age, false);
        pose.popPose();
    }
}
