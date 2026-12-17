package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GoroEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La foudre d'Ener. */
public class GoroRenderer extends EntityRenderer<GoroEntity> {
    private static final int CORE = 0xFFFFFFFF, INNER = 0x80E0FAFF, OUTER = 0x483C90FF;
    // le loup de foudre, face vers +z
    private static final List<Mesh> BEAST = beast();
    private static final Mesh FRONT_LEG = leg(0.5F), BACK_LEG = leg(-0.6F);
    private static final Mesh BEAST_EYE = Mesh.ball(0.07F, 0.05F, 0.07F, 5, 0, 0, false);

    public GoroRenderer(EntityRendererProvider.Context context) { super(context); }

    private static List<Mesh> beast() {
        List<Mesh> parts = new ArrayList<>();
        // le corps : croupe fine, poitrail large
        parts.add(Mesh.tube(new Vector3f[]{v(0, 0.02F, -1.05F), v(0, 0.05F, -0.6F), v(0, 0, -0.1F), v(0, 0.08F, 0.4F), v(0, 0.3F, 0.75F),
                v(0, 0.48F, 1.0F)}, new float[]{0.1F, 0.32F, 0.25F, 0.46F, 0.3F, 0.24F}, 10, false));
        parts.add(Mesh.ball(0.3F, 0.27F, 0.34F, 8, 0.05F, 4, false).moved(0, 0.55F, 1.12F));
        parts.add(Mesh.cone(v(0, 0.55F, 1.3F), v(0, 0.45F, 1.86F), 0.2F, 0.06F, 9, false));
        parts.add(Mesh.cone(v(0, 0.36F, 1.25F), v(0, 0.2F, 1.72F), 0.12F, 0.02F, 8, false));
        for (int side = -1; side <= 1; side += 2) {
            parts.add(Mesh.horn(v(side * 0.17F, 0.74F, 1.05F), v(side * 0.34F, 1.15F, 0.95F), v(side * 0.3F, 1.3F, 0.55F), 0.13F, 7));
        }
        for (int i = 0; i < 5; i++) {
            float z = 0.75F - i * 0.32F;
            parts.add(Mesh.horn(v(0, 0.45F - i * 0.04F, z), v(0, 0.85F - i * 0.06F, z - 0.15F), v(0, 0.88F - i * 0.08F, z - 0.55F), 0.1F, 6));
        }
        parts.add(Mesh.horn(v(0, 0.05F, -1.0F), v(0, 0.15F, -1.9F), v(0, 0.85F, -2.2F), 0.16F, 8));
        return parts;
    }

    private static Mesh leg(float z) {
        return Mesh.tube(new Vector3f[]{v(0, 0, 0), v(0, -0.36F, z < 0 ? -0.2F : 0.08F), v(0, -0.68F, z < 0 ? 0.02F : 0),
                v(0, -0.74F, 0.2F)}, new float[]{0.17F, 0.09F, 0.065F, 0.03F}, 8, false);
    }

    /** Un eclair brise et continu : un halo bleu autour d'un coeur blanc. */
    static void lightning(PoseStack pose, MultiBufferSource buffers, Vector3f from, Vector3f to, float width, int seed,
                          float jag, float strength) {
        float length = from.distance(to);
        if (length < 0.05F || strength <= 0) return;
        int pieces = Math.max(4, Math.min(32, (int) (length / 1.1F)));
        // les deux directions en travers de l'eclair
        Vector3f axis = new Vector3f(to).sub(from).normalize();
        Vector3f side = axis.cross(Math.abs(axis.y) < 0.9F ? v(0, 1, 0) : v(1, 0, 0), new Vector3f()).normalize();
        Vector3f up = axis.cross(side, new Vector3f());
        float swing = Math.min(jag * 1.7F, length * 0.16F);
        Vector3f[] path = new Vector3f[pieces + 1];
        for (int i = 0; i <= pieces; i++) {
            path[i] = new Vector3f(from).lerp(to, i / (float) pieces);
            if (i > 0 && i < pieces) {
                // en zigzag : un coup d'un cote, un coup de l'autre
                float zig = (i % 2 == 0 ? -1 : 1) * swing * (0.25F + 0.75F * hash(seed + i * 3));
                path[i].add(new Vector3f(side).mul(zig)).add(new Vector3f(up).mul((hash(seed + i * 3 + 1) - 0.5F) * swing * 1.6F));
            }
        }
        Shapes.shine(Mesh.tube(path, Mesh.taper(pieces + 1, width * 0.72F, width * 0.4F), 4, false), pose, buffers, fade(CORE, strength));
        Shapes.shine(Mesh.tube(path, Mesh.taper(pieces + 1, width, width * 0.55F), 4, false), pose, buffers, fade(INNER, strength * 0.7F));
        Shapes.shine(Mesh.tube(path, Mesh.taper(pieces + 1, width * 1.8F, width * 0.8F), 4, false), pose, buffers, fade(OUTER, strength));
        // des petites branches
        for (int i = 2; i < pieces; i += 3) {
            Vector3f end = new Vector3f(path[i]).add((hash(seed + i * 7) - 0.5F) * jag * 4, (hash(seed + i * 7 + 1) - 0.5F) * jag * 4,
                    (hash(seed + i * 7 + 2) - 0.5F) * jag * 4);
            Vector3f middle = new Vector3f(path[i]).lerp(end, 0.5F).add(0, jag * 0.4F, 0);
            Shapes.shine(Mesh.tube(new Vector3f[]{path[i], middle, end}, new float[]{width * 0.4F, width * 0.25F, 0}, 4, false),
                    pose, buffers, fade(INNER, strength));
        }
    }

