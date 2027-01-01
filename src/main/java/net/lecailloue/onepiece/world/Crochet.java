package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/** Une clef des cachots, pendue a son clou. On la prend d'un clic ; une autre y revient plus tard. Elle brille un peu, pour qu'on la voie dans le noir. */
public final class Crochet extends TownBlocks.Facing {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private static final int REVIENT = 6000;
    private final JsonArray boites;

    Crochet(Properties properties, JsonArray boites) {
        super(properties, boites);
        this.boites = boites;
        registerDefaultState(defaultBlockState().setValue(LIT, true));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Crochet(p, boites)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        if (!state.getValue(LIT)) {
            player.displayClientMessage(Component.translatable("onepiecemod.geolier.vide").withStyle(ChatFormatting.GRAY), true);
            return InteractionResult.CONSUME;
        }
        prend(level, pos, state);
        ItemStack clef = new ItemStack(OnePieceMod.CLEF_CACHOT.get());
        if (!player.getInventory().add(clef)) player.drop(clef, false);
        player.displayClientMessage(Component.translatable("onepiecemod.geolier.prise").withStyle(ChatFormatting.GOLD), true);
        return InteractionResult.CONSUME;
    }

    static void prend(Level level, BlockPos pos, BlockState state) {
        level.setBlock(pos, state.setValue(LIT, false), 3);
        level.playSound(null, pos, SoundEvents.CHAIN_BREAK, SoundSource.BLOCKS, 1.2F, 1.3F);
        level.playSound(null, pos, SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.BLOCKS, 0.7F, 0.9F);
        level.scheduleTick(pos, state.getBlock(), REVIENT);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.getValue(LIT)) level.setBlock(pos, state.setValue(LIT, true), 3);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(LIT) || random.nextInt(3) != 0) return;
        level.addParticle(ParticleTypes.WAX_ON, pos.getX() + 0.5 + state.getValue(FACING).getStepX() * -0.25 + random.nextGaussian() * 0.16, pos.getY() + 0.3 + random.nextDouble() * 0.5,
                pos.getZ() + 0.5 + state.getValue(FACING).getStepZ() * -0.25 + random.nextGaussian() * 0.16, 0, 0.6, 0);
    }
}
