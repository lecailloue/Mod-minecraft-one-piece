package net.lecailloue.onepiece.ship;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Le plan du voilier (tools/voilier.py le tire de voilier_points.json) : ses parois, ses meubles et ses echelles, en blocs, dans le repere du
 * bateau. L'origine est sous la quille, X+ a tribord, Y+ en haut, Z- vers l'etrave. Aucune classe du jeu ici : tout se calcule et s'essaie a part.
 */
public final class ShipPlan {
    /** De la quille a la surface de l'eau. */
    public static final double DRAFT = 0.625;
    /** Ce qui est ouvert : la porte, la trappe, puis les cinq coffres. */
    public static final int DOOR = 1, HATCH = 2, CHEST = 4;
    /** Ce qu'on peut viser : rien d'utile, la barre, la porte, la trappe, les coffres, les couchettes. */
    public static final int HULL = 0, HELM = 1, GATE = 2, LID = 3, CHESTS = 4, BERTHS = 9, ZONES = 12;
    private static final double E = 1.0E-7;

    /** Une boite : x0 y0 z0 x1 y1 z1. */
    public static final double[][] SOLIDS, CHEST_ZONES, BERTH_ZONES, LADDERS;
    /** Les haubans : le pied (x y z), puis la tete. */
    public static final double[][] SHROUDS;
    /** Par couchette : la tete du dormeur (x y z), puis l'endroit ou il se releve. */
    public static final double[][] BERTHS_AT;
    /** Les points de la coque et des mats qui butent contre le decor. */
    public static final double[][] SKIN;
    /** Les neuf lanternes. */
    public static final double[][] LAMPS;
    /** Le contour de la coque a fleur d'eau : z, puis la demi-largeur. */
    public static final double[][] WATERLINE;
    public static final double[] GATE_BOX, LID_BOX, HELM_ZONE, PILOT, GANGWAY, NEST;
    /** La porte et la trappe une fois ouvertes, pour les viser. */
    private static final double[] GATE_OPEN, LID_OPEN;

    /** Les parois rangees par case d'un bloc de cote. */
    private static final int GX = 7, GZ = 13;
    private static final int[][] GRID = new int[2 * GX * 2 * GZ][], FIRST;

    static {
        List<double[]> solids = new ArrayList<>(), chests = new ArrayList<>(), berths = new ArrayList<>(), sleepers = new ArrayList<>(), ladders = new ArrayList<>(),
                shrouds = new ArrayList<>(), skin = new ArrayList<>(), water = new ArrayList<>(), lamps = new ArrayList<>();
        double[][] one = new double[8][];
        try (BufferedReader in = new BufferedReader(new InputStreamReader(ShipPlan.class.getResourceAsStream("/onepiece_voilier.txt"), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] w = line.split(" ");
                double[] v = new double[w.length - 1];
                for (int i = 0; i < v.length; i++) v[i] = Double.parseDouble(w[i + 1]);
                switch (w[0]) {
                    case "paroi" -> solids.add(v);
                    case "coffre" -> chests.add(v);
                    case "couchette" -> berths.add(v);
                    case "dormeur" -> sleepers.add(v);
                    case "echelle" -> ladders.add(v);
                    case "haubans" -> shrouds.add(v);
                    case "peau" -> skin.add(v);
                    case "flottaison" -> water.add(v);
                    case "lanterne" -> lamps.add(v);
                    case "porte" -> one[0] = v;
                    case "trappe" -> one[1] = v;
                    case "barre" -> one[2] = v;
                    case "pilote" -> one[3] = v;
                    case "coupee" -> one[4] = v;
                    case "nid" -> one[5] = v;
                    case "porte_ouverte" -> one[6] = v;
                    case "trappe_ouverte" -> one[7] = v;
                    default -> { }
                }
            }
        } catch (IOException | RuntimeException e) {
            throw new IllegalStateException("le plan du voilier est illisible", e);
        }
        SOLIDS = solids.toArray(new double[0][]);
        CHEST_ZONES = chests.toArray(new double[0][]);
        BERTH_ZONES = berths.toArray(new double[0][]);
        BERTHS_AT = sleepers.toArray(new double[0][]);
        LADDERS = ladders.toArray(new double[0][]);
        SHROUDS = shrouds.toArray(new double[0][]);
        SKIN = skin.toArray(new double[0][]);
        WATERLINE = water.toArray(new double[0][]);
        LAMPS = lamps.toArray(new double[0][]);
        GATE_BOX = one[0];
        LID_BOX = one[1];
        HELM_ZONE = one[2];
        PILOT = one[3];
        GANGWAY = one[4];
        NEST = one[5];
        GATE_OPEN = one[6];
        LID_OPEN = one[7];
        FIRST = new int[SOLIDS.length][];
        for (int i = 0; i < SOLIDS.length; i++) FIRST[i] = new int[]{(int) Math.floor(SOLIDS[i][0]) + GX, (int) Math.floor(SOLIDS[i][2]) + GZ};
        int[] none = new int[0];
        for (int cx = 0; cx < 2 * GX; cx++) {
            for (int cz = 0; cz < 2 * GZ; cz++) {
                int[] found = new int[SOLIDS.length];
                int n = 0;
                double x = cx - GX, z = cz - GZ;
                for (int i = 0; i < SOLIDS.length; i++) {
                    double[] s = SOLIDS[i];
                    if (s[0] < x + 1 && s[3] > x && s[2] < z + 1 && s[5] > z) found[n++] = i;
                }
                GRID[cx * 2 * GZ + cz] = n == 0 ? none : Arrays.copyOf(found, n);
            }
        }
    }

