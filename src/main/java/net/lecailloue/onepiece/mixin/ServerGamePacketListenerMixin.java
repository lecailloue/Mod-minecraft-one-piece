package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.ship.ShipDeck;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Celui qui dort dans une couchette est emmene par son bateau : c'est le serveur qui sait ou il est. Le jeu, lui, ramenerait le dormeur en arriere des que
 * son ordinateur a plus d'un bloc de retard, et le bateau partirait sans lui.
 */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class ServerGamePacketListenerMixin {
    @Shadow
    public ServerPlayer player;

    @Inject(method = "handleMovePlayer", cancellable = true, at = @At(value = "INVOKE", shift = At.Shift.AFTER,
            target = "Lnet/minecraft/network/protocol/PacketUtils;ensureRunningOnSameThread(Lnet/minecraft/network/protocol/Packet;Lnet/minecraft/network/PacketListener;Lnet/minecraft/server/level/ServerLevel;)V"))
    private void onepiecemod$asleep(ServerboundMovePlayerPacket packet, CallbackInfo info) {
        if (player.isSleeping() && ShipDeck.of(player) != null) info.cancel();
    }
}
