package net.lecailloue.onepiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

import java.util.List;

public class DevilFruitItem extends Item {
    private final Fruit fruit;

    public DevilFruitItem(Fruit fruit, Properties properties) {
        super(properties);
        this.fruit = fruit;
    }

    /** Un seul fruit par personne : le second n'est pas mange. */
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (Powers.hasFruit(player)) {
            if (!level.isClientSide) player.displayClientMessage(Component.translatable("onepiecemod.fruit.already"), true);
            return InteractionResultHolder.fail(player.getItemInHand(hand));
        }
        return super.use(level, player, hand);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        ItemStack result = super.finishUsingItem(stack, level, entity);
        if (level instanceof ServerLevel server && entity instanceof ServerPlayer player && !Powers.hasFruit(player)) {
            Powers.setFruit(player, fruit);
            player.displayClientMessage(Component.translatable("onepiecemod.fruit.eaten." + fruit.key).withStyle(ChatFormatting.GOLD), false);
            server.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 30, 0.5, 0.8, 0.5, 0.05);
            server.playSound(null, player.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1F, 0.6F);
        }
        return result;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.fruit.tooltip." + fruit.key).withStyle(ChatFormatting.GRAY));
    }
}
