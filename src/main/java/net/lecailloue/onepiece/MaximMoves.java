package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;

/** Monter sur l'arche et en redescendre, sous forme d'eclair. */
final class MaximMoves {
    static void board(ServerPlayer player, MaximEntity ark) {
        if (player.isShiftKeyDown()) {
            ark.discard();
            Powers.session(player).ark = null;
            return;
        }
        Vec3 from = player.position(), to;
        if (ark.onDeck(player)) {
            // le sol, sous le pont
            BlockPos.MutableBlockPos pos = BlockPos.containing(from.x, ark.getY() - 3, from.z).mutable();
            var level = player.serverLevel();
            while (pos.getY() > level.getMinBuildHeight() && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) {
                pos.move(0, -1, 0);
            }
            to = new Vec3(from.x, pos.getY() + 1, from.z);
        } else {
            // a l'arriere du pont, face au coeur d'energie
            Vec3 way = Vec3.directionFromRotation(0, ark.getYRot());
            to = ark.position().add(way.scale(-10)).add(0, 0.05, 0);
        }
        GoroEntity.bolt(player, from.add(0, 1, 0), to.add(0, 1, 0), true);
        float pitch = ark.onDeck(player) ? 0 : -22;
        player.teleportTo(player.serverLevel(), to.x, to.y, to.z, ark.getYRot(), pitch);
        player.moveTo(to.x, to.y, to.z, ark.getYRot(), pitch);
        player.fallDistance = 0;
        player.level().playSound(null, player.blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 1.5F, 1.5F);
    }

    private MaximMoves() {}
}
