package net.lecailloue.onepiece.world;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.FeatureConfiguration;

/** Les arbres des iles : chaque forme est dessinee bloc par bloc. */
public final class IslandTree extends Feature<IslandTree.Config> {
    public record Config(String shape, BlockState log, BlockState leaves) implements FeatureConfiguration {
        public static final Codec<Config> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                Codec.STRING.fieldOf("shape").forGetter(Config::shape),
                BlockState.CODEC.fieldOf("log").forGetter(Config::log),
                BlockState.CODEC.fieldOf("leaves").forGetter(Config::leaves)
        ).apply(instance, Config::new));
    }

    public IslandTree() { super(Config.CODEC); }

    /** Le pinceau : pose troncs et feuilles autour du pied de l'arbre. */
    private record Brush(WorldGenLevel level, BlockPos foot, BlockState log, BlockState leaves) {
        private BlockPos at(double x, double y, double z) {
            return foot.offset((int) Math.round(x), (int) Math.round(y), (int) Math.round(z));
        }

        private void log(double x, double y, double z, Direction.Axis axis) {
            BlockPos pos = at(x, y, z);
            BlockState there = level.getBlockState(pos);
            if (!there.isAir() && !there.canBeReplaced() && !there.is(leaves.getBlock())) return;
            BlockState state = log.hasProperty(RotatedPillarBlock.AXIS) ? log.setValue(RotatedPillarBlock.AXIS, axis) : log;
            level.setBlock(pos, state, 2);
        }

        private void log(double x, double y, double z) { log(x, y, z, Direction.Axis.Y); }

        private void leaf(double x, double y, double z) {
            BlockPos pos = at(x, y, z);
            BlockState there = level.getBlockState(pos);
            if (there.isAir() || there.canBeReplaced() && there.getFluidState().isEmpty()) level.setBlock(pos, leaves, 2);
        }

        /** Une branche droite. */
        private void line(double x, double y, double z, double tx, double ty, double tz) {
            double dx = tx - x, dy = ty - y, dz = tz - z;
            int steps = (int) Math.ceil(Math.max(Math.abs(dx), Math.max(Math.abs(dy), Math.abs(dz))));
            Direction.Axis axis = Math.abs(dy) >= Math.max(Math.abs(dx), Math.abs(dz)) ? Direction.Axis.Y
                    : Math.abs(dx) > Math.abs(dz) ? Direction.Axis.X : Direction.Axis.Z;
            for (int i = 0; i <= steps; i++) {
                double k = steps == 0 ? 0 : i / (double) steps;
                log(x + dx * k, y + dy * k, z + dz * k, axis);
            }
        }

        /** Une boule de feuillage, un peu irreguliere. */
        private void blob(double x, double y, double z, double wide, double high, RandomSource random) {
            int w = (int) Math.ceil(wide), h = (int) Math.ceil(high);
            for (int i = -w; i <= w; i++) {
                for (int j = -h; j <= h; j++) {
                    for (int k = -w; k <= w; k++) {
                        double d = (i * i + k * k) / (wide * wide) + j * j / (high * high);
                        if (d <= 1 - random.nextFloat() * 0.18) leaf(x + i, y + j, z + k);
                    }
                }
            }
        }
    }

    @Override
    public boolean place(FeaturePlaceContext<Config> context) {
        WorldGenLevel level = context.level();
        BlockPos foot = context.origin();
        RandomSource random = context.random();
        String shape = context.config().shape();

        BlockState ground = level.getBlockState(foot.below());
        boolean rock = shape.equals("amethyste") && ground.is(BlockTags.BASE_STONE_OVERWORLD);
        if (!ground.is(BlockTags.DIRT) && !ground.is(BlockTags.SAND) && !rock) return false;
        BlockState there = level.getBlockState(foot);
        if (!there.getFluidState().isEmpty() || !there.isAir() && !there.canBeReplaced()) return false;

        Brush brush = new Brush(level, foot, context.config().log(), context.config().leaves());
        switch (shape) {
            case "rond" -> round(brush, random);
            case "large" -> large(brush, random);
            case "pin" -> pine(brush, random);
            case "geant" -> giant(brush, random);
            case "sakura" -> sakura(brush, random);
            case "palmier" -> palm(brush, random);
            case "saule" -> willow(brush, random);
            case "parasol" -> parasol(brush, random);
            case "champignon" -> mushroom(brush, random);
            case "sucette" -> lollipop(brush, random);
            case "cristal" -> crystal(brush, random);
            case "mort" -> dead(brush, random);
            case "bambou" -> bamboo(brush, random);
            case "fougere" -> fern(brush, random);
            case "foudre" -> lightning(brush, random);
            case "corail" -> coral(brush, random);
            case "amethyste" -> amethyst(brush, random);
            case "squelette" -> skeleton(brush, random);
            default -> {
                return false;
            }
        }
        return true;
    }

    private static void round(Brush b, RandomSource random) {
        int h = 4 + random.nextInt(3);
        for (int y = 0; y < h; y++) b.log(0, y, 0);
        b.blob(0, h, 0, 2.7, 2.3, random);
    }

    private static void large(Brush b, RandomSource random) {
        int h = 8 + random.nextInt(4);
        for (int y = 0; y < h; y++) b.log(0, y, 0);
        b.blob(0, h, 0, 3.4, 2.5, random);
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 3; i++) {
            double a = turn + i * 2.1, far = 3 + random.nextInt(2);
            int from = h - 5 + random.nextInt(2);
            double x = Math.cos(a) * far, z = Math.sin(a) * far;
            b.line(0, from, 0, x, from + 2, z);
            b.blob(x, from + 3, z, 2.5, 1.8, random);
        }
    }

    private static void pine(Brush b, RandomSource random) {
        int h = 9 + random.nextInt(6);
        for (int y = 0; y < h; y++) b.log(0, y, 0);
        for (int y = 3; y <= h; y++) {
            double radius = Math.min(3.7, (h - y) * 0.33 + (y % 2 == 0 ? 1.4 : 0.4));
            int w = (int) Math.ceil(radius);
            for (int x = -w; x <= w; x++) {
                for (int z = -w; z <= w; z++) if (x * x + z * z <= radius * radius) b.leaf(x, y, z);
            }
        }
        b.leaf(0, h, 0);
        b.leaf(0, h + 1, 0);
    }

    private static void giant(Brush b, RandomSource random) {
        int h = 24 + random.nextInt(10);
        for (int y = 0; y < h; y++) {
            for (int x = 0; x <= 1; x++) for (int z = 0; z <= 1; z++) b.log(x, y, z);
        }
        // les racines
        b.line(-3, 0, 0, 0, 4, 0);
        b.line(4, 0, 1, 1, 4, 1);
        b.line(1, 0, -3, 1, 4, 0);
        b.line(0, 0, 4, 0, 4, 1);
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 5; i++) {
            double a = turn + i * 2.4, far = 5 + random.nextInt(3);
            double from = h * 0.45 + i * (h * 0.1);
            double x = Math.cos(a) * far, z = Math.sin(a) * far;
            b.line(0.5, from, 0.5, x, from + 3, z);
            b.blob(x, from + 4, z, 3.8, 2.4, random);
        }
        b.blob(0.5, h, 0.5, 6, 3.8, random);
    }

    private static void sakura(Brush b, RandomSource random) {
        int h = 3 + random.nextInt(3);
        for (int y = 0; y <= h; y++) b.log(0, y, 0);
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 3; i++) {
            double a = turn + i * 2.1, cos = Math.cos(a), sin = Math.sin(a);
            b.line(0, h, 0, cos * 2, h + 2, sin * 2);
            b.line(cos * 2, h + 2, sin * 2, cos * 4.5, h + 3, sin * 4.5);
            b.blob(cos * 4.5, h + 4, sin * 4.5, 3.3, 1.7, random);
            // des grappes qui pendent
            for (int n = 0; n < 6; n++) {
                double x = cos * 4.5 + random.nextInt(5) - 2, z = sin * 4.5 + random.nextInt(5) - 2;
                for (int down = 3; down >= 1 + random.nextInt(3); down--) b.leaf(x, h + down, z);
            }
        }
        b.blob(0, h + 4, 0, 3.2, 2.1, random);
    }

    private static void palm(Brush b, RandomSource random) {
        int h = 8 + random.nextInt(5);
        double a = random.nextDouble() * Math.PI * 2, lean = 2.5 + random.nextDouble() * 2;
        double cos = Math.cos(a), sin = Math.sin(a), x = 0, z = 0;
        for (int y = 0; y <= h; y++) {
            double k = y / (double) h;
            x = cos * lean * k * k;
            z = sin * lean * k * k;
            b.log(x, y, z);
        }
        for (int i = 0; i < 6; i++) {
            double f = a + i * Math.PI / 3, fx = Math.cos(f), fz = Math.sin(f);
            for (int s = 1; s <= 6; s++) {
                double up = s <= 2 ? 1 : s <= 4 ? 1 - (s - 2) * 0.5 : -(s - 4);
                b.leaf(x + fx * s, h + up, z + fz * s);
                if (s >= 2 && s <= 4) {
                    b.leaf(x + fx * s - fz * 0.8, h + up, z + fz * s + fx * 0.8);
                    b.leaf(x + fx * s + fz * 0.8, h + up, z + fz * s - fx * 0.8);
                }
            }
        }
        b.blob(x, h + 1, z, 1.6, 1, random);
    }

    private static void willow(Brush b, RandomSource random) {
        int h = 5 + random.nextInt(3);
        for (int y = 0; y <= h; y++) b.log(0, y, 0);
        for (int x = -5; x <= 5; x++) {
            for (int z = -5; z <= 5; z++) {
                double d = Math.sqrt(x * x + z * z);
                if (d > 4.6) continue;
                double top = h + 2.6 - d * d / 8;
                b.leaf(x, top, z);
                b.leaf(x, top - 1, z);
                if (d > 2.6 && random.nextFloat() < 0.55F) {
                    for (int down = 2; down <= 2 + random.nextInt(4); down++) b.leaf(x, top - down, z);
                }
            }
        }
    }

    private static void parasol(Brush b, RandomSource random) {
        int h = 6 + random.nextInt(3);
        double a = random.nextDouble() * Math.PI * 2, x = Math.cos(a) * 2.5, z = Math.sin(a) * 2.5;
        for (int y = 0; y < h / 2; y++) b.log(0, y, 0);
        b.line(0, h / 2, 0, x, h, z);
        disc(b, x, h + 1, z, 4.6);
        disc(b, x, h + 2, z, 2.6);
        b.line(0, h / 2, 0, -x, h - 2, -z);
        disc(b, -x, h - 1, -z, 3);
    }

    private static void disc(Brush b, double cx, double y, double cz, double radius) {
        int w = (int) Math.ceil(radius);
        for (int x = -w; x <= w; x++) {
            for (int z = -w; z <= w; z++) if (x * x + z * z <= radius * radius) b.leaf(cx + x, y, cz + z);
        }
    }

    private static void mushroom(Brush b, RandomSource random) {
        int h = 5 + random.nextInt(8);
        boolean thick = h > 9;
        for (int y = 0; y <= h; y++) {
            b.log(0, y, 0);
            if (thick) {
                b.log(1, y, 0);
                b.log(0, y, 1);
                b.log(1, y, 1);
            }
        }
        double mid = thick ? 0.5 : 0, r = 3.2 + random.nextInt(3) + (thick ? 1 : 0), tall = r * 0.7;
        int w = (int) Math.ceil(r) + 1;
        for (int y = -1; y <= tall; y++) {
            double out = r * Math.sqrt(Math.max(0, 1 - Math.pow(Math.max(0, y) / (tall + 0.6), 2)));
            boolean top = y >= tall - 1.2;
            for (int x = -w; x <= w; x++) {
                for (int z = -w; z <= w; z++) {
                    double d = Math.hypot(x - mid, z - mid);
                    if (d <= out && (top || d > out - 1.5)) b.leaf(x, h + y, z);
                }
            }
        }
    }

    private static void lollipop(Brush b, RandomSource random) {
        int h = 5 + random.nextInt(5);
        double r = 2.4 + random.nextDouble() * 1.4;
        for (int y = 0; y <= h; y++) b.log(0, y, 0);
        b.blob(0, h + r, 0, r + 0.3, r + 0.3, random);
    }

    private static void crystal(Brush b, RandomSource random) {
        int spikes = 3 + random.nextInt(3);
        for (int i = 0; i < spikes; i++) {
            double x = i == 0 ? 0 : random.nextInt(5) - 2, z = i == 0 ? 0 : random.nextInt(5) - 2;
            double tx = i == 0 ? 0 : x * 0.18, tz = i == 0 ? 0 : z * 0.18;
            int len = (i == 0 ? 9 : 4) + random.nextInt(6);
            for (int t = 0; t <= len; t++) {
                double radius = 1.5 * (1 - t / (double) len) + 0.2;
                for (int u = -1; u <= 1; u++) {
                    for (int v = -1; v <= 1; v++) {
                        if (u * u + v * v <= radius * radius) b.leaf(x + tx * t + u, t, z + tz * t + v);
                    }
                }
                if (t < len * 0.4) b.log(x + tx * t, t, z + tz * t);
            }
        }
    }

    private static void dead(Brush b, RandomSource random) {
        int h = 5 + random.nextInt(5);
        for (int y = 0; y <= h; y++) b.log(0, y, 0);
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 4; i++) {
            double a = turn + i * 1.7, far = 2 + random.nextInt(3);
            int from = 2 + random.nextInt(h - 1);
            double x = Math.cos(a) * far, z = Math.sin(a) * far;
            b.line(0, from, 0, x, from + 1 + random.nextInt(3), z);
            // une lueur au bout de certaines branches
            if (random.nextFloat() < 0.6F) b.leaf(x, from, z);
            if (random.nextFloat() < 0.4F) b.leaf(x, from + 4, z);
        }
        b.leaf(0, h + 1, 0);
    }

    private static void bamboo(Brush b, RandomSource random) {
        int stalks = 3 + random.nextInt(3);
        for (int i = 0; i < stalks; i++) {
            int x = i == 0 ? 0 : random.nextInt(7) - 3, z = i == 0 ? 0 : random.nextInt(7) - 3;
            // chaque tige part du sol
            if (b.level().getBlockState(b.at(x, -1, z)).isAir()) continue;
            int h = 7 + random.nextInt(9);
            for (int y = 0; y < h; y++) b.log(x, y, z);
            b.blob(x, h, z, 1.8, 1.2, random);
            b.leaf(x, h + 2, z);
            for (int n = 0; n < 3; n++) {
                int y = 3 + random.nextInt(h - 3);
                b.leaf(x + random.nextInt(3) - 1, y, z + random.nextInt(3) - 1);
            }
        }
    }

    private static void fern(Brush b, RandomSource random) {
        int h = 4 + random.nextInt(4);
        for (int y = 0; y <= h; y++) b.log(0, y, 0);
        double turn = random.nextDouble() * Math.PI;
        double[] rise = {1, 2, 2, 1, 0, -1};
        for (int i = 0; i < 8; i++) {
            double a = turn + i * Math.PI / 4, cos = Math.cos(a), sin = Math.sin(a);
            for (int s = 1; s <= 6; s++) {
                b.leaf(cos * s, h + rise[s - 1], sin * s);
                if (s == 3 || s == 4) b.leaf(cos * s - sin, h + rise[s - 1], sin * s + cos);
            }
        }
        b.leaf(0, h + 1, 0);
        b.leaf(0, h + 2, 0);
    }

    private static void lightning(Brush b, RandomSource random) {
        int h = 9 + random.nextInt(6);
        double x = 0, side = random.nextBoolean() ? 1.6 : -1.6;
        for (int y = 0; y < h; y += 3) {
            double next = x + side;
            b.line(x, y, 0, next, y + 3, 0);
            if (y >= 3) {
                double a = random.nextDouble() * Math.PI * 2, bx = next + Math.cos(a) * 3.5, bz = Math.sin(a) * 3.5;
                b.line(next, y + 3, 0, bx, y + 2, bz);
                b.blob(bx, y + 3, bz, 1.7, 1.4, random);
            }
            x = next;
            side = -side;
        }
        b.blob(x, h + 2, 0, 2.4, 2, random);
    }

    private static void coral(Brush b, RandomSource random) {
        b.log(0, 0, 0);
        b.log(0, 1, 0);
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 5; i++) {
            double a = turn + i * 1.26, far = 1.5 + random.nextDouble() * 2;
            double x = Math.cos(a) * far, z = Math.sin(a) * far, y = 3 + random.nextInt(4);
            branch(b, 0, 1, 0, x, y, z);
            double fx = x * 1.6 + random.nextInt(3) - 1, fz = z * 1.6 + random.nextInt(3) - 1;
            branch(b, x, y, z, fx, y + 2 + random.nextInt(3), fz);
            b.blob(x, y + 1, z, 1.2, 1, random);
        }
    }

    private static void branch(Brush b, double x, double y, double z, double tx, double ty, double tz) {
        for (int i = 0; i <= 5; i++) {
            double k = i / 5.0;
            b.leaf(x + (tx - x) * k, y + (ty - y) * k, z + (tz - z) * k);
        }
    }

    private static void amethyst(Brush b, RandomSource random) {
        for (int i = 0; i < 4; i++) {
            int x = i == 0 ? 0 : random.nextInt(3) - 1, z = i == 0 ? 0 : random.nextInt(3) - 1;
            int h = 2 + random.nextInt(4);
            for (int y = 0; y < h; y++) b.log(x, y, z);
        }
        b.leaf(2, 0, 0);
        b.leaf(-2, 0, 1);
    }

    /** La carcasse d'un tres grand animal. */
    private static void skeleton(Brush b, RandomSource random) {
        for (int x = -6; x <= 6; x++) b.log(x, 0, 0, Direction.Axis.X);
        for (int x = -5; x <= 3; x += 2) {
            for (int side = -1; side <= 1; side += 2) {
                b.log(x, 0, side, Direction.Axis.Z);
                b.log(x, 0, side * 2, Direction.Axis.Z);
                for (int y = 1; y <= 3; y++) b.log(x, y, side * 3);
                b.log(x, 4, side * 2, Direction.Axis.Z);
            }
        }
        for (int x = 7; x <= 9; x++) {
            for (int z = -1; z <= 1; z++) {
                b.log(x, 0, z);
                if (x < 9 || z == 0) b.log(x, 1, z);
            }
        }
        b.line(-7, 0, 0, -10, 0, 2);
    }
}