    @Override
    public void render(GoroEntity goro, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = goro.tickCount + partialTick;
        // la foudre change de forme tous les deux ticks
        int seed = goro.getId() * 31 + (int) (age / 2) * 101;
        pose.pushPose();
        switch (goro.kind()) {
            case BOLT -> {
                orient(goro, pose);
                float left = Mth.clamp((GoroEntity.BOLT_TIME + 1 - age) / 5, 0, 1);
                boolean big = goro.aux() == 1;
                for (int i = 0; i < (big ? 3 : 1); i++) {
                    lightning(pose, buffers, v(0, 0, 0), v(0, 0, goro.value()), big ? 0.24F : 0.15F, seed + i * 977,
                            big ? 1.3F : 0.6F, left);
                }
                // pas de boule quand c'est lui qui arrive au bout
                if (!big) orb(pose, buffers, 0, 0, goro.value(), 0.35F * left, 0xB0C8F4FF);
            }
            case RAIJU -> {
                orient(goro, pose);
                float grow = Mth.clamp(age / 5, 0.3F, 1) * 1.35F;
                pose.scale(grow, grow, grow);
                beast(pose, buffers, age, seed);
            }
            case THOR -> thor(pose, buffers, age, seed);
            case STORM -> storm(pose, buffers, age);
        }
        pose.popPose();
        super.render(goro, yaw, partialTick, pose, buffers, light);
    }

