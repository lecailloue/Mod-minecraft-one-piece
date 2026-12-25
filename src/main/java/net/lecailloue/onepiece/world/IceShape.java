package net.lecailloue.onepiece.world;

/**
 * La forme des icebergs et des plaques de glace : pour une colonne, jusqu'ou la glace monte et jusqu'ou elle descend sous l'eau. Rien que du calcul,
 * d'apres la place : chaque chunk pose ses colonnes et tout se raccorde.
 */
public final class IceShape {
    /** La taille des cases (au plus un iceberg chacune), et le plus loin qu'un iceberg s'ecarte de son milieu. */
    static final int CELL = 62, REACH = 44, FLOE = 13;

    enum Kind { TABLE, PEAK, TWINS, ARCH }

    record Berg(Kind kind, int x, int z, double radius, double ratio, double cos, double sin, double tall, double deep, int seed) {}

    private static double rnd(int i, int k, int salt) { return Shape.hash(i, k, 7000 + salt); }

    /** L'iceberg de cette case, ou null. */
    static Berg berg(int i, int k) {
        int x = i * CELL + CELL / 2 + (int) ((rnd(i, k, 1) - 0.5) * 34), z = k * CELL + CELL / 2 + (int) ((rnd(i, k, 2) - 0.5) * 34);
        double field = Terrain.ice(x, z);
        if (rnd(i, k, 3) > 0.16 + 0.5 * field || field < 0.2) return null;
        double size = rnd(i, k, 4), radius = size > 0.93 ? 27 + 7 * rnd(i, k, 5) : 8 + 15 * size, kinds = rnd(i, k, 6), turn = rnd(i, k, 7) * Math.PI;
        Kind kind = kinds < 0.36 ? Kind.TABLE : kinds < 0.68 ? Kind.PEAK : kinds < 0.86 || radius < 13 ? Kind.TWINS : Kind.ARCH;
        double tall = kind == Kind.TABLE ? 5 + radius * 0.22 + 3 * rnd(i, k, 8) : radius * (0.85 + 0.75 * rnd(i, k, 8)) + 3;
        // rien sur une ile, une micro-ile ou un volcan
        for (int[] d : new int[][]{{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            double far = radius * 1.2 + 14, a = x + d[0] * far, b = z + d[1] * far;
            if (Terrain.islandAt(a, b) >= 0 || Terrain.microAt(a, b) >= 0 || Terrain.height(a, b) > Terrain.SEA - 8) return null;
        }
        return new Berg(kind, x, z, radius, 0.58 + 0.4 * rnd(i, k, 9), Math.cos(turn), Math.sin(turn), tall, 7 + radius * (0.75 + 0.5 * rnd(i, k, 10)), 7100 + (i * 31 + k * 17 & 1023));
    }

    /** {dessous, dessus, bas du trou, haut du trou}, en blocs au-dessus de la mer ; null si l'iceberg n'est pas ici. */
    static int[] column(Berg b, int x, int z) {
        double dx = x - b.x, dz = z - b.z, u = (dx * b.cos + dz * b.sin) / b.radius, v = (dz * b.cos - dx * b.sin) / (b.radius * b.ratio);
        double rough = 0.15 * Shape.noise(x / 6.0, z / 6.0, b.seed) + 0.16 * Shape.noise(x / 17.0, z / 17.0, b.seed + 1), e = Math.hypot(u, v) + rough;
        if (e >= 1) return null;
        double ridge = 1 - Math.abs(Shape.noise(x / 8.0, z / 8.0, b.seed + 2)), top;
        int holeLow = 0, holeHigh = 0;
        switch (b.kind) {
            // un plateau aux bords a pic, un peu penche, coupe d'une ou deux marches
            case TABLE -> top = b.tall * Shape.smooth((1 - e) / 0.13) * (0.9 + 0.16 * u) - (Shape.noise(x / 21.0, z / 21.0, b.seed + 3) > 0.25 ? 3 : 0);
            case PEAK -> top = b.tall * Math.pow(1 - e, 0.95) * (0.62 + 0.62 * ridge);
            case TWINS -> {
                double one = 1 - Math.hypot(u - 0.42, v * 0.9) / 0.62, two = 1 - Math.hypot(u + 0.45, v * 0.9) / 0.55;
                top = Math.max(b.tall * 1.1 * Shape.clamp(one) * (0.6 + 0.6 * ridge), Math.max(b.tall * 0.75 * Shape.clamp(two) * (0.6 + 0.6 * ridge), 3.2 * Shape.smooth((1 - e) / 0.2)));
            }
            default -> {
                // une arche : deux piliers et un pont, l'eau passe dessous
                top = b.tall * (0.72 + 0.3 * u) * Shape.smooth((1 - e) / 0.3) * (0.8 + 0.25 * ridge);
                double open = 1 - u * u / 0.16;
                if (open > 0) {
                    holeLow = -7;
                    holeHigh = (int) Math.round(b.tall * 0.5 * Math.sqrt(open));
                }
            }
        }
        int high = (int) Math.round(top), low = -(int) Math.round(b.deep * Math.pow(1 - e, 0.6) * (0.8 + 0.3 * ridge));
        if (high < 1 && low > -2) return null;
        return new int[]{low, Math.max(high, 1), holeLow, Math.min(holeHigh, high - 2)};
    }

    /** Le bloc de glace a cet endroit ("y" au-dessus de la mer) : de la neige dessus, des veines bleues dedans. */
    static String block(Berg b, int x, int y, int z, int low, int high) {
        // les plateaux et les sommets sont enneiges ; sur les flancs, la glace est a nu par endroits
        if (b.kind == Kind.TABLE ? y >= high - 2 && y > 1 : y >= high - 1 && y > 1 && (y > b.tall * 0.6 || Shape.noise(x / 6.0, z / 6.0, b.seed + 6) > 0.1)) return "snow_block";
        double vein = Shape.noise((x + z * 0.5) / 15.0 + y * 0.11, (y * 2.2 + x * 0.25) / 6.5, b.seed + 5);
        if (vein > 0.36 || y < low * 0.45 && Shape.hash(x * 3 + y, z * 5 - y, b.seed) < 0.4) return "blue_ice";
        return "packed_ice";
    }

    /** L'epaisseur de la plaque de glace qui flotte ici (0 : l'eau libre, 1 ou 2 : la glace, 3 : avec de la neige dessus). */
    static int floe(int x, int z) {
        double field = Terrain.ice(x, z);
        if (field < 0.14) return 0;
        for (int i = Math.floorDiv(x, FLOE) - 1; i <= Math.floorDiv(x, FLOE) + 1; i++) {
            for (int k = Math.floorDiv(z, FLOE) - 1; k <= Math.floorDiv(z, FLOE) + 1; k++) {
                if (rnd(i, k, 21) > 0.12 + 0.36 * field) continue;
                double cx = (i + rnd(i, k, 22)) * FLOE, cz = (k + rnd(i, k, 23)) * FLOE, radius = 1.6 + 5.2 * Math.pow(rnd(i, k, 24), 1.6);
                double d = Math.hypot(x - cx, (z - cz) * (0.8 + 0.6 * rnd(i, k, 25))) / radius + 0.3 * Shape.noise(x / 3.0, z / 3.0, 7201);
                if (d < 1) return d < 0.55 && rnd(i, k, 26) < 0.7 ? 3 : radius > 4 ? 2 : 1;
            }
        }
        return 0;
    }

    private IceShape() {}
}
