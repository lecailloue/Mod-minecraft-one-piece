package net.lecailloue.onepiece.world;

import java.util.ArrayList;
import java.util.List;

import net.lecailloue.onepiece.world.Islands.Island;

/**
 * Le relief de Grand Line. Il ne depend pas de la graine du monde : les iles sont les memes et au meme endroit
 * dans toutes les parties.
 */
public final class Terrain {
    public static final int SEA = 63;
    /** Niveau de la lave dans le cratere. */
    public static final int LAVA_LEVEL = 146;
    /** Au-dela de cette distance (en rayons) on est dans l'ocean. */
    private static final double COAST_BIOME = 1.09;

    // ------------------------------------------------------------------ bruit

    private static double hash(int x, int z, int seed) {
        int h = x * 374761393 + z * 668265263 + seed * 1274126177;
        h = (h ^ (h >>> 13)) * 1103515245;
        return ((h ^ (h >>> 16)) & 0x7fffffff) / (double) 0x7fffffff;
    }

    private static double fade(double k) { return k * k * (3 - 2 * k); }

    /** Bruit lisse entre -1 et 1. */
    private static double noise(double x, double z, int seed) {
        int x0 = (int) Math.floor(x), z0 = (int) Math.floor(z);
        double fx = fade(x - x0), fz = fade(z - z0);
        double top = hash(x0, z0, seed) + (hash(x0 + 1, z0, seed) - hash(x0, z0, seed)) * fx;
        double bottom = hash(x0, z0 + 1, seed) + (hash(x0 + 1, z0 + 1, seed) - hash(x0, z0 + 1, seed)) * fx;
        return (top + (bottom - top) * fz) * 2 - 1;
    }

    private static double fbm(double x, double z, double scale, int seed) {
        return noise(x / scale, z / scale, seed) * 0.62 + noise(x / scale * 2.1, z / scale * 2.1, seed + 7) * 0.27
                + noise(x / scale * 4.3, z / scale * 4.3, seed + 13) * 0.11;
    }

    private static double clamp(double v) { return Math.max(0, Math.min(1, v)); }
    private static double smooth(double v) { return fade(clamp(v)); }
    private static double mix(double a, double b, double k) { return a + (b - a) * k; }

    // ------------------------------------------------------------------ forme des iles

    /** L'ile dont l'influence s'etend jusqu'ici, ou null en pleine mer. */
    private static Island near(double x, double z) {
        for (Island island : Islands.ALL) {
            double dx = x - island.x(), dz = z - island.z(), reach = island.radius() * 1.8;
            if (Math.abs(dx) < reach && Math.abs(dz) < reach && dx * dx + dz * dz < reach * reach) return island;
        }
        return null;
    }

    /** Distance au centre en rayons de l'ile, avec une cote decoupee : 1 sur le rivage. */
    public static double distance(Island island, double x, double z) {
        int seed = island.index() * 101;
        double dx = x - island.x(), dz = z - island.z(), r = island.radius();
        double wx = dx + r * 0.10 * noise(x / 170, z / 170, seed + 1) + 14 * noise(x / 47, z / 47, seed + 2);
        double wz = dz + r * 0.10 * noise(x / 170, z / 170, seed + 3) + 14 * noise(x / 47, z / 47, seed + 4);
        // de grandes avancees et des criques, seulement pres de la cote
        double edge = smooth((Math.hypot(dx, dz) / r - 0.35) / 0.4) * r * 0.2;
        wx += edge * noise(x / (r * 0.5), z / (r * 0.5), seed + 6);
        wz += edge * noise(x / (r * 0.5), z / (r * 0.5), seed + 8);
        return Math.sqrt(wx * wx + wz * wz) / r * (1 + 0.11 * noise(x / 260, z / 260, seed + 5));
    }

    /** L'indice de l'ile ou l'on se trouve, ou -1 en mer. */
    public static int islandAt(double x, double z) {
        // la cote d'Elyshimasi est dessinee
        if (Town.elyshimasi(x, z)) return Town.nature((int) Math.floor(x), (int) Math.floor(z)) > 0 ? 1 : -1;
        if (Town.automne(x, z)) return Town.nature((int) Math.floor(x), (int) Math.floor(z)) > 0 ? Islands.byId("2.3").index() : -1;
        Island island = near(x, z);
        return island != null && distance(island, x, z) < COAST_BIOME ? island.index() : -1;
    }

