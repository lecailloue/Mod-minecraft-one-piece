package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MaguEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** Le magma d'Akainu. */
public class MaguRenderer extends EntityRenderer<MaguEntity> {
    private static final int OUTER = 0x60501008, MIDDLE = 0x98E03400, CORE = 0xF0FFB030;
    // la gueule du chien, face vers +z
    private static final List<Mesh> SKULL = List.of(
            Mesh.ball(0.44F, 0.4F, 0.46F, 10, 0.07F, 9, false),
            Mesh.tube(new org.joml.Vector3f[]{v(0, 0.04F, 0.28F), v(0, 0.06F, 0.68F), v(0, 0.02F, 1.02F)},
                    new float[]{0.29F, 0.21F, 0.17F}, 10, false),
            Mesh.ball(0.17F, 0.15F, 0.14F, 7, 0, 0, false).moved(0, 0.04F, 1.04F),
            Mesh.horn(v(-0.24F, 0.26F, -0.02F), v(-0.42F, 0.68F, -0.1F), v(-0.34F, 0.86F, -0.48F), 0.15F, 8),
            Mesh.horn(v(0.24F, 0.26F, -0.02F), v(0.42F, 0.68F, -0.1F), v(0.34F, 0.86F, -0.48F), 0.15F, 8),
            Mesh.tube(new org.joml.Vector3f[]{v(-0.3F, 0.22F, 0.3F), v(-0.1F, 0.2F, 0.45F), v(0, 0.14F, 0.5F)},
                    new float[]{0.06F, 0.09F, 0.06F}, 7, false),
            Mesh.tube(new org.joml.Vector3f[]{v(0.3F, 0.22F, 0.3F), v(0.1F, 0.2F, 0.45F), v(0, 0.14F, 0.5F)},
                    new float[]{0.06F, 0.09F, 0.06F}, 7, false),
            Mesh.cone(v(0, 0, -0.2F), v(0, -0.08F, -1.3F), 0.36F, 0.08F, 10, false));
    private static final Mesh JAW = Mesh.tube(new org.joml.Vector3f[]{v(0, -0.18F, 0.15F), v(0, -0.26F, 0.55F), v(0, -0.24F, 0.93F)},
            new float[]{0.22F, 0.14F, 0.09F}, 10, false);
    private static final List<Mesh> UPPER_TEETH = teeth(-0.1F, -1), LOWER_TEETH = teeth(-0.15F, 1);

    public MaguRenderer(EntityRendererProvider.Context context) { super(context); }

