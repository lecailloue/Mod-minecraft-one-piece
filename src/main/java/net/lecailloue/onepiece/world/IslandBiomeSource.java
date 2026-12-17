package net.lecailloue.onepiece.world;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;

import java.util.List;
import java.util.stream.Stream;

/** Un biome par ile, et l'ocean partout ailleurs. */
public final class IslandBiomeSource extends BiomeSource {
    public static final MapCodec<IslandBiomeSource> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Biome.CODEC.fieldOf("ocean").forGetter(source -> source.ocean),
            Biome.CODEC.listOf().fieldOf("islands").forGetter(source -> source.islands)
    ).apply(instance, IslandBiomeSource::new));

    private final Holder<Biome> ocean;
    private final List<Holder<Biome>> islands;

    private IslandBiomeSource(Holder<Biome> ocean, List<Holder<Biome>> islands) {
        this.ocean = ocean;
        this.islands = islands;
    }

    @Override
    protected MapCodec<? extends BiomeSource> codec() { return CODEC; }

    @Override
    protected Stream<Holder<Biome>> collectPossibleBiomes() {
        return Stream.concat(Stream.of(ocean), islands.stream());
    }

    @Override
    public Holder<Biome> getNoiseBiome(int x, int y, int z, Climate.Sampler sampler) {
        int index = Terrain.islandAt(QuartPos.toBlock(x) + 2, QuartPos.toBlock(z) + 2);
        return index >= 0 && index < islands.size() ? islands.get(index) : ocean;
    }
}
