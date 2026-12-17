package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * La meteorite en vraie 3D : un rocher irregulier fait de triangles (bosses, crateres, facettes), sa texture,
 * des fissures incandescentes, la chaleur sur la face avant et la trainee de feu.
 */
public final class MeteorModel {
    private static final ResourceLocation ROCK = OnePieceMod.id("textures/entity/meteor.png");
    private static final ResourceLocation GLOW = OnePieceMod.id("textures/entity/meteor_glow.png");
    private static final ResourceLocation FLAME = OnePieceMod.id("textures/entity/meteor_flame.png");

    /** Trois sommets par triangle. Rayon moyen : 1. */
    private record Mesh(Vector3f[] position, Vector3f[] normal, float[] u, float[] v, float[] shade) {}

    private static final Mesh BOULDER = build(4, 7);
    private static final Mesh PEBBLE = build(1, 21);

    // ------------------------------------------------------------ construction

    private static float hash(int x, int y, int z, int seed) {
        int h = x * 374761393 + y * 668265263 + z * 1440662683 + seed * 1274126177;
        h = (h ^ (h >>> 13)) * 1274126177;
        h ^= h >>> 16;
        return (h & 0xFFFF) / 32767.5F - 1F;
    }

    private static float noise(float x, float y, float z, int seed) {
        int ix = Mth.floor(x), iy = Mth.floor(y), iz = Mth.floor(z);
        float fx = x - ix, fy = y - iy, fz = z - iz;
        fx = fx * fx * (3 - 2 * fx);
        fy = fy * fy * (3 - 2 * fy);
        fz = fz * fz * (3 - 2 * fz);
        float a = Mth.lerp(fx, hash(ix, iy, iz, seed), hash(ix + 1, iy, iz, seed));
        float b = Mth.lerp(fx, hash(ix, iy + 1, iz, seed), hash(ix + 1, iy + 1, iz, seed));
        float c = Mth.lerp(fx, hash(ix, iy, iz + 1, seed), hash(ix + 1, iy, iz + 1, seed));
        float d = Mth.lerp(fx, hash(ix, iy + 1, iz + 1, seed), hash(ix + 1, iy + 1, iz + 1, seed));
        return Mth.lerp(fz, Mth.lerp(fy, a, b), Mth.lerp(fy, c, d));
    }

    private static int middle(List<Vector3f> points, Map<Long, Integer> cache, int a, int b) {
        long key = (long) Math.min(a, b) << 32 | Math.max(a, b);
        return cache.computeIfAbsent(key, k -> {
            points.add(new Vector3f(points.get(a)).add(points.get(b)).normalize());
            return points.size() - 1;
        });
    }