    private static List<Mesh> teeth(float y, int way) {
        List<Mesh> teeth = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            float z = 0.5F + i * 0.15F, x = 0.17F - i * 0.026F, long_ = i == 3 ? 0.24F : 0.13F;
            for (int side = -1; side <= 1; side += 2) {
                teeth.add(Mesh.cone(v(side * x, y, z), v(side * x * 0.9F, y + way * long_, z + 0.02F), 0.04F, 0, 6, true));
            }
        }
        return teeth;
    }

    @Override
    public void render(MaguEntity magma, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = magma.tickCount + partialTick;
        pose.pushPose();
        if (magma.bursting()) {
            float since = age - magma.value();
            float radius = switch (magma.kind()) {
                case FIST -> 4.5F;
                case METEOR -> 3;
                default -> 2.8F;
            };
            burst(pose, buffers, radius, since / MaguEntity.BURST, OUTER, MIDDLE, CORE);
            if (magma.kind() == MaguEntity.Kind.METEOR) pool(pose, buffers, since);
        } else {
            switch (magma.kind()) {
                case FIST -> {
                    orient(magma, pose);
                    float grow = Mth.clamp(age / 5, 0.3F, 1) * 3;
                    pose.scale(grow, grow, grow);
                    fist(pose, buffers, age);
                }
                case MEIGO -> {
                    orient(magma, pose);
                    // le poing part en avant d'un coup sec
                    pose.translate(0, 0, -1.3F + 1.5F * Mth.clamp(age / 4, 0, 1));
                    pose.scale(1.9F, 1.9F, 1.9F);
                    fist(pose, buffers, age);
                    if (age > 4) {
                        float done = (age - 4) / 6;
                        pose.translate(0, 0, 0.7F);
                        pose.mulPose(Axis.XP.rotationDegrees(90));
                        Shapes.ring(Shapes.glow(buffers), pose.last(), 0.5F + done, 0.14F, 0.2F, 0, fade(CORE, 1 - done));
                    }
                }
                case HOUND -> {
                    orient(magma, pose);
                    float grow = Mth.clamp(age / 5, 0.3F, 1) * 1.6F;
                    pose.scale(grow, grow, grow);
                    hound(pose, buffers, age);
                }
                case METEOR -> {
                    // pas encore parti
                    if (age >= magma.aux()) {
                        orient(magma, pose);
                        pose.scale(1.7F, 1.7F, 1.7F);
                        fist(pose, buffers, age);
                    }
                }
            }
        }
        pose.popPose();
        super.render(magma, yaw, partialTick, pose, buffers, light);
    }

    private static void orient(MaguEntity magma, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-magma.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(magma.getXRot()));
    }

    private static void fist(PoseStack pose, MultiBufferSource buffers, float age) {
        fistModel(pose, buffers, MAGMA);
        fistGlow(pose, buffers, 0x38FF5000);
        pose.pushPose();
        pose.translate(0, 0, -0.75F);
        trail(pose, buffers, 0.28F, 1.5F, 18, age, OUTER, MIDDLE, CORE);
        pose.popPose();
    }

    private static void hound(PoseStack pose, MultiBufferSource buffers, float age) {
        for (Mesh part : SKULL) Shapes.tinted(part, pose, buffers, MAGMA, BRIGHT, 0xFFFFFFFF);
        for (Mesh tooth : UPPER_TEETH) Shapes.shine(tooth, pose, buffers, 0xFFFFF0B0);
        for (int side = -1; side <= 1; side += 2) {
            orb(pose, buffers, side * 0.22F, 0.13F, 0.37F, 0.07F, 0xFFFFF8C0);
            orb(pose, buffers, side * 0.22F, 0.13F, 0.37F, 0.13F, 0x70FF9010);
        }
        // la machoire claque
        pose.pushPose();
        pose.translate(0, -0.15F, 0.15F);
        pose.mulPose(Axis.XP.rotationDegrees(24 + 18 * Mth.sin(age * 0.8F)));
        pose.translate(0, 0.15F, -0.15F);
        Shapes.tinted(JAW, pose, buffers, MAGMA, BRIGHT, 0xFFFFFFFF);
        for (Mesh tooth : LOWER_TEETH) Shapes.shine(tooth, pose, buffers, 0xFFFFF0B0);
        pose.popPose();
        // la criniere de flammes
        for (int i = 0; i < 24; i++) {
            float a = i * Mth.TWO_PI / 12 + (i / 12) * 0.26F;
            float back = -0.15F - (i / 12) * 0.35F;
            flame(pose, buffers, v(Mth.cos(a) * 0.34F, Mth.sin(a) * 0.32F, back), v(Mth.cos(a) * 0.5F, Mth.sin(a) * 0.5F, -1),
                    0.8F + 0.5F * hash(i), 0.9F, i % 3 == 0 ? CORE : MIDDLE, age, i);
        }
        pose.pushPose();
        pose.translate(0, 0, -0.8F);
        trail(pose, buffers, 0.35F, 2.2F, 18, age, OUTER, MIDDLE, CORE);
        pose.popPose();
    }

    /** La flaque de lave au sol. */
    private static void pool(PoseStack pose, MultiBufferSource buffers, float since) {
        float size = 1.6F * Mth.clamp(since / 5, 0, 1) * Mth.clamp((MaguEntity.POOL_TIME - since) / 12, 0, 1);
        if (size <= 0.05F) return;
        pose.pushPose();
        pose.scale(size, 0.09F, size);
        Shapes.tinted(ORB, pose, buffers, MAGMA, BRIGHT, 0xFFFFFFFF);
        pose.popPose();
        Shapes.ring(Shapes.glow(buffers), pose.last(), size, 0.2F, 0.25F, 0.02F, 0xA0FF6000);
    }

    @Override
    public ResourceLocation getTextureLocation(MaguEntity magma) { return MAGMA; }
}
