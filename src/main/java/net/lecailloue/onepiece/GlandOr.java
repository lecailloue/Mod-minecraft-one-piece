package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/** Le gland d'or, cueilli dans le nid, tout en haut de l'arbre colossal. Plante dans le tertre, au coeur de l'arbre, il en sort... quelqu'un (world/CoeurArbre). */
public class GlandOr extends Item {
    public GlandOr(Properties properties) { super(properties); }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.gland_or.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
}
