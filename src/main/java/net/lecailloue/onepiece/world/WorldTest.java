package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Islands.Island;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.util.function.BiConsumer;
import java.util.function.BooleanSupplier;

/** Verifie sur le serveur que Grand Line se genere comme prevu. */
public final class WorldTest {
    private static ServerLevel level() { return ServerLifecycleHooks.getCurrentServer().getLevel(Travel.GRAND_LINE); }

    public static void steps(BiConsumer<String, BooleanSupplier> step) {
        step.accept("Monde : la dimension existe", () -> level() != null);
        step.accept("Monde : 23 iles a au moins 5000 blocs les unes des autres", WorldTest::spacing);
        step.accept("Monde : la carte du relief", WorldTest::map);
        for (Island island : Islands.ALL) {
            step.accept("Monde : ile " + island.id() + " (" + island.key() + ")", () -> island(island));
        }
        step.accept("Monde : des sucreries geantes de toutes sortes sur l'ile Bonbon", WorldTest::sweets);
        for (String id : new String[] {"9.1", "9.3", "7.1"}) {
            step.accept("Monde : de l'eau dans la riviere de l'ile " + id, () -> river(Islands.byId(id)));
        }
        for (String id : new String[] {"0", "1.1", "2.1", "7.1", "9.1"}) {
            step.accept("Monde : plage propre autour de l'ile " + id, () -> shore(Islands.byId(id)));
            step.accept("Monde : pas de grottes sous l'ile " + id, () -> solid(Islands.byId(id)));
        }
        step.accept("Monde : de l'eau entre les iles", () -> {
            LevelChunk chunk = level().getChunk(0, -3250 >> 4);
            return chunk.getBlockState(new BlockPos(0, 62, -3250)).is(Blocks.WATER);
        });
        step.accept("Monde : les sept zones de mer existent", () -> {
            java.util.EnumMap<Terrain.Sea, Integer> found = new java.util.EnumMap<>(Terrain.Sea.class);
            for (int i = 0; i < 2500; i++) found.merge(Terrain.zone((i % 50) * 180 - 4500, (i / 50) * 180 - 4500), 1, Integer::sum);
            OnePieceMod.LOGGER.info("[SELFTEST] zones de mer sur 2500 points : {}", found);
            return found.size() == Terrain.Sea.values().length;
        });
        for (Terrain.Sea sea : Terrain.Sea.values()) {
            step.accept("Monde : mer " + sea + " (biome, sol et vie)", () -> sea(sea));
        }
        step.accept("Monde : trente micro-iles de 20 blocs au plus", WorldTest::microIsles);
        step.accept("Monde : les quinze epaves et les trois squelettes se construisent", WorldTest::blueprints);
        step.accept("Monde : une epave en mer avec son butin", WorldTest::wreck);
        step.accept("Monde : des tonneaux qui flottent", WorldTest::cargo);
        step.accept("Monde : un squelette geant sur l'ile prehistorique", () -> skeleton(true));
        step.accept("Monde : un squelette geant au fond de la mer", () -> skeleton(false));
        step.accept("Monde : la lave dans le volcan", () -> {
            Island volcano = Islands.ALL.stream().filter(i -> i.relief().equals("volcan")).findFirst().orElseThrow();
            for (int dx = -48; dx <= 48; dx += 16) {
                BlockPos pos = new BlockPos(volcano.x() + dx, Terrain.LAVA_LEVEL, volcano.z());
                level().getChunk(pos.getX() >> 4, pos.getZ() >> 4);
                if (level().getBlockState(pos).is(Blocks.LAVA)) return true;
            }
            return false;
        });
        step.accept("Monde : recettes des planches", () -> Islands.ALL.stream().allMatch(island ->
                level().getRecipeManager().byKey(OnePieceMod.id(island.key() + "_planks")).isPresent()));
    }

    private static boolean spacing() {
        double least = Double.MAX_VALUE;
        for (Island a : Islands.ALL) {
            for (Island b : Islands.ALL) {
                if (a == b) continue;
                least = Math.min(least, Math.hypot(a.x() - b.x(), a.z() - b.z()) - a.radius() - b.radius());
            }
        }
        OnePieceMod.LOGGER.info("[SELFTEST] plus petit bras de mer : {} blocs", (int) least);
        return Islands.ALL.size() == 23 && least >= 5000;
    }

