package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.ship.ShipDeck;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Les echelles et les haubans du voilier se grimpent comme les echelles du jeu. */
@Mixin(LivingEntity.class)
abstract class LivingEntityMixin {
    @Inject(method = "onClimbable()Z", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$rigging(CallbackInfoReturnable<Boolean> result) {
        if (ShipDeck.climbing((LivingEntity) (Object) this)) result.setReturnValue(true);
    }
}
