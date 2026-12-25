package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.storage.loot.LootTable;

import java.util.HashMap;
import java.util.Map;

/**
 * Un plan de construction : des blocs en coordonnees locales (x vers l'avant, y vers le haut, z sur le cote), poses
 * dans le monde avec une rotation, une inclinaison, et eventuellement decoupes sur un seul chunk (les formes
 * deviennent ainsi identiques d'un chunk a l'autre). Les noms speciaux : "@chest" (coffre de butin d'epave),
 * "@tresor" (coffre d'un temple), "@barrel" (tonneau de butin), "@barrelplain" (tonneau vide) ; "nom|x" ou "nom|z" tourne un tronc.
 */
public final class Blueprint {
    public static final ResourceKey<LootTable> WRECK = loot("chests/wreck");
    public static final ResourceKey<LootTable> CARGO = loot("chests/cargo");
    public static final ResourceKey<LootTable> ISLET = loot("chests/islet");
    public static final ResourceKey<LootTable> TEMPLE = loot("chests/temple");

    private static ResourceKey<LootTable> loot(String path) { return ResourceKey.create(Registries.LOOT_TABLE, OnePieceMod.id(path)); }

    private static final Map<String, BlockState> STATES = new java.util.concurrent.ConcurrentHashMap<>();

    final Map<Long, String> blocks = new HashMap<>();
    int minX = Integer.MAX_VALUE, maxX = Integer.MIN_VALUE, minZ = Integer.MAX_VALUE, maxZ = Integer.MIN_VALUE, maxY = Integer.MIN_VALUE;

    private static long key(int x, int y, int z) { return ((long) (x + 4096) << 26) | ((long) (y + 4096) << 13) | (z + 4096); }

    public void set(int x, int y, int z, String name) {
        blocks.put(key(x, y, z), name);
        minX = Math.min(minX, x);
        maxX = Math.max(maxX, x);
        minZ = Math.min(minZ, z);
        maxZ = Math.max(maxZ, z);
        maxY = Math.max(maxY, y);
    }

    public void remove(int x, int y, int z) { blocks.remove(key(x, y, z)); }

    public String get(int x, int y, int z) { return blocks.get(key(x, y, z)); }

    public boolean has(int x, int y, int z) { return blocks.containsKey(key(x, y, z)); }

    public int size() { return blocks.size(); }

    public int height() { return maxY; }

    /** Vrai si chaque nom du plan est un bloc qui existe (sinon l'exception dit lequel). */
    public boolean valid() {
        for (String name : new java.util.HashSet<>(blocks.values())) if (!name.startsWith("@")) state(name);
        return true;
    }

    /** Une copie centree sur l'origine (x et z), pour la poser par son milieu. */
    public Blueprint centered() {
        int cx = (minX + maxX) / 2, cz = (minZ + maxZ) / 2;
        Blueprint out = new Blueprint();
        for (Map.Entry<Long, String> e : blocks.entrySet()) {
            long k = e.getKey();
            out.set((int) ((k >> 26) & 8191) - 4096 - cx, (int) ((k >> 13) & 8191) - 4096, (int) (k & 8191) - 4096 - cz, e.getValue());
        }
        return out;
    }

    /** Le plus grand ecart du plan autour de son centre, une fois tourne (pour savoir quels chunks sont touches). */
    public int reach() { return Math.max(Math.max(Math.abs(minX), Math.abs(maxX)), Math.max(Math.abs(minZ), Math.abs(maxZ))) + 2; }

