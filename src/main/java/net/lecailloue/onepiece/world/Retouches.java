package net.lecailloue.onepiece.world;

import com.google.gson.JsonParser;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * Ce que les mises a jour ajoutent a l'ile d'automne, pour les mondes deja crees (tools/ile23/retouches.py) : case par case, ce qu'il y avait et ce qu'il y a maintenant. Quand on approche, chaque chunk est repris une fois ;
 * une case ne change que si elle est encore comme l'ile l'avait laissee : ce qu'un joueur a bati, casse ou pose reste comme il l'a voulu. Dans une ile neuve, tout est deja la.
 */
public final class Retouches extends SavedData {
    private static final String NAME = "onepiece_retouches23";

    /** Une case : sa place dans le chunk (x sur 4 bits, z sur 4, y sur 8), l'ancien bloc, le nouveau. */
    private record Plan(int x0, int z0, String[] noms, BlockState[] etats, Map<Long, int[]> chunks, long marque) {}

    private static Plan plan;
    private final LongOpenHashSet faits = new LongOpenHashSet();
    private long marque;

    static void init() { NeoForge.EVENT_BUS.addListener(Retouches::onLevel); }

    private static synchronized Plan plan() {
        if (plan != null) return plan;
        byte[] tout;
        try (var f = Retouches.class.getResourceAsStream("/onepiece_retouches23.bin.lz")) {
            tout = Serre.ouvre(f);
        } catch (IOException e) {
            throw new UncheckedIOException("onepiece_retouches23.bin.lz illisible", e);
        }
        try (DataInputStream in = new DataInputStream(new ByteArrayInputStream(tout))) {
            byte[] tete = new byte[in.readInt()];
            in.readFully(tete);
            var o = JsonParser.parseString(new String(tete, StandardCharsets.UTF_8)).getAsJsonObject();
            var l = o.getAsJsonArray("palette");
            String[] noms = new String[l.size()];
            for (int i = 0; i < noms.length; i++) noms[i] = l.get(i).getAsString();
            Map<Long, int[]> chunks = new HashMap<>();
            for (int n = in.readInt(); n > 0; n--) {
                int cx = in.readUnsignedShort(), cz = in.readUnsignedShort(), m = in.readUnsignedShort();
                int[] c = new int[m * 2];
                for (int i = 0; i < m; i++) {
                    c[i * 2] = in.readUnsignedByte() << 8 | in.readUnsignedByte();
                    c[i * 2 + 1] = in.readUnsignedShort() << 16 | in.readUnsignedShort();
                }
                chunks.put(ChunkPos.asLong(cx, cz), c);
            }
            return plan = new Plan(o.get("x0").getAsInt(), o.get("z0").getAsInt(), noms, new BlockState[noms.length], chunks, java.util.Arrays.hashCode(tout));
        } catch (IOException e) {
            throw new UncheckedIOException("onepiece_retouches23.bin.lz illisible", e);
        }
    }

