package net.lecailloue.onepiece.mixin;

import java.util.Set;
import net.lecailloue.onepiece.ship.ShipDeck;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.fluids.FluidType;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Les parois et les ponts d'un bateau arretent ceux qui marchent, et sa cale est au sec sous le niveau de la mer : voir ShipDeck. */
@Mixin(Entity.class)
abstract class EntityMixin {
    @Shadow
    protected boolean wasEyeInWater;
    @Shadow
    @Final
    private Set<TagKey<Fluid>> fluidOnEyes;
    @Shadow(remap = false)
    private FluidType forgeFluidTypeOnEyes;

    @Inject(method = "collide(Lnet/minecraft/world/phys/Vec3;)Lnet/minecraft/world/phys/Vec3;", at = @At("RETURN"), cancellable = true)
    private void onepiecemod$deck(Vec3 wanted, CallbackInfoReturnable<Vec3> result) {
        Vec3 before = result.getReturnValue(), after = ShipDeck.collide((Entity) (Object) this, before);
        if (after != before) result.setReturnValue(after);
    }

    @Inject(method = "move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V", at = @At("TAIL"))
    private void onepiecemod$slide(MoverType type, Vec3 wanted, CallbackInfo info) { ShipDeck.moved((Entity) (Object) this); }

    @Inject(method = "updateFluidHeightAndDoFluidPushing()V", at = @At("HEAD"), cancellable = true, remap = false)
    private void onepiecemod$dryFeet(CallbackInfo info) {
        if (ShipDeck.dry((Entity) (Object) this)) info.cancel();
    }

    @Inject(method = "updateFluidOnEyes()V", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$dryEyes(CallbackInfo info) {
        if (!ShipDeck.dry((Entity) (Object) this)) return;
        wasEyeInWater = false;
        fluidOnEyes.clear();
        forgeFluidTypeOnEyes = NeoForgeMod.EMPTY_TYPE.value();
        info.cancel();
    }
}
