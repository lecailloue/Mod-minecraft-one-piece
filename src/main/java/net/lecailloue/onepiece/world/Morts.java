package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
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
 * Les squelettes de la prison et du vieux chateau (tools/ile23/morts.py, onepiece_morts.json). Dans une ile neuve ils sont deja la ; dans un monde d'avant eux, chacun se pose, une seule fois, quand on approche :
 * celui qu'un joueur a casse ne revient pas.
 */
public final class Morts extends SavedData {
    private static final String NAME = "onepiece_morts";

    private record Mort(BlockPos ou, String bloc, Direction face) {}

    private static List<Mort> tous;
    /** Ceux dont on s'est deja occupe. */
    private BitSet faits = new BitSet();

    static void init() { NeoForge.EVENT_BUS.addListener(Morts::onLevel); }

    private static List<Mort> tous() {
        if (tous == null) try (var in = Morts.class.getResourceAsStream("/onepiece_morts.json")) {
            List<Mort> l = new ArrayList<>();
            for (var e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                JsonArray a = e.getAsJsonArray();
                l.add(new Mort(new BlockPos(a.get(0).getAsInt() + Town.AX, a.get(1).getAsInt(), a.get(2).getAsInt() + Town.AZ), a.get(3).getAsString(), Direction.byName(a.get(4).getAsString())));
            }
            tous = l;
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_morts.json illisible", e);
        }
        return tous;
    }

    private static Morts load(CompoundTag tag, HolderLookup.Provider registries) {
        Morts m = new Morts();
        m.faits = BitSet.valueOf(tag.getLongArray("Faits"));
        return m;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLongArray("Faits", faits.toLongArray());
        return tag;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || level.getGameTime() % 40 != 21 || level.players().isEmpty()) return;
        Morts m = level.getDataStorage().computeIfAbsent(new Factory<>(Morts::new, Morts::load, null), NAME);
        List<Mort> l = tous();
        for (int i = m.faits.nextClearBit(0); i < l.size(); i = m.faits.nextClearBit(i + 1)) {
            Mort q = l.get(i);
            if (!level.isLoaded(q.ou) || level.players().stream().noneMatch(p -> p.blockPosition().closerThan(q.ou, 72))) continue;
            pose(level, q);
            m.faits.set(i);
            m.setDirty();
        }
    }

    private static void pose(ServerLevel level, Mort q) {
        BlockState s = level.getBlockState(q.ou);
        boolean vide = s.isAir() || s.getBlock() instanceof TownBlocks.Facing && !s.isCollisionShapeFullBlock(level, q.ou) && s.getFluidState().isEmpty();   // ou un bout de tapis, des gravats
        if (!vide || !level.getBlockState(q.ou.below()).isSolidRender(level, q.ou.below())) return;
        level.setBlock(q.ou, etat(q), 3);
    }

    private static BlockState etat(Mort q) { return BuiltInRegistries.BLOCK.get(OnePieceMod.id(q.bloc)).defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, q.face); }

    /** Pour les essais (WorldTest) : chacun est a sa place dans une ile neuve, sur un sol plein. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        for (Mort q : tous()) {
            level.getChunk(q.ou);
            if (!level.getBlockState(q.ou).equals(etat(q))) mal.append(q).append(" : ").append(level.getBlockState(q.ou)).append(" ; ");
            else if (level.getBlockState(q.ou.below()).getCollisionShape(level, q.ou.below()).isEmpty()) mal.append(q).append(" flotte ; ");
        }
        return tous().size() < 20 ? mal + "il n'y en a que " + tous().size() : mal.toString();
    }
}
