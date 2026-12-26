package net.lecailloue.onepiece.mixin;

import java.util.Set;
import net.lecailloue.onepiece.ship.ShipDeck;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.minecraft.server.level.ServerEntity;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerPlayerConnection;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Le serveur ne montre une entite qu'a ceux qui ont deja recu le morceau de monde ou elle se trouve : a pleine vitesse, ou apres un ordinateur fige, le
 * bateau s'effacerait sous les pieds de son propre equipage. Ceux qui sont a bord le voient toujours.
 */
@Mixin(targets = "net.minecraft.server.level.ChunkMap$TrackedEntity")
abstract class TrackedEntityMixin {
    @Shadow @Final
    ServerEntity serverEntity;
    @Shadow @Final
    Entity entity;
    @Shadow @Final
    private Set<ServerPlayerConnection> seenBy;

    @Inject(method = "updatePlayer", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$crew(ServerPlayer player, CallbackInfo info) {
        if (!(entity instanceof ShipEntity ship) || ShipDeck.of(player) != ship) return;
        if (seenBy.add(player.connection)) serverEntity.addPairing(player);
        info.cancel();
    }
}
