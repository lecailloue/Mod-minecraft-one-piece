package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Le mochi : une pate molle qui coule, goutte et eclabousse. Contient aussi le poing des tenebres. */
final class MochiModels {
    static final int CREAM = 0xFFF7F3E3;
    /** Le noir bleute et brillant du fluide. */
    static final int INK = 0xFF1C1740;
    private static final int GLOSS = 0xF0C9D4FF;

    private static final Mesh BEAD = Mesh.ball(1, 1, 1, 7, 0, 1, false);
    private static final Mesh PALM = Mesh.ball(0.3F, 0.27F, 0.24F, 9, 0.04F, 3, false);
    private static final Mesh WRIST = Mesh.cone(v(0, -0.02F, -0.42F), v(0, 0, -0.08F), 0.15F, 0.23F, 12, false);
    private static final Mesh[] FINGERS = fingers();
    private static final Mesh THUMB = Mesh.tube(thumb(), Mesh.taper(9, 0.11F, 0.07F), 10, false);

    static final Mesh SHAFT = Mesh.cone(v(0, 0, -0.1F), v(0, 0, 0.95F), 0.08F, 0.06F, 8, true);
    static final Mesh PRONG = Mesh.cone(v(0, 0, 0.75F), v(0, 0, 1.6F), 0.1F, 0, 8, true);
    static final Mesh GUARD = Mesh.tube(Mesh.curve(v(-0.4F, 0, 1.02F), v(0, 0, 0.55F), v(0.4F, 0, 1.02F), 10),
            Mesh.taper(11, 0.055F, 0.055F), 8, true);
    static final Mesh SIDE_PRONG = Mesh.cone(v(0, 0, 0.95F), v(0, 0, 1.45F), 0.075F, 0, 8, true);
    static final Mesh DRILL = Mesh.cone(v(0, 0, -0.45F), v(0, 0, 0.9F), 0.36F, 0, 8, true);
    static final Mesh SPIKE = Mesh.cone(v(0, 1.02F, 0), v(0, 1.7F, 0), 0.12F, 0, 8, true);

    private static Vector3f[] finger(int i) {
        float x = -0.195F + i * 0.13F;
        // chaque doigt part du dessus, passe devant et se replie
        return Mesh.curve(v(x, 0.17F, 0.05F), v(x * 1.05F, 0.2F, 0.44F), v(x, -0.12F, 0.24F), 10);
    }

    private static Vector3f[] thumb() {
        return Mesh.curve(v(0.25F, -0.1F, -0.02F), v(0.34F, -0.16F, 0.3F), v(0.06F, -0.14F, 0.33F), 8);
    }

    private static Mesh[] fingers() {
        Mesh[] meshes = new Mesh[4];
        for (int i = 0; i < 4; i++) meshes[i] = Mesh.tube(finger(i), Mesh.taper(11, 0.085F, 0.068F), 10, false);
        return meshes;
    }

    static void paint(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int light, int colour) {
        Shapes.tinted(mesh, pose, buffers, Shapes.PLAIN, light, colour);
    }

