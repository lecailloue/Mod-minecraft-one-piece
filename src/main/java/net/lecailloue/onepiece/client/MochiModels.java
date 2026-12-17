package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les modeles 3D partages : le poing (mochi et tenebres) et les pieces du mochi. */
final class MochiModels {
    private static final Mesh PALM = Mesh.ball(0.3F, 0.27F, 0.24F, 9, 0.04F, 3, false);
    private static final Mesh WRIST = Mesh.cone(v(0, -0.02F, -0.42F), v(0, 0, -0.08F), 0.15F, 0.23F, 12, false);
    private static final Mesh[] FINGERS = fingers();
    private static final Mesh THUMB = Mesh.tube(Mesh.curve(v(0.25F, -0.1F, -0.02F), v(0.34F, -0.16F, 0.3F), v(0.06F, -0.14F, 0.33F), 8),
            Mesh.taper(9, 0.11F, 0.07F), 10, false);

    static final Mesh DONUT = Mesh.torus(0.75F, 0.27F, 36, 14);
    static final Mesh BIG_RING = Mesh.torus(0.92F, 0.2F, 36, 12);
    static final Mesh SMALL_RING = Mesh.torus(0.28F, 0.08F, 24, 8);
    static final Mesh BODY = Mesh.ball(0.24F, 0.24F, 0.36F, 10, 0.05F, 5, false);
    static final Mesh SHAFT = Mesh.cone(v(0, 0, -0.1F), v(0, 0, 0.95F), 0.08F, 0.06F, 8, true);
    static final Mesh PRONG = Mesh.cone(v(0, 0, 0.75F), v(0, 0, 1.6F), 0.1F, 0, 8, true);
    static final Mesh GUARD = Mesh.tube(Mesh.curve(v(-0.4F, 0, 1.02F), v(0, 0, 0.55F), v(0.4F, 0, 1.02F), 10),
            Mesh.taper(11, 0.055F, 0.055F), 8, true);
    static final Mesh SIDE_PRONG = Mesh.cone(v(0, 0, 0.95F), v(0, 0, 1.45F), 0.075F, 0, 8, true);
    static final Mesh DRILL = Mesh.cone(v(0, 0, -0.45F), v(0, 0, 0.9F), 0.36F, 0, 8, true);
    static final Mesh SPIKE = Mesh.cone(v(0, 1.02F, 0), v(0, 1.7F, 0), 0.12F, 0, 8, true);

    private static Mesh[] fingers() {
        Mesh[] meshes = new Mesh[4];
        for (int i = 0; i < 4; i++) {
            float x = -0.195F + i * 0.13F;
            // chaque doigt part du dessus, passe devant et se replie
            meshes[i] = Mesh.tube(Mesh.curve(v(x, 0.17F, 0.05F), v(x * 1.05F, 0.2F, 0.44F), v(x, -0.12F, 0.24F), 10),
                    Mesh.taper(11, 0.085F, 0.068F), 10, false);
        }
        return meshes;
    }

    /** Poing ferme tourne vers +z. */
    static void fist(PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light) {
        Shapes.solid(PALM, pose, buffers, texture, light);
        Shapes.solid(WRIST, pose, buffers, texture, light);
        for (Mesh finger : FINGERS) Shapes.solid(finger, pose, buffers, texture, light);
        Shapes.solid(THUMB, pose, buffers, texture, light);
    }

    /** La vague : une seule surface qui se souleve et se recourbe vers l'avant. */
    static Mesh wave(float age) {
        // profil (z, y), du sommet vers l'avant, le dessous puis l'arriere
        float[][] profile = {{0.05F, 1F}, {0.55F, 0.92F}, {0.75F, 0.62F}, {0.52F, 0.66F}, {0.45F, 0.3F}, {0.62F, 0},
                {-0.4F, 0}, {-1.5F, 0}, {-1.0F, 0.14F}, {-0.55F, 0.42F}, {-0.3F, 0.74F}};
        int slices = 25;
        Vector3f[][] rings = new Vector3f[slices][profile.length];
        for (int i = 0; i < slices; i++) {
            float x = -2.9F + i * 5.8F / (slices - 1);
            float end = i == 0 || i == slices - 1 ? 0.05F : Mth.sqrt(Math.max(0.05F, 1 - x * x / 9.3F));
            float height = end * (1.05F + 0.28F * Mth.sin(age * 0.7F + x * 2.6F));
            for (int k = 0; k < profile.length; k++) {
                rings[i][k] = v(x, profile[k][1] * height + 0.02F, profile[k][0] * (0.5F + end * 0.6F));
            }
        }
        return Mesh.loft(rings, false, 1, 6);
    }

    private MochiModels() {}
}
