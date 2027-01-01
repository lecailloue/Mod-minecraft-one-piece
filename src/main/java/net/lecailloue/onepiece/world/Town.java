package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.world.level.storage.loot.LootTable;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * L'ile 0 (tools/ile0/ile.py, onepiece_ile0.bin.lz), Elyshimasi (tools/ile11/ile.py, onepiece_ile11.bin.lz) et l'ile d'Automne (tools/ile23/ile.py, onepiece_ile23.bin.lz), dessinees d'avance : la hauteur du terrain bloc par bloc, puis pour chaque
 * chunk le sol exact et les blocs des batiments. Chaque chunk ne pose que les siens.
 */
public final class Town extends Feature<NoneFeatureConfiguration> {
    private static final ResourceKey<LootTable> CHEST = ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "chests/ville"));
    private static final ResourceKey<LootTable> BARREL = ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "chests/cargo"));

    /** Un chunk : hauteur, dessus et dessous de chaque colonne, puis les suites de blocs (place, longueur, bloc). */
    private record Piece(byte[] high, short[] top, short[] under, short[] runs) {}

    /** Une ile dessinee d'avance. ox, oz : ou tombe le milieu de son plan dans le monde (des multiples de 16). biomes : une case pour 4 x 4 blocs, 0 en mer. */
    private record Data(int ox, int oz, int x0, int z0, int n, int y0, int ny, short[] ground, byte[] biomes, Map<Integer, Piece> pieces, String[] names, BlockState[] states,
                        JsonArray signs, JsonArray mobs) {}

    /** Les iles dessinees : l'ile 0 et Elyshimasi (1.1). Chacune n'est lue que si l'on s'en approche. */
    private static final class Aube { static final Data DATA = read("/onepiece_ile0.bin.lz", 0, 0); }
    private static final class Elyshimasi { static final Data DATA = read("/onepiece_ile11.bin.lz", EX, EZ); }

    private static final class Automne { static final Data DATA = read("/onepiece_ile23.bin.lz", AX, AZ); }

    /** Le milieu du plan de l'ile d'Automne (2.3), et la moitie de son cote. */
    public static final int AX = 6496, AZ = -12992;
    private static final int COTE = 640;

    /** Le milieu du plan d'Elyshimasi. */
    public static final int EX = -6496, EZ = -6496;

    public Town() { super(NoneFeatureConfiguration.CODEC); }

    /** Des nombres de deux octets : d'abord tous les premiers octets, puis tous les seconds. */
    private static short[] shorts(DataInputStream in, int n) throws IOException {
        byte[] raw = new byte[n * 2];
        in.readFully(raw);
        short[] out = new short[n];
        for (int i = 0; i < n; i++) out[i] = (short) (raw[i] << 8 | raw[n + i] & 255);
        return out;
    }

    /** Des nombres presque tous petits : un octet chacun, 255 pour ceux qui suivent a part. */
    private static short[] courts(DataInputStream in, int n) throws IOException {
        byte[] petits = new byte[n];
        in.readFully(petits);
        short[] grands = shorts(in, in.readInt()), out = new short[n];
        for (int i = 0, k = 0; i < n; i++) out[i] = petits[i] == -1 ? grands[k++] : (short) (petits[i] & 0xFF);
        return out;
    }

    private static Data read(String file, int ox, int oz) {
        try (DataInputStream in = new DataInputStream(new ByteArrayInputStream(Serre.ouvre(Town.class.getResourceAsStream(file))))) {
            byte[] head = new byte[in.readInt()];
            in.readFully(head);
            var o = JsonParser.parseString(new String(head, StandardCharsets.UTF_8)).getAsJsonObject();
            int n = o.get("n").getAsInt();
            short[] ground = shorts(in, n * n);
            // chaque hauteur : ce que laissent prevoir les trois voisines, plus un ecart replie (tools/ile0/tasse.py)
            for (int x = 0, i = 0; x < n; x++) for (int z = 0; z < n; z++, i++) {
                int e = ground[i] & 0xFFFF, a = x > 0 ? ground[i - n] & 0xFFFF : 0, b = z > 0 ? ground[i - 1] & 0xFFFF : 0, c = x > 0 && z > 0 ? ground[i - n - 1] & 0xFFFF : 0;
                int p = x == 0 ? b : z == 0 ? a : c >= Math.max(a, b) ? Math.min(a, b) : c <= Math.min(a, b) ? Math.max(a, b) : a + b - c;
                ground[i] = (short) (p + ((e & 1) == 0 ? e >> 1 : -(e >> 1) - 1));
            }
            Map<Integer, Piece> pieces = new HashMap<>();
            int count = in.readInt();
            short[] at = shorts(in, count * 2), high = shorts(in, count * 256), top = shorts(in, count * 256), under = shorts(in, count * 256), sizes = shorts(in, count);
            int all = in.readInt();
            short[] places = courts(in, all), lengths = courts(in, all), ids = courts(in, all);
            for (int c = 0, r = 0; c < count; c++) {
                byte[] h = new byte[256];
                for (int i = 0; i < 256; i++) h[i] = (byte) (high[c * 256 + i] + ((ground[(at[c * 2] * 16 + (i >> 4)) * n + at[c * 2 + 1] * 16 + (i & 15)] & 0xFFFF) >> 4));
                short[] runs = new short[(sizes[c] & 0xFFFF) * 3];
                for (int i = 0, place = 0; i < runs.length; i += 3, r++) {
                    place += places[r] & 0xFFFF;
                    runs[i] = (short) place;
                    runs[i + 1] = lengths[r];
                    runs[i + 2] = ids[r];
                }
                pieces.put(at[c * 2] << 16 | at[c * 2 + 1], new Piece(h, Arrays.copyOfRange(top, c * 256, c * 256 + 256), Arrays.copyOfRange(under, c * 256, c * 256 + 256), runs));
            }
            byte[] biomes = new byte[o.get("biomes").getAsInt() * o.get("biomes").getAsInt()];
            in.readFully(biomes);
            JsonArray list = o.getAsJsonArray("palette");
            String[] names = new String[list.size()];
            for (int i = 0; i < names.length; i++) names[i] = list.get(i).getAsString();
            return new Data(ox, oz, o.get("x0").getAsInt() + ox, o.get("z0").getAsInt() + oz, n, o.get("y0").getAsInt(), o.get("ny").getAsInt(), ground, biomes, pieces, names,
                    new BlockState[names.length], o.getAsJsonArray("signs"), o.getAsJsonArray("mobs"));
        } catch (IOException e) {
            throw new UncheckedIOException(file + " illisible", e);
        }
    }

    // ------------------------------------------------------------------ le terrain

    private static boolean aube(double x, double z) { return x >= -960 && z >= -960 && x < 959 && z < 959; }

    static boolean elyshimasi(double x, double z) { return aube(x - EX, z - EZ); }

    static boolean automne(double x, double z) { return x - AX >= -COTE && z - AZ >= -COTE && x - AX < COTE - 1 && z - AZ < COTE - 1; }

    static boolean covers(double x, double z) { return aube(x, z) || elyshimasi(x, z) || automne(x, z); }

    /** L'ile dessinee qui est ici, ou null. */
    private static Data data(double x, double z) { return aube(x, z) ? Aube.DATA : elyshimasi(x, z) ? Elyshimasi.DATA : automne(x, z) ? Automne.DATA : null; }

    /** Distance au bord du plan le plus proche : le relief dessine y rejoint le fond calcule. */
    static double inside(double x, double z) {
        if (automne(x, z)) return COTE - 2 - Math.max(Math.abs(x - AX), Math.abs(z - AZ));
        return aube(x, z) ? 958 - Math.max(Math.abs(x), Math.abs(z)) : 958 - Math.max(Math.abs(x - EX), Math.abs(z - EZ));
    }

    /** La hauteur dessinee ; a n'appeler que si covers(x, z). */
    static double height(double x, double z) {
        Data d = data(x, z);
        return (d.ground[((int) Math.floor(x) - d.x0) * d.n + (int) Math.floor(z) - d.z0] & 0xFFFF) / 16.0;
    }

    /** Le coin de nature d'une ile dessinee ici (de 1 a 6 a Elyshimasi, 1 sur l'ile d'Automne), 0 dans la mer. */
    static int nature(int x, int z) {
        Data d = elyshimasi(x, z) ? Elyshimasi.DATA : automne(x, z) ? Automne.DATA : null;
        if (d == null) return 0;
        return d.biomes[(x - d.x0 >> 2) * (d.n >> 2) + (z - d.z0 >> 2)];
    }

    private static Piece piece(int x, int z) {
        Data d = data(x, z);
        if (d == null) return null;
        int i = x - d.x0, k = z - d.z0;
        return d.pieces.get((i >> 4) << 16 | k >> 4);
    }

    private static boolean built(int x, int z) {
        Piece p = piece(x, z);
        return p != null && p.top[(x & 15) << 4 | z & 15] != 0;
    }

    /** Vrai la ou la nature ne doit rien planter : dans les villes, sur les routes et a cinq blocs autour. */
    static boolean busy(int x, int z) {
        if (!covers(x, z)) return false;
        for (int i = -5; i <= 5; i += 5) for (int k = -5; k <= 5; k += 5) if (built(x + i, z + k)) return true;
        return false;
    }

    /** Dans quelle ville se trouve-t-on ? marge : combien de blocs autour comptent encore. */
    static String village(double x, double z, double margin) {
        if (x > -770 - margin && x < -340 + margin && z > -590 - margin && z < -290 + margin) return "commerce";
        if (x > 340 - margin && x < 760 + margin && z > -500 - margin && z < -125 + margin) return "port";
        if (Math.hypot((x + 400) / (300 + margin), (z - 345) / (245 + margin)) < 1) return "moulins";
        return Math.hypot(x - 390, z - 360) < 222 + margin ? "collines" : null;
    }

    private static int surface(int x, int z) { return covers(x, z) ? (int) Math.ceil(height(x, z)) - 1 : 0; }

    // ------------------------------------------------------------------ les blocs

    private static BlockState state(Data d, int i) {
        BlockState state = d.states[i];
        return state != null ? state : (d.states[i] = etat(d.names[i]));
    }

    /** Ce que dit ce nom de la palette. */
    static BlockState etat(String nom) {
        if (nom.isEmpty()) return Blocks.AIR.defaultBlockState();
        try {
            return BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), nom, false).blockState();
        } catch (CommandSyntaxException e) {
            OnePieceMod.LOGGER.error("ile dessinee : bloc inconnu {}", nom, e);
            return Blocks.AIR.defaultBlockState();
        }
    }

    /** De la roche ou de la terre, comme l'ile en laisse partout. */
    static boolean roche(BlockState la) {
        return la.is(net.neoforged.neoforge.common.Tags.Blocks.STONES) || la.is(net.neoforged.neoforge.common.Tags.Blocks.ORES) || la.is(net.minecraft.tags.BlockTags.BASE_STONE_OVERWORLD) || la.is(Blocks.DIRT) || la.is(Blocks.GRAVEL)
                || BuiltInRegistries.BLOCK.getKey(la.getBlock()).getPath().startsWith("roc_");
    }

    /** Pour les essais : combien de noms de la palette n'existent pas dans le jeu. */
    static int unknown() {
        int bad = 0;
        for (Data d : List.of(Aube.DATA, Elyshimasi.DATA, Automne.DATA))
            for (int i = 1; i < d.names.length; i++) if (!d.names[i].startsWith("@") && !d.names[i].endsWith(":air") && state(d, i).isAir()) bad++;
        return bad;
    }

    /** Dans un monde d'avant : remet sous la terre de ce chunk ce que dit le plan du labyrinthe, la ou la roche est encore intacte. Rend le nombre de cases changees. */
    static int creuse(net.minecraft.server.level.ServerLevel level, int cx, int cz) {
        Data d = data(cx << 4, cz << 4);
        Piece piece = piece(cx << 4, cz << 4);
        if (piece == null) return 0;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int n = 0;
        for (int r = 0; r < piece.runs.length; r += 3) {
            int at = piece.runs[r] & 0xFFFF, id = piece.runs[r + 2] & 0xFFFF;
            for (int i = at; i < at + (piece.runs[r + 1] & 0xFFFF); i++) {
                int colonne = i / d.ny, x = (cx << 4) + (colonne >> 4), y = d.y0 + i % d.ny, z = (cz << 4) + (colonne & 15), haut = piece.high[colonne] & 255;
                if (y > 124 || !Labyrinthe.dedans(x - d.ox, z - d.oz)) continue;
                boolean puits = Math.hypot(x - d.ox + 309, z - d.oz + 302) < 9;   // le puits de jour s'ouvre sur le ciel
                if (y > haut && !puits) continue;
                BlockState la = level.getBlockState(pos.set(x, y, z)), but = d.names[id].startsWith("@") ? null : state(d, id);
                if (la == but || but == null && !la.is(Blocks.STONE) && !la.isAir() && !intacte(la, d, piece, colonne) || but != null && !intacte(la, d, piece, colonne) && !(puits && y >= haut && but.isAir() && !la.hasBlockEntity())) continue;
                if (but == null) coffre(level, level.random, pos.immutable(), d.names[id]);
                else level.setBlock(pos, but, 2 | 16);
                n++;
            }
        }
        return n;
    }

    /** La roche que l'ile avait laissee la : personne n'y a touche. */
    private static boolean intacte(BlockState la, Data d, Piece piece, int colonne) {
        if (la.is(net.neoforged.neoforge.common.Tags.Blocks.STONES) || la.is(net.neoforged.neoforge.common.Tags.Blocks.ORES) || la.is(net.minecraft.tags.BlockTags.BASE_STONE_OVERWORLD) || la.is(Blocks.DIRT) || la.is(Blocks.GRAVEL) || la.is(Blocks.CLAY)) return true;
        String n = BuiltInRegistries.BLOCK.getKey(la.getBlock()).getPath();
        return n.startsWith("roc_") || n.equals("terre_mine") || la.getBlock() == state(d, piece.under[colonne] & 0xFFFF).getBlock() || la.getBlock() == state(d, piece.top[colonne] & 0xFFFF).getBlock();
    }

    static String odd = "";

    /** Pour les essais : les blocs du chunk qui sont, ou non, ceux du plan. */
    static int[] compare(net.minecraft.world.level.Level level, int cx, int cz) {
        Data d = data(cx << 4, cz << 4);
        Piece piece = piece(cx << 4, cz << 4);
        int[] out = new int[2];
        odd = "";
        if (piece == null) return out;
        for (int r = 0; r < piece.runs.length; r += 3) {
            int at = piece.runs[r] & 0xFFFF, id = piece.runs[r + 2] & 0xFFFF;
            if (d.names[id].startsWith("@")) continue;
            for (int i = at; i < at + (piece.runs[r + 1] & 0xFFFF); i++) {
                BlockPos pos = new BlockPos((cx << 4) + (i / d.ny >> 4), d.y0 + i % d.ny, (cz << 4) + (i / d.ny & 15));
                boolean same = level.getBlockState(pos) == state(d, id);
                out[same ? 0 : 1]++;
                if (!same && out[1] <= 6) odd += d.names[id] + " -> " + level.getBlockState(pos) + " ; ";
            }
        }
        return out;
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        int x0 = context.origin().getX() & ~15, z0 = context.origin().getZ() & ~15;
        Piece piece = piece(x0, z0);
        if (piece == null) return false;
        Data d = data(x0, z0);
        WorldGenLevel level = context.level();
        RandomSource random = RandomSource.create(x0 * 341873128712L + z0 * 132897987541L);
        for (int i = 0; i < 256; i++) if (piece.top[i] != 0) column(d, level, piece, i, x0 + (i >> 4), z0 + (i & 15));
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int r = 0; r < piece.runs.length; r += 3) {
            int at = piece.runs[r] & 0xFFFF, n = piece.runs[r + 1] & 0xFFFF, id = piece.runs[r + 2] & 0xFFFF;
            for (int i = at; i < at + n; i++) {
                int column = i / d.ny;
                pos.set(x0 + (column >> 4), d.y0 + i % d.ny, z0 + (column & 15));
                if (d.names[id].startsWith("@")) {
                    if (d.names[id].startsWith("@coffre")) {   // @coffre|butin|cote : un coffre des anciens (Coffre), plein d'eau s'il est dans la mer
                        String[] m = d.names[id].split("\\|");
                        BlockState state = Nature.TOUT.get(m[1].equals("roi") ? "coffre_roi" : "coffre_antique").block().get().defaultBlockState()
                                .setValue(Coffre.FACING, net.minecraft.core.Direction.byName(m[2])).setValue(Coffre.WATERLOGGED, m.length > 3);
                        level.setBlock(pos, state, 2);
                        RandomizableContainer.setBlockEntityLootTable(level, random, pos, Coffre.butin(m[1]));
                        continue;
                    }
                    if (coffre(level, random, pos, d.names[id])) continue;
                    boolean chest = d.names[id].equals("@chest");
                    level.setBlock(pos, (chest ? Blocks.CHEST : Blocks.BARREL).defaultBlockState(), 2);
                    RandomizableContainer.setBlockEntityLootTable(level, random, pos, chest ? CHEST : BARREL);
                } else {
                    level.setBlock(pos, state(d, id), 2);
                }
            }
        }
        signs(d, level, x0, z0);
        mobs(d, level, x0, z0, random);
        return true;
    }

    /** Un coffre range a cet endroit, tourne vers la salle : « @mine[facing=…] », « @chateau[…] », « @chateau_roi[…] » ; le nom dit aussi ce qu'il contient (loot_table/chests). */
    static boolean coffre(net.minecraft.world.level.WorldGenLevel level, RandomSource random, BlockPos pos, String nom) {
        int i = nom.indexOf("[facing=");
        if (i < 0) return false;
        level.setBlock(pos, Blocks.CHEST.defaultBlockState().setValue(net.minecraft.world.level.block.ChestBlock.FACING, net.minecraft.core.Direction.byName(nom.substring(i + 8, nom.length() - 1))), 2);
        RandomizableContainer.setBlockEntityLootTable(level, random, pos, ResourceKey.create(Registries.LOOT_TABLE, OnePieceMod.id("chests/" + nom.substring(1, i))));
        return true;
    }

    /** Le sol exact d'une colonne : on degage au-dessus, on remplit dessous jusqu'au pied de ses voisines. */
    private static void column(Data d, WorldGenLevel level, Piece piece, int i, int x, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int high = piece.high[i] & 255, old = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z);
        for (int y = Math.max(old, high) + 1; y > high; y--) {
            BlockState there = level.getBlockState(pos.set(x, y, z)), want = y < Terrain.SEA ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState();
            if (there != want) level.setBlock(pos, want, 2);
        }
        for (int y = high + 1; y < Terrain.SEA; y++) if (!level.getBlockState(pos.set(x, y, z)).is(Blocks.WATER)) level.setBlock(pos, Blocks.WATER.defaultBlockState(), 2);
        level.setBlock(pos.set(x, high, z), state(d, piece.top[i] & 0xFFFF), 2);
        int foot = Math.min(high - 3, Math.min(Math.min(surface(x - 1, z), surface(x + 1, z)), Math.min(surface(x, z - 1), surface(x, z + 1))) - 1);
        BlockState under = state(d, piece.under[i] & 0xFFFF);
        for (int y = high - 1; y > high - 80; y--) {
            if (y < foot && level.getBlockState(pos.set(x, y, z)).isSolid()) break;
            level.setBlock(pos.set(x, y, z), under, 2);
        }
    }

    private static void signs(Data d, WorldGenLevel level, int x0, int z0) {
        for (var element : d.signs) {
            JsonArray s = element.getAsJsonArray();
            BlockPos pos = new BlockPos(s.get(0).getAsInt() + d.ox, s.get(1).getAsInt(), s.get(2).getAsInt() + d.oz);
            if ((pos.getX() & ~15) != x0 || (pos.getZ() & ~15) != z0) continue;
            CompoundTag tag = new CompoundTag();
            tag.putString("id", "minecraft:sign");
            tag.putInt("x", pos.getX());
            tag.putInt("y", pos.getY());
            tag.putInt("z", pos.getZ());
            tag.putBoolean("is_waxed", true);
            for (String side : List.of("front_text", "back_text")) {
                ListTag lines = new ListTag();
                for (int i = 0; i < 4; i++) lines.add(StringTag.valueOf(i == 1 || i == 2 ? "{\"translate\":\"" + s.get(3).getAsString() + "." + i + "\"}" : "\"\""));
                CompoundTag text = new CompoundTag();
                text.put("messages", lines);
                text.putString("color", "black");
                text.putBoolean("has_glowing_text", false);
                tag.put(side, text);
            }
            level.getChunk(pos).setBlockEntityNbt(tag);
        }
    }

    private static void mobs(Data d, WorldGenLevel level, int x0, int z0, RandomSource random) {
        for (var element : d.mobs) {
            JsonArray m = element.getAsJsonArray();
            int x = m.get(0).getAsInt() + d.ox, y = m.get(1).getAsInt(), z = m.get(2).getAsInt() + d.oz;
            if ((x & ~15) != x0 || (z & ~15) != z0) continue;
            if (!(EntityType.byString("minecraft:" + m.get(3).getAsString()).orElseThrow().create(level.getLevel()) instanceof Mob mob)) continue;
            mob.moveTo(x + 0.5, y, z + 0.5, random.nextFloat() * 360, 0);
            mob.setPersistenceRequired();
            // le chat cherche des structures autour de lui : interdit pendant la generation
            if (mob instanceof net.minecraft.world.entity.animal.Cat cat) BuiltInRegistries.CAT_VARIANT.getRandom(random).ifPresent(cat::setVariant);
            else if (mob instanceof net.minecraft.world.entity.animal.Wolf chien) {   // un chien de la ville : apprivoise, assis pres de chez lui
                chien.setTame(true, false);
                chien.setOrderedToSit(true);
                chien.setInSittingPose(true);
            }
            else mob.finalizeSpawn(level, level.getCurrentDifficultyAt(mob.blockPosition()), MobSpawnType.STRUCTURE, null);
            level.addFreshEntityWithPassengers(mob);
        }
    }
}
