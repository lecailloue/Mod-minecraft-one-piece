package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Ce que le joueur regarde : le voilier passe devant ce qui est derriere lui. */
@Mixin(GameRenderer.class)
abstract class GameRendererMixin {
    @Inject(method = "pick(F)V", at = @At("TAIL"))
    private void onepiecemod$aim(float partialTick, CallbackInfo info) { ShipClient.aim(partialTick); }
}
