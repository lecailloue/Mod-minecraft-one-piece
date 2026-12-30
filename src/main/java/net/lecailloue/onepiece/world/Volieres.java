package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.Oiseau;
import net.lecailloue.onepiece.Oiseau.Kind;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.List;

/** Un peu de vie sur les iles dessinees : quelques oiseaux et papillons autour de chaque joueur, chacun dans son decor. */
final class Volieres {
    /** Combien de chaque sorte autour d'un joueur (mouette, grue, hirondelle, papillon). */
    private static final int[] VOULU = {9, 4, 7, 7};

    static void init() { NeoForge.EVENT_BUS.addListener(Volieres::onTick); }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 20 != 11 || player.isSpectator()) return;
        if (!(player.level() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || !Town.covers(player.getX(), player.getZ())) return;
        if (player.getY() < level.getHeight(Heightmap.Types.MOTION_BLOCKING, player.getBlockX(), player.getBlockZ()) - 14) return;   // pas d'oiseaux dans les grottes
        int[] n = new int[4];
        for (Oiseau o : level.getEntitiesOfClass(Oiseau.class, player.getBoundingBox().inflate(72, 60, 72))) n[o.kind().ordinal()]++;
        boolean jour = level.getDayTime() % 24000 < 12800;
        for (int tries = 0; tries < 6; tries++) {
            double a = level.random.nextDouble() * Math.PI * 2, d = 18 + level.random.nextDouble() * 36;
            int x = (int) Math.floor(player.getX() + Math.cos(a) * d), z = (int) Math.floor(player.getZ() + Math.sin(a) * d);
            if (!level.hasChunkAt(new BlockPos(x, 64, z))) continue;
            Kind kind = Kind.values()[level.random.nextInt(4)];
            if (n[kind.ordinal()] >= VOULU[kind.ordinal()] || !jour && (kind == Kind.HIRONDELLE || kind == Kind.PAPILLON)) continue;
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
            BlockPos sol = new BlockPos(x, y - 1, z), pied = sol.above();
            boolean eau = level.getFluidState(sol).is(FluidTags.WATER);
            int haut = 0, nombre = 1;
            switch (kind) {
                case MOUETTE -> {
                    if (y > Terrain.SEA + 8 || !eau && !rive(level, x, z, 14)) continue;
                    haut = 8 + level.random.nextInt(8);
                    nombre = 1 + level.random.nextInt(3);
                }
                case GRUE -> {
                    if (eau || !level.getBlockState(pied).getCollisionShape(level, pied).isEmpty() || !rive(level, x, z, 5) || y > 140) continue;
                    if (!level.getBlockState(sol).isFaceSturdy(level, sol, net.minecraft.core.Direction.UP) || player.distanceToSqr(x, y, z) < 400) continue;
                    nombre = 1 + level.random.nextInt(2);
                }
                case HIRONDELLE -> {
                    String lieu = Elyshimasi.ici(x, y, z, 30);
                    if (lieu == null) continue;
                    haut = 6 + level.random.nextInt(6);
                    nombre = 2 + level.random.nextInt(3);
                }
                default -> {
                    if (!Nature.fleurie(level.getBlockState(pied))) continue;
                    haut = 1;
                    nombre = 1 + level.random.nextInt(3);
                }
            }
            for (int i = 0; i < nombre; i++) {
                Oiseau o = OnePieceMod.OISEAUX.get(kind).get().create(level);
                if (o == null) return;
                o.moveTo(x + 0.5 + (level.random.nextDouble() - 0.5) * 3, y + haut, z + 0.5 + (level.random.nextDouble() - 0.5) * 3, level.random.nextFloat() * 360, 0);
                if (!level.noCollision(o)) {
                    o.discard();
                    continue;
                }
                o.finalizeSpawn(level, level.getCurrentDifficultyAt(o.blockPosition()), MobSpawnType.NATURAL, null);
                o.lache();
                level.addFreshEntity(o);
            }
            return;
        }
    }

    /** De l'eau a quelques pas, mer ou lac. */
    private static boolean rive(ServerLevel level, int x, int z, int r) {
        for (int[] c : List.of(new int[] {r, 0}, new int[] {-r, 0}, new int[] {0, r}, new int[] {0, -r}, new int[] {r / 2, r / 2}, new int[] {-r / 2, r / 2}, new int[] {r / 2, -r / 2}, new int[] {-r / 2, -r / 2})) {
            BlockPos p = new BlockPos(x + c[0], 64, z + c[1]);
            if (level.hasChunkAt(p) && level.getFluidState(p.atY(level.getHeight(Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()) - 1)).is(FluidTags.WATER)) return true;
        }
        return false;
    }

    private Volieres() {}
}
