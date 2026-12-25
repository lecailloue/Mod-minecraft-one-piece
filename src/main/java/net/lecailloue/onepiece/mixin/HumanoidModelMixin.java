package net.lecailloue.onepiece.mixin;

import net.lecailloue.onepiece.client.ShipClient;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Celui qui barre a les deux mains sur la roue. */
@Mixin(HumanoidModel.class)
abstract class HumanoidModelMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("TAIL"))
    private void onepiecemod$helm(LivingEntity who, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch, CallbackInfo info) {
        ShipClient.hands((HumanoidModel<?>) (Object) this, who);
    }
}