    private static Retouches load(CompoundTag tag, HolderLookup.Provider registries) {
        Retouches r = new Retouches();
        r.marque = tag.getLong("Marque");
        for (long c : tag.getLongArray("Faits")) r.faits.add(c);
        return r;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Marque", marque);
        tag.putLongArray("Faits", faits.toLongArray());
        return tag;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || level.getGameTime() % 4 != 2) return;
        for (ServerPlayer p : level.players()) {
            if (Math.abs(p.getX() - Town.AX) > 760 || Math.abs(p.getZ() - Town.AZ) > 760) continue;
            Plan d = plan();
            Retouches r = level.getDataStorage().computeIfAbsent(new Factory<>(Retouches::new, Retouches::load, null), NAME);
            if (r.marque != d.marque) {   // une nouvelle version : on reprend tout
                r.marque = d.marque;
                r.faits.clear();
                r.setDirty();
            }
            ChunkPos ici = p.chunkPosition();
            long mieux = Long.MIN_VALUE;
            int loin = 9;
            for (int a = -8; a <= 8; a++) for (int b = -8; b <= 8; b++) {
                int e = Math.max(Math.abs(a), Math.abs(b));
                long c = cle(d, ici.x + a, ici.z + b);
                if (e < loin && d.chunks.containsKey(c) && !r.faits.contains(c) && level.hasChunk(ici.x + a, ici.z + b)) {
                    mieux = c;
                    loin = e;
                }
            }
            if (mieux == Long.MIN_VALUE) continue;
            applique(level, d, mieux);
            r.faits.add(mieux);
            r.setDirty();
            return;
        }
    }

    /** Le numero de ce chunk du monde dans le plan de l'ile. */
    private static long cle(Plan d, int cx, int cz) { return ChunkPos.asLong(cx - (d.x0 + Town.AX >> 4), cz - (d.z0 + Town.AZ >> 4)); }

    private static BlockState etat(Plan d, int i) {
        if (d.etats[i] == null) d.etats[i] = Town.etat(d.noms[i]);
        return d.etats[i];
    }

    /** Cette case du monde fait-elle partie de ce qui a change ? */
    static boolean touche(BlockPos p) {
        Plan d = plan();
        int[] c = d.chunks.get(cle(d, p.getX() >> 4, p.getZ() >> 4));
        int ou = (p.getX() & 15) << 12 | (p.getZ() & 15) << 8 | p.getY();
        if (c != null) for (int i = 0; i < c.length; i += 2) if (c[i] == ou) return true;
        return false;
    }

    /** Rend {les cases changees, celles qui etaient deja bonnes, celles qu'on a laissees}. */
    private static int[] applique(ServerLevel level, Plan d, long chunk) {
        int ox = (ChunkPos.getX(chunk) << 4) + d.x0 + Town.AX, oz = (ChunkPos.getZ(chunk) << 4) + d.z0 + Town.AZ;
        int[] c = d.chunks.get(chunk), n = new int[3];
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i < c.length; i += 2) {
            pos.set(ox + (c[i] >> 12), c[i] & 255, oz + (c[i] >> 8 & 15));
            int avant = c[i + 1] >>> 16, apres = c[i + 1] & 0xFFFF;
            boolean coffre = d.noms[apres].startsWith("@");
            BlockState la = level.getBlockState(pos);
            if (!coffre && la == etat(d, apres)) {
                n[1]++;
                continue;
            }
            // l'ancien bloc est toujours la ; ou la roche que l'ile avait laissee
            boolean intact = d.noms[avant].startsWith("@") ? false : d.noms[avant].isEmpty() ? Town.roche(la) : la == etat(d, avant);
            if (!intact) {
                n[2]++;
                continue;
            }
            if (coffre) Town.coffre(level, level.random, pos.immutable(), d.noms[apres]);
            else level.setBlock(pos, etat(d, apres), 2 | 16);
            n[0]++;
        }
        return n;
    }

    /** Pour les essais (WorldTest) : tous les noms existent ; dans une ile neuve il n'y a rien a faire ; un chunk remis comme avant se refait. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        Plan d = plan();
        StringBuilder mal = new StringBuilder();
        for (int i = 0; i < d.noms.length; i++) if (!d.noms[i].startsWith("@") && !d.noms[i].isEmpty() && !d.noms[i].endsWith(":air") && etat(d, i).isAir()) mal.append("bloc inconnu : ").append(d.noms[i]).append(" ; ");
        long gros = 0;
        for (var e : d.chunks.entrySet()) if (gros == 0 || e.getValue().length > d.chunks.get(gros).length) gros = e.getKey();
        if (gros == 0) return mal.toString();
        int ox = (ChunkPos.getX(gros) << 4) + d.x0 + Town.AX, oz = (ChunkPos.getZ(gros) << 4) + d.z0 + Town.AZ;
        level.getChunk(ox >> 4, oz >> 4);
        int[] neuf = applique(level, d, gros), c = d.chunks.get(gros);
        if (neuf[0] > 0) mal.append("dans une ile neuve, ").append(neuf[0]).append(" cases changent ; ");
        for (int i = 0; i < c.length; i += 2) {
            int avant = c[i + 1] >>> 16;
            if (!d.noms[avant].isEmpty() && !d.noms[avant].startsWith("@")) level.setBlock(new BlockPos(ox + (c[i] >> 12), c[i] & 255, oz + (c[i] >> 8 & 15)), etat(d, avant), 2 | 16);
        }
        int[] refait = applique(level, d, gros);
        OnePieceMod.LOGGER.info("[SELFTEST] retouches : {} chunks ; le plus gros, {} cases : neuf {}, refait {}", d.chunks.size(), c.length / 2, java.util.Arrays.toString(neuf), java.util.Arrays.toString(refait));
        if (refait[0] < c.length / 4) mal.append("un chunk d'avant ne se refait pas : ").append(refait[0]).append(" sur ").append(c.length / 2).append(" ; ");
        return mal.toString();
    }
}
