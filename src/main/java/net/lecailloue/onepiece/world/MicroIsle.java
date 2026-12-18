package net.lecailloue.onepiece.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.Random;

/** Le decor des trente micro-iles : quelques palmiers penches, des buissons, des rochers et parfois un coffre au tresor. */
public final class MicroIsle extends Feature<NoneFeatureConfiguration> {
    public MicroIsle() { super(NoneFeatureConfiguration.CODEC); }

    private static final BlockState LOG = Blocks.JUNGLE_LOG.defaultBlockState();
    private static final BlockState LEAVES = Blocks.JUNGLE_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
    private static final BlockState BUSH = Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        for (Terrain.Micro m : Terrain.MICRO) {
            if (m.x() + 14 < x0 || m.x() - 14 > x0 + 15 || m.z() + 14 < z0 || m.z() - 14 > z0 + 15) continue;
            decorate(level, m, level.getSeed(), x0, z0);
        }
        return true;
    }

    /** Un point de l'ile tire au hasard, ou null si ce n'est pas du sable au sec. */
    private static int[] spot(WorldGenLevel level, Terrain.Micro m, Random r, double maxD) {
        for (int tries = 0; tries < 12; tries++) {
            double a = r.nextDouble() * Math.PI * 2, d = Math.sqrt(r.nextDouble()) * m.radius() * maxD;
            int x = m.x() + (int) Math.round(Math.cos(a) * d), z = m.z() + (int) Math.round(Math.sin(a) * d);
            int top = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z);
            if (top > Terrain.SEA + 1 && Terrain.microAt(x, z) == m.index() && level.getBlockState(new BlockPos(x, top - 1, z)).getFluidState().isEmpty()) {
                return new int[]{x, top, z};
            }
        }
        return null;
    }

    private static void decorate(WorldGenLevel level, Terrain.Micro m, long seed, int x0, int z0) {
        Random r = new Random(seed ^ (m.index() * 0x9E3779B97F4AL));
        int palms = 2 + r.nextInt(4);
        for (int i = 0; i < palms; i++) {
            int[] s = spot(level, m, r, 0.6);
            int h = 5 + r.nextInt(4), lx = r.nextInt(3) - 1, lz = r.nextInt(3) - 1;
            if (s != null) palm(level, s[0], s[1], s[2], h, lx, lz, x0, z0);
        }
        int bushes = 4 + r.nextInt(6);
        for (int i = 0; i < bushes; i++) {
            int[] s = spot(level, m, r, 0.75);
            if (s == null) continue;
            set(level, s[0], s[1], s[2], BUSH, x0, z0);
            if (r.nextBoolean()) set(level, s[0], s[1] + 1, s[2], BUSH, x0, z0);
            for (Direction d : Direction.Plane.HORIZONTAL) if (r.nextInt(3) == 0) set(level, s[0] + d.getStepX(), s[1], s[2] + d.getStepZ(), BUSH, x0, z0);
        }
        int rocks = 2 + r.nextInt(3);
        for (int i = 0; i < rocks; i++) {
            int[] s = spot(level, m, r, 0.9);
            if (s == null) continue;
            BlockState rock = r.nextBoolean() ? Blocks.MOSSY_COBBLESTONE.defaultBlockState() : Blocks.STONE.defaultBlockState();
            set(level, s[0], s[1], s[2], rock, x0, z0);
            if (r.nextBoolean()) set(level, s[0] + 1, s[1], s[2], rock, x0, z0);
        }
        // un coffre de tresor a moitie enterre sur une ile sur deux
        if (r.nextInt(2) == 0) {
            int[] s = spot(level, m, r, 0.4);
            if (s != null && s[0] >= x0 && s[0] <= x0 + 15 && s[2] >= z0 && s[2] <= z0 + 15) {
                BlockPos pos = new BlockPos(s[0], s[1], s[2]);
                level.setBlock(pos, Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.Plane.HORIZONTAL.getRandomDirection(RandomSource.create(r.nextLong())))
                        .setValue(BlockStateProperties.WATERLOGGED, false), 2);
                RandomizableContainer.setBlockEntityLootTable(level, RandomSource.create(r.nextLong()), pos, Blueprint.ISLET);
            }
        }
    }

    private static void set(WorldGenLevel level, int x, int y, int z, BlockState state, int x0, int z0) {
        if (x < x0 || x > x0 + 15 || z < z0 || z > z0 + 15) return;
        BlockPos pos = new BlockPos(x, y, z);
        BlockState old = level.getBlockState(pos);
        if (old.isAir() || old.canBeReplaced() && old.getFluidState().isEmpty()) level.setBlock(pos, state, 2);
    }

    /** Un palmier : un tronc qui penche un peu, et une couronne de palmes retombantes. */
    private static void palm(WorldGenLevel level, int bx, int by, int bz, int h, int lx, int lz, int x0, int z0) {
        int x = bx, z = bz;
        for (int i = 0; i < h; i++) {
            if (i == h / 3 || i == 2 * h / 3) {
                x += lx;
                z += lz;
            }
            set(level, x, by + i, z, LOG, x0, z0);
        }
        int top = by + h;
        set(level, x, top, z, LEAVES, x0, z0);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) continue;
                for (int k = 1; k <= 3; k++) {
                    int y = top + (k == 1 ? 1 : k == 2 ? 0 : -1);
                    // les diagonales sont plus courtes
                    if (dx != 0 && dz != 0 && k == 3) continue;
                    set(level, x + dx * k, y, z + dz * k, LEAVES, x0, z0);
                }
            }
        }
        set(level, x, top + 1, z, LEAVES, x0, z0);
    }
}
