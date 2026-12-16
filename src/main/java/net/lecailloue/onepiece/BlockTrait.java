package net.lecailloue.onepiece;

import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** La capacite qu'un homie tire du bloc dans lequel l'ame est placee. */
public enum BlockTrait {
    STONE("stone", 1.5F),
    WOOD("wood", 1F),
    PLANT("plant", 1F),
    SAND("sand", 1F),
    ICE("ice", 1F),
    METAL("metal", 1.25F),
    FIRE("fire", 1F),
    TNT("tnt", 1F),
    GLASS("glass", 1F),
    OTHER("other", 1F);

    public final String key;
    /** Multiplicateur des degats du homie. */
    public final float damage;

    BlockTrait(String key, float damage) {
        this.key = key;
        this.damage = damage;
    }

    public static BlockTrait of(BlockState state) {
        SoundType sound = state.getSoundType();
        if (state.is(Blocks.TNT)) return TNT;
        if (state.is(BlockTags.ICE) || state.is(BlockTags.SNOW) || state.is(Blocks.POWDER_SNOW)) return ICE;
        if (state.is(Blocks.NETHERRACK) || state.is(Blocks.MAGMA_BLOCK) || state.is(BlockTags.CAMPFIRES) || state.is(Blocks.NETHER_BRICKS)
                || state.is(Blocks.BLACKSTONE) || state.is(Blocks.BASALT) || state.is(Blocks.SOUL_SAND) || state.is(Blocks.SHROOMLIGHT)
                || state.is(Blocks.GLOWSTONE)) return FIRE;
        if (state.is(BlockTags.BEACON_BASE_BLOCKS) || state.is(BlockTags.ANVIL) || sound == SoundType.METAL
                || sound == SoundType.COPPER) return METAL;
        if (sound == SoundType.GLASS) return GLASS;
        if (state.is(BlockTags.SAND) || state.is(Blocks.GRAVEL) || state.is(Blocks.SANDSTONE) || state.is(Blocks.RED_SANDSTONE)
                || state.is(Blocks.SMOOTH_SANDSTONE)) return SAND;
        if (state.is(BlockTags.LOGS) || state.is(BlockTags.PLANKS) || sound == SoundType.WOOD) return WOOD;
        if (state.is(BlockTags.DIRT) || state.is(BlockTags.LEAVES) || state.is(Blocks.HAY_BLOCK) || state.is(Blocks.MOSS_BLOCK)
                || state.is(Blocks.MELON) || state.is(Blocks.PUMPKIN)) return PLANT;
        if (state.is(BlockTags.MINEABLE_WITH_PICKAXE)) return STONE;
        return OTHER;
    }
}
