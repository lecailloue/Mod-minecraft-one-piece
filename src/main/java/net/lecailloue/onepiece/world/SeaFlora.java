package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.HashMap;
import java.util.Map;

/**
 * La vie des fonds marins, une feature par zone : forets de kelp (hauts brins d'or ou sombres, avec baies et bulbes
 * lumineux), recifs (buttes, tours et eventails de corail), haut-fonds (rochers), prairies d'herbiers, sable.
 * Tout est decide par la place (Terrain.zone et un hasard par colonne) : un chunk ne pose que ses propres colonnes
 * et les formes qui debordent sont recoupees sans trou.
 */
public final class SeaFlora extends Feature<NoneFeatureConfiguration> {
    private static final String[] COLOURS = {"rose", "orange", "violet", "cyan", "jaune", "rouge"};
    private static final Map<String, BlockState> STATES = new HashMap<>();
    /** Taille des cases des buttes de corail et des rochers. */
    private static final int CELL = 11;

    private final Terrain.Sea zone;

    public SeaFlora(Terrain.Sea zone) {
        super(NoneFeatureConfiguration.CODEC);
        this.zone = zone;
    }

    private static synchronized BlockState block(String name) {
        return STATES.computeIfAbsent(name, n -> BuiltInRegistries.BLOCK.get(OnePieceMod.id(n)).defaultBlockState());
    }

    /** Un nombre entre 0 et 1, toujours le meme pour ce lieu. */
    private static double rnd(long seed, int x, int z, int salt) {
        long h = seed ^ (x * 341873128712L) ^ (z * 132897987541L) ^ (salt * 0x9E3779B97F4A7C15L);
        h ^= h >>> 33;
        h *= 0xff51afd7ed558ccdL;
        h ^= h >>> 33;
        h *= 0xc4ceb9fe1a85ec53L;
        h ^= h >>> 33;
        return (h >>> 11) * (1.0 / (1L << 53));
    }