    private static Mesh build(int detail, int seed) {
        float t = (1 + Mth.sqrt(5)) / 2;
        List<Vector3f> points = new ArrayList<>();
        for (float[] p : new float[][]{{-1, t, 0}, {1, t, 0}, {-1, -t, 0}, {1, -t, 0}, {0, -1, t}, {0, 1, t}, {0, -1, -t},
                {0, 1, -t}, {t, 0, -1}, {t, 0, 1}, {-t, 0, -1}, {-t, 0, 1}}) {
            points.add(new Vector3f(p[0], p[1], p[2]).normalize());
        }
        int[][] faces = {{0, 11, 5}, {0, 5, 1}, {0, 1, 7}, {0, 7, 10}, {0, 10, 11}, {1, 5, 9}, {5, 11, 4}, {11, 10, 2},
                {10, 7, 6}, {7, 1, 8}, {3, 9, 4}, {3, 4, 2}, {3, 2, 6}, {3, 6, 8}, {3, 8, 9}, {4, 9, 5}, {2, 4, 11},
                {6, 2, 10}, {8, 6, 7}, {9, 8, 1}};
        for (int level = 0; level < detail; level++) {
            Map<Long, Integer> cache = new HashMap<>();
            int[][] next = new int[faces.length * 4][];
            for (int i = 0; i < faces.length; i++) {
                int a = faces[i][0], b = faces[i][1], c = faces[i][2];
                int ab = middle(points, cache, a, b), bc = middle(points, cache, b, c), ca = middle(points, cache, c, a);
                next[i * 4] = new int[]{a, ab, ca};
                next[i * 4 + 1] = new int[]{b, bc, ab};
                next[i * 4 + 2] = new int[]{c, ca, bc};
                next[i * 4 + 3] = new int[]{ab, bc, ca};
            }
            faces = next;
        }

        // le relief : grosses bosses, grain, puis des crateres avec leur bourrelet
        Random random = new Random(seed);
        int craters = 11;
        Vector3f[] centre = new Vector3f[craters];
        float[] size = new float[craters];
        for (int i = 0; i < craters; i++) {
            centre[i] = new Vector3f((float) random.nextGaussian(), (float) random.nextGaussian(), (float) random.nextGaussian()).normalize();
            size[i] = 0.18F + random.nextFloat() * random.nextFloat() * 0.5F;
        }
        Vector3f[] shaped = new Vector3f[points.size()];
        float[] shade = new float[points.size()];
        for (int i = 0; i < shaped.length; i++) {
            Vector3f d = points.get(i);
            float height = 1 + 0.24F * noise(d.x * 1.6F, d.y * 1.6F, d.z * 1.6F, seed)
                    + 0.12F * noise(d.x * 3.7F, d.y * 3.7F, d.z * 3.7F, seed + 1)
                    + 0.05F * noise(d.x * 9F, d.y * 9F, d.z * 9F, seed + 2);
            float light = 0.86F + 0.14F * noise(d.x * 5F, d.y * 5F, d.z * 5F, seed + 3);
            for (int k = 0; k < craters; k++) {
                float distance = (float) Math.acos(Mth.clamp(d.dot(centre[k]), -1, 1)) / size[k];
                float depth = size[k] * 0.3F;
                if (distance < 1) {
                    height -= depth * (1 - distance * distance);
                    light -= 0.3F * (1 - distance);
                }
                float rim = 1 - Math.abs(distance - 1) / 0.3F;
                if (rim > 0) {
                    height += depth * 0.35F * rim;
                    light += 0.12F * rim;
                }
            }
            shaped[i] = new Vector3f(d.x * 1.12F, d.y * 0.9F, d.z).mul(height);
            shade[i] = Mth.clamp(light, 0.45F, 1F);
        }

        Vector3f[] smooth = new Vector3f[shaped.length];
        for (int i = 0; i < smooth.length; i++) smooth[i] = new Vector3f();
        Vector3f[] flat = new Vector3f[faces.length];
        for (int i = 0; i < faces.length; i++) {
            Vector3f a = shaped[faces[i][0]];
            flat[i] = new Vector3f(shaped[faces[i][1]]).sub(a).cross(new Vector3f(shaped[faces[i][2]]).sub(a)).normalize();
            for (int index : faces[i]) smooth[index].add(flat[i]);
        }

        int corners = faces.length * 3;
        Vector3f[] position = new Vector3f[corners], normal = new Vector3f[corners];
        float[] u = new float[corners], v = new float[corners], light = new float[corners];
        for (int i = 0; i < faces.length; i++) {
            float ax = Math.abs(flat[i].x), ay = Math.abs(flat[i].y), az = Math.abs(flat[i].z);
            for (int k = 0; k < 3; k++) {
                int index = faces[i][k];
                int c = i * 3 + k;
                Vector3f p = shaped[index];
                position[c] = p;
                // a moitie lisse, a moitie a facettes, comme de la pierre cassee
                normal[c] = new Vector3f(smooth[index]).normalize().lerp(flat[i], 0.55F).normalize();
                // la texture est projetee selon l'axe principal du triangle
                if (ax >= ay && ax >= az) {
                    u[c] = 0.5F + p.z * 0.38F;
                    v[c] = 0.5F + p.y * 0.38F;
                } else if (ay >= az) {
                    u[c] = 0.83F + p.x * 0.38F;
                    v[c] = 0.83F + p.z * 0.38F;
                } else {
                    u[c] = 0.17F + p.x * 0.38F;
                    v[c] = 0.17F + p.y * 0.38F;
                }
                light[c] = shade[index];
            }
        }
        return new Mesh(position, normal, u, v, light);
    }

