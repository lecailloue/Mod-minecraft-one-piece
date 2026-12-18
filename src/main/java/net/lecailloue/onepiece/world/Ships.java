package net.lecailloue.onepiece.world;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Les quinze epaves differentes : coque, ponts, mats, voiles, cabines, canons, cargaison, et la facon dont elles ont coule. */
public final class Ships {
    public enum Damage { NONE, HOLES, SPLIT, CAPSIZED, BURNED }

    /**
     * length : longueur ; half : demi-largeur ; depth : hauteur de la coque ; sheer : releve des extremites ; p : finesse de
     * la proue (2 = fine, 5 = carree) ; tilt : gite ; masts/mast : nombre et hauteur des mats.
     */
    public record Design(String id, String fr, int length, int half, int depth, int sheer, double p, String hull, String deck,
                         String log, String sail, int masts, int mast, boolean cabin, boolean castle, boolean hold, int cannons,
                         double tilt, double pitch, Damage damage) {}

    public static final List<Design> ALL = List.of(
            new Design("sloop", "Sloop", 18, 3, 4, 1, 2.2, "spruce_planks", "oak_planks", "spruce_log", "white_wool", 1, 11, false, false, true, 0, 0.1, 0, Damage.HOLES),
            new Design("caravel", "Caravelle", 26, 4, 5, 2, 2.4, "oak_planks", "spruce_planks", "oak_log", "white_wool", 2, 14, true, false, true, 2, 0.12, 0, Damage.NONE),
            new Design("galleon", "Galion", 40, 7, 8, 3, 2.3, "dark_oak_planks", "oak_planks", "dark_oak_log", "white_wool", 3, 20, true, true, true, 6, 0, 0.06, Damage.HOLES),
            new Design("brig", "Brick", 30, 5, 6, 2, 2.4, "spruce_planks", "dark_oak_planks", "spruce_log", "light_gray_wool", 2, 17, true, false, true, 4, 0.4, 0, Damage.HOLES),
            new Design("fishing", "Barque de pêche", 13, 2, 3, 1, 2.0, "oak_planks", "oak_planks", "oak_log", "white_wool", 1, 8, false, false, true, 0, 0.15, 0.1, Damage.HOLES),
            new Design("junk", "Jonque", 28, 5, 5, 3, 5.0, "jungle_planks", "bamboo_planks", "jungle_log", "red_wool", 3, 15, true, true, true, 0, 0, 0, Damage.NONE),
            new Design("barge", "Chaland", 32, 6, 4, 0, 5.5, "stripped_spruce_log", "spruce_planks", "spruce_log", "white_wool", 0, 0, true, false, true, 0, 0, 0, Damage.NONE),
            new Design("longship", "Drakkar", 22, 3, 3, 4, 2.0, "spruce_planks", "birch_planks", "stripped_spruce_log", "red_wool", 1, 10, false, false, false, 0, 0, 0, Damage.NONE),
            new Design("raft", "Radeau", 12, 3, 1, 0, 4.0, "oak_log", "oak_planks", "oak_log", "white_wool", 1, 7, false, false, false, 0, 0.2, 0, Damage.NONE),
            new Design("ghost", "Vaisseau fantôme", 36, 6, 7, 3, 2.3, "dark_oak_planks", "stripped_dark_oak_log", "dark_oak_log", "gray_wool", 3, 19, true, true, true, 4, 0.25, 0.05, Damage.HOLES),
            new Design("steamer", "Vapeur", 34, 6, 6, 1, 2.6, "light_gray_concrete", "spruce_planks", "stripped_dark_oak_log", "white_wool", 0, 0, true, false, true, 0, 0, 0.1, Damage.SPLIT),
            new Design("warship", "Navire de guerre", 38, 6, 7, 3, 2.2, "spruce_planks", "oak_planks", "dark_oak_log", "white_wool", 3, 19, true, true, true, 8, 0, 0, Damage.NONE),
            new Design("split", "Galion brisé", 42, 7, 8, 3, 2.3, "oak_planks", "spruce_planks", "oak_log", "white_wool", 3, 21, true, true, true, 6, 0, 0, Damage.SPLIT),
            new Design("capsized", "Navire chaviré", 24, 4, 5, 2, 2.4, "oak_planks", "spruce_planks", "oak_log", "white_wool", 0, 0, true, false, true, 0, 0, 0, Damage.CAPSIZED),
            new Design("burned", "Épave calcinée", 28, 5, 6, 2, 2.4, "dark_oak_planks", "dark_oak_planks", "dark_oak_log", "black_wool", 2, 14, true, true, true, 2, 0.3, 0, Damage.BURNED));

