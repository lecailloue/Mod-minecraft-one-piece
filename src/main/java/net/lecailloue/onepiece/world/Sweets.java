package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.ArrayList;
import java.util.List;

/**
 * Les sucreries geantes de l'ile Bonbon. L'ile est decoupee en cases ; chaque case peut porter une sucrerie, toujours
 * la meme pour un monde donne. Chaque chunk ne pose que ses propres blocs : une forme peut donc deborder sur ses
 * voisins sans etre coupee.
 */
public final class Sweets extends Feature<NoneFeatureConfiguration> {
    public enum Kind { LOLLIPOP, CANE, WRAPPED, CUPCAKE, DONUT, ICE_CREAM, BEAR, GUMDROP, CHOCOLATE }

    public record Sweet(Kind kind, int x, int y, int z, long seed) {}

    /** La taille d'une case, et le plus loin qu'une forme s'ecarte de son centre. */
    private static final int CELL = 27, REACH = 17;
    /** Les sucettes et les sucres d'orge reviennent plus souvent. */
    private static final Kind[] CHOICE = {Kind.LOLLIPOP, Kind.LOLLIPOP, Kind.LOLLIPOP, Kind.CANE, Kind.CANE, Kind.WRAPPED,
            Kind.WRAPPED, Kind.CUPCAKE, Kind.CUPCAKE, Kind.DONUT, Kind.DONUT, Kind.ICE_CREAM, Kind.ICE_CREAM, Kind.BEAR,
            Kind.BEAR, Kind.GUMDROP, Kind.CHOCOLATE};

    public Sweets() { super(NoneFeatureConfiguration.CODEC); }

    static Islands.Island island() {
        return Islands.ALL.stream().filter(i -> i.key().equals("bonbons")).findFirst().orElseThrow();
    }

    /** La sucrerie de la case (i, k), ou null. */
    private static Sweet cell(long worldSeed, Islands.Island island, int i, int k) {
        RandomSource random = RandomSource.create(worldSeed ^ (i * 341873128712L + k * 132897987541L) ^ 0x5C0FFEEL);
        random.nextInt();
        if (random.nextFloat() > 0.72F) return null;
        int x = i * CELL + 5 + random.nextInt(CELL - 10), z = k * CELL + 5 + random.nextInt(CELL - 10);
        double fromMiddle = Math.hypot(x - island.x(), z - island.z());
        if (fromMiddle > island.radius() * 0.9) return null;
        // on laisse libre l'endroit ou l'on arrive
        if (Math.hypot(x - island.x(), z - (island.z() + island.radius() * 0.66)) < 20) return null;
        double h = Terrain.height(x, z);
        if (h < Terrain.SEA + 3.5) return null;
        double low = h, high = h;
        for (int[] side : new int[][]{{6, 0}, {-6, 0}, {0, 6}, {0, -6}}) {
            double there = Terrain.height(x + side[0], z + side[1]);
            low = Math.min(low, there);
            high = Math.max(high, there);
        }
        if (high - low > 7 || low < Terrain.SEA + 1) return null;
        Kind kind = CHOICE[random.nextInt(CHOICE.length)];
        return new Sweet(kind, x, Mth.floor(h), z, random.nextLong());
    }

    /** Les sucreries dont le centre tombe dans ce rectangle. */
    public static List<Sweet> between(long worldSeed, int x0, int z0, int x1, int z1) {
        Islands.Island island = island();
        List<Sweet> found = new ArrayList<>();
        for (int i = Math.floorDiv(x0, CELL); i <= Math.floorDiv(x1, CELL); i++) {
            for (int k = Math.floorDiv(z0, CELL); k <= Math.floorDiv(z1, CELL); k++) {
                Sweet sweet = cell(worldSeed, island, i, k);
                if (sweet != null && sweet.x() >= x0 && sweet.x() <= x1 && sweet.z() >= z0 && sweet.z() <= z1) found.add(sweet);
            }
        }
        return found;
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        for (Sweet sweet : between(level.getSeed(), x0 - REACH, z0 - REACH, x0 + 15 + REACH, z0 + 15 + REACH)) {
            new Builder(level, sweet, x0, z0).build();
        }
        return true;
    }

    // ------------------------------------------------------------------ la construction

