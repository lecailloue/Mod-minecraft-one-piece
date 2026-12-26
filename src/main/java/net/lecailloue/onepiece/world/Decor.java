package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.BambooStalkBlock;
import net.minecraft.world.level.block.BarrelBlock;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.CocoaBlock;
import net.minecraft.world.level.block.SeaPickleBlock;
import net.minecraft.world.level.block.TurtleEggBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BambooLeaves;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.FeatureConfiguration;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Le decor detaille d'une ile, chunk par chunk : falaises rocheuses, taches de sol, arbres, rochers, troncs couches,
 * puis tapis, herbes et fleurs. Ce qu'il faut poser est decrit dans onepiece_decor.json (voir tools/details.py).
 */
public final class Decor extends Feature<Decor.Config> {
    public record Config(String island) implements FeatureConfiguration {
        public static final Codec<Config> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                Codec.STRING.fieldOf("island").forGetter(Config::island)).apply(instance, Config::new));
    }

    private record Pick(String block, int weight) {}

    private record Tree(String shape, String log, List<String> leaves, int tries, double chance, int spacing, int min, int max) {}

    private record Palette(String soil, List<String> soils, List<String> rocks, List<String> slabs, String vine,
                           List<Pick> open, List<Pick> under, List<Pick> meadow, double openDensity, double underDensity,
                           double meadowDensity, double meadowCut, List<Tree> trees, double boulders, double fallen,
                           int cliff, Set<String> foliage) {}

    private static final Map<String, Palette> PALETTES = new HashMap<>();

    public Decor() { super(Config.CODEC); }

    // ------------------------------------------------------------------ lecture du fichier

    static JsonObject file() {
        try (var in = Decor.class.getResourceAsStream("/onepiece_decor.json")) {
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_decor.json illisible", e);
        }
    }

    private static List<String> strings(JsonArray array) {
        return array.asList().stream().map(JsonElement::getAsString).toList();
    }

    private static List<Pick> picks(JsonArray array) {
        return array.asList().stream()
                .map(e -> new Pick(e.getAsJsonArray().get(0).getAsString(), e.getAsJsonArray().get(1).getAsInt())).toList();
    }

    private static synchronized Palette palette(String key) {
        if (PALETTES.isEmpty()) {
            for (var entry : file().getAsJsonObject("islands").entrySet()) {
                JsonObject o = entry.getValue().getAsJsonObject(), cover = o.getAsJsonObject("cover");
                List<Tree> trees = new ArrayList<>();
                Set<String> foliage = new HashSet<>();
                for (JsonElement element : o.getAsJsonArray("trees")) {
                    JsonObject t = element.getAsJsonObject();
                    Tree tree = new Tree(t.get("shape").getAsString(), t.get("log").getAsString(), strings(t.getAsJsonArray("leaves")),
                            t.get("tries").getAsInt(), t.get("chance").getAsDouble(), t.get("spacing").getAsInt(),
                            t.get("min").getAsInt(), t.get("max").getAsInt());
                    trees.add(tree);
                    if (!tree.shape().equals("aiguille")) {
                        foliage.add(tree.log());
                        foliage.addAll(tree.leaves());
                    }
                }
                PALETTES.put(entry.getKey(), new Palette(o.get("soil").getAsString(), strings(o.getAsJsonArray("soils")),
                        strings(o.getAsJsonArray("rocks")), strings(o.getAsJsonArray("slabs")), o.get("vine").getAsString(),
                        picks(cover.getAsJsonArray("open")), picks(cover.getAsJsonArray("under")), picks(cover.getAsJsonArray("meadow")),
                        cover.get("open_density").getAsDouble(), cover.get("under_density").getAsDouble(),
                        cover.get("meadow_density").getAsDouble(), cover.get("meadow_cut").getAsDouble(), trees,
                        o.get("boulders").getAsDouble(), o.get("fallen").getAsDouble(), o.get("cliff").getAsInt(), foliage));
            }
        }
        return PALETTES.get(key);
    }

    // ------------------------------------------------------------------ hasard reproductible

    private static int hash(int x, int z, int salt) {
        int h = x * 374761393 + z * 668265263 + salt * 144665;
        h = (h ^ (h >>> 13)) * 1274126177;
        return h ^ (h >>> 16);
    }

    private static double rnd(int x, int z, int salt) { return ((hash(x, z, salt) >>> 8) & 0xFFFF) / 65536.0; }

    private static double noise(double x, double z, int seed) {
        int x0 = (int) Math.floor(x), z0 = (int) Math.floor(z);
        double fx = x - x0, fz = z - z0;
        fx = fx * fx * (3 - 2 * fx);
        fz = fz * fz * (3 - 2 * fz);
        double a = rnd(x0, z0, seed), b = rnd(x0 + 1, z0, seed), c = rnd(x0, z0 + 1, seed), d = rnd(x0 + 1, z0 + 1, seed);
        return ((a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz) * 2 - 1;
    }

    private static Block block(String name) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, name));
    }

    private static BlockState state(String name) {
        BlockState state = block(name).defaultBlockState();
        return state.getBlock() instanceof LeavesBlock ? state.setValue(LeavesBlock.PERSISTENT, true) : state;
    }

    @Override
    public boolean place(FeaturePlaceContext<Config> context) {
        String key = context.config().island();
        Palette palette = palette(key);
        if (palette == null) return false;
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        ResourceKey<Biome> biome = ResourceKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, key));
        Islands.Island island = Islands.ALL.stream().filter(i -> i.key().equals(key)).findFirst().orElseThrow();
        new Chunk(context.level(), context.random(), palette, island, biome, x0, z0).run();
        return true;
    }

    // ------------------------------------------------------------------ un chunk

    private static final class Chunk {
        private final WorldGenLevel level;
        private final RandomSource random;
        private final Palette palette;
        private final Islands.Island island;
        private final ResourceKey<Biome> biome;
        private final int x0, z0;
        private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        /** x, z, rayon du houppier des arbres poses par ce chunk */
        private final List<int[]> trees = new ArrayList<>();

        Chunk(WorldGenLevel level, RandomSource random, Palette palette, Islands.Island island, ResourceKey<Biome> biome,
              int x0, int z0) {
            this.island = island;
            this.level = level;
            this.random = random;
            this.palette = palette;
            this.biome = biome;
            this.x0 = x0;
            this.z0 = z0;
        }

        void run() {
            boolean any = false;
            for (int dx = 0; dx < 16 && !any; dx += 5) {
                for (int dz = 0; dz < 16 && !any; dz += 5) any = mine(x0 + dx, z0 + dz);
            }
            if (!any) return;
            ground();
            for (Tree tree : palette.trees()) plant(tree);
            if (random.nextDouble() < palette.boulders()) boulder();
            if (random.nextDouble() < palette.fallen()) fallenLog();
            cover();
            shore();
        }

        // ---------------------------------------------------- outils

        private boolean reach(int x, int z) { return x >= x0 - 15 && x <= x0 + 30 && z >= z0 - 15 && z <= z0 + 30; }

        private BlockState get(int x, int y, int z) { return level.getBlockState(pos.set(x, y, z)); }

        private void set(int x, int y, int z, BlockState state) {
            if (!reach(x, z) || y <= level.getMinBuildHeight() + 1 || y >= level.getMaxBuildHeight() - 2) return;
            level.setBlock(pos.set(x, y, z), state, 2);
        }

        private static boolean soft(BlockState state) {
            return state.isAir() || state.canBeReplaced() && state.getFluidState().isEmpty();
        }

        /** Le sol sous le feuillage des arbres deja poses. */
        private int groundY(int x, int z) {
            int y = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1;
            for (int i = 0; i < 48; i++) {
                BlockState state = get(x, y, z);
                if (!(state.isAir() || state.is(Blocks.BAMBOO) || state.getBlock() instanceof LeavesBlock || palette.foliage()
                        .contains(BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath()))) break;
                y--;
            }
            return y;
        }

        private boolean mine(int x, int z) {
            return level.getBiome(pos.set(x, 80, z)).is(biome) && !(island.index() == 0 && Town.busy(x, z));
        }

        private boolean soil(BlockState state) { return state.is(BlockTags.DIRT) || state.is(BlockTags.SAND); }

        private static boolean beach(BlockState state) {
            return state.is(Blocks.SAND) || state.is(Blocks.BLACK_CONCRETE_POWDER);
        }

        private boolean dry(int x, int y, int z) { return get(x, y + 1, z).getFluidState().isEmpty(); }

        private int slope(int x, int z, int y) {
            int low = Math.min(Math.min(groundY(x + 1, z), groundY(x - 1, z)), Math.min(groundY(x, z + 1), groundY(x, z - 1)));
            return y - low;
        }

        private String pick(List<Pick> list, int h) {
            int total = 0;
            for (Pick pick : list) total += pick.weight();
            if (total == 0) return null;
            int roll = Math.floorMod(h, total);
            for (Pick pick : list) {
                roll -= pick.weight();
                if (roll < 0) return pick.block();
            }
            return null;
        }

        private String rockAt(int x, int y, int z) {
            List<String> rocks = palette.rocks();
            double n = noise((x + y * 0.3) / 9.0, (z - y * 0.7) / 9.0, 31) + 0.5 * noise(x / 4.0, (z + y * 2) / 4.0, 32);
            int index = (int) Math.floor((n + 1.2) / 2.4 * rocks.size());
            return rocks.get(Math.max(0, Math.min(rocks.size() - 1, index)));
        }

        // ---------------------------------------------------- le sol : taches et falaises

        private void ground() {
            for (int dx = 0; dx < 16; dx++) {
                for (int dz = 0; dz < 16; dz++) {
                    int x = x0 + dx, z = z0 + dz;
                    if (!mine(x, z)) continue;
                    int y = groundY(x, z);
                    BlockState top = get(x, y, z);
                    // ni la plage ni le fond de la mer
                    boolean isle = (top.is(BlockTags.DIRT) || top.is(block(palette.soil()))) && y >= Terrain.SEA;
                    int slope = slope(x, z, y);
                    if (!palette.rocks().isEmpty() && slope >= palette.cliff() && y > Terrain.SEA - 3) {
                        for (int d = 0; d <= Math.min(slope, 14); d++) {
                            BlockState there = get(x, y - d, z);
                            if (there.isAir() || !there.getFluidState().isEmpty()) continue;
                            set(x, y - d, z, state(rockAt(x, y - d, z)));
                        }
                        // une liane qui pend au bord
                        if (!palette.vine().isEmpty() && rnd(x, z, 41) < 0.3) hang(x, y, z, 2 + (int) (rnd(x, z, 42) * 5));
                        continue;
                    }
                    if (!isle) continue;
                    // des taches de sols differents
                    // le bord des taches est mouchete plutot que net
                    double n = noise(x / 14.0, z / 14.0, 7) + 0.45 * noise(x / 5.0, z / 5.0, 8) + 0.34 * (rnd(x, z, 10) - 0.5);
                    List<String> soils = palette.soils();
                    if (soils.size() > 0 && n > 0.22) set(x, y, z, state(soils.get(0)));
                    else if (soils.size() > 1 && n < -0.34) set(x, y, z, state(soils.get(1)));
                    else if (soils.size() > 2 && noise(x / 9.0, z / 9.0, 9) > 0.55) set(x, y, z, state(soils.get(2)));
                    // des demi-blocs au pied des marches pour adoucir le relief
                    if (!palette.slabs().isEmpty() && slope <= 0 && rnd(x, z, 43) < 0.07 && dry(x, y, z)
                            && (groundY(x + 1, z) > y || groundY(x - 1, z) > y || groundY(x, z + 1) > y || groundY(x, z - 1) > y)
                            && get(x, y + 1, z).isAir()) {
                        set(x, y + 1, z, state(palette.slabs().get((int) (rnd(x, z, 44) * palette.slabs().size()))));
                    }
                }
            }
        }

        private void hang(int x, int y, int z, int length) {
            for (Direction side : Direction.Plane.HORIZONTAL) {
                int sx = x + side.getStepX(), sz = z + side.getStepZ();
                if (!get(sx, y - 1, sz).isAir()) continue;
                for (int i = 1; i <= length && get(sx, y - i, sz).isAir(); i++) set(sx, y - i, sz, state(palette.vine()));
                return;
            }
        }

        // ---------------------------------------------------- la plage

        private boolean water(int x, int z) { return groundY(x, z) < Terrain.SEA; }

        private boolean land(int x, int z) {
            int y = groundY(x, z);
            return y > Terrain.SEA && get(x, y, z).is(BlockTags.DIRT);
        }

        /** Distance (jusqu'a max) a l'eau ou a la terre ferme la plus proche, a partir de listes de colonnes deja relevees. */
        private static int nearest(boolean[][] map, int ix, int iz, int max) {
            for (int d = 0; d <= max; d++) {
                for (int a = -d; a <= d; a++) {
                    for (int b = -d; b <= d; b++) {
                        if (Math.max(Math.abs(a), Math.abs(b)) != d) continue;
                        int px = ix + a, pz = iz + b;
                        if (px >= 0 && pz >= 0 && px < map.length && pz < map[0].length && map[px][pz]) return d;
                    }
                }
            }
            return max + 1;
        }

        private boolean sandTop(int x, int y, int z) { return beach(get(x, y, z)) && get(x, y + 1, z).isAir(); }

        /** Plages : eau peu profonde, sable mouille, dunes herbeuses, palmiers, bois flotte, rochers, oeufs de tortue, campements... */
        private void shore() {
            final int pad = 7, size = 16 + pad * 2;
            boolean[][] sea = new boolean[size][size], soil = new boolean[size][size];
            for (int i = 0; i < size; i++) {
                for (int j = 0; j < size; j++) {
                    int x = x0 - pad + i, z = z0 - pad + j;
                    if (!reach(x, z)) continue;
                    sea[i][j] = water(x, z);
                    soil[i][j] = !sea[i][j] && land(x, z);
                }
            }
            boolean black = false;
            List<int[]> sand = new ArrayList<>();
            for (int dx = 0; dx < 16; dx++) {
                for (int dz = 0; dz < 16; dz++) {
                    int x = x0 + dx, z = z0 + dz;
                    if (!mine(x, z)) continue;
                    int y = groundY(x, z);
                    if (y < Terrain.SEA || y > Terrain.SEA + 4 || !sandTop(x, y, z)) continue;
                    black |= get(x, y, z).is(Blocks.BLACK_CONCRETE_POWDER);
                    sand.add(new int[] {x, y, z, nearest(sea, dx + pad, dz + pad, 8), nearest(soil, dx + pad, dz + pad, 8)});
                }
            }
            if (sand.size() < 10) return;
            // 1. le bord de l'eau : sable mouille (gravier, argile), et dans l'eau peu profonde des cornichons de mer et du corail
            for (int[] c : sand) {
                int x = c[0], y = c[1], z = c[2];
                if (c[3] <= 1 && rnd(x, z, 61) < 0.22 && !black) set(x, y, z, rnd(x, z, 62) < 0.55 ? Blocks.GRAVEL.defaultBlockState() : Blocks.CLAY.defaultBlockState());
            }
            for (int dx = -3; dx < 19; dx++) {
                for (int dz = -3; dz < 19; dz++) {
                    int x = x0 + dx, z = z0 + dz;
                    if (!reach(x, z) || !mine(x, z) || !water(x, z)) continue;
                    int y = groundY(x, z);
                    if (y < Terrain.SEA - 4 || nearest(soil, dx + pad, dz + pad, 4) > 4 || !get(x, y + 1, z).is(Blocks.WATER)) continue;
                    double r = rnd(x, z, 63);
                    if (r < 0.035) {
                        set(x, y + 1, z, Blocks.SEA_PICKLE.defaultBlockState().setValue(SeaPickleBlock.PICKLES, 1 + random.nextInt(4)));
                    } else if (r < 0.06 && get(x, y + 2, z).is(Blocks.WATER)) {
                        Block[] fans = {Blocks.TUBE_CORAL_FAN, Blocks.BRAIN_CORAL_FAN, Blocks.BUBBLE_CORAL_FAN, Blocks.FIRE_CORAL_FAN, Blocks.HORN_CORAL_FAN};
                        set(x, y + 1, z, fans[random.nextInt(fans.length)].defaultBlockState());
                    } else if (r < 0.14) {
                        set(x, y + 1, z, Blocks.SEAGRASS.defaultBlockState());
                    }
                }
            }
            // 2. le haut de la plage : des dunes herbeuses et des buissons secs
            for (int[] c : sand) {
                int x = c[0], y = c[1], z = c[2];
                if (!black && c[4] <= 2 && rnd(x, z, 64) < 0.55 - c[4] * 0.15) {
                    set(x, y, z, Blocks.GRASS_BLOCK.defaultBlockState());
                    double r = rnd(x, z, 65);
                    if (r < 0.55) set(x, y + 1, z, Blocks.SHORT_GRASS.defaultBlockState());
                    else if (r < 0.62 && get(x, y + 2, z).isAir()) {
                        set(x, y + 1, z, Blocks.TALL_GRASS.defaultBlockState().setValue(DoublePlantBlock.HALF, DoubleBlockHalf.LOWER));
                        set(x, y + 2, z, Blocks.TALL_GRASS.defaultBlockState().setValue(DoublePlantBlock.HALF, DoubleBlockHalf.UPPER));
                    }
                } else if (c[3] >= 3 && rnd(x, z, 66) < 0.02) {
                    set(x, y + 1, z, Blocks.DEAD_BUSH.defaultBlockState());
                }
            }
            // 3. de quoi occuper la plage
            for (int attempt = 0; attempt < 5; attempt++) {
                if (random.nextDouble() > 0.5) continue;
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] < 3 || c[3] > 7 || !far(c[0], c[2], 8) || !sandTop(c[0], c[1], c[2])) continue;
                palm(c[0], c[1], c[2]);
                trees.add(new int[] {c[0], c[2], 3});
            }
            for (int attempt = 0; attempt < 3; attempt++) {
                if (random.nextDouble() > 0.4) continue;
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] < 2) continue;
                driftwood(c[0], c[1], c[2]);
            }
            for (int attempt = 0; attempt < 3; attempt++) {
                if (random.nextDouble() > 0.45) continue;
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] >= 2 && sandTop(c[0], c[1], c[2])) rocks(c[0], c[1], c[2]);
            }
            if (random.nextDouble() < 0.3) {
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] >= 1 && c[3] <= 3) {
                    for (int i = 0; i < 1 + random.nextInt(2); i++) {
                        int x = c[0] + random.nextInt(3) - 1, z = c[2] + random.nextInt(3) - 1;
                        int y = groundY(x, z);
                        if (sandTop(x, y, z)) set(x, y + 1, z, Blocks.TURTLE_EGG.defaultBlockState().setValue(TurtleEggBlock.EGGS, 1 + random.nextInt(4)));
                    }
                }
            }
            if (random.nextDouble() < 0.1) {
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] >= 3) campfire(c[0], c[1], c[2]);
            }
            if (random.nextDouble() < 0.08) {
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] >= 2) sandcastle(c[0], c[1], c[2]);
            }
            if (random.nextDouble() < 0.16) {
                int[] c = sand.get(random.nextInt(sand.size()));
                if (c[3] >= 2 && sandTop(c[0], c[1], c[2])) {
                    set(c[0], c[1] + 1, c[2], Blocks.BARREL.defaultBlockState().setValue(BarrelBlock.FACING, random.nextBoolean() ? Direction.UP : Direction.Plane.HORIZONTAL.getRandomDirection(random)));
                }
            }
        }

        private static final int[][] FROND = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

        /** Un palmier : tronc penche, couronne de palmes retombantes, quelques noix de coco. */
        private void palm(int x, int y, int z) {
            int height = 6 + random.nextInt(4);
            double angle = random.nextDouble() * Math.PI * 2, bend = 1.2 + 2.2 * random.nextDouble();
            BlockState log = Blocks.JUNGLE_LOG.defaultBlockState();
            BlockState leaf = Blocks.JUNGLE_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
            int px = x, pz = z;
            for (int k = 1; k <= height; k++) {
                double f = k / (double) height;
                int tx = x + (int) Math.round(Math.cos(angle) * bend * f * f), tz = z + (int) Math.round(Math.sin(angle) * bend * f * f);
                if (tx != px && tz != pz) put(px, y + k, tz, log);
                put(tx, y + k, tz, log);
                px = tx;
                pz = tz;
            }
            int top = y + height;
            put(px, top + 1, pz, leaf);
            for (int[] d : FROND) {
                for (int i = 1; i <= 4; i++) {
                    int drop = i <= 2 ? 0 : i == 3 ? -1 : -2;
                    put(px + d[0] * i, top + drop, pz + d[1] * i, leaf);
                    if (i <= 2) put(px + d[0] * i, top + 1, pz + d[1] * i, leaf);
                }
            }
            for (int i = 0; i < 2; i++) {
                Direction side = Direction.Plane.HORIZONTAL.getRandomDirection(random);
                int cx = px + side.getStepX(), cz = pz + side.getStepZ();
                if (get(cx, top - 1, cz).isAir()) {
                    set(cx, top - 1, cz, Blocks.COCOA.defaultBlockState().setValue(CocoaBlock.AGE, 2).setValue(CocoaBlock.FACING, side.getOpposite()));
                }
            }
        }

        private void put(int x, int y, int z, BlockState state) {
            BlockState there = get(x, y, z);
            if (soft(there) || there.getBlock() instanceof LeavesBlock && !(state.getBlock() instanceof LeavesBlock)) set(x, y, z, state);
        }

        /** Des troncs rejetes par la mer. */
        private void driftwood(int x, int y, int z) {
            Block[] woods = {Blocks.OAK_LOG, Blocks.SPRUCE_LOG, Blocks.DARK_OAK_LOG, Blocks.STRIPPED_OAK_LOG, Blocks.BIRCH_LOG};
            BlockState wood = woods[random.nextInt(woods.length)].defaultBlockState();
            boolean alongX = random.nextBoolean();
            int length = 2 + random.nextInt(4);
            for (int i = 0; i < length; i++) {
                int bx = alongX ? x + i : x, bz = alongX ? z : z + i;
                int by = groundY(bx, bz);
                if (!sandTop(bx, by, bz) || random.nextInt(7) == 0) continue;
                set(bx, by + 1, bz, wood.setValue(RotatedPillarBlock.AXIS, alongX ? Direction.Axis.X : Direction.Axis.Z));
            }
            // une branche cassee
            int by = groundY(x, z);
            if (random.nextBoolean() && sandTop(x, by, z + 1) && get(x, by + 1, z + 1).isAir()) set(x, by + 1, z + 1, Blocks.OAK_FENCE.defaultBlockState());
        }

        private void rocks(int x, int y, int z) {
            Block[] stones = {Blocks.COBBLESTONE, Blocks.STONE, Blocks.MOSSY_COBBLESTONE, Blocks.ANDESITE, Blocks.TUFF};
            Block[] slabs = {Blocks.COBBLESTONE_SLAB, Blocks.STONE_SLAB, Blocks.MOSSY_COBBLESTONE_SLAB, Blocks.ANDESITE_SLAB};
            int count = 2 + random.nextInt(4);
            for (int i = 0; i < count; i++) {
                int bx = x + random.nextInt(3) - 1, bz = z + random.nextInt(3) - 1;
                int by = groundY(bx, bz);
                if (!sandTop(bx, by, bz) || Math.abs(by - y) > 1) continue;
                if (i < 2 || random.nextBoolean()) {
                    set(bx, by + 1, bz, stones[random.nextInt(stones.length)].defaultBlockState());
                    if (i == 0 && random.nextInt(3) == 0) set(bx, by + 2, bz, slabs[random.nextInt(slabs.length)].defaultBlockState());
                } else {
                    set(bx, by + 1, bz, slabs[random.nextInt(slabs.length)].defaultBlockState());
                }
            }
        }

        /** Un feu de camp eteint, des troncs pour s'asseoir, un tonneau. */
        private void campfire(int x, int y, int z) {
            for (int a = -3; a <= 3; a++) {
                for (int b = -3; b <= 3; b++) {
                    int gy = groundY(x + a, z + b);
                    if (!sandTop(x + a, gy, z + b) || Math.abs(gy - y) > 1) return;
                }
            }
            set(x, y + 1, z, Blocks.CAMPFIRE.defaultBlockState().setValue(CampfireBlock.LIT, false));
            set(x, y, z, Blocks.COARSE_DIRT.defaultBlockState());
            for (int[] d : new int[][] {{2, 0}, {-2, 0}, {0, 2}, {0, -2}}) {
                if (random.nextInt(4) == 0) continue;
                set(x + d[0], y + 1, z + d[1], Blocks.SPRUCE_LOG.defaultBlockState()
                        .setValue(RotatedPillarBlock.AXIS, d[0] != 0 ? Direction.Axis.Z : Direction.Axis.X));
            }
            set(x + 3, y + 1, z - 2, Blocks.BARREL.defaultBlockState().setValue(BarrelBlock.FACING, Direction.UP));
        }

        /** Un chateau de sable, avec son drapeau. */
        private void sandcastle(int x, int y, int z) {
            for (int a = -2; a <= 2; a++) {
                for (int b = -2; b <= 2; b++) {
                    int gy = groundY(x + a, z + b);
                    if (!sandTop(x + a, gy, z + b) || gy != y) return;
                }
            }
            for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) set(x + a, y + 1, z + b, Blocks.SANDSTONE.defaultBlockState());
            for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) set(x + a, y + 2, z + b, Blocks.CUT_SANDSTONE.defaultBlockState());
            set(x, y + 2, z, Blocks.CHISELED_SANDSTONE.defaultBlockState());
            set(x, y + 3, z, Blocks.OAK_FENCE.defaultBlockState());
            set(x, y + 4, z, Blocks.RED_WOOL.defaultBlockState());
        }

        // ---------------------------------------------------- les arbres

        private void plant(Tree tree) {
            for (int attempt = 0; attempt < tree.tries(); attempt++) {
                if (random.nextDouble() > tree.chance()) continue;
                int x = x0 + 1 + random.nextInt(14), z = z0 + 1 + random.nextInt(14);
                if (!mine(x, z) || !far(x, z, tree.spacing())) continue;
                int y = groundY(x, z);
                BlockState ground = get(x, y, z);
                if (beach(ground)) continue;
                boolean rocky = tree.shape().equals("aiguille") || tree.shape().equals("glace");
                if (!(soil(ground) || rocky && ground.isSolid()) || !dry(x, y, z) || !soft(get(x, y + 1, z))) continue;
                if (slope(x, z, y) > 3) continue;
                int height = tree.min() + random.nextInt(tree.max() - tree.min() + 1);
                int radius = new Brush(tree, x, y + 1, z).draw(height);
                if (radius > 0) trees.add(new int[] {x, z, radius});
            }
        }

        private boolean far(int x, int z, int distance) {
            for (int[] t : trees) {
                if (Math.hypot(t[0] - x, t[1] - z) < distance * 0.75) return false;
            }
            return true;
        }

        /** Dessine un arbre : troncs, puis feuillages qui ne recouvrent rien de solide. */
        private final class Brush {
            private final Tree tree;
            private final int x, y, z;
            private final BlockState log;
            private final BlockState main;

            Brush(Tree tree, int x, int y, int z) {
                this.tree = tree;
                this.x = x;
                this.y = y;
                this.z = z;
                this.log = state(tree.log());
                // la couleur dominante de cet arbre-ci
                this.main = state(tree.leaves().get(0));
            }

            private BlockState leaf(int i) { return state(tree.leaves().get(Math.min(i, tree.leaves().size() - 1))); }

            private void log(double px, double py, double pz, Direction.Axis axis) {
                int bx = (int) Math.floor(px + 0.5), by = (int) Math.floor(py + 0.5), bz = (int) Math.floor(pz + 0.5);
                BlockState there = get(bx, by, bz);
                if (!soft(there) && !(there.getBlock() instanceof LeavesBlock) && !(by < y && soil(there))) return;
                set(bx, by, bz, log.hasProperty(RotatedPillarBlock.AXIS) ? log.setValue(RotatedPillarBlock.AXIS, axis) : log);
            }

            private void log(double px, double py, double pz) { log(px, py, pz, Direction.Axis.Y); }

            private void put(int bx, int by, int bz, BlockState state) {
                if (soft(get(bx, by, bz))) set(bx, by, bz, state);
            }

            private void branch(double px, double py, double pz, double tx, double ty, double tz) {
                double dx = tx - px, dy = ty - py, dz = tz - pz;
                int steps = (int) Math.ceil(Math.max(Math.abs(dx), Math.max(Math.abs(dy), Math.abs(dz))));
                Direction.Axis axis = Math.abs(dy) >= Math.max(Math.abs(dx), Math.abs(dz)) ? Direction.Axis.Y
                        : Math.abs(dx) > Math.abs(dz) ? Direction.Axis.X : Direction.Axis.Z;
                for (int i = 0; i <= steps; i++) {
                    double k = steps == 0 ? 0 : i / (double) steps;
                    log(px + dx * k, py + dy * k, pz + dz * k, axis);
                }
            }

            /** Une masse de feuilles aux bords irreguliers, avec quelques touches des autres couleurs. */
            private void blob(double cx, double cy, double cz, double wide, double high, BlockState state) {
                int w = (int) Math.ceil(wide) + 1, h = (int) Math.ceil(high) + 1;
                int bx0 = (int) Math.floor(cx + 0.5), by0 = (int) Math.floor(cy + 0.5), bz0 = (int) Math.floor(cz + 0.5);
                for (int i = -w; i <= w; i++) {
                    for (int j = -h; j <= h; j++) {
                        for (int k = -w; k <= w; k++) {
                            int bx = bx0 + i, by = by0 + j, bz = bz0 + k;
                            double e = ((bx - cx) * (bx - cx) + (bz - cz) * (bz - cz)) / (wide * wide)
                                    + (by - cy) * (by - cy) / (high * high) + 0.34 * noise(bx / 1.9 + by * 0.7, bz / 1.9 - by * 0.4, 23);
                            if (e >= 1) continue;
                            BlockState chosen = state;
                            if (tree.leaves().size() > 1 && rnd(bx * 31 + by, bz, 24) < 0.14) {
                                chosen = leaf(1 + (hash(bx, bz + by, 25) >>> 9) % (tree.leaves().size() - 1));
                            }
                            put(bx, by, bz, chosen);
                        }
                    }
                }
            }

            private void vines(double cx, double cy, double cz, double radius, int count) {
                if (palette.vine().isEmpty()) return;
                for (int i = 0; i < count; i++) {
                    double a = random.nextDouble() * Math.PI * 2, r = radius * (0.5 + 0.5 * random.nextDouble());
                    int bx = (int) Math.floor(cx + Math.cos(a) * r + 0.5), bz = (int) Math.floor(cz + Math.sin(a) * r + 0.5);
                    int by = (int) cy;
                    while (by > cy - 4 && get(bx, by, bz).isAir()) by--;
                    if (!(get(bx, by, bz).getBlock() instanceof LeavesBlock)) continue;
                    while (by > cy - 6 && get(bx, by, bz).getBlock() instanceof LeavesBlock) by--;
                    for (int j = 0; j < 2 + random.nextInt(4) && get(bx, by - j, bz).isAir(); j++) {
                        set(bx, by - j, bz, state(palette.vine()));
                    }
                }
            }

            private void roots(int count, int length) {
                double turn = random.nextDouble() * Math.PI;
                for (int i = 0; i < count; i++) {
                    double a = turn + i * Math.PI * 2 / count;
                    for (int k = 1; k <= length; k++) {
                        double px = x + 0.5 + Math.cos(a) * (k + 0.4), pz = z + 0.5 + Math.sin(a) * (k + 0.4);
                        log(px, y + (length - k) - 1, pz);
                        log(px, y + (length - k) - 2, pz);
                    }
                }
            }

            /** Renvoie le rayon du houppier. */
            int draw(int height) {
                return switch (tree.shape()) {
                    case "rond" -> round(height);
                    case "buisson" -> bush(height);
                    case "cerisier" -> cherry(height);
                    case "etage" -> tiers(height);
                    case "jungle" -> jungle(height);
                    case "champignon" -> mushroom(height);
                    case "sapin" -> fir(height);
                    case "pastel" -> pastel(height);
                    case "epineux" -> thorny(height);
                    case "cactus" -> cactus(height);
                    case "noueux" -> gnarled(height);
                    case "glace" -> ice(height);
                    case "bambou" -> bamboo(height);
                    case "arbre_bambou" -> bambooTree(height);
                    case "aiguille" -> needle(height);
                    default -> round(height);
                };
            }

            private int round(int h) {
                for (int i = -1; i < h; i++) log(x, y + i, z);
                double r = 1.8 + h * 0.2;
                for (int i = 0; i < 2 + h / 5; i++) {
                    double a = random.nextDouble() * Math.PI * 2, by = y + h * (0.55 + 0.3 * random.nextDouble());
                    double len = 1.5 + random.nextDouble() * (h * 0.22);
                    double tx = x + Math.cos(a) * len, tz = z + Math.sin(a) * len;
                    branch(x, by - 1, z, tx, by + 1, tz);
                    blob(tx, by + 1.5, tz, r * 0.7, r * 0.5, main);
                }
                blob(x, y + h, z, r, r * 0.72, main);
                return (int) Math.ceil(r) + 1;
            }

            private int bush(int h) {
                log(x, y, z);
                double r = 0.9 + h * 0.6 + random.nextDouble() * 0.5;
                blob(x, y + h * 0.3, z, r, 0.8 + h * 0.35, main);
                return (int) Math.ceil(r);
            }

            private int cherry(int h) {
                int lean = random.nextBoolean() ? 1 : -1;
                double tx = x, tz = z;
                for (int i = -1; i < h - 1; i++) {
                    if (i == h / 2) tx += lean;
                    log(tx, y + i, z);
                    if (i < 2) log(tx - lean, y + i, z);
                }
                int arms = 3 + random.nextInt(3);
                double turn = random.nextDouble() * Math.PI * 2;
                for (int i = 0; i < arms; i++) {
                    double a = turn + i * Math.PI * 2 / arms, len = 2.5 + random.nextDouble() * 2.5;
                    double ex = tx + Math.cos(a) * len, ez = tz + Math.sin(a) * len, ey = y + h - 1 + random.nextInt(3);
                    branch(tx, y + h - 3, tz, ex, ey, ez);
                    BlockState tint = i % 3 == 2 ? leaf(1) : main;
                    blob(ex, ey + 0.8, ez, 2.6 + random.nextDouble(), 1.6, tint);
                    vines(ex, ey, ez, 2.5, 1);
                }
                blob(tx, y + h + 1.5, tz, 3.4, 2.1, main);
                return 6;
            }

            /** Un fut droit coiffe de plateaux de feuillage. */
            private int tiers(int h) {
                for (int i = -1; i < h; i++) log(x, y + i, z);
                double r = 2.4 + h * 0.09;
                blob(x, y + h, z, r, 1.3, main);
                blob(x, y + h + 1.4, z, r * 0.55, 0.9, main);
                if (h >= 7) {
                    int plates = 1 + h / 8;
                    for (int i = 0; i < plates; i++) {
                        double a = random.nextDouble() * Math.PI * 2, by = y + h * (0.45 + 0.4 * i / Math.max(1, plates));
                        double ex = x + Math.cos(a) * 3, ez = z + Math.sin(a) * 3;
                        branch(x, by - 1, z, ex, by, ez);
                        blob(ex, by + 0.6, ez, r * 0.62, 0.9, main);
                    }
                }
                if (h > 8) vines(x, y + h - 1, z, r, 4);
                return (int) Math.ceil(r);
            }

            private int jungle(int h) {
                for (int i = -2; i < h; i++) {
                    for (int dx = 0; dx <= 1; dx++) for (int dz = 0; dz <= 1; dz++) log(x + dx, y + i, z + dz);
                }
                if (h > 18) roots(5, 3);
                double cx = x + 0.5, cz = z + 0.5;
                for (int i = 0; i < 3 + h / 9; i++) {
                    double a = random.nextDouble() * Math.PI * 2, by = y + h * (0.45 + 0.45 * random.nextDouble());
                    double len = 3 + random.nextDouble() * 2.5;
                    double ex = cx + Math.cos(a) * len, ez = cz + Math.sin(a) * len;
                    branch(cx, by - 2, cz, ex, by, ez);
                    blob(ex, by + 0.6, ez, 2.6 + random.nextDouble(), 1.3, main);
                    vines(ex, by - 1, ez, 2.5, 3);
                }
                blob(cx, y + h, cz, 4.6 + h * 0.05, 1.8, main);
                blob(cx, y + h + 2, cz, 2.8, 1.3, main);
                vines(cx, y + h - 1, cz, 4.5, 7);
                return 5;
            }

            private int mushroom(int h) {
                BlockState cap = leaf(0), gills = leaf(1);
                double tx = x, tz = z;
                for (int i = -1; i < h; i++) {
                    if (i == (int) (h * 0.6) && random.nextBoolean()) tx += random.nextBoolean() ? 1 : -1;
                    log(tx, y + i, tz);
                    if (h > 12) {
                        log(tx + 1, y + i, tz);
                        log(tx, y + i, tz + 1);
                        log(tx + 1, y + i, tz + 1);
                    }
                }
                double cx = h > 12 ? tx + 0.5 : tx, cz = h > 12 ? tz + 0.5 : tz;
                double r = Math.min(7, 2.2 + h * 0.22);
                int reachR = (int) Math.ceil(r);
                for (int i = -reachR; i <= reachR; i++) {
                    for (int k = -reachR; k <= reachR; k++) {
                        int bx = (int) Math.round(cx) + i, bz = (int) Math.round(cz) + k;
                        double d = Math.hypot(bx - cx, bz - cz) / r;
                        if (d > 1.08) continue;
                        // le dessus bombe, le bord qui retombe, les lamelles dessous
                        int top = y + h + (d < 0.45 ? 2 : d < 0.78 ? 1 : 0);
                        put(bx, top, bz, cap);
                        if (d >= 0.45) put(bx, top - 1, bz, cap);
                        if (d > 0.86) put(bx, y + h - 1, bz, cap);
                        else if (d < 0.7) put(bx, y + h, bz, gills);
                    }
                }
                return reachR;
            }

            private int fir(int h) {
                BlockState snow = leaf(1);
                for (int i = -1; i < h; i++) log(x, y + i, z);
                double widest = Math.min(5, 1.4 + h * 0.19);
                int from = h < 8 ? 1 : 2 + h / 8;
                for (int i = from; i <= h; i++) {
                    double t = (i - from) / (double) Math.max(1, h - from);
                    double r = widest * Math.pow(1 - t, 0.85) + 0.5;
                    boolean tier = (i - from) % 3 == 0;
                    if (tier) r += 0.8;
                    else if ((i - from) % 3 == 2) r *= 0.68;
                    int reachR = (int) Math.ceil(r);
                    for (int dx = -reachR; dx <= reachR; dx++) {
                        for (int dz = -reachR; dz <= reachR; dz++) {
                            double d = Math.hypot(dx, dz);
                            if (d > r + 0.45 * noise((x + dx) / 1.7, (z + dz) / 1.7 + i, 81)) continue;
                            // la neige se pose au bout des branches basses de chaque etage
                            put(x + dx, y + i, z + dz, tier && d > r * 0.45 ? snow : main);
                        }
                    }
                }
                put(x, y + h + 1, z, main);
                put(x, y + h + 2, z, snow);
                return (int) Math.ceil(widest);
            }

            private int pastel(int h) {
                for (int i = -1; i < h; i++) log(x, y + i, z);
                double r = h > 8 ? 4.2 : 1.8 + random.nextDouble() * 1.4;
                int reachR = (int) Math.ceil(r);
                for (int dx = -reachR; dx <= reachR; dx++) {
                    for (int dz = -reachR; dz <= reachR; dz++) {
                        double d = Math.hypot(dx, dz) / r;
                        if (d > 1.1) continue;
                        put(x + dx, y + h, z + dz, main);
                        if (d < 0.72) put(x + dx, y + h + 1, z + dz, main);
                        if (d < 0.3 && r > 2.4) put(x + dx, y + h + 2, z + dz, main);
                        if (d > 0.8 && rnd(x + dx, z + dz, 26) < 0.4) put(x + dx, y + h - 1, z + dz, leaf(1));
                    }
                }
                return reachR;
            }

            private int thorny(int h) {
                for (int i = -1; i < Math.max(1, h / 2); i++) log(x, y + i, z);
                int arms = 3 + random.nextInt(3);
                double turn = random.nextDouble() * Math.PI * 2;
                for (int i = 0; i < arms; i++) {
                    double a = turn + i * Math.PI * 2 / arms, len = 1 + random.nextDouble() * h * 0.4;
                    double ex = x + Math.cos(a) * len, ez = z + Math.sin(a) * len, ey = y + h * 0.6 + random.nextDouble() * h * 0.5;
                    branch(x, y + h / 2 - 1, z, ex, ey, ez);
                    blob(ex, ey + 0.6, ez, h > 4 ? 1.9 : 1.2, h > 4 ? 1.1 : 0.8, main);
                }
                return (int) (h * 0.5) + 1;
            }

            private int cactus(int h) {
                for (int i = 0; i < h; i++) log(x, y + i, z);
                int arms = h > 3 ? 1 + random.nextInt(2) : 0;
                Direction side = Direction.Plane.HORIZONTAL.getRandomDirection(random);
                for (int i = 0; i < arms; i++) {
                    int at = 1 + random.nextInt(Math.max(1, h - 3));
                    int ax = x + side.getStepX(), az = z + side.getStepZ();
                    log(ax, y + at, az, side.getAxis());
                    ax += side.getStepX();
                    az += side.getStepZ();
                    for (int j = 0; j < 2 + random.nextInt(2); j++) log(ax, y + at + j, az);
                    side = side.getOpposite();
                }
                return 2;
            }

            private int gnarled(int h) {
                double tx = x, tz = z;
                for (int i = -1; i < h; i++) {
                    if (i > 1 && i % 3 == 0) {
                        tx += random.nextInt(3) - 1;
                        tz += random.nextInt(3) - 1;
                    }
                    log(tx, y + i, tz);
                }
                if (h > 8) roots(4, 2);
                for (int i = 0; i < 3 + h / 5; i++) {
                    double a = random.nextDouble() * Math.PI * 2, by = y + h * (0.55 + 0.4 * random.nextDouble());
                    double len = 2 + random.nextDouble() * 3;
                    double ex = tx + Math.cos(a) * len, ez = tz + Math.sin(a) * len;
                    branch(tx, by - 2, tz, ex, by, ez);
                    blob(ex, by + 0.7, ez, 2.2, 1.0, i % 3 == 0 ? leaf(1) : main);
                }
                blob(tx, y + h, tz, 2.8, 1.4, main);
                return 4;
            }

            /** Un pic de glace en gradins, herisse de pointes plus petites. */
            private int ice(int h) {
                double base = 1.2 + h * 0.13;
                spike(x, z, h, base, main);
                int small = h > 8 ? 3 + random.nextInt(3) : 1;
                double turn = random.nextDouble() * Math.PI * 2;
                for (int i = 0; i < small; i++) {
                    double a = turn + i * Math.PI * 2 / small;
                    spike(x + Math.cos(a) * base, z + Math.sin(a) * base, (int) (h * (0.25 + 0.35 * random.nextDouble())),
                            base * 0.45, leaf(1));
                }
                return (int) Math.ceil(base) + 1;
            }

            private void spike(double cx, double cz, int h, double base, BlockState state) {
                for (int i = -3; i < h; i++) {
                    double r = base * Math.pow(1 - Math.max(0, i) / (double) h, 1.1);
                    int reachR = (int) Math.ceil(r);
                    for (int dx = -reachR; dx <= reachR; dx++) {
                        for (int dz = -reachR; dz <= reachR; dz++) {
                            int bx = (int) Math.round(cx) + dx, bz = (int) Math.round(cz) + dz;
                            if (Math.hypot(bx - cx, bz - cz) > r + 0.35 * noise(bx / 1.4, bz / 1.4 + i * 0.5, 51)) continue;
                            BlockState chosen = rnd(bx + i * 7, bz, 52) < 0.2 ? leaf(1) : state;
                            BlockState there = get(bx, y + i, bz);
                            if (soft(there) || i < 0 && soil(there)) set(bx, y + i, bz, chosen);
                        }
                    }
                }
                put((int) Math.round(cx), y + h, (int) Math.round(cz), leaf(1));
            }

            /** Une touffe de vrais bambous, fins et serres. */
            private int bamboo(int h) {
                int stalks = 3 + random.nextInt(4);
                for (int i = 0; i < stalks; i++) {
                    int bx = i == 0 ? x : x + random.nextInt(5) - 2, bz = i == 0 ? z : z + random.nextInt(5) - 2;
                    if (!mine(bx, bz)) continue;
                    int by = groundY(bx, bz) + 1;
                    if (!get(bx, by - 1, bz).is(BlockTags.BAMBOO_PLANTABLE_ON) || !dry(bx, by - 1, bz)) continue;
                    int tall = Math.max(5, h - random.nextInt(7));
                    for (int j = 0; j < tall && soft(get(bx, by + j, bz)); j++) {
                        BambooLeaves leaves = j >= tall - 2 ? BambooLeaves.LARGE : j >= tall - 4 ? BambooLeaves.SMALL : BambooLeaves.NONE;
                        set(bx, by + j, bz, Blocks.BAMBOO.defaultBlockState().setValue(BambooStalkBlock.AGE, 1)
                                .setValue(BambooStalkBlock.LEAVES, leaves).setValue(BambooStalkBlock.STAGE, 1));
                    }
                }
                return 0;
            }

            /** Un arbre-bambou : un fut fin, des bouquets de feuilles en spirale et une couronne en etages. */
            private int bambooTree(int h) {
                for (int i = -1; i < h; i++) log(x, y + i, z);
                Direction side = Direction.Plane.HORIZONTAL.getRandomDirection(random);
                for (int i = h / 3; i < h - 3; i += 2 + random.nextInt(3)) {
                    side = side.getClockWise();
                    BlockState tint = random.nextInt(3) == 0 ? leaf(1) : main;
                    blob(x + side.getStepX() * 1.4, y + i, z + side.getStepZ() * 1.4, 1.3, 0.8, tint);
                }
                blob(x, y + h - 2, z, 2.9, 0.9, main);
                blob(x, y + h, z, 2.0, 0.9, leaf(1));
                put(x, y + h + 1, z, main);
                put(x, y + h + 2, z, leaf(1));
                return 2;
            }

            private int needle(int h) {
                double base = 1.3 + h * 0.14;
                double lean = random.nextDouble() * 0.3 - 0.15;
                for (int i = -2; i < h; i++) {
                    double r = base * Math.pow(1 - Math.max(0, i) / (double) h, 0.8) + 0.2;
                    int reachR = (int) Math.ceil(r);
                    for (int dx = -reachR; dx <= reachR; dx++) {
                        for (int dz = -reachR; dz <= reachR; dz++) {
                            if (Math.hypot(dx, dz) > r + 0.5 * noise((x + dx) / 1.6, (z + dz) / 1.6 + i * 0.3, 53)) continue;
                            int bx = x + dx + (int) (i * lean), bz = z + dz;
                            if (soft(get(bx, y + i, bz)) || i < 0) set(bx, y + i, bz, state(rockAt(bx, y + i, bz)));
                        }
                    }
                }
                return (int) Math.ceil(base);
            }
        }

        // ---------------------------------------------------- rochers, troncs couches

        private void boulder() {
            int x = x0 + 3 + random.nextInt(10), z = z0 + 3 + random.nextInt(10);
            if (!mine(x, z) || palette.rocks().isEmpty()) return;
            int y = groundY(x, z);
            if (!soil(get(x, y, z)) || beach(get(x, y, z)) || !dry(x, y, z)) return;
            double r = 1.1 + random.nextDouble() * random.nextDouble() * 2.6;
            int reachR = (int) Math.ceil(r);
            for (int dx = -reachR; dx <= reachR; dx++) {
                for (int dy = -1; dy <= reachR; dy++) {
                    for (int dz = -reachR; dz <= reachR; dz++) {
                        double e = Math.sqrt(dx * dx + dy * dy * 1.7 + dz * dz) + 0.7 * noise((x + dx) / 1.7 + dy, (z + dz) / 1.7, 61);
                        if (e > r) continue;
                        set(x + dx, y + dy, z + dz, state(rockAt(x + dx, y + dy, z + dz)));
                    }
                }
            }
            for (int i = 0; i < 4 && !palette.slabs().isEmpty(); i++) {
                int sx = x + random.nextInt(2 * reachR + 3) - reachR - 1, sz = z + random.nextInt(2 * reachR + 3) - reachR - 1;
                int sy = groundY(sx, sz);
                if (get(sx, sy + 1, sz).isAir() && get(sx, sy, sz).isSolid()) {
                    set(sx, sy + 1, sz, state(palette.slabs().get(random.nextInt(palette.slabs().size()))));
                }
            }
        }

        private void fallenLog() {
            if (palette.trees().isEmpty()) return;
            Tree tree = palette.trees().get(0);
            BlockState log = state(tree.log());
            if (!log.hasProperty(RotatedPillarBlock.AXIS)) return;
            int x = x0 + 2 + random.nextInt(8), z = z0 + 2 + random.nextInt(8);
            boolean alongX = random.nextBoolean();
            log = log.setValue(RotatedPillarBlock.AXIS, alongX ? Direction.Axis.X : Direction.Axis.Z);
            int length = 3 + random.nextInt(5);
            for (int i = 0; i < length; i++) {
                int bx = alongX ? x + i : x, bz = alongX ? z : z + i;
                if (!mine(bx, bz)) return;
                int y = groundY(bx, bz);
                if (!soil(get(bx, y, bz)) || !dry(bx, y, bz)) return;
                if (soft(get(bx, y + 1, bz))) set(bx, y + 1, bz, log);
            }
        }

        // ---------------------------------------------------- tapis, herbes et fleurs

        private void cover() {
            // des nenuphars sur les rivieres, jamais sur la mer
            boolean lilies = island.key().matches("foudre|prehistoire|corail|bambous|lucioles");
            for (int dx = 0; dx < 16; dx++) {
                for (int dz = 0; dz < 16; dz++) {
                    int x = x0 + dx, z = z0 + dz;
                    if (!mine(x, z)) continue;
                    int y = groundY(x, z);
                    if (y < Terrain.SEA - 1 && y > Terrain.SEA - 8 && get(x, Terrain.SEA, z).isAir() && rnd(x, z, 70) < 0.035
                            && get(x, Terrain.SEA - 1, z).is(Blocks.WATER) && lilies && Terrain.distance(island, x, z) < 0.85) {
                        set(x, Terrain.SEA, z, Blocks.LILY_PAD.defaultBlockState());
                        continue;
                    }
                    if (!soil(get(x, y, z)) || beach(get(x, y, z)) || !dry(x, y, z) || !get(x, y + 1, z).isAir()) continue;
                    boolean under = false;
                    for (int[] t : trees) under |= Math.hypot(t[0] - x, t[1] - z) <= t[2];
                    double meadow = noise(x / 17.0, z / 17.0, 71) + 0.35 * noise(x / 5.0, z / 5.0, 72);
                    double roll = rnd(x, z, 73);
                    String chosen = null;
                    int h = hash(x, z, 74) >>> 7;
                    if (under) {
                        if (roll < palette.underDensity()) chosen = pick(palette.under(), h);
                    } else if (meadow > palette.meadowCut()) {
                        if (roll < palette.meadowDensity()) {
                            // les fleurs poussent par bouquets de meme couleur
                            int patch = hash((int) Math.floor((x + 2 * noise(z / 6.0, x / 6.0, 75)) / 4.0),
                                    (int) Math.floor((z + 2 * noise(x / 6.0, z / 6.0, 76)) / 4.0), 77) >>> 7;
                            chosen = pick(palette.meadow(), rnd(x, z, 78) < 0.75 ? patch : h);
                        } else if (roll < palette.meadowDensity() + 0.25) {
                            chosen = pick(palette.open(), h);
                        }
                    } else if (roll < palette.openDensity()) {
                        chosen = pick(palette.open(), h);
                    }
                    if (chosen != null) grow(x, y + 1, z, state(chosen));
                }
            }
        }

        private void grow(int x, int y, int z, BlockState plant) {
            if (plant.getBlock() instanceof DoublePlantBlock) {
                if (!get(x, y + 1, z).isAir()) return;
                set(x, y, z, plant.setValue(DoublePlantBlock.HALF, DoubleBlockHalf.LOWER));
                set(x, y + 1, z, plant.setValue(DoublePlantBlock.HALF, DoubleBlockHalf.UPPER));
            } else {
                set(x, y, z, plant);
            }
        }
    }
}
