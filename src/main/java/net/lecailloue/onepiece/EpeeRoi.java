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

/** La grande epee du roi dechu : lourde, longue. Clic droit : la foudre court droit devant dans la pierre ; accroupi : elle jaillit tout autour. */
public class EpeeRoi extends SwordItem {
    private static final int DEVANT = 50, AUTOUR = 90;

    public EpeeRoi(Properties properties) {
        super(Tiers.NETHERITE, properties.component(net.minecraft.core.component.DataComponents.UNBREAKABLE, new Unbreakable(false)).attributes(ItemAttributeModifiers.builder()
                .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_ID, 13, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_ID, -2.9, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ENTITY_INTERACTION_RANGE, new AttributeModifier(OnePieceMod.id("epee_roi"), 1, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND).build()));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND || !player.onGround()) return InteractionResultHolder.pass(stack);
        boolean autour = player.isShiftKeyDown();
        player.getCooldowns().addCooldown(this, autour ? AUTOUR : DEVANT);
        if (level instanceof ServerLevel server) {
            Vec3 o = player.position();
            int n = autour ? 8 : 1;
            for (int i = 0; i < n; i++) {
                float yaw = player.getYRot() + i * 360F / n;
                Vec3 way = Vec3.directionFromRotation(0, yaw);
                double y = o.y;
                for (int k = 1; k <= (autour ? 2 : 6); k++) {
                    Vec3 p = ColosseMine.sol(level, new Vec3(o.x + way.x * (k * 1.9 + 0.4), y + 1, o.z + way.z * (k * 1.9 + 0.4)), y);
                    if (Math.abs(p.y - y) > 1.6) break;
                    y = p.y;
                    EclatRoi.faille(server, player, p, yaw, 2 + k * 2, 0.55F + k * 0.05F, autour ? 9 : 11);
                }
            }
            server.sendParticles(ParticleTypes.LAVA, o.x, o.y + 0.3, o.z, 6, 0.4, 0.1, 0.4, 0);
            level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.8F, 0.6F);
            level.playSound(null, player.blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 1.2F, 1.2F + Mth.nextFloat(level.random, -0.1F, 0.1F));
            if (player instanceof ServerPlayer p) p.swing(hand, true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.epee_roi.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY));
        lines.add(Component.translatable("onepiecemod.epee_roi.tooltip2").withStyle(net.minecraft.ChatFormatting.GRAY));
    }
}
