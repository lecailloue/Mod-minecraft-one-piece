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

/** Les ailes d'un moulin qui tournent lentement : le treillis de bois de l'ile 0, les voiles rouges et blanches de l'ile d'Automne, et ses roues a eau. */
public final class MillRenderer implements BlockEntityRenderer<MillBlock.Entity> {
    private static final float LONG = 14.5F;
    private static final RenderType WOOD = image("moyeu_moulin"), POUTRE = image("poutre_sombre"), PLANCHE = image("planches_miel"), ECRU = image("toile_ecrue"), RUBIS = image("toile_rubis");

    private static RenderType image(String nom) { return RenderType.entityCutoutNoCull(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "textures/block/ville/" + nom + ".png")); }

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
        String nom = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(mill.getBlockState().getBlock()).getPath();
        if (nom.equals("moyeu_roue")) {
            roue(pose, buffers, Math.max(lit, LevelRenderer.getLightColor(mill.getLevel(), pos.above(5))), (float) (mill.getLevel().getGameTime() % 7200 + partial) * 0.55F);
            pose.popPose();
            return;
        }
        pose.translate(0, 0, -0.85);
        float turn = (float) ((mill.getLevel().getGameTime() + (pos.asLong() & 255)) % 7200 + partial) * 0.9F;
        pose.mulPose(Axis.ZP.rotationDegrees(turn));
        if (nom.equals("moyeu_voiles")) {
            voiles(pose, buffers, lit);
            pose.popPose();
            return;
        }
        for (int i = 0; i < 4; i++) {
            VertexConsumer wood = buffers.getBuffer(WOOD);
            // comme sur les images : une perche, et un treillis de bois ajoure de chaque cote
            box(pose, wood, lit, -0.25F, 0, -0.22F, 0.25F, LONG, 0.22F);
            for (int side = -1; side <= 1; side += 2) {
                float a = Math.min(side * 1.65F, side * 1.95F), b = Math.max(side * 1.65F, side * 1.95F);
                box(pose, wood, lit, a, 3.4F, -0.12F, b, LONG, 0.12F);
                for (float y = 3.4F; y <= LONG; y += 1.84F) box(pose, wood, lit, Math.min(0, side * 1.9F), y, -0.1F, Math.max(0, side * 1.9F), y + 0.26F, 0.1F);
            }
            pose.mulPose(Axis.ZP.rotationDegrees(90));
        }
        box(pose, buffers.getBuffer(WOOD), lit, -0.45F, -0.45F, -0.35F, 0.45F, 0.45F, 0.4F);
        pose.popPose();
    }

    /** Quatre voiles de toile ecrue au bout rouge, tendues sur des lattes. */
    private static void voiles(PoseStack pose, MultiBufferSource buffers, int light) {
        for (int i = 0; i < 4; i++) {
            box(pose, buffers.getBuffer(POUTRE), light, -0.28F, 0, -0.24F, 0.28F, 11.4F, 0.24F);
            box(pose, buffers.getBuffer(ECRU), light, -1.55F, 2.4F, -0.06F, 1.55F, 9.2F, 0.06F);
            box(pose, buffers.getBuffer(RUBIS), light, -1.55F, 9.2F, -0.07F, 1.55F, 11, 0.07F);
            for (int s = -1; s <= 1; s += 2) box(pose, buffers.getBuffer(POUTRE), light, s * 1.62F - 0.14F, 2.3F, -0.16F, s * 1.62F + 0.14F, 11.1F, 0.16F);
            for (float y = 2.3F; y < 11.3F; y += 1.76F) box(pose, buffers.getBuffer(POUTRE), light, -1.7F, y, -0.14F, 1.7F, y + 0.24F, 0.14F);
            pose.mulPose(Axis.ZP.rotationDegrees(90));
        }
        box(pose, buffers.getBuffer(POUTRE), light, -0.75F, -0.75F, -0.55F, 0.75F, 0.75F, 0.5F);
    }

    /** Une roue a aubes : deux jantes, seize planches, huit rayons de chaque cote. */
    private static void roue(PoseStack pose, MultiBufferSource buffers, int light, float tour) {
        pose.mulPose(Axis.ZP.rotationDegrees(tour));
        for (int i = 0; i < 16; i++) {
            for (int s = -1; s <= 1; s += 2) {
                box(pose, buffers.getBuffer(POUTRE), light, -0.95F, 4.05F, s * 1.05F - 0.17F, 0.95F, 4.6F, s * 1.05F + 0.17F);
                box(pose, buffers.getBuffer(PLANCHE), light, -0.62F, 2.35F, s * 1.05F - 0.12F, 0.62F, 2.7F, s * 1.05F + 0.12F);
                if (i % 2 == 0) box(pose, buffers.getBuffer(POUTRE), light, -0.2F, 0, s * 1.05F - 0.2F, 0.2F, 4.2F, s * 1.05F + 0.2F);
            }
            box(pose, buffers.getBuffer(PLANCHE), light, -0.12F, 3.55F, -1.3F, 0.12F, 5.05F, 1.3F);
            pose.mulPose(Axis.ZP.rotationDegrees(22.5F));
        }
        box(pose, buffers.getBuffer(POUTRE), light, -0.6F, -0.6F, -1.35F, 0.6F, 0.6F, 1.35F);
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