    private static String colour(double r) { return COLOURS[Math.min(COLOURS.length - 1, (int) (r * COLOURS.length))]; }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        WorldGenLevel level = context.level();
        long seed = level.getSeed();
        int[] floors = new int[256];
        boolean[] mine = new boolean[256];
        for (int dx = 0; dx < 16; dx++) {
            for (int dz = 0; dz < 16; dz++) {
                int x = x0 + dx, z = z0 + dz;
                int i = dx * 16 + dz;
                floors[i] = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z);
                mine[i] = Terrain.islandAt(x, z) < 0 && Terrain.zone(x, z) == zone && floors[i] < Terrain.SEA - 6;
            }
        }
        for (int dx = 0; dx < 16; dx++) {
            for (int dz = 0; dz < 16; dz++) {
                int i = dx * 16 + dz;
                if (mine[i]) column(level, seed, x0 + dx, floors[i], z0 + dz);
            }
        }
        // buttes de corail et rochers : des formes qui s'etalent sur plusieurs colonnes
        double chance = switch (zone) {
            case CORAL -> 0.85;
            case SHOAL -> 0.7;
            case SAND -> 0.1;
            case SEAGRASS -> 0.05;
            case KELP_GOLD, KELP_DARK -> 0.06;
            default -> 0;
        };
        if (chance <= 0) return true;
        int reach = 8;
        for (int ci = Math.floorDiv(x0 - reach, CELL); ci <= Math.floorDiv(x0 + 15 + reach, CELL); ci++) {
            for (int ck = Math.floorDiv(z0 - reach, CELL); ck <= Math.floorDiv(z0 + 15 + reach, CELL); ck++) {
                if (rnd(seed, ci, ck, 1) > chance) continue;
                int cx = ci * CELL + 2 + (int) (rnd(seed, ci, ck, 2) * (CELL - 4)), cz = ck * CELL + 2 + (int) (rnd(seed, ci, ck, 3) * (CELL - 4));
                if (Terrain.islandAt(cx, cz) >= 0 || Terrain.zone(cx, cz) != zone) continue;
                cluster(level, seed, ci, ck, cx, cz, x0, z0, floors, mine);
            }
        }
        return true;
    }

    private static boolean water(WorldGenLevel level, BlockPos pos) { return level.getBlockState(pos).is(Blocks.WATER); }

    private static void put(WorldGenLevel level, BlockPos pos, String name) {
        if (water(level, pos)) level.setBlock(pos, block(name), 2);
    }

    // ------------------------------------------------------------------ une colonne

    private void column(WorldGenLevel level, long seed, int x, int floor, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, floor, z);
        double r = rnd(seed, x, z, 10), r2 = rnd(seed, x, z, 11), r3 = rnd(seed, x, z, 12);
        int room = Terrain.SEA - 6 - floor;
        switch (zone) {
            case KELP_GOLD -> {
                if (r < 0.085) stalk(level, pos, x, floor, z, 12 + (int) (r2 * 26), room, "mer_kelp_dore", "mer_kelp_dore_cime",
                        r3 < 0.4 ? "mer_kelp_dore_baies" : null);
                else if (r < 0.093) put(level, pos, "mer_bulbe");
                else floorPlant(level, pos, r2, 0.12, 0.05);
            }
            case KELP_DARK -> {
                if (r < 0.13) stalk(level, pos, x, floor, z, 16 + (int) (r2 * 28), room, "mer_kelp_sombre", "mer_kelp_sombre_cime",
                        r3 < 0.18 ? "mer_bulbe" : null);
                else if (r < 0.145) put(level, pos, "mer_bulbe");
                else floorPlant(level, pos, r2, 0.07, 0.07);
            }
            case CORAL -> {
                if (r < 0.10) put(level, pos, "mer_branche_" + colour(r2));
                else if (r < 0.135) put(level, pos, "mer_anemone");
                else if (r < 0.16) put(level, pos, "mer_eponge_tube");
                else if (r < 0.30) put(level, pos, "mer_herbe");
            }
            case SHOAL -> {
                if (r < 0.025) stalk(level, pos, x, floor, z, 4 + (int) (r2 * 7), room, "mer_kelp_dore", "mer_kelp_dore_cime", null);
                else if (r < 0.10) put(level, pos, "mer_fougere");
                else if (r < 0.12) put(level, pos, "mer_eponge_tube");
                else if (r < 0.135) put(level, pos, "mer_branche_" + colour(r2));
            }
            case SEAGRASS -> {
                if (r < 0.30) put(level, pos, "mer_herbe");
                else if (r < 0.37) put(level, pos, "mer_fougere");
                else if (r < 0.378) put(level, pos, "mer_branche_" + colour(r2));
                else if (r < 0.384) stalk(level, pos, x, floor, z, 5 + (int) (r2 * 7), room, "mer_kelp_dore", "mer_kelp_dore_cime", null);
            }
            case SAND -> {
                if (r < 0.03) put(level, pos, "mer_herbe");
                else if (r < 0.04) put(level, pos, "mer_fougere");
                else if (r < 0.043) put(level, pos, "mer_eponge_tube");
            }
            default -> {
                // les fosses : quelques bulbes lumineux dans le noir
                if (r < 0.0016) put(level, pos, "mer_bulbe");
            }
        }
    }

    private static void floorPlant(WorldGenLevel level, BlockPos pos, double r, double grass, double fern) {
        if (r < grass) put(level, pos, "mer_herbe");
        else if (r < grass + fern) put(level, pos, "mer_fougere");
    }

    /** Un brin de kelp : une colonne de tiges et une cime. */
    private static void stalk(WorldGenLevel level, BlockPos.MutableBlockPos start, int x, int floor, int z, int height, int room,
                              String stem, String crown, String special) {
        int h = Math.min(height, room);
        if (h < 3) return;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i < h; i++) {
            pos.set(x, floor + i, z);
            if (!water(level, pos)) return;
            String name = i == h - 1 ? crown : stem;
            if (special != null && i > h / 3 && i < h - 1 && i % 4 == 2) name = special;
            level.setBlock(pos, block(name), 2);
        }
    }

    // ------------------------------------------------------------------ buttes de corail et rochers

    /** La forme de cette case, limitee aux colonnes du chunk. */
    private void cluster(WorldGenLevel level, long seed, int ci, int ck, int cx, int cz, int x0, int z0, int[] floors, boolean[] mine) {
        boolean reef = zone == Terrain.Sea.CORAL;
        double kind = rnd(seed, ci, ck, 4);
        double radius = reef ? 2.5 + rnd(seed, ci, ck, 5) * 3.5 : 1.5 + rnd(seed, ci, ck, 5) * 2.5;
        boolean tower = reef && kind < 0.28;
        double top = tower ? 5 + rnd(seed, ci, ck, 6) * 8 : (reef ? 2 + rnd(seed, ci, ck, 6) * 3.5 : 1.5 + rnd(seed, ci, ck, 6) * 2.5);
        if (tower) radius = 1.2 + rnd(seed, ci, ck, 7) * 0.9;
        String first = colour(rnd(seed, ci, ck, 8)), second = colour(rnd(seed, ci, ck, 9));
        String rock = "mer_roche_recif";
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int r = (int) Math.ceil(radius) + 1;
        for (int x = cx - r; x <= cx + r; x++) {
            for (int z = cz - r; z <= cz + r; z++) {
                int dx = x - x0, dz = z - z0;
                if (dx < 0 || dx > 15 || dz < 0 || dz > 15) continue;
                int i = dx * 16 + dz;
                if (!mine[i]) continue;
                double d = Math.hypot(x - cx, z - cz) / radius;
                if (d > 1) continue;
                double wobble = 0.8 + 0.4 * rnd(seed, x, z, 20);
                int height = (int) Math.round(top * Math.pow(1 - d * d, tower ? 0.35 : 0.8) * wobble);
                if (height < 1) continue;
                int floor = floors[i];
                for (int y = 0; y < height; y++) {
                    pos.set(x, floor + y, z);
                    String name = reef ? "mer_corail_" + (rnd(seed, x / 3, z / 3 + y / 2, 21) < 0.7 ? first : second) : rock;
                    if (water(level, pos)) level.setBlock(pos, block(name), 2);
                }
                // le dessus : des branches, des anemones, des eponges
                pos.set(x, floor + height, z);
                double t = rnd(seed, x, z, 22);
                if (reef) {
                    if (t < 0.38) put(level, pos, "mer_branche_" + colour(rnd(seed, x, z, 23)));
                    else if (t < 0.46) put(level, pos, "mer_anemone");
                    else if (t < 0.56) put(level, pos, "mer_eponge_tube");
                    else if (t < 0.64) put(level, pos, "mer_herbe");
                } else if (t < 0.22) {
                    put(level, pos, t < 0.1 ? "mer_fougere" : "mer_herbe");
                }
            }
        }
    }
}
