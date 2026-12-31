package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Une plume du pegase montee en lame. Clic droit au sol : un bond qui plane ; en l'air : un eventail de plumes tranchantes. */
public class LamePegase extends Item {
    private static final int BOND = 14, PLUMES = 34;

    public LamePegase(Properties properties) {
        super(properties.stacksTo(1).attributes(ItemAttributeModifiers.builder()
                .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_ID, 9, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_ID, -2.2, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.MOVEMENT_SPEED, new AttributeModifier(OnePieceMod.id("lame_pegase"), 0.12, AttributeModifier.Operation.ADD_MULTIPLIED_BASE), EquipmentSlotGroup.MAINHAND).build()));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND) return InteractionResultHolder.pass(stack);
        boolean sol = player.onGround();
        player.getCooldowns().addCooldown(this, sol ? BOND : PLUMES);
        Vec3 way = Vec3.directionFromRotation(0, player.getYRot());
        if (sol) {
            player.setDeltaMovement(way.x * 0.75, 1.05, way.z * 0.75);
            player.hasImpulse = true;
        }
        if (level instanceof ServerLevel server) {
            Vec3 o = player.position();
            if (sol) {
                player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 60, 0, false, false, true));
                server.sendParticles(ParticleTypes.CLOUD, o.x, o.y + 0.2, o.z, 24, 0.5, 0.1, 0.5, 0.12);
                server.sendParticles(ParticleTypes.GLOW, o.x, o.y + 0.6, o.z, 24, 0.5, 0.4, 0.5, 0.1);
                level.playSound(null, player.blockPosition(), SoundEvents.ENDER_DRAGON_FLAP, SoundSource.PLAYERS, 1, 1.4F);
            } else {
                Vec3 d = player.getEyePosition().add(player.getLookAngle().scale(0.8)).add(0, -0.4, 0);
                for (int k = -2; k <= 2; k++) {
                    FeuPegase f = OnePieceMod.FEU_PEGASE.get().create(level);
                    Vec3 v = player.getLookAngle().yRot(k * -0.13F).scale(1.4);
                    f.prepare(player, FeuPegase.PLUME, 0, 0);
                    f.moveTo(d.x, d.y, d.z, player.getYRot(), player.getXRot());
                    f.setDeltaMovement(v);
                    level.addFreshEntity(f);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THROW.value(), SoundSource.PLAYERS, 1.2F, 1.2F);
                level.playSound(null, player.blockPosition(), SoundEvents.PHANTOM_FLAP, SoundSource.PLAYERS, 1.2F, 1.2F);
            }
            if (player instanceof ServerPlayer p) p.swing(hand, true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.lame_pegase.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY));
        lines.add(Component.translatable("onepiecemod.lame_pegase.tooltip2").withStyle(net.minecraft.ChatFormatting.GRAY));
    }
}
