package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Le sabre du gardien du roi (son ancien nom, trident_gardien, reste dans les sauvegardes) : lourd, long d'un bloc et demi de plus qu'une epee ; clic droit, il frappe le sol et l'onde repousse tout autour. */
public class TridentGardien extends SwordItem {
    private static final int REPOS = 120;

    public TridentGardien(Properties properties) {
        super(Tiers.NETHERITE, properties.attributes(SwordItem.createAttributes(Tiers.NETHERITE, 5, -2.7F)
                .withModifierAdded(Attributes.ENTITY_INTERACTION_RANGE, new AttributeModifier(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "trident_gardien"), 1.5, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND || !player.onGround()) return InteractionResultHolder.pass(stack);
        player.getCooldowns().addCooldown(this, REPOS);
        if (level instanceof ServerLevel server) {
            level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.8F, 0.5F);
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.PLAYERS, 1.6F, 0.6F);
            for (int r = 1; r <= 5; r++) for (int i = 0; i < r * 8; i++) {
                double a = i * Mth.TWO_PI / (r * 8), x = player.getX() + Math.cos(a) * r, z = player.getZ() + Math.sin(a) * r;
                BlockState sol = level.getBlockState(BlockPos.containing(x, player.getY() - 0.3, z));
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sol.isAir() || i % 4 == 0 ? Blocks.LIGHT_BLUE_STAINED_GLASS.defaultBlockState() : sol), x, player.getY() + 0.15, z, 2, 0.15, 0.05, 0.15, 0.1);
            }
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(5, 2, 5), e -> Moves.canHit(player, e))) {
                Vec3 to = e.position().subtract(player.position()).multiply(1, 0, 1);
                if (to.length() > 5.5 || !e.hurt(level.damageSources().playerAttack(player), 8)) continue;
                Vec3 way = to.normalize();
                double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
                e.setDeltaMovement(e.getDeltaMovement().add(way.x * 0.9 * held, 0.5 * held, way.z * 0.9 * held));
                e.hurtMarked = true;
            }
            stack.hurtAndBreak(2, player, LivingEntity.getSlotForHand(hand));
            if (player instanceof ServerPlayer p) p.swing(hand, true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.trident_gardien.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
}
