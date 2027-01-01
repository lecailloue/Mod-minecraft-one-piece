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
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

/** Un autel du labyrinthe, et le morceau du coeur d'or qui flotte au-dessus. On le prend d'un clic ; un autre y revient plus tard. Le dessin : tools/ile23_coeur.py ; la suite : CoeurMine. */
public final class AutelCoeur extends TownBlocks.Facing {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    public static final IntegerProperty MORCEAU = IntegerProperty.create("morceau", 0, 2);
    private static final int REVIENT = 6000;
    private final JsonArray boites;

    AutelCoeur(Properties properties, JsonArray boites) {
        super(properties, boites);
        this.boites = boites;
        registerDefaultState(defaultBlockState().setValue(LIT, true).setValue(MORCEAU, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new AutelCoeur(p, boites)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT, MORCEAU);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        if (!state.getValue(LIT)) {
            player.displayClientMessage(Component.translatable("onepiecemod.coeur.vide").withStyle(ChatFormatting.GRAY), true);
            return InteractionResult.CONSUME;
        }
        ItemStack morceau = new ItemStack(OnePieceMod.COEUR_OR.get(state.getValue(MORCEAU)).get());
        if (player.getInventory().contains(morceau)) {   // un seul de chaque suffit
            player.displayClientMessage(Component.translatable("onepiecemod.coeur.deja_pris").withStyle(ChatFormatting.GRAY), true);
            return InteractionResult.CONSUME;
        }
        prend(level, pos, state);
        if (!player.getInventory().add(morceau)) player.drop(morceau, false);
        player.displayClientMessage(Component.translatable("onepiecemod.coeur.prise").withStyle(ChatFormatting.GOLD), true);
        return InteractionResult.CONSUME;
    }

    static void prend(Level level, BlockPos pos, BlockState state) {
        level.setBlock(pos, state.setValue(LIT, false), 3);
        level.playSound(null, pos, SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.BLOCKS, 1.6F, 0.6F);
        level.playSound(null, pos, SoundEvents.WARDEN_HEARTBEAT, SoundSource.BLOCKS, 2, 1.1F);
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
        if (random.nextInt(3) == 0) level.addParticle(ParticleTypes.SMALL_FLAME, x, y, z, 0, 0.012, 0);
        if (random.nextInt(2) == 0) level.addParticle(ParticleTypes.WAX_ON, x, y, z, 0, 0.6, 0);
    }
}
