package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CandleBlock;
import net.minecraft.world.level.block.state.BlockState;

/** L'armure de cire : des plaques blanches qui suivent tous les gestes, et une bougie allumee sur le casque. */
final class WaxArmor {
    private static final BlockState WAX = Blocks.WHITE_CONCRETE.defaultBlockState(), TRIM = Blocks.BONE_BLOCK.defaultBlockState(),
            CANDLE = Blocks.WHITE_CANDLE.defaultBlockState().setValue(CandleBlock.LIT, true);

    static void draw(PoseStack pose, MultiBufferSource buffers, int light, PlayerModel<AbstractClientPlayer> model) {
        // repere d'un membre : y vers le haut, l'avant vers +z
        BisuModels.onto(pose, model.body);
        Boxes.draw(pose, buffers, light, WAX, 0, -0.30F, 0, 0.64F, 0.56F, 0.42F);
        Boxes.draw(pose, buffers, light, TRIM, 0, -0.27F, 0.2F, 0.46F, 0.38F, 0.12F);
        Boxes.draw(pose, buffers, light, TRIM, 0, -0.66F, 0, 0.6F, 0.14F, 0.38F);
        pose.popPose();
        BisuModels.onto(pose, model.head);
        Boxes.draw(pose, buffers, light, WAX, 0, 0.51F, 0, 0.62F, 0.14F, 0.62F);
        Boxes.draw(pose, buffers, light, WAX, 0, 0.24F, -0.29F, 0.62F, 0.48F, 0.08F);
        for (int side = -1; side <= 1; side += 2) Boxes.draw(pose, buffers, light, WAX, side * 0.29F, 0.24F, -0.06F, 0.08F, 0.48F, 0.5F);
        Boxes.draw(pose, buffers, light, TRIM, 0, 0.40F, 0.29F, 0.62F, 0.12F, 0.08F);
        Boxes.draw(pose, buffers, LightTexture.FULL_BRIGHT, CANDLE, 0, 1.17F, 0, 1.2F, 1.2F, 1.2F);
        pose.popPose();
        for (boolean right : new boolean[]{true, false}) {
            float side = right ? -1 : 1;
            BisuModels.onto(pose, right ? model.rightArm : model.leftArm);
            Boxes.draw(pose, buffers, light, WAX, side * 0.12F, 0.02F, 0, 0.44F, 0.30F, 0.46F);
            Boxes.draw(pose, buffers, light, TRIM, side * 0.06F, -0.30F, 0, 0.30F, 0.12F, 0.32F);
            Boxes.draw(pose, buffers, light, WAX, side * 0.07F, -0.58F, 0, 0.42F, 0.40F, 0.44F);
            pose.popPose();
            BisuModels.onto(pose, right ? model.rightLeg : model.leftLeg);
            Boxes.draw(pose, buffers, light, WAX, side * 0.01F, -0.54F, 0, 0.31F, 0.40F, 0.34F);
            Boxes.draw(pose, buffers, light, TRIM, side * 0.01F, -0.70F, 0.04F, 0.33F, 0.12F, 0.42F);
            pose.popPose();
        }
    }

    /** Le gros poing de cire, dans le repere d'un bras du joueur (y vers le bas). */
    static void gauntlet(PoseStack pose, MultiBufferSource buffers, int light, boolean right) {
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.44F, 0);
        pose.mulPose(Axis.XP.rotationDegrees(180));
        Boxes.draw(pose, buffers, light, WAX, 0, -0.10F, 0, 0.42F, 0.40F, 0.44F);
        Boxes.draw(pose, buffers, light, TRIM, 0, 0.18F, 0, 0.32F, 0.12F, 0.34F);
        pose.popPose();
    }

    private WaxArmor() {}
}
