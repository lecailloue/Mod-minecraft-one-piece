package net.lecailloue.onepiece.world;

/**
 * La peau d'un volcan sous-marin : basalte et roche noire, coulees de lave qui descendent du cratere, et cheminees fumantes autour. Le relief, lui,
 * vient de Terrain. Rien que du calcul, d'apres la place : chaque chunk pose ses colonnes et tout se raccorde.
 */
public final class VolcanoShape {
    /** L'epaisseur de roche changee, la taille des cases des cheminees et le plus loin qu'une cheminee s'ecarte de son milieu. */
    static final int THICK = 5, CELL = 15, REACH = 3;
    private static final String LAVA = "onepiecemod:mer_lave", MAGMA = "onepiecemod:mer_croute";

    record Chimney(int x, int z, double radius, int height) {}

    /** Le bloc a "depth" blocs sous la surface (0 : dessus) ; null : la roche d'avant reste. */
    static String block(Chart.Volcano v, int x, int z, int depth) {
        double d = Terrain.volcanoDistance(v, x, z), rock = Shape.noise(x / 9.0, z / 9.0, 9401 + v.index()), fine = Shape.hash(x, z, 9402);
        if (d > 1.02 + 0.16 * rock) return null;
        // le lac de lave au fond du cratere, avec des croutes qui flottent
        if (d < Terrain.CRATER * 0.66) return depth > 2 ? "blackstone" : Shape.noise(x / 4.5, z / 4.5, 9403) < -0.42 + 0.5 * d / Terrain.CRATER ? fine < 0.5 ? MAGMA : "obsidian" : fine > 0.988 && depth == 0 ? "soul_sand" : LAVA;
        double flow = flow(v, x, z, d);
        if (depth < 2 && flow < 1) return LAVA;
        if (depth < 3 && flow < 2.1) return fine < 0.72 ? MAGMA : "blackstone";
        // le bord du cratere rougeoie
        if (depth < 2 && d < Terrain.CRATER * 1.25 && fine < 0.34) return MAGMA;
        if (rock > 0.42) return fine < 0.8 ? "blackstone" : "obsidian";
        if (rock < -0.45) return fine < 0.7 ? "tuff" : "smooth_basalt";
        return fine < 0.16 ? "basalt" : "smooth_basalt";
    }

    /** La distance a la coulee de lave la plus proche, en largeurs de coulee : moins de 1, on est dedans. */
    private static double flow(Chart.Volcano v, int x, int z, double d) {
        if (d < Terrain.CRATER * 0.9) return 9;
        double angle = Math.atan2(z - v.z(), x - v.x()), far = Math.hypot(x - v.x(), z - v.z()), best = 9;
        int many = 6 + v.index() % 3;
        for (int i = 0; i < many; i++) {
            double end = 0.5 + 0.62 * Shape.hash(i, v.index(), 9411);
            if (d > end) continue;
            double way = (i + 0.7 * Shape.hash(i, v.index(), 9412)) * Math.PI * 2 / many + 0.34 * Shape.noise(d * 5.5 + i * 13, v.index() * 7, 9413);
            double off = Math.abs(Math.IEEEremainder(angle - way, Math.PI * 2)) * far, wide = 0.7 + 2.1 * (1 - d / end) + 0.6 * Shape.noise(x / 5.0, z / 5.0, 9414);
            best = Math.min(best, off / Math.max(0.5, wide));
        }
        return best;
    }

    /** La cheminee de cette case, ou null. */
    static Chimney chimney(int i, int k) {
        int x = i * CELL + 3 + (int) (Shape.hash(i, k, 9421) * (CELL - 6)), z = k * CELL + 3 + (int) (Shape.hash(i, k, 9422) * (CELL - 6));
        Chart.Volcano v = Terrain.volcanoAt(x, z);
        if (v == null || Shape.hash(i, k, 9423) > 0.24) return null;
        double d = Terrain.volcanoDistance(v, x, z);
        return d < 0.6 || d > 1.25 || flow(v, x, z, d) < 2.4 ? null : new Chimney(x, z, 1.2 + 1.1 * Shape.hash(i, k, 9424), 5 + (int) (9 * Shape.hash(i, k, 9425)));
    }

    /** De combien de blocs cette cheminee monte ici, 0 si elle n'y est pas. */
    static int height(Chimney c, int x, int z) {
        double d = Math.hypot(x - c.x, z - c.z) / c.radius;
        return x == c.x && z == c.z ? c.height : d > 1.3 ? 0 : (int) Math.round(c.height * Math.max(0, 0.86 - 0.62 * d) * (0.75 + 0.5 * Shape.hash(x, z, 9426)));
    }

    /** Le pied de la plus haute cheminee d'un volcan : {x, y, z}. */
    public static int[] tallest(Chart.Volcano v) {
        Chimney best = null;
        int reach = v.radius() * 13 / 10;
        for (int i = Math.floorDiv(v.x() - reach, CELL); i <= Math.floorDiv(v.x() + reach, CELL); i++) for (int k = Math.floorDiv(v.z() - reach, CELL); k <= Math.floorDiv(v.z() + reach, CELL); k++) {
            Chimney c = chimney(i, k);
            if (c != null && (best == null || c.height > best.height)) best = c;
        }
        return best == null ? new int[]{v.x(), v.top(), v.z()} : new int[]{best.x, (int) Math.ceil(Terrain.height(best.x, best.z)), best.z};
    }

    static String chimneyBlock(Chimney c, int x, int y, int z) {
        if (x == c.x && z == c.z && y == c.height - 1) return "soul_sand";
        double r = Shape.hash(x * 7 + y, z * 5 - y, 9427);
        return y > c.height - 4 && r < 0.4 ? MAGMA : r < 0.5 ? "blackstone" : r < 0.62 ? "gilded_blackstone" : "basalt";
    }

    private VolcanoShape() {}
}
