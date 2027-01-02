package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.StormDragon;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Ou apparait le dragon des tempetes : il garde l'ile de la foudre, et vient parfois quand un orage eclate sur Grand Line.
 * Vaincu, il ne revient qu'au bout de trois jours de jeu.
 */
public final class StormLair extends SavedData {
    private static final String NAME = "onepiece_storm_lair", ISLAND = "foudre", SWEETS = "bonbons";
    private static final int REBIRTH = 72000;
    private long next, nextGolem;

    static void init() { NeoForge.EVENT_BUS.addListener(StormLair::onTick); }

    private static StormLair of(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new Factory<>(StormLair::new, StormLair::load, null), NAME);
    }

    private static StormLair load(CompoundTag tag, HolderLookup.Provider registries) {
        StormLair lair = new StormLair();
        lair.next = tag.getLong("Next");
        lair.nextGolem = tag.getLong("NextGolem");
        return lair;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Next", next);
        tag.putLong("NextGolem", nextGolem);
        return tag;
    }

    /** Le dragon sauvage vient d'etre vaincu. */
    public static void slain(ServerLevel level) {
        StormLair lair = of(level);
        lair.next = level.getGameTime() + REBIRTH;
        lair.setDirty();
    }

    /** Le golem de l'ile des bonbons vient d'etre vaincu : lui aussi revient au bout de trois jours. */
    public static void fallen(ServerLevel level) {
        StormLair lair = of(level);
        lair.nextGolem = level.getGameTime() + REBIRTH;
        lair.setDirty();
    }

    /** Pour le livre des boss : tous deux sont prets a revenir. */
    static void pret(ServerLevel level) {
        StormLair lair = of(level);
        lair.next = lair.nextGolem = 0;
        lair.setDirty();
    }

    private static boolean on(String key, ServerPlayer player) {
        for (Islands.Island island : Islands.ALL) {
            if (island.key().equals(key) && Math.hypot(player.getX() - island.x(), player.getZ() - island.z()) < island.radius() * 0.8) return true;
        }
        return false;
    }

    /** Sur l'ile des bonbons, le golem se dresse a quelques pas du visiteur. */
    private static void golem(ServerPlayer player, ServerLevel level) {
        if (!on(SWEETS, player) || level.getGameTime() < of(level).nextGolem) return;
        if (!level.getEntitiesOfClass(net.lecailloue.onepiece.BiscuitGolem.class, player.getBoundingBox().inflate(200)).isEmpty()) return;
        for (int tries = 0; tries < 12; tries++) {
            double a = level.random.nextDouble() * Math.PI * 2, d = 20 + level.random.nextDouble() * 14, x = Math.floor(player.getX() + Math.cos(a) * d) + 0.5, z = Math.floor(player.getZ() + Math.sin(a) * d) + 0.5;
            if (!level.isPositionEntityTicking(BlockPos.containing(x, player.getY(), z))) continue;
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(x), (int) Math.floor(z));
            if (Math.abs(y - player.getY()) > 10 || !level.getFluidState(new BlockPos((int) Math.floor(x), y - 1, (int) Math.floor(z))).isEmpty()) continue;
            if (!level.noCollision(new net.minecraft.world.phys.AABB(x - 1.3, y + 1.1, z - 1.3, x + 1.3, y + 5, z + 1.3))) continue;
            net.lecailloue.onepiece.BiscuitGolem golem = OnePieceMod.BISCUIT_GOLEM.get().create(level);
            golem.moveTo(x, y, z, level.random.nextFloat() * 360, 0);
            golem.wild = true;
            level.addFreshEntity(golem);
            player.displayClientMessage(Component.translatable("onepiecemod.golem.wakes"), true);
            return;
        }
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 100 != 31) return;
        if (!(player.level() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || player.isSpectator()) return;
        if (level.getDifficulty() == Difficulty.PEACEFUL) return;
        golem(player, level);
        boolean home = on(ISLAND, player);
        // ailleurs, il faut un orage, et de la chance : une fois toutes les cinq minutes environ
        if (!home && (!level.isThundering() || level.random.nextInt(60) != 0)) return;
        if (level.getGameTime() < of(level).next) return;
        if (!level.getEntitiesOfClass(StormDragon.class, player.getBoundingBox().inflate(400)).isEmpty()) return;
        for (int tries = 0; tries < 10; tries++) {
            double a = level.random.nextDouble() * Math.PI * 2, d = 55 + level.random.nextDouble() * 25, x = player.getX() + Math.cos(a) * d, z = player.getZ() + Math.sin(a) * d;
            if (!level.isPositionEntityTicking(BlockPos.containing(x, player.getY(), z))) continue;
            summon(level, x, z);
            for (ServerPlayer near : level.players()) if (near.distanceToSqr(x, near.getY(), z) < 160 * 160) {
                near.displayClientMessage(Component.translatable("onepiecemod.storm_dragon.wakes"), true);
            }
            return;
        }
    }

    /** Fait apparaitre le dragon en plein ciel au-dessus de cet endroit. */
    public static StormDragon summon(ServerLevel level, double x, double z) {
        StormDragon dragon = OnePieceMod.STORM_DRAGON.get().create(level);
        double y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x), (int) Math.floor(z)) + 26;
        dragon.moveTo(x, y, z, level.random.nextFloat() * 360, 0);
        dragon.wild = true;
        level.addFreshEntity(dragon);
        level.playSound(null, x, y, z, SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.HOSTILE, 10, 0.7F);
        return dragon;
    }
}
