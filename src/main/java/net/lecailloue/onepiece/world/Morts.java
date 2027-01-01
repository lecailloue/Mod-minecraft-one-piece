package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.List;

/**
 * Les retouches de l'ile d'automne (tools/ile23/morts.py, onepiece_morts.json) : les squelettes, le vieux tapis rouge, les coffres et tout ce qu'on a ajoute dans la prison et le vieux chateau. Dans une ile neuve tout est deja la ;
 * dans un monde d'avant, chaque case change une seule fois, quand on approche, et seulement si elle est encore comme l'ile l'avait laissee : ce qu'un joueur a bati ou casse reste comme il l'a voulu.
 */
public final class Morts extends SavedData {
    private static final String NAME = "onepiece_morts";

    /** avant : ce que l'ile avait mis la ; apres : ce qu'il y faut. Un nom en « @ » est un coffre (Town.coffre). */
    private record Retouche(BlockPos ou, BlockState avant, String apres) {
        /** La meme d'une version a l'autre, tant qu'on veut la meme chose au meme endroit. */
        long clef() { return ou.asLong() * 0x9E3779B97F4A7C15L + apres.hashCode(); }
    }

    private static List<Retouche> toutes;
    private static int morts;
    /** Celles dont on s'est deja occupe. */
    private BitSet faites = new BitSet();

    static void init() { NeoForge.EVENT_BUS.addListener(Morts::onLevel); }

    private static BlockState etat(String nom) {
        try {
            return nom.startsWith("@") ? Blocks.CHEST.defaultBlockState() : BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), nom, false).blockState();
        } catch (CommandSyntaxException e) {
            throw new IllegalStateException("onepiece_morts.json : " + nom, e);
        }
    }

    private static List<Retouche> toutes() {
        if (toutes == null) try (var in = Morts.class.getResourceAsStream("/onepiece_morts.json")) {
            List<Retouche> l = new ArrayList<>();
            var o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonArray noms = o.getAsJsonArray("noms");
            for (var e : o.getAsJsonArray("retouches")) {
                JsonArray a = e.getAsJsonArray();
                l.add(new Retouche(new BlockPos(a.get(0).getAsInt() + Town.AX, a.get(1).getAsInt(), a.get(2).getAsInt() + Town.AZ), etat(noms.get(a.get(3).getAsInt()).getAsString()), noms.get(a.get(4).getAsInt()).getAsString()));
            }
            morts = o.get("morts").getAsInt();
            toutes = l;
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_morts.json illisible", e);
        }
        return toutes;
    }

    private static Morts load(CompoundTag tag, HolderLookup.Provider registries) {
        Morts m = new Morts();
        // avant la 0.136, on notait des numeros, que chaque nouvelle liste decalait : on repart alors de zero, et chaque case dira elle-meme si elle est deja faite
        LongOpenHashSet clefs = new LongOpenHashSet(tag.getLongArray("Clefs"));
        List<Retouche> l = toutes();
        for (int i = 0; i < l.size(); i++) if (clefs.contains(l.get(i).clef())) m.faites.set(i);
        return m;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        List<Retouche> l = toutes();
        tag.putLongArray("Clefs", faites.stream().filter(i -> i < l.size()).mapToLong(i -> l.get(i).clef()).toArray());
        return tag;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || level.getGameTime() % 40 != 21 || level.players().isEmpty()) return;
        Morts m = level.getDataStorage().computeIfAbsent(new Factory<>(Morts::new, Morts::load, null), NAME);
        List<Retouche> l = toutes();
        if (m.faites.cardinality() == l.size()) return;
        for (int i = m.faites.nextClearBit(0); i < l.size(); i = m.faites.nextClearBit(i + 1)) {
            Retouche r = l.get(i);
            if (level.players().stream().noneMatch(p -> p.blockPosition().closerThan(r.ou, 90)) || !level.isLoaded(r.ou)) continue;
            pose(level, r);
            m.faites.set(i);
            m.setDirty();
        }
    }

    /** La mousse a pu gagner une pierre depuis : c'est toujours la meme. */
    private static boolean pareil(BlockState a, BlockState b) {
        return a.is(b.getBlock()) || BuiltInRegistries.BLOCK.getKey(a.getBlock()).getPath().replace("_moussue", "").equals(BuiltInRegistries.BLOCK.getKey(b.getBlock()).getPath().replace("_moussue", ""));
    }

    private static void pose(ServerLevel level, Retouche r) {
        BlockState la = level.getBlockState(r.ou);
        String n = BuiltInRegistries.BLOCK.getKey(la.getBlock()).getPath();
        boolean feuilles = n.startsWith("feuilles_tombees") || n.startsWith("lierre") || n.startsWith("touffe_");   // ce que le vent a pousse la
        if (!pareil(la, r.avant) && !(r.avant.isAir() && feuilles)) return;
        if (!Town.coffre(level, level.random, r.ou, r.apres)) level.setBlock(r.ou, etat(r.apres), 2);
    }

    /** Pour les essais (WorldTest) : dans une ile neuve, tout est a sa place, et chaque coffre a son butin. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        int coffres = 0, faux = 0;
        for (Retouche r : toutes()) {
            if (Retouches.touche(r.ou)) continue;   // repris depuis par une mise a jour
            level.getChunk(r.ou);
            BlockState la = level.getBlockState(r.ou), but = etat(r.apres);
            if (r.apres.startsWith("@")) {
                if (level.getBlockEntity(r.ou) instanceof net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity c) {
                    c.unpackLootTable(null);
                    if (c.isEmpty()) mal.append("coffre vide en ").append(r.ou).append(" ; ");
                    else coffres++;
                } else mal.append("pas de coffre en ").append(r.ou).append(" : ").append(la).append(" ; ");
            } else if (!pareil(la, but) && !but.isAir() && ++faux < 12) mal.append(r.apres).append(" en ").append(r.ou).append(" : ").append(la).append(" ; ");
        }
        OnePieceMod.LOGGER.info("[SELFTEST] vieux chateau et prison : {} cases, {} squelettes, {} coffres", toutes().size(), morts, coffres);
        return morts < 40 || coffres < 12 ? mal + "il n'y a que " + morts + " squelettes et " + coffres + " coffres" : mal.toString();
    }
}
