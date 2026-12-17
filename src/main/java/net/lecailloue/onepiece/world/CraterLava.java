package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/** Le lac de lave au sommet du volcan, pose morceau par morceau. */
public final class CraterLava extends Feature<NoneFeatureConfiguration> {
    public CraterLava() { super(NoneFeatureConfiguration.CODEC); }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        int startX = context.origin().getX() & ~15, startZ = context.origin().getZ() & ~15;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        boolean placed = false;
        for (int x = startX; x < startX + 16; x++) {
            for (int z = startZ; z < startZ + 16; z++) {
                int index = Terrain.islandAt(x, z);
                if (index < 0 || !Islands.ALL.get(index).relief().equals("volcan")) continue;
                if (Terrain.distance(Islands.ALL.get(index), x, z) >= 0.14) continue;
                for (int y = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z); y <= Terrain.LAVA_LEVEL; y++) {
                    pos.set(x, y, z);
                    if (!level.getBlockState(pos).isAir()) continue;
                    level.setBlock(pos, Blocks.LAVA.defaultBlockState(), 2);
                    placed = true;
                }
            }
        }
        return placed;
    }
}
