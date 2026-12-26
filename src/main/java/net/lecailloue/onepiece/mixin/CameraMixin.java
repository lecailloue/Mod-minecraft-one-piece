package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.client.Camera;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Dans la cale d'un bateau, sous le niveau de la mer, on ne regarde pas a travers l'eau. */
@Mixin(Camera.class)
abstract class CameraMixin {
    @Shadow
    private Vec3 position;

    @Inject(method = "getFluidInCamera()Lnet/minecraft/world/level/material/FogType;", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$dry(CallbackInfoReturnable<FogType> result) {
        if (ShipClient.dry(position)) result.setReturnValue(FogType.NONE);
    }
}
