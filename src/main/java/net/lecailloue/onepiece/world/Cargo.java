package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;

/** La cargaison perdue par les navires : des tonneaux pleins de butin qui flottent en mer, avec quelques planches. */
public final class Cargo extends Feature<NoneFeatureConfiguration> {
    static final int CELL = 340, REACH = 7;

    public Cargo() { super(NoneFeatureConfiguration.CODEC); }

    public record Spot(int x, int z, long seed) {}

    public static Spot cell(long worldSeed, int i, int k) {
        if (Shipwrecks.rnd(worldSeed, i, k, 201) > 0.25) return null;
        int x = i * CELL + 10 + (int) (Shipwrecks.rnd(worldSeed, i, k, 202) * (CELL - 20)), z = k * CELL + 10 + (int) (Shipwrecks.rnd(worldSeed, i, k, 203) * (CELL - 20));
        if (Terrain.islandAt(x, z) >= 0 || Terrain.microAt(x, z) >= 0 || Terrain.height(x, z) > Terrain.SEA - 5 || Terrain.ice(x, z) > 0.1) return null;
        return new Spot(x, z, (long) (Shipwrecks.rnd(worldSeed, i, k, 204) * 1e9));
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        long worldSeed = level.getSeed();
        for (int i = Math.floorDiv(x0 - REACH, CELL); i <= Math.floorDiv(x0 + 15 + REACH, CELL); i++) {
            for (int k = Math.floorDiv(z0 - REACH, CELL); k <= Math.floorDiv(z0 + 15 + REACH, CELL); k++) {
                Spot spot = cell(worldSeed, i, k);
                if (spot != null) build(level, spot, x0, z0, true);
            }
        }
        return true;
    }

    /** Pose le groupe de tonneaux (a la surface de l'eau, y = 62). */
    public static int build(net.minecraft.world.level.LevelAccessor level, Spot spot, int x0, int z0, boolean clip) {
        RandomSource random = RandomSource.create(spot.seed());
        int count = 3 + random.nextInt(5), placed = 0;
        for (int n = 0; n < count + 3; n++) {
            int x = spot.x() + random.nextInt(11) - 5, z = spot.z() + random.nextInt(11) - 5;
            boolean barrel = n < count;
            double kind = random.nextDouble();
            boolean loot = random.nextDouble() < 0.7;
            long facing = random.nextInt(6);
            if (clip && (x < x0 || x > x0 + 15 || z < z0 || z > z0 + 15)) continue;
            BlockPos pos = new BlockPos(x, Terrain.SEA - 1, z);
            if (!level.getBlockState(pos).is(Blocks.WATER) || !level.getBlockState(pos.above()).isAir()) continue;
            if (barrel) {
                BlockState state = Blocks.BARREL.defaultBlockState().setValue(BlockStateProperties.FACING, Direction.from3DDataValue((int) facing));
                level.setBlock(pos, state, 2);
                if (loot) RandomizableContainer.setBlockEntityLootTable(level, RandomSource.create(spot.seed() + n), pos, Blueprint.CARGO);
                placed++;
            } else {
                level.setBlock(pos, (kind < 0.5 ? Blocks.OAK_PLANKS : kind < 0.8 ? Blocks.SPRUCE_PLANKS : Blocks.DARK_OAK_LOG).defaultBlockState(), 2);
            }
        }
        return placed;
    }
}
