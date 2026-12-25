package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/**
 * Ce qui entoure la seconde forme du caoutchouc : la vapeur blanche qui s'echappe du corps et reste derriere quand il court, les petits
 * carres roses, le halo au sol, les traits du dash et les croissants des coups. Tout vient d'une image faite par tools/surge.py.
 */
final class SurgeFx {
    static final ResourceLocation SHEET = OnePieceMod.id("textures/entity/surge.png");
    /** Le milieu du carre blanc, dans l'image. */
    static final float WHITE_U = 112 / 128F, WHITE_V = 48 / 64F;
    private static final int MOST = 72;
    private static final float[][] PINKS = {{255, 110, 190}, {255, 150, 212}, {255, 196, 232}};

    /** Une volute de vapeur ou un carre rose, a sa place dans le monde. */
    private static final class Puff {
        double x, y, z, px, py, pz;
        float vx, vy, vz, size, seed;
        int age, life;
        boolean spark;
    }

    private final List<Puff> puffs = new ArrayList<>();
    private final RandomSource random = RandomSource.create();

    // ------------------------------------------------------------------ a chaque tick

    void step() {
        for (Iterator<Puff> it = puffs.iterator(); it.hasNext(); ) {
            Puff p = it.next();
            if (++p.age >= p.life) {
                it.remove();
                continue;
            }
            p.px = p.x;
            p.py = p.y;
            p.pz = p.z;
            p.x += p.vx;
            p.y += p.vy;
            p.z += p.vz;
            // l'air retient la vapeur : elle ne suit pas celui qui court
            p.vx *= 0.8F;
            p.vz *= 0.8F;
            p.vy = p.vy * 0.96F + (p.spark ? 0.001F : 0.0018F);
        }
    }

    /** Une volute part de ce point du monde ; "wind" : la vitesse du joueur, dont elle garde un peu. */
    void steam(double x, double y, double z, float windX, float windY, float windZ, float size, int life) {
        add(x, y, z, windX * 0.42F + jitter(0.012F), 0.02F + random.nextFloat() * 0.018F + Math.max(0, windY) * 0.3F, windZ * 0.42F + jitter(0.012F), size * (0.8F + 0.45F * random.nextFloat()), life + random.nextInt(8), false);
    }

    void spark(double x, double y, double z, float windX, float windZ) {
        add(x, y, z, windX * 0.5F + jitter(0.03F), 0.012F + random.nextFloat() * 0.03F, windZ * 0.5F + jitter(0.03F), 0.7F + 0.7F * random.nextFloat(), 16 + random.nextInt(14), true);
    }

    float jitter(float by) { return (random.nextFloat() * 2 - 1) * by; }

    private void add(double x, double y, double z, float vx, float vy, float vz, float size, int life, boolean spark) {
        if (puffs.size() >= MOST) return;
        Puff p = new Puff();
        p.x = p.px = x;
        p.y = p.py = y;
        p.z = p.pz = z;
        p.vx = vx;
        p.vy = vy;
        p.vz = vz;
        p.size = size;
        p.life = life;
        p.seed = random.nextFloat();
        p.spark = spark;
        puffs.add(p);
    }

    // ------------------------------------------------------------------ dessiner

    /** Vers l'oeil, et la droite de l'ecran. */
    private static Vector3f[] view() {
        Quaternionf q = Minecraft.getInstance().getEntityRenderDispatcher().cameraOrientation();
        return new Vector3f[]{q.transform(new Vector3f(0, 0, 1)), q.transform(new Vector3f(1, 0, 0)), q.transform(new Vector3f(0, 1, 0))};
    }

