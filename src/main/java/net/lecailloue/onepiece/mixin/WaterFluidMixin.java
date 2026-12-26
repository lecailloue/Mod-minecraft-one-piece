package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.WaterFluid;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Pas de grains en suspension ni de clapotis dans la cale d'un bateau. */
@Mixin(WaterFluid.class)
abstract class WaterFluidMixin {
    @Inject(method = "animateTick(Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/material/FluidState;Lnet/minecraft/util/RandomSource;)V", at = @At("HEAD"), cancellable = true)
    private void onepiecemod$dry(Level level, BlockPos pos, FluidState state, RandomSource random, CallbackInfo info) {
        if (ShipClient.dry(Vec3.atCenterOf(pos))) info.cancel();
    }
}
