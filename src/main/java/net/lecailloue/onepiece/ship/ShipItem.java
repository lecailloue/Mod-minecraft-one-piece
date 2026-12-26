package net.lecailloue.onepiece.ship;

import java.util.List;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.stats.Stats;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Un bateau, plie dans la poche : un clic droit sur la mer, et il est a l'eau. */
public final class ShipItem extends Item {
    private final Supplier<EntityType<ShipEntity>> type;
    /** Le nom de son message quand la place manque, et combien de blocs il lui faut. */
    private final String room;
    private final int blocks;

    public ShipItem(Properties properties, Supplier<EntityType<ShipEntity>> type, String room, int blocks) {
        super(properties);
        this.type = type;
        this.room = room;
        this.blocks = blocks;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        Vec3 eye = player.getEyePosition();
        BlockHitResult hit = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(28)), ClipContext.Block.OUTLINE, ClipContext.Fluid.ANY, player));
        FluidState fluid = level.getFluidState(hit.getBlockPos());
        if (hit.getType() == HitResult.Type.MISS || !fluid.is(FluidTags.WATER)) {
            player.displayClientMessage(Component.translatable("onepiecemod.voilier.vise_eau"), true);
            return InteractionResultHolder.fail(stack);
        }
        if (level instanceof ServerLevel server) {
            ShipEntity ship = ShipEntity.launch(type.get(), server, player, hit.getBlockPos().getY() + fluid.getHeight(level, hit.getBlockPos()));
            if (ship == null) {
                player.displayClientMessage(Component.translatable(room, blocks), true);
                return InteractionResultHolder.fail(stack);
            }
            ShipRefit.unpack(stack, ship);
            stack.consume(1, player);
            player.awardStat(Stats.ITEM_USED.get(this));
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        ShipPlan plan = ShipPlan.of(BuiltInRegistries.ENTITY_TYPE.getKey(type.get()).getPath());
        lines.add(Component.translatable("item.onepiecemod.bateau.vitesse", ShipRefit.knots(ShipRefit.cruise(plan, Math.min(ShipRefit.of(stack, ShipRefit.SPEED), ShipRefit.max(plan, ShipRefit.SPEED))))).withStyle(ChatFormatting.AQUA));
        for (int i = 0; i < 2; i++) if (ShipRefit.of(stack, i) > 0) lines.add(Component.translatable("item.onepiecemod.bateau.ameliore." + i, ShipRefit.of(stack, i), ShipRefit.max(plan, i)).withStyle(ChatFormatting.GOLD));
        lines.add(Component.translatable("item.onepiecemod.voilier.aide").withStyle(ChatFormatting.GRAY));
        // les touches ne s'ecrivent plus a l'ecran : elles sont ici
        lines.add(Component.translatable("item.onepiecemod.bateau.touches", Component.keybind("key.forward"), Component.keybind("key.back"), Component.keybind("key.left"), Component.keybind("key.right"),
                Component.keybind("key.sneak")).withStyle(ChatFormatting.GRAY));
        String strike = plan.muzzles.length > 0 ? "bordee" : plan.name.equals("crabe") ? "pinces" : plan.name.equals("espadon") ? "charge" : null;
        if (strike != null) lines.add(Component.translatable("item.onepiecemod.bateau." + strike, Component.keybind("key.attack")).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("item.onepiecemod.voilier.aide2").withStyle(ChatFormatting.DARK_GRAY));
    }
}
