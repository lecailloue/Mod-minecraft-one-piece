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
    private static final int CORE = 0xFFFFFFFF, INNER = 0xD070D4FF, OUTER = 0x702468FF;

    // la tete du dragon, face vers +z ; la charniere de la machoire est a l'origine
    private static final List<Mesh> SKULL = skull(), JAW = jaw(), UPPER_TEETH = teeth(true), LOWER_TEETH = teeth(false),
            MANE = mane();
    private static final Mesh EYE = Mesh.ball(0.11F, 0.08F, 0.13F, 6, 0, 0, false);
    private static final Mesh PUPIL = Mesh.ball(0.025F, 0.075F, 0.03F, 5, 0, 0, false);
    private static final Mesh PUFF = Mesh.ball(1, 0.72F, 1, 9, 0.12F, 7, false);
    private static final Mesh RING = Mesh.torus(1, 0.04F, 48, 6);

    public GoroRenderer(EntityRendererProvider.Context context) { super(context); }

    private static List<Mesh> skull() {
        List<Mesh> parts = new ArrayList<>();
        // le crane et le museau
        parts.add(Mesh.ball(0.5F, 0.4F, 0.55F, 10, 0.03F, 3, false).moved(0, 0.3F, 0.1F));
        parts.add(Mesh.tube(new Vector3f[]{v(0, 0.3F, 0.35F), v(0, 0.3F, 0.8F), v(0, 0.24F, 1.25F), v(0, 0.22F, 1.65F), v(0, 0.2F, 1.9F)},
                new float[]{0.36F, 0.27F, 0.2F, 0.23F, 0.08F}, 12, false));
        // les naseaux
        for (int side = -1; side <= 1; side += 2) {
            parts.add(Mesh.ball(0.1F, 0.09F, 0.12F, 6, 0, 0, false).moved(side * 0.13F, 0.36F, 1.72F));
            // l'arcade au-dessus de l'oeil
            parts.add(Mesh.tube(new Vector3f[]{v(side * 0.2F, 0.52F, 0.75F), v(side * 0.42F, 0.62F, 0.45F), v(side * 0.5F, 0.66F, 0.1F)},
                    new float[]{0.05F, 0.11F, 0.04F}, 8, false));
            // les grandes cornes
            parts.add(Mesh.horn(v(side * 0.28F, 0.6F, 0.05F), v(side * 0.55F, 1.2F, -0.35F), v(side * 0.5F, 1.25F, -1.35F), 0.15F, 8));
            parts.add(Mesh.horn(v(side * 0.5F, 1.02F, -0.45F), v(side * 0.72F, 1.45F, -0.55F), v(side * 0.8F, 1.55F, -0.95F), 0.08F, 7));
            // les pommettes herissees
            for (int i = 0; i < 3; i++) {
                parts.add(Mesh.horn(v(side * 0.42F, 0.25F - i * 0.14F, 0.05F - i * 0.08F), v(side * 0.8F, 0.3F - i * 0.2F, -0.3F),
                        v(side * 0.9F, 0.36F - i * 0.24F, -0.85F - i * 0.1F), 0.09F, 6));
            }
            // les longues moustaches
            parts.add(Mesh.tube(Mesh.curve(v(side * 0.18F, 0.3F, 1.7F), v(side * 1.2F, 0.75F, 1.5F), v(side * 1.35F, 0.2F, -0.3F), 14),
                    Mesh.taper(15, 0.04F, 0), 6, false));
        }
        return parts;
    }

    private static List<Mesh> jaw() {
        List<Mesh> parts = new ArrayList<>();
        parts.add(Mesh.tube(new Vector3f[]{v(0, -0.02F, -0.05F), v(0, -0.08F, 0.45F), v(0, -0.08F, 1.0F), v(0, -0.04F, 1.45F), v(0, 0, 1.68F)},
                new float[]{0.3F, 0.22F, 0.16F, 0.14F, 0.04F}, 10, false));
        // la langue
        parts.add(Mesh.tube(Mesh.curve(v(0, 0.08F, 0.2F), v(0, 0.02F, 1.0F), v(0, 0.2F, 1.5F), 10), Mesh.taper(11, 0.1F, 0.02F), 8, false));
        // la barbe
        for (int i = 0; i < 5; i++) {
            float z = 0.2F + i * 0.28F;
            parts.add(Mesh.horn(v(0, -0.2F, z), v(0, -0.45F, z - 0.15F), v(0, -0.55F, z - 0.55F), 0.07F, 6));
        }
        return parts;
    }

    private static List<Mesh> teeth(boolean upper) {
        List<Mesh> parts = new ArrayList<>();
        float dir = upper ? -1 : 1, base = upper ? 0.12F : 0.03F;
        for (int side = -1; side <= 1; side += 2) {
            for (int i = 0; i < 6; i++) {
                float z = 0.6F + i * 0.2F, x = side * (0.2F - i * 0.012F);
                float length = i == 4 ? 0.36F : 0.17F;
                parts.add(Mesh.horn(v(x, base, z), v(x * 1.15F, base + dir * length * 0.6F, z + 0.02F),
                        v(x * 1.05F, base + dir * length, z - 0.04F), i == 4 ? 0.065F : 0.042F, 6));
            }
        }
        return parts;
    }

    private static List<Mesh> mane() {
        List<Mesh> parts = new ArrayList<>();
        for (int i = 0; i < 11; i++) {
            float a = -0.35F + i * (Mth.PI + 0.7F) / 10;
            float x = Mth.cos(a), y = Mth.sin(a);
            parts.add(Mesh.horn(v(x * 0.38F, 0.3F + y * 0.34F, -0.2F), v(x * 0.75F, 0.3F + y * 0.75F, -0.6F),
                    v(x * 0.72F, 0.36F + y * 0.82F, -1.35F), 0.12F, 6));
        }
        return parts;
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
        Shapes.bright(Mesh.tube(path, Mesh.taper(pieces + 1, width * 0.72F, width * 0.4F), 4, false), pose, buffers, fade(CORE, strength));
        Shapes.bright(Mesh.tube(path, Mesh.taper(pieces + 1, width, width * 0.55F), 4, false), pose, buffers, fade(INNER, strength * 0.7F));
        Shapes.bright(Mesh.tube(path, Mesh.taper(pieces + 1, width * 1.8F, width * 0.8F), 4, false), pose, buffers, fade(OUTER, strength));
        // des petites branches
        for (int i = 2; i < pieces; i += 3) {
            Vector3f end = new Vector3f(path[i]).add((hash(seed + i * 7) - 0.5F) * jag * 4, (hash(seed + i * 7 + 1) - 0.5F) * jag * 4,
                    (hash(seed + i * 7 + 2) - 0.5F) * jag * 4);
            Vector3f middle = new Vector3f(path[i]).lerp(end, 0.5F).add(0, jag * 0.4F, 0);
            Shapes.bright(Mesh.tube(new Vector3f[]{path[i], middle, end}, new float[]{width * 0.4F, width * 0.25F, 0}, 4, false),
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
                orb(pose, buffers, 0, 0, goro.value(), (big ? 0.8F : 0.35F) * left, 0xB0C8F4FF);
            }
            case VOLLEY -> { }
            case BALL -> ball(pose, buffers, age, seed);
            case NOVA -> nova(pose, buffers, age, seed);
            case CLOUD -> smallCloud(pose, buffers, age, seed, light);
            case DRAGON -> {
                orient(goro, pose);
                dragon(goro, pose, buffers, age, seed);
            }
            case RAIGO -> raigo(pose, buffers, age, seed);
            case STORM -> storm(pose, buffers, age, seed, light);
        }
        pose.popPose();
        super.render(goro, yaw, partialTick, pose, buffers, light);
    }

    private static void orient(GoroEntity goro, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-goro.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(goro.getXRot()));
    }

    private static void ball(PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        float pulse = 1 + 0.15F * Mth.sin(age * 2.2F);
        orb(pose, buffers, 0, 0, 0, 0.2F * pulse, CORE);
        orb(pose, buffers, 0, 0, 0, 0.32F * pulse, 0x90A8EEFF);
        orb(pose, buffers, 0, 0, 0, 0.46F * pulse, 0x403C90FF);
        for (int i = 0; i < 4; i++) {
            Vector3f way = around(i * 2 + 1, 9);
            way.rotateY(age * 0.7F);
            lightning(pose, buffers, v(0, 0, 0), way.mul(0.75F), 0.035F, seed + i * 41, 0.25F, 1);
        }
    }

    private static void nova(PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        float radius = (float) GoroEntity.NOVA_RADIUS;
        float open = Mth.clamp(age / 4, 0.1F, 1), left = Mth.clamp((GoroEntity.NOVA_TIME - age) / 6, 0, 1);
        var glow = Shapes.glow(buffers);
        Shapes.ring(glow, pose.last(), radius * open, 0.35F, 0.9F, 0.06F, fade(0xD0A0ECFF, left));
        Shapes.ring(glow, pose.last(), radius * open * 0.6F, 0.2F, 0.4F, 0.07F, fade(0xA0E0FAFF, left));
        Shapes.disc(glow, pose.last(), radius * open, 0.05F, fade(0x90C8F4FF, left), fade(0x20304890, left));
        orb(pose, buffers, 0, 1, 0, 1.1F * left, 0x60B0F0FF);
        int rays = 14;
        for (int i = 0; i < rays; i++) {
            float a = i * Mth.TWO_PI / rays + hash(seed + i) * 0.35F;
            Vector3f end = v(Mth.cos(a) * radius * open, 0.15F + hash(seed + i * 5) * 1.6F, Mth.sin(a) * radius * open);
            lightning(pose, buffers, v(0, 1.1F, 0), end, 0.09F, seed + i * 131, 0.8F, left);
            if (i % 2 == 0) {
                float b = a + Mth.TWO_PI / rays * 2;
                lightning(pose, buffers, end, v(Mth.cos(b) * radius * open, 0.2F, Mth.sin(b) * radius * open), 0.05F,
                        seed + i * 57, 0.6F, left);
            }
        }
    }

    /** Un nuage en volume : des boules bosselees serrees, sombres dessous. */
    private static void puffs(PoseStack pose, MultiBufferSource buffers, float halfX, float halfZ, int count, float size,
                              float age, int light, float grow) {
        for (int i = 0; i < count; i++) {
            float x = (hash(i * 3 + 1) * 2 - 1) * halfX, z = (hash(i * 3 + 2) * 2 - 1) * halfZ;
            float high = hash(i * 3 + 3);
            pose.pushPose();
            pose.translate(x * grow, high * size * 0.8F + 0.08F * Mth.sin(age * 0.12F + i), z * grow);
            float s = size * (0.65F + 0.55F * hash(i + 40)) * grow;
            pose.scale(s, s, s);
            int shade = high < 0.3F ? 0xFF3A4058 : high < 0.7F ? 0xFF565E7A : 0xFF7C86A4;
            Shapes.tinted(PUFF, pose, buffers, Shapes.PLAIN, light, shade);
            pose.popPose();
        }
    }

    private static void smallCloud(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float grow = Mth.clamp(age / 8, 0.1F, 1) * Mth.clamp((GoroEntity.CLOUD_END - age) / 12, 0, 1);
        puffs(pose, buffers, 1.1F, 1.1F, 16, 0.6F, age, light, grow);
        // des lueurs dedans, de plus en plus vives avant de frapper
        float wait = (age - GoroEntity.CLOUD_FIRST) % GoroEntity.CLOUD_EVERY;
        float soon = wait > GoroEntity.CLOUD_EVERY - 25 ? (wait - (GoroEntity.CLOUD_EVERY - 25)) / 25 : 0;
        if (hash(seed) < 0.35F + soon * 0.6F) {
            Vector3f from = v((hash(seed + 1) - 0.5F) * 1.8F, 0, (hash(seed + 2) - 0.5F) * 1.8F);
            Vector3f to = v((hash(seed + 3) - 0.5F) * 1.8F, -0.5F, (hash(seed + 4) - 0.5F) * 1.8F);
            lightning(pose, buffers, from.mul(grow), to.mul(grow), 0.04F, seed, 0.25F, 1);
        }
        if (soon > 0) orb(pose, buffers, 0, -0.1F, 0, 0.5F * soon, 0x90B8F0FF);
    }

    private static void dragon(GoroEntity goro, PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        boolean biting = goro.aux() == 1;
        float bite = biting ? age - goro.value() : 0;
        float open, fade = 1;
        if (!biting) open = 30 + 8 * Mth.sin(age * 0.8F);
        else if (bite < GoroEntity.BITE_AT) open = Mth.lerp(Mth.clamp(bite / 3, 0, 1), 34, 62);
        else {
            open = Mth.clamp(62 - (bite - GoroEntity.BITE_AT) * 50, 0, 62);
            fade = Mth.clamp((GoroEntity.BITE_TIME - bite) / 6, 0, 1);
        }
        // le corps : un long ruban qui ondule derriere la tete
        float travelled = biting ? 11 : Math.min(11, age * 0.9F);
        if (travelled > 1) {
            int pieces = 18;
            Vector3f[] path = new Vector3f[pieces + 1];
            float[] wide = new float[pieces + 1];
            for (int i = 0; i <= pieces; i++) {
                float t = i / (float) pieces, back = t * travelled;
                path[i] = v(Mth.sin(back * 0.9F - age * 0.5F) * 0.9F * t, 0.45F + Mth.cos(back * 0.8F - age * 0.45F) * 0.7F * t,
                        -0.3F - back);
                wide[i] = 0.55F * (1 - t * 0.92F);
            }
            Shapes.shine(Mesh.tube(path, wide, 10, false), pose, buffers, fade(0xC050A8FF, fade));
            float[] halo = new float[wide.length];
            for (int i = 0; i < wide.length; i++) halo[i] = wide[i] * 1.5F;
            Shapes.shine(Mesh.tube(path, halo, 8, false), pose, buffers, fade(0x3870B0FF, fade));
            for (int i = 2; i < pieces; i += 2) {
                // la criniere sur l'echine
                Vector3f top = new Vector3f(path[i]).add(0, wide[i], 0);
                Shapes.shine(Mesh.horn(top, new Vector3f(top).add(0, wide[i] * 0.9F, -0.3F), new Vector3f(top).add(0, wide[i] * 1.1F, -0.9F),
                        wide[i] * 0.32F, 5), pose, buffers, fade(0xE0C8F4FF, fade));
                lightning(pose, buffers, path[i], new Vector3f(path[i]).add(around(i, pieces).mul(1.4F)), 0.05F, seed + i * 71,
                        0.45F, fade);
            }
        }
        pose.scale(1.55F, 1.55F, 1.55F);
        pose.translate(0, 0, -0.25F);
        // la machoire du haut se releve un peu, celle du bas s'ouvre en grand
        pose.pushPose();
        pose.mulPose(Axis.XP.rotationDegrees(-open * 0.3F));
        for (Mesh part : SKULL) Shapes.shine(part, pose, buffers, fade(0xF070C0FF, fade));
        for (Mesh part : MANE) Shapes.shine(part, pose, buffers, fade(0xD03C80F8, fade));
        for (Mesh part : UPPER_TEETH) Shapes.shine(part, pose, buffers, fade(CORE, fade));
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.34F, 0.5F, 0.55F);
            Shapes.shine(EYE, pose, buffers, fade(0xFFFFE850, fade));
            pose.translate(side * 0.09F, 0, 0.04F);
            Shapes.shine(PUPIL, pose, buffers, fade(0xFF102050, fade));
            pose.popPose();
        }
        lightning(pose, buffers, v(0, 0.72F, 0.5F), v(0, 1.0F, -0.9F), 0.05F, seed + 5, 0.3F, fade);
        pose.popPose();
        pose.pushPose();
        pose.mulPose(Axis.XP.rotationDegrees(open * 0.7F));
        for (Mesh part : JAW) Shapes.shine(part, pose, buffers, fade(0xE860B0F8, fade));
        for (Mesh part : LOWER_TEETH) Shapes.shine(part, pose, buffers, fade(CORE, fade));
        pose.popPose();
        // le souffle au fond de la gueule
        orb(pose, buffers, 0, 0.08F, 0.5F, 0.2F + 0.05F * Mth.sin(age * 1.7F), fade(0xC0E8FFFF, fade));
    }

    private static void raigo(PoseStack pose, MultiBufferSource buffers, float age, int seed) {
        var glow = Shapes.glow(buffers);
        float radius = GoroEntity.RAIGO_RADIUS;
        float fall = age / GoroEntity.RAIGO_FALL;
        if (fall < 1) {
            // la zone visee
            Shapes.ring(glow, pose.last(), (radius + 2) * (1.3F - 0.3F * fall), 0.35F, 0.8F, 0.06F, 0xD0A0ECFF);
            Shapes.disc(glow, pose.last(), (radius + 2) * fall, 0.04F, 0x70A0D8FF, 0x20203870);
            float grow = Mth.clamp(age / 16, 0.1F, 1);
            float size = radius * grow;
            float height = radius + GoroEntity.RAIGO_DROP * (1 - fall * fall * fall);
            pose.pushPose();
            pose.translate(0, height, 0);
            sphere(pose, buffers, size, age, seed, 1);
            pose.popPose();
            for (int i = 0; i < 4; i++) {
                Vector3f at = v((hash(seed + i) - 0.5F) * size * 1.6F, height - size * 0.8F, (hash(seed + i + 9) - 0.5F) * size * 1.6F);
                Vector3f ground = v((hash(seed + i + 3) - 0.5F) * 12, 0.1F, (hash(seed + i + 6) - 0.5F) * 12);
                lightning(pose, buffers, at, ground, 0.09F, seed + i * 331, 1.4F, fall);
            }
            return;
        }
        // l'impact
        float done = Mth.clamp((age - GoroEntity.RAIGO_FALL) / (GoroEntity.RAIGO_END - GoroEntity.RAIGO_FALL), 0, 1);
        float left = 1 - done;
        pose.pushPose();
        pose.translate(0, radius * 0.5F, 0);
        sphere(pose, buffers, radius * (1 + done * 0.9F), age, seed, left * 1.2F);
        pose.popPose();
        Shapes.ring(Shapes.glow(buffers), pose.last(), radius + done * 9, 1.2F * left + 0.1F, 1.6F * left, 0.08F, fade(0xE0C0F0FF, left));
        for (int i = 0; i < 16; i++) {
            float a = i * Mth.TWO_PI / 16 + hash(i) * 0.4F, far = radius + 3 + done * 7 * hash(i + 20);
            lightning(pose, buffers, v(0, 1.5F, 0), v(Mth.cos(a) * far, 0.15F, Mth.sin(a) * far), 0.16F, seed + i * 89, 1.2F, left);
        }
    }

    /** La sphere de Raigo : un coeur blanc, des couches bleues, des anneaux et des arcs qui courent a la surface. */
    private static void sphere(PoseStack pose, MultiBufferSource buffers, float radius, float age, int seed, float strength) {
        orb(pose, buffers, 0, 0, 0, radius * 0.45F, fade(CORE, strength));
        orb(pose, buffers, 0, 0, 0, radius * 0.7F, fade(0x90B8F4FF, strength));
        orb(pose, buffers, 0, 0, 0, radius * 0.9F, fade(0x7048A0FF, strength));
        orb(pose, buffers, 0, 0, 0, radius, fade(0x502860E0, strength));
        for (int i = 0; i < 3; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 60 + age * (5 + i * 2)));
            pose.mulPose(Axis.XP.rotationDegrees(35 + i * 55 + age * 3));
            float s = radius * (1.08F + i * 0.07F);
            pose.scale(s, s, s);
            Shapes.shine(RING, pose, buffers, fade(0xC0C8F4FF, strength));
            pose.popPose();
        }
        for (int i = 0; i < 14; i++) {
            Vector3f a = around(i, 14).rotateY(age * 0.15F).mul(radius);
            Vector3f b = around((i + 5) % 14, 14).rotateY(age * 0.15F).mul(radius);
            Vector3f mid = new Vector3f(a).add(b).normalize().mul(radius * 1.12F);
            lightning(pose, buffers, a, mid, 0.1F, seed + i * 61, 0.7F, strength);
            lightning(pose, buffers, mid, b, 0.07F, seed + i * 67, 0.7F, strength);
        }
    }

    private static void storm(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float end = GoroEntity.STORM_GATHER + GoroEntity.STORM_TIME;
        float grow = Mth.clamp(age / GoroEntity.STORM_GATHER, 0.1F, 1) * Mth.clamp((end - age) / 8, 0, 1);
        float half = GoroEntity.STORM_HALF;
        // le carre de 10 blocs qui va etre foudroye
        var glow = Shapes.glow(buffers);
        for (int i = 0; i < 4; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 90));
            Shapes.stroke(glow, pose.last(), v(-half, 0.1F, half), v(half, 0.1F, half), 0.3F, fade(0xC0A0ECFF, grow));
            pose.popPose();
        }
        pose.translate(0, GoroEntity.STORM_HEIGHT, 0);
        puffs(pose, buffers, half - 0.2F, half - 0.2F, 100, 1.55F, age, light, grow);
        for (int i = 0; i < 6; i++) {
            Vector3f from = v((hash(seed + i * 4) - 0.5F) * 2 * half, -0.3F, (hash(seed + i * 4 + 1) - 0.5F) * 2 * half);
            Vector3f to = v((hash(seed + i * 4 + 2) - 0.5F) * 2 * half, -0.6F, (hash(seed + i * 4 + 3) - 0.5F) * 2 * half);
            lightning(pose, buffers, from.mul(grow), to.mul(grow), 0.08F, seed + i * 173, 0.6F, grow);
        }
        if (hash(seed + 99) < 0.4F) {
            orb(pose, buffers, (hash(seed + 5) - 0.5F) * half, 0, (hash(seed + 6) - 0.5F) * half, 2.2F * grow, 0x50C8E8FF);
        }
    }

    @Override
    public ResourceLocation getTextureLocation(GoroEntity goro) { return Shapes.PLAIN; }
}