    /** Les zones de la mer, dans l'ordre des biomes de tools/world.py. */
    public enum Sea { DEEP, KELP_GOLD, KELP_DARK, CORAL, SHOAL, SEAGRASS, SAND, ICE, VOLCANIC }

    private static double reefNoise(double x, double z) { return fbm(x, z, 900, 9101); }

    private static double trench(double x, double z) {
        return Math.pow(Math.max(0, 1 - 4 * Math.abs(noise(x / 520, z / 520, 9003))), 2);
    }

    /** La zone de mer ici : foret de kelp, recif, herbiers... Elle ne depend que de la place, pas de la graine. */
    public static Sea zone(double x, double z) {
        if (volcanoAt(x, z) != null) return Sea.VOLCANIC;
        if (ice(x, z) > 0.12) return Sea.ICE;
        double v = reefNoise(x, z);
        if (v > 0.22) return Sea.CORAL;
        if (v > 0.10) return Sea.SHOAL;
        if (trench(x, z) > 0.45) return Sea.DEEP;
        if (v < -0.28) return Sea.KELP_DARK;
        if (v < -0.10) return Sea.KELP_GOLD;
        return noise(x / 600, z / 600, 9102) > 0 ? Sea.SEAGRASS : Sea.SAND;
    }

    /** Le fond de l'ocean : profond (autour de y = -4, soit 67 blocs d'eau), avec des fosses ; plus haut sous les
     *  forets de kelp, et en plateaux de recifs de corail a une vingtaine de blocs sous la surface. */
    private static double seabed(double x, double z) {
        double floor = plain(x, z), ice = ice(x, z);
        // les icebergs flottent au-dessus d'une mer profonde, sans recif
        if (ice > 0) floor = mix(floor, Math.min(floor, -5 + 6 * noise(x / 60, z / 60, 9403)), smooth(ice / 0.3));
        for (Chart.Volcano v : Chart.VOLCANOES) {
            double reach = v.radius() * 1.9;
            if (Math.abs(x - v.x()) > reach || Math.abs(z - v.z()) > reach) continue;
            // le volcan se dresse au milieu d'une fosse, meme la ou le fond est haut
            double d = Math.hypot(x - v.x(), z - v.z()) / v.radius();
            floor = mix(floor, Math.min(floor, -7 + 3 * noise(x / 23, z / 23, 9340)), smooth((1.85 - d) / 0.6));
            floor = cone(v, x, z, floor);
        }
        for (Chart.Temple t : Chart.TEMPLES) {
            if (Math.abs(x - t.x()) > TEMPLE * 2 || Math.abs(z - t.z()) > TEMPLE * 2) continue;
            floor = mix(floor, templeFloor(t), smooth((1.9 - Math.hypot(x - t.x(), z - t.z()) / TEMPLE) / 0.8));
        }
        return floor;
    }

    /** Autour d'un temple, le fond est plat jusqu'a cette distance. */
    static final int TEMPLE = 40;

    /** La hauteur du sol d'un temple : au fond, meme la ou il y a un recif. */
    static int templeFloor(Chart.Temple t) { return (int) Math.max(-16, Math.min(6, Math.round(plain(t.x(), t.z())))); }

    private static double plain(double x, double z) {
        double base = -4 + 16 * fbm(x, z, 190, 9001) + 4 * noise(x / 37, z / 37, 9002) - 18 * trench(x, z);
        double v = reefNoise(x, z);
        double kelp = smooth((-0.08 - v) / 0.15);
        double reef = smooth((v - 0.02) / 0.20);
        double top = 40 + 4 * noise(x / 29, z / 29, 9104) + 3 * fbm(x, z, 70, 9105);
        return mix(base + 18 * kelp, top, reef);
    }

    /** La force du champ d'icebergs : 0 en dehors, 1 en plein dedans. */
    public static double ice(double x, double z) {
        double best = 0;
        for (Chart.Ice field : Chart.ICE) {
            double dx = x - field.x(), dz = z - field.z(), reach = field.outer() + 230;
            if (Math.abs(dx) > reach || Math.abs(dz) > reach) continue;
            double far = Math.hypot(dx, dz) + 170 * noise(x / 380, z / 380, 9401) + 50 * noise(x / 110, z / 110, 9402);
            best = Math.max(best, smooth((far - field.inner()) / 140) * smooth((field.outer() - far) / 320));
        }
        return best;
    }

    // ------------------------------------------------------------------ les volcans sous-marins

    /** Ou commence le cratere, en rayons du volcan. */
    static final double CRATER = 0.16;