    private interface Shape {
        /** Le bloc a ce point (relatif au pied de la sucrerie), ou null. */
        BlockState at(double x, double y, double z);
    }

    private static final class Builder {
        private final WorldGenLevel level;
        private final Sweet sweet;
        private final int x0, z0;
        private final RandomSource random;
        private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        private final double cos, sin;

        Builder(WorldGenLevel level, Sweet sweet, int x0, int z0) {
            this.level = level;
            this.sweet = sweet;
            this.x0 = x0;
            this.z0 = z0;
            this.random = RandomSource.create(sweet.seed());
            // les formes plates restent alignees sur les axes
            int turn = random.nextInt(4);
            this.cos = turn == 0 ? 1 : turn == 2 ? -1 : 0;
            this.sin = turn == 1 ? 1 : turn == 3 ? -1 : 0;
        }

        private static BlockState block(String name) {
            return BuiltInRegistries.BLOCK.get(OnePieceMod.id(name)).defaultBlockState();
        }

        private static BlockState candy(String colour) { return block("sucrerie_" + colour); }

        private String one(String... choices) { return choices[random.nextInt(choices.length)]; }

        private double noise(double x, double y, double z) {
            long h = Mth.getSeed(Mth.floor(x * 2), Mth.floor(y * 2), Mth.floor(z * 2)) ^ sweet.seed();
            return ((h >>> 16) & 1023) / 1024.0;
        }

        /**
         * Remplit la forme dans la boite [-wide, wide] x [from, to] x [-wide, wide] : "x" suit la largeur de la forme,
         * "z" sa profondeur. Seuls les blocs de ce chunk sont poses.
         */
        private void fill(double wide, double from, double to, Shape shape) {
            int w = Mth.ceil(wide);
            for (int dx = -w; dx <= w; dx++) {
                int x = sweet.x() + dx;
                if (x < x0 || x > x0 + 15) continue;
                for (int dz = -w; dz <= w; dz++) {
                    int z = sweet.z() + dz;
                    if (z < z0 || z > z0 + 15) continue;
                    double u = dx * cos + dz * sin, v = -dx * sin + dz * cos;
                    for (int dy = Mth.floor(from); dy <= Mth.ceil(to); dy++) {
                        int y = sweet.y() + dy;
                        if (y <= level.getMinBuildHeight() || y >= level.getMaxBuildHeight() - 1) continue;
                        BlockState state = shape.at(u, dy, v);
                        if (state != null) level.setBlock(pos.set(x, y, z), state, 2);
                    }
                }
            }
        }

        private void ball(double cx, double cy, double cz, double rx, double ry, double rz, BlockState state) {
            fill(Math.max(Math.abs(cx) + rx, Math.abs(cz) + rz) + 1, cy - ry - 1, cy + ry + 1, (x, y, z) ->
                    square((x - cx) / rx) + square((y - cy) / ry) + square((z - cz) / rz) <= 1 ? state : null);
        }

        private static double square(double v) { return v * v; }

        void build() {
            switch (sweet.kind()) {
                case LOLLIPOP -> lollipop();
                case CANE -> cane();
                case WRAPPED -> wrapped();
                case CUPCAKE -> cupcake();
                case DONUT -> donut();
                case ICE_CREAM -> iceCream();
                case BEAR -> bear();
                case GUMDROP -> gumdrops();
                case CHOCOLATE -> chocolate();
            }
        }

        /** Une sucette : un baton blanc, un disque en spirale et un noeud. */
        private void lollipop() {
            int stick = 9 + random.nextInt(8);
            double radius = 5 + random.nextDouble() * 3;
            String[][] pairs = {{"rouge", "blanc"}, {"rose", "blanc"}, {"bleu", "blanc"}, {"vert", "jaune"}, {"violet", "rose"},
                    {"orange", "jaune"}};
            String[] pair = pairs[random.nextInt(pairs.length)];
            BlockState first = candy(pair[0]), second = candy(pair[1]), white = candy("blanc"), bow = candy(one("bleu", "vert", "rose"));
            double centre = stick + radius - 1;
            fill(2, -5, stick, (x, y, z) -> x >= 0 && x <= 1 && z >= 0 && z <= 1 ? white : null);
            fill(radius + 2, centre - radius - 1, centre + radius + 1, (x, y, z) -> {
                double across = x - 0.5, up = y - centre, r = Math.hypot(across, up);
                if (r > radius + 0.35 || Math.abs(z - 0.5) > (r < radius - 1.4 ? 1.6 : 0.6)) return null;
                if (r > radius - 0.8) return first;
                double turn = Mth.positiveModulo(r / 2.3 - Math.atan2(up, across) / Math.PI, 2.0);
                return turn < 1 ? first : second;
            });
            ball(-1.8, stick - 1, 0.5, 2.2, 1.4, 1.2, bow);
            ball(2.8, stick - 1, 0.5, 2.2, 1.4, 1.2, bow);
            ball(0.5, stick - 1, 0.5, 1.4, 1.4, 1.6, bow);
        }