    private static double profile(double u, double p) {
        if (u < 0.2) return 0.74 + 0.26 * (u / 0.2);
        double v = (u - 0.2) / 0.8;
        return Math.pow(Math.max(0, 1 - Math.pow(v, p)), 0.75);
    }

    private static String plank(Design d, Random r, int x, int y, int z) { return d.hull; }

    public static Blueprint build(Design d, long seed) {
        Blueprint b = new Blueprint();
        Random r = new Random(seed * 31 + d.id.hashCode());
        int L = d.length, W = d.half, H = d.depth;
        int deckY = d.depth - 1;
        int holdA = (int) (L * 0.3), holdB = (int) (L * 0.62);
        boolean raft = d.id.equals("raft");
        for (int x = 0; x <= L; x++) {
            double u = x / (double) L;
            double plan = profile(u, d.p);
            int top = H + (int) Math.round(d.sheer * Math.pow(2 * u - 1, 2));
            if (raft) {
                double wide = Math.max(1.0, W * plan);
                for (int z = -W; z <= W; z++) if (Math.abs(z) <= wide) b.set(x, 0, z, d.hull + "|" + (x % 2 == 0 ? "x" : "z"));
                continue;
            }
            for (int y = 0; y <= top; y++) {
                double hw = Math.max(0.8, W * plan * (0.4 + 0.6 * Math.pow(Math.min(1.0, (y + 1) / (double) H), 0.6)));
                for (int z = -W; z <= W; z++) {
                    double a = Math.abs(z);
                    if (a > hw) continue;
                    boolean keel = y == 0;
                    boolean shell = a > hw - 1.15;
                    if (raft) {
                        b.set(x, 0, z, d.hull + "|x");
                        continue;
                    }
                    if (keel) b.set(x, 0, z, d.hull);
                    else if (shell) b.set(x, y, z, x % 4 == 0 ? d.log + "|y" : d.hull);
                }
                // le pont
                if (!raft && y == deckY) {
                    for (int z = -W; z <= W; z++) {
                        double a = Math.abs(z);
                        if (a > hw - 1.15) continue;
                        boolean opening = d.hold && x >= holdA && x <= holdB && a <= Math.max(1, W * 0.45);
                        if (!opening) b.set(x, y, z, d.deck);
                    }
                }
            }
            // le bastingage
            if (!raft) {
                double hw = Math.max(0.8, W * plan);
                for (int z = -W; z <= W; z++) {
                    double a = Math.abs(z);
                    if (a <= hw && a > hw - 1.15 && x % 2 == 0) b.set(x, top + 1, z, "oak_fence");
                }
            }
        }
        // la cale : des tonneaux et des coffres
        if (d.hold && !raft) {
            for (int x = holdA; x <= holdB; x++) {
                for (int z = -1; z <= 1; z++) {
                    double t = r.nextDouble();
                    if (t < 0.22) b.set(x, 1, z, t < 0.1 ? "@barrel" : "@barrelplain");
                    else if (t < 0.25) b.set(x, 1, z, "@chest");
                }
            }
            b.set((holdA + holdB) / 2, 1, 0, "@chest");
        }
        if (d.id.equals("barge")) {
            for (int x = 2; x < L - 2; x++) for (int z = -W + 2; z <= W - 2; z++) {
                if (r.nextDouble() < 0.4) b.set(x, deckY + 1, z, r.nextDouble() < 0.3 ? "@barrel" : "@barrelplain");
            }
        }
        if (raft) {
            for (int i = 0; i < 4; i++) b.set(2 + i * 2, 1, r.nextInt(3) - 1, i % 2 == 0 ? "@barrel" : "@barrelplain");
        }
        // les mats, leurs vergues et leurs voiles
        for (int i = 0; i < d.masts; i++) {
            int mx = d.masts == 1 ? (int) (L * 0.45) : (int) (L * (0.26 + 0.46 * i / (d.masts - 1)));
            int mh = d.mast - (i == d.masts - 1 && d.masts > 1 ? 3 : 0);
            boolean broken = d.damage == Damage.BURNED || (d.damage == Damage.HOLES && r.nextDouble() < 0.4);
            int height = broken ? Math.max(3, mh / 3) : mh;
            for (int y = deckY + 1; y <= deckY + height; y++) b.set(mx, y, 0, d.log + "|y");
            if (!broken && d.damage != Damage.SPLIT || (!broken && i == 0)) {
                for (int k = 0; k < 2; k++) {
                    int yard = deckY + (int) (mh * (k == 0 ? 0.42 : 0.88));
                    int span = Math.max(3, (int) (W * (k == 0 ? 1.5 : 1.1)));
                    for (int z = -span; z <= span; z++) b.set(mx, yard, z, d.log + "|z");
                    if (d.damage != Damage.BURNED) {
                        int low = k == 0 ? deckY + 3 : deckY + (int) (mh * 0.42) + 1;
                        for (int y = low; y < yard; y++) {
                            for (int z = -span + 1; z <= span - 1; z++) {
                                double rag = (yard - y) / (double) (yard - low + 1);
                                if (r.nextDouble() < 0.12 + (d.damage == Damage.HOLES ? 0.22 : 0.04) * rag) continue;
                                b.set(mx + 1, y, z, d.sail);
                            }
                        }
                    }
                }
            }
        }
        // la cabine arriere
        if (d.cabin && !raft) {
            int cl = Math.max(4, (int) (L * 0.22)), cw = Math.max(1, W - 2), ch = d.id.equals("galleon") || d.id.equals("ghost") ? 4 : 3;
            for (int x = 1; x <= cl; x++) {
                for (int y = deckY + 1; y <= deckY + ch; y++) {
                    for (int z = -cw; z <= cw; z++) {
                        boolean wall = x == 1 || x == cl || Math.abs(z) == cw;
                        if (!wall) continue;
                        if (x == cl && z == 0 && y <= deckY + 2) continue;
                        boolean window = y == deckY + 2 && (Math.abs(z) == cw || x == 1) && (x + z) % 2 == 0;
                        b.set(x, y, z, window ? "glass_pane" : d.deck);
                    }
                }
                for (int z = -cw - 1; z <= cw + 1; z++) b.set(x, deckY + ch + 1, z, d.log + "|z");
            }
            b.set(cl / 2 + 1, deckY + 1, 0, "@chest");
            b.set(2, deckY + 1, cw - 1, "@barrel");
            b.set(cl / 2, deckY + ch + 2, 0, "lantern");
        }
        // le chateau avant
        if (d.castle && !raft) {
            int from = (int) (L * 0.78), to = (int) (L * 0.93);
            for (int x = from; x <= to; x++) {
                double plan = Math.max(0.8, W * profile(x / (double) L, d.p));
                for (int z = -W; z <= W; z++) {
                    if (Math.abs(z) < plan - 1.15) b.set(x, deckY + 3, z, d.deck);
                    if (Math.abs(z) <= plan && Math.abs(z) > plan - 1.15) for (int y = deckY + 1; y <= deckY + 2; y++) b.set(x, y, z, d.hull);
                }
            }
        }
        // les canons sur les cotes
        for (int i = 0; i < d.cannons; i++) {
            int x = (int) (L * (0.3 + 0.4 * (i / 2) / Math.max(1, d.cannons / 2)));
            int z = (i % 2 == 0 ? 1 : -1) * Math.max(1, (int) (W * profile(x / (double) L, d.p) - 2));
            b.set(x, deckY + 1, z, "polished_blackstone");
            b.set(x, deckY + 1, z + (z > 0 ? 1 : -1), "iron_bars");
        }
        // les cheminees du vapeur
        if (d.id.equals("steamer")) {
            for (int c = 0; c < 2; c++) for (int y = deckY + 1; y <= deckY + 7; y++) for (int dx = 0; dx < 2; dx++) for (int dz = 0; dz < 2; dz++) {
                b.set((int) (L * (0.45 + 0.17 * c)) + dx, y, dz, y >= deckY + 6 ? "black_concrete" : "red_concrete");
            }
        }
        // le beaupre et le gouvernail
        if (!raft && !d.id.equals("steamer") && !d.id.equals("barge")) {
            for (int k = 1; k <= 4; k++) b.set(L + k, H + d.sheer + k / 2, 0, d.log + "|x");
        }
        if (!raft) for (int y = 0; y < H - 1; y++) b.set(-1, y, 0, d.deck);
        // la vie qui s'installe : roche de recif, herbes, coraux
        List<long[]> none = new ArrayList<>();
        decay(b, d, r, deckY);
        // les degats
        switch (d.damage) {
            case HOLES -> holes(b, d, r, d.length < 20 ? 1 : 3, d.length < 20 ? 0.04 : 0.08);
            case BURNED -> {
                holes(b, d, r, 5, 0.22);
                burn(b, r);
            }
            case SPLIT -> b = split(b, d, r);
            case CAPSIZED -> b = capsize(b);
            default -> { }
        }
        return b;
    }

