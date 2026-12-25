package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/** Habille les volcans sous-marins (leur relief est dans Terrain) : basalte, coulees et lac de lave, cheminees d'ou montent des colonnes de bulles. */
public final class SeaVolcano extends Feature<NoneFeatureConfiguration> {
    public SeaVolcano() { super(NoneFeatureConfiguration.CODEC); }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        boolean near = false;
        for (Chart.Volcano v : Chart.VOLCANOES) near |= Math.abs(v.x() - x0) < v.radius() * 1.3 + 32 && Math.abs(v.z() - z0) < v.radius() * 1.3 + 32;
        if (!near) return true;
        WorldGenLevel level = context.level();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = x0; x < x0 + 16; x++) for (int z = z0; z < z0 + 16; z++) {
            Chart.Volcano v = Terrain.volcanoAt(x, z);
            if (v == null) continue;
            int top = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1;
            for (int depth = 0; depth < VolcanoShape.THICK; depth++) {
                String name = VolcanoShape.block(v, x, z, depth);
                if (name == null) continue;
                level.setBlock(pos.set(x, top - depth, z), Blueprint.state(name), 2);
                if (depth == 0 && name.equals("soul_sand")) bubble(level, pos);
            }
        }
        int cell = VolcanoShape.CELL, reach = VolcanoShape.REACH;
        for (int i = Math.floorDiv(x0 - reach, cell); i <= Math.floorDiv(x0 + 15 + reach, cell); i++) for (int k = Math.floorDiv(z0 - reach, cell); k <= Math.floorDiv(z0 + 15 + reach, cell); k++) {
            VolcanoShape.Chimney c = VolcanoShape.chimney(i, k);
            if (c != null) chimney(level, pos, c, x0, z0);
        }
        return true;
    }

    private static void chimney(WorldGenLevel level, BlockPos.MutableBlockPos pos, VolcanoShape.Chimney c, int x0, int z0) {
        int foot = (int) Math.ceil(Terrain.height(c.x(), c.z()));
        for (int x = Math.max(x0, c.x() - VolcanoShape.REACH); x <= Math.min(x0 + 15, c.x() + VolcanoShape.REACH); x++) {
            for (int z = Math.max(z0, c.z() - VolcanoShape.REACH); z <= Math.min(z0 + 15, c.z() + VolcanoShape.REACH); z++) {
                int tall = VolcanoShape.height(c, x, z), floor = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z);
                if (tall == 0) {
                    // des vers et des lumieres vivent de sa chaleur
                    double r = Shape.hash(x, z, 9431);
                    if (r < 0.2 && level.getBlockState(pos.set(x, floor, z)).is(Blocks.WATER)) level.setBlock(pos, Blueprint.state(r < 0.12 ? "onepiecemod:mer_eponge_tube" : "onepiecemod:mer_bulbe"), 2);
                    continue;
                }
                for (int y = Math.min(floor, foot); y < foot + tall; y++) {
                    String name = VolcanoShape.chimneyBlock(c, x, y - foot, z);
                    level.setBlock(pos.set(x, y, z), Blueprint.state(name), 2);
                    if (name.equals("soul_sand")) bubble(level, pos);
                }
            }
        }
    }

    /** Une fois le chunk fini, le sable des ames y fait monter sa colonne de bulles jusqu'a la surface. */
    private static void bubble(WorldGenLevel level, BlockPos pos) { level.getChunk(pos).markPosForPostprocessing(pos.immutable()); }
}
