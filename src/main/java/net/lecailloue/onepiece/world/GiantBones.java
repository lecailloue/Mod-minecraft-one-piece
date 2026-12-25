package net.lecailloue.onepiece.world;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;

/**
 * Les squelettes geants d'anciens monstres, en blocs d'os : un leviathan serpentin, un saurien au long cou, un
 * tyran bipede. Tres rares au fond de la mer, plus nombreux dans l'ile prehistorique.
 */
public final class GiantBones extends Feature<NoneFeatureConfiguration> {
    public enum Kind { SERPENT, SAURIAN, TYRANT }

    static final int SEA_CELL = 5200, LAND_CELL = 70, REACH = 60;
    private static final String BONE = "bone_block", TOOTH = "calcite", DARK = "bone_block|y";

    public record Skeleton(Kind kind, int x, int z, int rot, long seed) {}

    private static final Map<Long, Blueprint> CACHE = new LinkedHashMap<>(8, 0.75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Long, Blueprint> eldest) { return size() > 12; }
    };

    private final boolean land;

    public GiantBones(boolean land) {
        super(NoneFeatureConfiguration.CODEC);
        this.land = land;
    }

    // ------------------------------------------------------------------ les plans

    public static Blueprint plan(Kind kind, long seed) {
        synchronized (CACHE) {
            return CACHE.computeIfAbsent(seed * 7 + kind.ordinal(), k -> build(kind, seed).centered());
        }
    }

    private static Blueprint build(Kind kind, long seed) {
        Random r = new Random(seed);
        Blueprint b = new Blueprint();
        switch (kind) {
            case SERPENT -> serpent(b, r);
            case SAURIAN -> saurian(b, r);
            case TYRANT -> tyrant(b, r);
        }
        return b;
    }

    /** Un arc de cote : part de la colonne a (y0), monte et redescend, d'un cote ou de l'autre (side = +1 / -1). */
    private static void rib(Blueprint b, int x, int y0, int z0, double rx, double ry, int side, double lean) {
        int steps = (int) (Math.PI * Math.max(rx, ry));
        for (int i = 0; i <= steps; i++) {
            double a = Math.PI * 0.5 * i / steps;
            int z = z0 + side * (int) Math.round(Math.sin(a) * rx);
            int y = y0 + (int) Math.round(Math.cos(a) * ry);
            b.set(x + (int) Math.round(lean * Math.sin(a)), y, z, BONE);
            if (i > 0 && i % 5 == 0) b.set(x, y, z + side, BONE);
        }
    }

    private static void skull(Blueprint b, int hx, int hy, int hz, int len, int height, int width, double snout, boolean horns, Random r) {
        // le crane : un volume plein a l'arriere, qui s'affine en museau
        for (int i = 0; i < len; i++) {
            double t = i / (double) (len - 1);
            double w = width * (1 - (1 - snout) * Math.pow(t, 1.5)), hh = height * (1 - 0.55 * t);
            for (int z = (int) -Math.ceil(w); z <= Math.ceil(w); z++) {
                for (int y = 0; y <= Math.ceil(hh); y++) {
                    double e = (z * z) / (w * w + 0.01) + (y - hh * 0.4) * (y - hh * 0.4) / (hh * hh * 0.5 + 0.5);
                    if (e <= 1.4) b.set(hx + i, hy + 2 + y, hz + z, BONE);
                }
            }
            // la machoire du bas et les dents
            if (i > len * 0.25) {
                double jw = Math.max(1, w * 0.8);
                for (int z = (int) -Math.floor(jw); z <= Math.floor(jw); z++) {
                    if (Math.abs(z) >= jw - 0.5 || i > len * 0.9) b.set(hx + i, hy + 1, hz + z, BONE);
                }
                if (i % 2 == 0) {
                    int tw = (int) Math.floor(w) - 1;
                    for (int sgn = -1; sgn <= 1; sgn += 2) {
                        b.set(hx + i, hy + 1, hz + sgn * Math.max(1, tw), TOOTH);
                        b.set(hx + i, hy + 2, hz + sgn * Math.max(1, tw), TOOTH);
                    }
                }
            }
        }
        // les orbites vides
        int ex = hx + (int) (len * 0.38);
        for (int sgn = -1; sgn <= 1; sgn += 2) {
            for (int dx = 0; dx < 2; dx++) for (int dy = 0; dy < 2; dy++) {
                int z = hz + sgn * (int) Math.max(1, width * 0.7);
                b.remove(ex + dx, hy + 2 + (int) (height * 0.5) + dy, z);
                b.remove(ex + dx, hy + 2 + (int) (height * 0.5) + dy, z - sgn);
            }
        }
        // l'ouverture du nez
        b.remove(hx + len - 1, hy + 2 + 1, hz);
        if (horns) {
            for (int sgn = -1; sgn <= 1; sgn += 2) {
                for (int k = 0; k < 6; k++) b.set(hx + 1 - k / 2, hy + 2 + height + k, hz + sgn * (width - 1 + k / 2), TOOTH);
            }
        }
    }

    private static void serpent(Blueprint b, Random r) {
        int length = 56 + r.nextInt(24);
        double phase = r.nextDouble() * 6, amp = 4 + r.nextDouble() * 3;
        int headX = length;
        for (int i = 0; i <= length; i++) {
            double t = i / (double) length;
            int z = (int) Math.round(Math.sin(i * 0.17 + phase) * amp * (0.4 + 0.6 * (1 - t)));
            int zNext = (int) Math.round(Math.sin((i + 1) * 0.17 + phase) * amp * (0.4 + 0.6 * (1 - t)));
            b.set(i, 1, z, DARK);
            b.set(i, 2, z, BONE);
            if (zNext != z) b.set(i, 1, z + Integer.signum(zNext - z), BONE);
            // la queue s'affine, le corps a des cotes
            double body = Math.sin(Math.PI * Math.min(1, Math.max(0, (t - 0.04) / 0.9))) ;
            if (i > 6 && i < length - 8 && i % 3 == 0) {
                double rr = 2 + 6.5 * Math.pow(body, 0.7);
                rib(b, i, 2, z, rr, rr * 1.15, 1, 0.8);
                rib(b, i, 2, z, rr, rr * 1.15, -1, 0.8);
            }
            if (i % 4 == 0 && t < 0.9 && t > 0.08) {
                b.set(i, 3, z, TOOTH);
                if (i % 8 == 0) b.set(i, 4, z, TOOTH);
            }
        }
        int hz = (int) Math.round(Math.sin(length * 0.17 + phase) * amp * 0.4);
        skull(b, headX, 0, hz, 13, 6, 5, 0.45, true, r);
        // la mache du cou qui releve la tete
        for (int k = 0; k < 4; k++) b.set(headX - 1 + k, 2 + k / 2, hz, BONE);
    }

    private static void saurian(Blueprint b, Random r) {
        int body = 20 + r.nextInt(5), neck = 18 + r.nextInt(5), tail = 26 + r.nextInt(8), leg = 11;
        int y = leg + 1;
        // la colonne : queue basse, dos horizontal, long cou en arc
        for (int i = -tail; i < body; i++) {
            double t = i < 0 ? -i / (double) tail : 0;
            int yy = y - (int) Math.round(Math.pow(t, 1.7) * (y - 2));
            int z = i < 0 ? (int) Math.round(Math.sin(-i * 0.15) * 2 * t) : 0;
            b.set(i, yy, z, DARK);
            b.set(i, yy + 1, z, BONE);
            if (i < 0 && i % 2 == 0 && t < 0.8) b.set(i, yy - 1, z, BONE);
        }
        int nx = body, ny = y;
        for (int i = 0; i < neck; i++) {
            double t = i / (double) neck;
            int x = body + (int) Math.round(t * 16 + 3 * t * t), yy = y + (int) Math.round(Math.sin(t * Math.PI * 0.55) * 18);
            b.set(x, yy, 0, DARK);
            b.set(x, yy + 1, 0, BONE);
            b.set(x, yy - 1, 0, BONE);
            nx = x;
            ny = yy;
            if (i % 3 == 0 && i > 1) {
                b.set(x, yy, 1, BONE);
                b.set(x, yy, -1, BONE);
            }
        }
        // les cotes
        for (int i = 3; i < body - 1; i += 2) {
            double t = (i - 3) / (double) (body - 4);
            double rr = 3 + 5.5 * Math.sin(Math.PI * (0.1 + 0.8 * t));
            rib(b, i, y - 1, 0, rr * 0.9, -rr * 1.5, 1, 0.5);
            rib(b, i, y - 1, 0, rr * 0.9, -rr * 1.5, -1, 0.5);
        }
        // les pattes : bassin et epaule, colonnes d'os terminees par des pieds
        for (int[] c : new int[][]{{2, 1}, {2, -1}, {body - 3, 1}, {body - 3, -1}}) {
            int z = c[1] * 4;
            b.line(c[0], y - 1, c[1] * 2, c[0], y - 3, z, BONE, 1);
            b.line(c[0], y - 3, z, c[0], 1, z, BONE, 1);
            b.box(c[0] - 2, 0, z - 2, c[0] + 2, 0, z + 2, BONE);
            b.set(c[0] + 3, 0, z, TOOTH);
            b.set(c[0] + 3, 0, z + (z > 0 ? 1 : -1), TOOTH);
        }
        skull(b, nx, ny - 1, 0, 8, 3, 3, 0.55, false, r);
    }

    private static void tyrant(Blueprint b, Random r) {
        int body = 17, tail = 20, y = 12;
        for (int i = -tail; i < body; i++) {
            double t = i < 0 ? -i / (double) tail : 0;
            int yy = y - (int) Math.round(t * t * 6) + (i < -4 ? 1 : 0);
            b.set(i, yy, 0, DARK);
            b.set(i, yy + 1, 0, BONE);
            if (i < 0 && i % 2 == 0 && t < 0.7) b.set(i, yy - 1, 0, BONE);
        }
        // le cou courbe
        for (int i = 0; i < 6; i++) {
            b.set(body + i, y + (int) Math.round(i * 0.9), 0, DARK);
            b.set(body + i, y + (int) Math.round(i * 0.9) + 1, 0, BONE);
        }
        // les cotes
        for (int i = 2; i < body; i += 2) {
            double t = (i - 2) / (double) (body - 3);
            double rr = 3 + 3.5 * Math.sin(Math.PI * (0.1 + 0.8 * t));
            rib(b, i, y, 0, rr, -rr * 1.45, 1, 0.4);
            rib(b, i, y, 0, rr, -rr * 1.45, -1, 0.4);
        }
        // les puissantes pattes arriere : cuisse, tibia penche, pied a trois doigts
        for (int sgn = -1; sgn <= 1; sgn += 2) {
            int z = sgn * 4;
            b.line(2, y - 2, z, 5, y - 6, z, BONE, 1);
            b.line(5, y - 6, z, 1, 4, z, BONE, 1);
            b.line(1, 3, z, 1, 0, z, BONE, 1);
            for (int toe = -1; toe <= 1; toe++) b.line(1, 0, z, 6, 0, z + toe * 2, BONE, 0);
            b.set(7, 0, z, TOOTH);
            // les petits bras
            b.line(body - 3, y - 3, sgn * 3, body, y - 6, sgn * 3, BONE, 0);
            b.set(body + 1, y - 6, sgn * 3, TOOTH);
        }
        skull(b, body + 5, y + 4, 0, 13, 7, 4, 0.6, false, r);
    }

    // ------------------------------------------------------------------ emplacements

    private static final Kind[] KINDS = Kind.values();

    /** Le squelette de la case, ou null. */
    public static Skeleton cell(long worldSeed, boolean land, int i, int k) {
        int cell = land ? LAND_CELL : SEA_CELL;
        if (Shipwrecks.rnd(worldSeed, i, k, land ? 301 : 311) > (land ? 0.3 : 0.35)) return null;
        int x = i * cell + 15 + (int) (Shipwrecks.rnd(worldSeed, i, k, 302) * (cell - 30)), z = k * cell + 15 + (int) (Shipwrecks.rnd(worldSeed, i, k, 303) * (cell - 30));
        Kind kind = KINDS[(int) (Shipwrecks.rnd(worldSeed, i, k, 304) * KINDS.length)];
        // en mer, surtout des leviathans
        if (!land && Shipwrecks.rnd(worldSeed, i, k, 305) < 0.5) kind = Kind.SERPENT;
        int rot = (int) (Shipwrecks.rnd(worldSeed, i, k, 306) * 4);
        long seed = (long) (Shipwrecks.rnd(worldSeed, i, k, 307) * 1e9);
        if (land) {
            Islands.Island island = prehistoric();
            if (island == null) return null;
            if (Terrain.distance(island, x, z) > 0.8 || Terrain.islandAt(x, z) != island.index()) return null;
            // la place doit etre au sec, assez haute et a peu pres plate
            double lo = 999, hi = -999;
            for (int dx = -14; dx <= 14; dx += 7) for (int dz = -14; dz <= 14; dz += 7) {
                double h = Terrain.height(x + dx, z + dz);
                lo = Math.min(lo, h);
                hi = Math.max(hi, h);
            }
            if (lo < Terrain.SEA + 3 || hi - lo > 9) return null;
        } else {
            if (Chart.taken(x, z, 60)) return null;
            for (int dx = -30; dx <= 30; dx += 30) for (int dz = -30; dz <= 30; dz += 30) {
                if (Terrain.islandAt(x + dx, z + dz) >= 0 || Terrain.microAt(x + dx, z + dz) >= 0) return null;
                if (Terrain.height(x + dx, z + dz) > Terrain.SEA - 10) return null;
            }
        }
        return new Skeleton(kind, x, z, rot, seed);
    }

    static Islands.Island prehistoric() {
        for (Islands.Island island : Islands.ALL) if (island.key().equals("prehistoire")) return island;
        return null;
    }

    public static int baseY(Skeleton s, boolean land) {
        double lo = 999, sum = 0;
        int n = 0;
        for (int dx = -12; dx <= 12; dx += 6) for (int dz = -12; dz <= 12; dz += 6) {
            double h = Terrain.height(s.x() + dx, s.z() + dz);
            lo = Math.min(lo, h);
            sum += h;
            n++;
        }
        return land ? (int) Math.floor(lo) : (int) Math.floor(sum / n) - 1;
    }

    public static void paste(LevelAccessor level, Skeleton s, int baseY, boolean land, boolean clip, int x0, int z0) {
        Blueprint plan = plan(s.kind(), s.seed());
        if (land) plan.clear(level, s.x(), baseY, s.z(), s.rot(), 3, x0, z0);
        plan.paste(level, RandomSource.create(s.seed()), s.x(), baseY, s.z(), s.rot(), 0, 0, clip, x0, z0, land);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        int cell = land ? LAND_CELL : SEA_CELL;
        if (land) {
            Islands.Island island = prehistoric();
            if (island == null || Math.abs(x0 - island.x()) > island.radius() * 1.1 || Math.abs(z0 - island.z()) > island.radius() * 1.1) return true;
        }
        for (int i = Math.floorDiv(x0 - REACH, cell); i <= Math.floorDiv(x0 + 15 + REACH, cell); i++) {
            for (int k = Math.floorDiv(z0 - REACH, cell); k <= Math.floorDiv(z0 + 15 + REACH, cell); k++) {
                Skeleton s = cell(level.getSeed(), land, i, k);
                if (s != null) paste(level, s, baseY(s, land), land, true, x0, z0);
            }
        }
        return true;
    }
}
