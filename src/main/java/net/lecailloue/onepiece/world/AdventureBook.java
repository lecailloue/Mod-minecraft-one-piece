package net.lecailloue.onepiece.world;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

import java.util.List;

/** Le livre remis au debut de la partie : il emmene sur Grand Line, sans retour. */
public final class AdventureBook extends Item {
    public AdventureBook(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player instanceof ServerPlayer server) {
            if (level.dimension() == Travel.GRAND_LINE) {
                server.displayClientMessage(Component.translatable("onepiecemod.book.already"), true);
                return InteractionResultHolder.fail(stack);
            }
            stack.shrink(1);
            Travel.depart(server);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public boolean isFoil(ItemStack stack) { return true; }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("onepiecemod.book.tooltip").withStyle(ChatFormatting.GOLD));
    }
}
