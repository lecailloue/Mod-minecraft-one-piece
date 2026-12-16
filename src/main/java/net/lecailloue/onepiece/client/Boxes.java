package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.level.block.state.BlockState;

/** Paves textures, pour construire des formes simples. */
public final class Boxes {
    public static BlockState scrap() { return OnePieceMod.SCRAP_BLOCK.get().defaultBlockState(); }

    public static BlockState dark() { return OnePieceMod.SCRAP_DARK_BLOCK.get().defaultBlockState(); }

    public static BlockState beam() { return OnePieceMod.BEAM_BLOCK.get().defaultBlockState(); }

    /** Pave centre en (x, y, z). */
    public static void draw(PoseStack pose, MultiBufferSource buffers, int light, BlockState state,
                            float x, float y, float z, float width, float height, float depth) {
        pose.pushPose();
        pose.translate(x - width / 2, y - height / 2, z - depth / 2);
        pose.scale(width, height, depth);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers, light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    private Boxes() {}
}