    /** La vapeur et les carres roses ; le repere est aux pieds du joueur, sans rotation. */
    void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (puffs.isEmpty()) return;
        double x = Mth.lerp(partialTick, player.xOld, player.getX()), y = Mth.lerp(partialTick, player.yOld, player.getY()), z = Mth.lerp(partialTick, player.zOld, player.getZ());
        Vector3f[] view = view();
        PoseStack.Pose at = pose.last();
        VertexConsumer out = buffers.getBuffer(RenderType.entityTranslucent(SHEET));
        for (Puff p : puffs) if (!p.spark) {
            float px = (float) (Mth.lerp(partialTick, p.px, p.x) - x), py = (float) (Mth.lerp(partialTick, p.py, p.y) - y), pz = (float) (Mth.lerp(partialTick, p.pz, p.z) - z);
            wisp(at, out, view[0], px, py, pz, p.vx, p.vz, (p.age + partialTick) / p.life, p.size, p.seed, white(light));
        }
        out = buffers.getBuffer(Glow.veil(SHEET));
        for (Puff p : puffs) if (p.spark) {
            float px = (float) (Mth.lerp(partialTick, p.px, p.x) - x), py = (float) (Mth.lerp(partialTick, p.py, p.y) - y), pz = (float) (Mth.lerp(partialTick, p.pz, p.z) - z);
            spark(at, out, view, px, py, pz, (p.age + partialTick) / p.life, p.size, p.seed);
        }
    }

    /** La vapeur reste blanche a l'ombre et la nuit : elle est eclairee au moins comme pres d'une lampe. */
    static int white(int light) { return LightTexture.pack(Math.max(LightTexture.block(light), 11), LightTexture.sky(light)); }

    /** Une volute debout, tournee vers l'oeil, couchee par la vitesse ; "life" va de 0 a 1. */
    static void wisp(PoseStack.Pose at, VertexConsumer out, Vector3f eye, float x, float y, float z, float leanX, float leanZ, float life, float size, float seed, int light) {
        if (life >= 1) return;
        float grow = size * (0.62F + 0.7F * life), tall = 0.36F * grow, wide = 0.18F * grow;
        // elle se couche dans le sens oppose au mouvement
        Vector3f up = new Vector3f(-leanX * 5, 1, -leanZ * 5).normalize(), side = new Vector3f(up).cross(eye);
        if (side.lengthSquared() < 1e-4F) return;
        side.normalize(seed * 997 % 1 < 0.5F ? wide : -wide);
        up.mul(tall);
        int frame = Math.min(5, (int) (life * 6)), row = seed < 0.5F ? 0 : 1;
        float u0 = frame * 16 / 128F, u1 = u0 + 16 / 128F, v0 = row * 32 / 64F, v1 = v0 + 32 / 64F;
        int color = FastColor.ARGB32.color((int) (255 * Math.min(1, life * 7) * Math.min(1, (1 - life) * 2.6F)), Glow.tint(), Glow.tint(), Glow.tint());
        put(out, at, x + side.x + up.x, y + side.y + up.y, z + side.z + up.z, u0, v0, color, light);
        put(out, at, x + side.x - up.x, y + side.y - up.y, z + side.z - up.z, u0, v1, color, light);
        put(out, at, x - side.x - up.x, y - side.y - up.y, z - side.z - up.z, u1, v1, color, light);
        put(out, at, x - side.x + up.x, y - side.y + up.y, z - side.z + up.z, u1, v0, color, light);
    }

    private static void spark(PoseStack.Pose at, VertexConsumer out, Vector3f[] view, float x, float y, float z, float life, float size, float seed) {
        float half = 0.032F * size * Math.min(1, (1 - life) * 3);
        if (half <= 0) return;
        float[] pink = PINKS[(int) (seed * 2.999F)];
        square(at, out, view, x, y, z, half, FastColor.ARGB32.color((int) (235 * Math.min(1, life * 8)), (int) pink[0], (int) pink[1], (int) pink[2]), Glow.light());
    }

    static void square(PoseStack.Pose at, VertexConsumer out, Vector3f[] view, float x, float y, float z, float half, int color, int light) {
        for (int k = 0; k < 4; k++) {
            float r = k > 1 ? half : -half, u = k == 0 || k == 3 ? half : -half;
            put(out, at, x + view[1].x * r + view[2].x * u, y + view[1].y * r + view[2].y * u, z + view[1].z * r + view[2].z * u, WHITE_U, WHITE_V, color, light);
        }
    }

    /** La lueur rose sous ses pieds. */
    static void ground(PoseStack pose, MultiBufferSource buffers, float strength, int light) {
        PoseStack.Pose at = pose.last();
        VertexConsumer out = buffers.getBuffer(RenderType.entityTranslucent(SHEET));
        int color = FastColor.ARGB32.color((int) (105 * strength), 255, 96, 180);
        float r = 1.25F, y = 0.02F;
        put(out, at, -r, y, -r, 0.75F, 0, color, light);
        put(out, at, -r, y, r, 0.75F, 0.5F, color, light);
        put(out, at, r, y, r, 1, 0.5F, color, light);
        put(out, at, r, y, -r, 1, 0, color, light);
    }

    /** Les traits du dash : ils filent derriere lui. way : ou il va, a plat et de longueur un ; k : la force, de 0 a 1. */
    static void streaks(PoseStack pose, MultiBufferSource buffers, float wayX, float wayZ, float k, float time) {
        Vector3f eye = view()[0], side = new Vector3f(wayX, 0, wayZ).cross(eye);
        if (k <= 0.02F || side.lengthSquared() < 1e-3F) return;
        side.normalize();
        PoseStack.Pose at = pose.last();
        VertexConsumer out = buffers.getBuffer(Glow.veil(SHEET));
        int lit = Glow.light();
        for (int i = 0; i < 16; i++) {
            float a = hash(i * 3.1F), b = hash(i * 7.7F + 1), c = hash(i * 5.3F + 2), run = (time * (0.16F + 0.1F * c) + a) % 1;
            float across = (b * 2 - 1) * 0.55F, y = 0.12F + 1.5F * ((i + 0.5F * a) / 16F), from = 0.15F + 1.1F * run, length = (0.8F + 1.5F * c) * k, thick = 0.014F + 0.022F * hash(i * 11.9F);
            int[] pink = i % 4 == 0 ? new int[]{255, 226, 242} : i % 2 == 0 ? new int[]{255, 120, 196} : new int[]{255, 84, 168};
            int bright = FastColor.ARGB32.color((int) (215 * k * Math.min(1, run * 5) * (1 - run * 0.6F)), pink[0], pink[1], pink[2]), clear = FastColor.ARGB32.color(0, pink[0], pink[1], pink[2]);
            float x0 = -wayX * from - wayZ * across, z0 = -wayZ * from + wayX * across, x1 = x0 - wayX * length, z1 = z0 - wayZ * length;
            put(out, at, x0 + side.x * thick, y + side.y * thick, z0 + side.z * thick, WHITE_U, WHITE_V, bright, lit);
            put(out, at, x0 - side.x * thick, y - side.y * thick, z0 - side.z * thick, WHITE_U, WHITE_V, bright, lit);
            put(out, at, x1 - side.x * thick, y - side.y * thick, z1 - side.z * thick, WHITE_U, WHITE_V, clear, lit);
            put(out, at, x1 + side.x * thick, y + side.y * thick, z1 + side.z * thick, WHITE_U, WHITE_V, clear, lit);
        }
    }

    /** Les croissants roses autour d'un poing qui vient de frapper : "along" va du coude au poing, "life" de 0 a 1, tout en pixels du skin. */
    static void crescents(PoseStack.Pose at, MultiBufferSource buffers, float[] fist, float[] along, float life) {
        if (life <= 0 || life >= 1) return;
        Vector3f axis = new Vector3f(along[0], along[1], along[2]).normalize(), u = new Vector3f(axis).cross(Math.abs(axis.y) > 0.9F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0)).normalize(), v = new Vector3f(axis).cross(u);
        VertexConsumer out = buffers.getBuffer(Glow.veil(SHEET));
        int lit = Glow.light();
        for (int ring = 0; ring < 3; ring++) {
            float t = life * 1.25F - ring * 0.12F;
            if (t <= 0 || t >= 1) continue;
            float radius = (ring == 0 ? 4.6F : ring == 1 ? 5.8F : 3.9F) + 4.2F * t, back = -1.2F + 3.1F * ring - 2.4F * t, start = 0.6F + ring * 2.2F + t * 1.1F, fade = (1 - t) * (ring == 0 ? 1 : 0.75F);
            int steps = 14;
            for (int i = 0; i < steps; i++) {
                float a = i / (float) steps, b = (i + 1) / (float) steps;
                arc(out, at, fist, axis, u, v, radius, back, start + a * 3.9F, start + b * 3.9F, Mth.sin(a * Mth.PI), Mth.sin(b * Mth.PI), fade, lit);
            }
        }
    }

    private static void arc(VertexConsumer out, PoseStack.Pose at, float[] c, Vector3f axis, Vector3f u, Vector3f v, float radius, float back, float a, float b, float wa, float wb, float fade, int light) {
        int inner = FastColor.ARGB32.color((int) (40 * fade), 255, 70, 160), outer = FastColor.ARGB32.color((int) (240 * fade), 255, 168, 220);
        for (int k = 0; k < 4; k++) {
            boolean second = k > 1, far = k == 1 || k == 2;
            float angle = second ? b : a, r = radius + (far ? 1.5F : -0.6F) * (second ? wb : wa), x = r * Mth.cos(angle), y = r * Mth.sin(angle);
            // il s'evase vers l'arriere, comme une onde
            float z = -back - (far ? 0.9F : 0);
            put(out, at, c[0] + u.x * x + v.x * y + axis.x * z, c[1] + u.y * x + v.y * y + axis.y * z, c[2] + u.z * x + v.z * y + axis.z * z, WHITE_U, WHITE_V, far ? outer : inner, light);
        }
    }

    private static float hash(float n) {
        float s = Mth.sin(n * 127.1F + 311.7F) * 43758.547F;
        return s - Mth.floor(s);
    }

    private static void put(VertexConsumer out, PoseStack.Pose at, float x, float y, float z, float u, float v, int color, int light) {
        out.addVertex(at, x, y, z).setColor(color).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(at, 0, 1, 0);
    }
}
