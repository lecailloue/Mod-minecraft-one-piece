package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** La nuit, les lanternes du voilier eclairent ceux qui sont a bord. */
@Mixin(EntityRenderer.class)
abstract class EntityRendererMixin {
    @Inject(method = "getBlockLightLevel(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/core/BlockPos;)I", at = @At("RETURN"), cancellable = true)
    private void onepiecemod$lanterns(Entity who, BlockPos pos, CallbackInfoReturnable<Integer> result) {
        int light = ShipClient.lamp(who, result.getReturnValue());
        if (light != result.getReturnValue()) result.setReturnValue(light);
    }
}
