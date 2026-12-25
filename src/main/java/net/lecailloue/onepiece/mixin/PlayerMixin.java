package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.ship.ShipDeck;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Accroupi sur le pont, le jeu ne voit que le vide et retiendrait le joueur : il y a des planches dessous. */
@Mixin(Player.class)
abstract class PlayerMixin {
    @Inject(method = "canFallAtLeast(DDF)Z", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$planks(double dx, double dz, float depth, CallbackInfoReturnable<Boolean> result) {
        if (ShipDeck.supported((Player) (Object) this, dx, dz, depth)) result.setReturnValue(false);
    }
}
