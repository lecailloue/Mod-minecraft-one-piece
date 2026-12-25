package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.ArrayList;
import java.util.List;

/** Les champs d'icebergs autour de l'ile des Neiges et de l'ile de Cristal : plateaux, pics, arches et plaques de glace (IceShape). */
public final class IceField extends Feature<NoneFeatureConfiguration> {
    public IceField() { super(NoneFeatureConfiguration.CODEC); }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        boolean near = false;
        for (Chart.Ice field : Chart.ICE) near |= Math.hypot(field.x() - x0, field.z() - z0) < field.outer() + 320;
        if (!near) return true;
        List<IceShape.Berg> bergs = new ArrayList<>();
        int cell = IceShape.CELL, reach = IceShape.REACH;
        for (int i = Math.floorDiv(x0 - reach, cell); i <= Math.floorDiv(x0 + 15 + reach, cell); i++) for (int k = Math.floorDiv(z0 - reach, cell); k <= Math.floorDiv(z0 + 15 + reach, cell); k++) {
            IceShape.Berg berg = IceShape.berg(i, k);
            if (berg != null) bergs.add(berg);
        }
        WorldGenLevel level = context.level();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = x0; x < x0 + 16; x++) for (int z = z0; z < z0 + 16; z++) {
            boolean ice = false;
            for (IceShape.Berg b : bergs) {
                int[] c = IceShape.column(b, x, z);
                if (c == null) continue;
                ice = true;
                for (int y = c[0]; y < c[1]; y++) if (y < c[2] || y >= c[3]) freeze(level, pos.set(x, Terrain.SEA + y, z), IceShape.block(b, x, y, z, c[0], c[1]));
            }
            if (ice || Terrain.islandAt(x, z) >= 0 || Terrain.microAt(x, z) >= 0) continue;
            int floe = IceShape.floe(x, z);
            if (floe == 0) continue;
            freeze(level, pos.set(x, Terrain.SEA - 1, z), "packed_ice");
            if (floe == 2) freeze(level, pos.set(x, Terrain.SEA - 2, z), "packed_ice");
            if (floe == 3) freeze(level, pos.set(x, Terrain.SEA, z), "snow_block");
        }
        return true;
    }

    private static void freeze(WorldGenLevel level, BlockPos pos, String name) {
        BlockState old = level.getBlockState(pos);
        if (old.isAir() || !old.getFluidState().isEmpty() || old.is(Blocks.PACKED_ICE) || old.is(Blocks.SNOW_BLOCK)) level.setBlock(pos, Blueprint.state(name), 2);
    }
}
