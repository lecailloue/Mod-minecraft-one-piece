package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.SoruEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/** Big Mom : tant qu'une ame est choisie, le bloc qui va la recevoir s'allume a sa couleur. */
public final class SoulTarget {
    private static int colour(Move move) {
        return switch (move) {
            case PROMETHEUS -> 0xFF7A18;
            case ZEUS -> 0xFFE52A;
            case NAPOLEON -> 0x2FA8FF;
            case GUARDIAN -> 0x4CFF9A;
            default -> -1;
        };
    }

    static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null || mc.options.hideGui
                || ClientState.fruit(mc.player.getId()) != Fruit.SORU) return;
        int colour = colour(ClientSetup.selected);
        if (colour < 0) return;
        // le meme calcul que le serveur : ce qui s'allume est ce qui sera choisi
        BlockHitResult hit = SoruEntity.aimedBlock(mc.player);
        if (hit == null) return;
        BlockPos pos = hit.getBlockPos();
        VoxelShape shape = mc.level.getBlockState(pos).getShape(mc.level, pos);
        AABB box = (shape.isEmpty() ? new AABB(0, 0, 0, 1, 1, 1) : shape.bounds()).inflate(0.006);

        float time = mc.player.tickCount + event.getPartialTick().getGameTimeDeltaPartialTick(false);
        float beat = 0.5F + 0.5F * Mth.sin(time * 0.25F);
        // plus pale tant que la technique recharge
        float strength = ClientState.COOLDOWNS[ClientSetup.selected.ordinal()] > 0 ? 0.45F : 1;

        Vec3 camera = event.getCamera().getPosition();
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(pos.getX() - camera.x, pos.getY() - camera.y, pos.getZ() - camera.z);
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        RenderType type = RenderType.entityTranslucentEmissive(Shapes.PLAIN);
        VertexConsumer consumer = buffers.getBuffer(type);

        cuboid(consumer, pose.last(), box, (int) ((55 + 55 * beat) * strength) << 24 | colour);
        int line = (int) (245 * strength) << 24 | colour;
        double t = 0.022 + 0.008 * beat;
        for (double a : new double[]{0, 1}) {
            for (double b : new double[]{0, 1}) {
                double x = a == 0 ? box.minX : box.maxX, y = b == 0 ? box.minY : box.maxY;
                double y2 = a == 0 ? box.minY : box.maxY, z2 = b == 0 ? box.minZ : box.maxZ;
                double x3 = a == 0 ? box.minX : box.maxX, z3 = b == 0 ? box.minZ : box.maxZ;
                cuboid(consumer, pose.last(), new AABB(x - t, y - t, box.minZ, x + t, y + t, box.maxZ), line);
                cuboid(consumer, pose.last(), new AABB(box.minX, y2 - t, z2 - t, box.maxX, y2 + t, z2 + t), line);
                cuboid(consumer, pose.last(), new AABB(x3 - t, box.minY, z3 - t, x3 + t, box.maxY, z3 + t), line);
            }
        }
        buffers.endBatch(type);
        pose.popPose();
    }

    private static void cuboid(VertexConsumer consumer, PoseStack.Pose pose, AABB b, int argb) {
        float x0 = (float) b.minX, y0 = (float) b.minY, z0 = (float) b.minZ;
        float x1 = (float) b.maxX, y1 = (float) b.maxY, z1 = (float) b.maxZ;
        float[][] faces = {
                {x0, y0, z0, x1, y0, z0, x1, y0, z1, x0, y0, z1}, {x0, y1, z0, x0, y1, z1, x1, y1, z1, x1, y1, z0},
                {x0, y0, z0, x0, y1, z0, x1, y1, z0, x1, y0, z0}, {x0, y0, z1, x1, y0, z1, x1, y1, z1, x0, y1, z1},
                {x0, y0, z0, x0, y0, z1, x0, y1, z1, x0, y1, z0}, {x1, y0, z0, x1, y1, z0, x1, y1, z1, x1, y0, z1}};
        for (float[] face : faces) {
            for (int i = 0; i < 12; i += 3) {
                Shapes.vertex(consumer, pose, face[i], face[i + 1], face[i + 2], argb, 0.5F, 0.5F,
                        LightTexture.FULL_BRIGHT, 0, 1, 0);
            }
        }
    }

    private SoulTarget() {}
}
