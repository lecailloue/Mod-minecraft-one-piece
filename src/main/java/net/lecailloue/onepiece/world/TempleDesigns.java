package net.lecailloue.onepiece.world;

import java.util.List;
import java.util.Random;

/**
 * Les plans des temples engloutis : un temple a colonnes, une pyramide, une rotonde sous sa coupole et un sanctuaire a portiques, chacun dans deux
 * matieres. Au coeur de chacun, un conduit entoure de son cadre (on y respire sous l'eau) et des coffres. La mer les a uses : pierres fendues,
 * colonnes tombees, coraux. x va vers l'entree, y vers le haut ; y = 0 est le premier bloc au-dessus du fond.
 */
final class TempleDesigns {
    static final List<String> ALL = List.of("colonnes_marbre", "colonnes_gres", "pyramide_mer", "pyramide_or", "rotonde_cuivre", "rotonde_amethyste", "torii_rouge", "torii_nuit");

    /** Les matieres d'un temple : la pierre et deux pierres usees, le sol, la colonne, le toit et son bord, la lumiere, l'ornement. */
    private record Stuff(String stone, String worn, String moss, String floor, String shaft, String roof, String edge, String light, String gem) {}

    private static Stuff stuff(String name) {
        return switch (name) {
            case "colonnes_marbre" -> new Stuff("calcite", "diorite", "polished_diorite", "prismarine_bricks", "quartz_pillar|y", "dark_prismarine", "smooth_quartz", "sea_lantern", "gold_block");
            case "colonnes_gres" -> new Stuff("smooth_sandstone", "sandstone", "cut_sandstone", "smooth_red_sandstone", "cut_sandstone", "cut_red_sandstone", "chiseled_sandstone", "ochre_froglight|y", "lapis_block");
            case "pyramide_mer" -> new Stuff("prismarine_bricks", "prismarine", "prismarine", "dark_prismarine", "dark_prismarine", "dark_prismarine", "dark_prismarine", "sea_lantern", "gold_block");
            case "pyramide_or" -> new Stuff("mossy_stone_bricks", "cracked_stone_bricks", "moss_block", "polished_andesite", "chiseled_stone_bricks", "gold_block", "raw_gold_block", "shroomlight", "gold_block");
            case "rotonde_cuivre" -> new Stuff("dark_prismarine", "prismarine_bricks", "prismarine", "waxed_oxidized_cut_copper", "waxed_oxidized_copper", "waxed_oxidized_cut_copper", "waxed_exposed_copper", "sea_lantern", "waxed_copper_block");
            case "rotonde_amethyste" -> new Stuff("purpur_block", "calcite", "purpur_block", "smooth_quartz", "purpur_pillar|y", "amethyst_block", "smooth_quartz", "pearlescent_froglight|y", "amethyst_block");
            case "torii_rouge" -> new Stuff("stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks", "polished_andesite", "stripped_mangrove_wood", "deepslate_tiles", "gold_block", "shroomlight", "gold_block");
            default -> new Stuff("polished_blackstone_bricks", "polished_blackstone", "gilded_blackstone", "polished_deepslate", "red_nether_bricks", "warped_planks", "gold_block", "sea_lantern", "crying_obsidian");
        };
    }

    static Blueprint build(String name, int seed) {
        Blueprint b = new Blueprint();
        Random r = new Random(seed * 7919L + name.hashCode());
        Stuff s = stuff(name);
        if (name.startsWith("colonnes")) columns(b, s, r, seed);
        else if (name.startsWith("pyramide")) pyramid(b, s, r, seed);
        else if (name.startsWith("rotonde")) rotunda(b, s, r, seed);
        else shrine(b, s, r, seed);
        return b;
    }

    // ------------------------------------------------------------------ aides

    /** La pierre du temple, plus ou moins usee selon l'endroit. */
    private static String stone(Stuff s, int x, int y, int z, int seed) {
        double old = Shape.noise(x / 5.0 + y * 0.3, z / 5.0 - y * 0.2, 8100 + seed), h = Shape.hash(x * 5 + y, z * 3 - y, 8101 + seed);
        return h < 0.10 + 0.22 * old ? s.moss : h < 0.24 + 0.3 * old ? s.worn : s.stone;
    }

