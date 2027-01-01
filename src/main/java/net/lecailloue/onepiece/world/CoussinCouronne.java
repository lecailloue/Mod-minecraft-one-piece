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

/** La couronne du roi dechu, sur son coussin, au pied de son tombeau. On la prend d'un clic ; elle finit toujours par y revenir. Le dessin : tools/ile23_roi.py ; la suite : TroneRoi. */
public final class CoussinCouronne extends TownBlocks.Facing {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private static final int REVIENT = 6000;
    private final JsonArray boites;

    CoussinCouronne(Properties properties, JsonArray boites) {
        super(properties, boites);
        this.boites = boites;
        registerDefaultState(defaultBlockState().setValue(LIT, true));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new CoussinCouronne(p, boites)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        if (!state.getValue(LIT)) {
            player.displayClientMessage(Component.translatable("onepiecemod.trone.vide").withStyle(ChatFormatting.GRAY), true);
            return InteractionResult.CONSUME;
        }
        ItemStack couronne = new ItemStack(OnePieceMod.COURONNE_ROI.get());
        prend(level, pos, state);
        if (!player.getInventory().add(couronne)) player.drop(couronne, false);
        player.displayClientMessage(Component.translatable("onepiecemod.trone.prise").withStyle(ChatFormatting.GOLD), true);
        return InteractionResult.CONSUME;
    }

    static void prend(Level level, BlockPos pos, BlockState state) {
        level.setBlock(pos, state.setValue(LIT, false), 3);
        level.playSound(null, pos, SoundEvents.ARMOR_EQUIP_GOLD.value(), SoundSource.BLOCKS, 1.6F, 0.7F);
        level.playSound(null, pos, SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 1, 0.6F);
        if (level instanceof ServerLevel server) server.sendParticles(ParticleTypes.FLAME, pos.getX() + 0.5, pos.getY() + 1.4, pos.getZ() + 0.5, 24, 0.2, 0.25, 0.2, 0.05);
        level.scheduleTick(pos, state.getBlock(), REVIENT);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.getValue(LIT)) level.setBlock(pos, state.setValue(LIT, true), 3);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(LIT)) return;
        double x = pos.getX() + 0.5 + random.nextGaussian() * 0.2, y = pos.getY() + 1.2 + random.nextDouble() * 0.5, z = pos.getZ() + 0.5 + random.nextGaussian() * 0.2;
        if (random.nextInt(4) == 0) level.addParticle(ParticleTypes.CRIMSON_SPORE, x, y + 0.3, z, 0, -0.01, 0);
        if (random.nextInt(2) == 0) level.addParticle(ParticleTypes.WAX_ON, x, y, z, 0, 0.6, 0);
    }
}
