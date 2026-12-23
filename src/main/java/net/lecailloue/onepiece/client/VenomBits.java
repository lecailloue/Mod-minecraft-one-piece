package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.VenomEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Arrays;

/**
 * Les attaques du poison faites de petits morceaux repetes (modele venom_bits, voir tools/venombits.py) : la boule et sa
 * trainee, l'eclaboussure, le nuage au crane, la maree et ses tentacules. Tout est compte en pixels : seize font un bloc.
 */
final class VenomBits {
    static final float UNIT = 1 / 16F;
    private static final Quaternionf STILL = new Quaternionf();
    /** Le nombre de carreaux dans le rayon de la maree, et dans celui d'une eclaboussure. */
    private static final int WIDE = 14, SMALL = 4;

    /** Les numeros des morceaux, cherches une seule fois. */
    private static final class Bits {
        static final ZoanModel M = ZoanModel.of("venom_bits");
        static final int BALL = M.bone("boule"), DROP = M.bone("goutte"), BUBBLE = M.bone("bulle");
        static final int[] PUFF = row("bouffee", 5), WALL = row("mur", 4), SHEET = row("pellicule", 4), SPOT = row("carreau", 4), TILE = tiles();

        private static int[] row(String name, int n) {
            int[] out = new int[n];
            for (int i = 0; i < n; i++) out[i] = M.bone(name + i);
            return out;
        }

        private static int[] tiles() {
            int[] out = new int[64];
            for (int i = 0; i < 64; i++) out[i] = M.bone("dalle" + i / 8 + "_" + i % 8);
            return out;
        }
    }

    /** Beaucoup de morceaux d'un meme modele : on dessine d'abord ce qui est plein, puis ce qui est transparent. */
    static final class Swarm {
        private final ZoanModel m;
        private int[] bones = new int[64];
        private float[] values = new float[64 * 10];
        private int count;

        Swarm(ZoanModel m) { this.m = m; }

        void add(int bone, float x, float y, float z, Quaternionf turn, float sx, float sy, float sz) {
            if (bone < 0 || sx < 0.002F || sy < 0.002F || sz < 0.002F) return;
            if (count == bones.length) {
                bones = Arrays.copyOf(bones, count * 2);
                values = Arrays.copyOf(values, count * 20);
            }
            bones[count] = bone;
            int i = count++ * 10;
            values[i] = x;
            values[i + 1] = y;
            values[i + 2] = z;
            values[i + 3] = turn.x;
            values[i + 4] = turn.y;
            values[i + 5] = turn.z;
            values[i + 6] = turn.w;
            values[i + 7] = sx;
            values[i + 8] = sy;
            values[i + 9] = sz;
        }

        void add(int bone, float x, float y, float z, Quaternionf turn, float size) { add(bone, x, y, z, turn, size, size, size); }