    private static void decay(Blueprint b, Design d, Random r, int deckY) {
        List<Long> keys = new ArrayList<>(b.blocks.keySet());
        for (long k : keys) {
            int x = (int) ((k >> 26) & 8191) - 4096, y = (int) ((k >> 13) & 8191) - 4096, z = (int) (k & 8191) - 4096;
            String name = b.get(x, y, z);
            if (name == null || name.startsWith("@")) continue;
            double t = r.nextDouble();
            boolean hull = name.equals(d.hull) || name.equals(d.deck);
            if (hull && t < 0.05) b.set(x, y, z, "onepiecemod:mer_roche_recif");
            else if (hull && t < 0.075) b.set(x, y, z, "mossy_cobblestone");
            else if (name.equals(d.deck) && y == deckY && !b.has(x, y + 1, z)) {
                if (t < 0.1) b.set(x, y + 1, z, "onepiecemod:mer_herbe");
                else if (t < 0.14) b.set(x, y + 1, z, "onepiecemod:mer_fougere");
                else if (t < 0.16) b.set(x, y + 1, z, "onepiecemod:mer_branche_" + new String[]{"rose", "orange", "violet", "cyan", "jaune", "rouge"}[r.nextInt(6)]);
                else if (t < 0.17) b.set(x, y + 1, z, "onepiecemod:mer_eponge_tube");
            }
        }
    }

