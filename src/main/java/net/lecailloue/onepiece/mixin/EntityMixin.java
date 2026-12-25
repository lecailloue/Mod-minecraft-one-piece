package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.ship.ShipDeck;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Les parois et les ponts du voilier arretent ceux qui marchent : voir ShipDeck. */
@Mixin(Entity.class)
abstract class EntityMixin {
    @Inject(method = "collide(Lnet/minecraft/world/phys/Vec3;)Lnet/minecraft/world/phys/Vec3;", at = @At("RETURN"), cancellable = true)
    private void onepiecemod$deck(Vec3 wanted, CallbackInfoReturnable<Vec3> result) {
        Vec3 before = result.getReturnValue(), after = ShipDeck.collide((Entity) (Object) this, before);
        if (after != before) result.setReturnValue(after);
    }

    @Inject(method = "move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V", at = @At("TAIL"))
    private void onepiecemod$slide(MoverType type, Vec3 wanted, CallbackInfo info) { ShipDeck.moved((Entity) (Object) this); }
}