        void draw(PoseStack pose, MultiBufferSource buffers, int light) {
            if (count == 0) return;
            pass(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture)), false, light);
            pass(pose, buffers.getBuffer(RenderType.entityTranslucent(m.texture)), true, light);
        }

        private void pass(PoseStack pose, VertexConsumer consumer, boolean veil, int light) {
            Quaternionf q = new Quaternionf();
            for (int n = 0; n < count; n++) {
                int bone = bones[n], i = n * 10;
                if (m.children[bone].length == 0 && (veil ? m.veil : m.solid)[bone].length == 0) continue;
                pose.pushPose();
                pose.translate(values[i], values[i + 1], values[i + 2]);
                if (values[i + 6] != 1) pose.mulPose(q.set(values[i + 3], values[i + 4], values[i + 5], values[i + 6]));
                pose.scale(values[i + 7], values[i + 8], values[i + 9]);
                tree(m, bone, pose, consumer, veil, light);
                pose.popPose();
            }
        }
    }

    /** Un os et ceux qu'il porte, au repos ; le repere est deja sur son pivot. */
    private static void tree(ZoanModel m, int bone, PoseStack pose, VertexConsumer consumer, boolean veil, int light) {
        float[] mesh = veil ? m.veil[bone] : m.solid[bone], o = m.pivot[bone];
        if (mesh.length > 0) {
            pose.pushPose();
            pose.translate(-o[0], -o[1], -o[2]);
            ZoanRender.emit(mesh, pose.last(), consumer, OverlayTexture.NO_OVERLAY, light);
            pose.popPose();
        }
        for (int child : m.children[bone]) {
            float[] p = m.pivot[child], r = m.rest[child];
            pose.pushPose();
            pose.translate(p[0] - o[0], p[1] - o[1], p[2] - o[2]);
            pose.mulPose(ZoanModel.euler(r[0], r[1], r[2]));
            tree(m, child, pose, consumer, veil, light);
            pose.popPose();
        }
    }

    // ------------------------------------------------------------------ petites aides

    static float smooth(float k) {
        k = Mth.clamp(k, 0, 1);
        return k * k * (3 - 2 * k);
    }

    /** Un nombre au hasard entre 0 et 1, toujours le meme pour ces deux numeros. */
    static float random(int a, int b) {
        int n = a * 374761393 + b * 668265263;
        n = (n ^ n >>> 13) * 1274126177;
        return ((n ^ n >>> 16) & 0xFFFF) / 65535F;
    }

    private static float swell(float u) { return (float) Math.pow(Math.max(0, Mth.sin(Mth.PI * Mth.clamp(u, 0, 1))), 0.6); }

    private static float fract(float v) { return v - Mth.floor(v); }

    private static Quaternionf spin(float degrees) { return new Quaternionf().rotationY(degrees * Mth.DEG_TO_RAD); }

    static Swarm bits() { return new Swarm(Bits.M); }

    static void puff(Swarm s, int i, float x, float y, float z, float degrees, float size) { s.add(Bits.PUFF[Math.floorMod(i, 5)], x, y, z, spin(degrees), size); }

    static void ball(Swarm s, float x, float y, float z, float t, float size) { s.add(Bits.BALL, x, y, z, new Quaternionf().rotationYXZ(t * 0.35F, t * 0.5F, 0), size); }

    // ------------------------------------------------------------------ la boule

    /** Une boule brillante, suivie de bouffees et de gouttes la ou elle vient de passer. */
    static void ball(VenomEntity e, float t, float partialTick, Vec3 eye, PoseStack pose, MultiBufferSource buffers, int light) {
        Swarm s = bits();
        float size = e.value() * Math.min(1, (t + 1) / 3F), w = 1 + 0.10F * Mth.sin(t * 0.9F);
        s.add(Bits.BALL, 0, 0, 0, new Quaternionf().rotationYXZ(t * 0.35F, t * 0.5F, 0), size * w, size / w, size * w);
        Vec3 head = past(e, 0, partialTick), at = e.getPosition(partialTick);
        if (head != null) for (int i = 1; i <= 8; i++) {
            Vec3 p = past(e, i * 0.75F, partialTick).subtract(head).scale(16);
            // la trainee s'efface devant les yeux du lanceur, pour qu'il voie sa cible
            float f = 1 - i / 9.5F, x = (float) p.x, y = (float) p.y, z = (float) p.z, clear = smooth((float) (at.add(p.scale(UNIT)).distanceTo(eye) - 2.5) / 4);
            if (p.lengthSqr() < 9 || clear < 0.05F) continue;
            puff(s, i, x, y + i * 0.5F, z, i * 50 + t * 6, size * (0.35F + 0.70F * f) * clear);
            if (i % 2 == 0) s.add(Bits.DROP, x + 7 * size * Mth.sin(i * 2.1F), y - (2.8F + i * 1.5F) * size, z + 7 * size * Mth.cos(i * 1.7F),
                    new Quaternionf().rotationZ(0.35F * Mth.sin(i + t * 0.3F)), size * (0.35F + 0.6F * f) * clear);
        }
        pose.pushPose();
        pose.scale(UNIT, UNIT, UNIT);
        s.draw(pose, buffers, light);
        pose.popPose();
    }

    /** La place de la boule il y a "ago" ticks. */
    private static Vec3 past(VenomEntity e, float ago, float partialTick) {
        float at = Mth.clamp(1 - partialTick + ago, 0, e.trail.length - 1.001F);
        int i = (int) at;
        return e.trail[i] == null || e.trail[i + 1] == null ? null : e.trail[i].lerp(e.trail[i + 1], at - i);
    }

    // ------------------------------------------------------------------ la nappe

    private interface Height {
        /** La hauteur de la nappe a cet endroit, en pixels (r va de 0 au centre a 1 au bord), ou NaN si c'est sec. */
        float of(float r, float x, float z);
    }

    /** Le dessus du sol sous chaque carreau, en pixels depuis le pied de la nappe ; NaN dans un mur ou au-dessus du vide. */
    private static float[] relief(VenomEntity e, int n, float tile) {
        int side = 2 * n + 3;
        // releve deux fois par seconde : le terrain peut changer sous la nappe
        if (e.relief != null && e.relief.length == side * side && e.tickCount - e.reliefAt < 10) return e.relief;
        e.reliefAt = e.tickCount;
        float[] out = new float[side * side];
        Level level = e.level();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int a = 0; a < side; a++) for (int b = 0; b < side; b++) {
            double x = e.getX() + (a - n - 1) * tile / 16, z = e.getZ() + (b - n - 1) * tile / 16;
            int top = Mth.floor(e.getY() + 0.01) + 2;
            out[a * side + b] = Float.NaN;
            for (int y = top; y >= top - 7; y--) {
                pos.set(x, y, z);
                BlockState state = level.getBlockState(pos);
                VoxelShape shape = state.getCollisionShape(level, pos);
                boolean wet = !state.getFluidState().isEmpty();
                if (shape.isEmpty() && !wet) continue;
                double high = y + (shape.isEmpty() ? 0.9 : shape.max(Direction.Axis.Y));
                if (y < top) out[a * side + b] = (float) (high - e.getY()) * 16;
                break;
            }
        }
        return e.relief = out;
    }

    /** Un disque de petits carreaux qui epouse le terrain : le dessus, les bords qui coulent, puis la pellicule. */
    private static void disc(Swarm s, VenomEntity e, float radius, int n, Height height) {
        float tile = radius / n, k = tile / 16;
        int side = 2 * n + 3;
        float[] ground = relief(e, n, tile), top = new float[side * side];
        for (int a = 0; a < side; a++) for (int b = 0; b < side; b++) {
            int i = a - n - 1, j = b - n - 1;
            float r = Mth.sqrt(i * i + j * j) / n, v = r <= 0.94F + 0.10F * random(i, j) ? height.of(r, i * tile, j * tile) : Float.NaN;
            top[a * side + b] = v + ground[a * side + b];
        }
        for (int a = 0; a < side; a++) for (int b = 0; b < side; b++) {
            float y = top[a * side + b];
            if (Float.isNaN(y)) continue;
            int i = a - n - 1, j = b - n - 1;
            float x = i * tile, z = j * tile, low = y;
            boolean edge = false;
            for (int q = 0; q < 4; q++) {
                int c = a + (q == 0 ? 1 : q == 1 ? -1 : 0), d = b + (q == 2 ? 1 : q == 3 ? -1 : 0);
                float near = c < 0 || d < 0 || c >= side || d >= side ? Float.NaN : top[c * side + d];
                if (Float.isNaN(near)) edge = true;
                else low = Math.min(low, near);
            }
            if (edge) low = Math.min(low, ground[a * side + b] - 1);
            s.add(n == SMALL ? Bits.SPOT[Math.floorMod(i * 3 + j * 5, 4)] : Bits.TILE[Math.floorMod(i, 8) * 8 + Math.floorMod(j, 8)], x, y, z, STILL, k * 1.02F, 1, k * 1.02F);
            if (y - low > 0.06F) s.add(Bits.WALL[Math.floorMod(i * 7 + j * 3, 4)], x, y, z, STILL, k, Math.min(3, (y - low + 1) / 28), k);
            s.add(Bits.SHEET[Math.floorMod(i * 5 + j, 4)], x, y + 2.2F, z, STILL, k, 1, k);
        }
    }

    /** Le sol sous ce point de la nappe. */
    private static float under(VenomEntity e, float radius, int n, float x, float z) {
        int side = 2 * n + 3, a = Math.round(x / radius * n) + n + 1, b = Math.round(z / radius * n) + n + 1;
        return e.relief == null || a < 0 || b < 0 || a >= side || b >= side ? Float.NaN : e.relief[a * side + b];
    }

    // ------------------------------------------------------------------ l'eclaboussure

    static void splash(VenomEntity e, float t, PoseStack pose, MultiBufferSource buffers, int light) {
        Swarm s = bits();
        float size = e.value(), grow = smooth((t + 1) / 5) * smooth((VenomEntity.SPLASH_LIFE - t) / 9);
        disc(s, e, 22 * size, SMALL, (r, x, z) -> r > grow * 1.05F ? Float.NaN : 1.2F + 2.2F * size * (1 - r) + 0.8F * Mth.sin(r * 5 - t * 0.5F));
        int seed = e.getId();
        if (t < 18) for (int i = 0; i < 11; i++) {
            float a = i * 2.399F + 0.4F * random(i, seed), v = (1.3F + 1.4F * random(i, seed + 5)) * size, up = (3.4F + 2.4F * random(i, seed + 7)) * size;
            float y = up * t - 0.36F * t * t * size;
            if (y > -2) s.add(Bits.DROP, Mth.cos(a) * v * t * 1.5F, y, Mth.sin(a) * v * t * 1.5F,
                    new Quaternionf().rotationY(-a).rotateZ(-(up - 0.72F * t * size) * 9 * Mth.DEG_TO_RAD), size * 1.35F * (1 - t / 24));
        }
        for (int i = 0; i < 6; i++) {
            float u = (t + 1) / 26 + i * 0.05F, a = i * 1.05F + 0.5F, out = (6 + 20 * u) * size;
            if (u < 1) puff(s, i, Mth.cos(a) * out, (5 + 24 * u) * size, Mth.sin(a) * out, i * 60 + t * 4, size * 0.95F * swell(u));
        }
        pose.pushPose();
        pose.scale(UNIT, UNIT, UNIT);
        s.draw(pose, buffers, light);
        pose.popPose();
    }

    // ------------------------------------------------------------------ le nuage

    /** Les amas de brume montent, tournent autour du centre, gonflent puis se dissipent ; "facing" : vers ou regarde le crane. */
    static void cloud(VenomEntity e, float t, Vec3 at, Quaternionf facing, Vec3 eye, PoseStack pose, MultiBufferSource buffers, int light) {
        float radius = e.value() * 16, scale = radius / 64, life = VenomEntity.CLOUD_LIFE;
        float grow = smooth((t + 3) / 14) * smooth((life - t) / 14), out = smooth((t - 6) / 14) * smooth((life - 6 - t) / 12);
        pose.pushPose();
        pose.scale(UNIT, UNIT, UNIT);
        if (out > 0.01F) {
            // le crane du geant sort de la brume ; sa machoire claque a chaque seconde, quand le nuage ronge
            float beat = (t - 10) % 20, open = t > 8 ? smooth((beat - 12) / 5) * (1 - smooth((beat - 18.4F) / 1.6F)) : 0, k = scale * 0.80F * (0.6F + 0.4F * out);
            VenomRenderer.Frame f = new VenomRenderer.Frame(ZoanModel.of("venom_giant"));
            int head = f.m.bone("tete");
            f.spin("machoire", 2 - 30 * open, 0, 0);
            VenomRenderer.smoke(f, t, 0);
            float[] o = f.m.pivot[head];
            pose.pushPose();
            pose.mulPose(facing);
            pose.translate(0, (-50 + 110 * out) * scale + 2 * Mth.sin(t * 0.09F), 0);
            pose.mulPose(ZoanModel.euler(8 + 5 * Mth.sin(t * 0.07F) - 14 * open, 24 * Mth.sin(t * 0.05F), 0));
            pose.scale(k, k, k);
            pose.translate(-o[0], -o[1], -o[2]);
            VenomRenderer.both(f, head, pose, buffers, light);
            pose.popPose();
        }
        // la brume s'ecarte devant le visage
        Vector3f front = facing.transform(new Vector3f(0, 0, -1));
        Swarm s = bits();
        int n = 58;
        float cx = (float) (eye.x - at.x) * 16, cy = (float) (eye.y - at.y) * 16, cz = (float) (eye.z - at.z) * 16;
        for (int i = 0; i < n; i++) {
            float u = fract(i * 0.618F + t * 0.0085F), q = Mth.sqrt((i + 0.5F) / n), a = i * 2.399F + t * 0.020F * (1.35F - 0.6F * q);
            float r = radius * q * (0.78F + 0.30F * u) * grow, rise = 56 * (1 - 0.62F * q * q) * u, y = (6 + rise) * grow * scale;
            float x = Mth.cos(a) * r, z = Mth.sin(a) * r, w = swell(u) * (1.5F + 0.9F * random(i, 2) + 0.35F * (1 - q)) * grow * scale;
            float ahead = Math.max(0, Mth.cos(a) * front.x + Mth.sin(a) * front.z);
            w *= 1 - 0.85F * ahead * ahead * smooth((rise / 56 - 0.01F) / 0.2F) * smooth((1.15F - q) / 0.25F) * out;
            if ((x - cx) * (x - cx) + (y - cy) * (y - cy) + (z - cz) * (z - cz) < 26 * 26) continue;
            puff(s, i, x, y, z, i * 37 + t * (i % 2 == 0 ? -1 : 1), w);
        }
        s.draw(pose, buffers, light);
        pose.popPose();
    }

    // ------------------------------------------------------------------ la maree

    static void pool(VenomEntity e, float t, Vec3 at, Vec3 eye, PoseStack pose, MultiBufferSource buffers, int light) {
        float radius = e.value() * 16, life = VenomEntity.POOL_LIFE, grow = Math.min(1, (t + 1) / 14) * Math.min(1, (life - t) / 10);
        float front = (t + 1) / 14 * 0.96F, crest = 25 * (1 - smooth((t - 11) / 9)) * smooth(front / 0.25F), second = t > 24 ? (t - 24) % 40 / 28 : 9;
        Swarm s = bits();
        disc(s, e, radius, WIDE, (r, x, z) -> {
            if (r > grow * 1.02F) return Float.NaN;
            float v = 1.8F + 0.8F * Mth.sin(r * 13 - t * 0.24F) + 0.6F * Mth.sin(x * 0.09F + t * 0.13F) * Mth.cos(z * 0.08F - t * 0.11F) + 1.6F * smooth((r - 0.86F) / 0.1F);
            // la grande vague du depart, puis une petite toutes les deux secondes
            if (crest > 0.1F) v += crest * bump((r - front) / 0.10F);
            if (second < 1.1F) v += 9 * (1 - 0.55F * second) * bump((r - second) / 0.06F);
            return v;
        });
        for (int i = 0; i < 14; i++) {
            float c = (t + i * 5.3F) / 34, u = fract(c), a = Mth.TWO_PI * random(i, Mth.floor(c)), r = radius * grow * 0.9F * Mth.sqrt(random(i, Mth.floor(c) + 40));
            float x = Mth.cos(a) * r, z = Mth.sin(a) * r, y = under(e, radius, WIDE, x, z);
            if (t > 12 && u < 0.9F && !Float.isNaN(y)) s.add(Bits.BUBBLE, x, y + 2 + 3 * u, z, spin(i * 40), (0.35F + 0.75F * random(i, 3)) * smooth(u * 1.5F) * grow);
        }
        float cx = (float) (eye.x - at.x) * 16, cy = (float) (eye.y - at.y) * 16, cz = (float) (eye.z - at.z) * 16;
        for (int i = 0; i < 26; i++) {
            float u = fract(i * 0.618F + t * 0.010F), a = i * 2.399F + t * 0.006F, r = radius * grow * (0.80F + 0.34F * u), x = Mth.cos(a) * r, z = Mth.sin(a) * r;
            float y = under(e, radius, WIDE, x * 0.9F, z * 0.9F);
            if (Float.isNaN(y) || (x - cx) * (x - cx) + (y - cy) * (y - cy) + (z - cz) * (z - cz) < 26 * 26) continue;
            puff(s, i, x, y + 3 + 9 * u, z, i * 40 + t, swell(u) * (0.75F + 0.6F * random(i, 8)) * grow);
        }
        Swarm arms = new Swarm(ZoanModel.of("venom_hydra"));
        for (int i = 0; i < 6; i++) {
            float up = smooth((t - 10 - i * 2) / 11) * smooth((life - 6 - t) / 10), a = i * Mth.PI / 3 + 0.35F, r = radius * (0.60F + 0.10F * random(i, 4));
            float x = Mth.cos(a) * r, z = Mth.sin(a) * r, y = under(e, radius, WIDE, x, z);
            if (up > 0.02F && !Float.isNaN(y)) tentacle(arms, new Vector3f(x, y - 4, z), a, t, up, 0.30F + 0.07F * random(i, 6), i * 1.9F);
        }
        pose.pushPose();
        pose.scale(UNIT, UNIT, UNIT);
        arms.draw(pose, buffers, light);
        s.draw(pose, buffers, light);
        pose.popPose();
    }

    private static float bump(float d) { return (float) Math.exp(-d * d); }

    /** Une queue de l'hydre sort de la nappe, ondule et fouette vers l'exterieur. */
    private static void tentacle(Swarm s, Vector3f base, float side, float t, float up, float size, float phase) {
        int n = VenomRenderer.TAIL;
        Vector3f out = new Vector3f(Mth.cos(side), 0, Mth.sin(side)), across = new Vector3f(-Mth.sin(side), 0, Mth.cos(side));
        Vector3f[] points = new Vector3f[n + 1];
        points[0] = base;
        float lash = Math.max(0, Mth.sin(t * 0.115F + phase));
        lash *= lash * lash;
        for (int i = 0; i < n; i++) {
            float u = (i + 1F) / n, bend = u * (0.55F + 1.25F * lash) * (1.1F - 0.2F * Mth.sin(t * 0.09F + phase)), sway = 0.55F * u * Mth.sin(t * 0.13F - i * 0.55F + phase * 2);
            Vector3f way = new Vector3f(0, Mth.cos(bend), 0).add(new Vector3f(out).mul(Mth.sin(bend))).add(new Vector3f(across).mul(sway)).normalize();
            points[i + 1] = way.mul(VenomRenderer.tailLength(s.m, i) * size * (0.35F + 0.65F * up)).add(points[i]);
        }
        VenomRenderer.Segment[] parts = VenomRenderer.along(points, null);
        for (int i = 0; i < n; i++) {
            float wide = size * (0.5F + 0.5F * up);
            s.add(s.m.bone("queue0_" + i), points[i].x, points[i].y, points[i].z, parts[i].turn(), wide, parts[i].length() / VenomRenderer.tailLength(s.m, i), wide);
        }
    }

    // ------------------------------------------------------------------ sous les pieds du corps venimeux

    /** Une petite flaque ronde et plate, dessinee sur place (repere en pixels, y vers le haut). */
    static void puddle(Swarm s, float t, float size) {
        for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++) {
            float r = Mth.sqrt(i * i + j * j) / 3;
            if (r > 0.86F + 0.2F * random(i, j)) continue;
            float y = 0.5F + 0.35F * Mth.sin(r * 5 - t * 0.3F), k = 3.6F * size / 16;
            s.add(Bits.SPOT[Math.floorMod(i * 3 + j * 5, 4)], i * 3.6F * size, y, j * 3.6F * size, STILL, k * 1.02F, 1, k * 1.02F);
            s.add(Bits.WALL[Math.floorMod(i * 7 + j * 3, 4)], i * 3.6F * size, y, j * 3.6F * size, STILL, k, 0.05F, k);
        }
    }

    private VenomBits() {}
}
