package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.world.entity.HumanoidArm;

/** Ama no Murakumo : l'epee de lumiere tenue a la main. */
final class LightSword extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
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
        // la lame du modele monte vers +Y
        new ZoanShot("light_sword").play("pulse", age, 1).draw(pose, 1, buffers, net.minecraft.client.renderer.LightTexture.FULL_BRIGHT);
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
