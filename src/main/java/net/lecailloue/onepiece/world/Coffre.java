package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Containers;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.List;

/** Un coffre des anciens (tools/vege/sculptures.py) : il s'ouvre pour de bon, l'or a l'interieur se voit. Celui du roi reste ferme tant que son gardien est debout (FeuxSacres). */
public final class Coffre extends BaseEntityBlock implements SimpleWaterloggedBlock {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final BooleanProperty OPEN = BlockStateProperties.OPEN, WATERLOGGED = BlockStateProperties.WATERLOGGED;
    private final List<VoxelShape> formes = new ArrayList<>();
    private final JsonArray boites;
    public final boolean roi;

    Coffre(Properties properties, JsonArray boites, boolean roi) {
        super(properties);
        this.boites = boites;
        this.roi = roi;
        for (int i = 0; i < 4; i++) formes.add(TownBlocks.shape(boites, i));
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH).setValue(OPEN, false).setValue(WATERLOGGED, false));
    }

    static ResourceKey<LootTable> butin(String nom) { return ResourceKey.create(Registries.LOOT_TABLE, OnePieceMod.id("chests/ely_" + nom)); }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() { return simpleCodec(p -> new Coffre(p, boites, roi)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(FACING, OPEN, WATERLOGGED); }

    @Override
    protected RenderShape getRenderShape(BlockState state) { return RenderShape.MODEL; }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return formes.get((state.getValue(FACING).get2DDataValue() + 2) % 4); }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite()).setValue(WATERLOGGED, context.getLevel().getFluidState(context.getClickedPos()).is(Fluids.WATER));
    }

    @Override
    protected FluidState getFluidState(BlockState state) { return state.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(state); }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState near, LevelAccessor level, BlockPos pos, BlockPos nearPos) {
        if (state.getValue(WATERLOGGED)) level.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(level));
        return super.updateShape(state, side, near, level, pos, nearPos);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new Entity(pos, state); }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        if (roi && player instanceof ServerPlayer p && !FeuxSacres.libre(p, pos)) return InteractionResult.CONSUME;
        if (level.getBlockEntity(pos) instanceof Entity coffre) player.openMenu(coffre);
        return InteractionResult.CONSUME;
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.getBlockEntity(pos) instanceof Entity coffre) coffre.compteur.recheckOpeners(level, pos, state);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState next, boolean moved) {
        Containers.dropContentsOnDestroy(state, next, level, pos);
        super.onRemove(state, level, pos, next, moved);
    }

    /** L'or brille par la fente. */
    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (state.getValue(OPEN) || random.nextInt(roi ? 3 : 14) == 0)
            level.addParticle(state.getValue(WATERLOGGED) ? ParticleTypes.BUBBLE : ParticleTypes.WAX_ON, pos.getX() + random.nextFloat(), pos.getY() + 0.7 + random.nextFloat() * 0.5, pos.getZ() + random.nextFloat(), 0, 0.1, 0);
    }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return state.getFluidState().isEmpty(); }

    public static final class Entity extends RandomizableContainerBlockEntity {
        private NonNullList<ItemStack> items = NonNullList.withSize(27, ItemStack.EMPTY);
        private final ContainerOpenersCounter compteur = new ContainerOpenersCounter() {
            @Override
            protected void onOpen(Level level, BlockPos pos, BlockState state) { bouge(level, pos, state, true); }

            @Override
            protected void onClose(Level level, BlockPos pos, BlockState state) { bouge(level, pos, state, false); }

            @Override
            protected void openerCountChanged(Level level, BlockPos pos, BlockState state, int before, int now) {}

            @Override
            protected boolean isOwnContainer(Player player) { return player.containerMenu instanceof ChestMenu menu && menu.getContainer() == Entity.this; }
        };

        public Entity(BlockPos pos, BlockState state) { super(TownBlocks.COFFRE.get(), pos, state); }

        private static void bouge(Level level, BlockPos pos, BlockState state, boolean ouvert) {
            level.playSound(null, pos, ouvert ? SoundEvents.CHEST_OPEN : SoundEvents.CHEST_CLOSE, SoundSource.BLOCKS, 0.7F, 0.7F);
            if (state.getBlock() instanceof Coffre) level.setBlock(pos, state.setValue(OPEN, ouvert), 3);
        }

        @Override
        protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
            super.saveAdditional(tag, registries);
            if (!trySaveLootTable(tag)) ContainerHelper.saveAllItems(tag, items, registries);
        }

        @Override
        protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
            super.loadAdditional(tag, registries);
            items = NonNullList.withSize(27, ItemStack.EMPTY);
            if (!tryLoadLootTable(tag)) ContainerHelper.loadAllItems(tag, items, registries);
        }

        @Override
        public int getContainerSize() { return 27; }

        @Override
        protected NonNullList<ItemStack> getItems() { return items; }

        @Override
        protected void setItems(NonNullList<ItemStack> items) { this.items = items; }

        @Override
        protected Component getDefaultName() { return getBlockState().getBlock().getName(); }

        @Override
        protected AbstractContainerMenu createMenu(int id, Inventory inventory) { return ChestMenu.threeRows(id, inventory, this); }

        @Override
        public void startOpen(Player player) { if (!remove && !player.isSpectator()) compteur.incrementOpeners(player, getLevel(), getBlockPos(), getBlockState()); }

        @Override
        public void stopOpen(Player player) { if (!remove && !player.isSpectator()) compteur.decrementOpeners(player, getLevel(), getBlockPos(), getBlockState()); }
    }
}