    /** Ce qui reste d'un deplacement une fois les parois rencontrees. */
    public static final class Step {
        public double x, y, z;
        /** Une paroi a arrete le deplacement en travers, ou en long ; il repose sur un plancher ; il se cogne la tete. */
        public boolean stopX, stopZ, floor, roof;
        private final double[] box = new double[6], start = new double[6], tops = new double[24];
        private final List<double[]> near = new ArrayList<>();
    }

    /** Les parois qui touchent cette region. */
    private static void gather(double x0, double y0, double z0, double x1, double y1, double z1, int open, List<double[]> out) {
        out.clear();
        int cx0 = Math.max(0, (int) Math.floor(x0) + GX), cx1 = Math.min(2 * GX - 1, (int) Math.floor(x1) + GX);
        int cz0 = Math.max(0, (int) Math.floor(z0) + GZ), cz1 = Math.min(2 * GZ - 1, (int) Math.floor(z1) + GZ);
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                for (int i : GRID[cx * 2 * GZ + cz]) {
                    double[] s = SOLIDS[i];
                    // une paroi a cheval sur plusieurs cases ne compte qu'une fois, dans la premiere
                    if (cx != Math.max(cx0, FIRST[i][0]) || cz != Math.max(cz0, FIRST[i][1])) continue;
                    if (touches(s, x0, y0, z0, x1, y1, z1)) out.add(s);
                }
            }
        }
        if ((open & DOOR) == 0 && touches(GATE_BOX, x0, y0, z0, x1, y1, z1)) out.add(GATE_BOX);
        if ((open & HATCH) == 0 && touches(LID_BOX, x0, y0, z0, x1, y1, z1)) out.add(LID_BOX);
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
    public static void move(double x, double y, double z, double half, double tall, double mx, double my, double mz, double up, boolean grounded, int open, Step out) {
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
                double top = s[4] - (out.start[1] + base);
                if (top > E && top <= up + E && n < out.tops.length) out.tops[n++] = top;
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
    public static boolean floor(double x, double y, double z, double half, double depth, int open, Step tool) {
        gather(x - half, y - depth - 1.0E-5, z - half, x + half, y, z + half, open, tool.near);
        return !tool.near.isEmpty();
    }

    /** Quelqu'un qui est a cet endroit est-il a bord ? */
    public static boolean aboard(double x, double y, double z) { return Math.abs(x) < 3.9 && y > 0.3 && y < 17.5 && z > -12.2 && z < 9.2; }

    /** Sous un toit : dans la cale ou dans la cabine. */
    public static boolean sheltered(double x, double y, double z) { return Math.abs(x) < 3 && y > 0 && (y < 3.1 && z > -8 && z < 8.6 || y < 4.7 && z > 2.5 && z < 8.6); }

    /** La lumiere que les lanternes donnent a cet endroit, de 0 a 14. */
    public static int lamp(double x, double y, double z) {
        double best = 0;
        for (double[] l : LAMPS) best = Math.max(best, 15 - 1.25 * Math.sqrt((l[0] - x) * (l[0] - x) + (l[1] - y) * (l[1] - y) + (l[2] - z) * (l[2] - z)));
        return (int) Math.min(14, best);
    }

    /** L'echelle a portee de main : 0 et plus pour une echelle droite, 10 et plus pour des haubans, -1 si aucune. */
    public static int ladder(double x, double y, double z) {
        for (int i = 0; i < LADDERS.length; i++) {
            double[] l = LADDERS[i];
            // de part et d'autre d'une echelle, on se tient au plus a deux tiers de bloc
            if (x < l[0] - 0.62 || x > l[3] + 0.62 || z < l[2] - 0.5 || z > l[5] + 0.5 || y < l[1] - 0.9 || y > l[4]) continue;
            // debout sur le pont, a cote de la trappe ou de la coupee, on passe sans s'y accrocher
            if (y > 3.2 && (i == 0 ? Math.abs(x) > 0.6 || z > -1.7 : x < 2.95)) continue;
            return i;
        }
        for (int i = 0; i < SHROUDS.length; i++) {
            double[] s = SHROUDS[i];
            double t = (y - s[1]) / (s[4] - s[1]);
            if (t < -0.12 || t > 1) continue;
            double ax = s[0] + (s[3] - s[0]) * t, az = s[2] + (s[5] - s[2]) * t;
            if (Math.abs(x - ax) < 0.75 && Math.abs(z - az) < 0.7) return 10 + i;
        }
        return -1;
    }

    /** Ou passe ce hauban a cette hauteur (x, z). */
    public static double[] shroud(int i, double y) {
        double[] s = SHROUDS[i];
        double t = Math.max(0, Math.min(1, (y - s[1]) / (s[4] - s[1])));
        return new double[]{s[0] + (s[3] - s[0]) * t, s[2] + (s[5] - s[2]) * t};
    }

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

    /** Ce que le regard rencontre a bord : la distance, et la zone (HULL pour une simple paroi) ; "null" si rien. */
    public record Sight(double distance, int zone) {}

    public static Sight look(double x, double y, double z, double dx, double dy, double dz, double reach, int open) {
        double best = reach;
        int zone = -1;
        for (double[] s : SOLIDS) {
            double t = enter(s, x, y, z, dx, dy, dz);
            if (t < best) {
                best = t;
                zone = HULL;
            }
        }
        // un meuble depasse un peu de ses propres parois : c'est lui qu'on vise
        for (int i = HELM; i < ZONES; i++) {
            double[] s = switch (i) {
                case HELM -> HELM_ZONE;
                case GATE -> (open & DOOR) == 0 ? GATE_BOX : GATE_OPEN;
                case LID -> (open & HATCH) == 0 ? LID_BOX : LID_OPEN;
                default -> i < BERTHS ? CHEST_ZONES[i - CHESTS] : BERTH_ZONES[i - BERTHS];
            };
            double t = enter(s, x, y, z, dx, dy, dz);
            if (t < best + (zone == HULL ? 0.12 : 0) && t < reach) {
                best = t;
                zone = i;
            }
        }
        return zone < 0 ? null : new Sight(best, zone);
    }

    private ShipPlan() {}
}
