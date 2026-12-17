package net.lecailloue.onepiece.world;

import com.mojang.serialization.MapCodec;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

/** La densite du terrain de Grand Line : positive sous le sol, negative au-dessus. */
public final class IslandDensity implements DensityFunction.SimpleFunction {
    public static final IslandDensity INSTANCE = new IslandDensity();
    public static final MapCodec<IslandDensity> CODEC = MapCodec.unit(INSTANCE);

    /** La derniere colonne calculee : {x, z, hauteur}. */
    private static final ThreadLocal<double[]> LAST = ThreadLocal.withInitial(() -> new double[]{Double.NaN, Double.NaN, 0});

    @Override
    public double compute(FunctionContext context) {
        int x = context.blockX(), z = context.blockZ();
        double[] last = LAST.get();
        if (last[0] != x || last[1] != z) {
            last[2] = Terrain.height(x, z);
            last[0] = x;
            last[1] = z;
        }
        return Math.max(-1, Math.min(1, (last[2] - context.blockY()) / 8.0));
    }

    @Override
    public double minValue() { return -1; }

    @Override
    public double maxValue() { return 1; }

    @Override
    public KeyDispatchDataCodec<? extends DensityFunction> codec() { return KeyDispatchDataCodec.of(CODEC); }
}
