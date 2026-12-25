package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.monster.Guardian;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Les huit temples engloutis de la carte (Chart, TempleDesigns). Le fond est aplani autour d'eux (Terrain), les algues et les coraux y laissent la
 * place, et des gardiens nagent au-dessus. Chaque chunk ne pose que ses propres blocs.
 */
public final class Temples extends Feature<NoneFeatureConfiguration> {
    static final int REACH = 46, GUARDS = 4;
    private static final Map<Integer, Blueprint> PLANS = new ConcurrentHashMap<>();

    public Temples() { super(NoneFeatureConfiguration.CODEC); }

    public static Blueprint plan(Chart.Temple t) { return PLANS.computeIfAbsent(t.index(), i -> TempleDesigns.build(t.design(), i)); }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        for (Chart.Temple t : Chart.TEMPLES) {
            if (t.x() + REACH < x0 || t.x() - REACH > x0 + 15 || t.z() + REACH < z0 || t.z() - REACH > z0 + 15) continue;
            int floor = Terrain.templeFloor(t);
            sweep(level, t, floor, x0, z0);
            plan(t).paste(level, RandomSource.create(t.index() * 31L + x0 * 341873128712L + z0), t.x(), floor, t.z(), t.rot(), 0, 0, true, x0, z0, false);
            if (t.x() >> 4 == x0 >> 4 && t.z() >> 4 == z0 >> 4) guards(level, t, floor);
        }
        return true;
    }

    /** Rien d'autre que de l'eau la ou le temple va se dresser. */
    private static void sweep(WorldGenLevel level, Chart.Temple t, int floor, int x0, int z0) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = x0; x < x0 + 16; x++) for (int z = z0; z < z0 + 16; z++) {
            if (Math.hypot(x - t.x(), z - t.z()) > Terrain.TEMPLE) continue;
            for (int y = floor; y < Math.min(Terrain.SEA, floor + 44); y++) {
                BlockState old = level.getBlockState(pos.set(x, y, z));
                if (!old.is(Blocks.WATER) && !old.isAir()) level.setBlock(pos, Blocks.WATER.defaultBlockState(), 2);
            }
        }
    }

    private static void guards(WorldGenLevel level, Chart.Temple t, int floor) {
        for (int i = 0; i < GUARDS; i++) {
            Guardian guard = EntityType.GUARDIAN.create(level.getLevel());
            if (guard == null) return;
            double a = i * Math.PI * 2 / GUARDS + 0.6;
            guard.moveTo(t.x() + 0.5 + Math.cos(a) * 9, floor + 38, t.z() + 0.5 + Math.sin(a) * 9, (float) Math.toDegrees(a), 0);
            guard.setPersistenceRequired();
            guard.finalizeSpawn(level, level.getCurrentDifficultyAt(guard.blockPosition()), MobSpawnType.STRUCTURE, null);
            level.addFreshEntityWithPassengers(guard);
        }
    }
}