        /** Un sucre d'orge : un tube a la crosse recourbee, raye en spirale. */
        private void cane() {
            int high = 13 + random.nextInt(9);
            double hook = 3.5 + random.nextDouble() * 2, thick = 1.6;
            BlockState stripe = candy(one("rouge", "rouge", "vert", "rose")), white = candy("blanc");
            // le chemin du tube, dans le plan (x, y), avec la longueur parcourue
            List<double[]> path = new ArrayList<>();
            double length = 0;
            for (double y = -5; y < high; y += 0.4, length += 0.4) path.add(new double[]{0, y, length, 1, 0});
            for (double a = 0; a < Math.PI; a += 0.4 / hook, length += 0.4) {
                path.add(new double[]{hook - hook * Math.cos(a), high + hook * Math.sin(a), length, Math.cos(a), -Math.sin(a)});
            }
            for (double y = 0; y < hook * 0.8; y += 0.4, length += 0.4) path.add(new double[]{2 * hook, high - y, length, -1, 0});
            fill(2 * hook + 3, -5, high + hook + 3, (x, y, z) -> {
                double best = thick * thick;
                double[] near = null;
                for (double[] p : path) {
                    double d = square(x - p[0]) + square(y - p[1]) + square(z);
                    if (d <= best) {
                        best = d;
                        near = p;
                    }
                }
                if (near == null) return null;
                // l'angle autour du tube fait tourner la rayure
                double inside = (x - near[0]) * near[3] + (y - near[1]) * near[4];
                double angle = Math.atan2(z, inside) / Mth.TWO_PI;
                return Mth.positiveModulo(near[2] + angle * 5, 5.0) < 2.4 ? stripe : white;
            });
        }

        /** Un bonbon dans son papier, pose sur le sol, les deux bouts en eventail. */
        private void wrapped() {
            double rx = 5 + random.nextDouble() * 2, r = 3.3 + random.nextDouble() * 1.2;
            String[][] pairs = {{"rouge", "jaune"}, {"bleu", "blanc"}, {"violet", "jaune"}, {"vert", "blanc"}, {"orange", "blanc"}};
            String[] pair = pairs[random.nextInt(pairs.length)];
            BlockState first = candy(pair[0]), second = candy(pair[1]);
            double cy = r - 0.5;
            fill(rx + 6, cy - r - 2, cy + r + 3, (x, y, z) -> {
                double up = y - cy, along = Math.abs(x);
                if (square(x / rx) + square(up / r) + square(z / r) <= 1) {
                    return Mth.positiveModulo(x + up, 5.0) < 2.5 ? first : second;
                }
                // le papier : pince au ras du bonbon puis evase
                double t = (along - (rx - 0.6)) / 4.6;
                if (t < 0 || t > 1) return null;
                double open = Mth.lerp(t, 1.2, r * 1.1);
                double d = Math.hypot(up, z) / open;
                if (d > 1 || t > 0.45 && d < 0.55) return null;
                return Mth.positiveModulo(Math.atan2(up, z) * 5 / Math.PI, 2.0) < 1 ? first : second;
            });
        }

