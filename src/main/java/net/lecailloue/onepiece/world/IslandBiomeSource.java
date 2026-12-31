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

/** Un biome par ile, et en mer un biome par zone (kelp, recifs, herbiers, sable, fosses). */
public final class IslandBiomeSource extends BiomeSource {
    public static final MapCodec<IslandBiomeSource> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Biome.CODEC.listOf().fieldOf("seas").forGetter(source -> source.seas),
            Biome.CODEC.listOf().fieldOf("islands").forGetter(source -> source.islands)
    ).apply(instance, IslandBiomeSource::new));

    private final List<Holder<Biome>> seas;
    private final List<Holder<Biome>> islands;

    private IslandBiomeSource(List<Holder<Biome>> seas, List<Holder<Biome>> islands) {
        this.seas = seas;
        this.islands = islands;
    }

    @Override
    protected MapCodec<? extends BiomeSource> codec() { return CODEC; }

    @Override
    protected Stream<Holder<Biome>> collectPossibleBiomes() {
        return Stream.concat(seas.stream(), islands.stream());
    }

    @Override
    public Holder<Biome> getNoiseBiome(int x, int y, int z, Climate.Sampler sampler) {
        int bx = QuartPos.toBlock(x) + 2, bz = QuartPos.toBlock(z) + 2;
        // les six coins de nature d'Elyshimasi viennent apres les biomes des iles, dans l'ordre de tools/ile11/ile.py
        int nature = Town.nature(bx, bz);
        if (nature > 1 && Town.elyshimasi(bx, bz) && islands.size() >= Islands.ALL.size() + 5) return islands.get(Islands.ALL.size() + nature - 2);
        int index = Terrain.islandAt(bx, bz);
        if (index >= 0 && index < islands.size()) return islands.get(index);
        // la "mer" d'apres est le biome des micro-iles
        if (seas.size() > Terrain.Sea.values().length && Terrain.microAt(bx, bz) >= 0) return seas.get(Terrain.Sea.values().length);
        return seas.get(Terrain.zone(bx, bz).ordinal());
    }
}