    public void line(int x0, int y0, int z0, int x1, int y1, int z1, String name, int radius) {
        int steps = Math.max(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)), Math.abs(z1 - z0));
        for (int i = 0; i <= steps; i++) {
            double t = steps == 0 ? 0 : i / (double) steps;
            int x = (int) Math.round(x0 + (x1 - x0) * t), y = (int) Math.round(y0 + (y1 - y0) * t), z = (int) Math.round(z0 + (z1 - z0) * t);
            for (int a = -radius; a <= radius; a++) {
                for (int b = -radius; b <= radius; b++) {
                    for (int c = -radius; c <= radius; c++) {
                        if (a * a + b * b + c * c <= radius * radius + 1) set(x + a, y + b, z + c, name);
                    }
                }
            }
        }
    }

    public void box(int x0, int y0, int z0, int x1, int y1, int z1, String name) {
        for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) set(x, y, z, name);
    }

    static BlockState state(String name) {
        return STATES.computeIfAbsent(name, n -> {
            String base = n;
            Direction.Axis axis = null;
            int bar = n.indexOf('|');
            if (bar >= 0) {
                base = n.substring(0, bar);
                char c = n.charAt(bar + 1);
                axis = c == 'x' ? Direction.Axis.X : c == 'y' ? Direction.Axis.Y : Direction.Axis.Z;
            }
            ResourceLocation id = ResourceLocation.parse(base.contains(":") ? base : "minecraft:" + base);
            if (!BuiltInRegistries.BLOCK.containsKey(id)) throw new IllegalStateException("bloc inconnu dans un plan : " + n);
            BlockState state = BuiltInRegistries.BLOCK.get(id).defaultBlockState();
            if (axis != null && state.hasProperty(RotatedPillarBlock.AXIS)) state = state.setValue(RotatedPillarBlock.AXIS, axis);
            return state;
        });
    }

    /**
     * Pose le plan. (ox, oy, oz) est l'origine locale dans le monde ; rot tourne par quarts de tour ; roll incline
     * sur le cote (hauteur += z * roll) et pitch vers l'avant. Si clip est vrai, seuls les blocs du chunk dont le
     * coin est (clipX, clipZ) sont poses. extendDown prolonge vers le bas les blocs du pied jusqu'au sol.
     */
    public void paste(LevelAccessor level, RandomSource random, int ox, int oy, int oz, int rot, double roll, double pitch,
                      boolean clip, int clipX, int clipZ, boolean extendDown) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (Map.Entry<Long, String> entry : blocks.entrySet()) {
            long k = entry.getKey();
            int lx = (int) ((k >> 26) & 8191) - 4096, ly = (int) ((k >> 13) & 8191) - 4096, lz = (int) (k & 8191) - 4096;
            int dy = ly + (int) Math.round(lz * roll + lx * pitch);
            int wx, wz;
            switch (rot & 3) {
                case 1 -> { wx = -lz; wz = lx; }
                case 2 -> { wx = -lx; wz = -lz; }
                case 3 -> { wx = lz; wz = -lx; }
                default -> { wx = lx; wz = lz; }
            }
            int x = ox + wx, y = oy + dy, z = oz + wz;
            if (clip && (x < clipX || x > clipX + 15 || z < clipZ || z > clipZ + 15)) continue;
            put(level, random, pos.set(x, y, z), entry.getValue());
            if (extendDown && ly == 0) {
                for (int below = 1; below <= 10; below++) {
                    pos.set(x, y - below, z);
                    BlockState old = level.getBlockState(pos);
                    if (!old.isAir() && old.getFluidState().isEmpty() && !(old.getBlock() instanceof SeaPlantBlock) && !old.canBeReplaced()) break;
                    put(level, random, pos, entry.getValue());
                }
            }
        }
    }

    /** Fait une clairiere autour du plan : arbres, feuilles et plantes du chunk sont retires sur son emprise (marge comprise). */
    public void clear(LevelAccessor level, int ox, int oy, int oz, int rot, int margin, int clipX, int clipZ) {
        java.util.Set<Long> columns = new java.util.HashSet<>();
        for (long k : blocks.keySet()) {
            int lx = (int) ((k >> 26) & 8191) - 4096, lz = (int) (k & 8191) - 4096;
            int wx, wz;
            switch (rot & 3) {
                case 1 -> { wx = -lz; wz = lx; }
                case 2 -> { wx = -lx; wz = -lz; }
                case 3 -> { wx = lz; wz = -lx; }
                default -> { wx = lx; wz = lz; }
            }
            for (int a = -margin; a <= margin; a++) for (int b = -margin; b <= margin; b++) {
                int x = ox + wx + a, z = oz + wz + b;
                if (x >= clipX && x <= clipX + 15 && z >= clipZ && z <= clipZ + 15) columns.add(((long) x << 32) ^ (z & 0xffffffffL));
            }
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (long c : columns) {
            int x = (int) (c >> 32), z = (int) c;
            for (int y = oy; y < oy + 46; y++) {
                BlockState old = level.getBlockState(pos.set(x, y, z));
                if (old.isAir() || !old.getFluidState().isEmpty()) continue;
                if (old.is(net.minecraft.tags.BlockTags.LEAVES) || old.is(net.minecraft.tags.BlockTags.LOGS) || old.canBeReplaced() || old.is(net.minecraft.tags.BlockTags.FLOWERS)
                        || old.getBlock() instanceof net.minecraft.world.level.block.VineBlock) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
                }
            }
        }
    }

    private static void put(LevelAccessor level, RandomSource random, BlockPos pos, String name) {
        BlockState old = level.getBlockState(pos);
        if (old.is(Blocks.BEDROCK)) return;
        boolean water = old.getFluidState().is(FluidTags.WATER);
        if (name.startsWith("@")) {
            BlockState state;
            boolean chest = name.equals("@chest") || name.equals("@tresor");
            if (chest) {
                state = Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.Plane.HORIZONTAL.getRandomDirection(random))
                        .setValue(BlockStateProperties.WATERLOGGED, water);
            } else {
                state = Blocks.BARREL.defaultBlockState().setValue(BlockStateProperties.FACING, Direction.getRandom(random));
            }
            level.setBlock(pos, state, 2);
            if (!name.equals("@barrelplain")) {
                RandomizableContainer.setBlockEntityLootTable(level, random, pos, name.equals("@tresor") ? TEMPLE : chest ? WRECK : CARGO);
            }
            return;
        }
        BlockState state = state(name);
        if (state.hasProperty(BlockStateProperties.WATERLOGGED) && !(state.getBlock() instanceof SeaPlantBlock)) {
            state = state.setValue(BlockStateProperties.WATERLOGGED, water);
        }
        level.setBlock(pos, state, 2);
    }
}