        /** Un cupcake : sa caissette plissee, son glacage en tourbillon, des vermicelles et une cerise. */
        private void cupcake() {
            int cup = 5 + random.nextInt(3);
            double low = 4.2, top = 6.2;
            BlockState paper = candy(one("bleu", "rouge", "violet", "vert")), white = candy("blanc"), cake = candy("lait");
            BlockState icing = candy(one("rose", "rose", "blanc", "chocolat", "vert"));
            fill(top + 1, -3, cup, (x, y, z) -> {
                double r = Math.hypot(x, z), wide = Mth.lerp(Mth.clamp(y / cup, 0, 1), low, top);
                if (r > wide + 0.3) return null;
                if (y >= cup) return cake;
                return Mth.positiveModulo(Math.atan2(z, x) * 9 / Math.PI, 2.0) < 1 ? paper : white;
            });
            String[] colours = {"rouge", "jaune", "bleu", "vert", "orange", "violet"};
            for (int k = 0; k < 4; k++) {
                double cy = cup + 1.4 + k * 1.9, wide = 6.6 - k * 1.55, phase = k * 1.7;
                fill(wide + 2, cy - 2, cy + 2, (x, y, z) -> {
                    double r = Math.hypot(x, z), edge = wide + 0.6 * Math.sin(Math.atan2(z, x) * 3 + phase);
                    if (square(r / edge) + square((y - cy) / 1.5) > 1) return null;
                    double n = noise(x, y, z);
                    return n < 0.09 ? candy(colours[(int) (n * 1000) % colours.length]) : icing;
                });
            }
            double peak = cup + 9;
            ball(0, peak, 0, 2, 2, 2, candy("rouge"));
            fill(3, peak + 1.5, peak + 4, (x, y, z) -> Math.abs(z) < 0.5 && Math.abs(x - (y - peak - 2) * 0.6) < 0.5
                    ? candy("chocolat") : null);
        }

        /** Un donut : couche sur le sol, ou dresse comme une arche sous laquelle on passe. */
        private void donut() {
            boolean standing = random.nextBoolean();
            double ring = standing ? 8.2 : 6 + random.nextDouble() * 1.5, thick = standing ? 2.5 : 2.8;
            BlockState dough = candy("biscuit"), icing = candy(one("rose", "rose", "chocolat", "bleu", "blanc"));
            String[] colours = {"rouge", "jaune", "blanc", "vert", "orange", "violet"};
            double cy = standing ? ring * 0.55 : thick - 0.8;
            fill(ring + thick + 1, -5, standing ? cy + ring + thick + 1 : cy + thick + 1, (x, y, z) -> {
                double up = y - cy;
                double q = Math.hypot(x, standing ? up : z) - ring, side = standing ? z : up;
                if (q * q + side * side > thick * thick) return null;
                double angle = Math.atan2(standing ? up : z, x);
                // le glacage coule en vagues sur la face visible
                if (side < 0.4 + 0.7 * Math.sin(angle * 7)) return dough;
                double n = noise(x, y, z);
                return n < 0.12 ? candy(colours[(int) (n * 1000) % colours.length]) : icing;
            });
        }

        /** Une glace : un cornet de gaufrette plante dans le sol, des boules et une cerise. */
        private void iceCream() {
            int cone = 9 + random.nextInt(4);
            double mouth = 4.6;
            BlockState wafer = candy("biscuit"), line = candy("lait");
            String[] flavours = {"rose", "vert", "chocolat", "jaune", "violet", "blanc", "bleu"};
            fill(mouth + 1, -3, cone, (x, y, z) -> {
                double wide = 0.8 + Math.max(0, y + 1) / (cone + 1) * (mouth - 0.8);
                if (Math.hypot(x, z) > wide + 0.3) return null;
                double turn = Math.atan2(z, x) * 8 / Math.PI;
                return Mth.positiveModulo(y + turn, 4.0) < 0.9 || Mth.positiveModulo(y - turn, 4.0) < 0.9 ? line : wafer;
            });
            int scoops = 1 + random.nextInt(3);
            double cy = cone + 2, radius = 5.3;
            for (int i = 0; i < scoops; i++) {
                BlockState flavour = candy(flavours[random.nextInt(flavours.length)]);
                double at = cy, r = radius;
                fill(r + 1, at - r, at + r, (x, y, z) ->
                        square(x / r) + square((y - at) / (r * 0.85)) + square(z / r) <= 1 + 0.12 * noise(x, y, z) ? flavour : null);
                if (i == 0) {
                    // les coulures le long du cornet
                    fill(mouth + 2, cone - 4, cone + 1, (x, y, z) -> {
                        double d = Math.hypot(x, z), turn = Math.atan2(z, x);
                        double drip = 3.5 * Math.max(0, Math.sin(turn * 4 + sweet.seed() % 7));
                        double wide = 0.8 + Math.max(0, y + 1) / (cone + 1) * (mouth - 0.8);
                        return y >= cone - drip && d > wide - 0.2 && d <= wide + 1.1 ? flavour : null;
                    });
                }
                cy += r * 1.25;
                radius *= 0.8;
            }
            ball(0, cy - radius * 0.1, 0, 1.6, 1.6, 1.6, candy("rouge"));
        }