    private static void orient(GoroEntity goro, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-goro.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(goro.getXRot()));
    }

    private static void beast(PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        for (Mesh part : BEAST) Shapes.shine(part, pose, buffers, 0xE070C8FF);
        for (int i = 0; i < 4; i++) {
            boolean front = i < 2;
            int side = i % 2 == 0 ? -1 : 1;
            pose.pushPose();
            pose.translate(side * 0.3F, -0.05F, front ? 0.45F : -0.65F);
            // au galop
            pose.mulPose(Axis.XP.rotationDegrees(Mth.sin(age * 0.9F + (front ? 0 : 2.4F) + side * 0.4F) * 45));
            Shapes.shine(front ? FRONT_LEG : BACK_LEG, pose, buffers, 0xE070C8FF);
            pose.popPose();
        }
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.22F, 0.65F, 1.33F);
            Shapes.shine(BEAST_EYE, pose, buffers, CORE);
            pose.popPose();
        }
        // l'echine blanche et les arcs qui crepitent
        lightning(pose, buffers, v(0, 0.1F, -1.0F), v(0, 0.5F, 1.0F), 0.12F, seed, 0.3F, 1);
        for (int i = 0; i < 5; i++) {
            Vector3f from = v(0, 0.1F, -0.9F + i * 0.45F);
            lightning(pose, buffers, from, new Vector3f(around(i * 3 + 1, 17)).mul(1.1F).add(from), 0.05F, seed + i * 53, 0.35F, 0.9F);
        }
    }

    private static void thor(PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        var glow = Shapes.glow(buffers);
        float radius = (float) GoroEntity.THOR_RADIUS;
        float since = age - GoroEntity.THOR_WARNING;
        if (since < 0) {
            // le ciel previent
            float near = age / GoroEntity.THOR_WARNING;
            Shapes.ring(glow, pose.last(), radius * (1.4F - 0.4F * near), 0.25F, 0.5F, 0.05F, 0xD080E0FF);
            Shapes.disc(glow, pose.last(), radius * near, 0.04F, 0xA0E0F8FF, 0x302870FF);
            lightning(pose, buffers, v(0, 30, 0), v(0, 0.1F, 0), 0.08F * near + 0.02F, seed, 1.2F, near);
            return;
        }
        float left = Mth.clamp((GoroEntity.THOR_TIME - age) / 10, 0, 1);
        float wide = Mth.clamp(since / 2, 0.15F, 1) * (0.35F + 0.65F * left);
        float[][] shells = {{1.3F, 0xF8}, {2.1F, 0x60}, {3.2F, 0x28}};
        int[] colors = {0xFFFFFF, 0x90E8FF, 0x3888FF};
        for (int i = 0; i < 3; i++) {
            pose.pushPose();
            float breathe = 1 + 0.1F * Mth.sin(age * 2.3F + i * 2);
            pose.scale(shells[i][0] * wide * breathe, 36, shells[i][0] * wide * breathe);
            Shapes.shine(COLUMN, pose, buffers, fade((int) shells[i][1] << 24 | colors[i], left * 1.5F));
            pose.popPose();
        }
        for (int i = 0; i < 4; i++) {
            float a = i * Mth.TWO_PI / 4 + age * 0.9F, far = 2.6F * wide;
            lightning(pose, buffers, v(Mth.cos(a) * far, 26, Mth.sin(a) * far), v(Mth.cos(a + 0.8F) * far, 0, Mth.sin(a + 0.8F) * far),
                    0.2F, seed + i * 331, 1.5F, left);
        }
        for (int i = 0; i < 6; i++) {
            float a = i * Mth.TWO_PI / 6 + age * 0.5F;
            lightning(pose, buffers, v(Mth.cos(a) * radius * wide, 22, Mth.sin(a) * radius * wide),
                    v(Mth.cos(a + 1.3F) * radius * 0.9F, 0, Mth.sin(a + 1.3F) * radius * 0.9F), 0.12F, seed + i * 211, 2, left);
        }
        // la foudre court sur le sol
        for (int i = 0; i < 9; i++) {
            float a = i * Mth.TWO_PI / 9 + hash(i) * 0.5F, far = radius * (0.9F + since * 0.12F + hash(i + 4) * 0.5F);
            lightning(pose, buffers, v(0, 0.15F, 0), v(Mth.cos(a) * far, 0.1F, Mth.sin(a) * far), 0.09F, seed + i * 89, 0.7F, left);
        }
        Shapes.ring(glow, pose.last(), 1 + since * 0.7F, 0.5F, 0.6F, 0.06F, fade(0xD0A0ECFF, 1 - since / 14));
    }

    /** Un ciel d'orage au-dessus de sa tete. */
    private static void storm(PoseStack pose, MultiBufferSource buffers, float age) {
        float left = Mth.clamp((GoroEntity.STORM_TIME - age) / 10, 0, 1) * Mth.clamp(age / 8, 0, 1);
        float radius = (float) GoroEntity.STORM_RADIUS;
        for (int i = 0; i < 44; i++) {
            float r = radius * Mth.sqrt((i + 0.5F) / 44), a = i * 2.39996F + age * 0.015F;
            pose.pushPose();
            pose.translate(Mth.cos(a) * r, 16 + hash(i) * 1.2F + 0.2F * Mth.sin(age * 0.1F + i), Mth.sin(a) * r);
            float size = 2.4F + 1.6F * hash(i + 2);
            pose.scale(size, size * 0.45F, size);
            Shapes.shine(ORB, pose, buffers, fade(i % 5 == 0 ? 0xC05060A0 : 0xD0262C44, left));
            pose.popPose();
        }
        Shapes.ring(Shapes.glow(buffers), pose.last(), radius, 0.2F, 0.3F, 0.05F, fade(0xA080D0FF, left));
    }

    @Override
    public ResourceLocation getTextureLocation(GoroEntity goro) { return Shapes.PLAIN; }
}
