package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Powers;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Un feu mort de la Cite Eteinte : il se rallume au briquet, a la boule de feu, d'une fleche enflammee, ou des mains de celui qui a mange le fruit du feu.
 * Les quatre braseros du parvis du vent (vent) brulent d'un feu vert et appellent l'homme pegase (Parvis).
 * Les sept feux sacres comptent pour ouvrir la chambre du roi (FeuxSacres) ; ceux-la ne s'eteignent plus et ne se cassent pas.
 */
public final class Feu extends TownBlocks.Facing {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private final JsonArray boites;
    public final boolean sacre, vent;

    Feu(Properties properties, JsonArray boites, boolean sacre) { this(properties, boites, sacre, false); }

    Feu(Properties properties, JsonArray boites, boolean sacre, boolean vent) {
        super(properties, boites);
        this.boites = boites;
        this.sacre = sacre;
        this.vent = vent;
        registerDefaultState(defaultBlockState().setValue(LIT, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Feu(p, boites, sacre, vent)); }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    /** Une flamme nait ici ; null : personne ne l'a allumee, elle s'est propagee. */
    static void allume(Level level, BlockPos pos, Player player) {
        BlockState state = level.getBlockState(pos);
        if (!(state.getBlock() instanceof Feu feu) || state.getValue(LIT)) return;
        if (feu.vent && level instanceof ServerLevel server) {
            Parvis.allume(server, pos, player);
            return;
        }
        level.setBlock(pos, state.setValue(LIT, true), 3);
        if (!(level instanceof ServerLevel server)) return;
        double y = pos.getY() + (feu.sacre ? 1.9 : 0.8);
        server.sendParticles(ParticleTypes.FLAME, pos.getX() + 0.5, y, pos.getZ() + 0.5, feu.sacre ? 60 : 10, 0.25, 0.3, 0.25, feu.sacre ? 0.09 : 0.03);
        server.sendParticles(ParticleTypes.LAVA, pos.getX() + 0.5, y, pos.getZ() + 0.5, feu.sacre ? 14 : 2, 0.2, 0.1, 0.2, 0);
        level.playSound(null, pos, SoundEvents.FIRECHARGE_USE, SoundSource.BLOCKS, feu.sacre ? 1.4F : 0.5F, feu.sacre ? 0.7F : 1.2F);
        if (feu.sacre) FeuxSacres.allume(server, pos, player);
    }

    private static boolean mainDeFeu(Player player) { return Powers.fruit(player) == Fruit.MERA; }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (state.getValue(LIT)) {
            if (sacre || !(stack.getItem() instanceof ShovelItem)) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
            if (!level.isClientSide) {
                level.setBlock(pos, state.setValue(LIT, false), 3);
                level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.6F, 1);
                stack.hurtAndBreak(1, player, LivingEntity.getSlotForHand(hand));
            }
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        boolean briquet = stack.is(Items.FLINT_AND_STEEL), boule = stack.is(Items.FIRE_CHARGE);
        if (!briquet && !boule && !stack.is(Items.TORCH) && !stack.is(Items.LANTERN)) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide) {
            if (briquet) {
                level.playSound(null, pos, SoundEvents.FLINTANDSTEEL_USE, SoundSource.BLOCKS, 1, 1);
                stack.hurtAndBreak(1, player, LivingEntity.getSlotForHand(hand));
            } else if (boule) stack.consume(1, player);
            allume(level, pos, player);
        }
        return ItemInteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (state.getValue(LIT)) return InteractionResult.PASS;
        if (mainDeFeu(player)) {
            if (!level.isClientSide) allume(level, pos, player);
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (!sacre) return InteractionResult.PASS;
        if (!level.isClientSide) player.displayClientMessage(vent && level instanceof ServerLevel server ? Parvis.attend(server) : Component.translatable("onepiecemod.feux.attend").withStyle(ChatFormatting.GOLD), true);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    protected void onProjectileHit(Level level, BlockState state, BlockHitResult hit, Projectile projectile) {
        if (!level.isClientSide && projectile.isOnFire()) allume(level, hit.getBlockPos(), projectile.getOwner() instanceof Player player ? player : null);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (vent) {   // des braises vertes qui montent ; la flamme est dessinee par client/PegaseRenderer
            boolean lit = state.getValue(LIT);
            if (lit && random.nextInt(12) == 0) level.playLocalSound(pos.getX() + 0.5, pos.getY() + 1.4, pos.getZ() + 0.5, SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, 1, 0.6F + random.nextFloat() * 0.4F, false);
            if (random.nextInt(lit ? 1 : 5) == 0) level.addParticle(lit ? ParticleTypes.GLOW : ParticleTypes.SMOKE, pos.getX() + 0.5 + random.nextGaussian() * 0.22, pos.getY() + (lit ? 1.9 : 1.3), pos.getZ() + 0.5 + random.nextGaussian() * 0.22, 0, 0.05, 0);
            return;
        }
        double y = pos.getY() + (sacre ? 1.9 : 0.75), r = sacre ? 0.55 : 0.2;
        if (!state.getValue(LIT)) {   // un feu sacre mort couve encore : une braise, un filet de fumee
            if (!sacre) return;
            if (random.nextInt(3) == 0) level.addParticle(ParticleTypes.SMOKE, pos.getX() + 0.5 + random.nextGaussian() * 0.2, y - 0.3, pos.getZ() + 0.5 + random.nextGaussian() * 0.2, 0, 0.02, 0);
            if (random.nextInt(4) == 0) level.addParticle(ParticleTypes.SMALL_FLAME, pos.getX() + 0.5 + random.nextGaussian() * 0.25, y - 0.45, pos.getZ() + 0.5 + random.nextGaussian() * 0.25, 0, 0.012, 0);
            return;
        }
        if (random.nextInt(16) == 0) level.playLocalSound(pos.getX() + 0.5, y, pos.getZ() + 0.5, SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, sacre ? 1 : 0.4F, 0.7F + random.nextFloat() * 0.5F, false);
        if (random.nextInt(sacre ? 1 : 5) == 0) level.addParticle(ParticleTypes.SMOKE, pos.getX() + 0.5 + random.nextGaussian() * r * 0.4, y + (sacre ? 1.4 : 0.6), pos.getZ() + 0.5 + random.nextGaussian() * r * 0.4, 0, 0.02, 0);
        if (sacre && random.nextInt(3) == 0) level.addParticle(ParticleTypes.LAVA, pos.getX() + 0.5, y, pos.getZ() + 0.5, 0, 0, 0);
    }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
}
