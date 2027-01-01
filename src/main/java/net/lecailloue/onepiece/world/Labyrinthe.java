package net.lecailloue.onepiece.world;

import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * Le labyrinthe de grottes, sous la mine d'or de l'ile d'automne (tools/ile23/labyrinthe.py). Dans une ile neuve il est deja la. Dans un monde d'avant, il se creuse morceau par morceau quand on approche de la montagne,
 * et seulement dans la roche encore intacte (Town.creuse) : ce qu'un joueur a bati ou creuse reste comme il l'a voulu.
 */
public final class Labyrinthe extends SavedData {
    private static final String NAME = "onepiece_labyrinthe";
    /** L'etendue du labyrinthe, dans le repere de l'ile. */
    private static final int XA = -440, XB = -190, ZA = -406, ZB = -248;
    private final LongOpenHashSet faits = new LongOpenHashSet();

    static void init() { NeoForge.EVENT_BUS.addListener(Labyrinthe::onLevel); }

    private static Labyrinthe load(CompoundTag tag, HolderLookup.Provider registries) {
        Labyrinthe l = new Labyrinthe();
        for (long c : tag.getLongArray("Faits")) l.faits.add(c);
        return l;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLongArray("Faits", faits.toLongArray());
        return tag;
    }

    /** Ce point de l'ile est-il dans l'etendue du labyrinthe ? */
    static boolean dedans(int x, int z) { return x >= XA && x < XB && z >= ZA && z < ZB; }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || level.getGameTime() % 5 != 3) return;
        for (ServerPlayer p : level.players()) {
            double x = p.getX() - Town.AX, z = p.getZ() - Town.AZ;
            if (x < XA - 110 || x > XB + 110 || z < ZA - 110 || z > ZB + 110) continue;
            Labyrinthe l = level.getDataStorage().computeIfAbsent(new Factory<>(Labyrinthe::new, Labyrinthe::load, null), NAME);
            ChunkPos ici = p.chunkPosition(), mieux = null;
            for (int a = -7; a <= 7; a++) for (int b = -7; b <= 7; b++) {
                ChunkPos c = new ChunkPos(ici.x + a, ici.z + b);
                if (c.getMaxBlockX() - Town.AX < XA || c.getMinBlockX() - Town.AX >= XB || c.getMaxBlockZ() - Town.AZ < ZA || c.getMinBlockZ() - Town.AZ >= ZB || l.faits.contains(c.toLong()) || !level.hasChunk(c.x, c.z)) continue;
                if (mieux == null || c.getChessboardDistance(ici) < mieux.getChessboardDistance(ici)) mieux = c;
            }
            if (mieux == null) continue;
            Town.creuse(level, mieux.x, mieux.z);
            l.faits.add(mieux.toLong());
            l.setDirty();
            return;
        }
    }

    /** Pour les essais (WorldTest) : chaque grande grotte est la, et un morceau rebouche se recreuse tout seul. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        int n = 0;
        for (Elyshimasi.Lieu l : Automne.LIEUX) {
            if (!l.cle().startsWith("labyrinthe")) continue;
            BlockPos p = new BlockPos(l.x() + Town.AX, l.y(), l.z() + Town.AZ);
            level.getChunk(p);
            if (!level.getBlockState(p).getCollisionShape(level, p).isEmpty() || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty()) mal.append(l.cle()).append(" est bouche : ").append(level.getBlockState(p)).append(" ; ");
            if (level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()) mal.append(l.cle()).append(" n'a pas de sol ; ");
            n++;
        }
        if (n < 10) mal.append("il n'y a que ").append(n).append(" grottes ; ");
        ChunkPos c = new ChunkPos(new BlockPos(Town.AX - 388, 58, Town.AZ - 286));
        int avant = Town.compare(level, c.x, c.z)[1];
        for (BlockPos p : BlockPos.betweenClosed(c.getMinBlockX(), 46, c.getMinBlockZ(), c.getMaxBlockX(), 78, c.getMaxBlockZ())) level.setBlock(p, Blocks.STONE.defaultBlockState(), 2);
        int bouche = Town.compare(level, c.x, c.z)[1], creuses = Town.creuse(level, c.x, c.z), apres = Town.compare(level, c.x, c.z)[1];
        OnePieceMod.LOGGER.info("[SELFTEST] labyrinthe : {} grottes ; un morceau rebouche : {} cases fausses, {} recreusees, {} encore fausses (d'abord {})", n, bouche, creuses, apres, avant);
        return bouche < 1000 || apres > avant + 40 ? mal + "il ne se recreuse pas : " + Town.odd : mal.toString();
    }
}
