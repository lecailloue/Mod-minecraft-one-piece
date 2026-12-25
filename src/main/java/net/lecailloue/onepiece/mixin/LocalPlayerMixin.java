package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Celui qui dort dans une couchette suit le bateau : c'est le serveur qui sait ou il est, il n'a rien a lui dire. */
@Mixin(LocalPlayer.class)
abstract class LocalPlayerMixin {
    @Inject(method = "sendPosition()V", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$asleep(CallbackInfo info) {
        if (ShipClient.dreaming()) info.cancel();
    }
}
