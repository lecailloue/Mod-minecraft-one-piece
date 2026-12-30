package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/** Ce qui sert a appeler la Sibylle : les perles que portent les quatre statues du sanctuaire, et le trepied de la crypte. Sibylles decide de tout. */
public final class Rite extends TownBlocks.Facing {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private final JsonArray boites;
    public final boolean perle;

    Rite(Properties properties, JsonArray boites, boolean perle) {
        super(properties, boites);
        this.boites = boites;
        this.perle = perle;
        registerDefaultState(defaultBlockState().setValue(LIT, perle));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Rite(p, boites, perle)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    /** La perle se prend sur toute la statue (Sibylles.onClick) ; ici, le trepied. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (perle || state.getValue(LIT)) return InteractionResult.PASS;
        if (player instanceof ServerPlayer p) Sibylles.appelle(p, pos);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(LIT)) return;
        double x = pos.getX() + 0.5, y = pos.getY() + (perle ? -0.3 : 1.5), z = pos.getZ() + 0.5, r = perle ? 0.5 : 0.35;
        if (random.nextInt(perle ? 6 : 2) == 0) level.addParticle(ParticleTypes.GLOW, x + random.nextGaussian() * r, y + random.nextGaussian() * r, z + random.nextGaussian() * r, 0, 0.03, 0);
        if (!perle && random.nextInt(12) == 0) level.playLocalSound(x, y, z, SoundEvents.CONDUIT_AMBIENT_SHORT, SoundSource.BLOCKS, 1, 0.9F, false);
    }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
}
