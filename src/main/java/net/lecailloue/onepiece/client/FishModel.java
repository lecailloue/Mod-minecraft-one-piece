package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.SeaFish;

import java.util.Arrays;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Les modeles en petits cubes des animaux de mer, construits ici par des formes simples (ellipsoides, lignes,
 * boites) puis dessines face par face. L'avant est du cote +Z, le haut vers +Y. Les coordonnees sont des
 * cellules : la cellule x occupe de x a x+1 ; une forme symetrique se miroite avec x -> -x-1.
 */
final class FishModel {
    enum Wave { LATERAL, VERTICAL, FLAP, PULSE, KRAKEN, NONE }

    private static final Map<SeaFish.Kind, FishModel> CACHE = new EnumMap<>(SeaFish.Kind.class);
    static final int[][] NORMAL = SeaModel.NORMAL;

    final float[] corners;
    final byte[] side;
    final int[] argb;
    final boolean[] glow;
    final int faces;
    final float zMin, zMax, xMax, unit, amp, speed;
    final Wave wave;

    private FishModel(Vox v, float unit, Wave wave, float amp, float speed) {
        this.unit = unit;
        this.wave = wave;
        this.amp = amp;
        this.speed = speed;
        float[] c = new float[v.cells.size() * 6 * 12];
        byte[] s = new byte[v.cells.size() * 6];
        int[] a = new int[v.cells.size() * 6];
        boolean[] g = new boolean[v.cells.size() * 6];
        int n = 0, zLo = Integer.MAX_VALUE, zHi = Integer.MIN_VALUE, xHi = 1;
        for (Map.Entry<Long, Integer> e : v.cells.entrySet()) {
            int[] p = Vox.unkey(e.getKey());
            zLo = Math.min(zLo, p[2]);
            zHi = Math.max(zHi, p[2] + 1);
            xHi = Math.max(xHi, Math.max(Math.abs(p[0]), Math.abs(p[0] + 1)));
            for (int f = 0; f < 6; f++) {
                int[] nrm = NORMAL[f];
                if (v.cells.containsKey(Vox.key(p[0] + nrm[0], p[1] + nrm[1], p[2] + nrm[2]))) continue;
                int axis = nrm[0] != 0 ? 0 : nrm[1] != 0 ? 1 : 2, u = (axis + 1) % 3, w = (axis + 2) % 3;
                int[] origin = {p[0], p[1], p[2]};
                if (nrm[axis] > 0) origin[axis]++;
                // toujours dans le sens direct vu du dehors
                int one = nrm[axis] > 0 ? u : w, two = nrm[axis] > 0 ? w : u;
                for (int k = 0; k < 4; k++) {
                    int[] q = origin.clone();
                    if (k == 1 || k == 2) q[one]++;
                    if (k == 2 || k == 3) q[two]++;
                    c[n * 12 + k * 3] = q[0];
                    c[n * 12 + k * 3 + 1] = q[1];
                    c[n * 12 + k * 3 + 2] = q[2];
                }
                s[n] = (byte) f;
                a[n] = e.getValue();
                g[n] = v.glow.contains(e.getKey());
                n++;
            }
        }
        corners = Arrays.copyOf(c, n * 12);
        side = Arrays.copyOf(s, n);
        argb = Arrays.copyOf(a, n);
        glow = Arrays.copyOf(g, n);
        faces = n;
        zMin = zLo;
        zMax = zHi;
        xMax = xHi;
    }

    static synchronized FishModel of(SeaFish.Kind kind) {
        return CACHE.computeIfAbsent(kind, FishModel::build);
    }

    // ------------------------------------------------------------------ les outils de construction

    interface Paint { int at(int x, int y, int z); }

    static int rgb(int r, int g, int b) { return 0xFF000000 | clamp(r) << 16 | clamp(g) << 8 | clamp(b); }

    private static int clamp(int v) { return Math.max(0, Math.min(255, v)); }

    static double noise(int x, int y, int z, int salt) {
        long h = x * 73856093L ^ y * 19349663L ^ z * 83492791L ^ salt * 2654435761L;
        h ^= h >>> 13;
        h *= 0x5bd1e995L;
        h ^= h >>> 15;
        return (h & 0xFFFF) / 65535.0;
    }

    private static int shade(int c, double f) {
        return rgb((int) (((c >> 16) & 255) * f), (int) (((c >> 8) & 255) * f), (int) ((c & 255) * f));
    }

    static final class Vox {
        final Map<Long, Integer> cells = new HashMap<>();
        final Set<Long> glow = new HashSet<>();

        static long key(int x, int y, int z) { return ((long) (x + 512) << 20) | ((long) (y + 512) << 10) | (z + 512); }

        static int[] unkey(long k) { return new int[]{(int) ((k >> 20) & 1023) - 512, (int) ((k >> 10) & 1023) - 512, (int) (k & 1023) - 512}; }

        void set(int x, int y, int z, int color) { cells.put(key(x, y, z), color); }

        void sym(int x, int y, int z, int color) {
            set(x, y, z, color);
            set(-x - 1, y, z, color);
        }

        void lit(int x, int y, int z, int color) {
            set(x, y, z, color);
            glow.add(key(x, y, z));
        }

        boolean has(int x, int y, int z) { return cells.containsKey(key(x, y, z)); }

        void erase(int x, int y, int z) { cells.remove(key(x, y, z)); }

        void ell(double cx, double cy, double cz, double rx, double ry, double rz, Paint paint) {
            for (int x = (int) Math.floor(cx - rx); x <= Math.ceil(cx + rx); x++) {
                for (int y = (int) Math.floor(cy - ry); y <= Math.ceil(cy + ry); y++) {
                    for (int z = (int) Math.floor(cz - rz); z <= Math.ceil(cz + rz); z++) {
                        double dx = (x + 0.5 - cx) / rx, dy = (y + 0.5 - cy) / ry, dz = (z + 0.5 - cz) / rz;
                        if (dx * dx + dy * dy + dz * dz <= 1) set(x, y, z, paint.at(x, y, z));
                    }
                }
            }
        }