    private static void block(Blueprint b, Stuff s, int seed, int x0, int y0, int z0, int x1, int y1, int z1) {
        for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) b.set(x, y, z, stone(s, x, y, z, seed));
    }

    /** Une colonne de deux blocs de cote, avec sa base et son chapiteau ; "broken" : elle s'arrete la, sans chapiteau. */
    private static void column(Blueprint b, Stuff s, int seed, int x, int y, int z, int tall, int broken) {
        int top = broken > 0 ? Math.min(broken, tall) : tall;
        for (int i = 0; i < top; i++) {
            boolean plate = i == 0 || i == tall - 1;
            for (int a = -1; a <= 2; a++) for (int c = -1; c <= 2; c++) {
                boolean core = a >= 0 && a <= 1 && c >= 0 && c <= 1, corner = (a < 0 || a > 1) && (c < 0 || c > 1);
                if (core && (i < top - 1 || broken <= 0 || (a + c & 1) == 0)) b.set(x + a, y + i, z + c, s.shaft);
                else if (plate && !corner) b.set(x + a, y + i, z + c, s.edge);
            }
        }
    }

    /** Le conduit et deux anneaux de son cadre : assez pour respirer a soixante blocs a la ronde. (x, y, z) : le conduit. */
    private static void conduit(Blueprint b, int x, int y, int z) {
        for (int i = -2; i <= 2; i++) for (int k = -2; k <= 2; k++) {
            if (Math.max(Math.abs(i), Math.abs(k)) != 2) continue;
            String frame = Math.abs(i) == 2 && Math.abs(k) == 2 ? "sea_lantern" : "prismarine_bricks";
            b.set(x + i, y, z + k, frame);
            b.set(x + i, y + k, z, frame);
        }
        for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) for (int k = -1; k <= 1; k++) b.remove(x + i, y + j, z + k);
        b.set(x, y, z, "conduit");
    }

    private static final String[] CORAL = {"rose", "orange", "violet", "cyan", "jaune", "rouge"};

    /** Des coraux et des lumieres vivantes au pied du temple et sur ses dalles. */
    private static void growth(Blueprint b, Random r, int radius, int many) {
        for (int n = 0; n < many; n++) {
            double a = r.nextDouble() * Math.PI * 2, d = radius * (0.72 + 0.3 * r.nextDouble());
            int x = (int) Math.round(Math.cos(a) * d), z = (int) Math.round(Math.sin(a) * d), y = 0;
            while (b.has(x, y, z) && y < 40) y++;
            if (y > 6) continue;
            String c = CORAL[r.nextInt(CORAL.length)];
            double kind = r.nextDouble();
            if (kind < 0.35) b.set(x, y, z, "onepiecemod:mer_branche_" + c);
            else if (kind < 0.5) b.set(x, y, z, "onepiecemod:mer_bulbe");
            else if (kind < 0.65) b.set(x, y, z, "onepiecemod:mer_anemone");
            else if (kind < 0.8) for (int i = 0; i < 1 + r.nextInt(3); i++) b.set(x, y + i, z, "onepiecemod:mer_corail_" + c);
            else b.set(x, y, z, "onepiecemod:mer_eponge_tube");
        }
    }

    /** Un grand trident dresse, les dents en l'air. */
    private static void trident(Blueprint b, Stuff s, int x, int y, int z, int tall) {
        for (int i = 0; i < 2; i++) for (int a = -1; a <= 1; a++) for (int c = -1; c <= 1; c++) if (i == 0 || a == 0 || c == 0) b.set(x + a, y + i, z + c, s.edge);
        for (int i = 2; i < tall; i++) b.set(x, y + i, z, i == tall / 2 ? s.light : s.gem);
        for (int k = -3; k <= 3; k++) b.set(x, y + tall - 5 + (Math.abs(k) == 3 ? 1 : 0), z + k, s.gem);
        for (int i = 0; i < 4; i++) for (int k = -3; k <= 3; k += 3) if (k != 0 || i < 3) b.set(x, y + tall - 4 + i + (k == 0 ? 2 : 1), z + k, i == 3 ? s.light : s.gem);
    }

    /** Un lampadaire de pierre. */
    private static void lantern(Blueprint b, Stuff s, int seed, int x, int y, int z) {
        b.set(x, y, z, stone(s, x, y, z, seed));
        b.set(x, y + 1, z, s.stone);
        b.set(x, y + 2, z, s.light);
        b.set(x, y + 3, z, s.edge);
    }

    // ------------------------------------------------------------------ le temple a colonnes

    private static void columns(Blueprint b, Stuff s, Random r, int seed) {
        // trois marches, puis le sol
        for (int i = 0; i < 3; i++) block(b, s, seed, -28 + 2 * i, i, -19 + 2 * i, 29 - 2 * i, i, 20 - 2 * i);
        for (int x = -23; x <= 24; x++) for (int z = -14; z <= 15; z++) {
            boolean aisle = z == -1 || z == 2;
            b.set(x, 2, z, aisle && Math.floorMod(x, 6) == 0 ? s.light : (Math.floorDiv(x, 2) + Math.floorDiv(z, 2) & 1) == 0 ? s.floor : stone(s, x, 2, z, seed));
        }
        int tall = 14, beam = 3 + tall;
        // les colonnes ; un angle s'est effondre
        int[] rows = {-13, -8, -3, 3, 8, 13};
        for (int i = 0; i < 10; i++) for (int row : rows) {
            int x = -23 + 5 * i;
            boolean end = i == 0 || i == 9, side = row == -13 || row == 13;
            if (!end && !side) continue;
            double fallen = Math.hypot(x + 23, (row - 13) * 1.3);
            column(b, s, seed, x, 3, row, tall, fallen < 19 ? 3 + (int) (fallen * 0.45) + r.nextInt(3) : 0);
        }
        // l'architrave, la frise, puis le toit a deux pentes ; la mer en a mange un morceau
        for (int x = -24; x <= 25; x++) for (int z = -14; z <= 16; z++) {
            boolean ring = x <= -22 || x >= 22 || z <= -12 || z >= 13;
            double hole = Math.hypot((x + 25) / 1.25, z - 17) / 20 + 0.24 * Shape.noise(x / 4.0, z / 4.0, 8200 + seed), middle = Math.hypot((x - 5) / 1.7, z + 2) / 7 + 0.3 * Shape.noise(x / 3.0, z / 3.0, 8201 + seed);
            if (hole < 1) continue;
            if (ring) {
                b.set(x, beam, z, stone(s, x, beam, z, seed));
                b.set(x, beam + 1, z, (x + z & 3) == 0 ? s.gem : s.edge);
            }
            int rise = 8 - (int) Math.floor(Math.abs(z - 1) / 2.0);
            if (middle < 1) continue;
            for (int k = 0; k < 2; k++) if (rise + k >= 0) b.set(x, beam + 2 + rise - k, z, rise == 8 && k == 0 ? s.gem : s.roof);
            // les deux frontons
            if (x == -23 || x == 24) for (int y = beam + 2; y < beam + 1 + rise; y++) b.set(x, y, z, stone(s, x, y, z, seed));
        }
        // sur le fronton de l'entree, un soleil
        for (int y = -3; y <= 3; y++) for (int z = -3; z <= 3; z++) {
            double d = Math.hypot(y, z);
            if (d < 1.6 || d < 3.4 && (y == 0 || z == 0 || Math.abs(y) == Math.abs(z))) b.set(25, beam + 5 + y, 1 + z, d < 1.6 ? s.light : s.gem);
        }
        // la salle : des murs, une grande porte, des fenetres
        for (int x = -14; x <= 13; x++) for (int z = -7; z <= 8; z++) for (int y = 3; y < beam; y++) {
            if (x != -14 && x != 13 && z != -7 && z != 8) continue;
            boolean door = x == 13 && z >= -1 && z <= 2 && y < 11, window = (z == -7 || z == 8) && Math.floorMod(x, 6) < 2 && y > 6 && y < 13, crumbled = z == 8 && x < -4 && y > 7 + x / 3 + 2 * Shape.noise(x / 2.0, y, 8300 + seed);
            if (!door && !window && !crumbled) b.set(x, y, z, y == beam - 1 || y == 3 ? s.edge : stone(s, x, y, z, seed));
        }
        // l'autel, au fond : le conduit, deux coffres et deux flammes
        block(b, s, seed, -13, 3, -3, -7, 3, 4);
        conduit(b, -10, 7, 0);
        for (int z : new int[]{-4, 5}) {
            b.set(-11, 3, z, "@tresor");
            for (int y = 3; y < 6; y++) b.set(-6, y, z, s.shaft);
            b.set(-6, 6, z, s.light);
        }
        for (int x = -2; x <= 8; x += 5) for (int z : new int[]{-5, 6}) lantern(b, s, seed, x, 3, z);
        // deux tridents gardent l'entree, une colonne couchee dort a cote
        trident(b, s, 33, 0, -11, 17);
        trident(b, s, 33, 0, 12, 17);
        for (int i = 0; i < 13; i++) for (int a = 0; a < 2; a++) for (int c = 0; c < 2; c++) if (i != 6 && i != 9) b.set(-24 + i, a, 23 + c + i / 4, s.shaft.replace("|y", "|x"));
        growth(b, r, 34, 90);
    }

    // ------------------------------------------------------------------ la pyramide

    private static void pyramid(Blueprint b, Stuff s, Random r, int seed) {
        int tiers = 5, step = 4, half = 25;
        for (int t = 0; t < tiers; t++) {
            int h = half - t * step;
            for (int y = t * step; y < (t + 1) * step; y++) for (int x = -h; x <= h; x++) for (int z = -h; z <= h; z++) {
                int out = Math.max(Math.abs(x), Math.abs(z)), other = Math.min(Math.abs(x), Math.abs(z));
                boolean shell = out > h - 3 || y == (t + 1) * step - 1;
                if (!shell) continue;
                boolean rim = y == (t + 1) * step - 1 && out >= h - 1, corner = other >= h - 1, panel = out == h && y % step == 1 && Math.floorMod(other, 6) == 3 && other > 4;
                if (panel) b.set(x, y, z, s.light);
                else b.set(x, y, z, rim || corner ? s.edge.equals("raw_gold_block") ? s.shaft : s.edge : stone(s, x, y, z, seed));
            }
            // des boules de lumiere aux angles
            for (int sx = -1; sx <= 1; sx += 2) for (int sz = -1; sz <= 1; sz += 2) {
                b.set(sx * h, (t + 1) * step, sz * h, s.shaft);
                b.set(sx * h, (t + 1) * step + 1, sz * h, s.light);
            }
        }
        int top = tiers * step;
        // un escalier au milieu de chaque face, borde de rampes
        for (int i = 0; i <= top; i++) for (int w = -4; w <= 4; w++) {
            int out = half + 3 - i;
            boolean rail = Math.abs(w) == 4;
            for (int y = Math.max(0, i - 3); y <= i - 1 + (rail ? 1 : 0); y++) {
                String what = rail ? s.shaft : i % 2 == 0 ? s.floor : stone(s, w, y, i, seed);
                if (y < top) for (int[] at : new int[][]{{out, w}, {-out, w}, {w, out}, {w, -out}}) b.set(at[0], y, at[1], what);
            }
        }
        // le sanctuaire du sommet : quatre piliers, un toit et une boule d'or
        for (int x = -5; x <= 5; x++) for (int z = -5; z <= 5; z++) {
            int far = Math.max(Math.abs(x), Math.abs(z));
            if (far > 1) b.set(x, top - 1, z, s.floor);
            for (int k = 0; k < 4; k++) if (far <= 5 - k) b.set(x, top + 7 + k, z, far == 5 - k ? s.roof : k == 0 && far < 2 ? s.light : s.stone);
        }
        for (int x : new int[]{-4, 3}) for (int z : new int[]{-4, 3}) for (int y = 0; y < 7; y++) for (int a = 0; a < 2; a++) for (int c = 0; c < 2; c++) b.set(x + a, top + y, z + c, y == 0 || y == 6 ? s.edge : s.shaft);
        for (int x = -2; x <= 2; x++) for (int y = 0; y <= 4; y++) for (int z = -2; z <= 2; z++) if (x * x + (y - 2) * (y - 2) + z * z <= 5) b.set(x, top + 11 + y, z, s.gem);
        // la chambre au tresor : on y descend par un puits depuis le sommet, ou par un couloir au pied
        int room = 11, ceil = 11;
        for (int x = -room; x <= room; x++) for (int z = -room; z <= room; z++) for (int y = 0; y <= ceil; y++) {
            int far = Math.max(Math.abs(x), Math.abs(z));
            if (y == 0) b.set(x, y, z, far % 4 == 2 ? s.light : (x + z & 1) == 0 ? s.floor : s.stone);
            else if (far == room || y == ceil) b.set(x, y, z, stone(s, x, y, z, seed));
            else b.remove(x, y, z);
        }
        for (int y = 1; y <= top; y++) for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) b.remove(x, y, z);
        for (int y = ceil + 1; y < top; y++) for (int x = -2; x <= 2; x++) for (int z = -2; z <= 2; z++) if (Math.max(Math.abs(x), Math.abs(z)) == 2) b.set(x, y, z, (y & 3) == 0 ? s.light : s.stone);
        for (int x = room - 1; x <= half + 4; x++) for (int z = -1; z <= 1; z++) for (int y = 1; y <= 4; y++) b.remove(x, y, z + 9);
        for (int x : new int[]{-7, 6}) for (int z : new int[]{-7, 6}) for (int y = 1; y < ceil; y++) for (int a = 0; a < 2; a++) for (int c = 0; c < 2; c++) b.set(x + a, y, z + c, y == 5 ? s.light : s.shaft);
        conduit(b, 0, 5, 0);
        for (int[] at : new int[][]{{-9, 0}, {0, -9}, {0, 9}}) {
            b.set(at[0], 1, at[1], "@tresor");
            for (int d = -1; d <= 1; d += 2) b.set(at[0] + (at[0] == 0 ? d : 0), 1, at[1] + (at[0] == 0 ? 0 : d), s.gem);
        }
        // la mer a fendu un cote
        for (int x = -half - 4; x <= half + 4; x++) for (int z = -half - 4; z <= half + 4; z++) for (int y = 5; y < top; y++) {
            double crack = Math.hypot(x + 17, z - 17) / (4.5 + y * 0.14) + 0.4 * Shape.noise(x / 3.0 + y, z / 3.0, 8400 + seed);
            if (crack < 1 && b.has(x, y, z)) b.remove(x, y, z);
        }
        growth(b, r, 36, 100);
    }

    // ------------------------------------------------------------------ la rotonde

    private static void rotunda(Blueprint b, Stuff s, Random r, int seed) {
        for (int x = -26; x <= 26; x++) for (int z = -26; z <= 26; z++) {
            double d = Math.hypot(x, z);
            for (int i = 0; i < 3; i++) if (d < 25.5 - 2.5 * i) b.set(x, i, z, stone(s, x, i, z, seed));
            if (d < 20.5) {
                // une rose des vents dans le sol
                double a = Math.atan2(z, x), star = Math.abs(Math.IEEEremainder(a, Math.PI / 4)) * d;
                boolean ray = d > 5 && d < 17 && star < (17 - d) * 0.22, circle = Math.abs(d - 18.5) < 0.6 || Math.abs(d - 5) < 0.6;
                b.set(x, 2, z, circle ? s.gem : ray ? s.edge : (x + z & 1) == 0 ? s.floor : stone(s, x, 2, z, seed));
            }
        }
        int tall = 13, ring = 3 + tall;
        for (int i = 0; i < 12; i++) {
            double a = (i + 0.5) * Math.PI / 6;
            int x = (int) Math.round(Math.cos(a) * 17.5 - 0.5), z = (int) Math.round(Math.sin(a) * 17.5 - 0.5);
            column(b, s, seed, x, 3, z, tall, i == 5 ? 6 : i == 6 ? 9 : 0);
            if (i % 3 != 1) {
                int lx = (int) Math.round(Math.cos(a) * 22.5), lz = (int) Math.round(Math.sin(a) * 22.5);
                lantern(b, s, seed, lx, 1, lz);
            }
        }
        // l'anneau, puis la coupole : ouverte au sommet, et creve d'un cote
        for (int x = -21; x <= 21; x++) for (int z = -21; z <= 21; z++) {
            double d = Math.hypot(x, z), side = Math.atan2(z, x);
            double gap = Math.abs(Math.IEEEremainder(side - Math.PI * 0.99, Math.PI * 2)) / 0.52 + 0.35 * Shape.noise(x / 3.0, z / 3.0, 8500 + seed);
            if (d > 15.4 && d < 20.4 && gap > 1) for (int y = 0; y < 2; y++) b.set(x, ring + y, z, y == 1 ? d > 19 || d < 16.4 ? s.edge : s.roof : (int) (side * 8 + 40) % 4 == 0 ? s.gem : stone(s, x, ring, z, seed));
            for (int y = 0; y <= 17; y++) {
                double e = Math.sqrt(d * d + y * y * 1.12);
                if (e < 16.2 || e >= 17.7 || d < 3.4) continue;
                double broken = Math.hypot((x + 14) / 9.0, Math.hypot(z / 8.0, (y - 5) / 8.0)) + 0.3 * Shape.noise(x / 3.0 + y * 0.4, z / 3.0, 8501 + seed);
                if (broken < 1) continue;
                boolean rib = Math.abs(Math.IEEEremainder(side, Math.PI / 6)) * d < 0.8;
                b.set(x, ring + 2 + y, z, rib ? s.edge : (y == 6 && !rib && (int) (side * 20 + 80) % 5 == 0) ? s.light : s.roof);
            }
        }
        // au milieu : une palourde geante ouverte et sa perle, sous le conduit
        for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) {
            double d = Math.hypot(x, z);
            if (d < 4.6) b.set(x, 3, z, s.edge);
            if (d < 3.4) b.set(x, 4, z, stone(s, x, 4, z, seed));
        }
        for (int x = -6; x <= 6; x++) for (int z = -7; z <= 7; z++) {
            double d = Math.hypot(x * 1.15, z), wave = 0.7 * Math.cos(Math.atan2(z, x) * 14);
            if (d > 6.6 + wave) continue;
            // la coquille du bas est creuse, celle du haut se dresse derriere
            b.set(x, 5 + (int) (d * d / 22), z, d > 5.6 + wave ? "calcite" : "smooth_quartz");
            int up = x + 7;
            if (up < 13) b.set(-6 - (int) (Math.max(0, 4 - d * d / 11)) + 3, 7 + up, z, d > 5.6 + wave ? "calcite" : "onepiecemod:mer_corail_rose");
        }
        for (int x = -2; x <= 2; x++) for (int y = -2; y <= 2; y++) for (int z = -2; z <= 2; z++) if (x * x + y * y + z * z <= 5) b.set(x + 1, y + 8, z, "pearlescent_froglight|y");
        conduit(b, 1, 14, 0);
        b.set(6, 3, 0, "@tresor");
        b.set(0, 3, 6, "@tresor");
        b.set(0, 3, -6, "@tresor");
        trident(b, s, 12, 3, 9, 13);
        trident(b, s, 12, 3, -9, 13);
        growth(b, r, 32, 100);
    }

    // ------------------------------------------------------------------ le sanctuaire a portiques

    /** Un portique : deux poteaux, deux poutres, celle du haut releve ses bouts. */
    private static void gate(Blueprint b, Stuff s, int seed, int x, int half, int tall, boolean broken) {
        for (int side = -1; side <= 1; side += 2) for (int y = 0; y < tall; y++) {
            if (broken && side > 0 && y > tall / 2) continue;
            for (int a = 0; a < 2; a++) for (int c = 0; c < 2; c++) b.set(x + a, y, side * half - (side < 0 ? 1 : 0) + c * side + (side < 0 ? 1 : 0), y < 2 ? s.stone : s.shaft);
        }
        for (int z = -half - 4; z <= half + 4; z++) {
            if (broken && z > 1) continue;
            int lift = Math.abs(z) > half + 2 ? 1 : 0;
            for (int a = 0; a < 2; a++) {
                b.set(x + a, tall + lift, z, s.shaft);
                b.set(x + a, tall + 1 + lift, z, s.roof);
                if (Math.abs(z) <= half + 1) b.set(x + a, tall - 4, z, s.shaft);
            }
        }
        if (!broken) for (int y = tall - 3; y < tall; y++) b.set(x, y, 0, s.gem);
    }

    private static void shrine(Blueprint b, Stuff s, Random r, int seed) {
        // l'allee, ses lanternes et ses quatre portiques
        for (int x = 8; x <= 36; x++) for (int z = -3; z <= 3; z++) if (Math.abs(z) < 3 || Shape.hash(x, z, 8600 + seed) < 0.7) b.set(x, 0, z, Math.abs(z) == 3 ? stone(s, x, 0, z, seed) : (x & 3) == 0 ? s.stone : s.floor);
        for (int x = 15; x <= 35; x += 5) for (int z = -5; z <= 5; z += 10) lantern(b, s, seed, x, 0, z);
        gate(b, s, seed, 34, 7, 15, false);
        gate(b, s, seed, 27, 6, 13, true);
        gate(b, s, seed, 21, 6, 12, false);
        // la terrasse, avec son muret
        for (int i = 0; i < 3; i++) block(b, s, seed, -30 + i, i, -20 + i, 13 - i, i, 20 - i);
        for (int x = -28; x <= 11; x++) for (int z = -18; z <= 18; z++) {
            boolean border = x == -28 || x == 11 || Math.abs(z) == 18;
            if (!border) b.set(x, 2, z, (x + z) % 5 == 0 ? s.stone : s.floor);
            else if (Math.abs(z) > 4 || x < 0) {
                b.set(x, 3, z, s.shaft);
                if ((x + z) % 6 == 0) b.set(x, 4, z, s.light);
            }
        }
        for (int i = 0; i < 3; i++) for (int z = -3; z <= 3; z++) b.set(13 - i, i, z, s.floor);
        // la pagode : trois etages qui retrecissent, des toits aux coins releves
        int cx = -10, y0 = 3;
        for (int t = 0; t < 3; t++) {
            int h = 9 - 2 * t, tall = t == 0 ? 8 : 5;
            for (int x = -h; x <= h; x++) for (int z = -h; z <= h; z++) for (int y = 0; y < tall; y++) {
                int far = Math.max(Math.abs(x), Math.abs(z)), other = Math.min(Math.abs(x), Math.abs(z));
                if (far != h) continue;
                boolean post = other == h || other % 4 == 0, door = t == 0 && x == h && Math.abs(z) < 3 && y < 6, window = !post && y > 1 && y < tall - 1;
                if (door || window && (t > 0 || Shape.hash(x + z, y, 8700 + seed) < 0.55)) continue;
                b.set(cx + x, y0 + y, z, post ? s.shaft : y == tall - 1 ? s.gem : stone(s, x, y, z, seed));
            }
            int roof = y0 + tall, wide = h + 4;
            for (int x = -wide; x <= wide; x++) for (int z = -wide; z <= wide; z++) {
                int far = Math.max(Math.abs(x), Math.abs(z)), other = Math.min(Math.abs(x), Math.abs(z)), up = (wide - far) / 2 + (other > wide - 3 && far > wide - 3 ? 1 + (other + far - 2 * wide + 5) / 3 : 0);
                if (up > 3 && t < 2) up = 3;
                boolean lost = t == 1 && Math.hypot(x + wide, z - wide) < 7 + 2 * Shape.noise(x / 2.0, z / 2.0, 8701 + seed);
                if (lost) continue;
                b.set(cx + x, roof + up, z, far == wide ? s.edge : s.roof);
                if (far < wide - 1) b.set(cx + x, roof + Math.max(0, up - 1), z, s.roof);
            }
            // un plancher troue au milieu : on nage d'un etage a l'autre
            if (t < 2) for (int x = -h + 1; x < h; x++) for (int z = -h + 1; z < h; z++) if (Math.max(Math.abs(x), Math.abs(z)) > 2) b.set(cx + x, roof, z, s.floor);
            for (int sx = -1; sx <= 1; sx += 2) for (int sz = -1; sz <= 1; sz += 2) if (t == 0) b.set(cx + sx * wide, roof - 1 + 1, sz * wide, s.light);
            y0 = roof + (t < 2 ? 1 : 3);
        }
        for (int i = 0; i < 6; i++) b.set(cx, y0 + i, 0, i == 2 || i == 4 ? s.light : s.gem);
        conduit(b, cx - 3, 7, 0);
        for (int z : new int[]{-5, 5}) {
            b.set(cx - 6, 3, z, "@tresor");
            lantern(b, s, seed, cx + 5, 3, z);
        }
        b.set(cx, 12, 5, "@tresor");
        // deux gardiens de pierre devant l'escalier
        for (int side = -1; side <= 1; side += 2) {
            int z = side * 8, x = 7;
            block(b, s, seed, x - 1, 3, z - 1, x + 2, 4, z + 1);
            for (int y = 5; y <= 8; y++) for (int a = -1; a <= 1; a++) for (int c = -1; c <= 1; c++) if (y < 8 || c == 0) b.set(x + a, y, z + c, s.stone);
            for (int c = -1; c <= 1; c++) for (int y = 7; y <= 9; y++) b.set(x + 2, y, z + c, y == 9 && c != 0 ? s.edge : y == 8 && c != 0 ? s.light : s.stone);
            b.set(x + 1, 9, z, s.edge);
        }
        growth(b, r, 36, 110);
    }

    private TempleDesigns() {}
}
