package net.lecailloue.onepiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.Unbreakable;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** La pioche du colosse de la mine, retaillee pour une main. Elle creuse trois blocs sur trois (accroupi : un seul) ; clic droit : elle fait jaillir un filon d'or droit devant. */
public class PiocheColosse extends PickaxeItem {
    private static final int FILON = 90;
    private static boolean creuse;

    public PiocheColosse(Properties properties) {
        super(Tiers.NETHERITE, properties.stacksTo(1).component(DataComponents.UNBREAKABLE, new Unbreakable(false)).attributes(createAttributes(Tiers.NETHERITE, 7, -3.0F)));
    }

    @Override
    public boolean mineBlock(ItemStack stack, Level level, BlockState state, BlockPos pos, LivingEntity miner) {
        boolean fait = super.mineBlock(stack, level, state, pos, miner);
        if (creuse || !(miner instanceof ServerPlayer p) || p.isShiftKeyDown() || state.getDestroySpeed(level, pos) <= 0) return fait;
        HitResult vise = p.pick(p.blockInteractionRange() + 1, 0, false);
        Direction face = vise instanceof BlockHitResult b && vise.getType() != HitResult.Type.MISS ? b.getDirection() : Direction.orderedByNearest(p)[0];
        float dur = state.getDestroySpeed(level, pos);
        creuse = true;
        try {
            for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) {
                if (a == 0 && b == 0) continue;
                BlockPos q = switch (face.getAxis()) { case X -> pos.offset(0, a, b); case Y -> pos.offset(a, 0, b); case Z -> pos.offset(a, b, 0); };
                BlockState s = level.getBlockState(q);
                float h = s.getDestroySpeed(level, q);
                if (s.isAir() || h <= 0 || h > dur * 2 + 1 || level.getBlockEntity(q) != null || !isCorrectToolForDrops(stack, s) || !s.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_PICKAXE)) continue;
                p.gameMode.destroyBlock(q);
            }
        } finally {
            creuse = false;
        }
        return fait;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND) return InteractionResultHolder.pass(stack);
        player.getCooldowns().addCooldown(this, FILON);
        if (level instanceof ServerLevel server) {
            Vec3 cap = Vec3.directionFromRotation(0, player.getYRot());
            double y = player.getY();
            for (int i = 0; i < 5; i++) {
                Vec3 p = ColosseMine.sol(level, new Vec3(player.getX() + cap.x * (2.4 + i * 1.8), y + 1, player.getZ() + cap.z * (2.4 + i * 1.8)), y);
                if (Math.abs(p.y - y) > 2.5) break;
                y = p.y;
                EclatMine.filon(server, player, p, 2 + i * 3, 0.65F + i * 0.08F, 11);
            }
            level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.7F, 0.6F);
            level.playSound(null, player.blockPosition(), SoundEvents.DEEPSLATE_BREAK, SoundSource.PLAYERS, 1.6F, 0.6F);
        }
        player.swing(hand);
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("onepiecemod.pioche_colosse.tooltip").withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("onepiecemod.pioche_colosse.tooltip2").withStyle(ChatFormatting.GRAY));
    }
}
