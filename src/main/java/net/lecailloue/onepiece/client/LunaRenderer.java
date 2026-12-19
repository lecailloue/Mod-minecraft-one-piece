package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.LunaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.hash;
import static net.lecailloue.onepiece.client.Mesh.v;

/** Le fruit de la Lune : fissure du ciel, croissants, grande lame, lune qui tombe et lune rouge. */
public class LunaRenderer extends EntityRenderer<LunaEntity> {
    private static final Mesh BALL = Mesh.ball(1, 1, 1, 14, 0F, 3, false);
    /** La fissure : une ligne brisee d'un bout a l'autre, dans le plan horizontal. */
    private static final Vector3f[] CRACK = crack();

    public LunaRenderer(EntityRendererProvider.Context context) { super(context); }

    private static Vector3f[] crack() {
        Vector3f[] line = new Vector3f[18];
        for (int i = 0; i < line.length; i++) line[i] = v(-26 + i * 52F / (line.length - 1), 0, (hash(i + 200) - 0.5F) * 8);
        return line;
    }

    private static int argb(float alpha, int rgb) { return ((int) (Mth.clamp(alpha, 0, 1) * 255) << 24) | rgb; }

    @Override
    public void render(LunaEntity luna, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = luna.tickCount + partialTick;
        pose.pushPose();
        switch (luna.kind()) {
            case RIFT -> rift(pose, buffers, age);
            case SLASH -> slash(luna, pose, buffers, age);
            case GIANT -> giant(luna, pose, buffers, age);
            case TRAIL -> trail(luna, pose, buffers, age);
            case BLADES -> blades(luna, pose, buffers, age);
            case RAIN -> rain(luna, pose, buffers, age);
            case MOON -> moon(luna, pose, buffers, age);
            case BLOOD -> blood(luna, pose, buffers, age);
            case DASH -> { }
        }
        pose.popPose();
        super.render(luna, yaw, partialTick, pose, buffers, light);
    }

    /** Un croissant debout : sa pointe vers le haut et le bas, son ventre vers l'avant (+z). */
    private static void upright(VertexConsumer consumer, PoseStack pose, float halfWidth, float bend, float thick, float depth, int argb) {
        pose.pushPose();
        pose.mulPose(Axis.ZP.rotationDegrees(90));
        Shapes.crescent(consumer, pose.last(), halfWidth, bend, thick, depth, argb);
        pose.popPose();
    }

    /** Un croissant lumineux lisible de tous les cotes : une couche couchee, une debout, une qui fait face au dos. */
    private static void blade(VertexConsumer consumer, PoseStack pose, float halfWidth, float bend, float thick, float depth, int argb) {
        int weak = (argb & 0xFFFFFF) | ((int) ((argb >>> 24) * 0.7F) << 24);
        Shapes.crescent(consumer, pose.last(), halfWidth, bend, thick, depth, weak);
        upright(consumer, pose, halfWidth, bend, thick, depth, weak);
        pose.pushPose();
        pose.mulPose(Axis.XP.rotationDegrees(-90));
        Shapes.crescent(consumer, pose.last(), halfWidth, bend, thick, depth, argb);
        pose.popPose();
    }