    private static void holes(Blueprint b, Design d, Random r, int big, double scatter) {
        List<Long> keys = new ArrayList<>(b.blocks.keySet());
        for (int i = 0; i < big; i++) {
            long k = keys.get(r.nextInt(keys.size()));
            int cx = (int) ((k >> 26) & 8191) - 4096, cy = (int) ((k >> 13) & 8191) - 4096, cz = (int) (k & 8191) - 4096;
            int rad = Math.max(1, Math.min(3, d.half / 3 + r.nextInt(2)));
            for (int x = cx - rad; x <= cx + rad; x++) for (int y = cy - rad; y <= cy + rad; y++) for (int z = cz - rad; z <= cz + rad; z++) {
                String name = b.get(x, y, z);
                if (name != null && !name.startsWith("@") && (x - cx) * (x - cx) + (y - cy) * (y - cy) + (z - cz) * (z - cz) <= rad * rad) b.remove(x, y, z);
            }
        }
        for (long k : keys) {
            int x = (int) ((k >> 26) & 8191) - 4096, y = (int) ((k >> 13) & 8191) - 4096, z = (int) (k & 8191) - 4096;
            String name = b.get(x, y, z);
            if (name != null && !name.startsWith("@") && r.nextDouble() < scatter) b.remove(x, y, z);
        }
    }

    private static void burn(Blueprint b, Random r) {
        List<Long> keys = new ArrayList<>(b.blocks.keySet());
        for (long k : keys) {
            int x = (int) ((k >> 26) & 8191) - 4096, y = (int) ((k >> 13) & 8191) - 4096, z = (int) (k & 8191) - 4096;
            String name = b.get(x, y, z);
            if (name == null || name.startsWith("@") || name.startsWith("onepiecemod:")) continue;
            double t = r.nextDouble();
            if (t < 0.34) b.set(x, y, z, "blackstone");
            else if (t < 0.5) b.set(x, y, z, "coal_block");
            else if (t < 0.56) b.set(x, y, z, "magma_block");
        }
    }

    /** Coupe en deux : l'arriere reste, l'avant est decale et releve. */
    private static Blueprint split(Blueprint b, Design d, Random r) {
        Blueprint out = new Blueprint();
        int cut = (int) (d.length * 0.5), gap = 4;
        for (var e : b.blocks.entrySet()) {
            long k = e.getKey();
            int x = (int) ((k >> 26) & 8191) - 4096, y = (int) ((k >> 13) & 8191) - 4096, z = (int) (k & 8191) - 4096;
            if (x >= cut && x < cut + gap) continue;
            if (x >= cut + gap) out.set(x + 3, y + 2 + (x - cut) / 6, z + 5, e.getValue());
            else out.set(x, y, z, e.getValue());
        }
        return out;
    }

    /** A l'envers : la quille en l'air, les mats enfonces dans le sable (coupes). */
    private static Blueprint capsize(Blueprint b) {
        Blueprint out = new Blueprint();
        int top = b.maxY;
        for (var e : b.blocks.entrySet()) {
            long k = e.getKey();
            int x = (int) ((k >> 26) & 8191) - 4096, y = (int) ((k >> 13) & 8191) - 4096, z = (int) (k & 8191) - 4096;
            out.set(x, top - y, z, e.getValue());
        }
        return out;
    }

    private Ships() {}
}
