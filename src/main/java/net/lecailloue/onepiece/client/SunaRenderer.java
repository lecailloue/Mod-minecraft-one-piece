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
    /** La tornade : un entonnoir de rayon 1 et de hauteur 1, avec des cotes qui tournent. */
    private static final Mesh[] FUNNEL = {funnel(0), funnel(2)};
    /** Un ruban qui s'enroule autour de l'entonnoir en montant. */
    private static final Mesh COIL = coil();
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

    static float funnelRadius(float t) { return 0.2F + 0.8F * (float) Math.pow(Mth.clamp(t, 0, 1), 1.5); }

    private static Mesh funnel(int seed) {
        int heights = 32, around = 16;
        Vector3f[][] rings = new Vector3f[heights + 1][around];
        for (int i = 0; i <= heights; i++) {
            float t = i / (float) heights, r = funnelRadius(t);
            float cx = 0.05F * Mth.sin(t * 7 + seed) * t, cz = 0.05F * Mth.cos(t * 5 + seed) * t;
            for (int k = 0; k < around; k++) {
                float a = -k * Mth.TWO_PI / around - t * 2.4F;
                float ridge = 1 + 0.15F * Mth.sin(4 * a + t * 5 + seed);
                rings[i][k] = v(cx + Mth.cos(a) * r * ridge, t, cz + Mth.sin(a) * r * ridge);
            }
        }
        return Mesh.loft(rings, false, 4, 10);
    }

    private static Mesh coil() {
        int steps = 90;
        Vector3f[] path = new Vector3f[steps + 1];
        float[] radius = new float[steps + 1];
        for (int i = 0; i <= steps; i++) {
            float t = i / (float) steps, a = t * Mth.TWO_PI * 4F, r = funnelRadius(t) * 1.04F;
            path[i] = v(Mth.cos(a) * r, t, Mth.sin(a) * r);
            radius[i] = 0.016F * Mth.sin(Mth.PI * Mth.clamp(t * 1.1F, 0, 1));
        }
        return Mesh.tube(path, radius, 5, false);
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
            case TORNADO -> tornado(pose, buffers, light, age);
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

    /** Une vraie tornade : un entonnoir haut et etroit en bas, un nuage sombre au sommet, des debris qui tournent. */
    private static void tornado(PoseStack pose, MultiBufferSource buffers, int light, float age) {
        float grow = Mth.clamp(age / 24F, 0.08F, 1) * Mth.clamp((SunaEntity.TORNADO_TIME - age) / 14F, 0, 1);
        float height = (float) SunaEntity.TORNADO_HEIGHT * grow, wide = Mth.sqrt(grow);
        float top = (float) SunaEntity.tornadoRadius(SunaEntity.TORNADO_HEIGHT) * wide;
        var glow = Shapes.glow(buffers);
        // l'entonnoir : un coeur plein, deux voiles transparents qui tournent en sens inverse
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-age * 28));
        pose.scale(top * 0.78F, height, top * 0.78F);
        sand(FUNNEL[0], pose, buffers, light);
        pose.popPose();
        for (int i = 0; i < 2; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees((i == 0 ? 1 : -1) * age * (17 + 9 * i) + i * 40));
            float s = top * (1.0F + 0.3F * i);
            pose.scale(s, height, s);
            Shapes.shine(FUNNEL[1], pose, buffers, i == 0 ? 0x70C8A060 : 0x38D8B878);
            pose.popPose();
        }
        // des rubans de sable qui s'enroulent
        for (int i = 0; i < 4; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(-age * (34 + 5 * i) + i * 90));
            pose.scale(top, height, top);
            sand(COIL, pose, buffers, light);
            pose.popPose();
        }
        // les debris : plus ils sont bas, plus ils tournent vite
        for (int i = 0; i < 190; i++) {
            float up = (hash(i) + age * (0.006F + 0.01F * hash(i + 4))) % 1;
            float a = i * 2.39996F - age * (0.7F - 0.4F * up);
            float r = funnelRadius(up) * top * (0.9F + 0.5F * hash(i + 5));
            boolean block = i % 9 == 0;
            grain(pose, buffers, light, Mth.cos(a) * r, up * height, Mth.sin(a) * r, (block ? 0.3F : 0.07F + 0.14F * hash(i + 9)) * wide);
        }
        // la poussiere au pied : un anneau qui s'etale
        Shapes.disc(glow, pose.last(), 7.5F * wide, 0.06F, 0x70C0A058, 0x00C0A058);
        for (int i = 0; i < 70; i++) {
            float a = i * 2.39996F - age * 0.5F, r = (1.5F + 6F * ((hash(i) + age * 0.02F) % 1)) * wide;
            grain(pose, buffers, light, Mth.cos(a) * r, 0.15F + 1.6F * hash(i + 3) * (1 - r / (8 * wide + 0.01F)), Mth.sin(a) * r, 0.1F + 0.18F * hash(i + 7));
        }
        // le nuage sombre au sommet
        pose.pushPose();
        pose.translate(0, height, 0);
        Shapes.disc(glow, pose.last(), top * 1.8F, 0.2F, 0xC0604830, 0x00604830);
        for (int i = 0; i < 7; i++) {
            pose.pushPose();
            float a = i * 2.39996F + age * 0.05F, d = top * 0.9F * (0.3F + 0.7F * hash(i + 60));
            pose.translate(Mth.cos(a) * d, 0.5F + hash(i + 70), Mth.sin(a) * d);
            pose.scale(top * (0.6F + 0.4F * hash(i)), top * 0.28F, top * (0.6F + 0.4F * hash(i + 2)));
            Shapes.shine(GRAIN, pose, buffers, 0xA0705A3A);
            pose.popPose();
        }
        pose.popPose();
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
