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
    private static final int CORE = 0xFFFFFF, EDGE = 0x2F7FD6, PALE = 0xC8EEFF;
    private static final Mesh SPHERE = Mesh.ball(1, 1, 1, 14, 0, 0, false);

    public GuraRenderer(EntityRendererProvider.Context context) { super(context); }

    private static int colour(int rgb, float alpha) { return (int) (Mth.clamp(alpha, 0, 1) * 255) << 24 | rgb; }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 4.1F) * 43758.547F); }

    private static Vector3f v(double x, double y, double z) { return new Vector3f((float) x, (float) y, (float) z); }

    private static final Vector3f FRONT = new Vector3f(0, 0, 1), UP = new Vector3f(0, 1, 0);

    /**
     * Une felure continue qui s'affine vers le bout : un bord bleu puis un coeur blanc.
     *
     * @param normal la direction perpendiculaire a la surface fendue
     */
    private static void crack(MultiBufferSource buffers, PoseStack pose, Vector3f[] path, float from, float to,
                              Vector3f normal, float alpha) {
        VertexConsumer glow = Shapes.glow(buffers);
        ribbon(glow, pose.last(), path, from * 2.6F, to * 2.6F, normal, colour(EDGE, alpha * 0.55F));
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

    /**
     * L'air qui se brise comme une vitre, dans le plan XY : des felures en zigzag qui partent du centre,
     * reliees entre elles.
     */
    private static void cracks(MultiBufferSource buffers, PoseStack pose, float radius, float growth, float alpha, int seed) {
        int rays = 10, steps = 5;
        Vector3f[] ring = new Vector3f[rays];
        Vector3f[] first = new Vector3f[rays];
        for (int i = 0; i < rays; i++) {
            float angle = (i + chance(seed + i) * 0.6F) * Mth.TWO_PI / rays;
            float length = radius * (0.65F + 0.55F * chance(seed + i * 7)) * growth;
            Vector3f[] ray = new Vector3f[steps + 1];
            ray[0] = v(0, 0, 0);
            for (int s = 1; s <= steps; s++) {
                float bend = angle + (chance(seed + i * 13 + s) - 0.5F) * 0.55F;
                float r = length * s / steps;
                ray[s] = v(Mth.cos(bend) * r, Mth.sin(bend) * r, (chance(seed + i + s * 3) - 0.5F) * 0.1F);
            }
            crack(buffers, pose, ray, radius * 0.028F, radius * 0.002F, FRONT, alpha);
            first[i] = ray[1];
            ring[i] = ray[2];
            // une branche secondaire
            float side = angle + (i % 2 == 0 ? 0.7F : -0.7F);
            Vector3f root = ray[3];
            Vector3f tip = v(root.x + Mth.cos(side) * length * 0.28F, root.y + Mth.sin(side) * length * 0.28F, root.z);
            crack(buffers, pose, new Vector3f[]{root, tip}, radius * 0.01F, radius * 0.002F, FRONT, alpha);
        }
        for (int i = 0; i < rays; i++) {
            crack(buffers, pose, new Vector3f[]{ring[i], ring[(i + 1) % rays]}, radius * 0.008F, radius * 0.008F, FRONT, alpha * 0.8F);
            if (i % 2 == 0) {
                crack(buffers, pose, new Vector3f[]{first[i], first[(i + 1) % rays]}, radius * 0.008F, radius * 0.008F, FRONT, alpha * 0.8F);
            }
        }
    }

    /** La bulle de seisme : une sphere translucide cerclee de blanc. */
    private static void bubble(MultiBufferSource buffers, PoseStack pose, float radius, float alpha, float age) {
        pose.pushPose();
        pose.scale(radius, radius, radius);
        Shapes.shine(SPHERE, pose, buffers, colour(PALE, alpha * 0.38F));
        pose.scale(0.62F, 0.62F, 0.62F);
        Shapes.shine(SPHERE, pose, buffers, colour(CORE, alpha * 0.35F));
        pose.popPose();
        for (int i = 0; i < 3; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 60 + age * 17));
            pose.mulPose(Axis.XP.rotationDegrees(60 + i * 25 + age * 11));
            Shapes.ring(Shapes.glow(buffers), pose.last(), radius * 1.04F, radius * 0.07F, 0, 0, colour(CORE, alpha * 0.8F));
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
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Mth.floor(here.y) + 3, z);
        for (int i = 0; i < 12; i++, pos.move(0, -1, 0)) {
            BlockState state = level.getBlockState(pos);
            if (state.getRenderShape() != RenderShape.MODEL || state.getCollisionShape(level, pos).isEmpty()) continue;
            pose.pushPose();
            pose.translate(x - here.x, pos.getY() + height - here.y, z - here.z);
            Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers,
                    LevelRenderer.getLightColor(level, pos.above()), OverlayTexture.NO_OVERLAY);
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
                cracks(buffers, pose, 1.1F, Math.min(1, age / 2F), fade, seed);
                bubble(buffers, pose, 0.3F, fade, age);
            }
            case SHOCK -> {
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                pose.mulPose(Axis.XP.rotationDegrees(quake.getXRot()));
                float fade = 1 - (age - 10) / 10F;
                if (fade > 0) cracks(buffers, pose, 3.4F, Math.min(1, age / 3F), Math.min(1, fade), seed);
                if (age < 9) bubble(buffers, pose, 0.55F + 0.05F * age, 1 - age / 9F, age);
                float distance = (age - GuraEntity.SHOCK_START) * GuraEntity.SHOCK_SPEED;
                for (int i = 0; i < 4; i++) {
                    float d = distance - i * 2.2F;
                    if (d <= 0 || d > GuraEntity.SHOCK_RANGE) continue;
                    shockRing(buffers, pose, d, GuraEntity.shockRadius(d), (1 - d / (GuraEntity.SHOCK_RANGE * 1.3F)) * (1 - i * 0.22F));
                }
                if (distance > 3 && distance <= GuraEntity.SHOCK_RANGE) {
                    pose.translate(0, 0, distance);
                    cracks(buffers, pose, GuraEntity.shockRadius(distance) * 0.7F, 1, 0.75F, seed + 40);
                }
            }
            case FISSURE -> fissure(quake, pose, buffers, here, age);
            case QUAKE -> earthquake(quake, pose, buffers, here, age);
            case TILT -> tilt(quake, pose, buffers, here, age);
            case BUBBLE -> {
                float burst = quake.burstAge(partialTick);
                if (burst < 0) {
                    bubble(buffers, pose, 0.95F + 0.08F * Mth.sin(age * 1.9F), 1, age);
                    pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                    pose.mulPose(Axis.ZP.rotationDegrees(age * 23));
                    cracks(buffers, pose, 1.3F, 1, 0.9F, seed + Mth.floor(age / 2));
                } else {
                    float fade = 1 - burst / GuraEntity.BURST_TIME;
                    float radius = Math.min(GuraEntity.BURST_RADIUS, 1 + burst * 1.1F);
                    bubble(buffers, pose, radius, fade, age);
                    for (int i = 0; i < 3; i++) {
                        pose.pushPose();
                        pose.mulPose(Axis.YP.rotationDegrees(i * 60 - quake.getYRot()));
                        cracks(buffers, pose, GuraEntity.BURST_RADIUS * 1.35F, Math.min(1, burst / 3F), fade, seed + i * 19);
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
            int steps = Math.max(1, Mth.floor(front));
            Vector3f[] path = new Vector3f[steps + 1];
            path[0] = v(0, 0.15, 0);
            for (int s = 1; s <= steps; s++) {
                Vec3 p = GuraEntity.branch(quake.getId(), b, here, quake.getYRot(), s).subtract(here);
                path[s] = v(p.x, 0.15, p.z);
            }
            crack(buffers, pose, path, 0.3F, 0.04F, UP, fade);
            // des eclats de lumiere jaillissent de la crevasse
            for (int s = 1; s <= steps && age < 20; s++) {
                if (s % 3 != b) continue;
                float up = 1.2F + 2 * chance(s * 5 + b);
                Vector3f tip = v(path[s].x + chance(s + b) - 0.5F, up, path[s].z);
                crack(buffers, pose, new Vector3f[]{path[s], tip}, 0.1F, 0.01F, FRONT, fade * (1 - age / 20));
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
        int reach = Mth.ceil(GuraEntity.QUAKE_RADIUS);
        // le terrain d'abord : la terre se souleve au passage de chaque vague
        for (int x = cx - reach; x <= cx + reach; x++) {
            for (int z = cz - reach; z <= cz + reach; z++) {
                float distance = (float) Math.hypot(x + 0.5 - here.x, z + 0.5 - here.z);
                if (distance < 2.5F || distance > GuraEntity.QUAKE_RADIUS) continue;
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
            if (radius <= 0 || radius > GuraEntity.QUAKE_RADIUS) continue;
            float alpha = 1 - radius / (GuraEntity.QUAKE_RADIUS * 1.15F);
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
        int reach = Mth.ceil(GuraEntity.TILT_RADIUS);
        boolean first = age >= GuraEntity.TILT_FIRST && age < GuraEntity.TILT_SECOND;
        boolean second = age >= GuraEntity.TILT_SECOND && age < GuraEntity.TILT_SLAM;
        float slam = (age - GuraEntity.TILT_SLAM) * 1.8F;
        for (int x = cx - reach; x <= cx + reach; x++) {
            for (int z = cz - reach; z <= cz + reach; z++) {
                double dx = x + 0.5 - here.x, dz = z + 0.5 - here.z;
                float distance = (float) Math.hypot(dx, dz);
                if (distance < 2.5F || distance > GuraEntity.TILT_RADIUS) continue;
                float across = (float) (dx * sx + dz * sz);
                float height = 0;
                if (first || second) {
                    float t = first ? (age - GuraEntity.TILT_FIRST) / (GuraEntity.TILT_SECOND - GuraEntity.TILT_FIRST)
                            : 1 - (age - GuraEntity.TILT_SECOND) / (GuraEntity.TILT_SLAM - GuraEntity.TILT_SECOND);
                    // une immense vague de terre traverse toute la zone
                    float off = Math.abs(across - Mth.lerp(t, -16, 16));
                    if (off < 3.5F) height = 2.8F * (1 - off / 3.5F);
                } else if (slam > 0) {
                    float off = Math.abs(distance - slam);
                    if (off < 2) height = 1.6F * (1 - off / 2);
                }
                if (height > 0.08F) heave(pose, buffers, level, here, x, z, height);
            }
        }
        if (age < 30) {
            // les deux mains agrippent l'air de chaque cote
            float fade = 1 - (age - 16) / 14F;
            for (int side = -1; side <= 1; side += 2) {
                pose.pushPose();
                pose.translate(sx * side * 3, 2, sz * side * 3);
                pose.mulPose(Axis.YP.rotationDegrees(-quake.getYRot()));
                cracks(buffers, pose, 2.8F, Math.min(1, age / 4F), Math.min(1, fade), quake.getId() + side);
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
        if (slam > 0 && slam <= GuraEntity.TILT_RADIUS) {
            VertexConsumer glow = Shapes.glow(buffers);
            Shapes.ring(glow, pose.last(), slam, 0.7F, 1.6F, 0.2F, colour(CORE, 1 - slam / (GuraEntity.TILT_RADIUS * 1.2F)));
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(GuraEntity quake) { return TextureAtlas.LOCATION_BLOCKS; }
}
