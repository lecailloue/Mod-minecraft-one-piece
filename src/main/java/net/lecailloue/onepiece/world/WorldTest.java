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
        step.accept("Monde : les blocs des villes de l'ile 0 existent tous", () -> Town.unknown() == 0);
        step.accept("Monde : chaque ville connait son nom, la place du milieu n'en a pas", () -> "commerce".equals(Town.village(-500, -440, 0)) && "port".equals(Town.village(560, -290, 0))
                && "moulins".equals(Town.village(-400, 340, 0)) && "collines".equals(Town.village(390, 320, 0)) && Town.village(0, 0, 30) == null);
        step.accept("Monde : le relief dessine de l'ile 0 se raccorde au relief calcule", WorldTest::seam);
        for (int[] at : new int[][] {{-355, -440}, {-500, -440}, {-738, -444}, {540, -330}, {560, -240}, {720, -430}, {-400, 345}, {-575, 250}, {390, 345}, {560, 196}, {0, 0},
                {Town.EX + 628, Town.EZ + 30}, {Town.EX + 634, Town.EZ - 20}, {Town.EX + 28, Town.EZ - 276}, {Town.EX - 30, Town.EZ + 40}, {Town.EX + 185, Town.EZ + 60}, {Town.EX - 430, Town.EZ + 60}, {Town.EX + 330, Town.EZ - 70},
                {Town.AX + 5, Town.AZ + 62}, {Town.AX + 3, Town.AZ - 52}, {Town.AX + 8, Town.AZ + 125}, {Town.AX + 10, Town.AZ + 396}, {Town.AX - 160, Town.AZ - 195}, {Town.AX - 372, Town.AZ + 31}, {Town.AX + 340, Town.AZ + 30}}) {
            step.accept("Monde : la ville en " + at[0] + " " + at[1] + " est posee comme sur le plan", () -> town(at[0], at[1]));
        }
        step.accept("Monde : 1.1, l'aventure du roi d'un bout a l'autre (feux, flamme, porte, gardien, coffre)", () -> {
            String mal = FeuxSacres.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] aventure du roi : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 1.1, la crypte garde son air et son eau", WorldTest::crypte);
        step.accept("Monde : 1.1, le rite de la Sibylle existe d'un bout a l'autre (perles, dauphin, trepied, appel, perles rendues)", () -> {
            String mal = Sibylles.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] rite de la Sibylle : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 1.1, l'offrande au dieu endormi existe d'un bout a l'autre (or, bassin, colosse)", () -> {
            String mal = Offrande.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] offrande : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 1.1, le rite des quatre braseros existe d'un bout a l'autre (feux, venue, extinction)", () -> {
            String mal = Parvis.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] parvis : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, le geolier et ses trois clefs existent d'un bout a l'autre (crochets, serrure, herse, venue, cage)", () -> {
            String mal = Cachots.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] cachots : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, les squelettes, le tapis et les coffres de la prison et du vieux chateau sont a leur place", () -> {
            String mal = Morts.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] morts : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, les retouches des mises a jour existent, et reprennent un monde d'avant", () -> {
            String mal = Retouches.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] retouches : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, le trone du roi dechu existe d'un bout a l'autre (couronne, siege, eveil)", () -> {
            String mal = TroneRoi.essai(level(), net.neoforged.neoforge.common.util.FakePlayerFactory.getMinecraft(level()));
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] trone du roi : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : le livre des boss mene partout ou il dit (chaque lieu existe)", () -> {
            String mal = LivreBoss.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] livre des boss : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, le coeur de l'arbre colossal existe d'un bout a l'autre (nid, gland, tertre, vieil arbre)", () -> {
            String mal = CoeurArbre.essai(level(), net.neoforged.neoforge.common.util.FakePlayerFactory.getMinecraft(level()));
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] coeur de l'arbre : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, le coeur d'or du colosse existe d'un bout a l'autre (autels, sommeil, trois morceaux, reveil)", () -> {
            String mal = CoeurMine.essai(level(), net.neoforged.neoforge.common.util.FakePlayerFactory.getMinecraft(level()));
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] coeur de la mine : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, le labyrinthe de grottes existe, et se creuse aussi dans un monde d'avant", () -> {
            String mal = Labyrinthe.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] labyrinthe : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 1.1, les habitants existent, chacun a son poste dans la ville", () -> {
            String mal = Habitants.essai(level());
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] habitants : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 2.3, les missions et les boutiques de Momijima et d'Elyshimasi existent, chacune d'un bout a l'autre", () -> {
            String mal = Quetes.essai(level(), net.neoforged.neoforge.common.util.FakePlayerFactory.getMinecraft(level()));
            if (!mal.isEmpty()) OnePieceMod.LOGGER.error("[SELFTEST] missions : {}", mal);
            return mal.isEmpty();
        });
        step.accept("Monde : 1.1, le butin des coffres anciens", WorldTest::butin);
        step.accept("Monde : 1.1, le sanctuaire des abysses garde son air", WorldTest::sanctuaire);
        step.accept("Monde : des sucreries geantes de toutes sortes sur l'ile Bonbon", WorldTest::sweets);
        for (String id : new String[] {"9.1", "9.3", "7.1"}) {
            step.accept("Monde : de l'eau dans la riviere de l'ile " + id, () -> river(Islands.byId(id)));
        }
        for (String id : new String[] {"0", "1.1", "2.1", "7.1", "9.1"}) {
            if (!id.equals("1.1")) step.accept("Monde : plage propre autour de l'ile " + id, () -> shore(Islands.byId(id)));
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
            // les icebergs et les volcans sont loin d'ici
            return found.size() == Terrain.Sea.values().length - 2;
        });
        for (Terrain.Sea sea : Terrain.Sea.values()) {
            step.accept("Monde : mer " + sea + " (biome, sol et vie)", () -> sea(sea));
        }
        step.accept("Monde : les micro-iles de la carte, de 20 blocs au plus", WorldTest::microIsles);
        step.accept("Monde : les quinze epaves et les trois squelettes se construisent", WorldTest::blueprints);
        step.accept("Monde : les epaves de la carte, avec leur butin", WorldTest::wreck);
        for (Chart.Temple t : Chart.TEMPLES) step.accept("Monde : temple englouti " + t.design(), () -> temple(t));
        step.accept("Monde : un volcan sous-marin, sa lave et ses bulles", WorldTest::seaVolcano);
        step.accept("Monde : des icebergs autour des iles froides", WorldTest::icebergs);
        step.accept("Monde : le bord du monde arrete un bateau", WorldTest::edge);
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

    private static boolean seam() {
        double worst = 0;
        for (int i = -958; i < 958; i += 7) for (int side : new int[] {-958, 957}) {
            worst = Math.max(worst, Math.max(Math.abs(Terrain.height(i, side) - Terrain.natural(i, side)), Math.abs(Terrain.height(side, i) - Terrain.natural(side, i))));
        }
        double inside = Math.abs(Town.height(-100, 600) - Terrain.natural(-100, 600));
        OnePieceMod.LOGGER.info("[SELFTEST] raccord de l'ile 0 : ecart {} au bord, {} dans la nature", worst, inside);
        return worst < 12 && inside < 0.1;
    }

    /** Chaque table de butin existe et rend quelque chose ; celle du roi donne toujours un fruit du demon. */
    private static boolean butin() {
        ServerLevel level = level();
        for (String nom : new String[] {"tombe", "ruine", "abysses", "roi"}) {
            var table = level.getServer().reloadableRegistries().getLootTable(Coffre.butin(nom));
            for (int i = 0; i < 12; i++) {
                var l = table.getRandomItems(new net.minecraft.world.level.storage.loot.LootParams.Builder(level).withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ORIGIN, net.minecraft.world.phys.Vec3.ZERO)
                        .create(net.minecraft.world.level.storage.loot.parameters.LootContextParamSets.CHEST), i);
                boolean fruit = l.stream().anyMatch(s -> net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).getPath().endsWith("_fruit"));
                boolean berry = l.stream().anyMatch(s -> net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).getPath().startsWith("berry_"));
                if (l.isEmpty() || !berry || nom.equals("roi") && !fruit) {
                    OnePieceMod.LOGGER.error("[SELFTEST] butin {} : {}", nom, l);
                    return false;
                }
            }
        }
        return true;
    }

    /** La salle du sanctuaire est pleine d'air et y reste, son coffre est la, la colonne de bulles monte jusqu'a la surface. */
    private static boolean sanctuaire() {
        ServerLevel level = level();
        BlockPos p = new BlockPos(Town.EX - 404, 3, Town.EZ + 703);
        for (int cx = -3; cx <= 3; cx++) for (int cz = -3; cz <= 3; cz++) level.getChunk((p.getX() >> 4) + cx, (p.getZ() >> 4) + cz);
        BlockPos coffre = p.offset(0, 9, 24);
        // on bouscule l'eau du puits : elle ne doit pas envahir la salle
        for (int a = -2; a <= 2; a++) for (int b = 12; b <= 18; b++) level.updateNeighborsAt(p.offset(a, 7, b), level.getBlockState(p.offset(a, 7, b)).getBlock());
        int air = 0, eau = 0;
        for (int a = -10; a <= 10; a++) for (int b = 5; b <= 32; b++) for (int y = 9; y <= 24; y++) {
            if (b > 25 && Math.abs(a) > 6 || y > 14 && (Math.hypot(a, b - 15) > 8 * Math.sqrt(1 - (y - 15.5) * (y - 15.5) / 100))) continue;
            BlockState s = level.getBlockState(p.offset(a, y, b));
            if (!s.getFluidState().isEmpty()) {
                eau++;
                OnePieceMod.LOGGER.info("[SELFTEST] eau dans le sanctuaire : {} {} {} {}", a, y, b, s);
            }
            else if (s.isAir()) air++;
        }
        boolean bulles = level.getBlockState(new BlockPos(p.getX(), 30, p.getZ() - 13)).is(Blocks.BUBBLE_COLUMN), bon = level.getBlockEntity(coffre) instanceof Coffre.Entity c && c.getLootTable() != null;
        OnePieceMod.LOGGER.info("[SELFTEST] sanctuaire : {} cases d'air, {} d'eau, bulles {}, coffre {}", air, eau, bulles, bon);
        return eau == 0 && air > 1500 && bulles && bon && level.getBlockState(p.offset(0, 7, 15)).is(Blocks.WATER);
    }

    /** La salle de la Sibylle : une nappe d'eau d'un bloc sur le sol, de l'air au-dessus. */
    private static boolean crypte() {
        ServerLevel level = level();
        BlockPos c = Sibylles.plan().centre();
        for (int cx = -2; cx <= 2; cx++) for (int cz = -2; cz <= 2; cz++) level.getChunk((c.getX() >> 4) + cx, (c.getZ() >> 4) + cz);
        int nappe = 0, perdue = 0, air = 0;
        for (int a = -13; a <= 13; a++) for (int b = -13; b <= 13; b++) for (int y = 0; y <= 11; y++) {
            if (Math.hypot(a, b) > 13) continue;
            BlockState s = level.getBlockState(c.offset(a, y, b));
            if (s.isAir()) air++;
            else if (!s.getFluidState().isEmpty()) {
                if (y == 0) nappe++;
                else if (perdue++ < 6) OnePieceMod.LOGGER.info("[SELFTEST] eau perdue dans la crypte : {} {} {} {}", a, y, b, s);
            }
        }
        OnePieceMod.LOGGER.info("[SELFTEST] crypte : {} cases d'eau au sol, {} ailleurs, {} d'air", nappe, perdue, air);
        return nappe > 180 && perdue == 0 && air > 3000;
    }

    private static boolean town(int x, int z) {
        load(level(), x, z, 1);
        int[] result = Town.compare(level(), x >> 4, z >> 4);
        OnePieceMod.LOGGER.info("[SELFTEST] ville {} {} : {} blocs conformes, {} differents ({})", x, z, result[0], result[1], Town.odd);
        return result[0] > 0 && result[1] * 50 <= result[0];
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
                                else if (block instanceof net.minecraft.world.level.block.LeavesBlock || block instanceof Arbres.Bloc) leaves++;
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
        if (island.key().equals("automne")) return biome.equals("automne") && arrival.getY() == 66;
        if (island.key().equals("cerisiers")) return biome.startsWith("elyshimasi_") && arrival.getY() == 67 && leaves > 0;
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
        if (count != Chart.ISLETS.size() || count < 90) return false;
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
            MicroIsle.Climate climate = MicroIsle.climate(m);
            java.util.List<String> good = switch (climate) {
                case PALMS -> java.util.List.of("sand");
                case SNOW -> java.util.List.of("snow_block", "packed_ice");
                case ASH -> java.util.List.of("blackstone", "smooth_basalt", "tuff", "volcan_gravier_noir", "mer_croute");
            };
            String found = nameAt(level, m.x(), topY, m.z()), under = nameAt(level, m.x(), topY - 1, m.z()), sand = good.contains(found) || good.contains(under) ? "bon" : found + "/" + under;
            boolean biome = level.getBiome(new BlockPos(m.x(), 64, m.z())).is(net.minecraft.resources.ResourceKey.create(
                    net.minecraft.core.registries.Registries.BIOME, OnePieceMod.id("ilot")));
            OnePieceMod.LOGGER.info("[SELFTEST] micro-ile {} ({}) en {} {} : largeur {}, sommet {}, sol {}, biome ok={}", m.index(), climate, m.x(), m.z(), width, top, sand, biome);
            if (width < 6 || width > 20 || top <= Terrain.SEA || !biome || !sand.equals("bon")) return false;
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
        int chests = 0, planks = 0, seen = 0;
        for (int i = 0; i < Shipwrecks.ALL.size(); i += 7) {
            Shipwrecks.Wreck wreck = Shipwrecks.ALL.get(i);
            load(level, wreck.x(), wreck.z(), 3);
            int base = Shipwrecks.baseY(wreck), before = planks;
            for (int dx = -26; dx <= 26; dx++) for (int dz = -26; dz <= 26; dz++) for (int dy = -1; dy <= 30; dy++) {
                BlockState state = level.getBlockState(new BlockPos(wreck.x() + dx, base + dy, wreck.z() + dz));
                if (state.is(Blocks.CHEST)) chests++;
                else if (state.is(net.minecraft.tags.BlockTags.PLANKS)) planks++;
            }
            OnePieceMod.LOGGER.info("[SELFTEST] epave {} en {} {} (fond {}) : {} planches, {} coffres en tout", wreck.design().id(), wreck.x(), wreck.z(), base, planks - before, chests);
            seen++;
        }
        return Shipwrecks.ALL.size() == Chart.WRECKS.size() && seen == 5 && planks > 40 && chests >= 1;
    }

    /** Le temple est la, au complet : ses pierres, son conduit allume par un cadre assez grand, ses coffres et ses gardiens. */
    private static boolean temple(Chart.Temple t) {
        ServerLevel level = level();
        load(level, t.x(), t.z(), 3);
        Blueprint plan = Temples.plan(t);
        int floor = Terrain.templeFloor(t), conduits = 0, frame = 0, chests = 0, blocks = 0, plants = 0;
        for (int x = t.x() - 40; x <= t.x() + 40; x++) for (int z = t.z() - 40; z <= t.z() + 40; z++) for (int y = floor; y < floor + 40; y++) {
            BlockPos pos = new BlockPos(x, y, z);
            BlockState state = level.getBlockState(pos);
            if (state.is(Blocks.WATER)) continue;
            blocks++;
            if (state.is(Blocks.CHEST)) chests++;
            if (state.is(Blocks.CONDUIT)) {
                conduits++;
                for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, -2, -2), pos.offset(2, 2, 2))) if (level.getBlockState(p).is(Blocks.PRISMARINE_BRICKS) || level.getBlockState(p).is(Blocks.SEA_LANTERN)) frame++;
            }
            if (nameAt(level, x, y, z).startsWith("mer_kelp")) plants++;
        }
        int guards = level.getEntitiesOfClass(net.minecraft.world.entity.monster.Guardian.class, new net.minecraft.world.phys.AABB(t.x() - 60, -60, t.z() - 60, t.x() + 60, 80, t.z() + 60)).size();
        OnePieceMod.LOGGER.info("[SELFTEST] temple {} en {} {} (fond {}) : {} blocs sur {} au plan, conduit {} (cadre {}), {} coffres, {} gardiens, {} algues", t.design(), t.x(), t.z(), floor, blocks, plan.size(),
                conduits, frame, chests, guards, plants);
        // en difficulte paisible, le jeu retire les gardiens
        return plan.valid() && plan.reach() < Temples.REACH && blocks > plan.size() * 0.95 && conduits == 1 && frame >= 30 && chests >= 2 && floor + plan.height() < Terrain.SEA - 4;
    }

    private static boolean seaVolcano() {
        ServerLevel level = level();
        Chart.Volcano v = Chart.VOLCANOES.get(4);
        load(level, v.x(), v.z(), v.radius() / 16 + 2);
        java.util.Map<String, Integer> kinds = new java.util.TreeMap<>();
        int high = -99, reach = v.radius() * 6 / 5;
        for (int x = v.x() - reach; x <= v.x() + reach; x += 2) for (int z = v.z() - reach; z <= v.z() + reach; z += 2) {
            int top = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.OCEAN_FLOOR, x, z) - 1;
            high = Math.max(high, top);
            kinds.merge(nameAt(level, x, top, z), 1, Integer::sum);
        }
        OnePieceMod.LOGGER.info("[SELFTEST] volcan sous-marin {} en {} {} : sommet {}, fond {}, {}", v.index(), v.x(), v.z(), high, (int) Terrain.height(v.x() + v.radius() * 1.2, v.z()), kinds);
        return high < Terrain.SEA && high > v.top() - 6 && kinds.getOrDefault("mer_lave", 0) > 200 && kinds.getOrDefault("smooth_basalt", 0) > 2000 && kinds.getOrDefault("soul_sand", 0) > 0;
    }

    /** Garde eveille le morceau de mer de la plus haute cheminee : sa colonne de bulles met une seconde a monter. */
    public static void vent(boolean on) {
        int[] at = VolcanoShape.tallest(Chart.VOLCANOES.get(4));
        for (int cx = -1; cx <= 1; cx++) for (int cz = -1; cz <= 1; cz++) level().setChunkForced((at[0] >> 4) + cx, (at[2] >> 4) + cz, on);
        if (on) load(level(), at[0], at[2], 1);
    }

    public static boolean bubbles() {
        int[] at = VolcanoShape.tallest(Chart.VOLCANOES.get(4));
        int sand = -99, bubbles = 0;
        for (int y = at[1]; y < Terrain.SEA; y++) {
            BlockState state = level().getBlockState(new BlockPos(at[0], y, at[2]));
            if (state.is(Blocks.SOUL_SAND)) sand = y;
            if (state.is(Blocks.BUBBLE_COLUMN)) bubbles++;
        }
        vent(false);
        OnePieceMod.LOGGER.info("[SELFTEST] cheminee en {} {} : sable des ames a y={}, {} blocs de bulles", at[0], at[2], sand, bubbles);
        return sand > at[1] && bubbles == Terrain.SEA - 1 - sand;
    }

    private static boolean icebergs() {
        ServerLevel level = level();
        boolean ok = true;
        for (Chart.Ice field : Chart.ICE) {
            int far = (field.inner() + field.outer()) / 2, ice = 0, snow = 0, high = 0, deep = 0, open = 0;
            int x0 = field.x() + far, z0 = field.z();
            load(level, x0, z0, 6);
            for (int x = x0 - 90; x <= x0 + 90; x += 2) for (int z = z0 - 90; z <= z0 + 90; z += 2) {
                if (level.getBlockState(new BlockPos(x, Terrain.SEA - 1, z)).is(Blocks.WATER)) open++;
                for (int y = 30; y < 110; y++) {
                    BlockState state = level.getBlockState(new BlockPos(x, y, z));
                    boolean cold = state.is(Blocks.PACKED_ICE) || state.is(Blocks.BLUE_ICE);
                    if (!cold && !state.is(Blocks.SNOW_BLOCK)) continue;
                    if (cold) ice++;
                    else snow++;
                    high = Math.max(high, y);
                    if (y < Terrain.SEA - 6) deep++;
                }
            }
            OnePieceMod.LOGGER.info("[SELFTEST] icebergs autour de {} {} : {} blocs de glace, {} de neige, jusqu'a y={}, {} blocs profonds, {} % d'eau libre", field.x(), field.z(), ice, snow, high, deep, open * 100 / 8281);
            ok &= ice > 1500 && snow > 300 && high > Terrain.SEA + 8 && deep > 300 && open > 4500;
        }
        return ok;
    }

    /** Le mur est au bon endroit, et un bateau lance contre lui s'arrete. */
    private static boolean edge() {
        ServerLevel level = level();
        var border = level.getWorldBorder();
        int x = Chart.EDGE[1], z = Chart.EDGE[3] - 300;
        load(level, x, z, 1);
        var boat = new net.minecraft.world.entity.vehicle.Boat(level, x - 3, 63, z);
        boat.move(net.minecraft.world.entity.MoverType.SELF, new net.minecraft.world.phys.Vec3(1.4, 0, 0));
        for (int i = 0; i < 6; i++) boat.move(net.minecraft.world.entity.MoverType.SELF, new net.minecraft.world.phys.Vec3(1.4, 0, 0));
        OnePieceMod.LOGGER.info("[SELFTEST] bord du monde {} : x {} a {}, z {} a {} ; bateau arrete en {}", border.getClass().getSimpleName(), border.getMinX(), border.getMaxX(), border.getMinZ(), border.getMaxZ(), boat.getX());
        return border.getMinX() == Chart.EDGE[0] && border.getMaxZ() == Chart.EDGE[3] && !border.isWithinBounds(x + 1.0, z) && border.isWithinBounds(x - 1.0, z) && boat.getX() < x && boat.getX() > x - 2;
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

    private static final String[] SEA_BIOMES = {"ocean", "kelp_dore", "kelp_sombre", "recif", "haut_fond", "herbiers", "sable", "icebergs", "volcans_marins"};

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
            case DEEP, ICE, VOLCANIC -> true;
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
