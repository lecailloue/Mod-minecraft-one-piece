package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SunaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** Le sable de Crocodile. */
public class SunaRenderer extends EntityRenderer<SunaEntity> {
    private static final ResourceLocation SAND = OnePieceMod.id("textures/entity/sand.png");
    private static final int WHITE = 0xFFFFFFFF;
    /** Une lame en croissant debout, qui file vers +z, haute de 1. */
    private static final Mesh FIN = Mesh.blade(Mesh.curve(v(0, 0, -0.55F), v(0, 0.35F, 0.55F), v(0, 1, -0.2F), 14), fin(), v(1, 0, 0), 0.14F);
    /** La grande epee, couchee le long de +z, longue de 1. */
    private static final Mesh GREAT = Mesh.blade(new Vector3f[]{v(0, 0, 0.02F), v(0, 0, 0.15F), v(0, 0, 0.8F), v(0, 0, 1)},
            new float[]{0.03F, 0.11F, 0.085F, 0}, v(1, 0, 0), 0.04F);
    /** Un ruban qui monte en s'enroulant, de rayon 1 et de hauteur 1. */
    private static final Mesh SPIRAL = spiral();
    private static final Mesh GRAIN = Mesh.ball(1, 1, 1, 3, 0.25F, 7, true);
    private static final Mesh WISP = Mesh.tube(Mesh.curve(v(0, 0, 0), v(0.3F, 0.15F, -0.6F), v(0, 0, -1.4F), 8),
            Mesh.taper(9, 0.09F, 0), 6, false);

    public SunaRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float[] fin() {
        float[] width = new float[15];
        for (int i = 0; i < width.length; i++) width[i] = 0.24F * Mth.sin(Mth.PI * (0.1F + 0.9F * i / 14F));
        width[14] = 0;
        return width;
    }

    private static Mesh spiral() {
        int steps = 60;
        Vector3f[] path = new Vector3f[steps + 1];
        float[] radius = new float[steps + 1];
        for (int i = 0; i <= steps; i++) {
            float t = i / (float) steps, a = t * Mth.TWO_PI * 2.5F, r = 0.25F + 0.75F * t;
            path[i] = v(Mth.cos(a) * r, t, Mth.sin(a) * r);
            radius[i] = 0.09F * Mth.sin(Mth.PI * t);
        }
        return Mesh.tube(path, radius, 6, false);
    }

    private static void sand(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int light) {
        Shapes.solid(mesh, pose, buffers, SAND, light);
    }

