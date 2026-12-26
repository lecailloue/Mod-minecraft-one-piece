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
 * Le serveur se mefie des joueurs qui avancent trop vite, et les ramene en arriere : a bord d'un bateau lance a pleine vitesse, il partirait sans eux.
 */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class ServerGamePacketListenerMixin {
    @Shadow
    public ServerPlayer player;
    @Shadow
    private double firstGoodX, firstGoodY, firstGoodZ;

    @Inject(method = "handleMovePlayer", cancellable = true, at = @At(value = "INVOKE", shift = At.Shift.AFTER,
            target = "Lnet/minecraft/network/protocol/PacketUtils;ensureRunningOnSameThread(Lnet/minecraft/network/protocol/Packet;Lnet/minecraft/network/PacketListener;Lnet/minecraft/server/level/ServerLevel;)V"))
    private void onepiecemod$aboard(ServerboundMovePlayerPacket packet, CallbackInfo info) {
        if (ShipDeck.of(player) == null) return;
        // celui qui dort dans une couchette est emmene par son bateau : c'est le serveur qui sait ou il est
        if (player.isSleeping()) info.cancel();
        else if (packet.hasPosition() && ShipDeck.carried(player, packet.getX(0), packet.getY(0), packet.getZ(0))) {
            // son ordinateur s'est fige un instant : le bond qu'il vient de faire est celui du bateau
            firstGoodX = packet.getX(0);
            firstGoodY = packet.getY(0);
            firstGoodZ = packet.getZ(0);
        }
    }
}
