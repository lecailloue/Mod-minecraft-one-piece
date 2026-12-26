package net.lecailloue.onepiece.ship;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Le plan d'un bateau ou l'on marche (tools/bateaux.py le tire du fichier de points du createur) : ses parois, ses portes, ses meubles et ses echelles,
 * en blocs, dans le repere du bateau. L'origine est sous la quille, X+ a tribord, Y+ en haut, Z- vers l'etrave. Aucune classe du jeu ici : tout se
 * calcule et s'essaie a part.
 */
public final class ShipPlan {
    /** Ce qu'on peut viser ou demander : une simple paroi, une barre, une porte, un coffre, une couchette, un engin ; puis monter a bord, cogner la coque, et claquer des pinces. */
    public static final int HULL = 0, HELM = 100, DOOR = 200, CHEST = 1000, BERTH = 2000, GEAR = 3000, BOARD = 8000, STRIKE = 9000, SNAP = 9001;
    private static final double E = 1.0E-7;
    private static final Map<String, ShipPlan> PLANS = new ConcurrentHashMap<>();

    public static ShipPlan of(String name) { return PLANS.computeIfAbsent(name, ShipPlan::new); }

    public final String name;
    /** De la quille a la surface de l'eau ; la hauteur du pont principal. */
    public final double draft, deck;
    /** Blocs par tick toutes voiles dehors et a reculons ; degres par tick a l'arret, et ce que la vitesse y ajoute ; la vivacite du depart. */
    public final double cruise, astern, pivot, swing, surge;
    /** Le sillage : le cote de ses pixels (en quarts de bloc), puis, dans cette unite, la poupe, sa demi-largeur, celle du bouillon, et l'epaule de l'etrave. */
    public final double[] wake;
    /** De combien reculer pour voir tout le bateau ; et si la barre se tient mieux en le voyant de derriere. */
    public final double far;
    public final boolean behind;
    /** Du milieu a l'etrave et a la poupe ; du milieu au bout le plus loin ; la demi-largeur ; la hauteur. */
    public final double fore, aft, reach, beam, top;
    /** Les endroits de la quille ou l'on cherche l'eau (x, z). */
    public final double[][] floats;

    /** Des boites : x0 y0 z0 x1 y1 z1. */
    public final double[][] solids, chests, berths;
    /** Les portes et les trappes, fermees puis ouvertes, et le nom de leur animation. */
    public final double[][] doors, ajar;
    public final String[] doorNames;
    /** Par couchette : la tete du dormeur, ses pieds, puis l'endroit ou il se releve (x y z chacun). */
    public final double[][] sleepers;
    /**
     * Les echelles droites : leur boite, l'axe qui leur fait face (0 : x, 2 : z), de quel cote on y monte (1 ou -1), la hauteur du plancher en haut, et
     * parfois l'endroit exact ou monter, quand une rambarde barre une partie du haut (-1000 sinon), puis l'etat du bateau qui la fait disparaitre (31 : aucun),
     * et enfin la place (x, z) de celui qui arrive en haut par un trou du plancher.
     */
    public final double[][] ladders;
    /** Celles qui trempent dans la mer : un nageur les attrape de plus loin. A bord, on passe a cote d'une echelle sans s'y accrocher. */
    public final boolean[] sea;
    /** Les haubans : le pied, la tete, la largeur, puis la place du nid de pie. */
    public final double[][] shrouds;
    /** Les barres : la boite a cliquer, puis la place de celui qui barre ; l'os de chaque roue. */
    public final double[][] helms;
    public final String[] wheels;
    /** Ou arrive celui qui monte a bord. */
    public final double[][] gangways;
    /** Les engins a cliquer (la grue, le four...) et leur nom : voir ShipGear. */
    public final double[][] gears;
    public final String[] gearNames;
    /** Ce qui se deplie : des parois qui n'existent que si cet etat du bateau (un bit de "open") est eteint (0) ou allume (1). */
    public final double[][] flaps;
    /** Ce qui depasse de la coque, et ou l'on est pourtant a bord. */
    public final double[][] wings;
    /** Les points de la coque et des mats qui butent contre le decor. */
    public final double[][] skin;
    /** La bouche de chaque canon, puis la direction ou il tire. */
    public final double[][] muzzles;
    /** Les lanternes. */
    public final double[][] lamps;
    /** Le contour de la coque a fleur d'eau : z, puis la demi-largeur. */
    public final double[][] waterline;