        /** Un ourson en gelatine, assis sur ses jambes, translucide. */
        private void bear() {
            BlockState jelly = block(one("gelee_rouge", "gelee_verte", "gelee_jaune", "gelee_orange")), eye = candy("chocolat");
            ball(0, 7, 0, 4.2, 5, 3.2, jelly);
            ball(0, 14.3, 0, 3.8, 3.5, 3.3, jelly);
            for (int side = -1; side <= 1; side += 2) {
                ball(side * 3, 17.4, 0, 1.6, 1.6, 1.2, jelly);
                ball(side * 4.6, 8, 0.8, 1.7, 2.9, 1.7, jelly);
                ball(side * 2.4, 1.8, 1.2, 2.2, 2.8, 2.6, jelly);
            }
            ball(0, 13.2, 2.8, 1.8, 1.4, 1.6, jelly);
            // les yeux et le nez
            fill(5, 12, 16, (x, y, z) -> {
                boolean eyes = y == 15 && Math.abs(Math.abs(x) - 1.5) < 0.6 && z > 2.4 && z <= 3.4;
                boolean nose = y == 14 && Math.abs(x) < 0.6 && z > 3.6 && z <= 4.6;
                return eyes || nose ? eye : null;
            });
        }

        /** Trois gros bonbons en dome, saupoudres de sucre. */
        private void gumdrops() {
            double turn = random.nextDouble() * Mth.TWO_PI;
            for (int i = 0; i < 3; i++) {
                double radius = 4.4 - i * 0.9 + random.nextDouble();
                double cx = i == 0 ? 0 : Math.cos(turn + i * 2.4) * 6, cz = i == 0 ? 0 : Math.sin(turn + i * 2.4) * 6;
                BlockState jelly = block(one("gelee_rouge", "gelee_verte", "gelee_jaune", "gelee_orange")), sugar = candy("blanc");
                fill(11, -4, radius * 1.4, (x, y, z) -> {
                    if (square((x - cx) / radius) + square(y / (radius * 1.3)) + square((z - cz) / radius) > 1) return null;
                    return noise(x, y, z) < 0.1 ? sugar : jelly;
                });
            }
        }

        /** Une tablette de chocolat plantee de travers, encore a moitie emballee, avec une bouchee en moins. */
        private void chocolate() {
            int high = 17 + random.nextInt(4);
            double half = 5.5;
            BlockState dark = candy(random.nextBoolean() ? "chocolat" : "lait"), paper = candy(one("rouge", "bleu", "violet"));
            BlockState gold = candy("jaune");
            double lean = 0.22;
            fill(half + high * lean + 2, -4, high, (x, y, z) -> {
                double depth = z - y * lean;
                if (Math.abs(x) > half + 0.2) return null;
                if (y < high * 0.42) {
                    if (Math.abs(depth) > 2.3) return null;
                    return Math.abs(y - high * 0.3) < 1 ? gold : paper;
                }
                // le bord dechire du papier
                if (y < high * 0.42 + 1.6 * noise(x, 0, 0) && Math.abs(depth) <= 2.3) return paper;
                // la bouchee, dans un coin du haut
                if (Math.hypot(x - half, y - high) < 4.2 + noise(x, y, 0)) return null;
                boolean groove = Math.abs(Mth.positiveModulo(x + half, 3.75) - 1.875) > 1.3
                        || Mth.positiveModulo(y - high * 0.42, 4.0) < 0.9;
                return Math.abs(depth) <= (groove ? 0.7 : 1.7) ? dark : null;
            });
        }
    }
}
