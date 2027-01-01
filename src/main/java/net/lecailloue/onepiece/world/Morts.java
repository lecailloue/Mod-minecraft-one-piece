package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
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
 * Les retouches de l'ile d'automne (tools/ile23/morts.py et tapis.py, onepiece_morts.json) : les squelettes de la prison et du vieux chateau, et leur vieux tapis rouge. Dans une ile neuve tout est deja la ;
 * dans un monde d'avant, chaque chose se pose, une seule fois, quand on approche. Un squelette casse par un joueur ne revient pas.
 */
public final class Morts extends SavedData {
    private static final String NAME = "onepiece_morts";

    private record Retouche(BlockPos ou, BlockState etat, boolean tapis) {}

    private static List<Retouche> toutes;
    /** Celles dont on s'est deja occupe. */
    private BitSet faites = new BitSet();

    static void init() { NeoForge.EVENT_BUS.addListener(Morts::onLevel); }

    private static List<Retouche> toutes() {
        if (toutes == null) try (var in = Morts.class.getResourceAsStream("/onepiece_morts.json")) {
            List<Retouche> l = new ArrayList<>();
            var o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (String quoi : new String[] {"tapis", "morts"}) for (var e : o.getAsJsonArray(quoi)) {
                JsonArray a = e.getAsJsonArray();
                l.add(new Retouche(new BlockPos(a.get(0).getAsInt() + Town.AX, a.get(1).getAsInt(), a.get(2).getAsInt() + Town.AZ), BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), a.get(3).getAsString(), false).blockState(), quoi.equals("tapis")));
            }
            toutes = l;
        } catch (IOException | CommandSyntaxException e) {
            throw new IllegalStateException("onepiece_morts.json illisible", e);
        }
        return toutes;
    }

    private static Morts load(CompoundTag tag, HolderLookup.Provider registries) {
        Morts m = new Morts();
        m.faites = BitSet.valueOf(tag.getLongArray("Faites"));
        return m;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLongArray("Faites", faites.toLongArray());
        return tag;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || level.getGameTime() % 40 != 21 || level.players().isEmpty()) return;
        Morts m = level.getDataStorage().computeIfAbsent(new Factory<>(Morts::new, Morts::load, null), NAME);
        List<Retouche> l = toutes();
        for (int i = m.faites.nextClearBit(0); i < l.size(); i = m.faites.nextClearBit(i + 1)) {
            Retouche r = l.get(i);
            if (!level.isLoaded(r.ou) || level.players().stream().noneMatch(p -> p.blockPosition().closerThan(r.ou, 80))) continue;
            pose(level, r);
            m.faites.set(i);
            m.setDirty();
        }
    }

    /** On ne touche qu'a ce que l'ile avait mis la : du vide, du tapis, des gravats. */
    private static void pose(ServerLevel level, Retouche r) {
        BlockState s = level.getBlockState(r.ou);
        if (s.equals(r.etat)) return;
        String n = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
        boolean tapis = n.startsWith("tapis_") || n.startsWith("marche_tapis_");
        if (r.tapis ? tapis || s.isAir() && !r.etat.isAir() && !n.startsWith("marche") : tapis || s.isAir() || n.startsWith("gravats_") || n.startsWith("pierre_tombee_") || n.equals("planche_cassee")) {
            if (!r.etat.isAir() && level.getBlockState(r.ou.below()).getCollisionShape(level, r.ou.below()).isEmpty()) return;
            level.setBlock(r.ou, r.etat, 2);
        }
    }

    /** Pour les essais (WorldTest) : dans une ile neuve, tout est a sa place, sur un sol. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        int morts = 0;
        for (Retouche r : toutes()) {
            level.getChunk(r.ou);
            if (!r.tapis) morts++;
            if (!level.getBlockState(r.ou).equals(r.etat)) mal.append(r.etat).append(" en ").append(r.ou).append(" : ").append(level.getBlockState(r.ou)).append(" ; ");
            else if (!r.etat.isAir() && level.getBlockState(r.ou.below()).getCollisionShape(level, r.ou.below()).isEmpty()) mal.append(r.etat).append(" flotte en ").append(r.ou).append(" ; ");
        }
        return morts < 40 ? mal + "il n'y a que " + morts + " squelettes" : mal.toString();
    }
}
