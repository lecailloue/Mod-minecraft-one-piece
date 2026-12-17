package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les formes communes aux Logia : langues de feu, poing geant, eclats de glace, explosions. */
final class ElementModels {
    static final ResourceLocation FIRE = OnePieceMod.id("textures/entity/fire.png");
    static final ResourceLocation MAGMA = OnePieceMod.id("textures/entity/magma.png");
    static final ResourceLocation ICE = OnePieceMod.id("textures/entity/ice.png");
    static final int BRIGHT = LightTexture.FULL_BRIGHT;

    /** Une langue de flamme courbe, de la base (0) vers le haut (1). */
    static final Mesh TONGUE = Mesh.tube(new Vector3f[]{v(0, 0, 0), v(0.05F, 0.1F, 0), v(0.12F, 0.22F, 0.02F), v(0.13F, 0.36F, 0),
                    v(0.05F, 0.5F, -0.03F), v(-0.06F, 0.63F, 0), v(-0.09F, 0.76F, 0.03F), v(-0.03F, 0.89F, 0), v(0.07F, 1, 0)},
            new float[]{0.08F, 0.17F, 0.19F, 0.15F, 0.11F, 0.08F, 0.055F, 0.03F, 0}, 8, false);
    /** Une boule de rayon 1. */
    static final Mesh ORB = Mesh.ball(1, 1, 1, 10, 0, 0, false);
    /** Un cristal a six pans, de 0 a 1 vers le haut. */
    static final Mesh SHARD = Mesh.tube(new Vector3f[]{v(0, 0, 0), v(0, 0.14F, 0), v(0, 0.7F, 0), v(0, 1, 0)},
            new float[]{0.06F, 0.17F, 0.13F, 0}, 6, true);
    private static final List<Mesh> FIST = fist();
    /** Un tube ouvert de rayon 1, de 0 a 1 vers le haut. */
    static final Mesh COLUMN = column();

    private static Mesh column() {
        Vector3f[][] rings = new Vector3f[2][32];
        for (int i = 0; i < 2; i++) {
            for (int k = 0; k < 32; k++) {
                float a = -k * Mth.TWO_PI / 32;
                rings[i][k] = v(Mth.cos(a), i, Mth.sin(a));
            }
        }
        return Mesh.loft(rings, false, 1, 1);
    }

    /** Un poing ferme de face vers +z, large d'environ 1. */
    private static List<Mesh> fist() {
        List<Mesh> parts = new ArrayList<>();
        parts.add(Mesh.ball(0.46F, 0.4F, 0.33F, 10, 0.04F, 3, false));
        for (int i = 0; i < 4; i++) {
            float x = -0.315F + i * 0.21F, high = i == 0 || i == 3 ? -0.03F : 0;
            parts.add(Mesh.tube(new Vector3f[]{v(x, 0.23F + high, 0.08F), v(x, 0.26F + high, 0.42F), v(x, 0.04F + high, 0.57F),
                    v(x, -0.19F + high, 0.46F), v(x, -0.22F, 0.2F)}, new float[]{0.11F, 0.115F, 0.11F, 0.1F, 0.09F}, 10, false));
        }
        parts.add(Mesh.tube(new Vector3f[]{v(-0.42F, 0.0F, -0.05F), v(-0.48F, -0.2F, 0.24F), v(-0.3F, -0.3F, 0.5F), v(-0.04F, -0.3F, 0.56F)},
                new float[]{0.17F, 0.15F, 0.13F, 0.11F}, 10, false));
        parts.add(Mesh.ball(0.11F, 0.11F, 0.11F, 6, 0, 0, false).moved(-0.04F, -0.3F, 0.56F));
        parts.add(Mesh.cone(v(0, 0, -0.05F), v(0, 0, -0.8F), 0.37F, 0.26F, 14, false));
        return parts;
    }

    static void fistModel(PoseStack pose, MultiBufferSource buffers, ResourceLocation texture) {
        for (Mesh part : FIST) Shapes.tinted(part, pose, buffers, texture, BRIGHT, 0xFFFFFFFF);
    }

