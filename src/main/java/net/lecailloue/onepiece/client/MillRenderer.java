package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.MillBlock;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.AABB;

/** Les quatre ailes d'un moulin : une perche, un treillis de bois et une toile, qui tournent lentement. */
public final class MillRenderer implements BlockEntityRenderer<MillBlock.Entity> {
    private static final float LONG = 14.5F;
    private static final RenderType WOOD = RenderType.entityCutoutNoCull(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "textures/block/ville/moyeu_moulin.png"));
    private static final RenderType CLOTH = RenderType.entityCutoutNoCull(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "textures/block/ville/toile_blanche.png"));

    public MillRenderer(BlockEntityRendererProvider.Context context) {}

    @Override
    public void render(MillBlock.Entity mill, float partial, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        if (mill.getLevel() == null) return;
        Direction facing = mill.getBlockState().getValue(MillBlock.FACING);
        BlockPos pos = mill.getBlockPos();
        int lit = LevelRenderer.getLightColor(mill.getLevel(), pos.relative(facing));
        pose.pushPose();
        pose.translate(0.5, 0.5, 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(180 - facing.toYRot()));
        pose.translate(0, 0, -0.85);
        float turn = (float) ((mill.getLevel().getGameTime() + (pos.asLong() & 255)) % 7200 + partial) * 0.9F;
        pose.mulPose(Axis.ZP.rotationDegrees(turn));
        for (int i = 0; i < 4; i++) {
            VertexConsumer wood = buffers.getBuffer(WOOD);
            box(pose, wood, lit, -0.22F, 0, -0.18F, 0.22F, LONG, 0.18F);
            box(pose, wood, lit, 1.95F, 2.2F, -0.09F, 2.15F, LONG, 0.09F);
            for (float y = 2.2F; y <= LONG; y += 1.75F) box(pose, wood, lit, 0.2F, y - 0.08F, -0.08F, 2.1F, y + 0.08F, 0.08F);
            box(pose, wood, lit, 1.05F, 2.2F, -0.06F, 1.2F, LONG, 0.06F);
            box(pose, buffers.getBuffer(CLOTH), lit, 0.2F, 2.25F, 0.1F, 2.0F, LONG - 0.1F, 0.14F);
            pose.mulPose(Axis.ZP.rotationDegrees(90));
        }
        box(pose, buffers.getBuffer(WOOD), lit, -0.45F, -0.45F, -0.35F, 0.45F, 0.45F, 0.4F);
        pose.popPose();
    }

    private static void box(PoseStack pose, VertexConsumer out, int light, float x0, float y0, float z0, float x1, float y1, float z1) {
        quad(pose, out, light, 0, 0, -1, x0, y0, z0, x0, y1, z0, x1, y1, z0, x1, y0, z0, x1 - x0, y1 - y0);
        quad(pose, out, light, 0, 0, 1, x1, y0, z1, x1, y1, z1, x0, y1, z1, x0, y0, z1, x1 - x0, y1 - y0);
        quad(pose, out, light, -1, 0, 0, x0, y0, z1, x0, y1, z1, x0, y1, z0, x0, y0, z0, z1 - z0, y1 - y0);
        quad(pose, out, light, 1, 0, 0, x1, y0, z0, x1, y1, z0, x1, y1, z1, x1, y0, z1, z1 - z0, y1 - y0);
        quad(pose, out, light, 0, 1, 0, x0, y1, z0, x0, y1, z1, x1, y1, z1, x1, y1, z0, x1 - x0, z1 - z0);
        quad(pose, out, light, 0, -1, 0, x0, y0, z1, x0, y0, z0, x1, y0, z0, x1, y0, z1, x1 - x0, z1 - z0);
    }

    private static void quad(PoseStack pose, VertexConsumer out, int light, float nx, float ny, float nz, float ax, float ay, float az, float bx, float by, float bz,
                             float cx, float cy, float cz, float dx, float dy, float dz, float u, float v) {
        PoseStack.Pose p = pose.last();
        float[][] c = {{ax, ay, az, 0, v}, {bx, by, bz, 0, 0}, {cx, cy, cz, u, 0}, {dx, dy, dz, u, v}};
        for (float[] q : c) out.addVertex(p, q[0], q[1], q[2]).setColor(255, 255, 255, 255).setUv(q[3], q[4]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(p, nx, ny, nz);
    }

    @Override
    public boolean shouldRenderOffScreen(MillBlock.Entity mill) { return true; }

    @Override
    public int getViewDistance() { return 320; }

    @Override
    public AABB getRenderBoundingBox(MillBlock.Entity mill) { return new AABB(mill.getBlockPos()).inflate(16); }
}
