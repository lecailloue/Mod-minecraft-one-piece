package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GuraEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/** Ce qu'on voit des seismes : l'air qui se fissure, les ondes de choc et le sol qui se souleve. */
public class GuraRenderer extends EntityRenderer<GuraEntity> {
    private static final int CORE = 0xFFFFFF, EDGE = 0x49C2FF, DEEP = 0x1E86FF, SPECK = 0x0B1220;
    /** La boule de seisme, du coeur vers le halo : {taille, opacite}. */
    private static final float[][] GLOW = {{0.45F, 0.95F}, {0.66F, 0.5F}, {0.86F, 0.32F}, {1.04F, 0.22F}, {1.35F, 0.11F}, {1.75F, 0.05F}};
    private static final int[] GLOW_COLOURS = {0xFFFFFF, 0xE8F9FF, 0xB4E8FF, 0x7FD6FF, 0x49C2FF, 0x2A8CFF};
    private static final Mesh SPHERE = Mesh.ball(1, 1, 1, 14, 0, 0, false);

    public GuraRenderer(EntityRendererProvider.Context context) { super(context); }

    private static int colour(int rgb, float alpha) { return (int) (Mth.clamp(alpha, 0, 1) * 255) << 24 | rgb; }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 4.1F) * 43758.547F); }

    private static Vector3f v(double x, double y, double z) { return new Vector3f((float) x, (float) y, (float) z); }

    private static final Vector3f FRONT = new Vector3f(0, 0, 1), UP = new Vector3f(0, 1, 0);

    /**
     * Une felure continue qui s'affine vers le bout : un coeur blanc dans un halo bleu electrique.
     *
     * @param normal la direction perpendiculaire a la surface fendue
     */
    private static void crack(MultiBufferSource buffers, PoseStack pose, Vector3f[] path, float from, float to,
                              Vector3f normal, float alpha) {
        VertexConsumer glow = Shapes.glow(buffers);
        ribbon(glow, pose.last(), path, from * 5, to * 5, normal, colour(DEEP, alpha * 0.22F));
        ribbon(glow, pose.last(), path, from * 2.3F, to * 2.3F, normal, colour(EDGE, alpha * 0.85F));
        ribbon(glow, pose.last(), path, from, to, normal, colour(CORE, alpha));
    }

    private static void ribbon(VertexConsumer glow, PoseStack.Pose pose, Vector3f[] path, float from, float to,
                               Vector3f normal, int argb) {
        int last = path.length - 1;
        Vector3f[] side = new Vector3f[path.length];
        for (int i = 0; i <= last; i++) {
            Vector3f along = new Vector3f(path[Math.min(last, i + 1)]).sub(path[Math.max(0, i - 1)]);
            side[i] = along.cross(normal);
            if (side[i].lengthSquared() < 1.0E-8F) side[i].set(1, 0, 0);
            side[i].normalize((Mth.lerp(i / (float) last, from, to)) / 2);
        }
        for (int i = 0; i < last; i++) {
            Vector3f[] corners = {new Vector3f(path[i]).add(side[i]), new Vector3f(path[i]).sub(side[i]),
                    new Vector3f(path[i + 1]).sub(side[i + 1]), new Vector3f(path[i + 1]).add(side[i + 1])};
            for (Vector3f c : corners) {
                Shapes.vertex(glow, pose, c.x, c.y, c.z, argb, 0.5F, 0.5F, LightTexture.FULL_BRIGHT, 0, 1, 0);
            }
        }
    }

    private static void cracks(MultiBufferSource buffers, PoseStack pose, float radius, float growth, float alpha, int seed) {
        cracks(buffers, pose, radius, growth, alpha, seed, 0, Mth.TWO_PI);
    }

    /** Un trait brise comme un eclair, qui part de "start" dans la direction "angle". */
    private static Vector3f[] bolt(Vector3f start, float angle, float length, int steps, int seed) {
        Vector3f[] path = new Vector3f[steps + 1];
        path[0] = new Vector3f(start);
        float dx = Mth.cos(angle), dy = Mth.sin(angle), drift = 0;
        for (int s = 1; s <= steps; s++) {
            float r = length * s / steps;
            drift += (chance(seed + s * 3) - 0.5F) * length * 0.09F;
            // les angles sont vifs : un coup d'un cote, un coup de l'autre
            float off = drift + (s % 2 == 0 ? 1 : -1) * length * 0.045F * chance(seed + s * 7);
            path[s] = v(start.x + dx * r - dy * off, start.y + dy * r + dx * off,
                    start.z + (chance(seed + s * 11) - 0.5F) * 0.08F);
        }
        return path;
    }

    /**
     * L'air qui se brise, dans le plan XY : de longs eclairs ramifies qui partent du point d'impact, relies pres
     * du centre comme une vitre etoilee, avec des eclats noirs.
     *
     * @param middle direction centrale des eclairs et "spread" leur ouverture, en radians
     */
    private static void cracks(MultiBufferSource buffers, PoseStack pose, float radius, float growth, float alpha, int seed,
                               float middle, float spread) {
        int rays = Math.max(5, Math.round(9 * spread / Mth.TWO_PI) + 1), steps = 11;
        Vector3f[][] bolts = new Vector3f[rays][];
        for (int i = 0; i < rays; i++) {
            float angle = middle - spread / 2 + (i + 0.2F + chance(seed + i) * 0.6F) * spread / rays;
            float length = radius * (0.7F + 0.75F * chance(seed + i * 7)) * growth;
            bolts[i] = bolt(v(0, 0, 0), angle, length, steps, seed + i * 31);
            crack(buffers, pose, bolts[i], radius * 0.02F, radius * 0.0015F, FRONT, alpha);
            for (int s = 3; s <= 8; s += 2) {
                float turn = angle + ((s + i) % 4 < 2 ? 1 : -1) * (0.45F + 0.6F * chance(seed + i * 5 + s));
                Vector3f[] fork = bolt(bolts[i][s], turn, length * (0.5F - s * 0.035F), 5, seed + i * 17 + s);
                crack(buffers, pose, fork, radius * 0.0075F, radius * 0.001F, FRONT, alpha * 0.9F);
            }
            // des eclats noirs arraches le long de la fissure
            VertexConsumer glow = Shapes.glow(buffers);
            for (int s = 3; s <= steps; s += 2) {
                Vector3f at = bolts[i][s];
                float x = at.x + (chance(seed + i + s * 13) - 0.5F) * radius * 0.22F;
                float y = at.y + (chance(seed + i * 3 + s * 17) - 0.5F) * radius * 0.22F;
                float size = radius * (0.006F + 0.01F * chance(seed + s + i * 9));
                ribbon(glow, pose.last(), new Vector3f[]{v(x, y - size, at.z), v(x, y, at.z), v(x, y + size, at.z)},
                        size * 0.4F, size * 0.4F, FRONT, colour(SPECK, alpha * 0.85F));
            }
        }
        boolean closed = spread > 6;
        for (int i = 0; i < (closed ? rays : rays - 1); i++) {
            for (int s = 2; s <= 4; s += 2) {
                if ((i + s / 2) % 2 == 0 && s == 4) continue;
                Vector3f from = bolts[i][s], to = bolts[(i + 1) % rays][s];
                Vector3f bend = new Vector3f(from).add(to).mul(0.5F).mul(0.86F);
                crack(buffers, pose, new Vector3f[]{from, bend, to}, radius * 0.006F, radius * 0.006F, FRONT, alpha * 0.8F);
            }
        }
        orb(buffers, pose, radius * 0.085F, alpha);
    }

    /** Une lueur simple : un coeur et un halo. */
    static void glowBall(MultiBufferSource buffers, PoseStack pose, float radius, int core, int halo) {
        pose.pushPose();
        pose.scale(radius, radius, radius);
        Shapes.shine(SPHERE, pose, buffers, core);
        pose.scale(1.8F, 1.8F, 1.8F);
        Shapes.shine(SPHERE, pose, buffers, halo);
        pose.popPose();
    }

    /** La boule de seisme : une lumiere ronde qui se fond dans un halo bleu. */
    static void orb(MultiBufferSource buffers, PoseStack pose, float radius, float alpha) {
        for (int i = 0; i < GLOW.length; i++) {
            pose.pushPose();
            float size = radius * GLOW[i][0];
            pose.scale(size, size, size);
            Shapes.shine(SPHERE, pose, buffers, colour(GLOW_COLOURS[i], alpha * GLOW[i][1]));
            pose.popPose();
        }
    }

    /** Un anneau d'onde de choc autour de l'axe z. */
    private static void shockRing(MultiBufferSource buffers, PoseStack pose, float z, float radius, float alpha) {
        pose.pushPose();
        pose.translate(0, 0, z);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        VertexConsumer glow = Shapes.glow(buffers);
        Shapes.ring(glow, pose.last(), radius, radius * 0.34F, 0, 0, colour(EDGE, alpha * 0.8F));
        Shapes.ring(glow, pose.last(), radius, radius * 0.13F, 0, 0.01F, colour(CORE, alpha));
        pose.popPose();
    }

    /** Dessine le bloc de surface d'une colonne, souleve de "height" blocs : la terre fait une vague. */
    private static void heave(PoseStack pose, MultiBufferSource buffers, Level level, Vec3 here, int x, int z, float height) {
        heave(pose, buffers, level, here, x, z, height, false);
    }

    /** Comme heave, avec en plus l'ecume du tsunami : du verre bleu puis blanc sur les crêtes hautes. */
    private static void heave(PoseStack pose, MultiBufferSource buffers, Level level, Vec3 here, int x, int z, float height, boolean foam) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Mth.floor(here.y) + 3, z);
        for (int i = 0; i < 12; i++, pos.move(0, -1, 0)) {
            BlockState state = level.getBlockState(pos);
            if (state.getRenderShape() != RenderShape.MODEL || state.getCollisionShape(level, pos).isEmpty()) continue;
            pose.pushPose();
            pose.translate(x - here.x, pos.getY() + height - here.y, z - here.z);
            Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers,
                    LevelRenderer.getLightColor(level, pos.above()), OverlayTexture.NO_OVERLAY);
            if (foam && height > 2.5F) {
                int light = LevelRenderer.getLightColor(level, pos.above());
                int layers = Math.min(4, (int) (height / 2));
                for (int layer = 1; layer <= layers; layer++) {
                    pose.translate(0, 1, 0);
                    Minecraft.getInstance().getBlockRenderer().renderSingleBlock(layer == layers && height > 6 ? net.minecraft.world.level.block.Blocks.WHITE_STAINED_GLASS.defaultBlockState()
                            : net.minecraft.world.level.block.Blocks.LIGHT_BLUE_STAINED_GLASS.defaultBlockState(), pose, buffers, light, OverlayTexture.NO_OVERLAY);
                }
            }
            pose.popPose();
            return;
        }
    }

    @Override
    public void render(GuraEntity quake, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = quake.tickCount + partialTick;
        Vec3 here = quake.getPosition(partialTick);
        int seed = quake.getId();
        pose.pushPose();
        switch (quake.kind()) {
            case PUNCH -> {
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                pose.mulPose(Axis.XP.rotationDegrees(quake.getXRot()));
                float fade = 1 - age / 10F;
                cracks(buffers, pose, 1.3F, Math.min(1, age / 2F), fade, seed);
                orb(buffers, pose, 0.28F, fade);
            }
            case SHOCK -> {
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                pose.mulPose(Axis.XP.rotationDegrees(quake.getXRot()));
                float fade = 1 - (age - 10) / 10F;
                if (fade > 0) cracks(buffers, pose, 4.2F, Math.min(1, age / 3F), Math.min(1, fade), seed);
                if (age < 10) orb(buffers, pose, 0.7F + 0.05F * age, 1 - age / 10F);
                float distance = (age - GuraEntity.SHOCK_START) * GuraEntity.SHOCK_SPEED;
                for (int i = 0; i < 4; i++) {
                    float d = distance - i * 2.2F;
                    if (d <= 0 || d > GuraEntity.SHOCK_RANGE) continue;
                    shockRing(buffers, pose, d, GuraEntity.shockRadius(d) * quake.zone(), (1 - d / (GuraEntity.SHOCK_RANGE * 1.3F)) * (1 - i * 0.22F));
                }
                if (distance > 3 && distance <= GuraEntity.SHOCK_RANGE) {
                    pose.translate(0, 0, distance);
                    cracks(buffers, pose, GuraEntity.shockRadius(distance) * quake.zone() * 0.7F, 1, 0.75F, seed + 40);
                }
            }
            case FISSURE -> fissure(quake, pose, buffers, here, age);
            case QUAKE -> earthquake(quake, pose, buffers, here, age);
            case TILT -> tilt(quake, pose, buffers, here, age);
            case BUBBLE -> {
                float burst = quake.burstAge(partialTick);
                if (burst < 0) {
                    orb(buffers, pose, 0.95F + 0.08F * Mth.sin(age * 1.9F), 1);
                    pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                    cracks(buffers, pose, 1.6F, 1, 0.9F, seed + Mth.floor(age / 2));
                } else {
                    float fade = 1 - burst / GuraEntity.BURST_TIME;
                    float radius = Math.min((GuraEntity.BURST_RADIUS * quake.zone()), 1 + burst * 1.1F);
                    orb(buffers, pose, radius * 0.8F, fade * 0.8F);
                    for (int i = 0; i < 3; i++) {
                        pose.pushPose();
                        pose.mulPose(Axis.YP.rotationDegrees(i * 60 - quake.getYRot()));
                        cracks(buffers, pose, (GuraEntity.BURST_RADIUS * quake.zone()) * 1.2F, Math.min(1, burst / 3F), fade, seed + i * 19);
                        pose.popPose();
                    }
                }
            }
        }
        pose.popPose();
        super.render(quake, yaw, partialTick, pose, buffers, light);
    }

    private static void fissure(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age) {
        float fade = Mth.clamp((40 - age) / 14F, 0, 1);
        float front = Math.min(GuraEntity.FISSURE_LENGTH, GuraEntity.FISSURE_START + age * GuraEntity.FISSURE_SPEED);
        for (int b = 0; b < 3; b++) {
            int steps = Math.max(2, Mth.floor(front * 2));
            Vector3f[] path = new Vector3f[steps + 1];
            path[0] = v(0, 0.15, 0);
            for (int s = 1; s <= steps; s++) {
                Vec3 p = GuraEntity.branch(quake.getId(), b, here, quake.getYRot(), s / 2F).subtract(here);
                path[s] = v(p.x + (chance(s * 7 + b) - 0.5F) * 0.5F, 0.15, p.z + (chance(s * 11 + b) - 0.5F) * 0.5F);
            }
            crack(buffers, pose, path, 0.16F, 0.02F, UP, fade);
            // des eclairs jaillissent de la crevasse
            for (int s = 2; s <= steps && age < 22; s += 2) {
                if (s / 2 % 3 != b) continue;
                float up = 1.5F + 2.5F * chance(s * 5 + b);
                Vector3f[] spark = bolt(path[s], Mth.HALF_PI + chance(s + b) - 0.5F, up, 7, s * 13 + b);
                crack(buffers, pose, spark, 0.06F, 0.008F, FRONT, fade * (1 - age / 22));
            }
        }
        if (age < 14) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
            pose.translate(0, 1.4, 1.8);
            cracks(buffers, pose, 2.6F, Math.min(1, age / 3F), 1 - age / 14F, quake.getId());
            pose.popPose();
        }
    }

    private static void earthquake(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age) {
        Level level = quake.level();
        int cx = Mth.floor(here.x), cz = Mth.floor(here.z);
        int reach = Mth.ceil((GuraEntity.QUAKE_RADIUS * quake.zone()));
        // le terrain d'abord : la terre se souleve au passage de chaque vague
        for (int x = cx - reach; x <= cx + reach; x++) {
            for (int z = cz - reach; z <= cz + reach; z++) {
                float distance = (float) Math.hypot(x + 0.5 - here.x, z + 0.5 - here.z);
                if (distance < 2.5F || distance > (GuraEntity.QUAKE_RADIUS * quake.zone())) continue;
                float height = 0;
                for (int wave = 0; wave < GuraEntity.QUAKE_WAVES; wave++) {
                    float off = Math.abs(distance - GuraEntity.waveRadius(wave, age));
                    if (off < 2) height = Math.max(height, 1.5F * (1 - off / 2) * (1 - distance / 30));
                }
                if (height > 0.08F) heave(pose, buffers, level, here, x, z, height);
            }
        }
        for (int wave = 0; wave < GuraEntity.QUAKE_WAVES; wave++) {
            float radius = GuraEntity.waveRadius(wave, age);
            if (radius <= 0 || radius > (GuraEntity.QUAKE_RADIUS * quake.zone())) continue;
            float alpha = 1 - radius / ((GuraEntity.QUAKE_RADIUS * quake.zone()) * 1.15F);
            VertexConsumer glow = Shapes.glow(buffers);
            Shapes.ring(glow, pose.last(), radius, 0.5F, 1.1F, 0.2F, colour(EDGE, alpha * 0.6F));
            Shapes.ring(glow, pose.last(), radius, 0.16F, 0, 0.22F, colour(CORE, alpha));
            // l'air se fend aussi, a des endroits differents a chaque vague
            for (int i = 0; i < 3; i++) {
                int seed = quake.getId() + wave * 11 + i * 3;
                float angle = chance(seed) * Mth.TWO_PI;
                float since = radius / GuraEntity.QUAKE_SPEED;
                if (since > 12) continue;
                pose.pushPose();
                pose.translate(Mth.cos(angle) * (4 + 8 * chance(seed + 1)), 2 + 3 * chance(seed + 2), Mth.sin(angle) * (4 + 8 * chance(seed + 1)));
                pose.mulPose(Axis.YP.rotationDegrees(90 - angle * Mth.RAD_TO_DEG));
                cracks(buffers, pose, 2.4F, Math.min(1, since / 3), 1 - since / 12, seed);
                pose.popPose();
            }
        }
        if (age < 20) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
            pose.translate(0, 2.2, 2.5);
            cracks(buffers, pose, 3.5F, Math.min(1, age / 3F), 1 - age / 20F, quake.getId());
            pose.popPose();
        }
    }

    private static void tilt(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age) {
        Level level = quake.level();
        float yRot = quake.getYRot() * Mth.DEG_TO_RAD;
        // l'axe de bascule : perpendiculaire au regard
        float sx = -Mth.cos(yRot), sz = -Mth.sin(yRot);
        int cx = Mth.floor(here.x), cz = Mth.floor(here.z);
        int reach = Mth.ceil((GuraEntity.TILT_RADIUS * quake.zone()));
        float radius = GuraEntity.TILT_RADIUS * quake.zone();
        float crest = GuraEntity.tsunamiPosition(age, radius), way = age < GuraEntity.TILT_SECOND ? 1 : -1;
        float slam = (age - GuraEntity.TILT_SLAM) * GuraEntity.SLAM_SPEED;
        // la vague monte au debut et s'efface a la fin
        float grow = Math.min(1, (age - GuraEntity.TILT_FIRST) / 12F);
        for (int x = cx - reach; x <= cx + reach; x++) {
            for (int z = cz - reach; z <= cz + reach; z++) {
                double dx = x + 0.5 - here.x, dz = z + 0.5 - here.z;
                float distance = (float) Math.hypot(dx, dz);
                if (distance < 2.5F || distance > radius) continue;
                float across = (float) (dx * sx + dz * sz);
                float height = 0;
                if (!Float.isNaN(crest)) {
                    height = GuraEntity.tsunamiHeight(across - crest, way) * grow;
                } else if (slam > 0) {
                    float off = Math.abs(distance - slam);
                    if (off < 3.5F) height = 4.5F * (1 - off / 3.5F);
                }
                if (height > 0.08F) heave(pose, buffers, level, here, x, z, height, true);
            }
        }
        if (age < 30) {
            // les deux poings agrippent l'air : il se brise autour de chacun
            float fade = 1 - (age - 18) / 12F;
            for (int side = -1; side <= 1; side += 2) {
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                pose.translate(side * 1.05F, 1.3F, 0.05F);
                cracks(buffers, pose, 3.4F, Math.min(1, age / 4F), Math.min(1, fade), quake.getId() + side * 5,
                        side > 0 ? 0 : Mth.PI, 4.3F);
                pose.popPose();
            }
        }
        if (age >= GuraEntity.TILT_FIRST && age < GuraEntity.TILT_END) {
            // le ciel se fissure
            for (int side = -1; side <= 1; side += 2) {
                pose.pushPose();
                pose.translate(sx * side * 9 - sz * 14, 8, sz * side * 9 + sx * 14);
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                cracks(buffers, pose, 7, Math.min(1, (age - GuraEntity.TILT_FIRST) / 5F),
                        (GuraEntity.TILT_END - age) / 20F, quake.getId() + side * 17);
                pose.popPose();
            }
        }
        if (slam > 0 && slam <= radius) {
            VertexConsumer glow = Shapes.glow(buffers);
            Shapes.ring(glow, pose.last(), slam, 0.7F, 1.6F, 0.2F, colour(CORE, 1 - slam / (radius * 1.2F)));
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(GuraEntity quake) { return TextureAtlas.LOCATION_BLOCKS; }
}
