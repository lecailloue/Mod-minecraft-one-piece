package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;

import java.util.Random;

import static net.lecailloue.onepiece.client.Mesh.v;

/** La ferraille de Kidd : eclats tordus, plaques, tiges, cornes. */
final class JikiModels {
    /** Des eclats de metal differents, de taille 1. */
    private static final Mesh[] SHARDS = {
            Mesh.ball(0.5F, 0.16F, 0.36F, 4, 0.45F, 11, true),
            Mesh.ball(0.4F, 0.3F, 0.5F, 4, 0.5F, 23, true),
            Mesh.ball(0.55F, 0.09F, 0.45F, 5, 0.35F, 37, true),
            Mesh.tube(Mesh.curve(v(-0.45F, 0, -0.2F), v(0.1F, 0.35F, 0.1F), v(0.45F, -0.05F, 0.25F), 6),
                    Mesh.taper(7, 0.09F, 0.07F), 6, true),
            Mesh.torus(0.28F, 0.09F, 8, 5),
    };

    /** Un eclat pose a un endroit, avec sa propre orientation. */
    static void shard(PoseStack pose, MultiBufferSource buffers, int light, int which, float x, float y, float z, float size) {
        Random random = new Random(which * 7919L);
        pose.pushPose();
        pose.translate(x, y, z);
        pose.mulPose(Axis.YP.rotationDegrees(random.nextFloat() * 360));
        pose.mulPose(Axis.XP.rotationDegrees(random.nextFloat() * 360));
        pose.scale(size, size, size);
        Shapes.solid(SHARDS[Math.floorMod(which, SHARDS.length)], pose, buffers, which % 3 == 0 ? Shapes.IRON : Shapes.SCRAP, light);
        pose.popPose();
    }

    /** Un amas d'eclats dans un ellipsoide : la matiere dont tout est fait. */
    static void heap(PoseStack pose, MultiBufferSource buffers, int light, int seed, int count,
                     float x, float y, float z, float rx, float ry, float rz, float size) {
        for (int i = 0; i < count; i++) {
            // repartis en spirale sur la surface
            float t = (i + 0.5F) / count;
            float up = 1 - 2 * t;
            float flat = Mth.sqrt(1 - up * up);
            float angle = i * 2.39996F + seed;
            shard(pose, buffers, light, seed * 31 + i, x + Mth.cos(angle) * flat * rx, y + up * ry,
                    z + Mth.sin(angle) * flat * rz, size * (0.8F + 0.4F * ((i * 7) % 5) / 4F));
        }
    }

    private JikiModels() {}
}