    private static void bead(PoseStack pose, MultiBufferSource buffers, int light, int colour, float x, float y, float z, float radius) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.scale(radius, radius, radius);
        paint(BEAD, pose, buffers, light, colour);
        pose.popPose();
    }

    /** Une langue de pate : large a la base, etiree au milieu, avec une goutte au bout. */
    static void tongue(PoseStack pose, MultiBufferSource buffers, int light, int colour, Vector3f from, Vector3f bend,
                       Vector3f to, float radius) {
        float[] profile = {1.6F, 1.05F, 0.72F, 0.58F, 0.55F, 0.66F, 0.95F, 0.82F, 0};
        float[] radii = new float[profile.length];
        for (int i = 0; i < radii.length; i++) radii[i] = profile[i] * radius;
        Vector3f[] path = Mesh.curve(from, bend, to, profile.length - 1);
        paint(Mesh.tube(path, radii, 9, false), pose, buffers, light, colour);
    }

    /** Une coulure qui pend et s'etire, avec la goutte qui s'en detache. */
    static void drip(PoseStack pose, MultiBufferSource buffers, int light, int colour, float x, float y, float z,
                     float radius, float length, float age, int seed) {
        float stretch = length * (0.7F + 0.3F * Mth.sin(age * 0.22F + seed * 2.1F));
        tongue(pose, buffers, light, colour, v(x, y, z), v(x, y - stretch * 0.55F, z), v(x, y - stretch, z), radius);
        float fall = Mth.positiveModulo(age * 0.06F + seed * 0.37F, 1F);
        bead(pose, buffers, light, colour, x, y - stretch - 0.1F - fall * fall * 0.9F, z, radius * 0.75F * (1 - fall * 0.6F));
    }

    /**
     * Un bourrelet de pate tout autour de l'axe z, epais par endroits et fin ailleurs.
     */
    static void ring(PoseStack pose, MultiBufferSource buffers, int light, int colour, float radius, float thickness,
                     float age, int seed) {
        int points = 33;
        Vector3f[] path = new Vector3f[points];
        float[] radii = new float[points];
        for (int i = 0; i < points; i++) {
            float a = i * Mth.TWO_PI / (points - 1);
            float r = radius * (1 + 0.09F * Mth.sin(3 * a + seed + age * 0.2F) + 0.05F * Mth.sin(7 * a - age * 0.33F));
            path[i] = v(Mth.cos(a) * r, Mth.sin(a) * r, thickness * 0.35F * Mth.sin(5 * a + seed));
            radii[i] = thickness * (1 + 0.34F * Mth.sin(4 * a + seed * 1.7F + age * 0.25F) + 0.2F * Mth.sin(9 * a - age * 0.4F));
        }
        paint(Mesh.goo(path, radii, 12, 0.08F, age * 0.35F), pose, buffers, light, colour);
    }

    /** Le col blanc d'ou sort le poing, avec ses langues qui trainent en arriere et ses coulures. */
    private static void collar(PoseStack pose, MultiBufferSource buffers, int light, float age) {
        pose.pushPose();
        pose.translate(0, -0.01F, -0.52F);
        ring(pose, buffers, light, CREAM, 0.27F, 0.17F, age, 2);
        for (int i = 0; i < 5; i++) {
            float a = i * Mth.TWO_PI / 5 + 0.4F;
            float c = Mth.cos(a), s = Mth.sin(a);
            float wave = 0.08F * Mth.sin(age * 0.4F + i * 1.9F);
            tongue(pose, buffers, light, CREAM, v(c * 0.3F, s * 0.3F, 0), v(c * (0.55F + wave), s * (0.55F + wave), -0.08F),
                    v(c * (0.46F - wave), s * (0.46F - wave), -0.42F - (i % 3) * 0.12F), 0.085F);
        }
        drip(pose, buffers, light, CREAM, 0.14F, -0.36F, 0.02F, 0.075F, 0.36F, age, 1);
        drip(pose, buffers, light, CREAM, -0.19F, -0.32F, -0.06F, 0.055F, 0.24F, age, 4);
        pose.popPose();
    }

    /** Le poing de mochi tourne vers +z : noir et brillant avec le fluide, blanc et baveux sans. */
    static void mochiFist(PoseStack pose, MultiBufferSource buffers, int light, boolean haki, float age) {
        int colour = haki ? INK : CREAM;
        float soft = haki ? 0.025F : 0.13F;
        paint(Mesh.lump(0.31F, 0.27F, 0.25F, soft, age * 0.35F), pose, buffers, light, colour);
        Vector3f[] forearm = Mesh.curve(v(0, -0.04F, -0.7F), v(0, -0.02F, -0.35F), v(0, 0, -0.05F), 8);
        paint(Mesh.goo(forearm, Mesh.taper(9, 0.17F, 0.24F), 12, soft * 0.8F, age * 0.3F), pose, buffers, light, colour);
        for (int i = 0; i < 4; i++) {
            paint(Mesh.goo(finger(i), Mesh.taper(11, 0.088F, 0.068F), 9, soft, age * 0.3F + i), pose, buffers, light, colour);
        }
        paint(Mesh.goo(thumb(), Mesh.taper(9, 0.11F, 0.07F), 9, soft, age * 0.3F), pose, buffers, light, colour);
        if (haki) {
            // les reflets sur les phalanges et le long du bras
            for (int i = 0; i < 4; i++) {
                Vector3f top = finger(i)[4];
                pose.pushPose();
                pose.translate(top.x - 0.02F, top.y + 0.078F, top.z);
                pose.scale(0.026F, 0.014F, 0.048F);
                Shapes.shine(BEAD, pose, buffers, GLOSS);
                pose.popPose();
            }
            Shapes.stroke(Shapes.glow(buffers), pose.last(), v(-0.13F, 0.16F, -0.45F), v(-0.19F, 0.2F, -0.02F), 0.045F, GLOSS);
        } else {
            drip(pose, buffers, light, colour, -0.1F, -0.22F, 0.1F, 0.05F, 0.2F, age, 7);
        }
        collar(pose, buffers, light, age);
    }

    /** Poing lisse tourne vers +z, pour les tenebres. */
    static void fist(PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light) {
        Shapes.solid(PALM, pose, buffers, texture, light);
        Shapes.solid(WRIST, pose, buffers, texture, light);
        for (Mesh finger : FINGERS) Shapes.solid(finger, pose, buffers, texture, light);
        Shapes.solid(THUMB, pose, buffers, texture, light);
    }

    /** La vague : une masse qui se souleve, couronnee d'eclaboussures. */
    static void wave(PoseStack pose, MultiBufferSource buffers, int light, int colour, float age) {
        // profil (z, y), du sommet vers l'avant, le dessous puis l'arriere
        float[][] profile = {{0.05F, 0.8F}, {0.5F, 0.74F}, {0.72F, 0.5F}, {0.52F, 0.5F}, {0.45F, 0.24F}, {0.68F, 0},
                {-0.4F, 0}, {-1.5F, 0}, {-1.0F, 0.12F}, {-0.55F, 0.34F}, {-0.3F, 0.6F}};
        int slices = 37;
        Vector3f[][] rings = new Vector3f[slices][profile.length];
        for (int i = 0; i < slices; i++) {
            float x = -2.9F + i * 5.8F / (slices - 1);
            float end = i == 0 || i == slices - 1 ? 0.05F : Mth.sqrt(Math.max(0.05F, 1 - x * x / 9.3F));
            float height = end * (1 + 0.26F * Mth.sin(age * 0.7F + x * 2.6F) + 0.18F * Mth.sin(x * 6.7F - age * 0.9F));
            for (int k = 0; k < profile.length; k++) {
                float ripple = 0.07F * Mth.sin(x * 9 + k * 1.7F + age * 0.8F) * (profile[k][1] > 0 ? 1 : 0.4F);
                rings[i][k] = v(x, profile[k][1] * height + 0.02F, (profile[k][0] + ripple) * (0.5F + end * 0.6F));
            }
        }
        paint(Mesh.loft(rings, false, 1, 6), pose, buffers, light, colour);
        for (int i = 0; i < 11; i++) {
            float x = -2.5F + i * 0.5F;
            float end = Mth.sqrt(Math.max(0.05F, 1 - x * x / 9.3F));
            float beat = Mth.sin(age * 0.6F + i * 2.3F);
            float top = end * (1.15F + 0.35F * beat + (i % 3) * 0.14F);
            tongue(pose, buffers, light, colour, v(x, end * 0.6F, 0), v(x + 0.12F * beat, top * 1.15F, 0.05F),
                    v(x + 0.2F * beat, top, 0.45F + 0.2F * beat), 0.13F * end);
            float fly = Mth.positiveModulo(age * 0.07F + i * 0.41F, 1F);
            bead(pose, buffers, light, colour, x + 0.2F, top + fly * 0.7F - fly * fly, 0.5F + fly * 0.9F, 0.09F * (1 - fly * 0.7F));
        }
    }

    /** Une couronne d'eclaboussures autour d'un point. */
    static void splash(PoseStack pose, MultiBufferSource buffers, int light, int colour, float radius, float height, float age) {
        for (int i = 0; i < 10; i++) {
            float a = i * Mth.TWO_PI / 10 + 0.2F * Mth.sin(i * 5.3F);
            float c = Mth.cos(a), s = Mth.sin(a);
            float top = height * (0.6F + 0.4F * Mth.sin(age * 0.5F + i * 2.6F));
            tongue(pose, buffers, light, colour, v(c * radius * 0.5F, 0, s * radius * 0.5F), v(c * radius, top * 1.3F, s * radius),
                    v(c * radius * 1.45F, top * 0.7F, s * radius * 1.45F), 0.11F);
        }
    }

    private MochiModels() {}
}
