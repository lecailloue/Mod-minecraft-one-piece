package net.lecailloue.onepiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;

import java.util.List;

/** Les petites specialites de Momijima et d'Elyshimasi : gateaux, boissons, insignes. Un mot sous le nom, et le cidre se boit. */
public class ObjetIle extends Item {
    private final boolean boisson;

    public ObjetIle(Properties properties, boolean boisson) {
        super(properties);
        this.boisson = boisson;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.objet." + BuiltInRegistries.ITEM.getKey(this).getPath()).withStyle(ChatFormatting.GRAY)); }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) { return boisson ? UseAnim.DRINK : super.getUseAnimation(stack); }

    @Override
    public SoundEvent getEatingSound() { return boisson ? SoundEvents.GENERIC_DRINK : super.getEatingSound(); }
}
