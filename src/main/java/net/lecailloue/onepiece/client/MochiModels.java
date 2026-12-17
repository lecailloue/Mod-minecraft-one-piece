package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Le mochi : une pate epaisse et collante qui s'etire en fils. Contient aussi le poing des tenebres. */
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

    /** Une pointe de pate tiree vers le haut ou le cote : large a la base, au bout rond. */
    static void peak(PoseStack pose, MultiBufferSource buffers, int light, int colour, Vector3f from, Vector3f bend,
                     Vector3f to, float radius) {
        float[] profile = {1.9F, 1.35F, 0.95F, 0.72F, 0.62F, 0.62F, 0.7F, 0.55F, 0};
        float[] radii = new float[profile.length];
        for (int i = 0; i < radii.length; i++) radii[i] = profile[i] * radius;
        Vector3f[] path = Mesh.curve(from, bend, to, profile.length - 1);
        paint(Mesh.tube(path, radii, 10, false), pose, buffers, light, colour);
    }

    /**
     * Une coulee collante entre deux points : deux fils de pate, epais aux attaches, etires au milieu,
     * qui pendent et se balancent lentement.
     */
    static void strand(PoseStack pose, MultiBufferSource buffers, int light, int colour, Vector3f from, Vector3f to,
                       float radius, float sag, float age, int seed) {
        float drop = sag * (1 + 0.18F * Mth.sin(age * 0.2F + seed * 1.7F));
        thread(pose, buffers, light, colour, from, to, radius * 1.7F, drop);
        // un second fil plus fin, plus lache, colle aux memes endroits
        Vector3f along = new Vector3f(to).sub(from).mul(0.09F);
        thread(pose, buffers, light, colour, new Vector3f(from).add(along), new Vector3f(to).sub(along),
                radius * 0.95F, drop * 1.6F + radius * 1.5F);
    }

    private static void thread(PoseStack pose, MultiBufferSource buffers, int light, int colour, Vector3f from,
                               Vector3f to, float radius, float drop) {
        Vector3f bend = new Vector3f(from).add(to).mul(0.5F).sub(0, drop * 2, 0);
        Vector3f[] path = Mesh.curve(from, bend, to, 14);
        float[] radii = new float[path.length];
        for (int i = 0; i < radii.length; i++) {
            float side = 2F * i / (radii.length - 1) - 1;
            radii[i] = radius * (0.48F + 1.1F * side * side * side * side);
        }
        paint(Mesh.tube(path, radii, 8, false), pose, buffers, light, colour);
    }

    /** Un paquet de pate qui pend sans jamais se detacher. */
    static void glob(PoseStack pose, MultiBufferSource buffers, int light, int colour, float x, float y, float z,
                     float radius, float length, float age, int seed) {
        float stretch = length * (0.8F + 0.2F * Mth.sin(age * 0.18F + seed * 2.1F));
        float[] profile = {1.8F, 1.25F, 0.95F, 0.9F, 1.05F, 1.15F, 0.85F, 0};
        float[] radii = new float[profile.length];
        for (int i = 0; i < radii.length; i++) radii[i] = profile[i] * radius;
        Vector3f[] path = Mesh.curve(v(x, y, z), v(x, y - stretch * 0.55F, z), v(x, y - stretch, z), profile.length - 1);
        paint(Mesh.tube(path, radii, 9, false), pose, buffers, light, colour);
    }

    /** Un bourrelet de pate lourde tout autour de l'axe z. */
    static void ring(PoseStack pose, MultiBufferSource buffers, int light, int colour, float radius, float thickness,
                     float age, int seed) {
        int points = 33;
        Vector3f[] path = new Vector3f[points];
        float[] radii = new float[points];
        for (int i = 0; i < points; i++) {
            float a = i * Mth.TWO_PI / (points - 1);
            float r = radius * (1 + 0.05F * Mth.sin(3 * a + seed + age * 0.12F));
            path[i] = v(Mth.cos(a) * r, Mth.sin(a) * r, thickness * 0.2F * Mth.sin(3 * a + seed));
            radii[i] = thickness * (1 + 0.17F * Mth.sin(2 * a + seed * 1.7F + age * 0.14F) + 0.07F * Mth.sin(5 * a - age * 0.2F));
        }
        paint(Mesh.goo(path, radii, 14, 0.025F, age * 0.15F), pose, buffers, light, colour);
    }

    /** Le col blanc d'ou sort le poing : il colle a l'avant-bras par des fils de pate. */
    private static void collar(PoseStack pose, MultiBufferSource buffers, int light, float age) {
        pose.pushPose();
        pose.translate(0, -0.01F, -0.6F);
        ring(pose, buffers, light, CREAM, 0.24F, 0.15F, age, 2);
        for (int i = 0; i < 5; i++) {
            float a = i * Mth.TWO_PI / 5 + 0.9F;
            float c = Mth.cos(a), s = Mth.sin(a);
            strand(pose, buffers, light, CREAM, v(c * 0.3F, s * 0.3F, 0.02F),
                    v(c * 0.2F, s * 0.19F, 0.3F + (i % 3) * 0.13F), 0.045F, 0.05F, age, i);
        }
        glob(pose, buffers, light, CREAM, 0.05F, -0.3F, 0, 0.08F, 0.24F, age, 1);
        pose.popPose();
    }

    /** Le poing de mochi tourne vers +z : noir et brillant avec le fluide, blanc et pateux sans. */
    static void mochiFist(PoseStack pose, MultiBufferSource buffers, int light, boolean haki, float age) {
        int colour = haki ? INK : CREAM;
        float soft = haki ? 0.02F : 0.07F;
        paint(Mesh.lump(0.31F, 0.27F, 0.25F, soft, age * 0.14F), pose, buffers, light, colour);
        Vector3f[] forearm = Mesh.curve(v(0, -0.04F, -0.8F), v(0, -0.02F, -0.4F), v(0, 0, -0.05F), 8);
        paint(Mesh.goo(forearm, Mesh.taper(9, 0.17F, 0.24F), 12, soft * 0.7F, age * 0.12F), pose, buffers, light, colour);
        for (int i = 0; i < 4; i++) {
            paint(Mesh.goo(finger(i), Mesh.taper(11, 0.09F, 0.072F), 9, soft * 0.6F, age * 0.12F + i), pose, buffers, light, colour);
        }
        paint(Mesh.goo(thumb(), Mesh.taper(9, 0.115F, 0.075F), 9, soft * 0.6F, age * 0.12F), pose, buffers, light, colour);
        if (haki) {
            // les reflets sur les phalanges et le long du bras
            for (int i = 0; i < 4; i++) {
                Vector3f top = finger(i)[4];
                pose.pushPose();
                pose.translate(top.x - 0.02F, top.y + 0.082F, top.z);
                pose.scale(0.026F, 0.014F, 0.048F);
                Shapes.shine(BEAD, pose, buffers, GLOSS);
                pose.popPose();
            }
            Shapes.stroke(Shapes.glow(buffers), pose.last(), v(-0.13F, 0.16F, -0.45F), v(-0.19F, 0.2F, -0.02F), 0.045F, GLOSS);
        } else {
            // la main reste engluee : des fils entre les doigts et la paume
            strand(pose, buffers, light, colour, v(-0.19F, -0.11F, 0.24F), v(-0.24F, -0.16F, -0.2F), 0.035F, 0.09F, age, 3);
            strand(pose, buffers, light, colour, v(0.06F, -0.12F, 0.25F), v(0.02F, -0.22F, -0.3F), 0.03F, 0.11F, age, 8);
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

    /** La vague : une masse de pate qui se traine, ses pointes reliees par des fils. */
    static void wave(PoseStack pose, MultiBufferSource buffers, int light, int colour, float age) {
        // profil (z, y), du sommet vers l'avant, le dessous puis l'arriere
        float[][] profile = {{0.05F, 0.85F}, {0.48F, 0.78F}, {0.7F, 0.52F}, {0.62F, 0.26F}, {0.86F, 0.08F}, {0.75F, 0},
                {-0.4F, 0}, {-1.5F, 0}, {-1.05F, 0.14F}, {-0.6F, 0.4F}, {-0.32F, 0.68F}};
        int slices = 37;
        Vector3f[][] rings = new Vector3f[slices][profile.length];
        for (int i = 0; i < slices; i++) {
            float x = -2.9F + i * 5.8F / (slices - 1);
            float end = i == 0 || i == slices - 1 ? 0.05F : Mth.sqrt(Math.max(0.05F, 1 - x * x / 9.3F));
            float height = end * (1 + 0.2F * Mth.sin(age * 0.25F + x * 2.6F) + 0.08F * Mth.sin(x * 5.3F - age * 0.3F));
            for (int k = 0; k < profile.length; k++) {
                float ripple = 0.025F * Mth.sin(x * 7 + k * 1.7F + age * 0.2F);
                rings[i][k] = v(x, profile[k][1] * height + 0.02F, (profile[k][0] + ripple) * (0.5F + end * 0.6F));
            }
        }
        paint(Mesh.loft(rings, false, 1, 6), pose, buffers, light, colour);
        Vector3f before = null;
        for (int i = 0; i < 6; i++) {
            float x = -2.25F + i * 0.9F;
            float end = Mth.sqrt(Math.max(0.05F, 1 - x * x / 9.3F));
            float beat = Mth.sin(age * 0.2F + i * 2.3F);
            float top = end * (1.22F + 0.14F * beat + (i % 3) * 0.12F);
            Vector3f tip = v(x + 0.12F * beat, top, 0.22F);
            peak(pose, buffers, light, colour, v(x, end * 0.6F, 0), v(x, top * 0.95F, 0), tip, 0.13F * end);
            if (before != null) strand(pose, buffers, light, colour, before, tip, 0.06F, 0.3F, age, i);
            // et des fils qui collent au sol devant la vague
            strand(pose, buffers, light, colour, v(x + 0.3F, end * 0.55F, 0.45F), v(x + 0.45F, 0.03F, 1.25F), 0.05F, 0.08F, age, i + 9);
            before = tip;
        }
    }

    /** Des attaches de pate entre une masse (au centre, a la hauteur donnee) et le sol tout autour. */
    static void stick(PoseStack pose, MultiBufferSource buffers, int light, int colour, float radius, float height, float age) {
        for (int i = 0; i < 9; i++) {
            float a = i * Mth.TWO_PI / 9 + 0.25F * Mth.sin(i * 5.3F);
            float c = Mth.cos(a), s = Mth.sin(a);
            float out = radius * (1.45F + 0.25F * Mth.sin(i * 3.1F));
            strand(pose, buffers, light, colour, v(c * radius * 0.6F, height * (0.7F + 0.3F * (i % 3) / 2F), s * radius * 0.6F),
                    v(c * out, 0.03F, s * out), 0.085F, 0.12F, age, i);
        }
    }

    private MochiModels() {}
}