    private static void orient(LunaEntity luna, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-luna.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(luna.getXRot()));
    }

    // ---------------------------------------------------------------- fissure

    private static void rift(PoseStack pose, MultiBufferSource buffers, float age) {
        float grow = Mth.clamp(age / 18F, 0.02F, 1);
        float fade = Mth.clamp((LunaEntity.RIFT_TIME - age) / 30F, 0, 1);
        float k = grow * fade;
        VertexConsumer glow = Shapes.glow(buffers);
        // le vide derriere la fissure
        pose.pushPose();
        pose.scale(grow, 1, 0.16F * grow);
        Shapes.disc(glow, pose.last(), 26, -0.05F, argb(0.95F * fade, 0x03000C), argb(0F, 0x03000C));
        pose.popPose();
        // des rayons de lune qui tombent par la fissure
        for (int i = 0; i < 9; i++) {
            Vector3f at = CRACK[1 + i * 2];
            float pulse = 0.6F + 0.4F * Mth.sin(age * 0.2F + i * 1.7F);
            Shapes.stroke(glow, pose.last(), v(at.x * grow, -0.5F, at.z), v(at.x * grow, -60, at.z), 1.1F + 0.8F * hash(i), argb(0.16F * k * pulse, 0xB8C8FF));
        }
        // la fissure elle-meme, trois couches
        for (int layer = 0; layer < 3; layer++) {
            float w = new float[]{3.2F, 1.5F, 0.55F}[layer] * k;
            int col = new int[]{argb(0.35F * k, 0x7C8CFF), argb(0.8F * k, 0xCCD8FF), argb(1F * k, 0xFFFFFF)}[layer];
            for (int i = 0; i < CRACK.length - 1; i++) {
                Vector3f a = new Vector3f(CRACK[i]).mul(grow, 1, 1), b = new Vector3f(CRACK[i + 1]).mul(grow, 1, 1);
                Shapes.stroke(glow, pose.last(), a, b, w, col);
                if (i % 3 == 1) {
                    Vector3f c = new Vector3f(a).add((hash(i + 40) - 0.5F) * 9, 0, (hash(i + 70) > 0.5F ? 1 : -1) * (3 + 6 * hash(i + 90)));
                    Shapes.stroke(glow, pose.last(), a, c, w * 0.6F, col);
                }
            }
        }
        // un croissant de lune apparait dans la fissure
        pose.pushPose();
        pose.translate(0, -0.3F, 0);
        pose.mulPose(Axis.YP.rotationDegrees(25 + age * 0.4F));
        Shapes.crescent(glow, pose.last(), 9 * grow, 7 * grow, 0.6F, 2F, argb(fade, 0xFFF6DC));
        pose.popPose();
    }

    // ---------------------------------------------------------------- croissant lance

    private static void slash(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        orient(luna, pose);
        pose.mulPose(Axis.ZP.rotationDegrees(22));
        VertexConsumer glow = Shapes.glow(buffers);
        float in = Mth.clamp(age / 3F, 0.2F, 1);
        for (int i = 4; i >= 0; i--) {
            pose.pushPose();
            pose.translate(0, 0, -i * 1.3F);
            float fade = 1F - i * 0.2F;
            float s = in * (1F - i * 0.05F);
            blade(glow, pose, 4.2F * s, 3.0F * s, 0.9F, 1.4F, argb(0.3F * fade, 0x7C98FF));
            blade(glow, pose, 3.7F * s, 2.6F * s, 0.7F, 1.0F, argb(0.65F * fade, 0xC0D4FF));
            blade(glow, pose, 3.2F * s, 2.2F * s, 0.5F, 0.6F, argb(1F * fade, 0xFFFFFF));
            pose.popPose();
        }
    }

    // ---------------------------------------------------------------- grande lame

    private static void giant(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        orient(luna, pose);
        float in = Mth.clamp(age / 8F, 0.05F, 1);
        float out = Mth.clamp((LunaEntity.GROW_TIME - age) / 10F, 0.2F, 1);
        float s = in * out;
        VertexConsumer glow = Shapes.glow(buffers);
        pose.translate(0, -0.2F, 0);
        // le manche et la garde
        Shapes.stroke(glow, pose.last(), v(0, 0, -0.6F * s), v(0, 0, 4.4F * s), 0.3F * s, argb(1F, 0x5A3C8C));
        Shapes.stroke(glow, pose.last(), v(-0.9F * s, 0, 4.2F * s), v(0.9F * s, 0, 4.2F * s), 0.2F * s, argb(1F, 0xE2B240));
        Shapes.stroke(glow, pose.last(), v(0, -0.9F * s, 4.2F * s), v(0, 0.9F * s, 4.2F * s), 0.2F * s, argb(1F, 0xE2B240));
        // la lame : un croissant de cinq fois la taille
        pose.translate(0, 0, 4.6F * s);
        float sway = Mth.sin(age * 0.25F) * 0.15F;
        pose.mulPose(Axis.XP.rotationDegrees(sway * 20));
        pose.mulPose(Axis.YP.rotationDegrees(40));
        upright(glow, pose, 6.6F * s, 4.6F * s, 1.6F, 2.4F, argb(0.25F, 0x88A8FF));
        upright(glow, pose, 6.0F * s, 4.2F * s, 1.2F, 1.8F, argb(0.6F, 0xC8DCFF));
        upright(glow, pose, 5.4F * s, 3.8F * s, 0.8F, 1.0F, argb(1F, 0xFFFFFF));
    }

    // ---------------------------------------------------------------- percee

    private static void trail(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        orient(luna, pose);
        float length = luna.value();
        float fade = Mth.clamp(1F - age / LunaEntity.TRAIL_TIME, 0, 1);
        VertexConsumer glow = Shapes.glow(buffers);
        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 0, length), 2.2F, argb(0.35F * fade, 0xA8C0FF));
        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 0, length), 0.8F, argb(0.9F * fade, 0xFFFFFF));
        int n = Math.max(1, (int) (length / 2.2F));
        for (int i = 0; i <= n; i++) {
            float z = length * i / n;
            float local = Mth.clamp(1F - age / 9F - (1F - i / (float) n) * 0.0F, 0, 1) * fade;
            pose.pushPose();
            pose.translate(0, 0, z);
            float size = 1.2F + 0.6F * Mth.sin(Mth.PI * i / n);
            blade(glow, pose, size * 1.5F, size, 0.4F, 0.6F, argb(0.9F * local, 0xE2ECFF));
            pose.popPose();
        }
    }

    // ---------------------------------------------------------------- lames dans toutes les directions

    private static void blades(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        float scale = Math.max(1F, luna.value());
        float radius = age * 1.3F;
        float fade = Mth.clamp(1F - age / (LunaEntity.BLADE_TIME * scale + 2F) * 0.85F, 0.1F, 1);
        VertexConsumer glow = Shapes.glow(buffers);
        Vector3f[] unit = new Vector3f[LunaEntity.RAYS.length];
        for (int i = 0; i < unit.length; i++) {
            var r = LunaEntity.RAYS[i];
            unit[i] = v((float) r.x, (float) r.y, (float) r.z);
            pose.pushPose();
            pose.translate(r.x * radius, r.y * radius, r.z * radius);
            pose.mulPose(new Quaternionf().rotationTo(0, 0, 1, unit[i].x, unit[i].y, unit[i].z));
            pose.mulPose(Axis.ZP.rotationDegrees(age * 28 + i * 31));
            float s = 0.85F + 0.4F * hash(i);
            Shapes.crescent(glow, pose.last(), 1.5F * s, 1.0F * s, 0.4F, 0.7F, argb(0.4F * fade, 0x98B4FF));
            Shapes.crescent(glow, pose.last(), 1.2F * s, 0.8F * s, 0.25F, 0.4F, argb(fade, 0xFFFFFF));
            pose.popPose();
        }
        Shapes.ring(glow, pose.last(), radius, 2.4F, 1.6F, 0, argb(0.4F * fade, 0xC0D4FF));
    }

    // ---------------------------------------------------------------- pluie de croissants

    private static void rain(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        orient(luna, pose);
        float length = luna.value();
        float fade = Mth.clamp((LunaEntity.RAIN_TIME - age) / 16F, 0, 1);
        float in = Mth.clamp(age / 3F, 0, 1);
        VertexConsumer glow = Shapes.glow(buffers);
        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 0, length), 3F, argb(0.3F * fade, 0x98B4FF));
        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 0, length), 0.9F, argb(0.8F * fade, 0xFFFFFF));
        for (int i = 0; i < 30; i++) {
            float z = hash(i) * length, x = (hash(i + 50) - 0.5F) * 5.5F;
            float fall = (hash(i + 9) * 4F + age * (0.35F + 0.25F * hash(i + 3))) % 4F;
            float y = 4.2F - fall * 1.2F;
            float born = Mth.clamp((age - hash(i + 77) * 14) / 3F, 0, 1);
            pose.pushPose();
            pose.translate(x, y, z);
            pose.mulPose(Axis.YP.rotationDegrees(age * 14 + i * 47));
            pose.mulPose(Axis.XP.rotationDegrees(60));
            float s = (0.7F + 0.7F * hash(i + 21)) * in;
            Shapes.crescent(glow, pose.last(), 1.8F * s, 1.2F * s, 0.4F, 0.7F, argb(0.4F * fade * born, 0x98B4FF));
            Shapes.crescent(glow, pose.last(), 1.4F * s, 1.0F * s, 0.25F, 0.4F, argb(0.95F * fade * born, 0xFFFFFF));
            pose.popPose();
        }
    }

    // ---------------------------------------------------------------- lune geante

    private static void moon(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        VertexConsumer glow = Shapes.glow(buffers);
        float r = LunaEntity.FALL_MOON_RADIUS;
        if (age < LunaEntity.FALL_IMPACT) {
            float h = LunaEntity.moonHeight(age);
            float appear = Mth.clamp((age - LunaEntity.FALL_DROP_FROM + 6) / 8F, 0, 1);
            float falling = Mth.clamp((age - LunaEntity.FALL_DROP_FROM) / (LunaEntity.FALL_IMPACT - LunaEntity.FALL_DROP_FROM), 0, 1);
            pose.pushPose();
            pose.translate(0, h, 0);
            // la traine de feu derriere la lune
            Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 40 * falling + 6, 0), r * 1.5F, argb(0.2F * appear, 0xFFC070));
            Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 34 * falling + 4, 0), r * 0.9F, argb(0.3F * appear, 0xFFE8B0));
            pose.mulPose(Axis.YP.rotationDegrees(age * 1.2F));
            pose.mulPose(Axis.ZP.rotationDegrees(12));
            pose.pushPose();
            pose.scale(r * appear, r * appear, r * appear);
            Shapes.shine(BALL, pose, buffers, argb(1F, 0xFFF8EA));
            // les cratères
            for (int i = 0; i < 22; i++) {
                float y = 1 - 2 * (i + 0.5F) / 22, ring = Mth.sqrt(1 - y * y), a = i * 2.39996F;
                Vector3f dir = v(Mth.cos(a) * ring, y, Mth.sin(a) * ring);
                pose.pushPose();
                pose.translate(dir.x * 1.004F, dir.y * 1.004F, dir.z * 1.004F);
                pose.mulPose(new Quaternionf().rotationTo(0, 1, 0, dir.x, dir.y, dir.z));
                float cr = 0.07F + 0.13F * hash(i + 60);
                Shapes.disc(glow, pose.last(), cr * 1.25F, 0, argb(1F, 0xD9D2BE), argb(1F, 0xE4DDCA));
                Shapes.disc(glow, pose.last(), cr, 0.004F, argb(1F, 0xBDB59E), argb(1F, 0xC8C0AA));
                pose.popPose();
            }
            pose.popPose();
            pose.pushPose();
            pose.scale(r * 1.4F * appear, r * 1.4F * appear, r * 1.4F * appear);
            Shapes.shine(BALL, pose, buffers, argb(0.10F, 0xFFD890));
            pose.popPose();
            pose.pushPose();
            pose.scale(r * 1.15F * appear, r * 1.15F * appear, r * 1.15F * appear);
            Shapes.shine(BALL, pose, buffers, argb(0.16F, 0xFFF0C0));
            pose.popPose();
            pose.popPose();
        } else {
            float t = age - LunaEntity.FALL_IMPACT;
            float fade = Mth.clamp(1F - t / 40F, 0, 1);
            float radius = (float) LunaEntity.CRATER * Mth.clamp(t / 16F, 0, 1.4F) + t * 0.5F;
            Shapes.ring(glow, pose.last(), radius, 5, 9 * fade, 0.4F, argb(0.7F * fade, 0xFFE8B8));
            Shapes.ring(glow, pose.last(), radius * 0.6F, 3, 5 * fade, 0.4F, argb(0.6F * fade, 0xFFFFFF));
            Shapes.disc(glow, pose.last(), (float) LunaEntity.CRATER, 0.3F, argb(0.8F * Mth.clamp(1F - t / 10F, 0, 1), 0xFFF4D8), argb(0F, 0xFFF4D8));
            Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, 60 * fade, 0), 12 * fade, argb(0.4F * fade, 0xFFF0C8));
        }
    }

    // ---------------------------------------------------------------- lune rouge

    private static void blood(LunaEntity luna, PoseStack pose, MultiBufferSource buffers, float age) {
        float grow = smooth(age / 50F);
        float fade = Mth.clamp((LunaEntity.BLOOD_TIME - age) / 26F, 0, 1);
        float k = grow * fade;
        if (k <= 0.01F) return;
        VertexConsumer glow = Shapes.glow(buffers);
        float radius = 6 + 24 * grow;
        // le cercle de sang au sol et le fil qui le relie a l'utilisateur
        int depth = luna.aux();
        if (depth > 0) {
            pose.pushPose();
            pose.translate(0, -depth, 0);
            float ground = smooth((age - LunaEntity.BLOOD_RISE) / 30F) * fade;
            for (int i = 0; i < 3; i++) {
                Shapes.ring(glow, pose.last(), (14 + i * 12) * (0.4F + 0.6F * ground), 1.6F, 0.6F, 0.15F, argb(0.7F * ground, 0xD01020));
            }
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(age * 1.5F));
            for (int i = 0; i < 12; i++) {
                float a = i * Mth.TWO_PI / 12;
                Shapes.stroke(glow, pose.last(), v(0, 0.2F, 0), v(Mth.cos(a) * 38 * ground, 0.2F, Mth.sin(a) * 38 * ground), 1.2F, argb(0.45F * ground, 0xFF3040));
            }
            pose.popPose();
            Shapes.disc(glow, pose.last(), 40 * ground, 0.1F, argb(0.4F * ground, 0xA00010), argb(0F, 0xA00010));
            Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, depth, 0), 2.4F, argb(0.2F * ground, 0xFF4050));
            pose.popPose();
        }
        // la lune : un disque face a l'utilisateur, juste devant lui
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-luna.getYRot()));
        pose.translate(0, 10, 62);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        for (int i = 0; i < 6; i++) {
            Shapes.disc(glow, pose.last(), radius * (1.9F - i * 0.18F), -0.5F - i * 0.01F, argb(0.12F * k, 0xFF1830), argb(0F, 0xFF1830));
        }
        Shapes.disc(glow, pose.last(), radius, 0, argb(0.96F * k, 0xC0101C), argb(0.96F * k, 0xA00814));
        Shapes.disc(glow, pose.last(), radius * 0.86F, 0.02F, argb(0.5F * k, 0xFF4048), argb(0.0F * k, 0xFF4048));
        // des cratères sombres
        for (int i = 0; i < 16; i++) {
            float a = i * 2.39996F, d = Mth.sqrt((i + 0.5F) / 16F) * 0.78F * radius;
            pose.pushPose();
            pose.translate(Mth.cos(a) * d, 0.04F, Mth.sin(a) * d);
            float cr = radius * (0.04F + 0.07F * hash(i + 5));
            Shapes.disc(glow, pose.last(), cr, 0, argb(0.7F * k, 0x700008), argb(0.5F * k, 0x80000C));
            pose.popPose();
        }
        // le bord et les rayons qui tournent
        Shapes.ring(glow, pose.last(), radius, 1.6F, 0, 0.08F, argb(k, 0xFF5060));
        pose.mulPose(Axis.YP.rotationDegrees(age * 0.8F));
        for (int i = 0; i < 28; i++) {
            float a = i * Mth.TWO_PI / 28, len = 4 + 5 * hash(i + 11) + 2 * Mth.sin(age * 0.2F + i);
            Shapes.stroke(glow, pose.last(), v(Mth.cos(a) * radius * 1.04F, 0.1F, Mth.sin(a) * radius * 1.04F),
                    v(Mth.cos(a) * (radius * 1.04F + len * grow), 0.1F, Mth.sin(a) * (radius * 1.04F + len * grow)), 0.9F, argb(0.55F * k, 0xFF3040));
        }
        // l'eclair blanc de l'execution
        float flash = Mth.clamp(1F - Math.abs(age - LunaEntity.BLOOD_KILL - 3F) / 7F, 0, 1);
        if (flash > 0) Shapes.disc(glow, pose.last(), radius * 1.7F, 0.2F, argb(0.85F * flash, 0xFFE0E0), argb(0.45F * flash, 0xFF6068));
        pose.popPose();
    }

    private static float smooth(float t) {
        t = Mth.clamp(t, 0, 1);
        return t * t * (3 - 2 * t);
    }

    @Override
    public ResourceLocation getTextureLocation(LunaEntity luna) { return Shapes.PLAIN; }
}
