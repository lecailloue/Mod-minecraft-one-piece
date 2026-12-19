package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.SeaFish;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.List;
import java.util.Optional;

/**
 * Rend l'ocean vivant : le jeu ne fait apparaitre que quelques animaux marins par joueur, alors on ajoute nous-memes
 * des bancs de poissons autour de chaque joueur dans l'eau de Grand Line, tant qu'il n'y en a pas assez.
 * Les especes viennent de la liste de la zone (poissons du jeu et les notres).
 */
public final class SeaLife {
    /** Nombre d'animaux marins que l'on veut autour d'un joueur (dans un carre de 112 blocs). */
    private static final int TARGET = 110;

    static void init() {
        NeoForge.EVENT_BUS.addListener(SeaLife::onTick);
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 8 != 3) return;
        if (!(player.level() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE || player.isSpectator()) return;
        List<WaterAnimal> near = level.getEntitiesOfClass(WaterAnimal.class, player.getBoundingBox().inflate(56, 60, 56));
        if (near.size() >= TARGET) return;
        // plusieurs essais : certains endroits sont de la terre ou trop peu profonds
        for (int tries = 0; tries < 10; tries++) {
            double angle = level.random.nextDouble() * Math.PI * 2, distance = 18 + level.random.nextDouble() * 40;
            double x = player.getX() + Math.cos(angle) * distance, z = player.getZ() + Math.sin(angle) * distance;
            double floor = Terrain.height(x, z), depth = Terrain.SEA - floor;
            if (depth < 4) continue;
            BlockPos column = BlockPos.containing(x, floor + 1, z);
            if (!level.hasChunkAt(column)) continue;
            MobSpawnSettings settings = level.getBiome(column).value().getMobSettings();
            // surtout des petits poissons, qui nagent en bancs
            MobCategory category = level.random.nextInt(5) < 3 ? MobCategory.WATER_AMBIENT : MobCategory.WATER_CREATURE;
            Optional<MobSpawnSettings.SpawnerData> pick = settings.getMobs(category).getRandom(level.random);
            if (pick.isEmpty()) continue;
            MobSpawnSettings.SpawnerData data = pick.get();
            int count = data.minCount + level.random.nextInt(data.maxCount - data.minCount + 1);
            if (category == MobCategory.WATER_AMBIENT) count = count * 3 / 2 + 1;
            boolean bottom = false;
            Entity probe = data.type.create(level);
            if (probe instanceof SeaFish fish) {
                SeaFish.Kind kind = fish.kind();
                bottom = kind == SeaFish.Kind.CRAB_RED || kind == SeaFish.Kind.CRAB_SPIDER || kind == SeaFish.Kind.LOBSTER
                        || kind == SeaFish.Kind.STARFISH || kind == SeaFish.Kind.OCTOPUS;
            }
            if (probe != null) probe.discard();
            double top = Terrain.SEA - 3;
            double baseY = bottom ? floor + 1 : Math.min(top, floor + 3 + level.random.nextDouble() * Math.max(1, top - floor - 3));
            int placed = 0;
            for (int i = 0; i < count; i++) {
                double fx = x + (level.random.nextDouble() - 0.5) * 7, fz = z + (level.random.nextDouble() - 0.5) * 7;
                double fy = bottom ? Terrain.height(fx, fz) + 1 : baseY + (level.random.nextDouble() - 0.5) * 3;
                BlockPos pos = BlockPos.containing(fx, fy, fz);
                if (!level.hasChunkAt(pos) || !level.getFluidState(pos).is(FluidTags.WATER)) continue;
                Entity entity = data.type.create(level);
                if (!(entity instanceof Mob mob)) continue;
                mob.moveTo(fx, fy, fz, level.random.nextFloat() * 360, 0);
                if (!level.noCollision(mob)) {
                    mob.discard();
                    continue;
                }
                mob.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.NATURAL, null);
                level.addFreshEntity(mob);
                placed++;
            }
            if (placed > 0) return;
        }
    }

    private SeaLife() {}
}
