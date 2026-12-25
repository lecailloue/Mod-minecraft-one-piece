package net.lecailloue.onepiece.world;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Les epaves de bateaux, au fond de la mer, la ou le joueur les a dessinees sur la carte (Chart). Quinze plans (voir Ships). Chaque chunk ne pose que ses propres blocs. */
public final class Shipwrecks extends Feature<NoneFeatureConfiguration> {
    static final int REACH = 42;

    public record Wreck(Ships.Design design, int x, int z, int rot, long seed, double roll) {}

    private static final Map<Long, Blueprint> CACHE = new LinkedHashMap<>(16, 0.75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Long, Blueprint> eldest) { return size() > 40; }
    };

    public Shipwrecks() { super(NoneFeatureConfiguration.CODEC); }

    static double rnd(long seed, int x, int z, int salt) {
        long h = seed ^ (x * 341873128712L) ^ (z * 132897987541L) ^ (salt * 0x9E3779B97F4A7C15L);
        h ^= h >>> 33;
        h *= 0xff51afd7ed558ccdL;
        h ^= h >>> 33;
        h *= 0xc4ceb9fe1a85ec53L;
        h ^= h >>> 33;
        return (h >>> 11) * (1.0 / (1L << 53));
    }

    /** Les epaves de la carte, toujours aux memes endroits : les quinze navires a tour de role, et des petits la ou l'eau est peu profonde. */
    public static final List<Wreck> ALL = all();

    private static List<Wreck> all() {
        List<Wreck> found = new ArrayList<>();
        List<Ships.Design> small = Ships.ALL.stream().filter(d -> d.length() <= 18 || d.masts() == 0).toList();
        for (Chart.Point p : Chart.WRECKS) {
            int i = found.size();
            double floor = Terrain.height(p.x(), p.z());
            Ships.Design design = floor > 30 ? small.get(i % small.size()) : Ships.ALL.get(i * 7 % Ships.ALL.size());
            found.add(new Wreck(design, p.x(), p.z(), (int) (rnd(7, i, 0, 107) * 4), (long) (rnd(7, i, 0, 105) * 1e9), design.tilt() * (rnd(7, i, 0, 106) < 0.5 ? 1 : -1)));
        }
        return List.copyOf(found);
    }

    public static Wreck nearest(double x, double z) { return Chart.nearest(ALL, w -> Math.hypot(w.x() - x, w.z() - z)); }

    public static Blueprint plan(Ships.Design design, long seed) {
        long key = seed * 31 + design.id().hashCode();
        synchronized (CACHE) {
            return CACHE.computeIfAbsent(key, k -> Ships.build(design, seed).centered());
        }
    }

    /** Pose une epave (tout ou une partie), a la hauteur donnee. */
    public static void paste(net.minecraft.world.level.LevelAccessor level, RandomSource random, Wreck wreck, int baseY, boolean clip, int x0, int z0) {
        plan(wreck.design(), wreck.seed()).paste(level, random, wreck.x(), baseY, wreck.z(), wreck.rot(), wreck.roll(), wreck.design().pitch(),
                clip, x0, z0, false);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        for (Wreck wreck : ALL) {
            if (wreck.x() + REACH < x0 || wreck.x() - REACH > x0 + 15 || wreck.z() + REACH < z0 || wreck.z() - REACH > z0 + 15) continue;
            clearing(level, wreck, x0, z0);
            paste(level, RandomSource.create(wreck.seed()), wreck, baseY(wreck), true, x0, z0);
        }
        return true;
    }

    /** Une clairiere dans le kelp : sans elle, on passerait a cote de l'epave sans la voir. */
    private static void clearing(WorldGenLevel level, Wreck wreck, int x0, int z0) {
        double reach = wreck.design().length() / 2.0 + 9;
        net.minecraft.core.BlockPos.MutableBlockPos pos = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int x = x0; x < x0 + 16; x++) for (int z = z0; z < z0 + 16; z++) {
            if (Math.hypot(x - wreck.x(), z - wreck.z()) > reach + 3 * Shape.noise(x / 5.0, z / 5.0, 9601)) continue;
            int floor = (int) Math.floor(Terrain.height(x, z)) - 1;
            boolean tall = level.getBlockState(pos.set(x, floor + 3, z)).getBlock() instanceof SeaPlantBlock;
            for (int y = floor; tall && y < Terrain.SEA; y++) {
                if (level.getBlockState(pos.set(x, y, z)).getBlock() instanceof SeaPlantBlock) level.setBlock(pos, net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 2);
            }
        }
    }

    /** Le dessous de l'epave : un peu enfonce dans le fond le plus haut sous elle. */
    public static int baseY(Wreck wreck) {
        double high = -999;
        int half = wreck.design().length() / 2;
        for (int[] d : new int[][]{{0, 0}, {half / 2, 0}, {-half / 2, 0}, {0, wreck.design().half()}, {0, -wreck.design().half()}}) {
            int wx = d[0], wz = d[1];
            int x, z;
            switch (wreck.rot() & 3) {
                case 1 -> { x = -wz; z = wx; }
                case 2 -> { x = -wx; z = -wz; }
                case 3 -> { x = wz; z = -wx; }
                default -> { x = wx; z = wz; }
            }
            high = Math.max(high, Terrain.height(wreck.x() + x, wreck.z() + z));
        }
        return (int) Math.floor(high) - 1;
    }
}