    // ------------------------------------------------------------ dessin

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, float x, float y, float z, int r, int g, int b,
                               float u, float v, int light, float nx, float ny, float nz) {
        vertex(consumer, pose, x, y, z, r, g, b, 255, u, v, light, nx, ny, nz);
    }

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, float x, float y, float z, int r, int g, int b, int a,
                               float u, float v, int light, float nx, float ny, float nz) {
        consumer.addVertex(pose, x, y, z).setColor(r, g, b, a).setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose, nx, ny, nz);
    }

    private static void emit(Mesh mesh, PoseStack.Pose pose, VertexConsumer consumer, int light, float radius, float intensity) {
        for (int i = 0; i < mesh.position.length; i += 3) {
            // les buffers attendent des quadrilateres : le dernier sommet est repete
            for (int k = 0; k < 4; k++) {
                int c = i + Math.min(k, 2);
                Vector3f p = mesh.position[c], n = mesh.normal[c];
                int shade = (int) (255 * Mth.clamp(mesh.shade[c] * intensity, 0, 1));
                vertex(consumer, pose, p.x * radius, p.y * radius, p.z * radius, shade, shade, shade,
                        mesh.u[c], mesh.v[c], light, n.x, n.y, n.z);
            }
        }
    }

    /** Un gros rocher froid, pour le rocher volant. */
    static void stone(PoseStack pose, MultiBufferSource buffers, int light, float radius) {
        emit(BOULDER, pose.last(), buffers.getBuffer(RenderType.entitySolid(ROCK)), light, radius, 1.2F);
    }

    /** Un petit caillou, pour les debris arraches au sol. */
    static void pebble(PoseStack pose, MultiBufferSource buffers, int light, float radius) {
        emit(PEBBLE, pose.last(), buffers.getBuffer(RenderType.entitySolid(ROCK)), light, radius, 1.15F);
    }

    /**
     * La meteorite, centree sur l'origine.
     *
     * @param direction sens de la chute, ou null tant qu'elle flotte
     */
    static void draw(PoseStack pose, MultiBufferSource buffers, int light, float radius, float age, Vec3 direction) {
        boolean falling = direction != null;
        float spin = age * (falling ? 0.16F : 0.025F);
        Quaternionf turn = new Quaternionf().rotateY(spin).rotateX(falling ? age * 0.11F : 0.35F);
        pose.pushPose();
        pose.mulPose(turn);
        emit(BOULDER, pose.last(), buffers.getBuffer(RenderType.entitySolid(ROCK)), light, radius, 1F);
        float pulse = 0.75F + 0.25F * Mth.sin(age * 0.3F);
        emit(BOULDER, pose.last(), buffers.getBuffer(RenderType.eyes(GLOW)), LightTexture.FULL_BRIGHT, radius * 1.002F,
                falling ? 1.2F : pulse);
        if (falling) {
            // la face avant chauffe en traversant l'air
            Vector3f ahead = direction.toVector3f();
            turn.conjugate(new Quaternionf()).transform(ahead);
            VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucentEmissive(FLAME));
            for (int i = 0; i < BOULDER.position.length; i += 3) {
                for (int k = 0; k < 4; k++) {
                    int c = i + Math.min(k, 2);
                    Vector3f p = BOULDER.position[c];
                    float front = Math.max(0, BOULDER.normal[c].dot(ahead));
                    front *= front;
                    vertex(consumer, pose.last(), p.x * radius * 1.05F, p.y * radius * 1.05F, p.z * radius * 1.05F,
                            255, (int) (90 + 110 * front), 20, (int) (200 * front),
                            BOULDER.u[c], BOULDER.v[c] - age * 0.08F, LightTexture.FULL_BRIGHT, 0, 1, 0);
                }
            }
        }
        pose.popPose();
        if (falling) trail(pose.last(), buffers, radius, age, direction);
    }

    /** Deux cones de flammes qui defilent derriere la meteorite. */
    private static void trail(PoseStack.Pose pose, MultiBufferSource buffers, float radius, float age, Vec3 direction) {
        Vector3f back = direction.toVector3f().negate().normalize();
        Vector3f side = Math.abs(back.y) < 0.9F ? new Vector3f(0, 1, 0).cross(back).normalize() : new Vector3f(1, 0, 0).cross(back).normalize();
        Vector3f up = new Vector3f(back).cross(side);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucentEmissive(FLAME));
        int around = 20, along = 10;
        for (int layer = 0; layer < 2; layer++) {
            float width = layer == 0 ? 1.2F : 0.85F;
            float length = radius * (layer == 0 ? 6.5F : 4F);
            for (int i = 0; i < around; i++) {
                for (int j = 0; j < along; j++) {
                    int[][] corner = {{i, j}, {i + 1, j}, {i + 1, j + 1}, {i, j + 1}};
                    for (int[] at : corner) {
                        float angle = at[0] * Mth.TWO_PI / around;
                        float t = at[1] / (float) along;
                        float wobble = 1 + 0.25F * t * Mth.sin(angle * 5 + age * 1.3F + at[1] * 1.7F);
                        float r = radius * width * (1 - t * 0.85F) * wobble;
                        Vector3f p = new Vector3f(back).mul(t * length)
                                .add(new Vector3f(side).mul(Mth.cos(angle) * r))
                                .add(new Vector3f(up).mul(Mth.sin(angle) * r));
                        float fade = (1 - t) * (at[1] == 0 ? 0.6F : 1F);
                        // rouge sombre au bout, orange au milieu, jaune au coeur
                        int red = (int) (255 - 110 * t);
                        int green = (int) ((layer == 0 ? 110 : 205) * (1 - t * 0.8F));
                        int blue = (int) ((layer == 0 ? 10 : 50) * (1 - t));
                        int alpha = (int) ((layer == 0 ? 200 : 235) * fade);
                        vertex(consumer, pose, p.x, p.y, p.z, red, green, blue, alpha,
                                at[0] * 3F / around + layer * 0.37F, t * 1.6F - age * (0.11F + layer * 0.05F),
                                LightTexture.FULL_BRIGHT, 0, 1, 0);
                    }
                }
            }
        }
    }

    private MeteorModel() {}
}
