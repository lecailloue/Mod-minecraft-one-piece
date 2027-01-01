package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Equipable;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.level.Level;

import java.util.List;

/** La couronne du roi dechu : elle se porte. Qui s'assied sur son trone avec elle sur la tete l'appelle (world/TroneRoi). */
public class CouronneRoi extends Item implements Equipable {
    public CouronneRoi(Properties properties) {
        super(properties.stacksTo(1).attributes(ItemAttributeModifiers.builder()
                .add(Attributes.ARMOR, new AttributeModifier(OnePieceMod.id("couronne_roi"), 3, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.HEAD)
                .add(Attributes.ARMOR_TOUGHNESS, new AttributeModifier(OnePieceMod.id("couronne_roi"), 2, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.HEAD).build()));
    }

    @Override public EquipmentSlot getEquipmentSlot() { return EquipmentSlot.HEAD; }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) { return swapWithEquipmentSlot(this, level, player, hand); }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.couronne_roi.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
}
