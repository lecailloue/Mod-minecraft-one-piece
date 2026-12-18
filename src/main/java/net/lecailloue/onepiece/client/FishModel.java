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
    enum Wave { LATERAL, VERTICAL, FLAP, NONE }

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
                for (int k = 0; k < 4; k++) {
                    int[] q = origin.clone();
                    if (k == 1 || k == 2) q[u]++;
                    if (k == 2 || k == 3) q[w]++;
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

    private static void octopus(Vox v) {
        Paint skin = (x, y, z) -> rgb(206, 86, 70);
        v.ell(0, 3.5, -1.5, 3.4, 4.4, 3.4, skin);
        v.ell(0, 0.5, 1.0, 3.6, 3.0, 3.6, skin);
        v.ellSym(3.1, 1.2, 2.2, 1.3, 1.5, 1.3, (x, y, z) -> rgb(240, 214, 130));
        v.sym(4, 1, 3, BLACK);
        v.sym(4, 2, 3, BLACK);
        // huit tentacules qui trainent derriere, un peu ecartes
        for (int t = 0; t < 8; t++) {
            double angle = t * Math.PI / 4 + 0.2;
            double bx = Math.cos(angle) * 2.4, bz = 1.0 + Math.sin(angle) * 2.4;
            for (int i = 0; i < 14; i++) {
                double f = i / 13.0;
                double x = bx + Math.cos(angle) * i * 0.35 + Math.sin(i * 0.9 + t) * 0.7;
                double y = -2.0 - i * 0.18;
                double z = bz - i * 0.7 + Math.sin(angle) * i * 0.2;
                int colour = i % 3 == 1 ? rgb(244, 178, 160) : rgb(196, 78, 64);
                int thick = i < 4 ? 2 : 1;
                for (int a = 0; a < thick; a++) for (int b = 0; b < thick; b++) v.set((int) Math.floor(x) + a, (int) Math.floor(y), (int) Math.floor(z) + b, colour);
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
}
