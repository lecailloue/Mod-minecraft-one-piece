package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MeraEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** Le feu d'Ace. */
public class MeraRenderer extends EntityRenderer<MeraEntity> {
    private static final int OUTER = 0x90F03000, MIDDLE = 0xB8FF8A10, CORE = 0xE8FFE070;
    private static final Mesh COLUMN = column();

    public MeraRenderer(EntityRendererProvider.Context context) { super(context); }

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

    @Override
    public void render(MeraEntity fire, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = fire.tickCount + partialTick;
        pose.pushPose();
        if (fire.bursting()) {
            float radius = switch (fire.kind()) {
                case SUN -> 7;
                case FIREFLIES -> 4.5F;
                default -> 3;
            };
            burst(pose, buffers, radius, (age - fire.value()) / MeraEntity.BURST, OUTER, MIDDLE, CORE);
        } else {
            switch (fire.kind()) {
                case BULLET -> {
                    // pas encore tiree
                    if (age >= fire.aux()) {
                        orient(fire, pose);
                        pose.pushPose();
                        pose.scale(0.1F, 0.1F, 0.24F);
                        Shapes.shine(ORB, pose, buffers, 0xFFFFF0A0);
                        pose.popPose();
                        orb(pose, buffers, 0, 0, 0, 0.19F, 0x80FF7010);
                        trail(pose, buffers, 0.13F, 1.1F, 6, age, OUTER, MIDDLE, CORE);
                    }
                }
                case FIST -> {
                    orient(fire, pose);
                    float grow = Mth.clamp(age / 4, 0.35F, 1) * 2.3F;
                    pose.scale(grow, grow, grow);
                    fistModel(pose, buffers, FIRE);
                    fistGlow(pose, buffers, 0x60FF6A00);
                    pose.translate(0, 0, -0.25F);
                    trail(pose, buffers, 0.52F, 1.9F, 30, age, OUTER, MIDDLE, 0xC0FFC840);
                }
                case FIREFLIES -> fireflies(fire, age, pose, buffers);
                case PILLAR -> pillar(age, pose, buffers);
                case SUN -> sun(fire, age, pose, buffers);
            }
        }
        pose.popPose();
        super.render(fire, yaw, partialTick, pose, buffers, light);
    }

    private static void orient(MeraEntity fire, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-fire.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(fire.getXRot()));
    }

    /** Elles sortent de ses mains et vont se placer autour de la cible. */
    private static void fireflies(MeraEntity fire, float age, PoseStack pose, MultiBufferSource buffers) {
        Entity owner = fire.level().getEntity(fire.ownerId());
        Vec3 from = owner == null ? Vec3.ZERO : owner.position().add(0, 1.3, 0).subtract(fire.position());
        for (int i = 0; i < 22; i++) {
            Vector3f spot = around(i, 22).mul(0.9F + 2.2F * hash(i));
            float t = Mth.clamp(age / 16 - 0.3F * hash(i + 40), 0, 1);
            t = t * t * (3 - 2 * t);
            float x = Mth.lerp(t, (float) from.x, spot.x) + 0.18F * Mth.sin(age * 0.3F + i);
            float y = Mth.lerp(t, (float) from.y, spot.y) + 0.18F * Mth.sin(age * 0.23F + i * 2);
            float z = Mth.lerp(t, (float) from.z, spot.z) + 0.18F * Mth.cos(age * 0.27F + i);
            // elles gonflent juste avant d'eclater
            float swell = 1 + 1.6F * Mth.clamp((age - MeraEntity.FIREFLY_FUSE + 8) / 8, 0, 1);
            orb(pose, buffers, x, y, z, 0.085F * swell, 0xFFF4FF90);
            orb(pose, buffers, x, y, z, 0.2F * swell, 0x6090F020);
        }
    }

    private static void pillar(float age, PoseStack pose, MultiBufferSource buffers) {
        float rise = Mth.clamp(age / 7, 0, 1), left = Mth.clamp((MeraEntity.PILLAR_TIME - age) / 8, 0, 1);
        float[][] shells = {{3.9F, 7}, {2.8F, 8.5F}, {1.6F, 9.5F}};
        int[] colors = {0x38F03000, 0x40FF8A10, 0x50FFD050};
        for (int i = 0; i < shells.length; i++) {
            pose.pushPose();
            float breathe = 1 + 0.06F * Mth.sin(age * 0.8F + i * 2);
            pose.scale(shells[i][0] * breathe, shells[i][1] * rise, shells[i][0] * breathe);
            Shapes.shine(COLUMN, pose, buffers, fade(colors[i], left));
            pose.popPose();
        }
        for (int i = 0; i < 60; i++) {
            float a = i * 2.39996F + age * 0.22F, r = 0.9F + 2.9F * hash(i);
            float up = (hash(i + 7) + age * 0.07F) % 1;
            Vector3f at = v(Mth.cos(a) * r, up * 7 * rise, Mth.sin(a) * r);
            Vector3f way = v(-Mth.sin(a) * 0.5F, 1, Mth.cos(a) * 0.5F);
            flame(pose, buffers, at, way, (1.4F + 1.4F * hash(i + 3)) * rise, 1.6F * (1 - up * 0.5F),
                    fade(i % 4 == 0 ? CORE : i % 2 == 0 ? MIDDLE : OUTER, left * (1 - up * 0.6F)), age, i);
        }
        Shapes.ring(Shapes.glow(buffers), pose.last(), 4.1F * rise, 0.5F, 0.6F, 0.05F, fade(MIDDLE, left));
    }

    private static void sun(MeraEntity fire, float age, PoseStack pose, MultiBufferSource buffers) {
        float radius = 0.3F + 1.9F * Mth.clamp(age / MeraEntity.SUN_CHARGE, 0, 1);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(age * 7));
        pose.scale(radius, radius, radius);
        Shapes.tinted(ORB, pose, buffers, FIRE, BRIGHT, 0xFFFFFFFF);
        pose.popPose();
        orb(pose, buffers, 0, 0, 0, radius * 1.16F, 0x80FFA010);
        orb(pose, buffers, 0, 0, 0, radius * 1.34F, 0x48FF4800);
        for (int i = 0; i < 46; i++) {
            Vector3f way = around(i, 46);
            // les flammes tournent autour du soleil
            Vector3f lean = new Vector3f(way).add(-way.z * 0.7F, 0.25F, way.x * 0.7F);
            flame(pose, buffers, new Vector3f(way).mul(radius * 0.95F), lean, radius * (0.35F + 0.35F * hash(i)),
                    radius * 0.8F, i % 3 == 0 ? MIDDLE : OUTER, age, i);
        }
        if (fire.aux() == 1) {
            orient(fire, pose);
            trail(pose, buffers, radius * 0.8F, radius * 2.4F, 30, age, OUTER, OUTER, MIDDLE);
        }
    }

    @Override
    public ResourceLocation getTextureLocation(MeraEntity fire) { return FIRE; }
}
