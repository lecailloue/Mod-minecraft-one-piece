package net.lecailloue.onepiece.world;

/** Un hasard lisse qui ne depend que de la place, pour les formes posees dans la mer (icebergs, volcans, temples). */
final class Shape {
    static double hash(int x, int z, int seed) {
        int h = x * 374761393 + z * 668265263 + seed * 1274126177;
        h = (h ^ (h >>> 13)) * 1103515245;
        return ((h ^ (h >>> 16)) & 0x7fffffff) / (double) 0x7fffffff;
    }

    /** Entre -1 et 1. */
    static double noise(double x, double z, int seed) {
        int x0 = (int) Math.floor(x), z0 = (int) Math.floor(z);
        double fx = fade(x - x0), fz = fade(z - z0);
        double top = hash(x0, z0, seed) + (hash(x0 + 1, z0, seed) - hash(x0, z0, seed)) * fx;
        double low = hash(x0, z0 + 1, seed) + (hash(x0 + 1, z0 + 1, seed) - hash(x0, z0 + 1, seed)) * fx;
        return (top + (low - top) * fz) * 2 - 1;
    }

    private static double fade(double k) { return k * k * (3 - 2 * k); }

    static double clamp(double v) { return Math.max(0, Math.min(1, v)); }

    static double smooth(double v) { return fade(clamp(v)); }

    private Shape() {}
}
