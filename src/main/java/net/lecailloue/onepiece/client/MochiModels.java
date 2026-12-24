package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Le poing lisse des tenebres. (Les poings de mochi sont des modeles : voir MochiRenderer.) */
final class MochiModels {
    private static final Mesh PALM = Mesh.ball(0.3F, 0.27F, 0.24F, 9, 0.04F, 3, false);
    private static final Mesh WRIST = Mesh.cone(v(0, -0.02F, -0.42F), v(0, 0, -0.08F), 0.15F, 0.23F, 12, false);
    private static final Mesh[] FINGERS = fingers();
    private static final Mesh THUMB = Mesh.tube(thumb(), Mesh.taper(9, 0.11F, 0.07F), 10, false);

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

    /** Poing lisse tourne vers +z, pour les tenebres. */
    static void fist(PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light) {
        Shapes.solid(PALM, pose, buffers, texture, light);
        Shapes.solid(WRIST, pose, buffers, texture, light);
        for (Mesh finger : FINGERS) Shapes.solid(finger, pose, buffers, texture, light);
        Shapes.solid(THUMB, pose, buffers, texture, light);
    }

    private MochiModels() {}
}