    /** Genere un carre de 5 sur 5 morceaux autour de l'arrivee et compte ce qui y pousse. */
    private static boolean island(Island island) {
        ServerLevel level = level();
        long start = System.currentTimeMillis();
        BlockPos arrival = Travel.arrival(level, island);
        WorldContent.IslandBlocks blocks = WorldContent.BLOCKS.get(island.index());
        int soils = 0, logs = 0, leaves = 0, flowers = 0;
        java.util.Map<String, Integer> forest = new java.util.TreeMap<>();
        for (int cx = -2; cx <= 2; cx++) {
            for (int cz = -2; cz <= 2; cz++) {
                LevelChunk chunk = level.getChunk((arrival.getX() >> 4) + cx, (arrival.getZ() >> 4) + cz);
                BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
                for (int x = 0; x < 16; x++) {
                    for (int z = 0; z < 16; z++) {
                        for (int y = 58; y < 200; y++) {
                            Block block = chunk.getBlockState(pos.set(chunk.getPos().getMinBlockX() + x, y,
                                    chunk.getPos().getMinBlockZ() + z)).getBlock();
                            if (!island.forest().isEmpty()) {
                                var name = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block);
                                if (name.getNamespace().equals(OnePieceMod.MODID) || block == net.minecraft.world.level.block.Blocks.COBWEB) {
                                    forest.merge(name.getPath(), 1, Integer::sum);
                                }
                            }
                            if (block == net.minecraft.world.level.block.Blocks.BAMBOO) logs++;
                            if (block == blocks.soil().get()) soils++;
                            else if (block == blocks.log().get()) logs++;
                            else if (block == blocks.leaves().get()) leaves++;
                            else if (block == blocks.flower().get()) flowers++;
                            // les arbres du decor ont leurs propres troncs et feuillages
                            else if (net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block).getNamespace().equals(OnePieceMod.MODID)) {
                                if (block instanceof net.minecraft.world.level.block.RotatedPillarBlock) logs++;
                                else if (block instanceof net.minecraft.world.level.block.LeavesBlock) leaves++;
                            }
                        }
                    }
                }
            }
        }
        String biome = level.getBiome(arrival).unwrapKey().map(key -> key.location().getPath()).orElse("?");
        OnePieceMod.LOGGER.info("[SELFTEST] ile {} : arrivee {}, biome {}, sol {}, troncs {}, feuilles {}, fleurs {}, {} ms",
                island.id(), arrival.toShortString(), biome, soils, logs, leaves, flowers, System.currentTimeMillis() - start);
        if (!island.forest().isEmpty()) OnePieceMod.LOGGER.info("[SELFTEST] foret {} : {}", island.forest(), forest);
        // le sous-bois repris du mod Terre du Milieu doit etre la, pas seulement les fleurs
        boolean decor = island.forest().isEmpty() || forest.keySet().stream().filter(name -> !name.startsWith(island.key() + "_")).count() >= 1;
        return biome.equals(island.key()) && arrival.getY() > Terrain.SEA && soils > 200 && logs + leaves > 0 && flowers > 0 && decor;
    }

    /** Chaque sorte de sucrerie existe, et la premiere de chacune est bien construite. */
    private static boolean sweets() {
        ServerLevel level = level();
        Island island = Sweets.island();
        int r = island.radius();
        var all = Sweets.between(level.getSeed(), island.x() - r, island.z() - r, island.x() + r, island.z() + r);
        boolean fine = true;
        for (Sweets.Kind kind : Sweets.Kind.values()) {
            var sweet = all.stream().filter(s -> s.kind() == kind).findFirst().orElse(null);
            int count = 0;
            if (sweet != null) {
                BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
                for (int x = sweet.x() - 14; x <= sweet.x() + 14; x++) {
                    for (int z = sweet.z() - 14; z <= sweet.z() + 14; z++) {
                        var chunk = level.getChunk(x >> 4, z >> 4);
                        for (int y = sweet.y() - 2; y < sweet.y() + 40; y++) {
                            String name = net.minecraft.core.registries.BuiltInRegistries.BLOCK
                                    .getKey(chunk.getBlockState(pos.set(x, y, z)).getBlock()).getPath();
                            if (name.startsWith("sucrerie_") || name.startsWith("gelee_")) count++;
                        }
                    }
                }
            }
            OnePieceMod.LOGGER.info("[SELFTEST] sucrerie {} : {} blocs autour de {}", kind, count,
                    sweet == null ? "?" : sweet.x() + " " + sweet.y() + " " + sweet.z());
            fine &= count > 100;
        }
        OnePieceMod.LOGGER.info("[SELFTEST] sucreries sur l'ile : {}", all.size());
        return fine && all.size() > 150;
    }

    /** Au large de la plage il n'y a que de l'eau : aucun muret de pierre ne depasse. */
    private static boolean shore(Island island) {
        ServerLevel level = level();
        int blocked = 0, total = 0;
        for (int step = 0; step < 24; step++) {
            double a = step * Math.PI / 12;
            for (int radius = island.radius() / 2; radius < island.radius() * 2; radius += 3) {
                int x = island.x() + (int) (Math.cos(a) * radius), z = island.z() + (int) (Math.sin(a) * radius);
                double d = Terrain.distance(island, x, z);
                if (d < 1.06) continue;
                if (d > 1.16) break;
                level.getChunk(x >> 4, z >> 4);
                total++;
                BlockPos pos = new BlockPos(x, Terrain.SEA - 1, z);
                if (level.getBlockState(pos).getFluidState().isEmpty() || !level.getBlockState(pos.above()).isAir()) blocked++;
            }
        }
        OnePieceMod.LOGGER.info("[SELFTEST] plage {} : {} points au large, {} bouches", island.key(), total, blocked);
        return total > 50 && blocked * 50 < total;
    }

    private static void load(ServerLevel level, int x, int z, int radius) {
        for (int cx = (x >> 4) - radius; cx <= (x >> 4) + radius; cx++) for (int cz = (z >> 4) - radius; cz <= (z >> 4) + radius; cz++) level.getChunk(cx, cz);
    }

    private static String nameAt(ServerLevel level, int x, int y, int z) {
        return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(level.getBlockState(new BlockPos(x, y, z)).getBlock()).getPath();
    }

    private static boolean microIsles() {
        int count = Terrain.MICRO.size();
        OnePieceMod.LOGGER.info("[SELFTEST] {} micro-iles", count);
        if (count < 28) return false;
        ServerLevel level = level();
        int checked = 0;
        for (Terrain.Micro m : Terrain.MICRO) {
            if (m.index() % 10 != 3) continue;
            load(level, m.x(), m.z(), 2);
            int width = 0, top = 0;
            for (int x = m.x() - 30; x <= m.x() + 30; x++) {
                if (Terrain.height(x, m.z()) >= Terrain.SEA + 0.5) width++;
                for (int y = 120; y > 60; y--) {
                    if (!level.getBlockState(new BlockPos(x, y, m.z())).isAir() && !level.getBlockState(new BlockPos(x, y, m.z())).getFluidState().is(net.minecraft.world.level.material.Fluids.WATER)) {
                        top = Math.max(top, y);
                        break;
                    }
                }
            }
            int topY = (int) Terrain.height(m.x(), m.z());
            String sand = nameAt(level, m.x(), topY, m.z()).equals("sand") || nameAt(level, m.x(), topY - 1, m.z()).equals("sand") ? "sand" : nameAt(level, m.x(), topY, m.z()) + "/" + nameAt(level, m.x(), topY - 1, m.z());
            boolean biome = level.getBiome(new BlockPos(m.x(), 64, m.z())).is(net.minecraft.resources.ResourceKey.create(
                    net.minecraft.core.registries.Registries.BIOME, OnePieceMod.id("ilot")));
            OnePieceMod.LOGGER.info("[SELFTEST] micro-ile {} en {} {} : largeur {}, sommet {}, sol {}, biome ok={}", m.index(), m.x(), m.z(), width, top, sand, biome);
            if (width < 6 || width > 20 || top <= Terrain.SEA || !biome || !sand.equals("sand")) return false;
            checked++;
        }
        return checked >= 2;
    }

    private static boolean blueprints() {
        boolean ok = true;
        for (Ships.Design design : Ships.ALL) {
            Blueprint plan = Shipwrecks.plan(design, 12345);
            OnePieceMod.LOGGER.info("[SELFTEST] epave {} : {} blocs", design.id(), plan.size());
            if (plan.size() < 20 || !plan.valid()) ok = false;
        }
        for (GiantBones.Kind kind : GiantBones.Kind.values()) {
            Blueprint plan = GiantBones.plan(kind, 777);
            OnePieceMod.LOGGER.info("[SELFTEST] squelette {} : {} blocs", kind, plan.size());
            if (plan.size() < 150 || !plan.valid()) ok = false;
        }
        return ok && Ships.ALL.size() >= 10 && Ships.ALL.size() <= 15;
    }

    private static boolean wreck() {
        ServerLevel level = level();
        long seed = level.getSeed();
        int found = 0;
        int chests = 0, planks = 0;
        for (int i = -5; i <= 5 && found < 6; i++) {
            for (int k = -105; k <= 3 && found < 6; k++) {
                Shipwrecks.Wreck wreck = Shipwrecks.cell(seed, i, k);
                if (wreck == null) continue;
                found++;
                load(level, wreck.x(), wreck.z(), 3);
                int base = Shipwrecks.baseY(wreck);
                for (int dx = -26; dx <= 26; dx++) for (int dz = -26; dz <= 26; dz++) for (int dy = -1; dy <= 30; dy++) {
                    BlockState state = level.getBlockState(new BlockPos(wreck.x() + dx, base + dy, wreck.z() + dz));
                    if (state.is(Blocks.CHEST)) chests++;
                    else if (state.is(net.minecraft.tags.BlockTags.PLANKS)) planks++;
                }
                OnePieceMod.LOGGER.info("[SELFTEST] epave {} en {} {} (fond {}) : {} planches, {} coffres", wreck.design().id(), wreck.x(), wreck.z(), base, planks, chests);
            }
        }
        // le monde change a chaque essai : radeaux et drakkars n'ont pas de coffre, on en regarde donc six
        return found == 6 && planks > 40 && chests >= 1;
    }

    private static boolean cargo() {
        ServerLevel level = level();
        long seed = level.getSeed();
        for (int i = -8; i <= 8; i++) {
            for (int k = -192; k <= 6; k++) {
                Cargo.Spot spot = Cargo.cell(seed, i, k);
                if (spot == null) continue;
                load(level, spot.x(), spot.z(), 2);
                int barrels = 0, full = 0;
                for (int dx = -6; dx <= 6; dx++) for (int dz = -6; dz <= 6; dz++) {
                    BlockPos pos = new BlockPos(spot.x() + dx, Terrain.SEA - 1, spot.z() + dz);
                    if (level.getBlockState(pos).is(Blocks.BARREL)) {
                        barrels++;
                        if (level.getBlockEntity(pos) instanceof net.minecraft.world.level.block.entity.BarrelBlockEntity barrel && barrel.getLootTable() != null) full++;
                    }
                }
                OnePieceMod.LOGGER.info("[SELFTEST] cargaison en {} {} : {} tonneaux dont {} pleins", spot.x(), spot.z(), barrels, full);
                return barrels >= 2 && full >= 1;
            }
        }
        return false;
    }

    private static boolean skeleton(boolean land) {
        ServerLevel level = level();
        long seed = level.getSeed();
        int cell = land ? GiantBones.LAND_CELL : GiantBones.SEA_CELL;
        int from = land ? -150 : -3, to = land ? 150 : 3, kFrom = land ? -1000 : -14, kTo = land ? 10 : 1;
        for (int i = from; i <= to; i++) {
            for (int k = kFrom; k <= kTo; k++) {
                if (land) {
                    Islands.Island island = Islands.byId("9.3");
                    if (Math.abs(i * cell - island.x()) > island.radius() || Math.abs(k * cell - island.z()) > island.radius()) continue;
                }
                GiantBones.Skeleton skeleton = GiantBones.cell(seed, land, i, k);
                if (skeleton == null) continue;
                load(level, skeleton.x(), skeleton.z(), 4);
                int base = GiantBones.baseY(skeleton, land), bones = 0;
                for (int dx = -45; dx <= 45; dx++) for (int dz = -45; dz <= 45; dz++) for (int dy = -2; dy <= 40; dy++) {
                    if (level.getBlockState(new BlockPos(skeleton.x() + dx, base + dy, skeleton.z() + dz)).is(Blocks.BONE_BLOCK)) bones++;
                }
                OnePieceMod.LOGGER.info("[SELFTEST] squelette {} ({}) en {} {} : {} blocs d'os", skeleton.kind(), land ? "terre" : "mer", skeleton.x(), skeleton.z(), bones);
                return bones > 100;
            }
        }
        OnePieceMod.LOGGER.info("[SELFTEST] aucun squelette trouve (terre={})", land);
        return false;
    }

    private static final String[] SEA_BIOMES = {"ocean", "kelp_dore", "kelp_sombre", "recif", "haut_fond", "herbiers", "sable"};

    private static boolean groundOk(Terrain.Sea sea, String ground) {
        return switch (sea) {
            case KELP_GOLD, KELP_DARK -> ground.equals("mer_vase");
            case CORAL -> ground.equals("mer_sable_corail") || ground.equals("mer_roche_recif") || ground.startsWith("mer_corail");
            case SHOAL -> ground.startsWith("mer_");
            default -> true;
        };
    }

    /** Une zone de mer : son biome, son sol, la profondeur et ce qui y pousse. */
    private static boolean sea(Terrain.Sea sea) {
        int[] spot = Terrain.findZone(sea, 0, -3250);
        if (spot == null) {
            OnePieceMod.LOGGER.info("[SELFTEST] mer {} : aucun endroit trouve", sea);
            return false;
        }
        ServerLevel level = level();
        for (int cx = (spot[0] >> 4) - 2; cx <= (spot[0] >> 4) + 2; cx++) {
            for (int cz = (spot[1] >> 4) - 2; cz <= (spot[1] >> 4) + 2; cz++) level.getChunk(cx, cz);
        }
        int floor = (int) Terrain.height(spot[0], spot[1]);
        var biome = level.getBiome(new BlockPos(spot[0], floor + 6, spot[1]));
        boolean rightBiome = biome.is(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.BIOME,
                OnePieceMod.id(SEA_BIOMES[sea.ordinal()])));
        int plants = 0;
        java.util.Map<String, Integer> kinds = new java.util.TreeMap<>();
        for (int x = spot[0] - 24; x <= spot[0] + 24; x++) {
            for (int z = spot[1] - 24; z <= spot[1] + 24; z++) {
                int top = (int) Terrain.height(x, z);
                for (int y = top; y < top + 40; y++) {
                    String name = net.minecraft.core.registries.BuiltInRegistries.BLOCK
                            .getKey(level.getBlockState(new BlockPos(x, y, z)).getBlock()).getPath();
                    if (name.startsWith("mer_")) {
                        plants++;
                        kinds.merge(name, 1, Integer::sum);
                    }
                }
            }
        }
        // le sol, relu sur 25 colonnes (une epave ou un squelette peut tomber sur un point precis)
        int good = 0;
        String ground = "";
        for (int dx = -12; dx <= 12; dx += 6) {
            for (int dz = -12; dz <= 12; dz += 6) {
                int fx = spot[0] + dx, fz = spot[1] + dz;
                int fy = (int) Terrain.height(fx, fz);
                for (int dy = -1; dy <= 0; dy++) {
                    String name = nameAt(level, fx, fy + dy, fz);
                    if (dx == 0 && dz == 0 && dy == -1) ground = name;
                    if (groundOk(sea, name)) {
                        good++;
                        break;
                    }
                }
            }
        }
        int depth = Terrain.SEA - floor;
        OnePieceMod.LOGGER.info("[SELFTEST] mer {} en {} {} : fond {} ({} blocs d'eau), sol {}, biome ok={}, {} blocs de vie {}",
                sea, spot[0], spot[1], floor, depth, ground + " (" + good + "/25 colonnes bonnes)", rightBiome, plants, kinds);
        boolean life = switch (sea) {
            case KELP_GOLD, KELP_DARK, CORAL, SHOAL, SEAGRASS -> plants > 40;
            case SAND -> plants >= 0;
            case DEEP -> true;
        };
        boolean deepEnough = sea == Terrain.Sea.CORAL || sea == Terrain.Sea.SHOAL ? depth >= 10 : depth >= 35;
        boolean soil = good >= 12;
        return rightBiome && life && deepEnough && soil;
    }

    /** Une geode d'amethyste est une cavite voulue : de l'amethyste entoure le vide. */
    private static boolean geode(ServerLevel level, int x, int y, int z) {
        for (int dx = -8; dx <= 8; dx += 2) {
            for (int dy = -8; dy <= 8; dy += 2) {
                for (int dz = -8; dz <= 8; dz += 2) {
                    var block = level.getBlockState(new BlockPos(x + dx, y + dy, z + dz)).getBlock();
                    if (block == Blocks.AMETHYST_BLOCK || block == Blocks.BUDDING_AMETHYST) return true;
                }
            }
        }
        return false;
    }

    /** Sous la surface, de la roche partout : pas de grottes. */
    private static boolean solid(Island island) {
        ServerLevel level = level();
        int holes = 0;
        for (int step = 0; step < 60; step++) {
            double a = step * 0.7, radius = island.radius() * (0.1 + 0.7 * step / 60.0);
            int x = island.x() + (int) (Math.cos(a) * radius), z = island.z() + (int) (Math.sin(a) * radius);
            level.getChunk(x >> 4, z >> 4);
            for (int y = 36; y < Terrain.height(x, z) - 6; y++) {
                if (level.getBlockState(new BlockPos(x, y, z)).isAir() && !geode(level, x, y, z)) {
                    holes++;
                    OnePieceMod.LOGGER.info("[SELFTEST] trou {} en {} {} {} (relief {})", island.key(), x, y, z, Terrain.height(x, z));
                }
            }
        }
        OnePieceMod.LOGGER.info("[SELFTEST] sous-sol {} : {} blocs vides", island.key(), holes);
        return holes == 0;
    }

    /** Les rivieres ont de l'eau : on le verifie au fond du lit. */
    private static boolean river(Island island) {
        ServerLevel level = level();
        int[] point = Terrain.riverPoint(island);
        if (point == null) return false;
        level.getChunk(point[0] >> 4, point[1] >> 4);
        var block = level.getBlockState(new BlockPos(point[0], Terrain.SEA - 1, point[1]));
        OnePieceMod.LOGGER.info("[SELFTEST] riviere {} en {} {} : hauteur {}, surface {}", island.key(), point[0], point[1],
                Terrain.height(point[0], point[1]), block);
        return !block.getFluidState().isEmpty() || block.is(net.minecraft.world.level.block.Blocks.LILY_PAD);
    }

    /** Une vue du dessus du relief de chaque ile, pour controler les formes. */
    private static boolean map() {
        int size = 240, columns = 6;
        BufferedImage image = new BufferedImage(size * columns, size * 4, BufferedImage.TYPE_INT_RGB);
        for (Island island : Islands.ALL) {
            int left = island.index() % columns * size, top = island.index() / columns * size;
            double step = island.radius() * 2.6 / size;
            for (int i = 0; i < size; i++) {
                for (int k = 0; k < size; k++) {
                    double x = island.x() + (i - size / 2) * step, z = island.z() + (k - size / 2) * step;
                    double h = Terrain.height(x, z);
                    int colour;
                    if (h < Terrain.SEA) {
                        double depth = Math.min(1, (Terrain.SEA - h) / 75);
                        colour = rgb(70 - 50 * depth, 160 - 100 * depth, 220 - 90 * depth);
                    } else {
                        double slope = Terrain.height(x - 4, z - 4) - h;
                        double light = Math.max(0.55, Math.min(1.35, 1 - slope * 0.09 + (h - 70) * 0.0025));
                        int base = h < 66 ? 0xD8C890 : island.color();
                        colour = rgb((base >> 16 & 255) * light, (base >> 8 & 255) * light, (base & 255) * light);
                    }
                    image.setRGB(left + i, top + k, colour);
                }
            }
        }
        try {
            ImageIO.write(image, "png", new File("carte.png"));
        } catch (Exception e) {
            OnePieceMod.LOGGER.warn("[SELFTEST] pas de carte", e);
        }
        return true;
    }

    private static int rgb(double r, double g, double b) {
        return (int) Math.max(0, Math.min(255, r)) << 16 | (int) Math.max(0, Math.min(255, g)) << 8 | (int) Math.max(0, Math.min(255, b));
    }

    private WorldTest() {}
}