    /** Le volcan sous-marin dont le pied est ici, ou null. */
    public static Chart.Volcano volcanoAt(double x, double z) {
        for (Chart.Volcano v : Chart.VOLCANOES) {
            double dx = x - v.x(), dz = z - v.z(), reach = v.radius() * 1.3;
            if (Math.abs(dx) < reach && Math.abs(dz) < reach && dx * dx + dz * dz < reach * reach) return v;
        }
        return null;
    }

    /** Distance au centre d'un volcan sous-marin, en rayons : 1 a son pied, avec des ravines qui descendent du sommet. */
    static double volcanoDistance(Chart.Volcano v, double x, double z) {
        double dx = x - v.x(), dz = z - v.z(), far = Math.hypot(dx, dz) + 1e-6;
        double gully = noise(dx / far * 3.1 + v.index() * 9, dz / far * 3.1, 9301 + v.index()), wobble = noise(x / 12, z / 12, 9320);
        return far / (v.radius() * (1 + 0.17 * gully + 0.05 * wobble));
    }

    private static double cone(Chart.Volcano v, double x, double z, double floor) {
        double d = volcanoDistance(v, x, z), up = (1 - d) / (1 - CRATER);
        if (up <= 0) return floor;
        double rough = 2.4 * noise(x / 7, z / 7, 9330 + v.index());
        double h = mix(floor, v.top(), Math.pow(Math.min(1, up), 1.4)) + rough * clamp(up * 4);
        if (d < CRATER) h -= (6 + v.radius() * 0.075) * smooth((CRATER - d) / (CRATER * 0.5));
        return Math.max(floor, h);
    }

