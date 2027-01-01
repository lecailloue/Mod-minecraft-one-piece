package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

/** La grande serrure, sur l'estrade de l'arene aux cachots : deux blocs de large (cote : le deuxieme, sans dessin), trois trous. Cachots decide de tout. */
public final class Serrure extends TownBlocks.Facing {
    public static final IntegerProperty CLEFS = IntegerProperty.create("clefs", 0, 3);
    public static final BooleanProperty COTE = BooleanProperty.create("cote");
    private final JsonArray boites;

    Serrure(Properties properties, JsonArray boites) {
        super(properties, boites);
        this.boites = boites;
        registerDefaultState(defaultBlockState().setValue(CLEFS, 0).setValue(COTE, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Serrure(p, boites)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(CLEFS, COTE);
    }

    /** L'autre moitie : a gauche de qui la regarde. */
    private static BlockPos autre(BlockPos pos, BlockState state) {
        Direction d = state.getValue(FACING).getClockWise();
        return state.getValue(COTE) ? pos.relative(d.getOpposite()) : pos.relative(d);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState s = super.getStateForPlacement(context);
        return context.getLevel().getBlockState(autre(context.getClickedPos(), s)).canBeReplaced(context) ? s : null;
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState old, boolean moved) {
        super.onPlace(state, level, pos, old, moved);
        BlockPos q = autre(pos, state);
        if (!state.getValue(COTE) && !old.is(this) && level.getBlockState(q).canBeReplaced()) level.setBlock(q, state.setValue(COTE, true), 3);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState now, boolean moved) {
        BlockPos q = autre(pos, state);
        BlockState s = level.getBlockState(q);
        if (!now.is(this) && s.is(this) && s.getValue(COTE) != state.getValue(COTE)) level.removeBlock(q, false);
        super.onRemove(state, level, pos, now, moved);
    }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (!stack.is(OnePieceMod.CLEF_CACHOT.get())) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (level instanceof ServerLevel server && Cachots.tourne(server, state.getValue(COTE) ? autre(pos, state) : pos, player)) stack.consume(1, player);
        return ItemInteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level instanceof ServerLevel server) player.displayClientMessage(Cachots.attend(server, state), false);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
