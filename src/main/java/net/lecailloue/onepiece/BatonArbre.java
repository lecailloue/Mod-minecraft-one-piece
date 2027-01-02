package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.Unbreakable;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Le baton du vieil arbre, sa lanterne encore allumee. Clic droit : des racines courent droit devant ; accroupi : les feuilles tourbillonnent, coupent tout autour, et soignent qui le tient. */
public class BatonArbre extends SwordItem {
    private static final int DEVANT = 46, AUTOUR = 130;

    public BatonArbre(Properties properties) {
        super(Tiers.NETHERITE, properties.component(net.minecraft.core.component.DataComponents.UNBREAKABLE, new Unbreakable(false)).attributes(ItemAttributeModifiers.builder()
                .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_ID, 10, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_ID, -2.6, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ENTITY_INTERACTION_RANGE, new AttributeModifier(OnePieceMod.id("baton_arbre"), 1, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND).build()));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        boolean autour = player.isShiftKeyDown();
        if (hand != InteractionHand.MAIN_HAND || !autour && !player.onGround()) return InteractionResultHolder.pass(stack);
        player.getCooldowns().addCooldown(this, autour ? AUTOUR : DEVANT);
        if (level instanceof ServerLevel server) {
            Vec3 o = player.position();
            if (autour) {
                for (int i = 0; i < 12; i++) EclatArbre.feuille(server, player, o.add(0, 0.9, 0), Vec3.directionFromRotation(0, player.getYRot() + i * 30).scale(0.75), 8);
                player.heal(6);
                player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.REGENERATION, 100, 1));
                server.sendParticles(ParticleTypes.HAPPY_VILLAGER, o.x, o.y + 1, o.z, 18, 0.6, 0.7, 0.6, 0);
                level.playSound(null, player.blockPosition(), SoundEvents.BREEZE_WHIRL, SoundSource.PLAYERS, 1, 0.9F);
            } else {
                Vec3 way = Vec3.directionFromRotation(0, player.getYRot());
                double y = o.y;
                for (int k = 1; k <= 7; k++) {
                    Vec3 p = VieilArbre.sol(level, new Vec3(o.x + way.x * (k * 1.7 + 0.4), y + 1, o.z + way.z * (k * 1.7 + 0.4)), y);
                    if (Math.abs(p.y - y) > 1.6) break;
                    y = p.y;
                    EclatArbre.racine(server, player, p, player.getYRot() + Mth.nextFloat(level.random, -20, 20), 1 + k * 2, 0.55F + k * 0.04F, 10);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, SoundSource.PLAYERS, 1.6F, 0.6F);
                level.playSound(null, player.blockPosition(), SoundEvents.WOOD_PLACE, SoundSource.PLAYERS, 1.2F, 0.6F);
            }
            if (player instanceof ServerPlayer p) p.swing(hand, true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.baton_arbre.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY));
        lines.add(Component.translatable("onepiecemod.baton_arbre.tooltip2").withStyle(net.minecraft.ChatFormatting.GRAY));
    }
}