    /** Un point de cette zone, loin des iles, avec cinq points autour dans la meme zone ; null si rien en vue. */
    public static int[] findZone(Sea zone, int fromX, int fromZ) {
        if (zone == Sea.VOLCANIC) {
            Chart.Volcano v = Chart.nearest(Chart.VOLCANOES, o -> Math.hypot(o.x() - fromX, o.z() - fromZ));
            return new int[]{v.x() + (int) (v.radius() * 0.6), v.z()};
        }
        if (zone == Sea.ICE) {
            Chart.Ice field = Chart.nearest(Chart.ICE, o -> Math.hypot(o.x() - fromX, o.z() - fromZ));
            int far = (field.inner() + field.outer()) / 2;
            for (int step = 0; step < 24; step++) {
                int x = field.x() + (int) (Math.cos(step * Math.PI / 12) * far), z = field.z() + (int) (Math.sin(step * Math.PI / 12) * far);
                if (zone(x, z) == Sea.ICE && microAt(x, z) < 0) return new int[]{x, z};
            }
        }
        for (int ring = 0; ring < 60; ring++) {
            int radius = ring * 150;
            int steps = Math.max(1, ring * 8);
            for (int step = 0; step < steps; step++) {
                double angle = step * Math.PI * 2 / steps;
                int x = fromX + (int) (Math.cos(angle) * radius), z = fromZ + (int) (Math.sin(angle) * radius);
                boolean ok = true;
                for (int[] d : new int[][]{{0, 0}, {40, 0}, {-40, 0}, {0, 40}, {0, -40}, {60, 60}, {-60, -60}}) {
                    if (zone(x + d[0], z + d[1]) != zone || islandAt(x + d[0], z + d[1]) >= 0 || near(x + d[0], z + d[1]) != null) {
                        ok = false;
                        break;
                    }
                }
                if (ok) return new int[]{x, z};
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ les micro-iles

    /** Une micro-ile : 20 blocs de diametre au plus a la plage, un sommet de quelques blocs, des pentes qui plongent au fond. */
    public record Micro(int index, int x, int z, double radius, double peak) {
        double reach() { return radius * 3.3; }
    }

    /** Les micro-iles, la ou le joueur les a dessinees sur la carte (Chart). */
    public static final List<Micro> MICRO = makeMicro();
    /** Les memes, rangees par cases de 512 blocs : le relief demande souvent s'il y en a une ici. */
    private static final int GRID = 512, GRID_X = Chart.EDGE[0] - 2048, GRID_Z = Chart.EDGE[2] - 2048, GRID_W = (Chart.EDGE[1] - GRID_X) / GRID + 5, GRID_H = (Chart.EDGE[3] - GRID_Z) / GRID + 5;
    private static final Micro[][] MICRO_GRID = grid();

    private static List<Micro> makeMicro() {
        java.util.Random random = new java.util.Random(0x15EA1L);
        List<Micro> found = new ArrayList<>();
        for (Chart.Point p : Chart.ISLETS) found.add(new Micro(found.size(), p.x(), p.z(), 6 + random.nextDouble() * 2, 65.4 + random.nextDouble() * 5));
        return List.copyOf(found);
    }

    private static Micro[][] grid() {
        Micro[][] grid = new Micro[GRID_W * GRID_H][];
        for (int i = 0; i < GRID_W; i++) {
            for (int k = 0; k < GRID_H; k++) {
                int x = GRID_X + i * GRID, z = GRID_Z + k * GRID;
                List<Micro> here = MICRO.stream().filter(m -> m.x + m.reach() >= x && m.x - m.reach() <= x + GRID && m.z + m.reach() >= z && m.z - m.reach() <= z + GRID).toList();
                if (!here.isEmpty()) grid[k * GRID_W + i] = here.toArray(new Micro[0]);
            }
        }
        return grid;
    }

    private static final Micro[] NONE = {};

    private static Micro[] microNear(double x, double z) {
        int i = Math.floorDiv((int) Math.floor(x) - GRID_X, GRID), k = Math.floorDiv((int) Math.floor(z) - GRID_Z, GRID);
        Micro[] here = i < 0 || k < 0 || i >= GRID_W || k >= GRID_H ? null : MICRO_GRID[k * GRID_W + i];
        return here == null ? NONE : here;
    }

    /** Distance au centre d'une micro-ile en rayons, avec une cote un peu irreguliere. */
    private static double microDistance(Micro m, double x, double z) {
        double dx = x - m.x, dz = z - m.z;
        double wobble = 1 + 0.12 * noise(x / 9, z / 9, 9200 + m.index) + 0.06 * noise(x / 4.5, z / 4.5, 9300 + m.index);
        return Math.hypot(dx, dz) / m.radius / wobble;
    }

    /** L'indice de la micro-ile dont la plage et le haut-fond sont ici, ou -1. */
    public static int microAt(double x, double z) {
        for (Micro m : microNear(x, z)) {
            if (Math.abs(x - m.x) > m.reach() || Math.abs(z - m.z) > m.reach()) continue;
            if (microDistance(m, x, z) < 2.0) return m.index;
        }
        return -1;
    }

    /** La hauteur du sol (la mer est a 63). */
    public static double height(double x, double z) {
        double h = baseHeight(x, z);
        for (Micro m : microNear(x, z)) {
            if (Math.abs(x - m.x) > m.reach() || Math.abs(z - m.z) > m.reach()) continue;
            double d = microDistance(m, x, z);
            if (d >= 3.2) continue;
            double there;
            if (d < 1) there = 63.4 + (m.peak - 63.4) * smooth((1 - d) / 0.75);
            else there = mix(63.4, h, smooth((d - 1) / 2.2));
            h = Math.max(h, there);
        }
        return h;
    }

    private static double baseHeight(double x, double z) {
        if (!Town.covers(x, z)) return natural(x, z);
        // au large, le relief dessine rejoint le fond calcule
        double edge = smooth(Town.inside(x, z) / 90);
        return edge >= 1 ? Town.height(x, z) : mix(natural(x, z), Town.height(x, z), edge);
    }

    /** Le relief calcule, sans les villes de l'ile 0 : tools/ile0/nature.py en est la copie. */
    static double natural(double x, double z) {
        Island island = near(x, z);
        if (island == null) return seabed(x, z);
        double d = distance(island, x, z);
        // la mer descend en pente reguliere juste apres la plage
        if (d >= 1) return mix(63.4, seabed(x, z), Math.pow(clamp((d - 1) / 0.45), 1.15));

        int seed = island.index() * 101 + 50;
        double r = island.radius(), dx = x - island.x(), dz = z - island.z();
        double t = 1 - d;
        // la plage monte en pente douce, puis le relief commence
        double base = 63.4 + 4.6 * smooth(t / 0.12);
        // l'interieur ne redescend jamais sous la mer, sauf la ou l'on veut de l'eau
        double floor = Math.min(base, 65);
        double in = smooth(t / 0.3);
        double h = switch (island.relief()) {
            case "plaine" -> Math.max(floor, base + in * (3 + 6 * fbm(x, z, 110, seed)));
            case "collines" -> Math.max(floor, base + in * (11 + 17 * fbm(x, z, 115, seed) + 4 * fbm(x, z, 34, seed + 1)));
            case "montagne" -> {
                double peak = Math.pow(smooth((0.85 - d) / 0.85), 1.4);
                double ridge = 1 - Math.abs(noise(x / 72, z / 72, seed + 2));
                yield base + in * (7 + 8 * fbm(x, z, 60, seed)) + peak * (62 + 34 * ridge + 7 * fbm(x, z, 26, seed + 1));
            }
            case "volcan" -> {
                double cone = 105 * Math.pow(clamp((0.8 - d) / 0.66), 1.5);
                if (d < 0.15) cone -= 46 * smooth((0.15 - d) / 0.06);
                yield base + in * 4 * fbm(x, z, 40, seed) + cone + 3 * noise(x / 13, z / 13, seed + 1) * clamp(cone / 30);
            }
            case "dunes" -> {
                double dune = 1 - Math.abs(noise((x + z * 0.45) / 52, (z - x * 0.45) / 110, seed));
                double v = Math.max(floor, base + in * (2 + 11 * dune * dune + 4 * fbm(x, z, 200, seed + 1)));
                // l'oasis au milieu
                yield mix(v, 59, smooth((0.14 - d) / 0.07));
            }
            case "marais" -> {
                double v = Math.min(base, 64.2) + in * (1.6 * fbm(x, z, 45, seed));
                double pond = -noise(x / 31, z / 31, seed + 1) - 0.18;
                yield mix(v, 60, in * smooth(pond / 0.18));
            }
            case "canyons" -> {
                double v = Math.max(floor, base + in * (15 + 20 * fbm(x, z, 100, seed) + 5 * fbm(x, z, 30, seed + 1)));
                double gorge = Math.abs(noise(x / 95, z / 95, seed + 2));
                yield mix(v, 60, in * smooth((0.11 - gorge) / 0.07));
            }
            case "terrasses" -> {
                double v = in * (16 + 20 * fbm(x, z, 105, seed));
                double step = 6, low = Math.floor(v / step);
                yield Math.max(floor, base + (low + smooth((v / step - low - 0.75) / 0.25)) * step);
            }
            case "aiguilles" -> Math.max(floor, base + in * (7 + 9 * fbm(x, z, 90, seed))) + spikes(x, z, seed) * in;
            case "atoll" -> {
                double v = base + in * (5 + 6 * fbm(x, z, 60, seed));
                double lagoon = smooth((0.56 - d) / 0.1);
                v = mix(v, 56 + 2 * fbm(x, z, 30, seed + 1), lagoon);
                double islet = noise(x / 58, z / 58, seed + 2) - 0.42;
                yield islet > 0 && lagoon > 0.5 ? Math.max(v, 62 + islet * 22) : v;
            }
            case "marineford" -> {
                double v = base + in * (4 + 2 * fbm(x, z, 90, seed));
                // le rempart naturel sur le pourtour
                double rim = (d - 0.8) / 0.045;
                v += 17 * Math.exp(-rim * rim);
                // la grande place surelevee au nord
                double plaza = Math.hypot(dx, dz + r * 0.32) / (r * 0.24);
                v = mix(v, 84, smooth((1.12 - plaza) / 0.14));
                // la baie ouverte au sud
                double bay = Math.hypot(dx, dz - r * 0.62) / (r * 0.46);
                yield mix(v, 52, smooth((1.06 - bay) / 0.1));
            }
            case "plateau" -> {
                double low = base + in * (3 + 2 * fbm(x, z, 70, seed));
                double top = 150 + 4 * fbm(x, z, 70, seed + 1);
                double v = mix(low, top, smooth((0.68 - d) / 0.025));
                // la montee, au sud
                double off = Math.abs(dx + 34 * noise(dz / 90, 0.5, seed + 2));
                double climb = mix(base, top, clamp((1.0 - d) / 0.36));
                yield mix(v, Math.max(v, climb), smooth((30 - off) / 8));
            }
            case "laugh_tale" -> {
                double v = base + in * (12 + 13 * fbm(x, z, 100, seed) + 4 * fbm(x, z, 32, seed + 1));
                double mount = smooth((0.5 - d) / 0.36);
                v = Math.max(floor, Math.min(v + 92 * mount, 146 + 2 * fbm(x, z, 20, seed + 2)));
                double bay = Math.hypot(dx - r * 0.78, dz) / (r * 0.42);
                yield mix(v, 55, smooth((1.08 - bay) / 0.14));
            }
            // des mesas en gradins et un massif au nord
            case "mesas" -> {
                double v = in * (10 + 16 * fbm(x, z, 90, seed));
                double step = 6, low = Math.floor(v / step);
                double terraces = base + (low + smooth((v / step - low - 0.9) / 0.1)) * step;
                yield Math.max(floor, terraces) + massif(x, z, dx, dz + r * 0.25, r * 0.42, 62, seed);
            }
            case "falaises" -> {
                double v = in * (20 + 30 * fbm(x, z, 80, seed));
                double step = 7, low = Math.floor(v / step);
                yield Math.max(floor, base + (low + smooth((v / step - low - 0.82) / 0.18)) * step) + massif(x, z, dx, dz + r * 0.2, r * 0.4, 48, seed);
            }
            case "colline_pic" -> Math.max(floor, base + in * (10 + 15 * fbm(x, z, 105, seed) + 3 * fbm(x, z, 32, seed + 1)))
                    + massif(x, z, dx, dz + r * 0.12, r * 0.4, 44, seed);
            // des collines traversees par des rivieres qui serpentent
            case "riviere" -> {
                double v = Math.max(floor, base + in * (13 + 17 * fbm(x, z, 100, seed) + 4 * fbm(x, z, 30, seed + 1)));
                double river = Math.abs(noise((x + 30 * noise(x / 60, z / 60, seed + 4)) / 150,
                        (z + 30 * noise(x / 60, z / 60, seed + 5)) / 150, seed + 2));
                // une large vallee, puis le lit de la riviere au fond
                double valley = mix(v, 66, in * smooth((0.34 - river) / 0.24));
                yield mix(valley, 57, in * smooth((0.13 - river) / 0.05));
            }
            // un haut plateau fendu par des gorges aux parois raides
            case "gorge" -> {
                double v = base + in * (24 + 12 * fbm(x, z, 75, seed) + 5 * fbm(x, z, 24, seed + 1));
                double cut = Math.abs(noise((x + 24 * noise(x / 40, z / 40, seed + 4)) / 135,
                        (z + 24 * noise(x / 40, z / 40, seed + 5)) / 135, seed + 2));
                yield mix(v, 56, in * smooth((0.22 - cut) / 0.04));
            }
            // des buttes rocheuses aux flancs raides
            case "buttes" -> {
                double v = base + in * (8 + 10 * fbm(x, z, 90, seed));
                double butte = smooth((fbm(x, z, 62, seed + 3) - 0.16) / 0.12);
                yield Math.max(floor, v) + in * butte * (17 + 5 * fbm(x, z, 22, seed + 4));
            }
            default -> base;
        };
        return h;
    }

    /** Une montagne dechiquetee posee a un endroit de l'ile. */
    private static double massif(double x, double z, double dx, double dz, double radius, double tall, int seed) {
        double k = 1 - Math.hypot(dx, dz) / radius;
        if (k <= 0) return 0;
        double ridge = 1 - Math.abs(noise(x / 38, z / 38, seed + 8));
        return tall * Math.pow(k, 1.3) * (0.7 + 0.45 * ridge + 0.12 * fbm(x, z, 16, seed + 9));
    }

    /** Un point au fond d'une riviere ou d'une gorge, pres du centre de l'ile, ou null. */
    public static int[] riverPoint(Island island) {
        for (int radius = 0; radius < island.radius() / 2; radius += 4) {
            for (int step = 0; step < 72; step++) {
                double a = step * Math.PI / 36;
                int x = island.x() + (int) (Math.cos(a) * radius), z = island.z() + (int) (Math.sin(a) * radius);
                if (height(x, z) < 59) return new int[] {x, z};
            }
        }
        return null;
    }

    /** Des pics de roche plantes au hasard. */
    private static double spikes(double x, double z, int seed) {
        int cell = 44, cx = (int) Math.floor(x / cell), cz = (int) Math.floor(z / cell);
        double best = 0;
        for (int i = cx - 1; i <= cx + 1; i++) {
            for (int k = cz - 1; k <= cz + 1; k++) {
                if (hash(i, k, seed + 3) > 0.55) continue;
                double px = (i + hash(i, k, seed + 4)) * cell, pz = (k + hash(i, k, seed + 5)) * cell;
                double radius = 8 + 8 * hash(i, k, seed + 6), tall = 20 + 42 * hash(i, k, seed + 7);
                double k2 = 1 - Math.hypot(x - px, z - pz) / radius;
                if (k2 > 0) best = Math.max(best, tall * Math.pow(k2, 0.8));
            }
        }
        return best;
    }

    private Terrain() {}
}
