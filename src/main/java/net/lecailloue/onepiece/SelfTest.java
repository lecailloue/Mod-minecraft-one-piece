package net.lecailloue.onepiece;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.damagesource.DamageSource;
import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.function.BooleanSupplier;

/** Test automatique sur serveur (-Donepiece.selftest) : lance chaque technique sur des monstres. */
public final class SelfTest {
    private record Step(String name, int delay, Runnable setup, BooleanSupplier check) {}

    private static final List<Step> STEPS = new ArrayList<>();
    private static int index = -1, wait = 40, fails;
    private static ServerLevel level;
    private static FakePlayer player;
    private static Mob a, b;
    private static boolean chargedArms;

    public static void init() { NeoForge.EVENT_BUS.addListener(SelfTest::tick); }

    private static void tick(ServerTickEvent.Post event) {
        MinecraftServer server = event.getServer();
        if (wait-- > 0) return;
        try {
            if (level == null) {
                prepare(server);
                wait = 60;
                return;
            }
            if (index >= 0) {
                Step done = STEPS.get(index);
                report(done.name, done.check.getAsBoolean());
            }
            if (++index >= STEPS.size()) {
                OnePieceMod.LOGGER.info("[SELFTEST] RESULTAT: {}", fails == 0 ? "OK" : "ECHECS=" + fails);
                server.halt(false);
                wait = Integer.MAX_VALUE;
                return;
            }
            // une etape "Suite" continue la precedente
            if (!STEPS.get(index).name.startsWith("Suite")) reset();
            STEPS.get(index).setup.run();
            wait = STEPS.get(index).delay;
        } catch (Throwable t) {
            OnePieceMod.LOGGER.error("[SELFTEST] EXCEPTION", t);
            OnePieceMod.LOGGER.info("[SELFTEST] RESULTAT: ECHEC");
            server.halt(false);
            wait = Integer.MAX_VALUE;
        }
    }

    private static void report(String name, boolean ok) {
        if (!ok) fails++;
        String details = a == null ? "" : " (cible A : " + a.getHealth() + "/" + a.getMaxHealth() + " en " + a.position() + ")";
        OnePieceMod.LOGGER.info("[SELFTEST] {} : {}{}", name, ok ? "ok" : "ECHEC", ok ? "" : details);
    }