    private static void grain(PoseStack pose, MultiBufferSource buffers, int light, float x, float y, float z, float size) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.scale(size, size, size);
        sand(GRAIN, pose, buffers, light);
        pose.popPose();
    }

    @Override
    public void render(SunaEntity suna, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = suna.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-suna.getYRot()));
        switch (suna.kind()) {
            case SPADA -> {
                float high = 2.8F * Mth.clamp(age / 3, 0.2F, 1) * Mth.clamp((SunaEntity.SPADA_TIME + 1 - age) / 4, 0, 1);
                pose.pushPose();
                pose.scale(high * 0.8F, high, high);
                sand(FIN, pose, buffers, light);
                pose.scale(1.9F, 1.06F, 1.06F);
                Shapes.shine(FIN, pose, buffers, 0x50F0D080);
                pose.popPose();
                for (int i = 0; i < 36; i++) {
                    float back = hash(i) * 3.5F;
                    grain(pose, buffers, light, (hash(i + 3) - 0.5F) * 1.3F, hash(i + 7) * 0.6F * (1 - back / 4), -0.4F - back,
                            0.05F + 0.09F * hash(i + 11));
                }
            }
            case TORNADO -> {
                float grow = Mth.clamp(age / 12, 0.1F, 1) * Mth.clamp((SunaEntity.TORNADO_TIME - age) / 10, 0, 1);
                for (int i = 0; i < 5; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.YP.rotationDegrees(-age * (26 + i * 3) + i * 72));
                    pose.scale((2.4F + 0.3F * i) * grow, (7.2F - 0.5F * i) * grow, (2.4F + 0.3F * i) * grow);
                    sand(SPIRAL, pose, buffers, light);
                    pose.popPose();
                }
                for (int i = 0; i < 130; i++) {
                    float up = (hash(i) + age * 0.012F) % 1, a = i * 2.39996F + age * (0.55F - 0.25F * up);
                    float r = (0.5F + 2.6F * up) * (0.75F + 0.4F * hash(i + 5)) * grow;
                    grain(pose, buffers, light, Mth.cos(a) * r, up * 7 * grow, Mth.sin(a) * r, (0.05F + 0.11F * hash(i + 9)) * grow);
                }
                for (int i = 0; i < 3; i++) {
                    pose.pushPose();
                    pose.scale(1, 7 * grow, 1);
                    float wide = (0.9F + i * 0.8F) * grow;
                    pose.scale(wide, 1, wide);
                    Shapes.shine(COLUMN, pose, buffers, 0x28D8B060);
                    pose.popPose();
                }
            }
            case PIT -> pit(pose, buffers, light, age);
            case GRANDE -> {
                float length = (float) SunaEntity.GRANDE_LENGTH;
                // elle se dresse vers le ciel puis s'abat
                float raise = age < 7 ? -100 * Mth.clamp(age / 6, 0, 1) : -100 * (1 - Mth.clamp((age - 7) / 3, 0, 1));
                float left = Mth.clamp((SunaEntity.GRANDE_TIME - age) / 6, 0, 1);
                pose.translate(0, 0.7F, 0.6F);
                pose.mulPose(Axis.XP.rotationDegrees(raise));
                pose.pushPose();
                pose.scale(length * left, length * left, length);
                sand(GREAT, pose, buffers, light);
                pose.scale(2.2F, 1.12F, 1.02F);
                Shapes.shine(GREAT, pose, buffers, 0x48F0D080);
                pose.popPose();
                for (int i = 0; i < 50; i++) {
                    float z = hash(i) * length;
                    grain(pose, buffers, light, (hash(i + 3) - 0.5F) * 1.2F, (hash(i + 7) - 0.5F) * 2.4F, z, (0.05F + 0.1F * hash(i + 11)) * left);
                }
            }
            case DRAIN -> {
                pose.mulPose(Axis.XP.rotationDegrees(suna.getXRot()));
                float left = Mth.clamp((SunaEntity.DRAIN_TIME - age) / 5, 0, 1);
                for (int i = 0; i < 9; i++) {
                    pose.pushPose();
                    pose.translate(0, 0, 1.6F);
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 40 + age * 24));
                    pose.translate(0.45F, 0, 0);
                    pose.scale(left, left, 1.4F);
                    sand(WISP, pose, buffers, light);
                    pose.popPose();
                }
            }
        }
        pose.popPose();
        super.render(suna, yaw, partialTick, pose, buffers, light);
    }

    /** Un entonnoir de sable qui tourne. */
    private static void pit(PoseStack pose, MultiBufferSource buffers, int light, float age) {
        float size = (float) SunaEntity.PIT_RADIUS * Mth.clamp(age / 10, 0.05F, 1) * Mth.clamp((SunaEntity.PIT_TIME - age) / 12, 0, 1);
        var glow = Shapes.glow(buffers);
        Shapes.disc(glow, pose.last(), size, 0.03F, 0xF0604018, 0xC0D8B868);
        for (int i = 0; i < 6; i++) {
            pose.pushPose();
            pose.translate(0, 0.06F, 0);
            pose.mulPose(Axis.YP.rotationDegrees(age * 7 + i * 60));
            pose.scale(size, 0.14F, size);
            // une branche de la spirale, couchee
            pose.scale(1, 0.02F, 1);
            sand(SPIRAL, pose, buffers, light);
            pose.popPose();
        }
        for (int i = 0; i < 90; i++) {
            float in = (hash(i) + age * 0.008F) % 1, r = (1 - in) * size, a = i * 2.39996F + age * (0.08F + 0.2F * in);
            grain(pose, buffers, light, Mth.cos(a) * r, 0.08F + 0.25F * (1 - in) * hash(i + 2), Mth.sin(a) * r, 0.06F + 0.1F * hash(i + 9));
        }
    }

    @Override
    public ResourceLocation getTextureLocation(SunaEntity suna) { return SAND; }
}
