package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.component.Unbreakable;

import java.util.List;

/** L'epee en croissant de lune : indestructible, et la lune la rend plus meurtriere la nuit (voir LunaEntity). */
public class MoonSword extends SwordItem {
    public MoonSword(Properties properties) {
        super(Tiers.NETHERITE, properties.attributes(SwordItem.createAttributes(Tiers.NETHERITE, 3, -2.2F))
                .component(DataComponents.UNBREAKABLE, new Unbreakable(false)));
    }

    @Override
    public boolean isFoil(ItemStack stack) { return true; }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.moon.sword.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY));
    }
}
