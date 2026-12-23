package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;

/** L'armure de cire portee par le joueur, qui suit tous ses gestes (celle de biscuit est un vrai equipement : voir BiscuitArmor). */
final class BisuModels {
    static void onto(PoseStack pose, ModelPart part) {
        pose.pushPose();
        part.translateAndRotate(pose);
        pose.mulPose(Axis.XP.rotationDegrees(180));
    }

    static final class Armor extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Armor(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (!player.isInvisible() && ClientState.has(player.getId(), ClientState.BISCUIT)) WaxArmor.draw(pose, buffers, light, getParentModel());
        }
    }

    private BisuModels() {}
}
