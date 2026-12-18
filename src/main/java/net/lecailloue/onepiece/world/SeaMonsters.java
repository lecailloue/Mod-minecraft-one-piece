package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SeaMonster;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.List;

/** Les monstres marins apparaissent dans l'eau profonde de Grand Line, loin des joueurs. */
public final class SeaMonsters {
    /** Au plus trois monstres autour d'un joueur. */
    private static final int MAX = 3;
    /** Il faut au moins ce nombre de blocs d'eau sous la surface pour qu'un monstre apparaisse. */
    public static final int DEEP = 45;

    static void init() {
        NeoForge.EVENT_BUS.addListener(SeaMonsters::onTick);
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 100 != 7) return;
        if (!(player.level() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || player.isSpectator()) return;
        List<SeaMonster> near = level.getEntitiesOfClass(SeaMonster.class, player.getBoundingBox().inflate(250, 400, 250));
        // trop loin de tout joueur : le monstre s'en va
        for (SeaMonster far : near) {
            if (level.getNearestPlayer(far, 330) == null) far.discard();
        }
        if (near.size() >= MAX) return;
        for (int tries = 0; tries < 12; tries++) {
            double angle = level.random.nextDouble() * Math.PI * 2, distance = 95 + level.random.nextDouble() * 70;
            double x = player.getX() + Math.cos(angle) * distance, z = player.getZ() + Math.sin(angle) * distance;
            double y = spot(level, x, z);
            if (Double.isNaN(y)) continue;
            boolean crowded = false;
            for (SeaMonster other : near) if (other.distanceToSqr(x, y, z) < 120 * 120) crowded = true;
            if (crowded) continue;
            SeaMonster.Kind kind = SeaMonster.Kind.values()[level.random.nextInt(SeaMonster.Kind.values().length)];
            spawn(level, kind, x, y, z, level.random.nextFloat() * 360);
            return;
        }
    }

    public static SeaMonster spawn(ServerLevel level, SeaMonster.Kind kind, double x, double y, double z, float yaw) {
        SeaMonster monster = OnePieceMod.SEA.get(kind).get().create(level);
        monster.moveTo(x, y, z, yaw, 0);
        monster.yBodyRot = monster.yHeadRot = yaw;
        level.addFreshEntity(monster);
        return monster;
    }

    /** Une hauteur ou un monstre peut apparaitre ici (en eau profonde, a mi-hauteur), ou NaN. */
    public static double spot(ServerLevel level, double x, double z) {
        double floor = Terrain.height(x, z);
        if (Terrain.SEA - floor < DEEP) return Double.NaN;
        // pas pres d'une ile : le fond doit etre profond aussi tout autour
        for (int dx = -50; dx <= 50; dx += 50) {
            for (int dz = -50; dz <= 50; dz += 50) if (Terrain.SEA - Terrain.height(x + dx, z + dz) < DEEP - 10) return Double.NaN;
        }
        double low = floor + 18, high = Terrain.SEA - 24;
        if (high <= low) return Double.NaN;
        double y = low + (high - low) * level.random.nextDouble();
        for (int dx = -40; dx <= 40; dx += 40) {
            for (int dz = -40; dz <= 40; dz += 40) {
                BlockPos pos = BlockPos.containing(x + dx, y + 5, z + dz);
                if (!level.hasChunkAt(pos) || !level.getFluidState(pos).is(FluidTags.WATER)) return Double.NaN;
            }
        }
        return y;
    }

    private SeaMonsters() {}
}
