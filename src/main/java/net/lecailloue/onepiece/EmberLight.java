package net.lecailloue.onepiece;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * La lumiere du phoenix : un bloc invisible, sans matiere, qui eclaire comme un feu et suit l'oiseau. On ne peut ni le viser
 * ni s'y cogner, et on construit a travers. Abandonne (partie quittee, plantage), il s'eteint tout seul.
 */
public class EmberLight extends Block {
    private static final int CHECK = 10;
    private static final BlockState AIR = Blocks.AIR.defaultBlockState();
    /** La lumiere que porte chaque phoenix. */
    private static final Map<UUID, GlobalPos> HELD = new HashMap<>();

    public EmberLight(Properties properties) { super(properties); }

    /** La lumiere s'allume au coeur de l'oiseau, puis s'eteint derriere lui. */
    public static void follow(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        GlobalPos old = HELD.get(player.getUUID());
        Vec3 heart = player.position().add(0, 1.2, 0);
        // trop haut pour eclairer quoi que ce soit
        if (Powers.heightAboveGround(player) > 15) {
            out(player);
            return;
        }
        if (old != null && old.dimension() == level.dimension() && old.pos().closerToCenterThan(heart, 1.5) && level.getBlockState(old.pos()).is(OnePieceMod.PHOENIX_LIGHT.get())) return;
        BlockPos center = BlockPos.containing(heart);
        for (BlockPos at : new BlockPos[]{center, center.below(), center.above(), center.north(), center.south(), center.east(), center.west()}) {
            if (level.isOutsideBuildHeight(at) || !level.isLoaded(at) || !level.getBlockState(at).isAir()) continue;
            level.setBlock(at, OnePieceMod.PHOENIX_LIGHT.get().defaultBlockState(), 2 | 16);
            HELD.put(player.getUUID(), GlobalPos.of(level.dimension(), at));
            douse(player, old);
            return;
        }
    }

    /** Il redevient humain : la lumiere s'eteint. */
    public static void out(ServerPlayer player) { douse(player, HELD.remove(player.getUUID())); }

    private static void douse(ServerPlayer player, GlobalPos at) {
        ServerLevel level = at == null || player.getServer() == null ? null : player.getServer().getLevel(at.dimension());
        if (level != null && level.isLoaded(at.pos()) && level.getBlockState(at.pos()).is(OnePieceMod.PHOENIX_LIGHT.get())) level.setBlock(at.pos(), AIR, 2 | 16);
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState before, boolean moved) {
        if (!level.isClientSide) level.scheduleTick(pos, this, CHECK);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (HELD.containsValue(GlobalPos.of(level.dimension(), pos))) level.scheduleTick(pos, this, CHECK);
        else level.setBlock(pos, AIR, 2 | 16);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) { return RenderShape.INVISIBLE; }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return Shapes.empty(); }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1F; }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
}
