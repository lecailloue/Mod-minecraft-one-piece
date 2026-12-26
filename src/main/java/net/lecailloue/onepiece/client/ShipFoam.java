package net.lecailloue.onepiece.client;

import java.util.ArrayDeque;
import java.util.Arrays;

/**
 * L'ecume que laisse un bateau : de gros pixels poses sur la grille du monde. Tout se mesure ici a l'echelle du voilier, dont les pixels font un quart de
 * bloc ; une barque divise par deux, le grand navire multiplie par deux. Chaque pixel nait plus ou moins chaud, puis refroidit sur
 * place : blanc, pale, turquoise, puis rien. La poupe brasse un bouillon ou des filets blancs se croisent ; de ses deux coins partent des vagues qui
 * s'ecartent en V et blanchissent l'eau en passant ; dehors court une ride plus fine. Aucune classe du jeu ici : tout s'essaie a part.
 */
final class ShipFoam {
    /** Le cote d'un pixel. */
    static final double CELL = 0.25;
    /** Combien de ticks avancent les vagues, et la ride du dehors. */
    private static final int WAVE = 40, RIPPLE = 44;
    /** De plus en plus froid : blanc, pale, turquoise clair, turquoise. */
    static final int WHITE = 0, PALE = 1, AQUA = 2, DEEP = 3;
    private static final float[] HEAT = {0.86F, 0.62F, 0.34F, 0.05F};

    /** Un endroit ou le bateau est passe, son cap, le chemin fait, l'elan et l'allure qu'il avait. */
    private record Mark(double x, double z, double fx, double fz, double run, int born, float force, double pace) {
        /** Lance a pleine vitesse, il laisse une ecume qui refroidit plus vite : le sillage garde la meme longueur et le meme dessin. */
        double quick() { return Math.max(1, pace / 0.8); }

        /** Le meme bateau, un peu plus tot sur sa route. */
        Mark toward(Mark b, double k) { return new Mark(lerp(k, x, b.x), lerp(k, z, b.z), lerp(k, fx, b.fx), lerp(k, fz, b.fz), lerp(k, run, b.run), b.born, b.force, b.pace); }
    }

    private final ArrayDeque<Mark> marks = new ArrayDeque<>();
    private double run;
    private int clock;

    /** La poupe derriere le milieu du bateau, la demi-largeur d'ou partent les vagues, celle du bouillon, et l'epaule d'ou part la ride. */
    private final double stern, beam, wide, shoulder;

    /** Les pixels chauds : une table de cles (x et z de la case). */
    private final int room;
    private final long[] keys;
    /** Chaque pixel a deux chaleurs, celle du bouillon qui dure et celle des vagues qui passent : a la naissance, a quelle heure, et la perte par tick. */
    private final float[] heat, rate;
    private final int[] born;
    private int used;
    private static final long NONE = Long.MIN_VALUE;

    /** Ce qu'il faut dessiner : par bande, la case de depart (x, z), sa longueur en cases et sa teinte. */
    int[] bands = new int[4096];
    int count;

    /** "shape" : l'echelle, puis les quatre mesures ci-dessus (voir ShipPlan.wake) ; "room" : combien de pixels chauds au plus, une puissance de deux. */
    ShipFoam(double[] shape, int room) {
        stern = shape[1];
        beam = shape[2];
        wide = shape[3];
        shoulder = shape[4];
        this.room = room;
        keys = new long[room];
        heat = new float[2 * room];
        rate = new float[2 * room];
        born = new int[2 * room];
        Arrays.fill(keys, NONE);
    }

    boolean cold() { return used == 0; }

    // ------------------------------------------------------------------ un tick