        /** Meme forme des deux cotes (centre a cx > 0). */
        void ellSym(double cx, double cy, double cz, double rx, double ry, double rz, Paint paint) {
            ell(cx, cy, cz, rx, ry, rz, paint);
            ell(-cx, cy, cz, rx, ry, rz, (x, y, z) -> paint.at(-x - 1, y, z));
        }

        void box(int x0, int y0, int z0, int x1, int y1, int z1, int color) {
            for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) set(x, y, z, color);
        }

        void line(double x0, double y0, double z0, double x1, double y1, double z1, int color) {
            int steps = (int) Math.ceil(Math.max(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)), Math.abs(z1 - z0))) * 2;
            for (int i = 0; i <= steps; i++) {
                double t = steps == 0 ? 0 : i / (double) steps;
                set((int) Math.floor(x0 + (x1 - x0) * t), (int) Math.floor(y0 + (y1 - y0) * t), (int) Math.floor(z0 + (z1 - z0) * t), color);
            }
        }

        /** Un oeil noir sur la peau de chaque cote, a la hauteur y et a la profondeur z. */
        void eye(int y, int z, int color) {
            for (int x = 12; x >= 0; x--) {
                if (has(x, y, z)) {
                    set(x, y, z, color);
                    set(-x - 1, y, z, color);
                    return;
                }
            }
        }

        /** Le contour de peau (cellules a l'air libre dessus) est repeint par la fonction. */
        void paintTop(Paint paint) {
            for (Map.Entry<Long, Integer> e : new HashMap<>(cells).entrySet()) {
                int[] p = unkey(e.getKey());
                if (!has(p[0], p[1] + 1, p[2])) set(p[0], p[1], p[2], paint.at(p[0], p[1], p[2]));
            }
        }

        /** Un grain discret sur chaque cube pour que le modele ne soit pas plat. */
        void grain(double amount) {
            for (Map.Entry<Long, Integer> e : cells.entrySet()) {
                if (glow.contains(e.getKey())) continue;
                int[] p = unkey(e.getKey());
                e.setValue(shade(e.getValue(), 1 - amount / 2 + amount * noise(p[0], p[1], p[2], 5)));
            }
        }
    }

    // ------------------------------------------------------------------ les animaux

    private static final int BLACK = rgb(18, 18, 24), WHITE = rgb(240, 240, 235);

    private static FishModel build(SeaFish.Kind kind) {
        Vox v = new Vox();
        float unit;
        Wave wave = Wave.LATERAL;
        float amp = 0.1F, speed = 0.35F;
        switch (kind) {
            case TUNA -> {
                unit = 0.125F;
                amp = 0.08F;
                tuna(v);
            }
            case DOLPHIN -> {
                unit = 0.125F;
                wave = Wave.VERTICAL;
                amp = 0.09F;
                speed = 0.28F;
                dolphin(v);
            }
            case SHARK -> {
                unit = 0.125F;
                amp = 0.07F;
                speed = 0.25F;
                shark(v);
            }
            case RAY -> {
                unit = 0.125F;
                wave = Wave.FLAP;
                amp = 0.22F;
                speed = 0.22F;
                ray(v);
            }
            case OCTOPUS -> {
                unit = 0.09F;
                amp = 0.14F;
                speed = 0.2F;
                octopus(v);
            }
            case EEL -> {
                unit = 0.1F;
                amp = 0.16F;
                speed = 0.3F;
                eel(v, 11, 1.4, false);
            }
            case MORAY -> {
                unit = 0.1F;
                amp = 0.12F;
                speed = 0.25F;
                eel(v, 8, 2.2, true);
            }
            case PELICAN -> {
                unit = 0.075F;
                amp = 0.12F;
                speed = 0.22F;
                pelican(v);
            }
            case LOBSTER -> {
                unit = 0.04F;
                wave = Wave.NONE;
                lobster(v);
            }
            case JELLY_MOON -> {
                unit = 0.08F;
                wave = Wave.PULSE;
                amp = 0.1F;
                speed = 0.18F;
                jelly(v, 6, 3, 8, 7, 0);
            }
            case JELLY_BELL -> {
                unit = 0.08F;
                wave = Wave.PULSE;
                amp = 0.12F;
                speed = 0.2F;
                jelly(v, 4, 5, 10, 13, 1);
            }
            case JELLY_LANTERN -> {
                unit = 0.07F;
                wave = Wave.PULSE;
                amp = 0.1F;
                speed = 0.16F;
                jelly(v, 3, 4, 6, 8, 2);
            }
            case CRAB_RED -> {
                unit = 0.04F;
                wave = Wave.NONE;
                crabRed(v);
            }
            case CRAB_SPIDER -> {
                unit = 0.05F;
                wave = Wave.NONE;
                crabSpider(v);
            }
            case PUFFER -> {
                unit = 0.05F;
                amp = 0.08F;
                speed = 0.5F;
                puffer(v);
            }
            case MANTA -> {
                unit = 0.125F;
                wave = Wave.FLAP;
                amp = 0.2F;
                speed = 0.18F;
                manta(v);
            }
            case ARAPAIMA -> {
                unit = 0.125F;
                amp = 0.07F;
                speed = 0.3F;
                arapaima(v);
            }
            case SEAHORSE -> {
                unit = 0.04F;
                amp = 0.05F;
                speed = 0.4F;
                seahorse(v);
            }
            case STARFISH -> {
                unit = 0.05F;
                wave = Wave.NONE;
                starfish(v);
            }
            case SUNFISH -> {
                unit = 0.1F;
                amp = 0.06F;
                speed = 0.25F;
                sunfish(v);
            }
            case ANGLER -> {
                unit = 0.07F;
                amp = 0.07F;
                speed = 0.3F;
                angler(v);
            }
            case ANGEL -> {
                unit = 0.05F;
                amp = 0.08F;
                speed = 0.5F;
                angel(v);
            }
            case TANG -> {
                unit = 0.05F;
                amp = 0.09F;
                speed = 0.5F;
                tang(v);
            }
            case CLOWN -> {
                unit = 0.04F;
                amp = 0.1F;
                speed = 0.5F;
                clown(v);
            }
            default -> {
                unit = 0.05F;
                amp = 0.1F;
                speed = 0.5F;
                common(v);
            }
        }
        v.grain(0.16);
        return new FishModel(v, unit, wave, amp, speed);
    }

    static FishModel kraken;

    /** Le kraken geant : le modele de la pieuvre, refait en grand avec de longs tentacules. */
    static synchronized FishModel kraken() {
        if (kraken == null) {
            Vox v = new Vox();
            octopus(v, 3, 9, 3.3, 10);
            v.grain(0.14);
            kraken = new FishModel(v, 0.5F, Wave.KRAKEN, 0.16F, 0.14F);
        }
        return kraken;
    }

    private static void tuna(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            if (cy > 0.9) return rgb(32, 62, 118);
            if (cy < -1.0) return rgb(226, 232, 238);
            return rgb(112, 150, 190);
        };
        v.ell(0, 0, 0, 2.4, 2.5, 6.4, body);
        v.ell(0, 0, 5.8, 1.6, 1.8, 2.4, body);
        v.ell(0, 0, -6.4, 1.0, 1.1, 1.9, (x, y, z) -> rgb(60, 90, 140));
        v.ell(0, 2.4, -9.0, 0.6, 2.6, 1.3, (x, y, z) -> rgb(36, 62, 110));
        v.ell(0, -2.4, -9.0, 0.6, 2.6, 1.3, (x, y, z) -> rgb(36, 62, 110));
        v.ell(0, 3.0, 0.5, 0.7, 1.5, 2.2, (x, y, z) -> rgb(30, 55, 105));
        for (int z = -3; z >= -7; z -= 2) {
            int top = (int) Math.floor(2.5 * Math.sqrt(Math.max(0, 1 - Math.pow(z / 6.4, 2))));
            v.sym(0, top, z, rgb(244, 212, 60));
            v.sym(0, -top - 1, z, rgb(244, 212, 60));
        }
        v.ellSym(3.0, -1.3, 2.5, 1.5, 0.45, 1.3, (x, y, z) -> rgb(60, 95, 145));
        v.eye(0, 5, BLACK);
    }

    private static void dolphin(Vox v) {
        Paint body = (x, y, z) -> y + 0.5 < -0.7 ? rgb(228, 234, 240) : (y + 0.5 > 1.4 ? rgb(70, 98, 128) : rgb(100, 132, 162));
        v.ell(0, 0, 0, 2.8, 2.8, 8.2, body);
        v.ell(0, 0.4, 8.0, 1.9, 1.9, 2.6, body);
        v.ell(0, -0.7, 11.6, 0.9, 0.8, 2.2, (x, y, z) -> rgb(150, 172, 190));
        v.ell(0, 0, -8.5, 1.5, 1.7, 4.2, (x, y, z) -> rgb(86, 116, 146));
        v.ell(0, 0, -13.2, 4.8, 0.55, 1.6, (x, y, z) -> rgb(70, 98, 128));
        v.ell(0, 3.3, -0.5, 0.6, 2.0, 1.7, (x, y, z) -> rgb(62, 88, 118));
        v.ellSym(3.2, -1.8, 3.5, 1.6, 0.45, 1.6, (x, y, z) -> rgb(80, 108, 138));
        v.eye(1, 9, BLACK);
        v.sym(1, -1, 11, rgb(70, 60, 70));
    }

    private static void shark(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            if (cy < -0.6) return rgb(238, 240, 238);
            if (cy < 0.2 + (z > 3 ? 0 : 0.8)) return rgb(168, 178, 186);
            return rgb(96, 108, 120);
        };
        v.ell(0, 0, 0, 3.2, 3.4, 11.5, body);
        v.ell(0, -0.3, 10.8, 2.2, 2.4, 3.8, body);
        v.ell(0, -0.6, 13.6, 1.1, 1.3, 1.6, body);
        v.ell(0, 0, -12.0, 1.5, 1.8, 4.0, (x, y, z) -> rgb(100, 112, 124));
        // la gueule et les dents
        v.box(-2, -3, 9, 1, -3, 13, rgb(70, 40, 48));
        for (int z = 9; z <= 13; z += 2) {
            v.set(-2, -2, z, WHITE);
            v.set(1, -2, z, WHITE);
        }
        // trois branchies de chaque cote
        for (int g = 0; g < 3; g++) {
            for (int y = -1; y <= 1; y++) {
                for (int x = 6; x >= 0; x--) {
                    if (v.has(x, y, 5 - g * 2)) {
                        v.set(x, y, 5 - g * 2, rgb(54, 62, 72));
                        v.set(-x - 1, y, 5 - g * 2, rgb(54, 62, 72));
                        break;
                    }
                }
            }
        }
        // nageoire dorsale a pointe vers l'arriere
        for (int h = 0; h < 6; h++) {
            int z0 = (int) Math.round(-1 - h * 0.7), z1 = (int) Math.round(3 - h * 0.9);
            for (int z = z0; z <= z1; z++) v.sym(0, 3 + h, z, rgb(88, 100, 112));
        }
        // nageoires pectorales
        for (int i = 0; i < 6; i++) {
            for (int z = 0; z < 3; z++) {
                v.set(3 + i, (int) Math.round(-2 - i * 0.4), 5 - i - z, rgb(90, 102, 114));
                v.set(-4 - i, (int) Math.round(-2 - i * 0.4), 5 - i - z, rgb(90, 102, 114));
            }
        }
        // queue : lobe haut long, lobe bas court
        for (int h = 0; h < 8; h++) {
            int z = (int) Math.round(-15 - h * 0.8);
            for (int d = 0; d < 3; d++) v.sym(0, 1 + h, z + d, rgb(92, 104, 116));
        }
        for (int h = 0; h < 5; h++) {
            int z = (int) Math.round(-15 - h * 0.6);
            for (int d = 0; d < 3; d++) v.sym(0, -2 - h, z + d, rgb(150, 160, 168));
        }
        v.eye(1, 12, BLACK);
    }

    private static void ray(Vox v) {
        Paint top = (x, y, z) -> {
            double n = noise(x, 0, z, 9);
            return n < 0.12 ? rgb(88, 62, 38) : n > 0.93 ? rgb(214, 196, 150) : rgb(146, 116, 78);
        };
        v.ell(0, 0, 0, 8.4, 1.5, 6.2, (x, y, z) -> y >= 0 ? top.at(x, y, z) : rgb(238, 232, 220));
        v.ell(0, 0.6, 5.2, 2.4, 1.6, 2.4, (x, y, z) -> top.at(x, y, z));
        // le dessus et le dessous sont separes : la face du bas est claire
        for (int i = 0; i < 18; i++) v.set(-1 + (i % 2), 0, -6 - i, rgb(80, 60, 42));
        for (int i = 0; i < 18; i++) v.set(-1 + (i % 2), 1, -6 - i, rgb(80, 60, 42));
        v.sym(0, 2, -7, rgb(214, 214, 200));
        v.sym(0, 2, -9, rgb(214, 214, 200));
        v.eye(1, 5, BLACK);
        v.sym(2, 1, 7, rgb(60, 44, 34));
    }

    private static void octopus(Vox v) { octopus(v, 1, 14, 0.7, 8); }

    /** Pieuvre a l'echelle sc ; len : nombre de pas de chaque tentacule ; stride : longueur d'un pas ; legs : nombre de tentacules. */
    private static void octopus(Vox v, int sc, int len, double stride, int legs) {
        Paint skin = (x, y, z) -> noise(x / sc, y / sc, z / sc, 17) < 0.12 ? rgb(170, 62, 54) : rgb(206, 86, 70);
        v.ell(0, 3.5 * sc, -1.5 * sc, 3.4 * sc, 4.4 * sc, 3.4 * sc, skin);
        v.ell(0, 0.5 * sc, 1.0 * sc, 3.6 * sc, 3.0 * sc, 3.6 * sc, skin);
        v.ellSym(3.1 * sc, 1.2 * sc, 2.2 * sc, 1.3 * sc, 1.5 * sc, 1.3 * sc, (x, y, z) -> rgb(240, 214, 130));
        for (int a = 0; a < sc; a++) for (int b = 0; b < sc * 2; b++) {
            v.sym(4 * sc + a - 1, (int) (1 * sc) + b, 3 * sc, BLACK);
        }
        // les tentacules trainent derriere, un peu ecartes
        int total = (int) (len * sc * stride / 0.7);
        for (int t = 0; t < legs; t++) {
            double angle = t * Math.PI * 2 / legs + 0.2;
            double bx = Math.cos(angle) * 2.4 * sc, bz = 1.0 * sc + Math.sin(angle) * 2.4 * sc;
            for (int i = 0; i < total; i++) {
                double f = i / (double) total;
                double x = bx + Math.cos(angle) * i * 0.35 + Math.sin(i * 0.9 / sc + t) * 0.7 * sc;
                double y = -2.0 * sc - i * 0.18;
                double z = bz - i * 0.7 + Math.sin(angle) * i * 0.2;
                int colour = (i / sc) % 3 == 1 ? rgb(244, 178, 160) : rgb(196, 78, 64);
                int thick = Math.max(1, (int) Math.round(sc * (1.8 - 1.2 * f)));
                for (int a = 0; a < thick; a++) for (int b = 0; b < thick; b++) v.set((int) Math.floor(x) + a, (int) Math.floor(y) + b, (int) Math.floor(z), colour);
            }
        }
    }

    /** Anguille (corps long et fin) ou murene (plus epaisse, tachetee, gueule ouverte). */
    private static void eel(Vox v, int half, double radius, boolean moray) {
        int length = half * 2;
        for (int z = -length - 2; z <= length; z++) {
            double t = (z + length + 2) / (double) (length * 2 + 2); // 0 queue, 1 tete
            double r = radius * (0.35 + 0.65 * Math.min(1, t * 1.8)) * (t > 0.88 ? 1.15 : 1);
            double sway = Math.sin(z * 0.3) * 1.1;
            final int zz = z;
            Paint skin = (x, y, zq) -> {
                double cy = y + 0.5;
                if (moray) {
                    double n = noise(x / 2, y / 2, zq / 2, 3);
                    return n < 0.35 ? rgb(92, 74, 40) : n < 0.7 ? rgb(176, 146, 60) : rgb(120, 130, 60);
                }
                return cy < -0.4 ? rgb(196, 188, 118) : rgb(66, 96, 56);
            };
            v.ell(sway, 0, z + 0.5, r, r * 0.9, 0.8, skin);
            // nageoire du dos, sur toute la longueur
            v.set((int) Math.floor(sway), (int) Math.ceil(r * 0.9) , z, moray ? rgb(104, 88, 42) : rgb(52, 80, 44));
            if (moray && t < 0.7) v.set((int) Math.floor(sway), -(int) Math.ceil(r * 0.9) - 1, z, rgb(104, 88, 42));
        }
        int hz = length;
        if (moray) {
            // grosse tete : machoire du haut, machoire du bas ouverte, dents blanches
            v.ell(0.5, 0.8, hz + 1.5, 2.6, 1.7, 3.0, (x, y, z) -> rgb(150, 124, 52));
            v.ell(0.5, -1.6, hz + 1.5, 2.1, 0.9, 2.8, (x, y, z) -> rgb(176, 146, 60));
            v.box(-1, -1, hz + 2, 2, -1, hz + 4, rgb(190, 80, 90));
            for (int z = hz; z <= hz + 4; z += 2) {
                v.set(-1, 0, z, WHITE);
                v.set(2, 0, z, WHITE);
                v.set(-1, -1, z, WHITE);
                v.set(2, -1, z, WHITE);
            }
            v.eye(1, hz + 2, BLACK);
        } else {
            v.ell(0.5, 0, hz + 1.2, 1.8, 1.4, 2.3, (x, y, z) -> rgb(60, 88, 52));
            v.sym(1, 0, hz + 2, BLACK);
            v.box(0, -1, hz + 2, 1, -1, hz + 3, rgb(210, 200, 120));
        }
    }

    private static void pelican(Vox v) {
        Paint dark = (x, y, z) -> rgb(34, 28, 46);
        v.ell(0, 0, 4.5, 3.8, 3.3, 5.0, dark);
        // la gueule geante : un trou garni de rose a l'avant
        for (int x = -4; x <= 3; x++) {
            for (int y = -3; y <= 3; y++) {
                for (int z = 6; z <= 10; z++) {
                    double dx = (x + 0.5) / 3.2, dy = (y + 0.5) / 2.7;
                    if (dx * dx + dy * dy < 1.0) v.erase(x, y, z);
                }
            }
        }
        for (int x = -4; x <= 3; x++) {
            for (int y = -3; y <= 3; y++) {
                double dx = (x + 0.5) / 3.5, dy = (y + 0.5) / 3.0, d = dx * dx + dy * dy;
                if (d >= 0.55 && d < 1.0) {
                    for (int z = 6; z <= 9; z++) if (v.has(x, y, z)) v.set(x, y, z, rgb(196, 84, 112));
                }
            }
        }
        // le fond de la gueule
        v.ell(0, 0, 5.5, 2.6, 2.2, 1.0, (x, y, z) -> rgb(150, 50, 80));
        v.sym(2, 3, 1, WHITE);
        // le corps qui s'amincit en fouet, avec une lumiere au bout
        for (int z = -1; z > -22; z--) {
            double r = Math.max(0.55, 1.9 * (1 - (-z) / 22.0));
            v.ell(Math.sin(z * 0.25) * 0.7, 0, z + 0.5, r, r, 0.6, (x, y, zq) -> rgb(44, 36, 58));
        }
        v.lit(0, 0, -23, rgb(120, 255, 235));
        v.lit(-1, 0, -23, rgb(120, 255, 235));
        v.lit(0, 1, -23, rgb(120, 255, 235));
        v.lit(-1, 1, -23, rgb(120, 255, 235));
        // petites nageoires
        v.ellSym(3.6, 0, 1, 1.4, 0.4, 1.6, (x, y, z) -> rgb(70, 56, 92));
    }

    private static void lobster(Vox v) {
        Paint shell = (x, y, z) -> y + 0.5 < -0.8 ? rgb(232, 142, 90) : rgb(172, 50, 36);
        v.ell(0, 1, 4, 3.4, 2.8, 5.0, shell);
        for (int i = 0; i < 5; i++) {
            v.ell(0, 0.5, -1.5 - i * 2.2, 3.0 - i * 0.3, 2.1, 1.3, shell);
            v.sym(2 - (i > 2 ? 1 : 0), -2, -1 - i * 2, rgb(150, 44, 32));
        }
        v.ell(0, 0.3, -13.5, 3.6, 0.6, 1.8, (x, y, z) -> rgb(190, 60, 40));
        // les pinces
        for (int s = 0; s < 2; s++) {
            int dir = s == 0 ? 1 : -1;
            for (int i = 0; i < 6; i++) {
                int x = dir > 0 ? 3 + i / 2 : -4 - i / 2;
                v.set(x, 0, 6 + i, rgb(176, 54, 38));
                v.set(x, 1, 6 + i, rgb(176, 54, 38));
            }
            double cx = dir > 0 ? 5.5 : -5.5;
            v.ell(cx, 0.5, 14, 2.3, 1.3, 2.8, (x, y, z) -> rgb(196, 64, 44));
            int gap = dir > 0 ? 5 : -6;
            for (int z = 14; z <= 16; z++) v.erase(gap, 0, z);
        }
        // antennes et pattes
        v.line(-1, 3, 8, -5, 4, 20, rgb(214, 100, 70));
        v.line(1, 3, 8, 5, 4, 20, rgb(214, 100, 70));
        for (int i = 0; i < 4; i++) {
            v.sym(3, -3, 6 - i * 2, rgb(160, 46, 34));
            v.sym(4, -3, 6 - i * 2, rgb(160, 46, 34));
        }
        v.sym(1, 3, 8, BLACK);
    }

    private static void clown(Vox v) {
        Paint body = (x, y, z) -> {
            if (z == 3 || z == -1 || z == -5) return rgb(246, 246, 240);
            if (z == 4 || z == 2 || z == 0 || z == -2 || z == -4 || z == -6) return rgb(28, 22, 22);
            return rgb(244, 112, 22);
        };
        v.ell(0, 0, 0, 2.4, 3.0, 5.6, body);
        v.ell(0, 3.0, -0.5, 0.5, 1.6, 3.0, (x, y, z) -> rgb(244, 112, 22));
        v.ell(0, 0, -7.2, 0.5, 2.6, 1.4, (x, y, z) -> rgb(244, 112, 22));
        v.ellSym(2.6, -1.2, 2.5, 1.0, 0.4, 1.2, (x, y, z) -> rgb(236, 100, 20));
        v.eye(1, 4, BLACK);
    }

    private static void common(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            int c = cy > 0.8 ? rgb(116, 144, 92) : cy < -1.0 ? rgb(226, 220, 186) : rgb(172, 182, 140);
            return noise(x, y, z, 21) < 0.1 ? shade(c, 0.62) : c;
        };
        v.ell(0, 0, 0, 2.2, 2.9, 5.6, body);
        v.ell(0, 0, 5.0, 1.5, 1.9, 2.0, body);
        v.ell(0, 3.1, -0.5, 0.6, 1.7, 2.8, (x, y, z) -> rgb(96, 124, 76));
        v.ell(0, 0, -6.5, 0.6, 2.8, 1.5, (x, y, z) -> rgb(102, 130, 82));
        v.ellSym(2.4, -1.4, 2.0, 1.0, 0.4, 1.3, (x, y, z) -> rgb(140, 154, 110));
        v.eye(1, 4, BLACK);
    }

    /** Meduse : cloche, bord lumineux, tentacules qui pendent. type 0 : lune (plate), 1 : cloche verte, 2 : lanterne. */
    private static void jelly(Vox v, int rx, int ry, int tentacles, int length, int type) {
        for (int x = -rx - 1; x <= rx; x++) {
            for (int y = 0; y <= ry; y++) {
                for (int z = -rx - 1; z <= rx; z++) {
                    double dx = (x + 0.5) / rx, dy = (y + 0.5) / ry, dz = (z + 0.5) / rx, d = dx * dx + dy * dy + dz * dz;
                    if (d > 1) continue;
                    boolean skin = d > 0.62 || y == 0;
                    if (!skin) continue;
                    double n = noise(x, y, z, 31);
                    int colour = type == 1 ? rgb(120, 230, 150) : type == 2 ? rgb(110, 200, 170) : rgb(170, 240, 200);
                    if (n < (type == 0 ? 0.22 : 0.35)) v.lit(x, y, z, rgb(80, 255, 140));
                    else v.set(x, y, z, colour);
                }
            }
        }
        // anneau lumineux au bord de la cloche
        for (int a = 0; a < 40; a++) {
            double angle = a * Math.PI / 20;
            v.lit((int) Math.floor(Math.cos(angle) * rx), 0, (int) Math.floor(Math.sin(angle) * rx), rgb(120, 255, 170));
        }
        // les quatre gonades de la meduse lune
        if (type == 0) {
            for (int k = 0; k < 4; k++) {
                double angle = k * Math.PI / 2 + 0.4;
                for (int a = 0; a < 3; a++) v.lit((int) Math.floor(Math.cos(angle) * 2.2) + (a % 2), 2, (int) Math.floor(Math.sin(angle) * 2.2) + (a / 2), rgb(60, 220, 110));
            }
        }
        for (int t = 0; t < tentacles; t++) {
            double angle = t * Math.PI * 2 / tentacles;
            double bx = Math.cos(angle) * (rx - 1.2), bz = Math.sin(angle) * (rx - 1.2);
            int len = type == 0 ? length - (t % 2) * 2 : type == 2 ? length : length + (t % 3) * 3;
            for (int i = 1; i <= len; i++) {
                int x = (int) Math.floor(bx * (1 - i * 0.04) + Math.sin(i * 0.8 + t) * 0.5), z = (int) Math.floor(bz * (1 - i * 0.04) + Math.cos(i * 0.7 + t) * 0.5);
                if (i % 3 == 0) v.lit(x, -i, z, rgb(110, 255, 160));
                else v.set(x, -i, z, rgb(150, 235, 180));
            }
        }
        // les bras buccaux, plus epais au centre
        for (int i = 1; i <= length / 2 + 2; i++) {
            v.box(-1, -i, -1, 0, -i, 0, i % 2 == 0 ? rgb(90, 230, 140) : rgb(200, 255, 215));
        }
    }

    private static void crabRed(Vox v) {
        Paint shell = (x, y, z) -> y + 0.5 < 0 ? rgb(236, 150, 100) : noise(x, y, z, 41) < 0.15 ? rgb(160, 40, 28) : rgb(204, 62, 40);
        v.ell(0, 0, 0, 7.2, 2.6, 5.2, shell);
        v.sym(2, 3, 4, BLACK);
        v.sym(2, 2, 4, rgb(210, 70, 44));
        for (int s = 0; s < 2; s++) {
            int dir = s == 0 ? 1 : -1;
            // bras et grosse pince, ouverte devant
            for (int i = 0; i < 4; i++) v.set(dir > 0 ? 6 + i : -7 - i, 0, 4 + i, rgb(190, 56, 36));
            double cx = dir > 0 ? 10 : -10;
            v.ell(cx, 0.5, 10.5, 2.8, 1.8, 3.2, (x, y, z) -> rgb(214, 70, 46));
            for (int z = 11; z <= 13; z++) v.erase(dir > 0 ? 10 : -11, 0, z);
            // quatre pattes
            for (int l = 0; l < 4; l++) {
                int z = 3 - l * 2;
                for (int i = 0; i < 6; i++) v.set(dir > 0 ? 7 + i : -8 - i, i < 3 ? 0 : -(i - 2), z, rgb(180, 54, 36));
            }
        }
    }

    private static void crabSpider(Vox v) {
        Paint shell = (x, y, z) -> noise(x, y, z, 43) < 0.2 ? rgb(176, 96, 56) : rgb(214, 134, 84);
        v.ell(0, 0, 0, 3.6, 2.6, 4.4, shell);
        v.ell(0, 0, 4.6, 1.6, 1.5, 2.0, shell);
        // piquants sur le dos
        for (int i = 0; i < 9; i++) v.set((int) Math.round(Math.cos(i * 1.4) * 2.2) , 3, (int) Math.round(Math.sin(i * 1.4) * 2.8), rgb(232, 196, 150));
        v.sym(1, 2, 6, BLACK);
        for (int s = 0; s < 2; s++) {
            int dir = s == 0 ? 1 : -1;
            for (int l = 0; l < 4; l++) {
                int z = 3 - l * 2;
                // longue patte : monte, puis redescend loin sur le cote
                for (int i = 0; i < 16; i++) {
                    int x = dir > 0 ? 3 + i * 3 / 4 : -4 - i * 3 / 4;
                    int y = i < 5 ? i / 2 : 2 - (i - 5) * 3 / 4;
                    v.set(x, y, z + (i > 8 ? (l < 2 ? 1 : -1) * (i - 8) / 3 : 0), rgb(196, 112, 66));
                }
            }
            // petite pince
            for (int i = 0; i < 6; i++) v.set(dir > 0 ? 3 + i / 2 : -4 - i / 2, 0, 6 + i, rgb(200, 116, 70));
            v.ell(dir > 0 ? 6 : -6, 0.5, 12.5, 1.5, 1.0, 2.2, (x, y, z) -> rgb(214, 130, 80));
        }
    }

    private static void puffer(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            if (cy < -1.5) return rgb(238, 232, 210);
            return noise(x, y, z, 47) < 0.14 ? rgb(70, 54, 36) : rgb(196, 168, 100);
        };
        v.ell(0, 0, 0, 6, 6, 7, body);
        // les piquants
        for (Map.Entry<Long, Integer> e : new HashMap<>(v.cells).entrySet()) {
            int[] p = Vox.unkey(e.getKey());
            if (noise(p[0], p[1], p[2], 53) > 0.16) continue;
            for (int[] n : new int[][]{{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}}) {
                if (!v.has(p[0] + n[0], p[1] + n[1], p[2] + n[2])) v.set(p[0] + n[0], p[1] + n[1], p[2] + n[2], rgb(240, 226, 180));
            }
        }
        v.ell(0, 0, -8, 0.8, 2.8, 1.6, (x, y, z) -> rgb(176, 148, 84));
        v.ellSym(6.5, -1, 1, 0.6, 1.8, 1.6, (x, y, z) -> rgb(210, 184, 120));
        v.ell(0, 2.5, -5, 0.5, 1.6, 1.6, (x, y, z) -> rgb(196, 168, 100));
        for (int x = -2; x <= 1; x++) v.set(x, -2, 7, rgb(60, 40, 40));
        v.sym(4, 2, 5, WHITE);
        v.sym(5, 2, 5, BLACK);
        v.sym(5, 3, 5, BLACK);
    }

    private static void manta(Vox v) {
        Paint top = (x, y, z) -> noise(x, 0, z, 59) < 0.06 ? rgb(214, 226, 236) : rgb(28, 40, 62);
        Paint bottom = (x, y, z) -> noise(x, 0, z, 61) < 0.07 ? rgb(60, 70, 90) : rgb(238, 240, 240);
        // un grand losange : les pointes des ailes sont en arriere
        for (int x = -14; x < 14; x++) {
            double ax = Math.abs(x + 0.5) / 14.0;
            int zFront = (int) Math.round(6 - ax * 9), zBack = (int) Math.round(-6 - ax * 3);
            for (int z = zBack; z <= zFront; z++) {
                double thick = 1.6 * (1 - ax * 0.8);
                v.set(x, 0, z, top.at(x, 1, z));
                v.set(x, -1, z, bottom.at(x, -1, z));
                if (thick > 1.2 && Math.abs(z - (zFront + zBack) / 2) < (zFront - zBack) / 3.0) v.set(x, 1, z, top.at(x, 1, z));
            }
        }
        v.ellSym(4.0, 0, 7.5, 1.3, 0.7, 2.4, (x, y, z) -> rgb(36, 48, 72));
        v.ell(0, 0.5, 4, 3, 1.4, 3, (x, y, z) -> rgb(28, 40, 62));
        v.eye(0, 6, BLACK);
        for (int z = -7; z >= -26; z--) v.set(z % 2 == 0 ? -1 : 0, 0, z, rgb(34, 44, 64));
        v.sym(1, -1, 7, rgb(226, 228, 228));
    }

    private static void arapaima(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            if (cy < -1.2) return rgb(232, 218, 176);
            if (z < -2) return noise(x, y, z, 67) < 0.25 ? rgb(120, 22, 22) : rgb(206, 52, 38);
            if (z < 3) return rgb(150, 100, 64);
            return rgb(76, 96, 66);
        };
        v.ell(0, 0, 0, 2.3, 2.5, 9.5, body);
        v.ell(0, 0.3, 8.8, 1.9, 1.9, 3.6, (x, y, z) -> rgb(70, 88, 62));
        for (int x = -2; x <= 1; x++) v.set(x, -2, 11, rgb(50, 36, 36));
        v.ell(0, 0, -10.8, 0.6, 3.2, 1.8, (x, y, z) -> rgb(190, 40, 30));
        v.ell(0, 3.0, -6.5, 0.6, 1.5, 3.2, (x, y, z) -> rgb(176, 36, 28));
        v.ell(0, -3.0, -6.5, 0.6, 1.2, 3.0, (x, y, z) -> rgb(176, 36, 28));
        v.ellSym(2.7, -1.5, 5, 1.4, 0.45, 1.6, (x, y, z) -> rgb(160, 70, 50));
        v.eye(1, 9, BLACK);
    }

    private static void seahorse(Vox v) {
        Paint skin = (x, y, z) -> (y & 3) == 0 ? rgb(214, 140, 30) : rgb(244, 190, 50);
        // le corps : une colonne courbe, la tete en haut, la queue enroulee en bas
        for (int y = -4; y <= 9; y++) {
            double r = y > 5 ? 2.0 : y > -2 ? 2.8 - Math.max(0, 1 - Math.abs(y - 2) / 6.0) * -0.3 : 2.0 - (-2 - y) * 0.12;
            double lean = y > 6 ? (y - 6) * 0.5 : y < 0 ? -0.2 * y : 0;
            v.ell(0, y + 0.5, lean, r * 0.9, 0.6, r, skin);
        }
        // la tete et le long museau
        v.ell(0, 10.5, 2, 2.0, 2.2, 3, skin);
        v.box(-1, 9, 4, 0, 10, 8, rgb(230, 170, 40));
        for (int x = -1; x <= 0; x++) v.set(x, 11, 0, rgb(250, 120, 30));
        v.sym(1, 11, -1, rgb(250, 120, 30));
        v.eye(11, 2, BLACK);
        // le ventre bombe
        v.ell(0, 3, 2.5, 2.2, 3.5, 2.0, (x, y, z) -> rgb(250, 214, 110));
        // la queue enroulee
        for (int i = 0; i < 22; i++) {
            double a = i * 0.32;
            double r = 4.2 - i * 0.16;
            v.set((int) Math.floor(Math.sin(a) * 0.3), -4 - (int) Math.round(Math.sin(a) * r * 0.9), -2 + (int) Math.round(Math.cos(a) * r - r), rgb(230, 160, 36));
        }
        v.box(-1, 5, -4, 0, 7, -3, rgb(236, 166, 40));
    }

    private static void starfish(Vox v) {
        for (int arm = 0; arm < 5; arm++) {
            double angle = Math.PI / 2 + arm * Math.PI * 2 / 5;
            for (int i = 0; i <= 11; i++) {
                double w = Math.max(0.6, 2.4 * (1 - i / 12.0));
                for (double d = -w; d <= w; d += 0.7) {
                    int x = (int) Math.floor(Math.cos(angle) * i - Math.sin(angle) * d), z = (int) Math.floor(Math.sin(angle) * i + Math.cos(angle) * d);
                    v.set(x, 0, z, i % 3 == 1 ? rgb(252, 168, 110) : rgb(232, 86, 48));
                    if (Math.abs(d) < 1) v.set(x, 1, z, noise(x, 1, z, 71) < 0.3 ? rgb(252, 214, 160) : rgb(224, 78, 42));
                }
            }
        }
        v.box(-1, 1, -1, 0, 2, 0, rgb(250, 190, 120));
    }

    private static void sunfish(Vox v) {
        Paint body = (x, y, z) -> noise(x, y, z, 73) < 0.14 ? rgb(108, 118, 128) : y + 0.5 < -2 ? rgb(190, 198, 204) : rgb(138, 150, 160);
        v.ell(0, 0, 0, 2.6, 7, 6.5, body);
        v.ell(0, 0, -6.8, 1.0, 5, 1.6, (x, y, z) -> rgb(120, 132, 144));
        v.ell(0, 9, -3.5, 0.7, 4, 2.0, (x, y, z) -> rgb(116, 128, 140));
        v.ell(0, -9, -3.5, 0.7, 4, 2.0, (x, y, z) -> rgb(116, 128, 140));
        v.ellSym(3.1, -1, 1.5, 0.5, 1.5, 1.6, (x, y, z) -> rgb(124, 136, 148));
        v.sym(1, -1, 6, rgb(60, 50, 50));
        v.eye(1, 4, BLACK);
    }

    private static void angler(Vox v) {
        Paint body = (x, y, z) -> noise(x, y, z, 79) < 0.2 ? rgb(34, 26, 28) : rgb(62, 48, 44);
        v.ell(0, 0, 0, 5.8, 5.4, 6.6, body);
        v.ell(0, 0, -8, 1.0, 2.8, 1.8, (x, y, z) -> rgb(50, 38, 36));
        // la gueule : cavite devant, dents en haut et en bas
        for (int x = -5; x <= 4; x++) {
            for (int y = -2; y <= 1; y++) {
                for (int z = 4; z <= 8; z++) {
                    double dx = (x + 0.5) / 4.2, dy = (y + 0.5) / 2.2;
                    if (dx * dx + dy * dy < 1) v.erase(x, y, z);
                }
            }
        }
        v.ell(0, -2.6, 5.4, 4.5, 1.1, 3.2, (x, y, z) -> rgb(56, 42, 40));
        for (int x = -4; x <= 3; x += 2) {
            v.set(x, 1, 6, WHITE);
            v.set(x, 0, 6, WHITE);
            v.set(x, -2, 7, WHITE);
            v.set(x, -1, 7, WHITE);
        }
        v.ell(0, 0, 4.2, 3.2, 2.0, 1.0, (x, y, z) -> rgb(110, 40, 50));
        // la canne et la lanterne lumineuse
        for (int i = 0; i < 6; i++) v.set(0, 5 + i, 2 + i, rgb(40, 32, 34));
        for (int x = -1; x <= 0; x++) for (int y = 11; y <= 12; y++) for (int z = 8; z <= 9; z++) v.lit(x, y, z, rgb(150, 255, 240));
        v.sym(3, 2, 5, rgb(240, 220, 90));
        v.sym(4, 2, 5, BLACK);
        v.ellSym(5.8, -1, 0, 0.5, 2, 2, (x, y, z) -> rgb(50, 38, 36));
    }

    private static void angel(Vox v) {
        Paint body = (x, y, z) -> {
            if (z % 4 == 0) return rgb(38, 70, 160);
            if (z % 4 == 1) return rgb(250, 232, 90);
            return rgb(244, 208, 40);
        };
        v.ell(0, 0, 0, 1.5, 5.4, 5.0, body);
        v.ell(0, 7.2, -2, 0.5, 3.6, 3.0, (x, y, z) -> z % 3 == 0 ? rgb(38, 70, 160) : rgb(246, 214, 50));
        v.ell(0, -7.2, -2, 0.5, 3.6, 3.0, (x, y, z) -> z % 3 == 0 ? rgb(38, 70, 160) : rgb(246, 214, 50));
        v.ell(0, 0, -6.2, 0.5, 3.2, 1.5, (x, y, z) -> rgb(250, 230, 100));
        v.eye(1, 3, BLACK);
    }

    private static void tang(Vox v) {
        Paint body = (x, y, z) -> {
            double cy = y + 0.5;
            if (cy > -0.5 && cy < 1.6 && z > -4 && z < 3 && Math.abs(cy - 0.6 - (z + 4) * 0.12) < 1.2) return rgb(14, 14, 30);
            return rgb(36, 96, 224);
        };
        v.ell(0, 0, 0, 1.6, 4.2, 5.4, body);
        v.ell(0, 3.8, -1.5, 0.5, 1.4, 3.0, (x, y, z) -> rgb(26, 70, 200));
        v.ell(0, -3.8, -1.5, 0.5, 1.2, 2.6, (x, y, z) -> rgb(26, 70, 200));
        v.ell(0, 0, -6.4, 0.5, 3.0, 1.4, (x, y, z) -> rgb(252, 226, 40));
        v.eye(1, 3, BLACK);
    }
}