    private static void prepare(MinecraftServer server) {
        level = server.overworld();
        for (int x = -4; x <= 3; x++) for (int z = -2; z <= 4; z++) level.setChunkForced(x, z, true);
        for (int x = -16; x <= 15; x++) for (int z = -16; z <= 15; z++) level.setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.STONE.defaultBlockState());
        player = FakePlayerFactory.get(level, new GameProfile(UUID.fromString("0f8fad5b-d9cb-469f-a165-70867728950e"), "Testeur"));
        steps();
    }

    private static void reset() {
        EarthForm.flush();
        FreeRule.set(level.getServer(), false);
        for (var entity : level.getEntitiesOfClass(net.minecraft.world.entity.Entity.class, new AABB(-32, 190, -32, 32, 290, 32))) entity.discard();
        a = null;
        b = null;
        // le sol est refait : les meteorites le creusent
        for (int x = -16; x <= 15; x++) {
            for (int z = -16; z <= 15; z++) {
                level.setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.STONE.defaultBlockState());
                for (int y = 200; y <= 202; y++) level.setBlockAndUpdate(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState());
            }
        }
        player.moveTo(0.5, 200, 0.5, 0, 0);
        player.setYHeadRot(0);
        player.getInventory().clearContent();
        Powers.setFruit(player, Fruit.BARA);
        Powers.Session session = Powers.session(player);
        java.util.Arrays.fill(session.readyAt, 0);
        session.invulnerableTicks = 0;
        session.mochiBodyTicks = 0;
        session.sealedTicks = 0;
        session.charge = 0;
        session.spiderTicks = 0;
        session.meteor = null;
        player.setHealth(player.getMaxHealth());
        Powers.stopRock(player);
        Powers.stopSwing(player);
        session.cage = null;
        Skills.unlockAll(player);
        Skills.clearUpgrades(player);
        session.nekoMove = null;
        session.tekkai = 0;
        session.fluid = 0;
        session.tailTicks = 0;
        session.gear = 0;
        session.noAttack = 0;
        session.gumMove = null;
        GumForm.setUsed(player, 0);
        if (session.ark != null) session.ark.discard();
        session.ark = null;
        Powers.stopArmor(player);
        Powers.stopSword(player);
        Powers.dismissSoldiers(player);
        Powers.endSoul(player);
        Powers.setSkeleton(player, false);
        player.setData(OnePieceMod.REVIVE_AT, 0L);
        player.removeAllEffects();
        Powers.stopWing(player);
        TitanForm.end(player);
    }

    private static Mob mob(EntityType<? extends Mob> type, double x, double z) {
        Mob mob = type.spawn(level, BlockPos.containing(x, 200, z), MobSpawnType.COMMAND);
        mob.setNoAi(true);
        mob.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        for (EquipmentSlot slot : EquipmentSlot.values()) if (slot.isArmor()) mob.setItemSlot(slot, ItemStack.EMPTY);
        mob.setBaby(false);
        return mob;
    }

    private static boolean hurt(LivingEntity e) { return e.getHealth() < e.getMaxHealth(); }

    /** Pour un essai rapide : les seules techniques de ces fruits (aucun : tout), avec leurs "Suite". */
    /** Seulement les essais du monde (world/WorldTest). */
    private static final boolean WORLD = true;
    /** Seulement les essais du voilier (ship/ShipTest). */
    private static final boolean SHIP = false;
    private static final java.util.Set<Fruit> ONLY = java.util.Set.of();
    private static boolean kept;

    private static void step(String name, int wait, Runnable setup, BooleanSupplier check) { if (SHIP ? name.contains("oilier") : WORLD ? name.matches("Monde.*(ville|existe|2.3|iles a).*|Petit peuple.*") : ONLY.isEmpty() || kept && name.startsWith("Suite")) STEPS.add(new Step(name, wait, setup, check)); }

    private static void with(Fruit fruit, String name, int delay, Runnable setup, BooleanSupplier check) {
        kept = !WORLD && !SHIP && (ONLY.isEmpty() || ONLY.contains(fruit));
        if (kept) STEPS.add(new Step(name, delay, () -> {
            Powers.setFruit(player, fruit);
            setup.run();
        }, check));
    }

    private static final int[] SEA_SPOT = new int[2];
    private static final java.util.List<SeaMonster> SEA_MONSTERS = new java.util.ArrayList<>();
    private static final java.util.List<net.minecraft.world.phys.Vec3> SEA_START = new java.util.ArrayList<>();

    /** Les sept monstres marins nagent dans l'eau profonde, sans en sortir. */
    private static void seaMonsters() {
        step("Monstres marins : ils nagent dans l'eau profonde", 160, () -> {
            var grand = level.getServer().getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int[] deep = net.lecailloue.onepiece.world.Terrain.findZone(net.lecailloue.onepiece.world.Terrain.Sea.DEEP, 0, -3250);
            SEA_SPOT[0] = deep[0];
            SEA_SPOT[1] = deep[1];
            for (int cx = -3; cx <= 3; cx++) {
                for (int cz = -3; cz <= 3; cz++) {
                    grand.getChunk((deep[0] >> 4) + cx, (deep[1] >> 4) + cz);
                    grand.setChunkForced((deep[0] >> 4) + cx, (deep[1] >> 4) + cz, true);
                }
            }
            double y = net.lecailloue.onepiece.world.Terrain.height(deep[0], deep[1]) + 28;
            int i = 0;
            for (SeaMonster.Kind kind : SeaMonster.Kind.values()) {
                var monster = net.lecailloue.onepiece.world.SeaMonsters.spawn(grand, kind, deep[0] + i * 4 - 12 + 0.5, y, deep[1] + 0.5, i * 50);
                SEA_MONSTERS.add(monster);
                SEA_START.add(monster.position());
                i++;
            }
        }, () -> {
            boolean ok = SEA_MONSTERS.size() == SeaMonster.Kind.values().length;
            for (int i = 0; i < SEA_MONSTERS.size(); i++) {
                var monster = SEA_MONSTERS.get(i);
                double moved = monster.position().distanceTo(SEA_START.get(i));
                OnePieceMod.LOGGER.info("[SELFTEST] monstre {} : vivant={} eau={} deplacement={} y={}", monster.kind().id, monster.isAlive(),
                        monster.isInWaterOrBubble(), moved, monster.getY());
                ok &= monster.isAlive() && monster.isInWaterOrBubble() && moved > 4;
            }
            var grand = level.getServer().getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            double spot = net.lecailloue.onepiece.world.SeaMonsters.spot(grand, SEA_SPOT[0], SEA_SPOT[1]);
            OnePieceMod.LOGGER.info("[SELFTEST] apparition naturelle possible : {}", spot);
            for (var monster : SEA_MONSTERS) monster.discard();
            return ok && !Double.isNaN(spot);
        });
    }

    private static final java.util.List<SeaFish> FISH = new java.util.ArrayList<>();

    /** Les onze animaux de mer nagent en vie dans l'eau, et leurs butins et leurs oeufs existent. */
    private static SeaFish landCrab;
    private static double landCrabY;

    private static SeaFish poolCrab;
    private static double poolCrabX, poolCrabZ;

    private static void seaFish() {
        step("Crabes : marchent sous l'eau, sur le fond", 260, () -> {
            var grand = level.getServer().getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int bx = SEA_SPOT[0], bz = SEA_SPOT[1] + 20, by = 200;
            for (int cx = -1; cx <= 1; cx++) for (int cz = -1; cz <= 1; cz++) grand.getChunk((bx >> 4) + cx, (bz >> 4) + cz);
            for (int dx = -9; dx <= 9; dx++) for (int dz = -9; dz <= 9; dz++) {
                boolean wall = Math.abs(dx) == 9 || Math.abs(dz) == 9;
                grand.setBlockAndUpdate(new net.minecraft.core.BlockPos(bx + dx, by, bz + dz), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState());
                for (int dy = 1; dy <= 4; dy++) {
                    grand.setBlockAndUpdate(new net.minecraft.core.BlockPos(bx + dx, by + dy, bz + dz),
                            wall ? net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()
                                    : dy <= 3 ? net.minecraft.world.level.block.Blocks.WATER.defaultBlockState() : net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
                }
            }
            poolCrab = OnePieceMod.FISH.get(SeaFish.Kind.CRAB_SPIDER).get().create(grand);
            poolCrab.moveTo(bx + 0.5, by + 1, bz + 0.5, 0, 0);
            poolCrab.setPersistenceRequired();
            grand.addFreshEntity(poolCrab);
            poolCrabX = poolCrab.getX();
            poolCrabZ = poolCrab.getZ();
            poolCrab.crabGoTo(bx + 6.5, by + 1, bz + 0.5);
        }, () -> {
            double moved = Math.hypot(poolCrab.getX() - poolCrabX, poolCrab.getZ() - poolCrabZ);
            OnePieceMod.LOGGER.info("[SELFTEST] crabe sous l'eau : vivant={} dans l'eau={} deplace={} y={} air={}", poolCrab.isAlive(), poolCrab.isInWater(), moved, poolCrab.getY(), poolCrab.getAirSupply());
            boolean ok = poolCrab.isAlive() && poolCrab.isInWater() && moved > 1.5 && poolCrab.getY() < 202.2;
            poolCrab.discard();
            return ok;
        });
        step("Crabes : marchent sur le sable sans se noyer ni se debattre", 200, () -> {
            var grand = level.getServer().getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int bx = SEA_SPOT[0], bz = SEA_SPOT[1] + 20, by = 150;
            for (int cx = -1; cx <= 1; cx++) for (int cz = -1; cz <= 1; cz++) {
                grand.getChunk((bx >> 4) + cx, (bz >> 4) + cz);
                grand.setChunkForced((bx >> 4) + cx, (bz >> 4) + cz, true);
            }
            for (int dx = -8; dx <= 8; dx++) for (int dz = -8; dz <= 8; dz++) {
                { grand.setBlockAndUpdate(new net.minecraft.core.BlockPos(bx + dx, by - 1, bz + dz), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()); grand.setBlockAndUpdate(new net.minecraft.core.BlockPos(bx + dx, by, bz + dz), net.minecraft.world.level.block.Blocks.SAND.defaultBlockState()); }
                for (int dy = 1; dy <= 3; dy++) grand.setBlockAndUpdate(new net.minecraft.core.BlockPos(bx + dx, by + dy, bz + dz), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
            }
            landCrab = OnePieceMod.FISH.get(SeaFish.Kind.CRAB_RED).get().create(grand);
            landCrab.moveTo(bx + 0.5, by + 1, bz + 0.5, 0, 0);
            landCrab.setPersistenceRequired();
            grand.addFreshEntity(landCrab);
            landCrabY = by + 1;
            landCrab.setAirSupply(20);
        }, () -> {
            OnePieceMod.LOGGER.info("[SELFTEST] crabe a sec : vivant={} air={} y={} (sol {}) pv={}", landCrab.isAlive(), landCrab.getAirSupply(), landCrab.getY(), landCrabY, landCrab.getHealth());
            boolean ok = landCrab.isAlive() && landCrab.getAirSupply() >= 200 && Math.abs(landCrab.getY() - landCrabY) < 0.6
                    && landCrab.getHealth() >= landCrab.getMaxHealth();
            landCrab.discard();
            return ok;
        });
        step("Poissons : onze especes nagent dans l'eau", 100, () -> {
            var grand = level.getServer().getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            double y = net.lecailloue.onepiece.world.Terrain.SEA - 14;
            int i = 0;
            for (SeaFish.Kind kind : SeaFish.Kind.values()) {
                SeaFish fish = OnePieceMod.FISH.get(kind).get().create(grand);
                fish.moveTo(SEA_SPOT[0] + (i - 5) * 3 + 0.5, y, SEA_SPOT[1] + 20.5, i * 30, 0);
                fish.setPersistenceRequired();
                grand.addFreshEntity(fish);
                FISH.add(fish);
                i++;
            }
        }, () -> {
            boolean ok = FISH.size() == SeaFish.Kind.values().length;
            for (SeaFish fish : FISH) {
                boolean egg = OnePieceMod.FISH_EGGS.get(fish.kind()).get() != null;
                var loot = level.getServer().reloadableRegistries().getLootTable(net.minecraft.resources.ResourceKey.create(
                        net.minecraft.core.registries.Registries.LOOT_TABLE, OnePieceMod.id("entities/" + fish.kind().id)));
                OnePieceMod.LOGGER.info("[SELFTEST] poisson {} : vivant={} eau={} oeuf={} butin={}", fish.kind().id, fish.isAlive(), fish.isInWaterOrBubble(), egg,
                        loot != net.minecraft.world.level.storage.loot.LootTable.EMPTY);
                ok &= fish.isAlive() && fish.isInWaterOrBubble() && egg && loot != net.minecraft.world.level.storage.loot.LootTable.EMPTY;
            }
            for (SeaFish fish : FISH) fish.discard();
            return ok;
        });
    }

    private static void robinAndKidd() {
        with(Fruit.HANA, "Sans cible : refuse", 2, () -> {}, () -> !Moves.use(player, Move.DOS));
        with(Fruit.HANA, "Dos Fleur", 20, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.DOS); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.HANA, "Seis Fleur Clutch", 45, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.CLUTCH); }, () -> a.getHealth() <= 8);
        with(Fruit.HANA, "Cien Fleur Slap", 45, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.SLAP); }, () -> a.getHealth() <= 12);
        with(Fruit.HANA, "Cien Fleur", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, 4.5);
            b = mob(EntityType.HUSK, 0.5, -3.5);
            cast(Move.CIEN);
        }, () -> hurt(a) && hurt(b));
        with(Fruit.HANA, "Gigantesco Mano", 40, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.GIGANTE); }, () -> !a.isAlive() || hurt(a));
        with(Fruit.HANA, "Ailes", 2, () -> cast(Move.WING), () -> Powers.session(player).wingTicks > 0);
        with(Fruit.HANA, "Ailes : vol d'elytres en retombant", 2, () -> cast(Move.WING), () -> {
            player.moveTo(0.5, 230, 0.5, 0, 0);
            player.setOnGround(false);
            player.fallDistance = 3;
            Powers.glide(player);
            boolean flies = player.isFallFlying();
            player.setOnGround(true);
            Powers.glide(player);
            Powers.stopWing(player);
            player.moveTo(0.5, 200, 0.5, 0, 0);
            return flies && !player.isFallFlying();
        });
        with(Fruit.HANA, "Ojos Fleur", 3, () -> { a = mob(EntityType.HUSK, 0.5, 20.5); cast(Move.OJOS); },
                () -> a.hasEffect(net.minecraft.world.effect.MobEffects.GLOWING));
        with(Fruit.JIKI, "Repel", 10, () -> { a = mob(EntityType.HUSK, 0.5, 3.5); cast(Move.REPEL); }, () -> hurt(a));
        with(Fruit.JIKI, "Attract arrache l'arme", 10, () -> {
            a = mob(EntityType.HUSK, 0.5, 8.5);
            a.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
            cast(Move.ATTRACT);
        }, () -> a.getMainHandItem().isEmpty());
        with(Fruit.JIKI, "Punk Pistols", 45, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); cast(Move.PISTOLS); }, () -> a.getHealth() <= 12);
        with(Fruit.JIKI, "Punk Gibson", 30, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.GIBSON); }, () -> hurt(a));
        with(Fruit.JIKI, "Punk Corna Dio", 35, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.CORNA); }, () -> hurt(a));
        with(Fruit.JIKI, "Punk Corna Dio se disloque, plus rien ne traine", 70, () -> cast(Move.CORNA),
                () -> player.serverLevel().getEntitiesOfClass(JikiEntity.class, player.getBoundingBox().inflate(48)).isEmpty());
        with(Fruit.JIKI, "Titan : armure, taille, et la meme touche pour en sortir", 2, () -> cast(Move.ROTTEN), () -> {
            boolean on = TitanForm.is(player) && player.getScale() == 3 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR) >= 14;
            return on && Moves.use(player, Move.ROTTEN) && !TitanForm.is(player) && player.getScale() == 1 && Powers.session(player).form == 0;
        });
        with(Fruit.JIKI, "Titan : sans lui, pas de frappe ni d'onde", 2, () -> { }, () -> !Moves.use(player, Move.TITANSTRIKE) && !Moves.use(player, Move.TITANWAVE));
        with(Fruit.JIKI, "Titan : la frappe ecrase devant, pas derriere", 30, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4.5);
            b = mob(EntityType.HUSK, 0.5, -4.5);
            cast(Move.ROTTEN);
            Powers.session(player).titanTicks = 400;
            cast(Move.TITANSTRIKE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 17 && !hurt(b));
        with(Fruit.JIKI, "Titan : un coup de la main, et c'est son poing qui frappe devant lui", 2, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 5.5);
            b = mob(EntityType.HUSK, 0.5, -4.5);
            cast(Move.ROTTEN);
            Powers.session(player).titanTicks = 400;
            TitanForm.punch(player, false);
            for (int i = 0; i < 3; i++) TitanForm.tick(player, Powers.session(player));
            chargedArms = !hurt(a);
            for (int i = 0; i < 2; i++) TitanForm.tick(player, Powers.session(player));
        }, () -> chargedArms && a.getHealth() <= a.getMaxHealth() - 8 && !hurt(b));
        with(Fruit.JIKI, "Titan : le coup vise passe par le poing, une fois tous les dix ticks", 2, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            cast(Move.ROTTEN);
            Powers.Session s = Powers.session(player);
            s.titanTicks = 400;
            net.neoforged.neoforge.event.entity.player.AttackEntityEvent aimed = new net.neoforged.neoforge.event.entity.player.AttackEntityEvent(player, a);
            TitanForm.attack(aimed);
            chargedArms = aimed.isCanceled();
            // clics tres rapides : deux coups seulement en quinze ticks
            for (int i = 0; i < 15; i++) {
                if (i % 3 == 0) TitanForm.punch(player, i % 2 == 0);
                TitanForm.tick(player, s);
                if (i == 7) chargedArms &= a.getHealth() < a.getMaxHealth() && a.getHealth() > a.getMaxHealth() - 20;
            }
        }, () -> chargedArms && a.getHealth() > a.getMaxHealth() - 40);
        with(Fruit.JIKI, "Titan : trois ondes autour de lui, puis plus de Titan", 60, () -> {
            a = mob(EntityType.IRON_GOLEM, -3.5, 3.5);
            b = mob(EntityType.IRON_GOLEM, 9.5, 0.5);
            cast(Move.ROTTEN);
            Powers.session(player).titanTicks = 400;
            cast(Move.TITANWAVE);
        }, () -> {
            boolean three = a.getHealth() <= a.getMaxHealth() - 17 && !hurt(b) && Powers.session(player).form == TitanForm.TITAN;
            Powers.setFruit(player, Fruit.BARA);
            return three && player.getScale() == 1 && Powers.session(player).titanTicks == 0;
        });
        with(Fruit.JIKI, "Canon magnetique", 75, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); cast(Move.DAMNED); }, () -> !a.isAlive());
        with(Fruit.JIKI, "Armes en metal freinees", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 1.5);
            a.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
        }, () -> Math.abs(Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) - 7) < 0.01);
        step("Recettes Robin et Kidd", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("hana_hana_fruit")).isPresent()
                && level.getRecipeManager().byKey(OnePieceMod.id("jiki_jiki_fruit")).isPresent());
    }

    private static net.minecraft.world.entity.projectile.Arrow arrow;

    private static DamageSource sword() {
        a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(Items.IRON_SWORD));
        return level.damageSources().mobAttack(a);
    }

    /** Le sol (y = 199) a-t-il disparu a cet endroit ? */
    private static boolean hole(int x, int z) { return level.getBlockState(new BlockPos(x, 199, z)).isAir(); }

    private static int holes() {
        int count = 0;
        for (int x = -16; x <= 15; x++) for (int z = -16; z <= 15; z++) if (hole(x, z)) count++;
        return count;
    }

    /** Pose un bloc dans la ligne de mire, a trois blocs. */
    private static final BlockPos SIGHT = new BlockPos(0, 201, 3);

    private static void give(Block block, Move move) {
        level.setBlockAndUpdate(SIGHT, block.defaultBlockState());
        cast(move);
    }

    private static java.util.List<SoruEntity> homies() {
        Powers.session(player).homies.removeIf(net.minecraft.world.entity.Entity::isRemoved);
        return Powers.session(player).homies;
    }

    private static void bigMom() {
        with(Fruit.SORU, "Aucun bloc vise : refuse", 2, () -> {}, () -> !Moves.use(player, Move.PROMETHEUS));
        with(Fruit.SORU, "Promethee dans la pierre", 60, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); give(Blocks.STONE, Move.PROMETHEUS); },
                () -> hurt(a) && level.getBlockState(SIGHT).isAir() && homies().size() == 1 && homies().get(0).trait() == BlockTrait.STONE);
        step("Suite : rappeler rend le bloc", 3, () -> cast(Move.RECALL),
                () -> homies().isEmpty() && level.getBlockState(SIGHT).is(Blocks.STONE));
        with(Fruit.SORU, "Zeus dans le bois : foudre et racines", 90, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); give(Blocks.OAK_LOG, Move.ZEUS); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.SORU, "Napoleon dans la glace : lame et gel", 40, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); give(Blocks.PACKED_ICE, Move.NAPOLEON); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.SORU, "Gardien dans la terre : soigne", 60, () -> { player.setHealth(10); give(Blocks.DIRT, Move.GUARDIAN); },
                () -> player.getHealth() >= 12);
        with(Fruit.SORU, "Les animaux sont epargnes", 50, () -> { a = mob(EntityType.COW, 0.5, 8.5); give(Blocks.STONE, Move.PROMETHEUS); },
                () -> !hurt(a));
        with(Fruit.SORU, "Deux ames au maximum", 5, () -> {
            give(Blocks.STONE, Move.PROMETHEUS);
            give(Blocks.SAND, Move.ZEUS);
            give(Blocks.TNT, Move.NAPOLEON);
        }, () -> homies().size() == 2 && homies().get(0).soul() == SoruEntity.Soul.ZEUS && homies().get(1).trait() == BlockTrait.TNT);
        with(Fruit.SORU, "Coffre : son double prend vie", 5, () -> give(Blocks.CHEST, Move.PROMETHEUS),
                () -> level.getBlockState(SIGHT).is(Blocks.CHEST) && homies().size() == 1);
        with(Fruit.SORU, "Bloc rendu en changeant de fruit", 5, () -> {
            give(Blocks.GOLD_BLOCK, Move.GUARDIAN);
            Powers.setFruit(player, Fruit.BARA);
        }, () -> level.getBlockState(SIGHT).is(Blocks.GOLD_BLOCK));
        step("Traits des blocs", 2, () -> {}, () -> BlockTrait.of(Blocks.OAK_PLANKS.defaultBlockState()) == BlockTrait.WOOD
                && BlockTrait.of(Blocks.IRON_BLOCK.defaultBlockState()) == BlockTrait.METAL
                && BlockTrait.of(Blocks.GLASS.defaultBlockState()) == BlockTrait.GLASS
                && BlockTrait.of(Blocks.NETHERRACK.defaultBlockState()) == BlockTrait.FIRE
                && BlockTrait.of(Blocks.GRASS_BLOCK.defaultBlockState()) == BlockTrait.PLANT
                && BlockTrait.of(Blocks.SNOW_BLOCK.defaultBlockState()) == BlockTrait.ICE
                && BlockTrait.of(Blocks.WHITE_WOOL.defaultBlockState()) == BlockTrait.OTHER);
        step("Recette Soru", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("soru_soru_fruit")).isPresent());
    }

    private static void fujitora() {
        with(Fruit.ZUSHI, "Jigoku Tabi", 70, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.JIGOKU); },
                () -> a.getHealth() <= a.getMaxHealth() - 10);
        with(Fruit.ZUSHI, "Moko", 20, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.MOKO); }, () -> hurt(a));
        with(Fruit.ZUSHI, "Soulevement : l'ennemi monte", 18, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.LIFT); },
                () -> a.getY() > 202);
        with(Fruit.ZUSHI, "Soulevement : il est ecrase", 45, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.LIFT); },
                () -> hurt(a) && a.getY() < 200.5);
        with(Fruit.ZUSHI, "Meteore : degats et cratere", 45, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.METEOR); },
                () -> a.getHealth() <= 6 && hole(0, 10));
        with(Fruit.ZUSHI, "Cratere : le coffre reste", 45, () -> {
            level.setBlockAndUpdate(new BlockPos(2, 200, 10), Blocks.CHEST.defaultBlockState());
            a = mob(EntityType.HUSK, 0.5, 10.5);
            cast(Move.METEOR);
        }, () -> hole(0, 10) && level.getBlockState(new BlockPos(2, 200, 10)).is(Blocks.CHEST));
        with(Fruit.ZUSHI, "Meteorite chargee : avale des blocs", 50, () -> cast(Move.GIANT),
                () -> Powers.session(player).meteor.value() >= 20 && holes() >= 20);
        step("Suite : limite de 64 blocs", 110, () -> {},
                () -> Powers.session(player).meteor.value() == ZushiEntity.MAX_BLOCKS && holes() == ZushiEntity.MAX_BLOCKS);
        step("Suite : lachee, gros cratere", 45, () -> { a = mob(EntityType.HUSK, 0.5, 14.5); Moves.release(player); },
                () -> !a.isAlive() && hole(0, 14) && hole(4, 14) && hole(-4, 14));
        with(Fruit.ZUSHI, "Petite meteorite (appui court)", 45, () -> {
            a = mob(EntityType.HUSK, 0.5, 10.5);
            cast(Move.GIANT);
            Moves.release(player);
        }, () -> hurt(a) && hole(0, 10));
        with(Fruit.ZUSHI, "Rocher volant", 5, () -> cast(Move.ROCK),
                () -> player.getAttributeValue(net.neoforged.neoforge.common.NeoForgeMod.CREATIVE_FLIGHT) > 0);
        with(Fruit.ZUSHI, "Fleche plaquee au sol", 2, () -> arrow = EntityType.ARROW.create(level),
                () -> Powers.adjustDamage(player, level.damageSources().arrow(arrow, null), 10, 0.1F) == 0);
        step("Recette Zushi", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("zushi_zushi_fruit")).isPresent());
    }

    private static void mrOne() {
        with(Fruit.SUPA, "Spar Claw", 10, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.SPAR_CLAW); }, () -> hurt(a));
        with(Fruit.SUPA, "Atomic Spar", 20, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.ATOMIC_SPAR); }, () -> hurt(a));
        with(Fruit.SUPA, "Spiral Hollow (coups repetes)", 40, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.SPIRAL_HOLLOW); },
                () -> a.getHealth() <= a.getMaxHealth() - 8);
        with(Fruit.SUPA, "Atomic Spurt", 18, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.ATOMIC_SPURT); }, () -> hurt(a));
        with(Fruit.SUPA, "Sparkling Daisy", 25, () -> { a = mob(EntityType.HUSK, 0.5, 3.0); cast(Move.DAISY); }, () -> a.getHealth() <= 6);
        with(Fruit.SUPA, "Acier contre les lames", 2, () -> a = mob(EntityType.HUSK, 0.5, 1.5),
                () -> Powers.adjustDamage(player, sword(), 10, 0.9F) == 0);
        with(Fruit.SUPA, "Spider", 2, () -> { a = mob(EntityType.HUSK, 0.5, 1.5); cast(Move.SPIDER); },
                () -> Math.abs(Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) - 1F) < 0.01);
        with(Fruit.SUPA, "Mains tranchantes", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 1.5);
            a.hurt(level.damageSources().playerAttack(player), 1);
        }, () -> a.getHealth() <= 15);
        with(Fruit.BARA, "Baggy insensible aux lames de Mr. 1", 2, () -> a = mob(EntityType.HUSK, 0.5, 1.5),
                () -> Powers.adjustDamage(player, level.damageSources().mobProjectile(OnePieceMod.SUPA.get().create(level), a), 10, 0.9F) == 0);
        step("Recette Supa", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("supa_supa_fruit")).isPresent());
    }

    private static void blackbeard() {
        with(Fruit.YAMI, "Kurouzu attire et affaiblit", 40, () -> { a = mob(EntityType.HUSK, 0.5, 11.5); cast(Move.KUROUZU); },
                () -> hurt(a) && a.distanceTo(player) < 4 && a.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS));
        with(Fruit.YAMI, "Black Hole", 110, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.BLACK_HOLE); },
                () -> hurt(a) && Powers.session(player).charge >= 1);
        with(Fruit.YAMI, "Liberation (charge)", 5, () -> {
            a = mob(EntityType.HUSK, 0.5, 5.5);
            Powers.session(player).charge = 10;
            cast(Move.LIBERATION);
        }, () -> a.getHealth() <= 6 && Powers.session(player).charge == 0);
        with(Fruit.YAMI, "Absorption d'une fleche", 15, () -> {
            cast(Move.ABSORB);
            arrow = EntityType.ARROW.create(level);
            arrow.setPos(0.5, 201.5, 7.5);
            arrow.setDeltaMovement(0, 0.05, -0.8);
            level.addFreshEntity(arrow);
        }, () -> arrow.isRemoved() && Powers.session(player).charge == 1);
        with(Fruit.YAMI, "Poing des tenebres", 20, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.DARK_FIST); }, () -> hurt(a));
        with(Fruit.YAMI, "Douleur en plus", 2, () -> a = mob(EntityType.HUSK, 0.5, 1.5),
                () -> Math.abs(Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.0F) - 12.5F) < 0.01);
        with(Fruit.BARA, "Pouvoirs annules par les tenebres", 2, () -> Powers.seal(player, 100),
                () -> Powers.disabled(player) && !Moves.use(player, Move.HO));
        step("Recette Yami", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("yami_yami_fruit")).isPresent());
    }

    private static boolean isAir(int x, int y, int z) { return level.getBlockState(new BlockPos(x, y, z)).isAir(); }

    private static void whitebeard() {
        with(Fruit.GURA, "Kaishin : onde, degats et mur pulverise", 20, () -> {
            for (int x = -1; x <= 1; x++) level.setBlockAndUpdate(new BlockPos(x, 201, 5), Blocks.STONE.defaultBlockState());
            a = mob(EntityType.HUSK, 0.5, 9.5);
            cast(Move.KAISHIN);
        }, () -> hurt(a) && isAir(0, 201, 5));
        with(Fruit.GURA, "Gekishin : crevasses", 50, () -> {
            a = mob(EntityType.HUSK, 0.5, 8.5);
            cast(Move.FISSURE);
        }, () -> hurt(a) && holes() >= 30 && !isAir(0, 199, 0));
        with(Fruit.GURA, "Jishin : tout le monde est secoue", 90, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, -9.5);
            cast(Move.QUAKE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 15 && hurt(b) && !isAir(0, 199, 0));
        with(Fruit.GURA, "Shima Yurashi : l'ile bascule", 75, () -> {
            a = mob(EntityType.HUSK, 8.5, 8.5);
            cast(Move.TILT);
        }, () -> !a.isAlive() || a.getHealth() <= a.getMaxHealth() - 15);
        with(Fruit.GURA, "Kabutsuchi : la bulle eclate, le coffre reste", 45, () -> {
            level.setBlockAndUpdate(new BlockPos(2, 200, 12), Blocks.CHEST.defaultBlockState());
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.BUBBLE);
        }, () -> (!a.isAlive() || a.getHealth() <= 2) && hole(0, 12)
                && level.getBlockState(new BlockPos(2, 200, 12)).is(Blocks.CHEST) && !isAir(0, 199, 0));
        with(Fruit.GURA, "Poing sismique", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 1.5);
            a.hurt(level.damageSources().playerAttack(player), 1);
        }, () -> a.getHealth() <= a.getMaxHealth() - 4);
        step("Recette Gura", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("gura_gura_fruit")).isPresent());
    }

    private static net.minecraft.world.entity.Entity strings() {
        var list = level.getEntitiesOfClass(ItoEntity.class, player.getBoundingBox().inflate(64));
        return list.isEmpty() ? null : list.get(0);
    }

    private static void brook() {
        with(Fruit.YOMI, "Hitodama : les feux follets brulent de froid", 40,
                () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.HITODAMA); },
                () -> hurt(a) && (!a.isAlive() || a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)));
        with(Fruit.YOMI, "Hanauta Sancho : la coupure arrive apres le passage", 24,
                () -> { a = mob(EntityType.HUSK, 0.5, 4.5); cast(Move.SLASH); },
                () -> a.getHealth() <= 8);
        with(Fruit.YOMI, "Berceuse : la cible dort", 30,
                () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.LULLABY); },
                () -> a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)
                        && a.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS));
        with(Fruit.YOMI, "Titan spectral : tout ce qui est autour est frappe", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, 9.5);
            b = mob(EntityType.HUSK, -11.5, -3.5);
            cast(Move.PARADE);
        }, () -> hurt(a) && hurt(b) && a.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS));
        with(Fruit.YOMI, "Sortie de l'ame : le joueur traverse, le corps reste", 5, () -> cast(Move.SOUL),
                () -> player.gameMode.getGameModeForPlayer() == net.minecraft.world.level.GameType.SPECTATOR
                        && Powers.session(player).body != null && Powers.session(player).ghost != null);
        step("Suite : l'ame rentre dans son corps", 5, () -> Moves.use(player, Move.SOUL),
                () -> player.gameMode.getGameModeForPlayer() != net.minecraft.world.level.GameType.SPECTATOR
                        && Powers.session(player).body == null && Powers.session(player).ghost == null);
        with(Fruit.YOMI, "Retour d'entre les morts : une seule fois, puis squelette", 3, () -> player.setHealth(1),
                () -> Powers.revive(player) && player.getHealth() == player.getMaxHealth()
                        && player.getData(OnePieceMod.SKELETON) && !Powers.revive(player));
        with(Fruit.YOMI, "Court sur l'eau", 2, () -> {}, () -> {
            BlockPos under = new BlockPos(0, 199, 0);
            level.setBlockAndUpdate(under, Blocks.WATER.defaultBlockState());
            player.moveTo(0.5, 199.89, 0.5, 0, 0);
            player.getAbilities().flying = false;
            player.setSprinting(true);
            player.setDeltaMovement(0, -0.08, 0.2);
            boolean carried = Powers.runOnWater(player) && player.getDeltaMovement().y == 0;
            player.setSprinting(false);
            level.setBlockAndUpdate(under, Blocks.STONE.defaultBlockState());
            return carried;
        });
        step("Recette Yomi", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("yomi_yomi_fruit")).isPresent());
    }

    private static void logia() {
        with(Fruit.MERA, "Higan : balles de feu", 30, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.HIGAN); },
                () -> !a.isAlive() || a.getHealth() <= 12);
        with(Fruit.MERA, "Hiken : le poing traverse", 20, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, 11.5);
            cast(Move.HIKEN);
        }, () -> hurt(a) && hurt(b));
        with(Fruit.MERA, "Hotarubi : les lucioles eclatent", 40, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.HOTARUBI); },
                () -> !a.isAlive() || a.getHealth() <= 8);
        with(Fruit.MERA, "Hibashira : la colonne brule autour", 15, () -> { a = mob(EntityType.HUSK, 2.5, 0.5); cast(Move.HIBASHIRA); },
                () -> hurt(a));
        with(Fruit.MERA, "Entei : le soleil", 60, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); cast(Move.ENTEI); },
                () -> !a.isAlive() || a.getHealth() <= 4);
        with(Fruit.MERA, "Logia : le feu ne fait rien, les coups passent souvent", 2, () -> {}, () -> {
            var punch = level.damageSources().mobAttack(mob(EntityType.HUSK, 3.5, 3.5));
            return Powers.adjustDamage(player, level.damageSources().lava(), 4, 0.9F) == 0
                    && Powers.adjustDamage(player, punch, 4, 0.1F) == 0 && Powers.adjustDamage(player, punch, 4, 0.9F) == 4;
        });
        with(Fruit.HIE, "Glace : a main nue, un coup part avec une lame de glace ; un objet en main, non", 2, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 2.5);
            b = mob(EntityType.IRON_GOLEM, 3.5, 2.5);
            player.attack(a);
            player.getInventory().setItem(player.getInventory().selected, new ItemStack(Items.STICK));
            player.attack(b);
            player.getInventory().clearContent();
        }, () -> a.getHealth() <= a.getMaxHealth() - 6 && a.hasEffect(SLOW) && a.getTicksFrozen() > 0 && hurt(b) && b.getHealth() > b.getMaxHealth() - 4 && !b.hasEffect(SLOW));
        with(Fruit.HIE, "Partisan : lances de glace", 15, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.PARTISAN); },
                () -> hurt(a));
        with(Fruit.HIE, "Faisan de glace : il frappe et gele", 20, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.PHEASANT); },
                () -> !a.isAlive() || hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.HIE, "Ice Time : la cible est prise dans la glace", 5, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.ICE_TIME); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN) && a.getTicksFrozen() > 0);
        with(Fruit.HIE, "Ice Age : tout gele autour", 20, () -> {
            a = mob(EntityType.HUSK, 0.5, 7.5);
            b = mob(EntityType.HUSK, -6.5, 0.5);
            cast(Move.ICE_AGE);
        }, () -> hurt(a) && hurt(b) && a.getTicksFrozen() > 0);
        with(Fruit.HIE, "Il marche sur l'eau qui gele", 2, () -> {}, () -> {
            var water = new net.minecraft.core.BlockPos(10, 199, 10);
            level.setBlockAndUpdate(water, net.minecraft.world.level.block.Blocks.WATER.defaultBlockState());
            player.moveTo(10.5, 200, 10.5, 0, 0);
            Powers.frostWalk(player);
            boolean iced = level.getBlockState(water).is(net.minecraft.world.level.block.Blocks.FROSTED_ICE);
            player.moveTo(0.5, 200, 0.5, 0, 0);
            level.setBlockAndUpdate(water, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState());
            return iced;
        });
        with(Fruit.MAGU, "Daifunka : le poing de magma explose", 20, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.DAIFUNKA); },
                () -> !a.isAlive() || a.getHealth() <= 4);
        with(Fruit.MAGU, "Meigo : a bout portant", 8, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.MEIGO); },
                () -> !a.isAlive() || a.getHealth() <= 2);
        with(Fruit.MAGU, "Inugami : la gueule poursuit sa proie", 30, () -> { a = mob(EntityType.HUSK, 3.5, 10.5); player.setYRot(-12); cast(Move.INUGAMI); },
                () -> !a.isAlive() || a.getHealth() <= 6);
        with(Fruit.MAGU, "Ryusei : pluie de magma", 80, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); player.setXRot(12); cast(Move.RYUSEI); },
                () -> !a.isAlive() || hurt(a));
        step("Recettes Logia", 2, () -> {}, () -> java.util.List.of("mera_mera_fruit", "hie_hie_fruit", "magu_magu_fruit").stream()
                .allMatch(name -> level.getRecipeManager().byKey(OnePieceMod.id(name)).isPresent()));
    }

    private static void light() {
        ener();
        with(Fruit.GORO, "Logia : la foudre ne fait rien", 2, () -> {},
                () -> Powers.adjustDamage(player, level.damageSources().lightningBolt(), 5, 0.9F) == 0);
        with(Fruit.PIKA, "Laser", 3, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); cast(Move.LASER); }, () -> !a.isAlive() || a.getHealth() <= 8);
        with(Fruit.PIKA, "Yata no Kagami : le miroir", 3, () -> cast(Move.YATA),
                () -> !level.getEntitiesOfClass(PikaEntity.class, player.getBoundingBox().inflate(64)).isEmpty());
        with(Fruit.PIKA, "Coup de pied lumiere", 3, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.LIGHT_KICK); }, () -> hurt(a));
        with(Fruit.PIKA, "Yasakani : la pluie de joyaux", 50, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.YASAKANI); },
                () -> !a.isAlive() || a.getHealth() <= 4);
        with(Fruit.PIKA, "Epee de lumiere : apparait puis disparait", 2, () -> cast(Move.MURAKUMO), () -> {
            var damage = net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE;
            boolean drawn = Powers.session(player).swordTicks > 0 && player.getAttributeValue(damage) >= 13;
            Powers.toggleSword(player);
            return drawn && Powers.session(player).swordTicks == 0 && player.getAttributeValue(damage) < 13;
        });
        step("Recettes Goro et Pika", 2, () -> {}, () -> java.util.List.of("goro_goro_fruit", "pika_pika_fruit").stream()
                .allMatch(name -> level.getRecipeManager().byKey(OnePieceMod.id(name)).isPresent()));
    }

    private static List<GoroEntity> goros(GoroEntity.Kind kind) {
        return level.getEntitiesOfClass(GoroEntity.class, player.getBoundingBox().inflate(80), goro -> goro.kind() == kind);
    }

    private static void ener() {
        with(Fruit.GORO, "Kari : personne, refuse", 2, () -> {}, () -> !Moves.use(player, Move.KARI));
        with(Fruit.GORO, "Kari : le plus proche, meme dans le dos", 3, () -> {
            a = mob(EntityType.HUSK, -4.5, -6.5);
            b = mob(EntityType.HUSK, 10.5, 10.5);
            cast(Move.KARI);
        }, () -> hurt(a) && !hurt(b));
        with(Fruit.GORO, "Raikyu : la rafale de boules", 45, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.RAIKYU); },
                () -> !a.isAlive() || hurt(a));
        with(Fruit.GORO, "Hoden : 5 blocs, pas plus", 6, () -> {
            a = mob(EntityType.HUSK, 0.5, 4.5);
            b = mob(EntityType.HUSK, 0.5, 9.5);
            cast(Move.HODEN);
        }, () -> hurt(a) && !hurt(b));
        with(Fruit.GORO, "Raiun : 4 frappes puis le nuage disparait", GoroEntity.CLOUD_END + 8,
                () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 8.5); cast(Move.RAIUN); },
                () -> a.getHealth() <= a.getMaxHealth() - 25 && goros(GoroEntity.Kind.CLOUD).isEmpty());
        with(Fruit.GORO, "Rairyu : le dragon devore", 40, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); cast(Move.RAIRYU); },
                () -> !a.isAlive());
        with(Fruit.GORO, "Raigo : la sphere tombe", GoroEntity.RAIGO_FALL + 5,
                () -> { a = mob(EntityType.HUSK, 0.5, 14.5); b = mob(EntityType.HUSK, 4.5, 14.5); cast(Move.RAIGO); },
                () -> (!a.isAlive() || a.getHealth() <= 2) && (!b.isAlive() || b.getHealth() <= 2));
        with(Fruit.GORO, "Mamaragan : la zone de 10 sur 10", GoroEntity.STORM_GATHER + 60, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            b = mob(EntityType.IRON_GOLEM, 4.5, 12.5);
            cast(Move.MAMARAGAN);
        }, () -> a.getHealth() <= a.getMaxHealth() - 20 && b.getHealth() <= b.getMaxHealth() - 20);
        with(Fruit.GORO, "Maxim : l'arche de 100 blocs et son pont", 10, () -> cast(Move.MAXIM), () -> {
            var ark = Powers.session(player).ark;
            return ark != null && !ark.isRemoved() && ark.deckSize() > 1800
                    && level.getBlockState(ark.blockPosition().below()).is(OnePieceMod.MAXIM_DECK.get());
        });
        step("Suite : on monte a bord", 3, () -> cast(Move.MAXIM),
                () -> Powers.session(player).ark.onDeck(player));
        step("Suite : et on redescend", 3, () -> cast(Move.MAXIM),
                () -> !Powers.session(player).ark.onDeck(player) && player.getY() < 205);
        step("Suite : une attaque sur l'arche la charge", 5, () -> { player.moveTo(0.5, 200, 0.5, 0, 0); lookAt(Powers.session(player).ark.core()); cast(Move.MAMARAGAN); },
                () -> Powers.session(player).ark.energy() == 40 && goros(GoroEntity.Kind.STORM).isEmpty());
        step("Suite : pleine, elle desintegre dessous", MaximEntity.WARNING + 25, () -> {
            var session = Powers.session(player);
            var ark = session.ark;
            a = mob(EntityType.IRON_GOLEM, ark.getX() + 6, ark.getZ());
            b = mob(EntityType.HUSK, 0.5, 10.5);
            for (int i = 0; i < 2; i++) {
                java.util.Arrays.fill(session.readyAt, 0);
                lookAt(ark.core());
                cast(Move.MAMARAGAN);
            }
        }, () -> !a.isAlive() && b.isAlive() && !hurt(b));
        step("Suite : puis l'arche s'en va avec son pont", MaximEntity.BEAM + MaximEntity.LEAVE, () -> {}, () -> {
            var ark = Powers.session(player).ark;
            return ark.isRemoved() && !level.getBlockState(ark.blockPosition().below()).is(OnePieceMod.MAXIM_DECK.get());
        });
    }

    private static void lookAt(net.minecraft.world.phys.Vec3 point) {
        var to = point.subtract(player.getEyePosition());
        player.setYRot((float) Math.toDegrees(Math.atan2(-to.x, to.z)));
        player.setYHeadRot(player.getYRot());
        player.setXRot((float) Math.toDegrees(Math.atan2(-to.y, to.horizontalDistance())));
    }

    private static void skills() {
        step("Arbre : chaque fruit a toutes ses techniques, sans doublon", 1, () -> {}, () -> {
            for (Fruit fruit : Fruit.values()) {
                if (fruit == Fruit.NONE) continue;
                var order = Skills.order(fruit);
                if (order.size() != Move.of(fruit).size() || !new java.util.HashSet<>(order).containsAll(Move.of(fruit))) return false;
            }
            return true;
        });
        with(Fruit.GORO, "Arbre : au debut, seulement la premiere technique", 2, () -> {
            Skills.set(player, Fruit.GORO, 1);
            player.setExperienceLevels(0);
        }, () -> Skills.has(player, Move.KARI) && !Skills.has(player, Move.RAIKYU) && !Moves.use(player, Move.RAIKYU));
        with(Fruit.GORO, "Arbre : sans niveaux, rien ne se debloque", 2, () -> {
            Skills.set(player, Fruit.GORO, 1);
            player.setExperienceLevels(Skills.cost(1) - 1);
        }, () -> Skills.unlockNext(player) == Skills.Result.NO_XP && Skills.count(player, Fruit.GORO) == 1);
        with(Fruit.GORO, "Arbre : on debloque la suivante, ca coute des niveaux", 2, () -> {
            Skills.set(player, Fruit.GORO, 1);
            player.setExperienceLevels(50);
        }, () -> Skills.unlockNext(player) == Skills.Result.UNLOCKED && Skills.count(player, Fruit.GORO) == 2
                && player.experienceLevel == 50 - Skills.cost(1) && Skills.has(player, Move.RAIKYU) && !Skills.has(player, Move.HODEN));
        with(Fruit.GORO, "Arbre : la technique debloquee se lance, pas celle d'apres", 40, () -> {
            Skills.set(player, Fruit.GORO, 2);
            a = mob(EntityType.HUSK, 0.5, 9.5);
            cast(Move.RAIKYU);
        }, () -> !Moves.use(player, Move.MAMARAGAN) && (hurt(a) || !a.isAlive()));
        with(Fruit.GORO, "Arbre : jusqu'au bout, puis plus rien a debloquer", 2, () -> {
            Skills.set(player, Fruit.GORO, 1);
            player.setExperienceLevels(500);
        }, () -> {
            int size = Skills.order(Fruit.GORO).size();
            for (int i = 1; i < size; i++) if (Skills.unlockNext(player) != Skills.Result.UNLOCKED) return false;
            return Skills.count(player, Fruit.GORO) == size && Skills.unlockNext(player) == Skills.Result.DONE
                    && Skills.has(player, Move.MAXIM);
        });
        with(Fruit.GORO, "Amelioration : sans niveaux, rien ne s'ameliore", 2, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            player.setExperienceLevels(Skills.upCost(0, 0) - 1);
        }, () -> Skills.upgrade(player, Move.KARI, Skills.FORCE) == Skills.Up.NO_XP && Skills.level(player, Move.KARI, Skills.FORCE) == 0);
        with(Fruit.GORO, "Amelioration : un niveau de recharge, ca coute des niveaux", 2, () -> {
            Skills.clearUpgrades(player);
            player.setExperienceLevels(50);
        }, () -> Skills.upgrade(player, Move.RAIKYU, Skills.COOLDOWN) == Skills.Up.UPGRADED
                && Skills.level(player, Move.RAIKYU, Skills.COOLDOWN) == 1 && Skills.level(player, Move.RAIKYU, Skills.FORCE) == 0
                && player.experienceLevel == 50 - Skills.upCost(1, 0)
                && Skills.cooldown(player, Move.RAIKYU) < Move.RAIKYU.cooldown);
        with(Fruit.GORO, "Amelioration : 5 niveaux au plus", 2, () -> {
            Skills.clearUpgrades(player);
            player.setExperienceLevels(900);
        }, () -> {
            for (int i = 0; i < Skills.MAX_UP; i++) if (Skills.upgrade(player, Move.KARI, Skills.FORCE) != Skills.Up.UPGRADED) return false;
            return Skills.upgrade(player, Move.KARI, Skills.FORCE) == Skills.Up.MAX && Skills.level(player, Move.KARI, Skills.FORCE) == 5;
        });
        with(Fruit.GORO, "Amelioration : technique verrouillee, pas d'amelioration", 2, () -> {
            Skills.clearUpgrades(player);
            Skills.set(player, Fruit.GORO, 1);
            player.setExperienceLevels(900);
        }, () -> Skills.upgrade(player, Move.RAIGO, Skills.FORCE) == Skills.Up.LOCKED && Skills.level(player, Move.RAIGO, Skills.FORCE) == 0);
        with(Fruit.GORO, "Amelioration : recharge au maximum = 40 % plus court", 40, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            for (int i = 0; i < Skills.MAX_UP; i++) Skills.setUpgrade(player, Move.RAIKYU, Skills.COOLDOWN, i + 1);
            cast(Move.RAIKYU);
        }, () -> {
            long left = Powers.session(player).readyAt[Move.RAIKYU.ordinal()] - player.serverLevel().getGameTime();
            return Skills.cooldown(player, Move.RAIKYU) == Math.round(Move.RAIKYU.cooldown * 0.6F) && left > 0 && left <= Skills.cooldown(player, Move.RAIKYU);
        });
        with(Fruit.GORO, "Amelioration : la force double les degats de la technique lancee", 40, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            for (int i = 0; i < Skills.MAX_UP; i++) Skills.setUpgrade(player, Move.HODEN, Skills.FORCE, i + 1);
            cast(Move.HODEN);
        }, () -> Math.abs(Skills.force(player) - 2F) < 0.001F);
        with(Fruit.GORO, "Amelioration : les boules en plus ne multiplient pas les degats", 40, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            for (int i = 0; i < Skills.MAX_UP; i++) Skills.setUpgrade(player, Move.RAIKYU, Skills.FORCE, i + 1);
            cast(Move.RAIKYU);
        }, () -> Skills.force(player) == 1F && Skills.boost(Move.RAIKYU) == Skills.Boost.BALLS && Skills.amount(Skills.Boost.BALLS, 5).equals("15"));
        with(Fruit.GORO, "Amelioration : un dragon de plus par niveau", 4, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            Skills.setUpgrade(player, Move.RAIRYU, Skills.FORCE, 2);
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.RAIRYU);
        }, () -> player.level().getEntitiesOfClass(GoroEntity.class, player.getBoundingBox().inflate(40),
                e -> e.kind() == GoroEntity.Kind.DRAGON).size() == 3);
        with(Fruit.GORO, "Amelioration : l'arche n'a pas de branche de recharge", 2, () -> {
            Skills.unlockAll(player);
            Skills.clearUpgrades(player);
            player.setExperienceLevels(900);
        }, () -> Skills.upgrade(player, Move.MAXIM, Skills.COOLDOWN) == Skills.Up.MAX && Skills.level(player, Move.MAXIM, Skills.COOLDOWN) == 0
                && Skills.upgrade(player, Move.MAXIM, Skills.FORCE) == Skills.Up.UPGRADED);
        with(Fruit.PIKA, "Arbre : chaque fruit garde sa progression", 2, () -> {
            Skills.set(player, Fruit.GORO, 3);
            Skills.set(player, Fruit.PIKA, 1);
        }, () -> Skills.count(player, Fruit.GORO) == 3 && Skills.count(player, Fruit.PIKA) == 1);
    }

    /** Poison : la recharge amelioree fait aussi durer plus longtemps. */
    private static void lasting() {
        with(Fruit.DOKU, "Poison : recharge au maximum, tout dure moitie plus longtemps", 3, () -> {
            for (Move move : new Move[]{Move.POISONSKIN, Move.POISONHYDRA, Move.POISONGIANT, Move.POISONPOOL, Move.POISONCLOUD}) Skills.setUpgrade(player, move, Skills.COOLDOWN, 5);
            a = mob(EntityType.HUSK, 0.5, 8.5);
            for (Move move : new Move[]{Move.POISONSKIN, Move.POISONPOOL, Move.POISONCLOUD, Move.POISONHYDRA, Move.POISONGIANT}) cast(move);
        }, () -> {
            var spans = level.getEntitiesOfClass(VenomEntity.class, new AABB(-32, 190, -32, 32, 240, 32)).stream().map(VenomEntity::span).toList();
            return Powers.session(player).venomTicks > 340 && spans.contains(195) && spans.contains(240) && spans.contains(168) && spans.contains(360) && Skills.lasting(player, Move.POISONSHOT) == 1;
        });
        with(Fruit.DOKU, "Poison : sans amelioration, la duree normale", 3, () -> cast(Move.POISONPOOL),
                () -> level.getEntitiesOfClass(VenomEntity.class, new AABB(-32, 190, -32, 32, 240, 32)).stream().anyMatch(e -> e.span() == VenomEntity.POOL_LIFE));
    }

    private static BiscuitGolem golem;

    /** Un golem sans maitre, tourne vers +z, avec cette proie. */
    private static BiscuitGolem golem(LivingEntity prey) {
        golem = OnePieceMod.BISCUIT_GOLEM.get().create(level);
        golem.moveTo(0.5, 200, 0.5, 0, 0);
        golem.yBodyRot = golem.yHeadRot = 0;
        level.addFreshEntity(golem);
        golem.setTarget(prey);
        return golem;
    }

    private static ColosseDieu colosse;

    /** Un colosse sorti d'un oeuf, tourne vers +z, avec cette proie. */
    private static ColosseDieu colosse(LivingEntity prey) {
        colosse = OnePieceMod.COLOSSE.get().create(level);
        colosse.moveTo(0.5, 200, 0.5, 0, 0);
        colosse.yBodyRot = colosse.yHeadRot = 0;
        level.addFreshEntity(colosse);
        colosse.setTarget(prey);
        return colosse;
    }

    private static Geolier geolier;

    /** Un geolier sorti d'un oeuf, tourne vers +z, avec cette proie ; son fer deja rouge ou non. */
    private static Geolier geolier(LivingEntity prey, boolean rouge) {
        geolier = OnePieceMod.GEOLIER.get().create(level);
        geolier.moveTo(0.5, 200, 0.5, 0, 0);
        geolier.yBodyRot = geolier.yHeadRot = 0;
        level.addFreshEntity(geolier);
        if (rouge) geolier.rougit();
        geolier.setTarget(prey);
        return geolier;
    }

    private static ColosseMine mine;
    private static float sansPioche;

    /** Le colosse de la mine, sorti d'un oeuf, tourne vers +z, avec cette proie ; avec sa pioche, ou deja sans. */
    private static ColosseMine mine(LivingEntity prey, boolean ardent) {
        mine = OnePieceMod.COLOSSE_MINE.get().create(level);
        mine.moveTo(0.5, 200, 0.5, 0, 0);
        mine.yBodyRot = mine.yHeadRot = 0;
        level.addFreshEntity(mine);
        if (ardent) mine.embrase();
        mine.setTarget(prey);
        return mine;
    }

    private static RoiDechu roi;

    /** Le roi dechu, sorti d'un oeuf, tourne vers +z, avec cette proie ; sa couronne deja en feu, ou non. */
    private static RoiDechu roi(LivingEntity prey, boolean ardent) {
        roi = OnePieceMod.ROI_DECHU.get().create(level);
        roi.moveTo(0.5, 200, 0.5, 0, 0);
        roi.yBodyRot = roi.yHeadRot = 0;
        level.addFreshEntity(roi);
        if (ardent) roi.embrase();
        roi.setTarget(prey);
        return roi;
    }

    private static VieilArbre arbre;
    private static Sylvestre enfant;

    /** Le vieil arbre, sorti d'un oeuf, tourne vers +z, avec cette proie ; sa rune deja en feu, ou non. */
    private static VieilArbre arbre(LivingEntity prey, boolean furieux) {
        arbre = OnePieceMod.VIEIL_ARBRE.get().create(level);
        arbre.moveTo(0.5, 200, 0.5, 0, 0);
        arbre.yBodyRot = arbre.yHeadRot = 0;
        level.addFreshEntity(arbre);
        if (furieux) arbre.enrage();
        arbre.setTarget(prey);
        return arbre;
    }

    private static long enfants() { return level.getEntitiesOfClass(Sylvestre.class, arbre.getBoundingBox().inflate(40), e -> e.isAlive() && e.pere() == arbre).size(); }

    private static HommePegase pegase;
    private static boolean bond;

    /** Un homme pegase sorti d'un oeuf, dans cette forme, tourne vers +z, avec cette proie. */
    private static HommePegase pegase(LivingEntity prey, int forme) {
        pegase = OnePieceMod.PEGASE.get().create(level);
        pegase.moveTo(0.5, 200, 0.5, 0, 0);
        pegase.yBodyRot = pegase.yHeadRot = 0;
        level.addFreshEntity(pegase);
        pegase.devient(forme, HommePegase.DEBOUT);
        pegase.setTarget(prey);
        return pegase;
    }

    private static Sibylle sibylle;

    /** Une Sibylle sortie d'un oeuf, au ras d'une eau imaginaire, tournee vers +z, avec cette proie. */
    private static Sibylle sibylle(LivingEntity prey) {
        sibylle = OnePieceMod.SIBYLLE.get().create(level);
        sibylle.moveTo(0.5, 200.9, 0.5, 0, 0);
        sibylle.yBodyRot = sibylle.yHeadRot = 0;
        level.addFreshEntity(sibylle);
        sibylle.setTarget(prey);
        return sibylle;
    }

    private static GardienRoi gardien;

    /** Un gardien sorti d'un oeuf, tourne vers +z, avec cette proie. */
    private static GardienRoi gardien(LivingEntity prey) {
        gardien = OnePieceMod.GARDIEN.get().create(level);
        gardien.moveTo(0.5, 200, 0.5, 0, 0);
        gardien.yBodyRot = gardien.yHeadRot = 0;
        level.addFreshEntity(gardien);
        gardien.setTarget(prey);
        return gardien;
    }

    private static void cracker() {
        with(Fruit.BISU, "Soldat biscuit : il va frapper le monstre", 100,
                () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.SOLDIER); },
                () -> hurt(a) && Powers.session(player).soldiers.size() == 1);
        with(Fruit.BISU, "Armee : quatre golems, moins forts que le soldat", 5, () -> { cast(Move.SOLDIER); cast(Move.ARMY); },
                () -> Powers.session(player).soldiers.stream().filter(e -> e.isAlive() && !e.isRemoved() && e.getMaxHealth() == 180 && e.getBbHeight() < 4.1).count() == 4
                        && Powers.session(player).soldiers.stream().filter(e -> e.isAlive() && e.getMaxHealth() == 300).count() == 1);
        with(Fruit.BISU, "Les soldats sont les siens : ses coups ne les touchent pas", 3, () -> cast(Move.SOLDIER), () -> {
            var soldier = Powers.session(player).soldiers.get(0);
            return !Moves.canHit(player, soldier) && !soldier.hurt(level.damageSources().playerAttack(player), 10);
        });
        with(Fruit.BISU, "Armure croustillante : portee, puis remise a neuf sans doublon", 3, () -> {
            cast(Move.ARMOR);
            player.getItemBySlot(EquipmentSlot.CHEST).setDamageValue(100);
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.ARMOR);
        }, () -> BiscuitGear.all().stream().limit(6).allMatch(e -> player.getInventory().countItem(e.get()) == 1) && player.getItemBySlot(EquipmentSlot.HEAD).is(BiscuitGear.HELMET.get())
                && player.getItemBySlot(EquipmentSlot.CHEST).is(BiscuitGear.CHEST.get()) && player.getItemBySlot(EquipmentSlot.CHEST).getDamageValue() == 0 && player.getOffhandItem().is(BiscuitGear.SHIELD.get()) && player.getMainHandItem().is(BiscuitGear.SWORD.get()));
        with(Fruit.BISU, "Golem croustillant : invoque, il se bat pour son maitre", 130, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 11.5);
            player.setLastHurtMob(a);
            cast(Move.SOLDIER);
        }, () -> a.getHealth() <= a.getMaxHealth() - 10 && Powers.session(player).soldiers.get(0).isAlive());
        step("Suite : le fruit perdu, le golem retombe en miettes", 2, () -> {
            golem = Powers.session(player).soldiers.get(0);
            Powers.setFruit(player, Fruit.BARA);
        }, () -> golem.isRemoved());
        step("Golem : la frappe multiple touche plusieurs fois", 60, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4.5);
            golem(a).start(BiscuitGolem.STRIKE);
        }, () -> golem.getMaxHealth() == 300 && a.getHealth() <= a.getMaxHealth() - 25);
        step("Golem : la parade arrete les coups de face", 6, () -> {
            golem(null).start(BiscuitGolem.PARRY);
            a = mob(EntityType.HUSK, 0.5, 4.5);
            golem.hurt(level.damageSources().mobAttack(a), 40);
        }, () -> golem.getHealth() > 290);
        step("Golem : la charge renverse", 40, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            golem(a).start(BiscuitGolem.CHARGE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 9);
        step("Golem : vaincu, il laisse ses fragments et sa lame", 25, () -> golem(null).hurt(level.damageSources().playerAttack(player), 9000),
                () -> golem.isRemoved() && drops(BiscuitGear.FRAGMENT.get()) >= 12 && drops(BiscuitGear.GOLEM_BLADE.get()) == 1);
        step("Gardien : deux coups de sabre et un grand fauchage", 60, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4.5);
            gardien(a).lance(GardienRoi.ESTOC);
        }, () -> gardien.getMaxHealth() == 360 && a.getHealth() <= a.getMaxHealth() - 24);
        step("Gardien : l'onde du fracas soulage du sol", 40, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            gardien(a).lance(GardienRoi.FRACAS);
        }, () -> a.getHealth() <= a.getMaxHealth() - 6);
        step("Gardien : la charge, lame en avant", 40, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 10.5);
            gardien(a).lance(GardienRoi.CHARGE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 10);
        step("Gardien : de lui-meme il va chercher sa proie et la frappe", 170, () -> gardien(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5)), () -> a.getHealth() <= a.getMaxHealth() - 20 && gardien.isAlive());
        step("Gardien : endormi, un coup le reveille sans le blesser", 3, () -> {
            gardien(null).poste(new net.minecraft.world.phys.Vec3(0.5, 200, 0.5), 0);
            gardien.hurt(level.damageSources().playerAttack(player), 50);
        }, () -> gardien.getHealth() == 360 && gardien.geste() == GardienRoi.REVEIL);
        step("Gardien : vaincu, il laisse son sabre et des Berrys", 60, () -> gardien(null).hurt(level.damageSources().playerAttack(player), 9000),
                () -> gardien.isRemoved() && drops(OnePieceMod.TRIDENT_GARDIEN.get()) == 1 && drops(OnePieceMod.BERRYS.get(2).get()) >= 2);
        step("Gardien : son sabre frappe le sol et repousse", 8, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.TRIDENT_GARDIEN.get()));
            player.setOnGround(true);
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
        }, () -> hurt(a) && player.getCooldowns().isOnCooldown(OnePieceMod.TRIDENT_GARDIEN.get()));
        step("Sibylle : les larmes suivent leur proie", 110, () -> sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 10.5)).lance(Sibylle.LARMES), () -> sibylle.getMaxHealth() == 420 && a.getHealth() <= a.getMaxHealth() - 12);
        step("Sibylle : la vague renverse ceux qui ont les pieds dans l'eau", 50, () -> sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 8.5)).lance(Sibylle.VAGUE), () -> a.getHealth() <= a.getMaxHealth() - 7);
        step("Sibylle : le regard brule, puis la laisse sans force", 92, () -> sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5)).lance(Sibylle.REGARD), () -> a.getHealth() <= a.getMaxHealth() - 9 && sibylle.geste() == Sibylle.LASSE);
        step("Sibylle : les geysers jaillissent sous sa proie", 60, () -> sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5)).lance(Sibylle.GEYSERS), () -> a.getHealth() <= a.getMaxHealth() - 6);
        step("Sibylle : a moitie de sa vie, l'autre oeil s'ouvre et elle plonge", 110, () -> {
            sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 6.5));
            sibylle.setHealth(150);
        }, () -> sibylle.colere() && sibylle.isAlive() && a.getHealth() < a.getMaxHealth());
        step("Sibylle : de l'eau jusqu'au plafond de sa salle, elle reste au-dessus du sol", 200, () -> sibylle(a = mob(EntityType.IRON_GOLEM, 0.5, 6.5)), () -> sibylle.isAlive() && sibylle.getY() > 192 && sibylle.getY() < 203);
        step("Sibylle : vaincue, elle laisse son orbe et des Berrys", 84, () -> sibylle(null).hurt(level.damageSources().playerAttack(player), 9000),
                () -> sibylle.isRemoved() && drops(OnePieceMod.ORBE_SIBYLLE.get()) == 1 && drops(OnePieceMod.BERRYS.get(2).get()) >= 3);
        step("Sibylle : son orbe repousse et donne l'eau pour amie", 8, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.ORBE_SIBYLLE.get()));
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
        }, () -> hurt(a) && player.hasEffect(net.minecraft.world.effect.MobEffects.WATER_BREATHING) && player.getCooldowns().isOnCooldown(OnePieceMod.ORBE_SIBYLLE.get()));
        step("Colosse : le poing droit, puis le gauche", 50, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 5.5)).lance(ColosseDieu.POINGS), () -> colosse.getMaxHealth() == 480 && a.getHealth() <= a.getMaxHealth() - 20);
        step("Colosse : la faille court droit devant", 46, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5)).lance(ColosseDieu.FAILLE), () -> a.getHealth() <= a.getMaxHealth() - 8);
        step("Colosse : l'onde fait le tour, puis il est sans force", 70, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5)).lance(ColosseDieu.SEISME), () -> a.getHealth() <= a.getMaxHealth() - 7 && colosse.geste() == ColosseDieu.LASSE);
        step("Colosse : le rocher tombe sur sa proie", 90, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5)).lance(ColosseDieu.ROCHER), () -> a.getHealth() <= a.getMaxHealth() - 6);
        step("Colosse : la charge renverse", 60, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5)).lance(ColosseDieu.CHARGE), () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Colosse : le bond retombe sur sa proie", 60, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5)).lance(ColosseDieu.BOND), () -> a.getHealth() <= a.getMaxHealth() - 14 && colosse.getY() > 198 && colosse.getY() < 203);
        step("Colosse : de lui-meme il va vers sa proie et la frappe", 200, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5)), () -> a.getHealth() <= a.getMaxHealth() - 15 && colosse.isAlive() && colosse.getY() > 198);
        step("Colosse : a moitie de sa vie, il s'emporte", 30, () -> colosse(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5)).setHealth(200), () -> colosse.colere());
        step("Colosse : vaincu, il laisse son poing et des Berrys", 112, () -> colosse(null).hurt(level.damageSources().playerAttack(player), 90000),
                () -> colosse.isRemoved() && drops(OnePieceMod.GANTELET.get()) == 1 && drops(OnePieceMod.BERRYS.get(2).get()) >= 4);
        step("Colosse : son poing fend le sol devant soi", 10, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            player.setYRot(0);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.GANTELET.get()));
            player.setOnGround(true);
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
        }, () -> hurt(a) && player.getCooldowns().isOnCooldown(OnePieceMod.GANTELET.get()));
        step("Geolier : le boulet balaie tout autour", 48, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 4.5), false).lance(Geolier.BALAI), () -> geolier.getMaxHealth() == 600 && a.getHealth() <= a.getMaxHealth() - 9);
        step("Geolier : il abat le boulet, qui reste plante", 40, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 6.5), false).lance(Geolier.MASSUE), () -> a.getHealth() <= a.getMaxHealth() - 12 && geolier.ouvert() && geolier.boulet().y < 201.5);
        step("Geolier : il lance, accroche sa proie et la hale", 42, () -> {
            geolier(a = mob(EntityType.ZOMBIE, 0.5, 11.5), false);
            a.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(200);
            a.setHealth(200);
            ((net.minecraft.world.entity.Mob) a).setNoAi(false);   // pour que la chaine puisse le tirer
            geolier.lance(Geolier.LANCER);
        }, () -> a.getHealth() <= 200 - 8 && a.getZ() < 8);
        step("Geolier : un revers de son gantelet", 14, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 3), false).lance(Geolier.POING), () -> a.getHealth() <= a.getMaxHealth() - 11);
        step("Geolier : le boulet lance revient", 48, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5), false).lance(Geolier.LANCER), () -> a.getHealth() <= a.getMaxHealth() - 8 && geolier.geste() != Geolier.LANCER && geolier.boulet().distanceTo(geolier.position()) < 6);
        step("Geolier : a la moitie de sa vie, le fer rougit", 76, () -> geolier(null, false).setHealth(280), () -> geolier.enBraise() && geolier.isAlive() && geolier.geste() != Geolier.RAGE);
        step("Geolier : le tourbillon, puis la tete lui tourne", 100, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 5.5), true).lance(Geolier.TOURBILLON), () -> a.getHealth() <= a.getMaxHealth() - 16 && geolier.ouvert());
        step("Geolier : la cage se ferme, puis le boulet la brise", 58, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 6.5), true).lance(Geolier.CAGE), () -> a.getHealth() <= a.getMaxHealth() - 12 && geolier.ouvert() && level.getBlockState(net.minecraft.core.BlockPos.containing(0.5, 200, 8)).isAir());
        step("Geolier : de lui-meme il va vers sa proie et la frappe", 200, () -> geolier(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5), false), () -> a.getHealth() <= a.getMaxHealth() - 20 && geolier.isAlive());
        step("Geolier : vaincu, il laisse son boulet et des Berrys", 118, () -> geolier(null, true).hurt(level.damageSources().playerAttack(player), 90000), () -> geolier.isRemoved() && drops(OnePieceMod.BOULET_GEOLIER.get()) == 1 && drops(OnePieceMod.BERRYS.get(2).get()) >= 4);
        step("Colosse : sa pioche fauche devant lui", 34, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 4.9), false).lance(ColosseMine.FAUCHE), () -> mine.getMaxHealth() == 700 && a.getHealth() <= a.getMaxHealth() - 12);
        step("Colosse : il abat sa pioche, qui reste coincee", 46, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 5.5), false).lance(ColosseMine.ABAT), () -> a.getHealth() <= a.getMaxHealth() - 16 && mine.ouvert() && !level.getEntitiesOfClass(EclatMine.class, mine.getBoundingBox().inflate(16)).isEmpty());
        step("Colosse : des filons d'or jaillissent sous sa proie", 52, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5), false).lance(ColosseMine.FILON), () -> a.getHealth() <= a.getMaxHealth() - 9);
        step("Colosse : il arrache un rocher et le lance", 70, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 12.5), false).lance(ColosseMine.ROC), () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Colosse : il pietine", 24, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 3), false).lance(ColosseMine.PIETINE), () -> a.getHealth() <= a.getMaxHealth() - 10);
        step("Colosse : a la moitie de sa vie, sa pioche tombe et son coeur s'embrase", 100, () -> mine(null, false).setHealth(320), () -> mine.enBraise() && mine.aTerre() != null && mine.isAlive() && mine.geste() != ColosseMine.RAGE);
        step("Colosse : les deux poings joints", 42, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 4.6), true).lance(ColosseMine.MARTEAU), () -> a.getHealth() <= a.getMaxHealth() - 18 && mine.ouvert());
        step("Colosse : la droite, puis la gauche", 44, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 4.2), true).lance(ColosseMine.POINGS), () -> a.getHealth() <= a.getMaxHealth() - 26);
        step("Colosse : le rayon de son coeur", 100, () -> mine(a = mob(EntityType.IRON_GOLEM, 2.5, 10.5), true).lance(ColosseMine.COEUR), () -> a.getHealth() <= a.getMaxHealth() - 24 && mine.ouvert());
        step("Colosse : il charge, et se cogne au mur", 62, () -> {
            for (int x = -5; x <= 5; x++) for (int y = 200; y <= 202; y++) level.setBlockAndUpdate(new BlockPos(x, y, 12), Blocks.STONE.defaultBlockState());
            mine(a = mob(EntityType.IRON_GOLEM, 0.5, 7), true).lance(ColosseMine.CHARGE);
        }, () -> {
            for (int x = -5; x <= 5; x++) for (int y = 200; y <= 202; y++) level.setBlockAndUpdate(new BlockPos(x, y, 12), Blocks.AIR.defaultBlockState());
            return mine.geste() == ColosseMine.SONNE && mine.ouvert() && a.getHealth() <= a.getMaxHealth() - 14;
        });
        step("Colosse : une pioche l'entame un peu mieux", 4, () -> {
            mine(null, false);
            ItemStack tenu = player.getMainHandItem();
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
            mine.hurt(level.damageSources().playerAttack(player), 20);
            sansPioche = mine.getMaxHealth() - mine.getHealth();
            mine.setHealth(mine.getMaxHealth());
            mine.invulnerableTime = 0;
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(net.minecraft.world.item.Items.IRON_PICKAXE));
            mine.hurt(level.damageSources().playerAttack(player), 20);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, tenu);
        }, () -> {
            float avec = mine.getMaxHealth() - mine.getHealth();
            return sansPioche > 3 && avec > sansPioche * 1.15F && avec < sansPioche * 1.55F;
        });
        step("Colosse : de lui-meme il va vers sa proie et la frappe", 240, () -> mine(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5), false), () -> a.getHealth() <= a.getMaxHealth() - 20 && mine.isAlive());
        step("Colosse : vaincu, il s'ecroule et laisse sa pioche et son or", 144, () -> mine(null, true).hurt(level.damageSources().playerAttack(player), 90000), () -> mine.isRemoved() && drops(OnePieceMod.PIOCHE_COLOSSE.get()) == 1 && drops(net.minecraft.world.item.Items.RAW_GOLD) >= 16);
        step("Pioche du colosse : trois blocs sur trois", 3, () -> {
            for (int x = -1; x <= 1; x++) for (int y = 200; y <= 202; y++) level.setBlockAndUpdate(new BlockPos(x, y, 3), Blocks.STONE.defaultBlockState());
            ItemStack tenu = player.getMainHandItem();
            player.teleportTo(0.5, 200, 0.5);
            player.setYRot(0);
            player.setXRot(4);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.PIOCHE_COLOSSE.get()));
            player.gameMode.destroyBlock(new BlockPos(0, 201, 3));
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, tenu);
        }, () -> {
            int reste = 0;
            for (int x = -1; x <= 1; x++) for (int y = 200; y <= 202; y++) {
                if (!level.getBlockState(new BlockPos(x, y, 3)).isAir()) reste++;
                level.setBlockAndUpdate(new BlockPos(x, y, 3), Blocks.AIR.defaultBlockState());
            }
            return reste == 0;
        });
        step("Roi dechu : il fauche, et souvent il revient", 32, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 4.4), false).lance(RoiDechu.FAUCHE), () -> roi.getMaxHealth() == 650 && a.getHealth() <= a.getMaxHealth() - 11);
        step("Roi dechu : le revers", 20, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 4.4), false).lance(RoiDechu.REVERS), () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Roi dechu : il fend le sol", 40, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 5), false).lance(RoiDechu.FEND), () -> a.getHealth() <= a.getMaxHealth() - 15 && roi.ouvert());
        step("Roi dechu : il plante son epee, la foudre court dans la pierre", 46, () -> roi(a = mob(EntityType.IRON_GOLEM, 7.9, 1.8), false).lance(RoiDechu.FAILLE), () -> a.getHealth() <= a.getMaxHealth() - 8 && roi.ouvert());
        step("Roi dechu : son estoc traverse", 36, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 8.5), false).lance(RoiDechu.ESTOC), () -> a.getHealth() <= a.getMaxHealth() - 14 && roi.getZ() > 5);
        step("Roi dechu : il pare de face, et riposte", 12, () -> {
            player.teleportTo(0.5, 200, 3.5);
            roi(null, false).lance(RoiDechu.PARADE);
        }, () -> {
            boolean face = !roi.hurt(level.damageSources().playerAttack(player), 20) && roi.geste() == RoiDechu.RIPOSTE;
            roi.lance(RoiDechu.DEBOUT);
            return face && roi.getHealth() == roi.getMaxHealth();
        });
        step("Roi dechu : la foudre tombe ou il montre", 76, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5), true).lance(RoiDechu.FOUDRE), () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Roi dechu : a la moitie de sa vie, sa couronne s'embrase", 104, () -> roi(null, false).setHealth(300), () -> roi.estArdent() && roi.isAlive() && roi.geste() != RoiDechu.COLERE);
        step("Roi dechu : de lui-meme il va vers sa proie et la frappe", 220, () -> roi(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5), false), () -> a.getHealth() <= a.getMaxHealth() - 20 && roi.isAlive());
        step("Roi dechu : vaincu, il laisse son epee", 118, () -> roi(null, true).hurt(level.damageSources().playerAttack(player), 90000), () -> roi.isRemoved() && drops(OnePieceMod.EPEE_ROI.get()) == 1);
        step("Epee du roi : la foudre court droit devant", 20, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            ItemStack tenu = player.getMainHandItem();
            player.teleportTo(0.5, 200, 0.5);
            player.setYRot(0);
            player.setOnGround(true);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.EPEE_ROI.get()));
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, tenu);
        }, () -> a.getHealth() <= a.getMaxHealth() - 9);
        step("Vieil arbre : son baton balaie", 40, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 4.8), false).lance(VieilArbre.BALAI), () -> arbre.getMaxHealth() == 800 && a.getHealth() <= a.getMaxHealth() - 12);
        step("Vieil arbre : ses racines courent droit devant", 56, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 10.5), false).lance(VieilArbre.RACINES), () -> a.getHealth() <= a.getMaxHealth() - 8);
        step("Vieil arbre : sa tempete de feuilles coupe tout autour", 110, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 6.5), false).lance(VieilArbre.TEMPETE), () -> a.getHealth() <= a.getMaxHealth() - 5);
        step("Vieil arbre : il appelle ses enfants, ils sortent de terre", 60, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 8.5), false).lance(VieilArbre.APPEL), () -> enfants() == 3);
        step("Vieil arbre : ses racines sortent tout autour, et le soignent", 90, () -> {
            arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 4.3), true).setHealth(500);
            arbre.lance(VieilArbre.RONCE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 8 && arbre.getHealth() > 540);
        step("Vieil arbre : un grand coup sur sa rune ouverte, et il s'ecroule", 50, () -> arbre(null, true).lance(VieilArbre.RONCE), () -> {
            boolean ouvert = arbre.ouvert() && arbre.hurt(level.damageSources().playerAttack(player), 60);
            return ouvert && arbre.geste() == VieilArbre.SONNE;
        });
        step("Vieil arbre : il ecrase la terre", 34, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 3.9), false).lance(VieilArbre.ECRASE), () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Vieil arbre : a la moitie de sa vie, sa rune s'embrase", 116, () -> arbre(null, false).setHealth(380), () -> arbre.enColere() && arbre.isAlive() && arbre.geste() != VieilArbre.COLERE);
        step("Vieil arbre : de lui-meme il va vers sa proie et la frappe", 260, () -> arbre(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5), false), () -> a.getHealth() <= a.getMaxHealth() - 16 && arbre.isAlive());
        step("Vieil arbre : vaincu, il s'effeuille et laisse son baton, ses enfants retournent a la terre", 150, () -> {
            arbre(null, true).lance(VieilArbre.DEBOUT);
            Sylvestre.nait(level, new net.minecraft.world.phys.Vec3(4.5, 200, 4.5), Sylvestre.REJETON, arbre, null, 0);
            arbre.hurt(level.damageSources().playerAttack(player), 90000);
        }, () -> arbre.isRemoved() && enfants() == 0 && drops(OnePieceMod.BATON_ARBRE.get()) == 1);
        for (int genre = 0; genre < 3; genre++) {
            int g = genre;
            step("Vieil arbre : son enfant numero " + (g + 1) + " se bat", 170, () -> enfant = Sylvestre.nait(level, new net.minecraft.world.phys.Vec3(0.5, 200, 0.5), g, null, a = mob(EntityType.IRON_GOLEM, 0.5, 7.5), 4), () -> enfant.genre() == g && a.getHealth() <= a.getMaxHealth() - 4);
        }
        step("Vieil arbre : ceux de l'arbre sont paisibles, tant qu'on ne les frappe pas", 60, () -> {
            player.teleportTo(0.5, 200, 3.5);
            (enfant = Sylvestre.nait(level, new net.minecraft.world.phys.Vec3(0.5, 200, 0.5), Sylvestre.REJETON, null, null, 0)).paisible(true);
        }, () -> enfant.estPaisible() && enfant.getTarget() == null && enfant.hurt(level.damageSources().playerAttack(player), 2) && !enfant.estPaisible());
        step("Vieil arbre : son baton, dans nos mains, fait courir des racines", 24, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7);
            ItemStack tenu = player.getMainHandItem();
            player.teleportTo(0.5, 200, 0.5);
            player.setYRot(0);
            player.setOnGround(true);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.BATON_ARBRE.get()));
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, tenu);
        }, () -> a.getHealth() <= a.getMaxHealth() - 8);
        step("Petit peuple : les spores engourdissent ce qui est devant", 10, () -> {
            player.teleportTo(0.5, 200, 0.5);
            player.setYRot(0);
            player.setXRot(0);
            a = mob(EntityType.IRON_GOLEM, 0.5, 4);
            ChoseArbre.souffle(level, player);
        }, () -> a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN) && a.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS));
        step("Petit peuple : le sifflet appelle deux petits, qui frappent qui nous frappons", 190, () -> {
            player.teleportTo(0.5, 200, 0.5);
            a = mob(EntityType.IRON_GOLEM, 0.5, 5);
            player.setLastHurtMob(a);
            if (ChoseArbre.siffle(level, player) != 2) throw new IllegalStateException("il n'en vient pas deux");
        }, () -> {
            var eux = level.getEntitiesOfClass(Sylvestre.class, player.getBoundingBox().inflate(20), Sylvestre::estAmi);
            boolean bien = eux.size() == 2 && a.getHealth() <= a.getMaxHealth() - 4 && player.getHealth() == player.getMaxHealth();
            eux.forEach(net.minecraft.world.entity.Entity::discard);
            return bien;
        });
        step("Petit peuple : la seve soigne et chasse les maux", 6, () -> {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 200));
            new ItemStack(OnePieceMod.SEVE_OR.get()).finishUsingItem(level, player);
        }, () -> {
            boolean bien = !player.hasEffect(net.minecraft.world.effect.MobEffects.POISON) && player.hasEffect(net.minecraft.world.effect.MobEffects.ABSORPTION);
            player.removeAllEffects();
            return bien;
        });
        step("Pegase : deux poings, puis un coup de pied", 56, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 3.5), HommePegase.HUMAIN).lance(HommePegase.POINGS), () -> pegase.getMaxHealth() == 540 && a.getHealth() <= a.getMaxHealth() - 22);
        step("Pegase : ses boules de feu vert", 60, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5), HommePegase.HUMAIN).lance(HommePegase.TRAITS), () -> a.getHealth() <= a.getMaxHealth() - 16);
        step("Pegase : sa foulee renverse", 36, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5), HommePegase.HUMAIN).lance(HommePegase.FOULEE), () -> a.getHealth() <= a.getMaxHealth() - 8);
        step("Pegase : un coup d'epee lui renvoie son feu", 24, () -> {
            pegase(null, HommePegase.HUMAIN);
            FeuPegase f = OnePieceMod.FEU_PEGASE.get().create(level);
            f.prepare(pegase, FeuPegase.BOULE, 0, 0);
            f.moveTo(0.5, 201.6, 9.5);
            f.setDeltaMovement(0, 0, -0.1);
            level.addFreshEntity(f);
            player.setYRot(180);
            f.hurt(level.damageSources().playerAttack(player), 5);
            player.setYRot(0);
        }, () -> pegase.getHealth() <= pegase.getMaxHealth() - 8);
        step("Pegase : aux deux tiers de sa vie, l'hybride", 80, () -> pegase(null, HommePegase.HUMAIN).setHealth(330), () -> pegase.forme() == HommePegase.HYBRIDE && pegase.getBbWidth() > 2 && pegase.isAlive());
        step("Pegase : l'hybride se cabre et s'abat", 56, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 4.5), HommePegase.HYBRIDE).lance(HommePegase.RUADE), () -> a.getHealth() <= a.getMaxHealth() - 11);
        step("Pegase : ses plumes tranchent", 60, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 10.5), HommePegase.HYBRIDE).lance(HommePegase.PLUMES), () -> a.getHealth() <= a.getMaxHealth() - 10);
        step("Pegase : la ruee du centaure", 60, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5), HommePegase.HYBRIDE).lance(HommePegase.RUEE), () -> a.getHealth() <= a.getMaxHealth() - 11);
        step("Pegase : au dernier tiers, le pegase", 80, () -> pegase(null, HommePegase.HYBRIDE).setHealth(170), () -> pegase.forme() == HommePegase.COMPLET && pegase.isAlive());
        step("Pegase : il pique sur sa proie", 45, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 11.5), HommePegase.COMPLET).lance(HommePegase.PIQUE), () -> a.getHealth() <= a.getMaxHealth() - 8 && !pegase.enVol() && pegase.getY() > 198 && pegase.getY() < 203);
        step("Pegase : son souffle est plein de plumes", 78, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5), HommePegase.COMPLET).lance(HommePegase.SOUFFLE), () -> a.getHealth() <= a.getMaxHealth() - 10);
        step("Pegase : les colonnes de feu, puis il se repose", 145, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 9.5), HommePegase.COMPLET).lance(HommePegase.PILIERS), () -> a.getHealth() <= a.getMaxHealth() - 20 && !pegase.enVol() && pegase.getY() < 203);
        step("Pegase : de lui-meme il va vers sa proie et la frappe", 200, () -> pegase(a = mob(EntityType.IRON_GOLEM, 0.5, 13.5), HommePegase.HUMAIN), () -> a.getHealth() <= a.getMaxHealth() - 20 && pegase.isAlive() && pegase.getY() > 198);
        step("Pegase : vaincu, il laisse sa plume et des Berrys", 118, () -> pegase(null, HommePegase.COMPLET).hurt(level.damageSources().playerAttack(player), 90000),
                () -> pegase.isRemoved() && drops(OnePieceMod.LAME_PEGASE.get()) == 1 && drops(OnePieceMod.BERRYS.get(2).get()) >= 4);
        step("Pegase : sa lame bondit, puis lance des plumes", 16, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            player.setYRot(0);
            player.setXRot(0);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.LAME_PEGASE.get()));
            player.setOnGround(true);
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
            bond = player.getDeltaMovement().y > 0.9;
            player.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
            player.setOnGround(false);
            player.getMainHandItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
            player.setOnGround(true);
        }, () -> bond && hurt(a) && player.getCooldowns().isOnCooldown(OnePieceMod.LAME_PEGASE.get()));
        step("Recettes de l'armure croustillante", 2, () -> {}, () -> java.util.stream.Stream.of("casque_croustillant", "plastron_croustillant", "jambieres_croustillantes", "bottes_croustillantes", "epee_croustillante", "bouclier_biscuit")
                .allMatch(n -> level.getRecipeManager().byKey(OnePieceMod.id(n)).isPresent()));
        with(Fruit.BISU, "Roll Pretzel", 5, () -> { a = mob(EntityType.HUSK, 0.5, 4.5); cast(Move.PRETZEL); },
                () -> !a.isAlive() || a.getHealth() <= 4);
        with(Fruit.BISU, "Disques de biscuit", 15, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.DISCS); }, () -> hurt(a));
        with(Fruit.BISU, "Biscuits a croquer", 2, () -> cast(Move.SNACK),
                () -> player.getInventory().countItem(Items.COOKIE) == 6);
        step("Recette Bisu", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("bisu_bisu_fruit")).isPresent());
    }

    private static void doflamingo() {
        with(Fruit.ITO, "Tama Ito", 25, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); cast(Move.TAMAITO); }, () -> hurt(a));
        with(Fruit.ITO, "Goshiki Ito", 15, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.GOSHIKI); },
                () -> a.getHealth() <= a.getMaxHealth() - 12);
        with(Fruit.ITO, "Overheat", 20, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.OVERHEAT); },
                () -> !a.isAlive() || a.getHealth() <= 2);
        with(Fruit.ITO, "Parasite : la marionnette frappe son voisin", 40, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            b = mob(EntityType.HUSK, 2.0, 6.5);
            cast(Move.PARASITE);
        }, () -> hurt(b));
        with(Fruit.ITO, "Cage : la cible est prise", 10, () -> {
            a = mob(EntityType.HUSK, 0.5, 8.5);
            cast(Move.BIRDCAGE);
        }, () -> strings() != null);
        step("Suite : on ne sort pas de la cage", 10, () -> a.teleportTo(0.5, 200, 26.5),
                () -> a.position().distanceTo(new net.minecraft.world.phys.Vec3(0.5, 200, 0.5)) < ItoEntity.CAGE_START && hurt(a));
        step("Suite : relancer la cage la retire", 5, () -> cast(Move.BIRDCAGE), () -> strings() == null);
        with(Fruit.ITO, "Recoudre : la vie revient, le poison part", 75, () -> {
            player.setHealth(4);
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 200, 0));
            cast(Move.SEW);
        }, () -> player.getHealth() >= 18 && !player.hasEffect(net.minecraft.world.effect.MobEffects.POISON));
        with(Fruit.ITO, "Fil volant : accroche", 5, () -> cast(Move.SWING), () -> strings() != null
                && player.getAttributeValue(net.neoforged.neoforge.common.NeoForgeMod.CREATIVE_FLIGHT) > 0);
        step("Suite : fil lache", 5, () -> Moves.release(player), () -> strings() == null);
        step("Recette Ito", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("ito_ito_fruit")).isPresent());
    }

    private static void mochi(String name, int delay, Move move, Runnable targets, BooleanSupplier check) {
        step(name, delay, () -> {
            Powers.setFruit(player, Fruit.MOCHI);
            targets.run();
            cast(move);
        }, check);
    }

    /** Un sol de neige autour du joueur. */
    private static void snowFloor() {
        for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) level.setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.SNOW_BLOCK.defaultBlockState());
    }

    /** Monet : la neige. */
    private static void snow() {
        with(Fruit.YUKI, "Rafale de neige : ralentit", 16, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.SNOWBALLS); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.YUKI, "Seisme de neige : projette", 24, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.SNOWQUAKE); }, () -> hurt(a));
        with(Fruit.YUKI, "Fonte de neige : invisible et intouchable", 4, () -> {
            snowFloor();
            cast(Move.SNOWSTEP);
        }, () -> Powers.session(player).snowMeld && player.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY)
                && Powers.adjustDamage(player, level.damageSources().generic(), 5F, 0.99F) == 0);
        with(Fruit.YUKI, "Fonte de neige : hors de la neige, il reprend forme", 4, () -> {
            snowFloor();
            cast(Move.SNOWSTEP);
            player.moveTo(8.5, 200, 0.5, 0, 0);
            YukiEntity.playerTick(player, Powers.session(player), false);
        }, () -> !Powers.session(player).snowMeld && !player.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY));
        with(Fruit.YUKI, "Sans neige, pas de fonte", 2, () -> {}, () -> !Moves.use(player, Move.SNOWSTEP) && !Powers.session(player).snowMeld);
        with(Fruit.YUKI, "Soldats de neige : sortent de la neige", 6, () -> {
            snowFloor();
            cast(Move.SNOWMEN);
        }, () -> Powers.session(player).snowmen.size() == 1);
        with(Fruit.YUKI, "Soldats de neige : trois au plus", 6, () -> {
            snowFloor();
            SnowSoldier.summon(player, true);
        }, () -> Powers.session(player).snowmen.size() == 3 && !SnowSoldier.summon(player, true));
        with(Fruit.YUKI, "Equipement de neige : donne au soldat vise", 6, () -> {
            snowFloor();
            SnowSoldier.summon(player, false);
            cast(Move.SNOWGEAR);
        }, () -> Powers.session(player).snowmen.size() == 1 && Powers.session(player).snowmen.get(0).gear() == 7
                && Powers.session(player).gearMask == 0);
        with(Fruit.YUKI, "Equipement de neige : porte par elle", 4, () -> {
            snowFloor();
            cast(Move.SNOWGEAR);
        }, () -> Powers.session(player).gearMask == 7 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR) >= 10);
        with(Fruit.YUKI, "Mini blizzard : blesse et protege", 26, () -> { a = mob(EntityType.HUSK, 2.5, 1.5); cast(Move.BLIZZARD); },
                () -> hurt(a) && Powers.adjustDamage(player, level.damageSources().mobAttack(a), 6F, 0.99F) == 0);
        with(Fruit.YUKI, "Grand blizzard : ronge et ralentit", 26, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.WHITEOUT); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.YUKI, "Grand blizzard : la barriere fait tres mal", 26, () -> { a = mob(EntityType.HUSK, 0.5, 19.5); cast(Move.WHITEOUT); },
                () -> a.getHealth() <= a.getMaxHealth() - 14);
        with(Fruit.YUKI, "Terre de neige : recouvre le sol", 70, () -> cast(Move.SNOWFIELD), () -> {
            for (BlockPos pos : BlockPos.betweenClosed(-12, 200, -12, 12, 200, 12)) if (level.getBlockState(pos).is(Blocks.SNOW)) return true;
            return false;
        });
    }

    private static void night(boolean on) { level.getServer().overworld().setDayTime(on ? 15000 : 6000); }

    private static void moonSword() {
        player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.MOON_SWORD.get()));
    }

    private static final double[] SPOT = new double[3];

    private static void moon() {
        with(Fruit.LUNE, "Lune : le jour, aucune technique ne marche", 2, () -> { night(false); moonSword(); },
                () -> !Moves.use(player, Move.MOONSLASH) && !LunaEntity.isNight(level));
        with(Fruit.LUNE, "Lune : la fissure fait tomber la nuit", 2, () -> { night(false); cast(Move.MOONRIFT); },
                () -> LunaEntity.isNight(level) && Powers.session(player).moonCharge == 1
                        && level.getEntitiesOfClass(LunaEntity.class, new AABB(-64, 150, -64, 64, 300, 64)).size() == 1);
        with(Fruit.LUNE, "Lune : sans l'epee en main, pas de croissant", 2, () -> night(true), () -> !Moves.use(player, Move.MOONSLASH));
        with(Fruit.LUNE, "Lune : le croissant file et blesse", 16, () -> {
            night(true);
            moonSword();
            a = mob(EntityType.HUSK, 0.5, 8.5);
            cast(Move.MOONSLASH);
        }, () -> hurt(a) && Powers.session(player).moonCharge == 1);
        with(Fruit.LUNE, "Lune : la grande lame allonge la portee", 4, () -> {
            night(true);
            moonSword();
            cast(Move.MOONGROW);
        }, () -> Powers.session(player).growTicks > 0 && Powers.session(player).giant != null
                && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ENTITY_INTERACTION_RANGE) >= 15);
        with(Fruit.LUNE, "Lune : la percee traverse l'adversaire", 6, () -> {
            night(true);
            moonSword();
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.MOONPIERCE);
        }, () -> hurt(a) && player.getZ() > 13);
        with(Fruit.LUNE, "Lune : la percee sans cible est refusee", 2, () -> { night(true); moonSword(); }, () -> !Moves.use(player, Move.MOONPIERCE));
        with(Fruit.LUNE, "Lune : les lames partent dans toutes les directions", 10, () -> {
            night(true);
            moonSword();
            a = mob(EntityType.HUSK, 5.5, 0.5);
            b = mob(EntityType.HUSK, 0.5, -6.5);
            cast(Move.MOONBLADES);
        }, () -> hurt(a) && hurt(b));
        with(Fruit.LUNE, "Lune : triple dash et pluie de croissants", 34, () -> {
            night(true);
            moonSword();
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.MOONDASH);
        }, () -> hurt(a) && player.getZ() > 25);
        with(Fruit.LUNE, "Lune : la lune geante creuse un cratere", 90, () -> {
            night(true);
            player.setXRot(60);
            a = mob(EntityType.HUSK, 8.5, 8.5);
            net.minecraft.world.phys.Vec3 spot = PowerEntity.aimPoint(player, 140);
            SPOT[0] = spot.x;
            SPOT[1] = spot.y;
            SPOT[2] = spot.z;
            // un arbre et de l'herbe tout autour : rien ne doit rester suspendu
            BlockPos root = BlockPos.containing(spot.x + 7, spot.y + 0.5, spot.z + 3);
            for (int i = 0; i < 5; i++) level.setBlock(root.above(i), Blocks.OAK_LOG.defaultBlockState(), 2);
            for (BlockPos leaf : BlockPos.betweenClosed(root.offset(-2, 5, -2), root.offset(2, 6, 2))) level.setBlock(leaf, Blocks.OAK_LEAVES.defaultBlockState(), 2);
            for (int i = 2; i < 25; i++) level.setBlock(BlockPos.containing(spot.x - 5, spot.y + 0.5, spot.z + i), Blocks.SHORT_GRASS.defaultBlockState(), 2);
            cast(Move.MOONFALL);
        }, () -> {
            if (!hurt(a) || player.getY() <= 190) return false;
            BlockPos centre = BlockPos.containing(SPOT[0], SPOT[1] + 0.5, SPOT[2]);
            for (BlockPos pos : BlockPos.betweenClosed(centre.offset(-12, -1, -12), centre.offset(12, 20, 24))) {
                if (!level.getBlockState(pos).isAir() && pos.distSqr(centre) < 28 * 28) return false;
            }
            return true;
        });
        with(Fruit.LUNE, "Lune : visee sur un adversaire en l'air, la lune creuse quand meme le sol", 90, () -> {
            night(true);
            a = mob(EntityType.HUSK, 0.5, 12.5);
            a.setNoGravity(true);
            a.teleportTo(0.5, 214, 12.5);
            lookAt(new net.minecraft.world.phys.Vec3(0.5, 215, 12.5));
            cast(Move.MOONFALL);
        }, () -> level.getBlockState(new BlockPos(0, 199, 12)).isAir());
        with(Fruit.LUNE, "Lune : la lune rouge refuse tant que la lune n'est pas pleine", 2, () -> { night(true); Powers.session(player).moonCharge = 6; },
                () -> !Moves.use(player, Move.BLOODMOON));
        with(Fruit.LUNE, "Lune : la lune rouge tue tous les adversaires", 150, () -> {
            night(true);
            Powers.session(player).moonCharge = 7;
            a = mob(EntityType.HUSK, 6.5, 9.5);
            b = mob(EntityType.ZOMBIE, -9.5, -8.5);
            cast(Move.BLOODMOON);
        }, () -> !a.isAlive() && !b.isAlive() && Powers.session(player).moonCharge == 0);
        with(Fruit.LUNE, "Lune : la nuit, plus fort et plus de vie", 2, () -> {
            night(true);
            LunaEntity.playerTick(player, Powers.session(player), false);
        }, () -> player.getMaxHealth() >= 40 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE) >= 1.9);
        with(Fruit.LUNE, "Lune : le jour, il retrouve sa force normale", 2, () -> {
            night(true);
            LunaEntity.playerTick(player, Powers.session(player), false);
            night(false);
            LunaEntity.playerTick(player, Powers.session(player), false);
        }, () -> player.getMaxHealth() == 20);
        step("Recette Lune", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("tsuki_tsuki_fruit")).isPresent());
    }

    private static final net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> SLOW = net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN,
            WITHER = net.minecraft.world.effect.MobEffects.WITHER;

    /** Combien de formes de poison de cette sorte sont la. */
    private static int venoms(int kind) {
        return level.getEntitiesOfClass(VenomEntity.class, player.getBoundingBox().inflate(48), v -> v.kindId() == kind).size();
    }

    private static void poison() {
        with(Fruit.DOKU, "Poison : aucun poison ne prend, et frapper ce corps empoisonne", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 2.5);
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 100, 0));
            PoisonForm.tick(player, Powers.session(player), false);
            Powers.adjustDamage(player, level.damageSources().mobAttack(a), 2, 0.9F);
        }, () -> !player.hasEffect(net.minecraft.world.effect.MobEffects.POISON) && a.hasEffect(WITHER));
        with(Fruit.DOKU, "Poison : le crachat touche et empoisonne", 14, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); cast(Move.POISONSHOT); }, () -> hurt(a) && a.hasEffect(WITHER) && venoms(VenomEntity.SPLASH) > 0);
        with(Fruit.DOKU, "Poison : le nuage ronge ceux qui y restent", 40, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.POISONCLOUD); }, () -> hurt(a) && a.hasEffect(WITHER) && venoms(VenomEntity.CLOUD) == 1);
        with(Fruit.DOKU, "Poison : la maree ralentit tout autour", 40, () -> {
            a = mob(EntityType.HUSK, 0.5, 5.5);
            b = mob(EntityType.HUSK, 0.5, -4.5);
            cast(Move.POISONPOOL);
        }, () -> hurt(a) && hurt(b) && a.hasEffect(SLOW));
        step("Suite : la maree s'en va au bout de six secondes", 96, () -> {}, () -> venoms(VenomEntity.POOL) == 0);
        with(Fruit.DOKU, "Poison : le corps venimeux", 2, () -> {
            cast(Move.POISONSKIN);
            a = mob(EntityType.HUSK, 0.5, 2.0);
            for (int i = 0; i < 12; i++) PoisonForm.tick(player, Powers.session(player), false);
        }, () -> Powers.session(player).venomTicks > 200 && a.hasEffect(WITHER) && player.hasEffect(net.minecraft.world.effect.MobEffects.DAMAGE_BOOST));
        with(Fruit.DOKU, "Poison : l'hydre mord trois fois", 60, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 9.5); cast(Move.POISONHYDRA); },
                () -> a.getHealth() <= a.getMaxHealth() - 20);
        with(Fruit.DOKU, "Poison : l'hydre souffle a la fin", 92, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 9.5); cast(Move.POISONHYDRA); },
                () -> a.getHealth() <= a.getMaxHealth() - 28);
        with(Fruit.DOKU, "Poison : le geant frappe devant", 70, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 5.5); cast(Move.POISONGIANT); },
                () -> a.getHealth() <= a.getMaxHealth() - 17);
        with(Fruit.DOKU, "Poison : le geant lance une boule au loin", 72, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 15.0); cast(Move.POISONGIANT); },
                () -> a.getHealth() <= a.getMaxHealth() - 5);
        with(Fruit.DOKU, "Poison : le geant est la, derriere son maitre", 18, () -> cast(Move.POISONGIANT),
                () -> VenomEntity.of(player) != null && VenomEntity.of(player).getZ() < -6);
        step("Suite : relancer la technique le fait charger devant", 23, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 12.5); VenomEntity.charge(player); },
                () -> VenomEntity.of(player) != null && VenomEntity.of(player).getZ() > 9 && a.getHealth() <= a.getMaxHealth() - 11);
        step("Suite : sans le fruit, le geant disparait", 2, () -> Powers.setFruit(player, Fruit.BARA), () -> VenomEntity.of(player) == null);
    }

    private static void wax() {
        with(Fruit.MOCHI, "Mochi : le trident transperce", 14, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); b = mob(EntityType.HUSK, 0.5, 13.5); cast(Move.TSUKI); }, () -> hurt(a) && hurt(b));
        with(Fruit.MOCHI, "Mochi : le poing enflamme brule", 14, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.YAKI); }, () -> hurt(a) && a.isOnFire());
        with(Fruit.MOCHI, "Mochi : la rafale de poings", 26, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.KAKU); }, () -> hurt(a));
        with(Fruit.MOCHI, "Mochi : les jambes ecrasent", 26, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.YANAGI); }, () -> hurt(a));
        with(Fruit.MOCHI, "Mochi : la vague englue", 24, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.NAGARE); }, () -> hurt(a) && a.hasEffect(SLOW));
        with(Fruit.MOCHI, "Mochi : les donuts tirent", 40, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.DONUTS); }, () -> hurt(a));
        with(Fruit.MOCHI, "Mochi : la toupie frappe devant", 12, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.ZANGIRI); }, () -> hurt(a));
        with(Fruit.MOCHI, "Mochi : les coups traversent le corps, et il se montre", 6, () -> { a = mob(EntityType.HUSK, 0.5, 2.5); cast(Move.BODY); }, () -> Powers.session(player).mochiBodyTicks > 0
                && !level.getEntitiesOfClass(MochiEntity.class, player.getBoundingBox().inflate(3), m -> m.kind() == MochiEntity.Kind.BODY).isEmpty());
        with(Fruit.DORU, "Cire : le harpon", 14, () -> { a = mob(EntityType.HUSK, 0.5, 9.5); cast(Move.WAXSHOT); }, () -> hurt(a) && a.hasEffect(SLOW));
        with(Fruit.DORU, "Cire : l'entrave cloue sur place", 30, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); cast(Move.WAXLOCK); },
                () -> hurt(a) && a.hasEffect(SLOW) && a.getEffect(SLOW).getAmplifier() >= 6);
        with(Fruit.DORU, "Cire : le mur fait quatre blocs de haut", 12, () -> cast(Move.WAXWALL), () -> {
            for (int y = 200; y < 204; y++) if (!level.getBlockState(new BlockPos(0, y, 3)).is(Blocks.SMOOTH_QUARTZ)) return false;
            return level.getBlockState(new BlockPos(0, 204, 3)).isAir();
        });
        step("Suite : le mur de cire disparait", 1, EarthForm::flush, () -> level.getBlockState(new BlockPos(0, 200, 3)).isAir());
        with(Fruit.DORU, "Cire : un double eclate sur l'ennemi proche", 24, () -> { a = mob(EntityType.HUSK, 0.5, 3.2); cast(Move.WAXTWINS); },
                () -> hurt(a) && player.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY));
        with(Fruit.DORU, "Cire : l'armure encaisse, le feu la fait fondre", 2, () -> { a = mob(EntityType.HUSK, 0.5, 4.5); cast(Move.WAXARMOR); }, () -> {
            boolean hard = Powers.session(player).armorTicks > 0 && Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) < 3.1F;
            boolean burns = Powers.adjustDamage(player, level.damageSources().lava(), 10, 0.9F) > 14F;
            return hard && burns && Powers.session(player).armorTicks == 0;
        });
        with(Fruit.DORU, "Cire : le gateau change en statue", 110, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 9.5); cast(Move.WAXCAKE); },
                () -> hurt(a) && a.hasEffect(SLOW) && a.getEffect(SLOW).getAmplifier() >= 6);
    }

    private static void slip() {
        with(Fruit.SUBE, "Glisse : une attaque sur trois ne prend pas", 2, () -> a = mob(EntityType.HUSK, 0.5, 4.5),
                () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.1F) == 0
                        && Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) == 10);
        with(Fruit.SUBE, "Glisse : la glissade fauche", 6, () -> { a = mob(EntityType.HUSK, 0.5, 1.8); cast(Move.SLIPDASH); }, () -> hurt(a));
        with(Fruit.SUBE, "Glisse : la toupie repousse tout autour", 20, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            b = mob(EntityType.HUSK, 0.5, -2.5);
            cast(Move.SLIPSPIN);
        }, () -> hurt(a) && hurt(b));
        with(Fruit.SUBE, "Glisse : l'arme tombe des mains", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            a.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
            cast(Move.SLIPHANDS);
        }, () -> a.getMainHandItem().isEmpty() && !level.getEntitiesOfClass(ItemEntity.class, a.getBoundingBox().inflate(8), i -> i.getItem().is(Items.IRON_SWORD)).isEmpty());
        with(Fruit.SUBE, "Glisse : le sol devient lisse", 20, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.SLIPFLOOR); },
                () -> level.getBlockState(new BlockPos(0, 199, 8)).is(Blocks.BLUE_ICE) && a.hasEffect(SLOW));
        step("Suite : le sol revient", 1, EarthForm::flush, () -> level.getBlockState(new BlockPos(0, 199, 8)).is(Blocks.STONE));
        with(Fruit.SUBE, "Glisse : la peau parfaite arrete tout", 2, () -> { a = mob(EntityType.HUSK, 0.5, 4.5); cast(Move.SLIPSKIN); },
                () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) == 0);
        with(Fruit.SUBE, "Glisse : le palet", 20, () -> { a = mob(EntityType.HUSK, 0.5, 4.5); cast(Move.SLIPPUCK); }, () -> hurt(a));
        step("Recettes du poison, de la cire et de la glisse", 2, () -> { }, () -> {
            for (String fruit : new String[]{"doku", "doru", "sube"}) if (level.getRecipeManager().byKey(OnePieceMod.id(fruit + "_" + fruit + "_fruit")).isEmpty()) return false;
            return true;
        });
    }

    private static boolean harmless(LivingEntity e) { return Powers.adjustDamage(player, level.damageSources().mobAttack(e), 10, 0.9F) == 0; }

    private static double range() { return player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ENTITY_INTERACTION_RANGE); }

    private static double size() { return player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.SCALE); }

    private static void horo() {
        with(Fruit.HORO, "Fantome : en pleine forme, l'ennemi blesse encore", 30, () -> { a = mob(EntityType.HUSK, 0.5, 7.5); cast(Move.HOROSHOT); }, () -> !hurt(a) && !harmless(a));
        with(Fruit.HORO, "Fantome : sous 30 % de vie, il ne fait plus de degats", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, 7.5);
            a.setHealth(a.getMaxHealth() * 0.28F);
            b = mob(EntityType.HUSK, 5.5, 0.5);
            cast(Move.HOROSHOT);
        }, () -> harmless(a) && !harmless(b));
        with(Fruit.HORO, "Fantome : a 45 % il faut le gros", 40, () -> {
            a = mob(EntityType.HUSK, 0.5, 7.5);
            a.setHealth(a.getMaxHealth() * 0.45F);
            cast(Move.HOROSHOT);
        }, () -> !harmless(a));
        with(Fruit.HORO, "Fantome : le gros marche a 45 %", 40, () -> {
            a = mob(EntityType.HUSK, 0.5, 7.5);
            a.setHealth(a.getMaxHealth() * 0.45F);
            cast(Move.HOROBIG);
        }, () -> harmless(a));
        with(Fruit.HORO, "Fantome : les trois du sol blessent et assomment", 26, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.HOROTRIO); },
                () -> hurt(a) && a.hasEffect(SLOW) && a.getEffect(SLOW).getAmplifier() >= 9);
        with(Fruit.HORO, "Fantome : la forme geante porte plus loin", 4, () -> cast(Move.HOROGIANT), () -> range() >= 9 && size() == 3);
        step("Suite : repasser la technique redonne la taille normale", 4, () -> cast(Move.HOROGIANT), () -> range() == 3 && size() == 1);
        with(Fruit.HORO, "Fantome : le mode vole, ne subit rien et ne blesse personne", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.HOROGHOST);
            HoroForm.tick(player, Powers.session(player), false);
            a.hurt(level.damageSources().playerAttack(player), 8);
        }, () -> Powers.session(player).phantom && player.noPhysics && flight() > 0 && harmless(a) && !hurt(a)
                && Powers.adjustDamage(player, level.damageSources().inWall(), 5, 0.9F) == 0 && !Moves.use(player, Move.HOROTRIO));
        with(Fruit.HORO, "Fantome : sortir du mode dans un mur ramene a l'air libre", 2, () -> {
            cast(Move.HOROGHOST);
            for (int x = -2; x <= 2; x++) for (int y = 200; y <= 202; y++) for (int z = 4; z <= 8; z++) level.setBlockAndUpdate(new BlockPos(x, y, z), Blocks.STONE.defaultBlockState());
            player.moveTo(0.5, 200, 6.5, 0, 0);
            cast(Move.HOROGHOST);
        }, () -> !Powers.session(player).phantom && flight() == 0 && !player.noPhysics && level.noCollision(player, player.getBoundingBox()));
        step("Recette des fantomes", 2, () -> { }, () -> level.getRecipeManager().byKey(OnePieceMod.id("horo_horo_fruit")).isPresent());
    }

    private static double flight() { return player.getAttributeValue(net.neoforged.neoforge.common.NeoForgeMod.CREATIVE_FLIGHT); }

    /** Phoenix et kitsune : se changer, redevenir humain ; puis les attaques du phoenix. */
    private static void zoan() {
        with(Fruit.PHOENIX, "Phoenix : la forme donne le vol et protege du feu", 4, () -> cast(Move.PHOENIXFORM),
                () -> ZoanForm.transformed(player) && flight() > 0 && player.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE));
        with(Fruit.PHOENIX, "Phoenix : il eclaire autour de lui, meme quand l'air devient vieux", 26, () -> {
            cast(Move.PHOENIXFORM);
            EmberLight.follow(player);
        }, () -> {
            BlockPos near = player.blockPosition().above();
            return level.getBlockState(near).is(OnePieceMod.PHOENIX_LIGHT.get()) && level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, near.east(4)) >= 10;
        });
        step("Suite : redevenu humain, la lumiere s'eteint", 3, () -> {
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.PHOENIXFORM);
        }, () -> level.getBlockState(player.blockPosition().above()).isAir());
        with(Fruit.PHOENIX, "Phoenix : sans sa forme, pas d'attaque ; avec elle, un bec plus fort", 2, () -> {
            chargedArms = !Moves.use(player, Move.PHOENIXFEATHERS);
            cast(Move.PHOENIXFORM);
        }, () -> chargedArms && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE) > 5.5);
        with(Fruit.PHOENIX, "Phoenix : ses plumes touchent devant lui et enflamment", 36, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7.5);
            b = mob(EntityType.IRON_GOLEM, 0.5, -5.5);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXFEATHERS);
        }, () -> hurt(a) && a.getRemainingFireTicks() > 0 && !hurt(b) && Powers.session(player).form == PhoenixForm.BIRD);
        with(Fruit.PHOENIX, "Phoenix : le pique renverse ce qu'il traverse", 38, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 2.8);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXDIVE);
        }, () -> hurt(a) && Powers.session(player).form == PhoenixForm.BIRD);
        with(Fruit.PHOENIX, "Phoenix : contre un mur, le pique explose", 16, () -> {
            for (int y = 200; y < 203; y++) level.setBlockAndUpdate(new BlockPos(0, y, 2), net.minecraft.world.level.block.Blocks.OBSIDIAN.defaultBlockState());
            a = mob(EntityType.IRON_GOLEM, 3.5, 1.5);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXDIVE);
        }, () -> {
            boolean whole = true;
            for (int y = 200; y < 203; y++) {
                whole &= level.getBlockState(new BlockPos(0, y, 2)).is(net.minecraft.world.level.block.Blocks.OBSIDIAN);
                level.setBlockAndUpdate(new BlockPos(0, y, 2), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
            }
            return whole && hurt(a) && Powers.session(player).form == PhoenixForm.BIRD;
        });
        with(Fruit.PHOENIX, "Phoenix : trois ennemis enchaines, pas quatre", 22, () -> {
            a = mob(EntityType.HUSK, 0.5, 4.5);
            b = mob(EntityType.HUSK, 1.8, 6.5);
            mob(EntityType.HUSK, -1.2, 8.5);
            mob(EntityType.HUSK, 0.5, 11.5);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXCHAINS);
        }, () -> hurt(a) && hurt(b) && level.getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(player.blockPosition()).inflate(16), e -> e.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)).size() == 3);
        with(Fruit.PHOENIX, "Phoenix : la tornade avance et brule", 40, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            b = mob(EntityType.IRON_GOLEM, 0.5, -6.5);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXTWISTER);
        }, () -> hurt(a) && !hurt(b));
        with(Fruit.PHOENIX, "Phoenix : le cercle soigne les betes et le joueur, pas les monstres", 62, () -> {
            a = mob(EntityType.COW, 2.5, 2.5);
            b = mob(EntityType.HUSK, -2.5, 2.5);
            a.setHealth(2);
            b.setHealth(2);
            player.setHealth(8);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXLIFE);
        }, () -> a.getHealth() >= 5.9F && b.getHealth() < 2.5F && player.getHealth() >= 11.9F);
        with(Fruit.PHOENIX, "Phoenix : dans son cocon, rien ne l'atteint", 20, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7.5);
            player.setHealth(5);
            cast(Move.PHOENIXFORM);
            cast(Move.PHOENIXREBIRTH);
        }, () -> PhoenixForm.safe(player) && !hurt(a) && Powers.adjustDamage(player, bladeOf(a), 10, 0.9F) == 0);
        step("Suite : il renait avec toute sa vie et tout explose autour", 28, () -> { }, () -> hurt(a) && !PhoenixForm.safe(player) && player.getHealth() >= player.getMaxHealth());
        with(Fruit.PHOENIX, "Phoenix : la renaissance le sauve de la mort, une fois", 50, () -> {
            cast(Move.PHOENIXFORM);
            chargedArms = PhoenixForm.reborn(player) && PhoenixForm.safe(player);
        }, () -> chargedArms && !PhoenixForm.safe(player) && !PhoenixForm.reborn(player) && player.getHealth() >= player.getMaxHealth() / 2);
        with(Fruit.PHOENIX, "Phoenix : repasser la technique redonne le corps d'homme", 2, () -> {
            cast(Move.PHOENIXFORM);
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.PHOENIXFORM);
        }, () -> !ZoanForm.transformed(player) && flight() == 0);
        with(Fruit.PHOENIX, "Phoenix : l'eau et le granit marin rendent humain", 2, () -> {
            cast(Move.PHOENIXFORM);
            ZoanForm.tick(player, Powers.session(player), true);
        }, () -> !ZoanForm.transformed(player) && flight() == 0);
        with(Fruit.PHOENIX, "Phoenix : perdre le fruit retire la forme et le vol", 2, () -> {
            cast(Move.PHOENIXFORM);
            Powers.setFruit(player, Fruit.BARA);
        }, () -> Powers.session(player).form == 0 && flight() == 0);
        with(Fruit.KITSUNE, "Kitsune : la forme rend rapide, sans voler", 4, () -> cast(Move.KITSUNEFORM),
                () -> ZoanForm.transformed(player) && flight() == 0 && player.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED)
                        && player.hasEffect(net.minecraft.world.effect.MobEffects.JUMP));
        with(Fruit.KITSUNE, "Phoenix et kitsune : une seule technique, rien a ameliorer", 2, () -> { }, () ->
                Skills.order(Fruit.PHOENIX).size() == 7 && Skills.order(Fruit.KITSUNE).size() == 1
                        && Skills.upgrade(player, Move.KITSUNEFORM, Skills.FORCE) == Skills.Up.MAX
                        && Skills.upgrade(player, Move.KITSUNEFORM, Skills.COOLDOWN) == Skills.Up.MAX);
        step("Recettes du phoenix et du kitsune", 2, () -> { }, () -> level.getRecipeManager().byKey(OnePieceMod.id("phoenix_phoenix_fruit")).isPresent()
                && level.getRecipeManager().byKey(OnePieceMod.id("kitsune_kitsune_fruit")).isPresent());
    }

    private static void neko() {
        with(Fruit.NEKO, "Leopard : sans forme, pas de griffes", 2, () -> {}, () -> !Moves.use(player, Move.NEKOBACHI) && NekoForm.form(player) == 0);
        with(Fruit.NEKO, "Leopard : la forme hybride se prend puis se quitte", 4, () -> cast(Move.NEKOHYBRID),
                () -> NekoForm.form(player) == NekoForm.HYBRID);
        with(Fruit.NEKO, "Leopard : repasser la technique redonne le corps d'homme", 2, () -> {
            cast(Move.NEKOHYBRID);
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.NEKOHYBRID);
        }, () -> NekoForm.form(player) == NekoForm.HUMAN);
        with(Fruit.NEKO, "Leopard : la forme bete", 2, () -> cast(Move.NEKOBEAST), () -> NekoForm.form(player) == NekoForm.BEAST);
        with(Fruit.NEKO, "Leopard : l'eveil", 2, () -> cast(Move.NEKOAWAKE), () -> NekoForm.form(player) == NekoForm.AWAKE);
        with(Fruit.NEKO, "Leopard : chaque technique demande sa forme", 2, () -> cast(Move.NEKOBEAST),
                () -> !Moves.use(player, Move.NEKOBACHI) && !Moves.use(player, Move.NEKOFLUID));
        with(Fruit.NEKO, "Leopard : la morsure et la rafale demandent la bete", 2, () -> cast(Move.NEKOHYBRID),
                () -> !Moves.use(player, Move.NEKOBITE) && !Moves.use(player, Move.NEKOMADARA));
        with(Fruit.NEKO, "Leopard : le Bachi perce deux ennemis alignes", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 8.5);
            b = mob(EntityType.HUSK, 0.5, 15.5);
            cast(Move.NEKOBACHI);
        }, () -> hurt(a) && hurt(b));
        with(Fruit.NEKO, "Leopard : le Ouren frappe devant", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.NEKOOUREN);
            nekoTicks(26);
        }, () -> hurt(a) && Powers.session(player).nekoMove == null);
        with(Fruit.NEKO, "Leopard : le Kamisori tranche sur son passage", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 1.0);
            cast(Move.NEKOKAMISORI);
            nekoTicks(20);
        }, () -> hurt(a) && Powers.session(player).nekoMove == null);
        with(Fruit.NEKO, "Leopard : le Hyoubi blesse et projette en l'air", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 3.0);
            cast(Move.NEKOHYOUBI);
        }, () -> hurt(a) && a.getDeltaMovement().y > 0.5);
        with(Fruit.NEKO, "Leopard : le Gaichou blesse au loin", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 11.5);
            cast(Move.NEKOGAICHOU);
        }, () -> hurt(a));
        with(Fruit.NEKO, "Leopard : le Rokuogan blesse de l'interieur", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.NEKOROKUOGAN);
        }, () -> hurt(a));
        with(Fruit.NEKO, "Leopard : le Sai Dai Ring blesse sur une grande zone", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 9.5);
            cast(Move.NEKOSAIDAI);
        }, () -> hurt(a));
        with(Fruit.NEKO, "Leopard : la queue retient l'ennemi", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 5.5);
            cast(Move.NEKOTAIL);
            nekoTicks(12);
        }, () -> Powers.session(player).tailTicks > 0 && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        with(Fruit.NEKO, "Leopard : le Tekkai absorbe et renvoie le choc", 2, () -> {
            cast(Move.NEKOHYBRID);
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.NEKOTEKKAI);
        }, () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.9F) == 0 && hurt(a));
        with(Fruit.NEKO, "Leopard : la morsure blesse", 2, () -> {
            cast(Move.NEKOBEAST);
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.NEKOBITE);
        }, () -> hurt(a));
        with(Fruit.NEKO, "Leopard : la rafale Madara frappe plusieurs fois", 2, () -> {
            cast(Move.NEKOBEAST);
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.NEKOMADARA);
            nekoTicks(64);
        }, () -> a.getHealth() < a.getMaxHealth() - 4);
        with(Fruit.NEKO, "Leopard : le fluide noir demande l'eveil", 2, () -> {
            cast(Move.NEKOAWAKE);
            cast(Move.NEKOFLUID);
        }, () -> Powers.session(player).fluid > 0);
        with(Fruit.NEKO, "Leopard : la forme se perd en changeant de fruit", 2, () -> cast(Move.NEKOBEAST), () -> {
            Powers.setFruit(player, Fruit.MERA);
            return NekoForm.form(player) == NekoForm.HUMAN && Powers.session(player).form == 0;
        });
        step("Recette Leopard", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("neko_neko_fruit")).isPresent());
    }

    private static void nekoTicks(int n) {
        for (int i = 0; i < n; i++) NekoForm.tick(player, Powers.session(player), false);
    }

    private static void gumTicks(int n) {
        for (int i = 0; i < n; i++) GumForm.tick(player, Powers.session(player), false);
    }

    private static void gum() {
        with(Fruit.GOMU, "Caoutchouc : les coups qui ne sont pas des lames ne passent pas", 2, () -> {},
                () -> Powers.adjustDamage(player, level.damageSources().generic(), 10, 0.9F) == 0
                        && Powers.adjustDamage(player, level.damageSources().fall(), 10, 0.9F) == 0);
        with(Fruit.GOMU, "Caoutchouc : une lame blesse", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            a.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
        }, () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.9F) > 0);
        with(Fruit.GOMU, "Caoutchouc : manger soigne", 2, () -> {
            player.setHealth(10F);
            player.getFoodData().setFoodLevel(10);
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent.Finish(
                    player, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.COOKED_BEEF), 0, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.COOKED_BEEF)));
        }, () -> player.getHealth() > 10F);
        with(Fruit.GOMU, "Caoutchouc : la seconde forme demande les cinq techniques", 2, () -> {},
                () -> !Moves.use(player, Move.GUMGEAR) && !Moves.use(player, Move.GUMGIANT) && Powers.session(player).gear == 0);
        with(Fruit.GOMU, "Caoutchouc : la seconde forme s'ouvre une fois les cinq essayees", 3, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
        }, () -> Powers.session(player).gear == 1);
        with(Fruit.GOMU, "Caoutchouc : le pistolet atteint un ennemi a trois blocs", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            cast(Move.GUMPISTOL);
            gumTicks(12);
        }, () -> hurt(a) && (GumForm.used(player) & 1) != 0);
        with(Fruit.GOMU, "Caoutchouc : la rafale frappe plusieurs fois", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 2.5);
            cast(Move.GUMGATLING);
            gumTicks(62);
        }, () -> a.getHealth() < a.getMaxHealth() - 4);
        with(Fruit.GOMU, "Caoutchouc : le fouet blesse un ennemi proche", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.0);
            cast(Move.GUMWHIP);
            gumTicks(22);
        }, () -> hurt(a));
        with(Fruit.GOMU, "Caoutchouc : la tornade blesse autour", 2, () -> {
            a = mob(EntityType.HUSK, 2.5, 0.5);
            cast(Move.GUMTORNADO);
            gumTicks(62);
        }, () -> hurt(a));
        with(Fruit.GOMU, "Caoutchouc : la claque se charge, bras sortis, puis part", 2, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.GUMCLAP);
            gumTicks(70);
            chargedArms = Powers.session(player).limbMask == 3 && Powers.session(player).gumMove == Move.GUMCLAP;
            Moves.use(player, Move.GUMCLAP);
            gumTicks(10);
        }, () -> chargedArms && hurt(a) && Powers.session(player).gumMove == null);
        with(Fruit.GOMU, "Caoutchouc : la catapulte se charge puis frappe", 2, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.GUMCATAPULT);
            gumTicks(60);
            chargedArms = Powers.session(player).limbMask == 1 && Powers.session(player).gumMove == Move.GUMCATAPULT;
            Moves.use(player, Move.GUMCATAPULT);
            gumTicks(12);
        }, () -> chargedArms && hurt(a) && Powers.session(player).gumMove == null);
        with(Fruit.GOMU, "Seconde forme : pas de dash sans elle", 2, () -> {}, () -> !GumForm.dash(player, 0));
        with(Fruit.GOMU, "Seconde forme : le dash file dans la direction demandee, puis il faut attendre", 2, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
            player.setYRot(0);
            chargedArms = GumForm.dash(player, 1) && !GumForm.dash(player, 1);
            gumTicks(2);
        }, () -> chargedArms && player.getDeltaMovement().x > 1.5 && Math.abs(player.getDeltaMovement().z) < 0.01);
        step("Suite : il freine tout seul, et on peut repartir", 2, () -> gumTicks(GumForm.DASH_WAIT), () -> player.getDeltaMovement().horizontalDistance() < 0.5 && GumForm.dash(player, 0));
        with(Fruit.GOMU, "Caoutchouc : le poing geant demande la seconde forme", 2, () -> {},
                () -> !Moves.use(player, Move.GUMGIANT));
        with(Fruit.GOMU, "Caoutchouc : un cratere se creuse", 2, () -> {
            net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(40, 199, 40);
            level.getChunk(p);
            for (int dx = -3; dx <= 3; dx++) for (int dz = -3; dz <= 3; dz++) level.setBlock(p.offset(dx, 0, dz), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 3);
            GumForm.crater(level, p, 3, 2);
        }, () -> level.getBlockState(new net.minecraft.core.BlockPos(40, 199, 40)).isAir());
        gearThree();
    }

    /** Un essai de la troisieme forme du caoutchouc : on y passe d'abord. */
    private static void geared(String name, int wait, Runnable action, java.util.function.BooleanSupplier check) {
        with(Fruit.GOMU, "Troisieme forme : " + name, wait, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
            cast(Move.GUMGEAR3);
            // sans attendre les deux secondes de la transformation
            Powers.session(player).gearMove = null;
            action.run();
        }, check);
    }

    /** Le joueur frappe "a" : l'impact qui apparait, ou -1. */
    private static int impact() {
        AABB around = player.getBoundingBox().inflate(12);
        level.getEntitiesOfClass(ShowEntity.class, around, e -> e.kind() == ShowEntity.Kind.BLOW).forEach(net.minecraft.world.entity.Entity::discard);
        player.attack(a);
        return level.getEntitiesOfClass(ShowEntity.class, around, e -> e.kind() == ShowEntity.Kind.BLOW && !e.isRemoved()).stream().mapToInt(ShowEntity::aux).findFirst().orElse(-1);
    }

    /** Ce que perd "a" quand le joueur le frappe. */
    private static float slap() {
        a.setHealth(a.getMaxHealth());
        a.invulnerableTime = 0;
        player.attack(a);
        return a.getMaxHealth() - a.getHealth();
    }

    /** Les coups a mains nues de chaque forme du caoutchouc, compares a ceux d'avant ; et jusqu'ou il frappe. */
    private static void gumFists() {
        with(Fruit.GOMU, "Coups de main : 3 fois plus mal en Gear 2, 6 en Boundman, 5 en Tankman, 7,5 en Snakeman", 2, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            Powers.Session s = Powers.session(player);
            a = mob(EntityType.IRON_GOLEM, 0.5, 3.0);
            float[] times = new float[7];
            double[] far = new double[7];
            float bare = slap();
            Runnable[] forms = {() -> { }, () -> cast(Move.GUMGEAR), () -> { cast(Move.GUMGEAR3); s.gearMove = null; }, () -> s.big = 1, () -> { s.big = 0; Haki.set(player, 1); cast(Move.GUMSNAKE); },
                    // une epee en main, puis sans ses pouvoirs
                    () -> player.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD)), () -> { player.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY); s.sealedTicks = 100; }};
            for (int i = 0; i < forms.length; i++) {
                forms[i].run();
                times[i] = slap() / bare;
                far[i] = player.entityInteractionRange();
            }
            s.sealedTicks = 0;
            float[] force = {1, 3, 6, 5, 7.5F, 1, 1};
            double[] reach = {4.5, 4.5, 6.3, 8.25, 10, 7.5, 3};
            chargedArms = bare > 0;
            for (int i = 0; i < force.length; i++) chargedArms &= Math.abs(times[i] - force[i]) < 0.05F * force[i] && Math.abs(far[i] - reach[i]) < 0.01;
            if (!chargedArms) OnePieceMod.LOGGER.info("[SELFTEST] coups de main : {} portees {}", java.util.Arrays.toString(times), java.util.Arrays.toString(far));
        }, () -> chargedArms);
        step("Suite : un autre fruit, et ses bras redeviennent ceux de tout le monde", 1, () -> Powers.setFruit(player, Fruit.BARA),
                () -> player.entityInteractionRange() == 3 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE) == 1);
    }

    /** La seconde forme, la troisieme, la vision du futur, puis le Snakeman. */
    private static void toSnake() {
        cast(Move.GUMGEAR);
        cast(Move.GUMGEAR3);
        Powers.session(player).gearMove = null;
        if (Haki.bought(player) == 0) Haki.set(player, 1);
        cast(Move.GUMSNAKE);
    }

    private static void snaked(String name, int wait, Runnable action, java.util.function.BooleanSupplier check) {
        with(Fruit.GOMU, "Fulgurance : " + name, wait, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            toSnake();
            action.run();
        }, check);
    }

    private static net.minecraft.world.damagesource.DamageSource bladeOf(Mob mob) {
        mob.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
        return level.damageSources().mobAttack(mob);
    }

    private static void gearThree() {
        with(Fruit.GOMU, "Troisieme forme : refusee sans la seconde, ses techniques aussi", 2, () -> {},
                () -> !Moves.use(player, Move.GUMGEAR3) && !Moves.use(player, Move.GUMVOLLEY) && !Moves.use(player, Move.GUMBALLOON) && Powers.session(player).gear == 0);
        geared("s'ouvre depuis la seconde", 3, () -> {}, () -> Powers.session(player).gear == 2);
        with(Fruit.GOMU, "Troisieme forme : la transformation prend deux secondes sans attaquer", 5, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            cast(Move.GUMGEAR);
            cast(Move.GUMGEAR3);
        }, () -> Powers.session(player).gearMove == Move.GUMGEAR3 && !Moves.use(player, Move.GUMVOLLEY));
        step("Suite : le Colosse est forme, il peut frapper", 40, () -> { }, () -> Powers.session(player).gearMove == null && Moves.use(player, Move.GUMVOLLEY));
        geared("accroupi, les armes font deux fois moins mal", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 13.5);
            player.setOnGround(true);
            player.setShiftKeyDown(true);
            chargedArms = Math.abs(Powers.adjustDamage(player, bladeOf(a), 10, 0.9F) - 5F) < 0.01F;
            player.setShiftKeyDown(false);
        }, () -> chargedArms && Math.abs(Powers.adjustDamage(player, bladeOf(a), 10, 0.9F) - 10F) < 0.01F);
        geared("s'ouvre a nouveau", 3, () -> {}, () -> Powers.session(player).gear == 2);
        step("Suite : la repasser ramene a la seconde", 2, () -> { Powers.session(player).readyAt[Move.GUMGEAR3.ordinal()] = 0; cast(Move.GUMGEAR3); }, () -> Powers.session(player).gear == 1);
        geared("la salve touche plusieurs fois, quatre poings a la fois", 50, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.GUMVOLLEY); }, () -> a.getHealth() < a.getMaxHealth() - 8);
        geared("le poing se charge, une autre technique attend", 12, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.GUMCANNON); },
                () -> Powers.session(player).gearMove == Move.GUMCANNON && !hurt(a) && !Moves.use(player, Move.GUMSTOMP));
        step("Suite : rappuyer l'envoie, il blesse et etourdit", 14, () -> Moves.use(player, Move.GUMCANNON),
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN) && Powers.session(player).gearMove == null);
        geared("la chute touche a douze blocs", 32, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); b = mob(EntityType.HUSK, -11.5, 0.5); cast(Move.GUMSTOMP); }, () -> hurt(a) && hurt(b));
        geared("les cinq poings suivent l'adversaire vise", 80, () -> { a = mob(EntityType.HUSK, 0.5, 14.5); cast(Move.GUMHUNT); }, () -> !a.isAlive() || a.getHealth() < a.getMaxHealth() - 16);
        geared("la jambe fait le tour et pousse de dix blocs", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, -4.5);
            b = mob(EntityType.HUSK, 5.5, 0.5);
            cast(Move.GUMSWEEP);
        }, () -> hurt(a) && hurt(b) && Math.abs(-4.5 - a.getZ() - 10) < 1.5 && Math.abs(b.getX() - 5.5 - 10) < 1.5);
        geared("le ballon protege, et n'eclate pas tout de suite", 4, () -> { a = mob(EntityType.HUSK, 0.5, 13.5); cast(Move.GUMBALLOON); },
                () -> Powers.session(player).big > 0 && !Moves.use(player, Move.GUMBALLOON) && Math.abs(player.getScale() - 1 - (float) GearForm.BIG_SIZE) < 0.01F
                        && Math.abs(Powers.adjustDamage(player, bladeOf(a), 10, 0.9F) - 2.5F) < 0.01F);
        step("Suite : il rebondit, et la chute souleve ce qui l'entoure", 2, () -> {
            a = mob(EntityType.HUSK, 3.0, 0.5);
            player.setOnGround(true);
            player.fallDistance = 6;
            gumTicks(1);
            player.fallDistance = 0;
            gumTicks(1);
        }, () -> hurt(a));
        step("Suite : accroupi dans sa bulle, il renvoie les fleches", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 13.5);
            player.setOnGround(true);
            player.setShiftKeyDown(true);
            var arrow = new net.minecraft.world.entity.projectile.Arrow(level, a, new ItemStack(net.minecraft.world.item.Items.ARROW), null);
            arrow.setDeltaMovement(0, 0, -1);
            var impact = new net.neoforged.neoforge.event.entity.ProjectileImpactEvent(arrow, new net.minecraft.world.phys.EntityHitResult(player));
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(impact);
            chargedArms = impact.isCanceled() && arrow.getDeltaMovement().z > 0;
            player.setShiftKeyDown(false);
        }, () -> chargedArms);
        step("Suite : vingt secondes plus tard il eclate, puis se defend deux fois moins", 16, () -> { Powers.session(player).readyAt[Move.GUMBALLOON.ordinal()] = 0; cast(Move.GUMBALLOON); },
                () -> hurt(a) && Powers.session(player).big == 0 && Powers.session(player).gumWeak > 0 && player.getScale() < 1.01F
                        && Math.abs(Powers.adjustDamage(player, bladeOf(a), 10, 0.9F) - 20F) < 0.01F);
        with(Fruit.GOMU, "Fulgurance : seulement depuis la troisieme forme, et a qui voit dans le futur", 2, () -> {
            Powers.Session s = Powers.session(player);
            GumForm.setUsed(player, GumForm.ALL_USED);
            Haki.set(player, 1);
            chargedArms = GumForm.refusal(player, Move.GUMSNAKE) != null;
            cast(Move.GUMGEAR);
            chargedArms &= GumForm.refusal(player, Move.GUMSNAKE) != null;
            cast(Move.GUMGEAR3);
            s.gearMove = null;
            Haki.set(player, 0);
            chargedArms &= "onepiecemod.gum.needfuture".equals(GumForm.refusal(player, Move.GUMSNAKE));
            player.setExperienceLevels(Haki.cost(0) - 1);
            chargedArms &= !Haki.buy(player);
            player.setExperienceLevels(Haki.cost(0));
            chargedArms &= Haki.buy(player) && player.experienceLevel == 0 && Haki.future(player) == 1;
            chargedArms &= GumForm.refusal(player, Move.GUMLUNGE) != null;
            cast(Move.GUMSNAKE);
            chargedArms &= s.gear == 2 && s.snake && GumForm.refusal(player, Move.GUMLUNGE) == null && GumForm.refusal(player, Move.GUMVOLLEY) != null;
            player.setOnGround(false);
            s.dashWait = 0;
            chargedArms &= GumForm.dash(player, 0) && GearForm.hop(player, 0, 0);
            player.setOnGround(true);
            s.hops = 0;
            s.hopWait = 0;
            s.readyAt[Move.GUMSNAKE.ordinal()] = 0;
            cast(Move.GUMSNAKE);
            chargedArms &= s.gear == 1 && !s.snake;
        }, () -> chargedArms);
        snaked("la frappe traverse deux ennemis en ligne", 14, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); b = mob(EntityType.HUSK, 0.5, 18.5); cast(Move.GUMLUNGE); }, () -> hurt(a) && hurt(b) && Powers.session(player).gearMove == null && Powers.session(player).snakeArms == 0);
        snaked("la trajectoire brisee trouve ceux qu'il ne vise pas", 60, () -> { a = mob(EntityType.HUSK, 5.5, 11.5); b = mob(EntityType.HUSK, -3.5, 14.5); cast(Move.GUMBROKEN); }, () -> hurt(a) && hurt(b) && Powers.session(player).snakeArms == 0);
        with(Fruit.GOMU, "Coups : chaque forme a son impact en 3D, et seulement a mains nues", 2, () -> {
            GumForm.setUsed(player, GumForm.ALL_USED);
            Powers.Session s = Powers.session(player);
            a = mob(EntityType.IRON_GOLEM, 0.5, 2.9);
            chargedArms = impact() == GearForm.STAR;
            cast(Move.GUMGEAR);
            chargedArms &= impact() == GearForm.JET;
            cast(Move.GUMGEAR3);
            s.gearMove = null;
            chargedArms &= impact() == GearForm.PINK;
            s.big = 1;
            chargedArms &= impact() == GearForm.WAVE;
            s.big = 0;
            Haki.set(player, 1);
            cast(Move.GUMSNAKE);
            chargedArms &= impact() == GearForm.RED;
            player.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
            chargedArms &= impact() == -1;
            player.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        }, () -> chargedArms);
        snaked("un simple clic a mains nues touche a neuf blocs, pas avec une epee", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 9.5);
            double range = player.entityInteractionRange(), force = player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE);
            player.attack(a);
            player.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
            gumTicks(1);
            double armed = player.entityInteractionRange();
            player.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            gumTicks(1);
            chargedArms = range > 9.9 && force > 7.4 && armed < 7.6 && player.entityInteractionRange() > 9.9;
            Powers.session(player).readyAt[Move.GUMSNAKE.ordinal()] = 0;
            cast(Move.GUMSNAKE);
            chargedArms &= player.entityInteractionRange() < 4.6;
        }, () -> chargedArms && hurt(a));
        snaked("il bondit vers l'avant, du sol puis en l'air, et ne vole pas", 2, () -> {
            Powers.Session s = Powers.session(player);
            player.setYRot(0);
            player.setOnGround(true);
            gumTicks(SnakeForm.BOUND_WAIT);
            chargedArms = GearForm.hop(player, 1, 0) && player.getDeltaMovement().z > 1 && player.getDeltaMovement().y > 1 && player.getDeltaMovement().y < 1.1;
            player.setOnGround(false);
            gumTicks(SnakeForm.BOUND_WAIT - GearForm.HOP_EARLY - 1);
            chargedArms &= !GearForm.hop(player, 0, 0) && !s.hopSoon;
            gumTicks(GearForm.HOP_EARLY + 1);
            int before = s.hops;
            chargedArms &= GearForm.hop(player, 0, 0) && s.hops == before + 1 && player.getDeltaMovement().z > 1 && Math.abs(player.getDeltaMovement().x) < 0.01;
            while (s.hops < GearForm.HOPS) {
                gumTicks(SnakeForm.BOUND_WAIT);
                chargedArms &= GearForm.hop(player, 0, 1) && player.getDeltaMovement().x > 1;
            }
            gumTicks(SnakeForm.BOUND_WAIT);
            chargedArms &= !GearForm.hop(player, 1, 0);
            player.setOnGround(true);
            gumTicks(1);
            chargedArms &= s.hops == 0;
        }, () -> chargedArms);
        snaked("le poing rebondit sur cinq ennemis, pas six", 90, () -> {
            for (int i = 0; i < 6; i++) mob(EntityType.HUSK, i % 2 == 0 ? 4.5 : -3.5, 6.5 + 3 * i);
            cast(Move.GUMBROKEN);
        }, () -> {
            int dazed = level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(40), e -> hurt(e)).size();
            OnePieceMod.LOGGER.info("[SELFTEST] poing rebondissant : {} touches", dazed);
            return dazed >= 5 && Powers.session(player).snakeArms == 0;
        });
        snaked("les poings de cote touchent tout a dix blocs, rien a douze", 32, () -> { a = mob(EntityType.HUSK, 9.0, 0.5); b = mob(EntityType.HUSK, 0.5, -11.8); cast(Move.GUMSIDES); }, () -> hurt(a) && !hurt(b) && Powers.session(player).gearMove == null);
        snaked("il se teleporte sur les trois plus proches, pas sur le quatrieme", 32, () -> {
            a = mob(EntityType.IRON_GOLEM, 5.5, 5.5);
            b = mob(EntityType.IRON_GOLEM, 0.5, 18.5);
            mob(EntityType.IRON_GOLEM, -5.5, 9.5);
            mob(EntityType.IRON_GOLEM, -2.5, 13.5);
            cast(Move.GUMBLINK);
        }, () -> hurt(a) && !hurt(b) && level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(40), e -> hurt(e)).size() == 3 && player.distanceTo(a) > 6);
        step("Suite : et il revient a sa place", 1, () -> player.moveTo(0.5, 200, 0.5, 0, 0), () -> true);
        snaked("le grand saut se lache plus tot, de trente a cinquante blocs", 12, () -> {
            a = mob(EntityType.HUSK, 2.5, 2.5);
            player.setOnGround(false);
            cast(Move.GUMLEAP);
            for (double high : new double[]{SnakeForm.LEAP_LOW, SnakeForm.LEAP_HIGH}) {
                double up = 0;
                for (double v = SnakeForm.rise(high); v > 0; v = (v - 0.08) * 0.98) up += v;
                chargedArms = Math.abs(up - high) < 0.5 && SnakeForm.rise(high) < 3.9;
                if (!chargedArms) break;
            }
        }, () -> chargedArms && !hurt(a) && Powers.session(player).gearMove == Move.GUMLEAP);
        step("Suite : relache, il part et frappe tout pres", 4, () -> Moves.use(player, Move.GUMLEAP), () -> hurt(a) && Powers.session(player).gearMove == null);
        snaked("les bras fous rebondissent quinze secondes, sans aller a plus de trente blocs", 200, () -> {
            player.teleportTo(level, 0.5, 200, 0.5, 0, 30);
            a = mob(EntityType.IRON_GOLEM, 4.5, 7.5);
            cast(Move.GUMRICOCHET);
        }, () -> {
            var fists = level.getEntitiesOfClass(ShowEntity.class, player.getBoundingBox().inflate(60), e -> e.kind() == ShowEntity.Kind.ARM);
            OnePieceMod.LOGGER.info("[SELFTEST] bras fous : {} bras, au plus a {}, golem {}", fists.size(), fists.stream().mapToDouble(e -> e.distanceTo(player)).max().orElse(-1), a.getHealth());
            return fists.size() == 2 && fists.stream().allMatch(e -> e.distanceTo(player) < 35) && hurt(a);
        });
        step("Suite : puis ils rentrent", 135, () -> { }, () -> Powers.session(player).gearMove == null && Powers.session(player).snakeArms == 0);
        snaked("il esquive les coups directs de qui voit moins loin, pas les fleches", 2, () -> {
            player.setHealth(player.getMaxHealth());
            a = mob(EntityType.HUSK, 0.5, 3.5);
            player.invulnerableTime = 0;
            chargedArms = !player.hurt(level.damageSources().mobAttack(a), 4) && player.getHealth() == player.getMaxHealth();
            var other = net.neoforged.neoforge.common.util.FakePlayerFactory.get(level, new com.mojang.authlib.GameProfile(java.util.UUID.randomUUID(), "voyant"));
            Haki.set(player, 1);
            Haki.set(other, 1);
            chargedArms &= Haki.future(other) == Haki.future(player);
            var event = new net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent(player, new net.neoforged.neoforge.common.damagesource.DamageContainer(level.damageSources().playerAttack(other), 4));
            SnakeForm.foresee(event);
            chargedArms &= !event.isCanceled();
            Haki.set(player, 2);
            SnakeForm.foresee(event);
            chargedArms &= event.isCanceled();
            var arrow = new net.minecraft.world.entity.projectile.Arrow(level, a, new ItemStack(net.minecraft.world.item.Items.ARROW), null);
            var shot = new net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent(player, new net.neoforged.neoforge.common.damagesource.DamageContainer(level.damageSources().arrow(arrow, a), 4));
            SnakeForm.foresee(shot);
            chargedArms &= !shot.isCanceled();
        }, () -> chargedArms);
        snaked("la rafale frappe sans arret", 70, () -> { a = mob(EntityType.IRON_GOLEM, 0.5, 10.5); cast(Move.GUMFLURRY); }, () -> a.getHealth() < a.getMaxHealth() - 25);
        geared("en l'air, dix sauts tres hauts, un par seconde, puis il faut retoucher le sol", 2, () -> {
            Powers.Session s = Powers.session(player);
            player.setYRot(0);
            player.setOnGround(true);
            gumTicks(1);
            chargedArms = !GearForm.hop(player, 0, 0);
            player.setOnGround(false);
            chargedArms &= GearForm.hop(player, 1, 0) && player.getDeltaMovement().y > 1.2 && player.getDeltaMovement().z > 0.4;
            for (int i = 1; i < GearForm.HOPS; i++) {
                gumTicks(GearForm.HOP_WAIT - GearForm.HOP_EARLY - 1);
                chargedArms &= !GearForm.hop(player, 0, 0) && !s.hopSoon;
                gumTicks(GearForm.HOP_EARLY + 1);
                chargedArms &= s.hops == i && GearForm.hop(player, 0, 0);
            }
            gumTicks(GearForm.HOP_WAIT);
            chargedArms &= s.hops == GearForm.HOPS && !GearForm.hop(player, 0, 0);
            player.setOnGround(true);
            gumTicks(1);
            player.setOnGround(false);
            chargedArms &= s.hops == 0 && GearForm.hop(player, 0, 0);
        }, () -> chargedArms && flight() == 0);
        step("Suite : presse un peu trop tot, le saut part des que la seconde est passee", 2, () -> {
            Powers.Session s = Powers.session(player);
            gumTicks(GearForm.HOP_WAIT - 3);
            chargedArms = !GearForm.hop(player, 0, 1) && s.hops == 1;
            gumTicks(3);
            chargedArms &= s.hops == 2 && player.getDeltaMovement().x > 0.4;
            player.setOnGround(true);
        }, () -> chargedArms);
    }


    private static void earth() {
        with(Fruit.TSUCHI, "Terre : le rocher se charge puis part sur la cible", 40, () -> {
            a = mob(EntityType.HUSK, 0.5, 8.5);
            cast(Move.EARTHROCK);
        }, () -> EarthForm.charging(player) && !hurt(a));
        step("Suite : le rocher touche", 40, () -> cast(Move.EARTHROCK), () -> hurt(a) && !EarthForm.charging(player));
        with(Fruit.TSUCHI, "Terre : la vague emporte l'ennemi", 36, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.EARTHWAVE);
        }, () -> hurt(a));
        with(Fruit.TSUCHI, "Terre : l'ecrasement ouvre une fosse puis la ferme", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, 5.5);
            cast(Move.EARTHCRUSH);
        }, () -> hurt(a) && !level.getBlockState(new BlockPos(0, 199, 5)).isAir());
        with(Fruit.TSUCHI, "Terre : le clap ecrase la cible", 36, () -> {
            a = mob(EntityType.HUSK, 0.5, 5.5);
            cast(Move.EARTHCLAP);
        }, () -> hurt(a));
        with(Fruit.TSUCHI, "Terre : l'ecrasement maximal", 70, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.EARTHMAX);
        }, () -> hurt(a));
        with(Fruit.TSUCHI, "Terre : l'arene se dresse a quinze blocs", 20, () -> cast(Move.EARTHARENA),
                () -> !level.getBlockState(new BlockPos(14, 203, 0)).isAir() && !level.getBlockState(new BlockPos(-14, 203, 0)).isAir()
                        && level.getBlockState(new BlockPos(0, 203, 0)).isAir());
        with(Fruit.TSUCHI, "Terre : six cubes arraches puis lances", 110, () -> {
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.EARTHLAND);
        }, () -> hurt(a));
        with(Fruit.TSUCHI, "Terre : chaque amelioration ajoute un cube", 12, () -> {
            Skills.setUpgrade(player, Move.EARTHLAND, Skills.FORCE, 3);
            cast(Move.EARTHLAND);
        }, () -> level.getEntitiesOfClass(ShowEntity.class, new AABB(-14, 190, -14, 14, 215, 14)).stream().filter(e -> e.kind() == ShowEntity.Kind.BOULDER).count() == 9
                && Skills.boost(Move.EARTHLAND) == Skills.Boost.CUBES && Skills.amount(Skills.Boost.CUBES, 3).equals("3"));
        with(Fruit.TSUCHI, "Terre : la force n'est pas comptee deux fois", 2, () -> {
            Skills.setUpgrade(player, Move.EARTHROCK, Skills.FORCE, 5);
            cast(Move.EARTHROCK);
        }, () -> Skills.force(player) == 1F && Math.abs(Skills.scale(player, Move.EARTHROCK) - 2F) < 0.001F);
        step("Recette Terre", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("tsuchi_tsuchi_fruit")).isPresent());
    }


    private static void forestTicks(int n) {
        for (int i = 0; i < n; i++) ForestForm.tick(player, Powers.session(player), false);
    }

    private static void forest() {
        with(Fruit.MORI, "Foret : immobile le jour, on se soigne", 2, () -> {
            level.setDayTime(6000L);
            player.setHealth(10F);
            forestTicks(70);
        }, () -> player.getHealth() >= 12F);
        with(Fruit.MORI, "Foret : la nuit, rien", 2, () -> {
            level.setDayTime(18000L);
            player.setHealth(10F);
            forestTicks(70);
        }, () -> player.getHealth() == 10F);
        with(Fruit.MORI, "Foret : les racines frappent plusieurs fois", 50, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.FORESTROOTS);
        }, () -> hurt(a) && a.getHealth() <= 12F);
        with(Fruit.MORI, "Foret : l'entrave immobilise", 14, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.FORESTBIND);
        }, () -> a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)
                && level.getEntitiesOfClass(ShowEntity.class, new AABB(-4, 190, 2, 4, 215, 10)).stream().anyMatch(e -> e.kind() == ShowEntity.Kind.CAGE));
        with(Fruit.MORI, "Foret : l'arbre geant", 8, () -> cast(Move.FORESTTREE), () -> {
            var scale = player.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.SCALE);
            return Powers.session(player).tree && scale != null && scale.getValue() > 2F
                    && player.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY);
        });
        step("Suite : repasser la technique redonne forme humaine", 4, () -> cast(Move.FORESTTREE), () -> {
            var scale = player.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.SCALE);
            return !Powers.session(player).tree && scale != null && scale.getValue() == 1.0 && !player.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY);
        });
        with(Fruit.MORI, "Foret : les chenes poussent puis frappent", 130, () -> {
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.FORESTOAKS);
        }, () -> hurt(a));
        with(Fruit.MORI, "Foret : chaque amelioration ajoute un arbre", 10, () -> {
            Skills.setUpgrade(player, Move.FORESTOAKS, Skills.FORCE, 2);
            a = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.FORESTOAKS);
        }, () -> level.getEntitiesOfClass(net.minecraft.world.entity.Display.BlockDisplay.class, new AABB(-14, 190, -14, 14, 215, 14)).size() >= 7 * ForestForm.TREE_BLOCKS
                && Skills.boost(Move.FORESTOAKS) == Skills.Boost.TREES);
        with(Fruit.MORI, "Foret : l'arbre du ciel frappe et garde la cible dans un tronc", 75, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 10.5);
            cast(Move.FORESTSKY);
        }, () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)
                && level.getBlockState(new BlockPos(2, 200, 10)).is(Blocks.OAK_LOG));
        with(Fruit.MORI, "Foret : la liane tire vers la cible et frappe", 24, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            cast(Move.FORESTVINE);
        }, () -> hurt(a));
        with(Fruit.MORI, "Foret : la tempete de feuilles blesse autour de soi", 30, () -> {
            a = mob(EntityType.HUSK, 2.5, 0.5);
            cast(Move.FORESTLEAVES);
        }, () -> hurt(a));
        with(Fruit.MORI, "Foret : la graine pousse dans la cible puis la projette", 95, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            cast(Move.FORESTSEED);
        }, () -> hurt(a) && a.getHealth() <= a.getMaxHealth() - 12F);
        with(Fruit.MORI, "Foret : le bosquet soigne et ralentit", 45, () -> {
            player.setHealth(5F);
            a = mob(EntityType.HUSK, 3.5, 0.5);
            cast(Move.FORESTGROVE);
        }, () -> player.getHealth() >= 8F && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)
                && Skills.boost(Move.FORESTGROVE) == Skills.Boost.ZONE);
        step("Recette Foret", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("mori_mori_fruit")).isPresent());
    }

    private static void cast(Move move) {
        if (!Moves.use(player, move)) throw new IllegalStateException("technique refusee : " + move);
    }

    private static StormDragon dragon;

    /** Un dragon pose la, tourne vers +z, avec cette proie. */
    private static StormDragon dragon(double y, double z, LivingEntity prey) {
        dragon = OnePieceMod.STORM_DRAGON.get().create(level);
        dragon.moveTo(0.5, y, z, 0, 0);
        level.addFreshEntity(dragon);
        dragon.setTarget(prey);
        return dragon;
    }

    private static int drops(net.minecraft.world.item.Item item) {
        return level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new AABB(-32, 190, -32, 32, 240, 32), e -> e.getItem().is(item)).stream().mapToInt(e -> e.getItem().getCount()).sum();
    }

    private static void stormDragon() {
        // rien a voir avec le dernier fruit : ces "Suite" ne vont pas avec un essai reduit
        kept = ONLY.isEmpty();
        step("Dragon : 500 points de vie, et frapper son corps le blesse", 4, () -> {
            dragon(200, 8.5, null).setNoAi(true);
            dragon.getParts()[3].hurt(level.damageSources().playerAttack(player), 20);
        }, () -> dragon.getMaxHealth() == 500 && dragon.getHealth() == 480 && dragon.getParts().length == 7 && dragon.getParts()[2].getId() == dragon.getId() + 3
                && level.getEntityOrPart(dragon.getId() + 3) == dragon.getParts()[2] && dragon.getParts()[0].distanceTo(dragon) < 6);
        step("Dragon : le souffle brule ce qui est devant", 74, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7.5);
            dragon(200, 0.5, a).act(StormDragon.BREATH);
        }, () -> a.getHealth() <= a.getMaxHealth() - 10 && a.isOnFire());
        step("Dragon : le souffle ne traverse pas un mur", 74, () -> {
            for (int x = -5; x <= 5; x++) for (int y = 200; y <= 206; y++) level.setBlockAndUpdate(new BlockPos(x, y, 5), Blocks.STONE.defaultBlockState());
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            dragon(200, 0.5, a).act(StormDragon.BREATH);
        }, () -> !hurt(a));
        step("Suite : le mur s'en va", 1, () -> {
            for (int x = -5; x <= 5; x++) for (int y = 200; y <= 206; y++) level.setBlockAndUpdate(new BlockPos(x, y, 5), Blocks.AIR.defaultBlockState());
        }, () -> true);
        step("Dragon : la foudre tombe sur sa proie, sans rien allumer", 92, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 10.5);
            b = mob(EntityType.COW, 4.5, 10.5);
            dragon(202, 0.5, a).act(StormDragon.STORM);
        }, () -> a.getHealth() <= a.getMaxHealth() - 18 && !hurt(b) && BlockPos.betweenClosedStream(-15, 200, -15, 15, 203, 15).noneMatch(p -> level.getBlockState(p).is(Blocks.FIRE)));
        step("Dragon : le pique", 60, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            dragon(210, -15, a).pounce();
        }, () -> a.getHealth() <= a.getMaxHealth() - 12);
        step("Dragon : seul, il se bat tout seul", 330, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            dragon(204, -8, a);
        }, () -> hurt(a) && dragon.isAlive() && dragon.distanceTo(a) < 45);
        step("Dragon : vaincu, il laisse ses ecailles et son coeur", 90, () -> {
            dragon(200, 4.5, null).setNoAi(true);
            dragon.hurt(level.damageSources().playerAttack(player), 5000);
        }, () -> dragon.isRemoved() && drops(OnePieceMod.AZURE_SCALE.get()) >= 4 && drops(OnePieceMod.STORM_HEART.get()) == 1);
        step("Dragon : sauvage, il arrive dans le ciel", 3, () -> dragon = net.lecailloue.onepiece.world.StormLair.summon(level, 0, 0),
                () -> dragon.wild && dragon.isAlive() && dragon.getY() > 215 && !dragon.shouldBeSaved());
        step("Suite : sauvage et sans joueur, il s'en va", 45, () -> {}, () -> dragon.isRemoved());
    }

    /** Quelque chose qui n'arrive que quelques ticks plus tard. */
    private static void later(int ticks, Runnable what) {
        EarthForm.start(level, player, (job, t) -> {
            if (t < ticks) return false;
            what.run();
            return true;
        });
    }

    /** Le fruit du pterosaure : il sort d'un tourbillon de feu, crache et pique. */
    private static void pteroFruit() {
        BooleanSupplier human = () -> !ZoanForm.transformed(player) && flight() == 0 && player.getMaxHealth() == 20 && player.getScale() == 1;
        with(Fruit.PTERO, "Fruit du pterosaure : il sort du tourbillon avec sa taille, ses ailes et cinq coeurs", 32, () -> cast(Move.PTEROFORM),
                () -> PteroForm.is(player) && flight() > 0 && player.getAbilities().flying && player.getMaxHealth() == 30 && player.getHealth() == 30
                        && Math.abs(player.getScale() - 1.8F) < 0.01F && player.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE));
        with(Fruit.PTERO, "Fruit du pterosaure : dans le tourbillon, pas encore d'attaque", 8, () -> cast(Move.PTEROFORM),
                () -> PteroForm.is(player) && player.getScale() == 1 && !Moves.use(player, Move.PTEROBREATH) && !Moves.use(player, Move.PTERODIVE));
        with(Fruit.PTERO, "Fruit du pterosaure : sans la forme, pas d'attaque", 2, () -> { },
                () -> !Moves.use(player, Move.PTEROBREATH) && !Moves.use(player, Move.PTERODIVE));
        with(Fruit.PTERO, "Fruit du pterosaure : repasser la technique redonne le corps d'homme, avec la meme part de vie", 34, () -> {
            cast(Move.PTEROFORM);
            later(30, () -> {
                player.setHealth(15);
                java.util.Arrays.fill(Powers.session(player).readyAt, 0);
                cast(Move.PTEROFORM);
            });
        }, () -> human.getAsBoolean() && player.getHealth() == 10);
        with(Fruit.PTERO, "Fruit du pterosaure : quitter la forme en plein tourbillon ne laisse rien", 34, () -> {
            cast(Move.PTEROFORM);
            later(8, () -> {
                java.util.Arrays.fill(Powers.session(player).readyAt, 0);
                cast(Move.PTEROFORM);
            });
        }, () -> human.getAsBoolean() && player.getHealth() == 20);
        with(Fruit.PTERO, "Fruit du pterosaure : l'eau et le granit marin rendent humain", 34, () -> {
            cast(Move.PTEROFORM);
            later(30, () -> ZoanForm.tick(player, Powers.session(player), true));
        }, human);
        with(Fruit.PTERO, "Fruit du pterosaure : pas la place, pas de pterosaure", 2, () -> level.setBlockAndUpdate(new BlockPos(0, 202, 0), Blocks.STONE.defaultBlockState()), () -> {
            boolean refused = !Moves.use(player, Move.PTEROFORM) && !PteroForm.is(player);
            level.setBlockAndUpdate(new BlockPos(0, 202, 0), Blocks.AIR.defaultBlockState());
            return refused;
        });
        with(Fruit.PTERO, "Fruit du pterosaure : la rafale brule devant, pas derriere", 86, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, -5.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTEROBREATH));
        }, () -> a.getHealth() <= a.getMaxHealth() - 25 && a.isOnFire() && !hurt(b) && Powers.session(player).form == PteroForm.PTERO);
        with(Fruit.PTERO, "Fruit du pterosaure : le pique finit en gerbe de feu, tout autour", 58, () -> {
            a = mob(EntityType.IRON_GOLEM, 3.5, 0.5);
            b = mob(EntityType.HUSK, 0.5, -7.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTERODIVE));
        }, () -> a.getHealth() <= a.getMaxHealth() - 14 && a.isOnFire() && !hurt(b) && Powers.session(player).form == PteroForm.PTERO);
        step("Suite : fruit du pterosaure, recette et numero compris par les clients", 2, () -> {
            int id = Fruit.PTERO.ordinal();
            ClientState.set(-78, id & 31 | id >> 5 << ClientState.FRUIT_HIGH | PteroForm.DIVE << ClientState.FORM_SHIFT);
        }, () -> level.getRecipeManager().byKey(OnePieceMod.id("ptero_ptero_fruit")).isPresent()
                && ClientState.fruit(-78) == Fruit.PTERO && ClientState.ptero(-78) == PteroForm.DIVE && ClientState.zoan(-78) && !ClientState.has(-78, ClientState.GHOST));
        pteroWild();
    }

    private static boolean gone(ShowEntity.Kind kind) { return level.getEntitiesOfClass(ShowEntity.class, player.getBoundingBox().inflate(60), e -> e.kind() == kind).isEmpty(); }

    /** Les grandes attaques du pterosaure. Le faux joueur ne bouge pas tout seul : on le pose la ou il doit etre. */
    private static void pteroWild() {
        BooleanSupplier back = () -> Powers.session(player).form == PteroForm.PTERO;
        with(Fruit.PTERO, "Pterosaure : sans la forme, aucune grande attaque", 2, () -> { }, () -> {
            for (Move move : new Move[]{Move.PTEROBLADES, Move.PTEROGRAB, Move.PTEROEMBERS, Move.PTEROTWISTER, Move.PTEROFLOCK, Move.PTEROVOLCANO}) if (Moves.use(player, move)) return false;
            return Skills.order(Fruit.PTERO).size() == 9;
        });
        with(Fruit.PTERO, "Pterosaure : les deux lames traversent toute la ligne et brulent", 54, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, 11.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTEROBLADES));
        }, () -> a.getHealth() <= a.getMaxHealth() - 20 && a.isOnFire() && hurt(b) && back.getAsBoolean());
        with(Fruit.PTERO, "Pterosaure : les serres saisissent, emportent, puis lachent", 66, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 2.5);
            b = mob(EntityType.HUSK, 0.5, -9.5);
            cast(Move.PTEROFORM);
            later(27, () -> player.moveTo(0.5, 202, 0.5, 0, 30));
            later(29, () -> cast(Move.PTEROGRAB));
        }, () -> a.getHealth() <= a.getMaxHealth() - 26 && Math.abs(a.getZ() - 0.5) < 0.2 && !hurt(b) && back.getAsBoolean());
        with(Fruit.PTERO, "Pterosaure : personne a saisir, pas de technique perdue", 32, () -> {
            cast(Move.PTEROFORM);
            later(28, () -> chargedArms = !Moves.use(player, Move.PTEROGRAB));
        }, () -> chargedArms && Powers.session(player).readyAt[Move.PTEROGRAB.ordinal()] == 0);
        with(Fruit.PTERO, "Pterosaure : la pluie de braises tombe sous lui", 90, () -> {
            a = mob(EntityType.RAVAGER, 2.5, 2.5);
            cast(Move.PTEROFORM);
            later(27, () -> player.moveTo(0.5, 211, 0.5, 0, 0));
            later(28, () -> cast(Move.PTEROEMBERS));
        }, () -> a.getHealth() <= a.getMaxHealth() - 10 && a.isOnFire() && back.getAsBoolean());
        with(Fruit.PTERO, "Pterosaure : la tornade avance et brule, puis s'eteint", 160, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            b = mob(EntityType.HUSK, 0.5, -9.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTEROTWISTER));
        }, () -> a.getHealth() <= a.getMaxHealth() - 6 && !hurt(b) && gone(ShowEntity.Kind.TORNADO) && back.getAsBoolean());
        with(Fruit.PTERO, "Pterosaure : la nuee trouve ses proies toute seule", 80, () -> {
            a = mob(EntityType.RAVAGER, 4.5, 9.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTEROFLOCK));
        }, () -> a.getHealth() <= a.getMaxHealth() - 20 && a.isOnFire() && back.getAsBoolean());
        with(Fruit.PTERO, "Pterosaure : le volcan sort sous l'ennemi vise, crache, puis rentre sous terre", 200, () -> {
            a = mob(EntityType.RAVAGER, 0.5, 11.5);
            cast(Move.PTEROFORM);
            later(28, () -> cast(Move.PTEROVOLCANO));
        }, () -> a.getHealth() <= a.getMaxHealth() - 14 && gone(ShowEntity.Kind.VOLCANO) && level.getBlockState(new BlockPos(0, 199, 11)).is(Blocks.STONE) && back.getAsBoolean());
        step("Suite : pterosaure, les nouveaux gestes compris par les clients", 2, () -> {
            for (int form : new int[]{PteroForm.GUST, PteroForm.CALL}) ClientState.set(-70 - form, Fruit.PTERO.ordinal() & 31 | Fruit.PTERO.ordinal() >> 5 << ClientState.FRUIT_HIGH | form << ClientState.FORM_SHIFT);
        }, () -> ClientState.ptero(-70 - PteroForm.GUST) == PteroForm.GUST && ClientState.zoan(-70 - PteroForm.GUST) && ClientState.ptero(-70 - PteroForm.CALL) == PteroForm.CALL && !ClientState.has(-70 - PteroForm.CALL, ClientState.GHOST) && ClientState.gum(-70 - PteroForm.CALL) == 0);
    }

    /** Les grandes attaques du predateur jurassique. */
    private static void juraWild() {
        BooleanSupplier back = () -> Powers.session(player).form == JuraForm.BEAST;
        with(Fruit.JURA, "Predateur jurassique : sans la forme, aucune grande attaque", 2, () -> { }, () -> {
            for (Move move : new Move[]{Move.JURAROAR, Move.JURACLAW, Move.JURAQUAKE, Move.JURACAGE, Move.JURAPACK, Move.JURAMETEOR}) if (Moves.use(player, move)) return false;
            return Skills.order(Fruit.JURA).size() == 10;
        });
        with(Fruit.JURA, "Predateur jurassique : le rugissement frappe devant, et fait peur", 88, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7.5);
            b = mob(EntityType.HUSK, 0.5, -6.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURAROAR));
        }, () -> a.getHealth() <= a.getMaxHealth() - 9 && HoroForm.fears(player, a) && !hurt(b) && !HoroForm.fears(player, b) && back.getAsBoolean());
        with(Fruit.JURA, "Predateur jurassique : les trois griffes traversent toute la ligne", 80, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURACLAW));
        }, () -> a.getHealth() <= a.getMaxHealth() - 18 && hurt(b) && back.getAsBoolean());
        with(Fruit.JURA, "Predateur jurassique : le seisme frappe tout autour sans casser le sol", 92, () -> {
            a = mob(EntityType.IRON_GOLEM, 4.5, 0.5);
            b = mob(EntityType.HUSK, 0.5, 12.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURAQUAKE));
        }, () -> a.getHealth() <= a.getMaxHealth() - 14 && !hurt(b) && level.getBlockState(new BlockPos(2, 199, 2)).is(Blocks.STONE) && back.getAsBoolean());
        with(Fruit.JURA, "Predateur jurassique : la cage retient et mord ceux qui sont dedans", 100, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            b = mob(EntityType.HUSK, 7.5, 9.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURACAGE));
        }, () -> a.getHealth() <= a.getMaxHealth() - 11 && a.hasEffect(SLOW) && !hurt(b) && !gone(ShowEntity.Kind.FOSSIL) && back.getAsBoolean());
        step("Suite : la cage se brise toute seule", 110, () -> { }, () -> gone(ShowEntity.Kind.FOSSIL));
        with(Fruit.JURA, "Predateur jurassique : la meute court mordre les monstres", 130, () -> {
            a = mob(EntityType.RAVAGER, 3.5, 7.5);
            b = mob(EntityType.COW, -4.5, 3.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURAPACK));
        }, () -> a.getHealth() <= a.getMaxHealth() - 18 && !hurt(b) && !gone(ShowEntity.Kind.RAPTOR) && back.getAsBoolean());
        step("Suite : la meute disparait", 125, () -> { }, () -> gone(ShowEntity.Kind.RAPTOR));
        with(Fruit.JURA, "Predateur jurassique : la meteorite tombe sur l'ennemi vise et creuse un cratere", 98, () -> {
            a = mob(EntityType.RAVAGER, 0.5, 11.5);
            b = mob(EntityType.HUSK, 0.5, -9.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURAMETEOR));
        }, () -> a.getHealth() <= a.getMaxHealth() - 35 && a.isOnFire() && !hurt(b) && level.getBlockState(new BlockPos(0, 199, 11)).isAir() && level.getBlockState(new BlockPos(0, 199, 4)).is(Blocks.STONE) && back.getAsBoolean());
        step("Suite : predateur jurassique, les nouveaux gestes compris par les clients", 2, () -> {
            for (int form : new int[]{JuraForm.LAND, JuraForm.SKY}) ClientState.set(-60 - form, Fruit.JURA.ordinal() & 31 | Fruit.JURA.ordinal() >> 5 << ClientState.FRUIT_HIGH | form << ClientState.FORM_SHIFT);
        }, () -> ClientState.jura(-60 - JuraForm.LAND) == JuraForm.LAND && ClientState.zoan(-60 - JuraForm.LAND) && ClientState.jura(-60 - JuraForm.SKY) == JuraForm.SKY && !ClientState.has(-60 - JuraForm.SKY, ClientState.GHOST));
    }

    /** Le fruit du predateur jurassique : le tourbillon vert, la bete, et ses trois attaques. */
    private static void juraFruit() {
        BooleanSupplier human = () -> !ZoanForm.transformed(player) && player.getMaxHealth() == 20 && player.getScale() == 1 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.STEP_HEIGHT) < 1;
        Runnable again = () -> {
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.JURAFORM);
        };
        double[] pace = {0};
        with(Fruit.JURA, "Predateur jurassique : presque deux fois plus grand, huit coeurs de plus, et bien plus rapide", 68, () -> {
            pace[0] = player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
            cast(Move.JURAFORM);
        }, () -> JuraForm.is(player) && Math.abs(player.getScale() - 1.95F) < 0.01F && player.getMaxHealth() == 36 && player.getHealth() == 36 && player.getArmorValue() >= 8
                // le faux joueur ne vieillit pas : la lenteur du tourbillon doit etre retiree a la main
                && (player.removeEffect(SLOW) || true) && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED) > pace[0] * 1.5);
        with(Fruit.JURA, "Predateur jurassique : dans le tourbillon, encore un homme et pas d'attaque", 10, () -> cast(Move.JURAFORM),
                () -> JuraForm.is(player) && player.getScale() == 1 && !Moves.use(player, Move.JURABITE) && !Moves.use(player, Move.JURACHARGE));
        with(Fruit.JURA, "Predateur jurassique : sans la forme, pas d'attaque", 2, () -> { },
                () -> !Moves.use(player, Move.JURABITE) && !Moves.use(player, Move.JURATAIL) && !Moves.use(player, Move.JURACHARGE));
        with(Fruit.JURA, "Predateur jurassique : repasser la technique redonne le corps d'homme, avec la meme part de vie", 58, () -> {
            cast(Move.JURAFORM);
            later(50, () -> {
                player.setHealth(18);
                again.run();
            });
        }, () -> human.getAsBoolean() && player.getHealth() == 10);
        with(Fruit.JURA, "Predateur jurassique : quitter la forme pendant qu'il grandit ne laisse rien", 56, () -> {
            cast(Move.JURAFORM);
            later(39, again);
        }, () -> human.getAsBoolean() && player.getHealth() == 20);
        with(Fruit.JURA, "Predateur jurassique : l'eau profonde et le granit marin rendent humain", 58, () -> {
            cast(Move.JURAFORM);
            later(50, () -> ZoanForm.tick(player, Powers.session(player), true));
        }, human);
        with(Fruit.JURA, "Predateur jurassique : pas la place, pas de forme", 2, () -> level.setBlockAndUpdate(new BlockPos(0, 203, 0), Blocks.STONE.defaultBlockState()), () -> {
            boolean refused = !Moves.use(player, Move.JURAFORM) && !JuraForm.is(player);
            level.setBlockAndUpdate(new BlockPos(0, 203, 0), Blocks.AIR.defaultBlockState());
            return refused;
        });
        with(Fruit.JURA, "Predateur jurassique : la morsure prend ce qui est devant, pas derriere, et le soigne", 72, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4);
            b = mob(EntityType.HUSK, 0.5, -3.5);
            cast(Move.JURAFORM);
            later(48, () -> {
                player.setHealth(20);
                cast(Move.JURABITE);
            });
        }, () -> a.getHealth() <= a.getMaxHealth() - 24 && a.hasEffect(SLOW) && !hurt(b) && player.getHealth() >= 23 && Powers.session(player).form == JuraForm.BEAST);
        with(Fruit.JURA, "Predateur jurassique : la queue fauche tout autour, une seule fois", 72, () -> {
            a = mob(EntityType.IRON_GOLEM, 3.5, -3.5);
            b = mob(EntityType.HUSK, 0.5, 9.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURATAIL));
        }, () -> a.getHealth() <= a.getMaxHealth() - 13 && a.getHealth() > a.getMaxHealth() - 26 && !hurt(b) && Powers.session(player).form == JuraForm.BEAST);
        with(Fruit.JURA, "Predateur jurassique : la charge renverse ce qui est devant", 88, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 3);
            b = mob(EntityType.HUSK, 0.5, -5.5);
            cast(Move.JURAFORM);
            later(48, () -> cast(Move.JURACHARGE));
        }, () -> a.getHealth() <= a.getMaxHealth() - 15 && !hurt(b) && Powers.session(player).form == JuraForm.BEAST);
        step("Suite : predateur jurassique, recette et numero compris par les clients", 2, () -> {
            int id = Fruit.JURA.ordinal();
            ClientState.set(-80, id & 31 | id >> 5 << ClientState.FRUIT_HIGH | JuraForm.CHARGE << ClientState.FORM_SHIFT);
        }, () -> level.getRecipeManager().byKey(OnePieceMod.id("jura_jura_fruit")).isPresent()
                && ClientState.fruit(-80) == Fruit.JURA && ClientState.jura(-80) == JuraForm.CHARGE && ClientState.zoan(-80) && ClientState.solar(-80) == 0 && !ClientState.has(-80, ClientState.GHOST));
        juraWild();
    }

    /** La regle "fruits libres" : la commande debloque tout et leve les conditions ; coupee, chacun retrouve ce qu'il avait. */
    private static void freeRule() {
        Runnable on = () -> level.getServer().getCommands().performPrefixedCommand(level.getServer().createCommandSourceStack().withSuppressedOutput(), "fruit libre on"),
                off = () -> level.getServer().getCommands().performPrefixedCommand(level.getServer().createCommandSourceStack().withSuppressedOutput(), "fruit libre off"),
                flip = () -> level.getServer().getCommands().performPrefixedCommand(level.getServer().createCommandSourceStack().withSuppressedOutput(), "fruit libre");
        with(Fruit.GOMU, "Fruits libres : la commande debloque tout ; coupee, on retrouve ce qu'on avait", 2, () -> {
            Skills.set(player, Fruit.GOMU, 2);
            chargedArms = !Skills.has(player, Move.GUMSNAKE) && !Moves.use(player, Move.GUMSNAKE);
            on.run();
            chargedArms &= Skills.has(player, Move.GUMSNAKE) && Skills.count(player, Fruit.MERA) == Skills.order(Fruit.MERA).size();
            Powers.setFruit(player, Fruit.PTERO);
            chargedArms &= Skills.has(player, Move.PTEROVOLCANO);
            Powers.setFruit(player, Fruit.GOMU);
            off.run();
            chargedArms &= Skills.count(player, Fruit.GOMU) == 2;
            flip.run();
        }, () -> chargedArms && FreeRule.on(player) && Skills.count(player, Fruit.GOMU) == Skills.order(Fruit.GOMU).size());
        with(Fruit.GOMU, "Fruits libres : la seconde forme sans s'etre servi des cinq techniques", 2, () -> {
            chargedArms = !Moves.use(player, Move.GUMGEAR);
            on.run();
            cast(Move.GUMGEAR);
        }, () -> chargedArms && Powers.session(player).gear == 1);
        with(Fruit.GOMU, "Fruits libres : la troisieme forme et la Fulgurance directement", 2, () -> {
            on.run();
            cast(Move.GUMSNAKE);
            chargedArms = Powers.session(player).snake;
            cast(Move.GUMGEAR3);
        }, () -> chargedArms && Powers.session(player).gear == 2 && !Powers.session(player).snake);
        with(Fruit.GOMU, "Fruits libres : une technique de la troisieme forme la prend toute seule, puis part", GearForm.CHANGE + 34, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4.5);
            on.run();
            cast(Move.GUMVOLLEY);
        }, () -> Powers.session(player).gear == 2 && hurt(a));
        with(Fruit.NEKO, "Fruits libres : la morsure du leopard prend la forme bete", 14, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 2.5);
            on.run();
            cast(Move.NEKOBITE);
        }, () -> Powers.session(player).form == NekoForm.BEAST && Powers.session(player).readyAt[Move.NEKOBITE.ordinal()] > 0);
        with(Fruit.JURA, "Fruits libres : mordre en etant homme : il se change d'abord", 80, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4);
            on.run();
            cast(Move.JURABITE);
        }, () -> JuraForm.is(player) && a.getHealth() <= a.getMaxHealth() - 20);
        with(Fruit.PTERO, "Fruits libres : le pterosaure aussi", 60, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 7.5);
            on.run();
            cast(Move.PTEROBLADES);
        }, () -> PteroForm.is(player) && a.getHealth() <= a.getMaxHealth() - 20);
        with(Fruit.SOLAR, "Fruits libres : le titan solaire aussi", 130, () -> {
            on.run();
            cast(Move.SOLARWAVE);
        }, () -> SolarForm.is(player) && Powers.session(player).readyAt[Move.SOLARWAVE.ordinal()] > 0);
        with(Fruit.DRAGON, "Fruits libres : le dragon aussi", 20, () -> {
            on.run();
            cast(Move.DRAGONBREATH);
        }, () -> DragonForm.is(player) && Powers.session(player).readyAt[Move.DRAGONBREATH.ordinal()] > 0);
        with(Fruit.JIKI, "Fruits libres : le poing du Titan assemble d'abord le Titan", 60, () -> {
            on.run();
            cast(Move.TITANSTRIKE);
            // le faux joueur ne vieillit pas : le temps du Titan passe a la main
            later(20, () -> Powers.session(player).titanTicks = 400);
        }, () -> TitanForm.is(player) && Powers.session(player).readyAt[Move.TITANSTRIKE.ordinal()] > 0);
        with(Fruit.OPE, "Fruits libres : la Room s'ouvre toute seule", 12, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 4.5);
            on.run();
            cast(Move.AMPUTATE);
        }, () -> hurt(a) && Powers.session(player).room != null);
        with(Fruit.LUNE, "Fruits libres : la lune en plein jour, sans epee et sans attendre qu'elle soit pleine", 16, () -> {
            night(false);
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            on.run();
            cast(Move.MOONSLASH);
            chargedArms = Moves.use(player, Move.BLOODMOON);
        }, () -> chargedArms && hurt(a));
        with(Fruit.YUKI, "Fruits libres : des soldats et des armes sans un flocon autour", 2, () -> {
            chargedArms = !Moves.use(player, Move.SNOWMEN);
            on.run();
            cast(Move.SNOWMEN);
            cast(Move.SNOWGEAR);
        }, () -> chargedArms && !Powers.session(player).snowmen.isEmpty());
    }

    /** Le fruit du titan solaire : la colonne de lumiere, le colosse, et ses quatre attaques. */
    private static void solarFruit() {
        BooleanSupplier human = () -> !ZoanForm.transformed(player) && player.getMaxHealth() == 20 && player.getScale() == 1 && player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.STEP_HEIGHT) < 1;
        Runnable again = () -> {
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.SOLARFORM);
        };
        with(Fruit.SOLAR, "Fruit du titan solaire : un colosse 4,6 fois plus grand, avec vingt coeurs de plus", 66, () -> cast(Move.SOLARFORM),
                () -> SolarForm.is(player) && Math.abs(player.getScale() - 4.6F) < 0.01F && player.getMaxHealth() == 60 && player.getHealth() == 60 && player.getArmorValue() >= 14 && player.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE));
        with(Fruit.SOLAR, "Fruit du titan solaire : dans la colonne de lumiere, encore un homme et pas d'attaque", 8, () -> cast(Move.SOLARFORM),
                () -> SolarForm.is(player) && player.getScale() == 1 && !Moves.use(player, Move.SOLARPALM) && !Moves.use(player, Move.SOLARGUARD));
        with(Fruit.SOLAR, "Fruit du titan solaire : sans la forme, pas d'attaque", 2, () -> { },
                () -> !Moves.use(player, Move.SOLARPALM) && !Moves.use(player, Move.SOLARWAVE) && !Moves.use(player, Move.SOLARPUNCH) && !Moves.use(player, Move.SOLARGUARD));
        with(Fruit.SOLAR, "Fruit du titan solaire : repasser la technique redonne le corps d'homme, avec la meme part de vie", 50, () -> {
            cast(Move.SOLARFORM);
            later(44, () -> {
                player.setHealth(30);
                again.run();
            });
        }, () -> human.getAsBoolean() && player.getHealth() == 10);
        with(Fruit.SOLAR, "Fruit du titan solaire : quitter la forme dans la colonne ne laisse rien", 44, () -> {
            cast(Move.SOLARFORM);
            later(8, again);
        }, () -> human.getAsBoolean() && player.getHealth() == 20);
        with(Fruit.SOLAR, "Fruit du titan solaire : quitter la forme pendant qu'il grandit ne laisse rien", 48, () -> {
            cast(Move.SOLARFORM);
            later(32, again);
        }, () -> human.getAsBoolean() && player.getHealth() == 20);
        with(Fruit.SOLAR, "Fruit du titan solaire : l'eau profonde et le granit marin rendent humain", 50, () -> {
            cast(Move.SOLARFORM);
            later(44, () -> ZoanForm.tick(player, Powers.session(player), true));
        }, human);
        with(Fruit.SOLAR, "Fruit du titan solaire : pas la place, pas de titan", 2, () -> level.setBlockAndUpdate(new BlockPos(0, 207, 0), Blocks.STONE.defaultBlockState()), () -> {
            boolean refused = !Moves.use(player, Move.SOLARFORM) && !SolarForm.is(player);
            level.setBlockAndUpdate(new BlockPos(0, 207, 0), Blocks.AIR.defaultBlockState());
            return refused;
        });
        with(Fruit.SOLAR, "Fruit du titan solaire : la paume repousse et brule devant, pas derriere", 104, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 8.5);
            b = mob(EntityType.HUSK, 0.5, -6.5);
            cast(Move.SOLARFORM);
            later(42, () -> cast(Move.SOLARPALM));
        }, () -> a.getHealth() <= a.getMaxHealth() - 16 && a.getDeltaMovement().z > 0.1 && !hurt(b) && Powers.session(player).form == SolarForm.TITAN);
        with(Fruit.SOLAR, "Fruit du titan solaire : la frappe tombe la ou il regarde", 92, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 6.5);
            b = mob(EntityType.HUSK, 0.5, -6.5);
            cast(Move.SOLARFORM);
            later(42, () -> {
                player.setXRot(45);
                cast(Move.SOLARPUNCH);
            });
        }, () -> a.getHealth() <= a.getMaxHealth() - 26 && !hurt(b) && Powers.session(player).form == SolarForm.TITAN);
        with(Fruit.SOLAR, "Fruit du titan solaire : l'onde de choc touche tout autour, une seule fois", 100, () -> {
            a = mob(EntityType.IRON_GOLEM, 5.5, -4.5);
            b = mob(EntityType.HUSK, 0.5, 14.5);
            cast(Move.SOLARFORM);
            later(42, () -> cast(Move.SOLARWAVE));
        }, () -> a.getHealth() <= a.getMaxHealth() - 14 && a.getHealth() > a.getMaxHealth() - 28 && !hurt(b) && Powers.session(player).form == SolarForm.TITAN);
        boolean[] seen = new boolean[3];
        with(Fruit.SOLAR, "Fruit du titan solaire : sous le dome, rien ne blesse, les monstres sont repousses et les fleches repartent", 190, () -> {
            java.util.Arrays.fill(seen, false);
            b = mob(EntityType.HUSK, 3.5, 0.5);
            cast(Move.SOLARFORM);
            later(42, () -> cast(Move.SOLARGUARD));
            later(64, () -> {
                a = mob(EntityType.ZOMBIE, 0.5, 14.5);
                var arrow = new net.minecraft.world.entity.projectile.Arrow(level, a, new ItemStack(Items.ARROW), null);
                arrow.setPos(0.5, 203, 6);
                arrow.setNoGravity(true);
                arrow.setDeltaMovement(0, 0, -0.6);
                level.addFreshEntity(arrow);
                later(4, () -> {
                    seen[0] = arrow.getDeltaMovement().z > 0;
                    seen[1] = Powers.adjustDamage(player, level.damageSources().mobAttack(a), 10, 0.5F) == 0 && Powers.adjustDamage(player, level.damageSources().fellOutOfWorld(), 10, 0.5F) == 10;
                    seen[2] = b.getDeltaMovement().x > 0.3 && !hurt(b);
                });
            });
        }, () -> seen[0] && seen[1] && seen[2] && Powers.session(player).form == SolarForm.TITAN && Powers.adjustDamage(player, level.damageSources().mobAttack(b), 10, 0.5F) == 10);
        step("Suite : fruit du titan solaire, recette et numero compris par les clients", 2, () -> {
            int id = Fruit.SOLAR.ordinal();
            ClientState.set(-79, id & 31 | id >> 5 << ClientState.FRUIT_HIGH | SolarForm.GUARD << ClientState.FORM_SHIFT);
        }, () -> level.getRecipeManager().byKey(OnePieceMod.id("solar_solar_fruit")).isPresent()
                && ClientState.fruit(-79) == Fruit.SOLAR && ClientState.solar(-79) == SolarForm.GUARD && ClientState.zoan(-79) && ClientState.gum(-79) == 0 && !ClientState.has(-79, ClientState.GHOST));
    }

    /** Le fruit du dragon : la forme animale est le boss, avec ses attaques. */
    private static void dragonFruit() {
        with(Fruit.DRAGON, "Fruit du dragon : la forme donne le vol, la taille et dix coeurs", 6, () -> cast(Move.DRAGONFORM),
                () -> DragonForm.is(player) && flight() > 0 && player.getMaxHealth() == 40 && player.getHealth() == 40 && player.getScale() == 3
                        && player.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE));
        with(Fruit.DRAGON, "Fruit du dragon : sans la forme, pas d'attaque", 2, () -> { },
                () -> !Moves.use(player, Move.DRAGONBREATH) && !Moves.use(player, Move.DRAGONDIVE) && !Moves.use(player, Move.DRAGONSTORM));
        with(Fruit.DRAGON, "Fruit du dragon : repasser la technique redonne le corps d'homme, avec la meme part de vie", 2, () -> {
            cast(Move.DRAGONFORM);
            player.setHealth(20);
            java.util.Arrays.fill(Powers.session(player).readyAt, 0);
            cast(Move.DRAGONFORM);
        }, () -> !ZoanForm.transformed(player) && flight() == 0 && player.getMaxHealth() == 20 && player.getHealth() == 10 && player.getScale() == 1);
        with(Fruit.DRAGON, "Fruit du dragon : l'eau et le granit marin rendent humain", 2, () -> {
            cast(Move.DRAGONFORM);
            ZoanForm.tick(player, Powers.session(player), true);
        }, () -> !ZoanForm.transformed(player) && flight() == 0 && player.getMaxHealth() == 20);
        with(Fruit.DRAGON, "Fruit du dragon : perdre le fruit retire tout", 2, () -> {
            cast(Move.DRAGONFORM);
            Powers.setFruit(player, Fruit.BARA);
        }, () -> Powers.session(player).form == 0 && flight() == 0 && player.getMaxHealth() == 20 && player.getScale() == 1);
        with(Fruit.DRAGON, "Fruit du dragon : pas la place, pas de dragon", 2, () -> level.setBlockAndUpdate(new BlockPos(0, 204, 0), Blocks.STONE.defaultBlockState()), () -> {
            boolean refused = !Moves.use(player, Move.DRAGONFORM) && !DragonForm.is(player);
            level.setBlockAndUpdate(new BlockPos(0, 204, 0), Blocks.AIR.defaultBlockState());
            return refused;
        });
        with(Fruit.DRAGON, "Fruit du dragon : le souffle brule devant, pas derriere", 64, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            b = mob(EntityType.HUSK, 0.5, -7.5);
            cast(Move.DRAGONFORM);
            cast(Move.DRAGONBREATH);
        }, () -> a.getHealth() <= a.getMaxHealth() - 20 && a.isOnFire() && !hurt(b) && Powers.session(player).form == DragonForm.DRAGON);
        with(Fruit.DRAGON, "Fruit du dragon : la foudre cherche les ennemis, sans rien allumer", 64, () -> {
            a = mob(EntityType.IRON_GOLEM, 8.5, 6.5);
            b = mob(EntityType.IRON_GOLEM, -7.5, -9.5);
            cast(Move.DRAGONFORM);
            cast(Move.DRAGONSTORM);
        }, () -> a.getHealth() <= a.getMaxHealth() - 24 && b.getHealth() <= b.getMaxHealth() - 24
                && BlockPos.betweenClosedStream(-15, 200, -15, 15, 203, 15).noneMatch(p -> level.getBlockState(p).is(Blocks.FIRE)));
        with(Fruit.DRAGON, "Fruit du dragon : le pique file et renverse", 6, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 3.5);
            cast(Move.DRAGONFORM);
            cast(Move.DRAGONDIVE);
        }, () -> a.getHealth() <= a.getMaxHealth() - 11 && player.getDeltaMovement().z > 1.5);
        with(Fruit.DRAGON, "Fruit du dragon : redevenir humain arrete l'attaque", 30, () -> {
            a = mob(EntityType.IRON_GOLEM, 0.5, 9.5);
            cast(Move.DRAGONFORM);
            cast(Move.DRAGONBREATH);
            Powers.session(player).form = DragonForm.HUMAN;
            ZoanForm.cleanup(player);
        }, () -> !hurt(a) && Powers.session(player).form == DragonForm.HUMAN);
        step("Fruit du dragon : recette, et numero compris par les clients", 2, () -> {
            int id = Fruit.DRAGON.ordinal();
            ClientState.set(-77, id & 31 | id >> 5 << ClientState.FRUIT_HIGH | DragonForm.STORM << ClientState.FORM_SHIFT);
        }, () -> level.getRecipeManager().byKey(OnePieceMod.id("dragon_dragon_fruit")).isPresent()
                && ClientState.fruit(-77) == Fruit.DRAGON && ClientState.dragon(-77) == DragonForm.STORM && ClientState.zoan(-77) && !ClientState.has(-77, ClientState.GHOST));
    }

    private static void surgery() {
        with(Fruit.OPE, "Sans Room, pas d'operation", 2, () -> a = mob(EntityType.HUSK, 0.5, 4.5),
                () -> !Moves.use(player, Move.GAMMA_KNIFE));
        with(Fruit.OPE, "Room : s'ouvre puis se referme", 2, () -> cast(Move.ROOM), () -> {
            boolean open = OpeEntity.inRoom(player, player.position());
            OpeEntity.room(player);
            return open && !OpeEntity.inRoom(player, player.position());
        });
        with(Fruit.OPE, "Takt : souleve puis ecrase", 34, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            cast(Move.ROOM);
            cast(Move.TAKT);
        }, () -> hurt(a));
        with(Fruit.OPE, "Amputate", 3, () -> {
            a = mob(EntityType.HUSK, 4.5, -4.5);
            cast(Move.ROOM);
            cast(Move.AMPUTATE);
        }, () -> hurt(a));
        with(Fruit.OPE, "Mes : le coeur", 65, () -> {
            a = mob(EntityType.HUSK, 0.5, 8.5);
            cast(Move.ROOM);
            cast(Move.MES);
        }, () -> !a.isAlive() || a.getHealth() <= 4);
        with(Fruit.OPE, "Gamma Knife", 3, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            cast(Move.ROOM);
            cast(Move.GAMMA_KNIFE);
        }, () -> !a.isAlive() || a.getHealth() <= 2);
        with(Fruit.SUNA, "Desert Spada", 14, () -> { a = mob(EntityType.HUSK, 0.5, 8.5); cast(Move.SPADA); }, () -> hurt(a));
        with(Fruit.SUNA, "Sables : la tempete emporte", 40, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.SABLES); },
                () -> !a.isAlive() || hurt(a));
        with(Fruit.SUNA, "Girasole : le gouffre", 30, () -> { a = mob(EntityType.HUSK, 0.5, 12.5); cast(Move.GIRASOLE); },
                () -> level.getEntitiesOfClass(SunaEntity.class, player.getBoundingBox().inflate(64)).size() > 0);
        with(Fruit.SUNA, "Grande Espada", 16, () -> { a = mob(EntityType.HUSK, 0.5, 10.5); cast(Move.GRANDE_ESPADA); },
                () -> !a.isAlive() || hurt(a));
        with(Fruit.SUNA, "Ground Death : boit et soigne", 8, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            player.setHealth(6);
            cast(Move.GROUND_DEATH);
        }, () -> hurt(a) && player.getHealth() > 6);
        step("Recettes Ope et Suna", 2, () -> {}, () -> java.util.List.of("ope_ope_fruit", "suna_suna_fruit", "yuki_yuki_fruit").stream()
                .allMatch(name -> level.getRecipeManager().byKey(OnePieceMod.id(name)).isPresent()));
        snow();
        moon();
        neko();
        gum();
        gumFists();
        earth();
        forest();
        zoan();
        poison();
        wax();
        slip();
        horo();
        stormDragon();
        dragonFruit();
        pteroFruit();
        solarFruit();
        juraFruit();
        freeRule();
        lasting();
    }


    private static void steps() {
        step("Manger le fruit", 2, () -> {
            Powers.setFruit(player, Fruit.NONE);
            OnePieceMod.BARA_FRUIT.get().finishUsingItem(new ItemStack(OnePieceMod.BARA_FRUIT.get()), level, player);
        }, () -> Powers.fruit(player) == Fruit.BARA);
        step("Recettes chargees", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("bara_bara_fruit")).isPresent()
                && level.getRecipeManager().byKey(OnePieceMod.id("kairoseki_block")).isPresent());
        step("Bara Bara Ho", 30, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.HO); }, () -> hurt(a));
        step("Chi wo Hau (main rampante)", 30, () -> { a = mob(EntityType.HUSK, 1.5, 7.5); cast(Move.CRAWL); },
                () -> hurt(a) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        step("Bara Bara Senbei", 40, () -> { a = mob(EntityType.HUSK, 0.5, 5.5); cast(Move.SENBEI); }, () -> hurt(a));
        step("Bara Bara Festival (2 cibles)", 90, () -> {
            a = mob(EntityType.HUSK, 0.5, 3.5);
            b = mob(EntityType.HUSK, 0.5, -2.5);
            cast(Move.FESTIVAL);
        }, () -> hurt(a) && hurt(b));
        step("Dai Circus", 90, () -> { a = mob(EntityType.HUSK, 0.5, 6.5); cast(Move.CIRCUS); },
                () -> hurt(a) && Math.abs(a.getY() - 200) < 0.2);
        step("Desarmement", 30, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            a.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
            cast(Move.DISARM);
        }, () -> a.getMainHandItem().isEmpty()
                && !level.getEntitiesOfClass(ItemEntity.class, a.getBoundingBox().inflate(8), i -> i.getItem().is(Items.IRON_SWORD)).isEmpty());
        step("Esquive", 2, () -> cast(Move.DODGE), () -> Powers.session(player).invulnerableTicks > 0 && player.getDeltaMovement().z < -0.5);
        step("Voiture", 2, () -> cast(Move.CAR), () -> {
            boolean on = Powers.session(player).car;
            Powers.stopCar(player);
            return on && !Powers.session(player).car;
        });
        step("Flottaison", 2, () -> cast(Move.FLOAT), () -> {
            boolean on = Powers.session(player).floating;
            Powers.stopFloat(player);
            return on && !Powers.session(player).floating;
        });
        step("Immunite aux lames", 2, () -> {
            a = mob(EntityType.HUSK, 0.5, 1.5);
            a.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
        }, () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.99F) == 0);
        step("Faiblesse aux coups contondants", 2, () -> a = mob(EntityType.IRON_GOLEM, 0.5, 3.5),
                () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.0F) == 12
                        && Powers.adjustDamage(player, level.damageSources().explosion(null, null), 8, 0.0F) == 12);
        step("Esquive automatique", 2, () -> a = mob(EntityType.HUSK, 0.5, 1.5),
                () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.1F) == 0
                        && Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.9F) == 8);
        step("Granit marin : pouvoirs bloques", 2, () -> player.getInventory().setItem(player.getInventory().selected, new ItemStack(OnePieceMod.KAIROSEKI_ITEM.get())),
                () -> Powers.disabled(player) && !Moves.use(player, Move.HO));
        step("Sans le fruit : rien", 2, () -> Powers.setFruit(player, Fruit.NONE), () -> !Moves.use(player, Move.HO));

        step("Un seul fruit a la fois", 2, () -> {
            player.getInventory().setItem(player.getInventory().selected, new ItemStack(OnePieceMod.MOCHI_FRUIT.get()));
            OnePieceMod.MOCHI_FRUIT.get().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
        }, () -> Powers.fruit(player) == Fruit.BARA && !Moves.use(player, Move.TSUKI));
        step("Manger le Mochi Mochi", 2, () -> {
            Powers.setFruit(player, Fruit.NONE);
            OnePieceMod.MOCHI_FRUIT.get().finishUsingItem(new ItemStack(OnePieceMod.MOCHI_FRUIT.get()), level, player);
        }, () -> Powers.fruit(player) == Fruit.MOCHI);
        step("Recette Mochi", 2, () -> {}, () -> level.getRecipeManager().byKey(OnePieceMod.id("mochi_mochi_fruit")).isPresent());
        mochi("Mochi Tsuki (traverse 2 cibles)", 30, Move.TSUKI, () -> {
            a = mob(EntityType.HUSK, 0.5, 5.5);
            b = mob(EntityType.HUSK, 0.5, 8.5);
        }, () -> hurt(a) && hurt(b));
        mochi("Yaki Mochi (brule)", 14, Move.YAKI, () -> a = mob(EntityType.HUSK, 0.5, 6.5), () -> hurt(a) && a.isOnFire());
        mochi("Kaku Mochi (rafale)", 40, Move.KAKU, () -> a = mob(EntityType.HUSK, 0.5, 5.5), () -> a.getHealth() <= 12);
        mochi("Yanagi Mochi", 40, Move.YANAGI, () -> a = mob(EntityType.HUSK, 0.5, 7.5), () -> hurt(a));
        mochi("Nagare Mochi", 40, Move.NAGARE, () -> {
            a = mob(EntityType.HUSK, 0.5, 6.5);
            b = mob(EntityType.HUSK, 2.5, 6.5);
        }, () -> hurt(a) && hurt(b) && a.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN));
        mochi("Muso Donuts", 70, Move.DONUTS, () -> a = mob(EntityType.HUSK, 0.5, 8.5), () -> hurt(a) || !a.isAlive());
        mochi("Zan Giri Mochi", 24, Move.ZANGIRI, () -> a = mob(EntityType.HUSK, 0.5, 2.5), () -> hurt(a));
        robinAndKidd();
        blackbeard();
        mrOne();
        fujitora();
        bigMom();
        whitebeard();
        doflamingo();
        brook();
        cracker();
        logia();
        light();
        surgery();
        skills();
        net.lecailloue.onepiece.ship.ShipTest.steps(SelfTest::step, level, player);
        net.lecailloue.onepiece.world.WorldTest.steps((name, check) -> step(name, 1, () -> {}, check));
        step("Monde : la pioche existe encore pour le jeu (un nom de trop dans une liste de blocs la casse entiere)", 2, () -> {}, () -> java.util.stream.Stream.of(net.minecraft.tags.BlockTags.MINEABLE_WITH_PICKAXE,
                net.minecraft.tags.BlockTags.MINEABLE_WITH_AXE, net.minecraft.tags.BlockTags.MINEABLE_WITH_SHOVEL, net.minecraft.tags.BlockTags.MINEABLE_WITH_HOE, net.minecraft.tags.BlockTags.LEAVES)
                .allMatch(t -> net.minecraft.core.registries.BuiltInRegistries.BLOCK.getTag(t).map(l -> l.size() > 20).orElse(false)));
        step("Monde : une cheminee des volcans sous-marins souffle ses bulles jusqu'a la surface", 70, () -> net.lecailloue.onepiece.world.WorldTest.vent(true), net.lecailloue.onepiece.world.WorldTest::bubbles);
        seaMonsters();
        seaFish();
        step("Corps en mochi", 2, () -> {
            Powers.setFruit(player, Fruit.MOCHI);
            a = mob(EntityType.HUSK, 0.5, 1.5);
            cast(Move.BODY);
        }, () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.99F) == 0
                && Powers.adjustDamage(player, level.damageSources().explosion(null, null), 8, 0.99F) == 8);
        step("Esquive passive du mochi", 2, () -> {
            Powers.setFruit(player, Fruit.MOCHI);
            a = mob(EntityType.HUSK, 0.5, 1.5);
        }, () -> Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.2F) == 0
                && Powers.adjustDamage(player, level.damageSources().mobAttack(a), 8, 0.9F) == 8);
    }

    private SelfTest() {}
}