    /** Les parois rangees par case d'un bloc de cote. */
    private final int gx, gz;
    private final int[][] grid, first;
    /** La demi-largeur de ce qui est plein, par bloc de hauteur et par quart de bloc de longueur ; et la plus grande depuis la quille. */
    private final double[][] wide, span;

    private ShipPlan(String name) {
        this.name = name;
        Map<String, List<double[]>> read = new HashMap<>();
        Map<String, List<String>> words = new HashMap<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(ShipPlan.class.getResourceAsStream("/onepiece_" + name + ".txt"), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] w = line.split(" ");
                // une ligne finit parfois par un nom
                boolean named = w.length > 1 && Character.isLetter(w[w.length - 1].charAt(0));
                double[] v = new double[w.length - (named ? 2 : 1)];
                for (int i = 0; i < v.length; i++) v[i] = Double.parseDouble(w[i + 1]);
                read.computeIfAbsent(w[0], k -> new ArrayList<>()).add(v);
                words.computeIfAbsent(w[0], k -> new ArrayList<>()).add(named ? w[w.length - 1] : "");
            }
        } catch (IOException | RuntimeException e) {
            throw new IllegalStateException("le plan du bateau " + name + " est illisible", e);
        }
        draft = one(read, "eau")[0];
        deck = one(read, "pont")[0];
        double[] pace = one(read, "allure"), view = one(read, "vue"), half = one(read, "demi");
        cruise = pace[0];
        astern = pace[1];
        pivot = pace[2];
        swing = pace[3];
        surge = pace[4];
        wake = one(read, "sillage");
        far = view[0];
        behind = view[1] > 0;
        fore = half[0];
        aft = half[1];
        reach = Math.max(fore, aft);
        solids = all(read, "paroi");
        chests = all(read, "coffre");
        berths = all(read, "couchette");
        sleepers = all(read, "dormeur");
        ladders = all(read, "echelle");
        shrouds = all(read, "haubans");
        helms = all(read, "barre");
        gangways = all(read, "coupee");
        gears = all(read, "engin");
        gearNames = words.getOrDefault("engin", List.of()).toArray(new String[0]);
        flaps = all(read, "volet");
        wings = all(read, "annexe");
        skin = all(read, "peau");
        lamps = all(read, "lanterne");
        muzzles = all(read, "bouche");
        waterline = all(read, "flottaison");
        wheels = words.get("barre").toArray(new String[0]);
        doorNames = words.getOrDefault("porte", List.of()).toArray(new String[0]);
        double[][] both = all(read, "porte");
        doors = new double[both.length][];
        ajar = new double[both.length][];
        for (int i = 0; i < both.length; i++) {
            doors[i] = Arrays.copyOfRange(both[i], 0, 6);
            ajar[i] = Arrays.copyOfRange(both[i], 6, 12);
        }

        double bx = 0, bz = 0, high = 0;
        for (double[] s : solids) {
            bx = Math.max(bx, Math.max(-s[0], s[3]));
            bz = Math.max(bz, Math.max(-s[2], s[5]));
            high = Math.max(high, s[4]);
        }
        top = high;
        beam = bx;
        double z0 = waterline[0][0], z1 = waterline[waterline.length - 1][0];
        floats = new double[9][];
        for (int i = 0; i < 5; i++) floats[i] = new double[]{0, z0 + (z1 - z0) * (0.06 + 0.22 * i)};
        for (int i = 0; i < 4; i++) floats[5 + i] = new double[]{(i % 2 * 2 - 1) * waterline[waterline.length / 2][1] * 0.85, z0 + (z1 - z0) * (i < 2 ? 0.32 : 0.74)};
        gx = (int) Math.ceil(bx) + 1;
        gz = (int) Math.ceil(bz) + 1;
        grid = new int[2 * gx * 2 * gz][];
        first = new int[solids.length][];
        for (int i = 0; i < solids.length; i++) first[i] = new int[]{(int) Math.floor(solids[i][0]) + gx, (int) Math.floor(solids[i][2]) + gz};
        List<List<Integer>> cells = new ArrayList<>();
        for (int i = 0; i < grid.length; i++) cells.add(null);
        int rows = (int) Math.ceil(high) + 1;
        wide = new double[rows][8 * gz];
        for (int i = 0; i < solids.length; i++) {
            double[] s = solids[i];
            for (int cz = first[i][1]; cz < 2 * gz && cz - gz < s[5]; cz++) {
                for (int cx = first[i][0]; cx < 2 * gx && cx - gx < s[3]; cx++) {
                    int c = cx * 2 * gz + cz;
                    if (cells.get(c) == null) cells.set(c, new ArrayList<>());
                    cells.get(c).add(i);
                }
            }
            for (int y = Math.max(0, (int) Math.floor(s[1])); y < rows && y < s[4]; y++) {
                for (int z = (int) Math.floor((s[2] + gz) * 4 + 0.01); z < 8 * gz && z / 4.0 - gz < s[5] - 0.01; z++) wide[y][z] = Math.max(wide[y][z], Math.max(-s[0], s[3]));
            }
        }
        int[] none = new int[0];
        for (int i = 0; i < grid.length; i++) grid[i] = cells.get(i) == null ? none : cells.get(i).stream().mapToInt(Integer::intValue).toArray();
        span = new double[rows][8 * gz];
        for (int y = 0; y < rows; y++) for (int z = 0; z < 8 * gz; z++) span[y][z] = Math.max(wide[y][z], y > 0 ? span[y - 1][z] : 0);
        sea = new boolean[ladders.length];
        for (int i = 0; i < sea.length; i++) {
            double[] l = ladders[i];
            double front = (l[7] > 0 ? l[(int) l[6] + 3] : l[(int) l[6]]) + 0.34 * l[7], middle = (l[2 - (int) l[6]] + l[5 - (int) l[6]]) / 2;
            sea[i] = l[6] == 0 && !aboard(front, l[1] + 0.5, middle);
        }
    }

    private static double[] one(Map<String, List<double[]>> read, String key) { return read.get(key).get(0); }

    private static double[][] all(Map<String, List<double[]>> read, String key) { return read.getOrDefault(key, List.of()).toArray(new double[0][]); }

    // ------------------------------------------------------------------ marcher

    /** Ce qui reste d'un deplacement une fois les parois rencontrees. */
    public static final class Step {
        public double x, y, z;
        /** Une paroi a arrete le deplacement en travers, ou en long ; il repose sur un plancher ; il se cogne la tete. */
        public boolean stopX, stopZ, floor, roof;
        private final double[] box = new double[6], start = new double[6], tops = new double[24];
        private final List<double[]> near = new ArrayList<>();
    }

    /** Les parois et les portes fermees qui touchent cette region ("open" : un bit par porte ouverte). */
    private void gather(double x0, double y0, double z0, double x1, double y1, double z1, int open, List<double[]> out) {
        out.clear();
        int cx0 = Math.max(0, (int) Math.floor(x0) + gx), cx1 = Math.min(2 * gx - 1, (int) Math.floor(x1) + gx);
        int cz0 = Math.max(0, (int) Math.floor(z0) + gz), cz1 = Math.min(2 * gz - 1, (int) Math.floor(z1) + gz);
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                for (int i : grid[cx * 2 * gz + cz]) {
                    // une paroi a cheval sur plusieurs cases ne compte qu'une fois, dans la premiere
                    if (cx != Math.max(cx0, first[i][0]) || cz != Math.max(cz0, first[i][1])) continue;
                    if (touches(solids[i], x0, y0, z0, x1, y1, z1)) out.add(solids[i]);
                }
            }
        }
        for (int i = 0; i < doors.length; i++) if ((open >> i & 1) == 0 && touches(doors[i], x0, y0, z0, x1, y1, z1)) out.add(doors[i]);
        for (double[] f : flaps) if ((open >> (int) f[6] & 1) == (int) f[7] && touches(f, x0, y0, z0, x1, y1, z1)) out.add(f);
    }

    private static boolean touches(double[] s, double x0, double y0, double z0, double x1, double y1, double z1) {
        return s[0] < x1 && s[3] > x0 && s[1] < y1 && s[4] > y0 && s[2] < z1 && s[5] > z0;
    }

    private static boolean overlaps(double[] s, double[] b, double up, double margin) {
        return s[0] < b[3] - margin && s[3] > b[0] + margin && s[1] < b[4] + up - margin && s[4] > b[1] + up + margin && s[2] < b[5] - margin && s[5] > b[2] + margin;
    }

    /** Jusqu'ou la boite peut avancer sur cet axe (0 : x, 1 : y, 2 : z). */
    private static double limit(double[] b, int axis, double way, List<double[]> near) {
        int p = axis == 0 ? 1 : 0, q = axis == 2 ? 1 : 2;
        for (int i = 0; i < near.size() && way != 0; i++) {
            double[] s = near.get(i);
            if (s[p] >= b[p + 3] - E || s[p + 3] <= b[p] + E || s[q] >= b[q + 3] - E || s[q + 3] <= b[q] + E) continue;
            if (way > 0 && b[axis + 3] <= s[axis] + E) way = Math.min(way, Math.max(0, s[axis] - b[axis + 3]));
            else if (way < 0 && b[axis] >= s[axis + 3] - E) way = Math.max(way, Math.min(0, s[axis + 3] - b[axis]));
        }
        return Math.abs(way) < E ? 0 : way;
    }

    private static void shift(double[] b, int axis, double by) {
        b[axis] += by;
        b[axis + 3] += by;
    }

    /** Avance la boite : d'abord en hauteur, puis sur l'axe le plus rapide, comme le jeu. */
    private static void sweep(double[] b, double mx, double my, double mz, List<double[]> near, Step out) {
        out.y = limit(b, 1, my, near);
        shift(b, 1, out.y);
        if (Math.abs(mx) < Math.abs(mz)) {
            out.z = limit(b, 2, mz, near);
            shift(b, 2, out.z);
            out.x = limit(b, 0, mx, near);
            shift(b, 0, out.x);
        } else {
            out.x = limit(b, 0, mx, near);
            shift(b, 0, out.x);
            out.z = limit(b, 2, mz, near);
            shift(b, 2, out.z);
        }
    }

    /**
     * Deplace a bord quelqu'un dont les pieds sont en (x, y, z). Il monte les marches comme sur des blocs ; s'il a les pieds pris dans un plancher
     * (il vient d'arriver, le bateau aussi), il est remis dessus.
     */
    public void move(double x, double y, double z, double half, double tall, double mx, double my, double mz, double up, boolean grounded, int open, Step out) {
        double[] b = out.box;
        List<double[]> near = out.near;
        out.x = mx;
        out.y = my;
        out.z = mz;
        out.stopX = out.stopZ = out.floor = out.roof = false;
        double reach = Math.max(up, 0.66);
        gather(x - half + Math.min(0, mx) - 0.01, y + Math.min(0, my) - 0.01, z - half + Math.min(0, mz) - 0.01,
                x + half + Math.max(0, mx) + 0.01, y + tall + Math.max(0, my) + reach + 0.01, z + half + Math.max(0, mz) + 0.01, open, near);
        if (near.isEmpty()) return;
        b[0] = x - half;
        b[1] = y;
        b[2] = z - half;
        b[3] = x + half;
        b[4] = y + tall;
        b[5] = z + half;
        double lift = free(b, near);
        if (lift > 0) {
            shift(b, 1, lift);
            my = Math.max(0, my - lift);
        }
        System.arraycopy(b, 0, out.start, 0, 6);
        sweep(b, mx, my, mz, near, out);
        boolean landed = my < 0 && out.y != my || lift > 0;
        if (up > 0 && (landed || grounded) && (out.x != mx || out.z != mz)) {
            double x1 = out.x, y1 = out.y, z1 = out.z, done = x1 * x1 + z1 * z1, base = landed ? y1 : 0;
            // les hauteurs de marche possibles, de la plus basse a la plus haute
            int n = 0;
            for (double[] s : near) {
                double height = s[4] - (out.start[1] + base);
                if (height > E && height <= up + E && n < out.tops.length) out.tops[n++] = height;
            }
            Arrays.sort(out.tops, 0, n);
            boolean climbed = false;
            for (int i = 0; i < n && !climbed; i++) {
                if (i > 0 && out.tops[i] - out.tops[i - 1] < E) continue;
                System.arraycopy(out.start, 0, b, 0, 6);
                shift(b, 1, base);
                sweep(b, mx, out.tops[i], mz, near, out);
                if (out.x * out.x + out.z * out.z > done + E) {
                    out.y += base;
                    climbed = true;
                }
            }
            if (climbed) landed = true;
            else {
                out.x = x1;
                out.y = y1;
                out.z = z1;
                if (done < 0.05 * (mx * mx + mz * mz) && mx * mx + mz * mz > 1.0E-4) aside(mx, mz, base, near, out);
            }
        }
        out.floor = landed;
        out.roof = my > 0 && !landed && out.y != my;
        out.y += lift;
        out.stopX = Math.abs(out.x - mx) > 1.0E-6;
        out.stopZ = Math.abs(out.z - mz) > 1.0E-6;
        if (!out.stopX) out.x = mx;
        if (!out.stopZ) out.z = mz;
    }

    /** Un coin de meuble ou de poteau depasse d'un rien devant lui et l'arrete net : il s'ecarte juste ce qu'il faut, et passe. */
    private static void aside(double mx, double mz, double base, List<double[]> near, Step out) {
        double[] b = out.box;
        int axis = Math.abs(mx) > Math.abs(mz) ? 0 : 2, across = 2 - axis;
        double way = axis == 0 ? mx : mz;
        double best = 0.21, x1 = out.x, y1 = out.y, z1 = out.z;
        for (double[] s : near) {
            for (int side = -1; side <= 1; side += 2) {
                double by = side > 0 ? s[across + 3] - out.start[across] : s[across] - out.start[across + 3];
                if (by * side < E || Math.abs(by) >= best) continue;
                System.arraycopy(out.start, 0, b, 0, 6);
                shift(b, 1, base);
                if (Math.abs(limit(b, across, by, near) - by) > E) continue;
                shift(b, across, by);
                double gone = limit(b, axis, way, near);
                if (Math.abs(gone) < Math.abs(way) * 0.5) continue;
                best = Math.abs(by);
                x1 = axis == 0 ? gone : by;
                z1 = axis == 0 ? by : gone;
            }
        }
        out.x = x1;
        out.y = y1;
        out.z = z1;
    }

    /** De combien le relever pour que ses pieds sortent du plancher ; 0 s'il est libre, ou pris trop profond. */
    private static double free(double[] b, List<double[]> near) {
        double lift = 0;
        for (int round = 0; round < 4; round++) {
            double more = lift;
            for (double[] s : near) if (overlaps(s, b, lift, 1.0E-4)) more = Math.max(more, s[4] - b[1]);
            if (more == lift) return lift;
            if (more > 0.65) return 0;
            lift = more;
        }
        return 0;
    }

    /** Y a-t-il un plancher sous ces pieds, a cette profondeur au plus ? */
    public boolean floor(double x, double y, double z, double half, double depth, int open, Step tool) {
        gather(x - half, y - depth - 1.0E-5, z - half, x + half, y, z + half, open, tool.near);
        return !tool.near.isEmpty();
    }

    // ------------------------------------------------------------------ dedans, dehors, dessous

    private static double at(double[][] map, double y, double z, int gz) {
        int r = (int) Math.floor(y), c = (int) Math.floor((z + gz) * 4);
        return c < 0 || c >= 8 * gz ? 0 : map[Math.max(0, Math.min(map.length - 1, r))][c];
    }

    /** Quelqu'un qui est a cet endroit est-il a bord ? Celui qui nage contre la coque n'y est pas. */
    public boolean aboard(double x, double y, double z) {
        if (y < 0.3 || y > top + 4) return false;
        double w = at(span, y, z, gz);
        return w > 0 && Math.abs(x) < w + (y > deck - 0.6 ? 0.65 : -0.05) || wing(x, y, z, 0.4);
    }

    private boolean wing(double x, double y, double z, double margin) {
        for (double[] w : wings) if (x > w[0] - margin && x < w[3] + margin && z > w[2] - margin && z < w[5] + margin && y > w[1] - 0.2 && y < w[4]) return true;
        return false;
    }

    /** La meme chose, plus large d'un bon pas : celui qui etait deja a bord y reste, meme si son ordinateur ou le serveur a un peu de retard. */
    public boolean around(double x, double y, double z) {
        if (y < 0.3 || y > top + 4) return false;
        for (double d = -1.5; d <= 1.5; d += 0.5) {
            double w = at(span, Math.max(y, deck), z + d, gz);
            if (w > 0 && Math.abs(x) < w + 1.2) return true;
        }
        return wing(x, y, z, 1.2);
    }

    /** L'interieur du bateau sous le niveau de la mer : il n'y a pas d'eau. */
    public boolean dry(double x, double y, double z) {
        if (draft < 1 || y < 0.2 || y > draft + 1) return false;
        double w = at(wide, Math.max(y, 1), z, gz);
        return w > 0 && Math.abs(x) < w - 0.05;
    }

    /** A l'interieur de la coque ou d'une cabine : on y voit les pieces. */
    public boolean inside(double x, double y, double z) {
        if (!aboard(x, y, z)) return false;
        if (y < deck && Math.abs(x) < at(wide, y, z, gz) - 0.05) return true;
        // une poutre ou une corde au-dessus de la tete ne font pas un toit
        return sheltered(x, y, z) && sheltered(x + 0.7, y, z) && sheltered(x - 0.7, y, z) && sheltered(x, y, z + 0.7) && sheltered(x, y, z - 0.7);
    }

    /** Sous un toit : quelque chose de plein passe au-dessus, a moins de cinq blocs. */
    public boolean sheltered(double x, double y, double z) {
        int cx = (int) Math.floor(x) + gx, cz = (int) Math.floor(z) + gz;
        if (cx < 0 || cz < 0 || cx >= 2 * gx || cz >= 2 * gz) return false;
        for (int i : grid[cx * 2 * gz + cz]) {
            double[] s = solids[i];
            if (s[1] >= y - 0.01 && s[1] < y + 5 && x >= s[0] && x <= s[3] && z >= s[2] && z <= s[5]) return true;
        }
        return false;
    }

    /** La lumiere que les lanternes donnent a cet endroit, de 0 a 14. */
    public int lamp(double x, double y, double z) {
        double best = 144;
        for (double[] l : lamps) best = Math.min(best, (l[0] - x) * (l[0] - x) + (l[1] - y) * (l[1] - y) + (l[2] - z) * (l[2] - z));
        return (int) Math.max(0, Math.min(14, 15 - 1.25 * Math.sqrt(best)));
    }

    // ------------------------------------------------------------------ les echelles

    /** L'echelle a portee de main : 0 et plus pour une echelle droite, 100 et plus pour des haubans, -1 si aucune. */
    public int ladder(double x, double y, double z, int open) {
        for (int i = 0; i < ladders.length; i++) {
            double[] l = ladders[i];
            if (y < l[1] - 0.9 || y > l[4] || l.length > 10 && (open >> (int) l[10] & 1) != 0) continue;
            int face = (int) l[6], other = 2 - face;
            double off = ((face == 0 ? x : z) - (l[face] + l[face + 3]) / 2) * l[7], across = other == 0 ? x : z, margin = sea[i] ? 0.5 : -0.05;
            if (off < -0.3 || off > (sea[i] ? 0.85 : 0.5) || across < l[other] - margin || across > l[other + 3] + margin) continue;
            // au ras du plancher d'en haut, on passe a cote sans s'y accrocher
            if (y > l[8] - 0.05 && off < 0.12) continue;
            return i;
        }
        for (int i = 0; i < shrouds.length; i++) {
            double[] s = shrouds[i];
            if (y < s[1] - 1.05 || y > s[4]) continue;
            double t = (y - s[1]) / (s[4] - s[1]), ax = s[0] + (s[3] - s[0]) * t, az = s[2] + (s[5] - s[2]) * t;
            if (Math.abs(x - ax) < 0.75 && Math.abs(z - az) < s[6] / 2 + 0.3) return 100 + i;
        }
        return -1;
    }

    /** Ou passe le milieu de ce hauban a cette hauteur (x, z). */
    public double[] shroud(int i, double y) {
        double[] s = shrouds[i];
        double t = Math.max(0, Math.min(1, (y - s[1]) / (s[4] - s[1])));
        return new double[]{s[0] + (s[3] - s[0]) * t, s[2] + (s[5] - s[2]) * t};
    }

    /** A cette hauteur, celui qui grimpe ces haubans se glisse dans le nid de pie. */
    public double crest(int i) { return Math.min(shrouds[i][4] - 0.3, shrouds[i][8] - 2.2); }

    /** Le nid de pie ou se tient celui-ci : le numero de ses haubans, du cote ou il est, ou 1000 et le numero de son echelle ; -1 s'il n'est dans aucun. */
    public int nest(double x, double y, double z) {
        for (int i = 0; i < ladders.length; i++) {
            double[] l = ladders[i];
            if (l.length > 12 && y > l[8] - 0.1 && y < l[8] + 0.4 && Math.abs(x) < 2.3 && Math.abs(z - l[12]) < 2.3) return 1000 + i;
        }
        int best = -1;
        for (int i = 0; i < shrouds.length; i++) {
            double[] s = shrouds[i];
            if (y < s[8] - 0.1 || y > s[8] + 0.4 || Math.abs(x - s[7] * Math.signum(s[0])) > 1.9 || Math.abs(z - s[9]) > 1.9) continue;
            if (best < 0 || Math.signum(s[0]) == (x >= 0 ? 1 : -1)) best = i;
        }
        return best;
    }

    // ------------------------------------------------------------------ viser

    /** Ou le regard entre dans cette boite, ou l'infini. */
    private static double enter(double[] s, double x, double y, double z, double dx, double dy, double dz) {
        double in = 0, out = Double.POSITIVE_INFINITY;
        for (int a = 0; a < 3; a++) {
            double o = a == 0 ? x : a == 1 ? y : z, d = a == 0 ? dx : a == 1 ? dy : dz;
            if (Math.abs(d) < 1.0E-9) {
                if (o < s[a] || o > s[a + 3]) return Double.POSITIVE_INFINITY;
                continue;
            }
            double t0 = (s[a] - o) / d, t1 = (s[a + 3] - o) / d;
            in = Math.max(in, Math.min(t0, t1));
            out = Math.min(out, Math.max(t0, t1));
        }
        return in <= out ? in : Double.POSITIVE_INFINITY;
    }

    /** Ce que le regard rencontre a bord : la distance, et la zone (HULL pour une simple paroi). */
    public record Sight(double distance, int zone) {}

    /** "null" si le regard ne rencontre rien d'ici "reach" blocs. */
    public Sight look(double x, double y, double z, double dx, double dy, double dz, double reach, int open) {
        double best = reach;
        int zone = -1;
        for (double[] s : solids) {
            // rien a chercher dans ce qui est trop loin
            if (s[0] > x + reach || s[3] < x - reach || s[2] > z + reach || s[5] < z - reach || s[1] > y + reach || s[4] < y - reach) continue;
            double t = enter(s, x, y, z, dx, dy, dz);
            if (t < best) {
                best = t;
                zone = HULL;
            }
        }
        for (double[] f : flaps) {
            double t = (open >> (int) f[6] & 1) == (int) f[7] ? enter(f, x, y, z, dx, dy, dz) : reach;
            if (t < best) {
                best = t;
                zone = HULL;
            }
        }
        // une porte grande ouverte passe en dernier : elle ne cache pas le coffre qui est derriere son battant
        for (int kind = 0; kind < 6; kind++) {
            if (kind == 5 && zone > HULL) break;
            double[][] list = kind == 0 ? helms : kind == 1 ? doors : kind == 2 ? chests : kind == 3 ? berths : kind == 4 ? gears : ajar;
            for (int i = 0; i < list.length; i++) {
                if (kind == 1 && (open >> i & 1) != 0 || kind == 5 && (open >> i & 1) == 0) continue;
                double t = enter(list[i], x, y, z, dx, dy, dz);
                // un meuble depasse un peu de ses propres parois : c'est lui qu'on vise
                if (t < best + (zone == HULL ? 0.12 : 0) && t < reach) {
                    best = t;
                    zone = (kind == 0 ? HELM : kind == 2 ? CHEST : kind == 3 ? BERTH : kind == 4 ? GEAR : DOOR) + i;
                }
            }
        }
        return zone < 0 ? null : new Sight(best, zone);
    }
}