    /** Le bateau est la, tourne vers (fx, fz) ; "pace" est son allure, "force" son elan de 0 a 1 ; "line" le contour de sa coque a fleur d'eau. */
    void tick(double x, double z, double fx, double fz, double pace, float force, double[][] line) {
        clock++;
        Mark now = new Mark(x, z, fx, fz, run += Math.abs(pace), clock, force, pace), before = marks.peekFirst();
        if (pace > 0.05) {
            if (before != null && clock - before.born == 1) wash(before, now);
            marks.addFirst(now);
        }
        while (!marks.isEmpty() && clock - marks.peekLast().born > WAVE) marks.removeLast();
        Mark next = null;
        for (Mark mark : marks) {
            if (next != null && next.born - mark.born == 1) {
                wave(next, mark, 1);
                wave(next, mark, -1);
                ripple(next, mark, 1);
                ripple(next, mark, -1);
            }
            next = mark;
        }
        if (force > 0.04F) {
            // une etrave rapide ne saute pas d'un tick a l'autre : elle blanchit aussi l'eau entre les deux
            int between = before == null || clock - before.born != 1 ? 1 : Math.min(4, (int) Math.ceil(Math.abs(pace) / 0.7));
            for (int i = 1; i < between; i++) hull(before.toward(now, i / (double) between), line);
            hull(now, line);
        }
        cool();
    }

