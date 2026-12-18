package net.lecailloue.onepiece.world;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Les epaves de bateaux, posees au fond de la mer sur une grille de cases de 600 blocs. Quinze plans differents (voir
 * Ships). Chaque chunk ne pose que ses propres blocs.
 */
public final class Shipwrecks extends Feature<NoneFeatureConfiguration> {
    static final int CELL = 600, REACH = 42;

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

    /** L'epave de la case (i, k), ou null. */
    public static Wreck cell(long worldSeed, int i, int k) {
        if (rnd(worldSeed, i, k, 101) > 0.2) return null;
        int x = i * CELL + 40 + (int) (rnd(worldSeed, i, k, 102) * (CELL - 80)), z = k * CELL + 40 + (int) (rnd(worldSeed, i, k, 103) * (CELL - 80));
        if (Terrain.islandAt(x, z) >= 0 || Terrain.microAt(x, z) >= 0) return null;
        for (int[] d : new int[][]{{0, 0}, {30, 0}, {-30, 0}, {0, 30}, {0, -30}}) {
            if (Terrain.islandAt(x + d[0], z + d[1]) >= 0 || Terrain.microAt(x + d[0], z + d[1]) >= 0) return null;
            if (Terrain.height(x + d[0], z + d[1]) > Terrain.SEA - 5) return null;
        }
        int design = (int) (rnd(worldSeed, i, k, 104) * Ships.ALL.size());
        long seed = (long) (rnd(worldSeed, i, k, 105) * 1e9);
        double roll = Ships.ALL.get(design).tilt() * (rnd(worldSeed, i, k, 106) < 0.5 ? 1 : -1);
        return new Wreck(Ships.ALL.get(design), x, z, (int) (rnd(worldSeed, i, k, 107) * 4), seed, roll);
    }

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
        long seed = level.getSeed();
        for (int i = Math.floorDiv(x0 - REACH, CELL); i <= Math.floorDiv(x0 + 15 + REACH, CELL); i++) {
            for (int k = Math.floorDiv(z0 - REACH, CELL); k <= Math.floorDiv(z0 + 15 + REACH, CELL); k++) {
                Wreck wreck = cell(seed, i, k);
                if (wreck == null) continue;
                int base = baseY(wreck);
                paste(level, RandomSource.create(seed ^ wreck.seed()), wreck, base, true, x0, z0);
            }
        }
        return true;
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