    /** Un halo autour du poing. */
    static void fistGlow(PoseStack pose, MultiBufferSource buffers, int argb) {
        pose.pushPose();
        pose.scale(1.16F, 1.16F, 1.08F);
        for (Mesh part : FIST) Shapes.shine(part, pose, buffers, argb);
        pose.popPose();
    }

    static int fade(int argb, float amount) {
        return (int) ((argb >>> 24) * Mth.clamp(amount, 0, 1)) << 24 | (argb & 0xFFFFFF);
    }

    /** Une direction parmi "count" reparties sur la sphere. */
    static Vector3f around(int i, int count) {
        float y = 1 - 2 * (i + 0.5F) / count, r = Mth.sqrt(1 - y * y), a = i * 2.39996F;
        return new Vector3f(Mth.cos(a) * r, y, Mth.sin(a) * r);
    }

    static float hash(int i) {
        float x = Mth.sin(i * 12.9898F) * 43758.547F;
        return x - Mth.floor(x);
    }

    static void orb(PoseStack pose, MultiBufferSource buffers, float x, float y, float z, float radius, int argb) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.scale(radius, radius, radius);
        Shapes.shine(ORB, pose, buffers, argb);
        pose.popPose();
    }

    /** Une flamme qui part de "at" vers "way", et qui vacille. */
    static void flame(PoseStack pose, MultiBufferSource buffers, Vector3f at, Vector3f way, float length, float width,
                      int argb, float age, int seed) {
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        pose.mulPose(new Quaternionf().rotationTo(0, 1, 0, way.x, way.y, way.z));
        pose.mulPose(Axis.YP.rotationDegrees(seed * 137 + age * 23));
        float flicker = 1 + 0.3F * Mth.sin(age * 0.9F + seed * 2.1F);
        pose.scale(width, length * flicker, width);
        Shapes.shine(TONGUE, pose, buffers, argb);
        pose.popPose();
    }

    /** Une trainee de flammes vers l'arriere (-z), claire au coeur et rouge au bord. */
    static void trail(PoseStack pose, MultiBufferSource buffers, float radius, float length, int count, float age,
                      int outer, int middle, int core) {
        for (int i = count - 1; i >= 0; i--) {
            float r = Mth.sqrt((i + 0.5F) / count), a = i * 2.39996F + age * 0.35F;
            Vector3f at = v(Mth.cos(a) * r * radius, Mth.sin(a) * r * radius, 0);
            Vector3f way = v(at.x * 0.3F, at.y * 0.3F + 0.08F, -1);
            flame(pose, buffers, at, way, length * (1 - 0.45F * r), radius * 1.7F,
                    r < 0.45F ? core : r < 0.75F ? middle : outer, age, i);
        }
    }

    /**
     * Une explosion : un coeur qui gonfle, un anneau et des langues projetees dans tous les sens.
     *
     * @param done avancement de 0 a 1
     */
    static void burst(PoseStack pose, MultiBufferSource buffers, float radius, float done, int outer, int middle, int core) {
        if (done >= 1) return;
        float size = radius * (0.25F + 0.75F * Mth.sqrt(done)), left = 1 - done;
        orb(pose, buffers, 0, 0, 0, size * 0.4F, fade(core, left));
        orb(pose, buffers, 0, 0, 0, size * 0.62F, fade(middle, left * 0.7F));
        orb(pose, buffers, 0, 0, 0, size * 0.85F, fade(outer, left * 0.4F));
        for (int i = 0; i < 40; i++) {
            Vector3f way = around(i, 40);
            flame(pose, buffers, new Vector3f(way).mul(size * 0.4F), way, size * (0.45F + 0.4F * hash(i)), size * 0.7F,
                    fade(i % 3 == 0 ? middle : outer, left * 1.3F), done * 20, i);
        }
        Shapes.ring(Shapes.glow(buffers), pose.last(), size * 1.15F, 0.3F * left + 0.05F, 0, 0, fade(middle, left));
    }
}
