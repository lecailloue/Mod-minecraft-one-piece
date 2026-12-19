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
        float grow = smooth(age / 60F);
        float fade = Mth.clamp((LunaEntity.BLOOD_TIME - age) / 26F, 0, 1);
        float k = grow * fade;
        if (k <= 0.01F) return;
        VertexConsumer glow = Shapes.glow(buffers);
        float beat = 0.5F + 0.5F * Mth.sin(age * 0.28F);
        float kill = Mth.clamp(1F - Math.abs(age - LunaEntity.BLOOD_KILL - 2F) / 9F, 0, 1);
        bloodGround(luna, pose, glow, age, fade);
        bloodOrbit(pose, glow, age, k);
        // la lune : un disque face a l'utilisateur, loin devant lui, qui se leve en grandissant
        float radius = 8 + 22 * grow;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-luna.getYRot()));
        pose.translate(0, Mth.lerp(grow, -4F, 13F), 62);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        moonBody(pose, glow, radius, age, k, beat, kill);
        moonCorona(pose, glow, radius, age, k, beat);
        moonDrips(pose, glow, radius, age, k);
        // les ondes de choc de l'execution
        float t = (age - LunaEntity.BLOOD_KILL) / 24F;
        if (t > 0 && t < 1.3F) {
            for (int j = 0; j < 3; j++) {
                float u = Mth.clamp(t - j * 0.12F, 0, 1.3F);
                if (u <= 0) continue;
                Shapes.ring(glow, pose.last(), radius * (1F + u * 1.9F), 2.4F, 0, -0.6F, argb(0.7F * Mth.clamp(1.3F - u, 0, 1) * fade, 0xFF5060));
            }
        }
        if (kill > 0) {
            Shapes.disc(glow, pose.last(), radius * 2.2F, -0.8F, argb(0.9F * kill, 0xFFEAE4), argb(0.35F * kill, 0xFF7078));
        }
        pose.popPose();
    }

    /** Le corps de la lune : un disque ombre sur les bords, des mers sombres, des cratères et un eclat. */
    private static void moonBody(PoseStack pose, VertexConsumer glow, float radius, float age, float k, float beat, float kill) {
        float y = 0;
        // le halo, qui bat comme un coeur
        for (int i = 0; i < 9; i++) {
            float f = 1.08F + i * (0.16F + 0.03F * beat);
            Shapes.disc(glow, pose.last(), radius * f, y += 0.02F, argb((0.15F - i * 0.014F) * k * (0.8F + 0.4F * beat), 0xFF2A3A), argb(0F, 0xFF1030));
        }
        // le disque : centre rouge vif, bord presque noir (la lune est ronde)
        Shapes.disc(glow, pose.last(), radius, y += 0.02F, argb(1F * k, 0xFF6A48), argb(1F * k, 0x8A1018));
        Shapes.disc(glow, pose.last(), radius * 0.97F, y += 0.02F, argb(0.5F * k, 0xFFA070), argb(0F, 0xE02030));
        // les mers sombres et les hautes terres claires, comme sur la vraie lune
        for (int i = 0; i < 9; i++) {
            float a = i * 2.39996F + 0.7F, d = (0.1F + 0.6F * hash(i + 120)) * radius;
            pose.pushPose();
            pose.translate(Mth.cos(a) * d, 0, Mth.sin(a) * d);
            boolean dark = i % 3 != 2;
            Shapes.disc(glow, pose.last(), radius * (0.16F + 0.15F * hash(i + 130)), y + 0.02F,
                    argb((dark ? 0.7F : 0.35F) * k, dark ? 0x5A0812 : 0xFFB48A), argb(0F, dark ? 0x5A0812 : 0xFFB48A));
            pose.popPose();
        }
        for (int i = 0; i < 40; i++) {
            float a = i * 2.39996F, d = Mth.sqrt((i + 0.5F) / 40F) * 0.92F * radius;
            pose.pushPose();
            pose.translate(Mth.cos(a) * d, 0, Mth.sin(a) * d);
            Shapes.disc(glow, pose.last(), radius * (0.012F + 0.02F * hash(i + 150)), y + 0.03F, argb(0.35F * k, hash(i + 160) > 0.5F ? 0xFFB090 : 0x6A0A16), argb(0F, 0x6A0A16));
            pose.popPose();
        }
        y += 0.04F;
        // les cratères : creux sombre, bord clair du cote de la lumiere
        for (int i = 0; i < 22; i++) {
            float a = i * 2.39996F, d = Mth.sqrt((i + 0.5F) / 22F) * 0.86F * radius;
            float cr = radius * (0.025F + 0.06F * hash(i + 5));
            pose.pushPose();
            pose.translate(Mth.cos(a) * d, 0, Mth.sin(a) * d);
            Shapes.disc(glow, pose.last(), cr, y, argb(0.75F * k, 0x4C0410), argb(0.4F * k, 0x70081A));
            Shapes.ring(glow, pose.last(), cr * 1.05F, cr * 0.16F, 0, y - 0.02F, argb(0.5F * k, 0xFF7A58));
            pose.popPose();
        }
        // l'eclat en haut a gauche et l'ombre en bas a droite
        pose.pushPose();
        pose.translate(-radius * 0.3F, 0, -radius * 0.3F);
        Shapes.disc(glow, pose.last(), radius * 0.6F, y - 0.06F, argb(0.4F * k, 0xFFC8A0), argb(0F, 0xFFC8A0));
        pose.popPose();
        pose.pushPose();
        pose.translate(radius * 0.42F, 0, radius * 0.42F);
        Shapes.disc(glow, pose.last(), radius * 0.75F, y - 0.08F, argb(0.18F * k, 0x20000A), argb(0F, 0x20000A));
        pose.popPose();
        Shapes.ring(glow, pose.last(), radius, 1.2F, 0, y - 0.1F, argb(k * (0.7F + 0.3F * beat + kill), 0xFF6A58));
    }

    /** Les rayons et le sceau qui tournent autour de la lune. */
    private static void moonCorona(PoseStack pose, VertexConsumer glow, float radius, float age, float k, float beat) {
        float y = -0.3F;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(age * 0.5F));
        for (int i = 0; i < 40; i++) {
            float a = i * Mth.TWO_PI / 40, len = radius * (0.12F + 0.4F * hash(i + 11)) * (0.75F + 0.25F * Mth.sin(age * 0.17F + i * 1.3F));
            float c = Mth.cos(a), sn = Mth.sin(a);
            Shapes.stroke(glow, pose.last(), v(c * radius * 1.02F, y, sn * radius * 1.02F), v(c * (radius * 1.02F + len), y, sn * (radius * 1.02F + len)),
                    0.4F + 0.6F * hash(i + 21), argb((0.22F + 0.2F * beat) * k, 0xFF4A56));
        }
        pose.popPose();
        // le sceau : deux cercles gradues et une etoile a douze pointes
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-age * 0.35F));
        float r1 = radius * 1.22F, r2 = radius * 1.4F;
        Shapes.ring(glow, pose.last(), r1, 0.5F, 0, y, argb(0.75F * k, 0xFF4658));
        Shapes.ring(glow, pose.last(), r2, 0.7F, 0, y, argb(0.65F * k, 0xFF4658));
        for (int i = 0; i < 72; i++) {
            float a = i * Mth.TWO_PI / 72, c = Mth.cos(a), sn = Mth.sin(a), l = i % 6 == 0 ? 0.09F : 0.04F;
            Shapes.stroke(glow, pose.last(), v(c * r1, y, sn * r1), v(c * r1 * (1 + l), y, sn * r1 * (1 + l)), 0.35F, argb(0.7F * k, 0xFF8090));
        }
        for (int i = 0; i < 12; i++) {
            float a = i * Mth.TWO_PI / 12, c = Mth.cos(a), sn = Mth.sin(a);
            Shapes.stroke(glow, pose.last(), v(c * r2, y, sn * r2), v(c * r2 * 1.16F, y, sn * r2 * 1.16F), 0.9F, argb(0.6F * k, 0xFF3A4C));
        }
        pose.popPose();
    }

    /** Du sang qui coule du bas de la lune. */
    private static void moonDrips(PoseStack pose, VertexConsumer glow, float radius, float age, float k) {
        for (int i = 0; i < 18; i++) {
            float x = (hash(i + 300) - 0.5F) * 1.7F * radius;
            float edge = Mth.sqrt(Math.max(0, 1 - (x / radius) * (x / radius))) * radius;
            float prog = (age * (0.006F + 0.006F * hash(i + 320)) + hash(i + 310)) % 1F;
            float len = (0.25F + 0.9F * hash(i + 330)) * radius * Mth.sin(prog * Mth.PI);
            float alpha = 0.75F * k * Mth.sin(prog * Mth.PI);
            Shapes.stroke(glow, pose.last(), v(x, -0.4F, edge * 0.94F), v(x, -0.4F, edge + len), 0.5F + 0.5F * hash(i + 340), argb(alpha, 0xC0081C));
            pose.pushPose();
            pose.translate(x, 0, edge + len);
            Shapes.disc(glow, pose.last(), 0.9F, -0.4F, argb(alpha, 0xFF2840), argb(0F, 0xC0081C));
            pose.popPose();
        }
    }

    /** Le sceau de sang au sol, avec ses piliers de lumiere. */
    private static void bloodGround(LunaEntity luna, PoseStack pose, VertexConsumer glow, float age, float fade) {
        int depth = luna.aux();
        if (depth <= 0) return;
        float ground = smooth((age - LunaEntity.BLOOD_RISE) / 30F) * fade;
        pose.pushPose();
        pose.translate(0, -depth, 0);
        Shapes.disc(glow, pose.last(), 48 * ground, 0.08F, argb(0.45F * ground, 0xA00010), argb(0F, 0xA00010));
        for (int i = 0; i < 4; i++) {
            Shapes.ring(glow, pose.last(), (10 + i * 9) * (0.4F + 0.6F * ground), i == 3 ? 1.2F : 0.6F, 0.4F, 0.15F, argb(0.75F * ground, 0xD01020));
        }
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(age * 1.2F));
        float rs = 30 * ground;
        for (int i = 0; i < 6; i++) {
            float a = i * Mth.TWO_PI / 6, b = (i + 2) * Mth.TWO_PI / 6;
            Shapes.stroke(glow, pose.last(), v(Mth.cos(a) * rs, 0.3F, Mth.sin(a) * rs), v(Mth.cos(b) * rs, 0.3F, Mth.sin(b) * rs), 0.9F, argb(0.7F * ground, 0xFF3040));
        }
        pose.popPose();
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-age * 0.8F));
        for (int i = 0; i < 24; i++) {
            float a = i * Mth.TWO_PI / 24, x = Mth.cos(a) * 36 * ground, z = Mth.sin(a) * 36 * ground;
            float h = (8 + 10 * hash(i + 400)) * ground * (0.7F + 0.3F * Mth.sin(age * 0.2F + i));
            Shapes.stroke(glow, pose.last(), v(x, 0.3F, z), v(x, 0.3F + h, z), 0.9F, argb(0.4F * ground, 0xFF3446));
        }
        pose.popPose();
        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(0, depth, 0), 2.6F, argb(0.22F * ground, 0xFF4050));
        pose.popPose();
    }

    /** Des croissants rouges tournent en spirale autour de l'utilisateur. */
    private static void bloodOrbit(PoseStack pose, VertexConsumer glow, float age, float k) {
        for (int i = 0; i < 16; i++) {
            float a = age * 0.09F + i * Mth.TWO_PI / 16, r = 5F + 1.2F * Mth.sin(age * 0.1F + i);
            float y = ((age * 0.22F + i * 0.8F) % 12F) - 4F;
            float edge = Mth.clamp(Math.min(y + 4F, 8F - y) / 3F, 0, 1);
            pose.pushPose();
            pose.translate(Mth.cos(a) * r, y, Mth.sin(a) * r);
            pose.mulPose(Axis.YP.rotationDegrees(-a * Mth.RAD_TO_DEG + 90));
            pose.mulPose(Axis.ZP.rotationDegrees(25));
            Shapes.crescent(glow, pose.last(), 1.1F, 0.8F, 0.2F, 0.35F, argb(0.3F * k * edge, 0xFF2038));
            Shapes.crescent(glow, pose.last(), 0.85F, 0.6F, 0.12F, 0.2F, argb(0.75F * k * edge, 0xFF9098));
            pose.popPose();
        }
    }

    private static float smooth(float t) {
        t = Mth.clamp(t, 0, 1);
        return t * t * (3 - 2 * t);
    }

    @Override
    public ResourceLocation getTextureLocation(LunaEntity luna) { return Shapes.PLAIN; }
}