    /** En combien de pas aller de l'un a l'autre sans sauter une case : l'ordinateur rattrape parfois le serveur d'un bond. */
    private static int steps(Mark a, Mark b) { return Math.min(40, Math.max(1, (int) Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.19))); }

    /**
     * Le grain de l'ecume : des coups de pinceau couches vers l'arriere et le dehors, comme les barbes d'une plume. "r" est le chemin fait par le bateau,
     * "out" l'ecart a la quille, "lean" la pente des coups, "slim" leur finesse. Entre 0 et 1, le plus souvent autour de la moitie.
     */
    private static double stroke(double r, double out, double lean, double slim, int seed) {
        double n = Math.sqrt(1 + lean * lean), along = (lean * out - r) / n, across = (lean * r + out) / n;
        return 0.62 * noise(along * 0.42, across * slim, seed) + 0.38 * noise(along * 0.95 + 5, across * slim * 2.1, seed + 40);
    }

    /** Le bouillon : la bande que la poupe vient de quitter. */
    private void wash(Mark a, Mark b) {
        int steps = steps(a, b);
        float quick = (float) b.quick();
        // il commence sous la poupe : meme a pleine vitesse, il n'y a jamais de trou derriere le bateau
        double lead = Math.min(1.2, 0.5 * b.pace);
        for (int i = 0; i < steps; i++) {
            double k = (i + 0.5) / steps, r = lerp(k, a.run, b.run), wander = (noise(r * 0.2, 0.5, 9) - 0.5) * 1.3;
            for (double l = -wide - 0.6; l <= wide + 0.6; l += 0.2) {
                double al = Math.abs(l - wander), lane = l < wander ? 71 : 0;
                double feather = stroke(r * 1.35 + lane, al * 1.35, 0.95, 0.95, 1), clump = noise(r * 0.36 + lane, l * 0.40, 3), grain = hash((int) Math.floor(r / CELL), (int) Math.floor(l / CELL), 4);
                double edge = 1 - Math.pow(Math.min(1, al / wide), 2.4);
                double h = 0.76 * edge + 2.7 * (feather - 0.5) * (0.4 + 0.6 * edge) + 0.5 * (clump - 0.5) * edge + 0.46 * (grain - 0.5) - 0.12;
                put(0, a, b, k, lead - stern, l, h * b.force, quick / (84F + 40F * (float) clump));
            }
        }
    }

    /** L'ecart de la vague a la quille, a cet age : elle part du coin de la poupe. */
    private double spread(int age, double pace) { return beam + 0.42 * pace * age; }

    /** Une des deux grandes vagues : elle blanchit par touffes l'eau qu'elle gagne, et laisse derriere elle des barbes qui s'effacent. */
    private void wave(Mark next, Mark mark, int side) {
        int age = clock - mark.born;
        double quick = mark.quick(), from = spread(age - 1, mark.pace) - 0.12, to = spread(age, mark.pace) + 0.12, old = age * quick / WAVE;
        if (old > 1) return;
        int steps = steps(mark, next);
        for (int i = 0; i < steps; i++) {
            double k = (i + 0.5) / steps, r = lerp(k, mark.run, next.run), lane = side > 0 ? 0 : 53;
            double shift = (noise(r * 1.1 + lane, 1.5, 7) - 0.5) * 1.3;
            for (double o = from; o <= to; o += 0.2) {
                double feather = stroke(r + lane, o, 0.42, 1.5, 5), clump = noise(r * 0.33 + lane, o * 0.2, 6), grain = hash((int) Math.floor(r / CELL) + (int) lane, (int) Math.floor(o / CELL), 8);
                double h = 1.02 - 0.92 * old + 2.1 * (feather - 0.5) + 0.6 * (clump - 0.5) + 0.50 * (grain - 0.5);
                put(1, mark, next, k, 0.4 - stern, side * (o + shift), h * mark.force, (float) (quick / (10 + 14 * clump)));
            }
        }
    }

    /** La ride du dehors : un fil de pixels pales, coupe ici et la, qui part de l'epaule de la coque. */
    private void ripple(Mark next, Mark mark, int side) {
        int age = clock - mark.born;
        double o = beam + 0.6 + 0.45 * mark.pace * age, old = age * mark.quick() / RIPPLE;
        if (old > 1) return;
        int steps = steps(mark, next);
        for (int i = 0; i < steps; i++) {
            double k = (i + 0.5) / steps, r = lerp(k, mark.run, next.run), broken = noise(r * 0.7 + 60 * side, 3.5, 12), wobble = (noise(r * 0.5 + 25 * side, 0.5, 13) - 0.5) * 0.9;
            double grain = hash((int) Math.floor(r / CELL), side, 16);
            if (broken < 0.28 + 0.2 * old || grain < 0.18) continue;
            put(1, mark, next, k, -shoulder, side * (o + wobble), (0.86 - 0.5 * old + 0.2 * grain) * mark.force, 0.34F * (float) mark.quick());
        }
    }

    /** L'ecume qui bouillonne contre la coque, plus large a l'etrave. */
    private void hull(Mark now, double[][] line) {
        for (int i = 0; i + 1 < line.length; i++) {
            for (double k = 0; k < 1; k += 0.42) {
                double at = lerp(k, line[i][0], line[i + 1][0]), half = lerp(k, line[i][1], line[i + 1][1]), bow = Math.max(0, Math.min(1, (-at - 0.21 * stern) / (0.64 * stern)));
                for (int side = -1; side <= 1; side += 2) {
                    double wide = 0.30 + 0.95 * bow * now.force + 0.35 * noise((now.run - at) * 0.7, side * 9, 14);
                    for (double o = half - 0.1; o < half + wide; o += 0.2) {
                        double h = 1.15 - 0.72 * (o - half) / wide + 0.6 * (noise((now.run - at) * 0.9, o * 1.3 + 30 * side, 15) - 0.5);
                        put(1, now, now, 0, -at, side * o, h * now.force, 0.24F * (float) now.quick());
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------ les pixels

    private static double lerp(double k, double a, double b) { return a + (b - a) * k; }

    /** Chauffe la case qui se trouve entre ces deux passages, a "along" blocs devant le milieu du bateau et "across" a sa droite. */
    private void put(int layer, Mark a, Mark b, double k, double along, double across, double hot, float perTick) {
        if (hot < HEAT[DEEP]) return;
        double fx = lerp(k, a.fx, b.fx), fz = lerp(k, a.fz, b.fz), x = lerp(k, a.x, b.x) + fx * along - fz * across, z = lerp(k, a.z, b.z) + fz * along + fx * across;
        long key = key((int) Math.floor(x / CELL), (int) Math.floor(z / CELL));
        int i = slot(key);
        if (keys[i] == NONE) {
            if (used * 10 > room * 6) return;
            keys[i] = key;
            used++;
            heat[2 * i] = heat[2 * i + 1] = 0;
        }
        int c = 2 * i + layer;
        if (left(c) >= hot) return;
        heat[c] = (float) Math.min(1.5, hot);
        rate[c] = perTick;
        born[c] = clock;
    }

    /** Ce qui reste de cette chaleur. */
    private float left(int c) { return heat[c] - (clock - born[c]) * rate[c]; }

    private static long key(int x, int z) { return (long) z << 32 | (x & 0xFFFFFFFFL); }

    private int slot(long key) {
        int mask = room - 1, i = (int) (mix(key) & mask);
        while (keys[i] != NONE && keys[i] != key) i = i + 1 & mask;
        return i;
    }

    private static long mix(long k) {
        k = (k ^ k >>> 32) * 0x9E3779B97F4A7C15L;
        return k ^ k >>> 29;
    }

    /** Tout refroidit d'un tick : les pixels eteints sortent de la table, les autres sont ranges en bandes de meme teinte. */
    private void cool() {
        long[] kept = new long[used];
        int n = 0;
        for (int i = 0; i < room; i++) if (keys[i] != NONE && Math.max(left(2 * i), left(2 * i + 1)) >= HEAT[DEEP]) kept[n++] = keys[i];
        kept = Arrays.copyOf(kept, n);
        order(kept);
        float[] h = new float[2 * n], r = new float[2 * n];
        int[] b = new int[2 * n];
        for (int i = 0; i < n; i++) {
            int s = slot(kept[i]);
            for (int c = 0; c < 2; c++) {
                h[2 * i + c] = heat[2 * s + c];
                r[2 * i + c] = rate[2 * s + c];
                b[2 * i + c] = born[2 * s + c];
            }
        }
        Arrays.fill(keys, NONE);
        used = 0;
        count = 0;
        if (bands.length < n * 4) bands = new int[n * 6];
        for (int i = 0; i < n; i++) {
            int s = slot(kept[i]), x = (int) kept[i], z = (int) (kept[i] >> 32);
            keys[s] = kept[i];
            for (int c = 0; c < 2; c++) {
                heat[2 * s + c] = h[2 * i + c];
                rate[2 * s + c] = r[2 * i + c];
                born[2 * s + c] = b[2 * i + c];
            }
            used++;
            float now = Math.max(left(2 * s), left(2 * s + 1));
            int shade = now > HEAT[WHITE] ? WHITE : now > HEAT[PALE] ? PALE : now > HEAT[AQUA] ? AQUA : DEEP, p = count * 4;
            if (count > 0 && bands[p - 3] == z && bands[p - 4] + bands[p - 2] == x && bands[p - 1] == shade) {
                bands[p - 2]++;
                continue;
            }
            bands[p] = x;
            bands[p + 1] = z;
            bands[p + 2] = 1;
            bands[p + 3] = shade;
            count++;
        }
    }

    /** Trie par z puis par x : le x d'une cle est un entier sans signe, on le decale pour qu'il se range bien. */
    private static void order(long[] k) {
        for (int i = 0; i < k.length; i++) k[i] ^= 0x80000000L;
        Arrays.sort(k);
        for (int i = 0; i < k.length; i++) k[i] ^= 0x80000000L;
    }

    // ------------------------------------------------------------------ le hasard

    static double hash(int x, int y, int seed) {
        int h = x * 374761393 + y * 668265263 + seed * 1274126177;
        h = (h ^ h >>> 13) * 1103515245;
        h = (h ^ h >>> 16) * 1540483477;
        return ((h ^ h >>> 15) & 0xFFFFFF) / (double) 0x1000000;
    }

    /** Un bruit doux entre 0 et 1, dont les bosses sont espacees d'une unite. */
    static double noise(double x, double y, int seed) {
        int ix = (int) Math.floor(x), iy = (int) Math.floor(y);
        double u = x - ix, v = y - iy;
        u = u * u * (3 - 2 * u);
        v = v * v * (3 - 2 * v);
        return lerp(v, lerp(u, hash(ix, iy, seed), hash(ix + 1, iy, seed)), lerp(u, hash(ix, iy + 1, seed), hash(ix + 1, iy + 1, seed)));
    }
}
