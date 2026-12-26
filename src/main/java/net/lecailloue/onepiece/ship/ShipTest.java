package net.lecailloue.onepiece.ship;

import java.util.function.BooleanSupplier;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;

/** Les essais des bateaux sur un serveur (voir SelfTest) : un bassin, un bateau, une bete et un objet a bord. */
public final class ShipTest {
    public interface Steps { void add(String name, int wait, Runnable setup, BooleanSupplier check); }

    private static final int X0 = -61, X1 = -35, Z0 = -30, Z1 = 77;
    private static final double SURFACE = 201 + 8 / 9.0;
    private static ServerLevel level;
    private static ShipEntity ship;
    private static Entity pig, swimmer;
    private static ItemEntity apple;
    private static Vec3 pigAt, appleAt, start;
    private static float cap;

    public static void steps(Steps steps, ServerLevel in, FakePlayer player) {
        level = in;
        steps.add("Voilier : il se met a l'eau et flotte a la bonne hauteur", 30, () -> {
            basin();
            player.moveTo((X0 + X1) / 2.0, 203, Z0 + 3, 0, 20);
            ship = ShipEntity.launch(OnePieceMod.SHIP.get(), level, player, SURFACE);
        }, () -> {
            say("a l'eau " + (ship == null ? "non" : ship.position() + " cap " + ship.getYRot()));
            return ship != null && !ship.isRemoved() && Math.abs(ship.getY() + ship.plan.draft - SURFACE) < 0.01;
        });
        steps.add("Suite voilier : une bete et une pomme restent sur le pont pendant qu'il avance, un nageur est ecarte", 70, () -> {
            ship.moveTo((X0 + X1) / 2.0, SURFACE - ship.plan.draft, Z0 + 16, 0, 0);
            pig = EntityType.PIG.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            pig.setPos(ship.toWorld(0.4, 3.4, -4.6));
            ((net.minecraft.world.entity.Mob) pig).setNoAi(false);
            apple = new ItemEntity(level, 0, 0, 0, new ItemStack(Items.APPLE), 0, 0, 0);
            apple.setPos(ship.toWorld(-1, 3.6, -6));
            level.addFreshEntity(apple);
            swimmer = EntityType.COW.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            ((net.minecraft.world.entity.Mob) swimmer).setNoAi(true);
            swimmer.setPos(ship.toWorld(0.3, 0.3, -24));
            start = ship.position();
            ship.ghost = ShipEntity.AHEAD;
        }, () -> {
            pigAt = ship.toLocal(pig.position());
            appleAt = ship.toLocal(apple.position());
            Vec3 cow = ship.toLocal(swimmer.position());
            double gone = ship.getZ() - start.z;
            say("avance de " + gone + ", vitesse " + ship.pace() + ", cochon " + pigAt + ", pomme " + appleAt + ", nageur " + cow);
            return gone > 18 && ship.pace() > 0.5 && ship.sails() && Math.abs(pigAt.y - 3.25) < 0.6 && Math.abs(pigAt.x) < 2.9 && pigAt.z < 3 && appleAt.distanceTo(new Vec3(-1, 3.6, -6)) < 0.6
                    && (Math.abs(cow.x) > 2 || cow.z < -8 || cow.z > 8);
        });
        steps.add("Suite voilier : le mur du bassin l'arrete, la bete est toujours la", 130, () -> { }, () -> {
            Vec3 at = ship.toLocal(pig.position());
            say("arrete en " + ship.position() + ", vitesse " + ship.pace() + ", voiles " + ship.sails() + ", cochon " + at);
            return ship.getZ() < Z1 - 8.3 && ship.getZ() > Z1 - 20 && !ship.sails() && Math.abs(at.y - 3.25) < 0.6 && ship.plan.aboard(at.x, at.y, at.z);
        });
        steps.add("Suite voilier : il recule", 90, () -> {
            start = ship.position();
            ship.ghost = ShipEntity.BACK;
        }, () -> {
            say("recule de " + (start.z - ship.getZ()) + ", voiles " + ship.sails());
            return start.z - ship.getZ() > 3 && !ship.sails();
        });
        steps.add("Suite voilier : il tourne", 60, () -> {
            cap = ship.getYRot();
            ship.ghost = ShipEntity.RIGHT;
        }, () -> {
            Vec3 at = ship.toLocal(pig.position());
            say("cap " + cap + " puis " + ship.getYRot() + ", cochon " + at);
            ship.ghost = 0;
            return ship.getYRot() - cap > 8 && ship.plan.aboard(at.x, at.y, at.z);
        });
        steps.add("Suite voilier : ses coffres et ses portes sont sauves avec lui", 5, () -> {
            ship.chest(2).setItem(4, new ItemStack(Items.DIAMOND, 7));
            player.setPos(ship.toWorld(0, 3.3, 0));
            ship.use(player, ShipPlan.DOOR);
        }, () -> {
            CompoundTag tag = new CompoundTag();
            ship.saveWithoutId(tag);
            ShipEntity copy = OnePieceMod.SHIP.get().create(level);
            copy.load(tag);
            say("coffre " + copy.chest(2).getItem(4) + ", ouvert " + copy.open() + ", cap " + copy.getYRot());
            return copy.chest(2).getItem(4).is(Items.DIAMOND) && copy.chest(2).getItem(4).getCount() == 7 && (copy.open() & 1) != 0 && Math.abs(copy.getYRot() - ship.getYRot()) < 0.01;
        });
        steps.add("Suite voilier : demonte, il rend ce qu'il porte", 3, () -> {
            player.gameMode.changeGameModeForPlayer(GameType.CREATIVE);
            for (int i = 0; i < 3; i++) ship.use(player, ShipPlan.STRIKE);
            player.gameMode.changeGameModeForPlayer(GameType.SURVIVAL);
        }, () -> {
            boolean diamonds = level.getEntitiesOfClass(ItemEntity.class, new AABB(ship.position(), ship.position()).inflate(12)).stream().anyMatch(e -> e.getItem().is(Items.DIAMOND));
            say("disparu " + ship.isRemoved() + ", diamants " + diamonds);
            pig.discard();
            swimmer.discard();
            apple.discard();
            return ship.isRemoved() && diamonds;
        });
        great(steps, player);
        crafts(steps, player);
    }

    private static final double HIGH = 261 + 8 / 9.0;

    /** Le grand navire : sa cale est six blocs sous l'eau. */
    private static void great(Steps steps, FakePlayer player) {
        steps.add("Suite voilier, navire : il se met a l'eau dans un bassin profond", 30, () -> {
            for (int x = -6; x <= -1; x++) for (int z = -4; z <= 5; z++) {
                level.setChunkForced(x, z, true);
                level.getChunk(x, z);
            }
            BlockState stone = Blocks.STONE.defaultBlockState(), water = Blocks.WATER.defaultBlockState();
            for (int x = -66; x <= -32; x++) for (int z = -60; z <= 80; z++) for (int y = 253; y <= 263; y++) {
                boolean wall = x == -66 || x == -32 || z == -60 || z == 80 || y == 253;
                if (wall || y < 262) level.setBlock(new BlockPos(x, y, z), wall ? stone : water, 2 | 16);
            }
            // des algues sur sa route, et la ou il se pose
            for (int z = -50; z <= 70; z += 4) for (int y = 254; y < 260; y++) level.setBlock(new BlockPos(-49 + z % 3, y, z), Blocks.KELP_PLANT.defaultBlockState(), 2 | 16);
            player.moveTo(-49, 263, -57, 0, 20);
            ship = ShipEntity.launch(OnePieceMod.GREAT_SHIP.get(), level, player, HIGH);
        }, () -> {
            say("navire a l'eau " + (ship == null ? "non" : ship.position() + " cap " + ship.getYRot()));
            return ship != null && !ship.isRemoved() && Math.abs(ship.getY() + 6 - HIGH) < 0.01 && level.getBlockState(BlockPos.containing(ship.toWorld(0, 3, 4))).is(Blocks.WATER);
        });
        steps.add("Suite voilier, navire : dans la cale une bete reste au sec pendant qu'il avance, un nageur est ecarte, les algues sont coupees", 100, () -> {
            pig = EntityType.PIG.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            pig.setPos(ship.toWorld(0, 1.4, -4));
            apple = new ItemEntity(level, 0, 0, 0, new ItemStack(Items.APPLE), 0, 0, 0);
            apple.setPos(ship.toWorld(0, 14.6, -9));
            level.addFreshEntity(apple);
            swimmer = EntityType.COW.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            ((net.minecraft.world.entity.Mob) swimmer).setNoAi(true);
            swimmer.setPos(ship.toWorld(0.5, 4, -45));
            start = ship.position();
            ship.ghost = ShipEntity.AHEAD;
        }, () -> {
            Vec3 at = ship.toLocal(pig.position()), cow = ship.toLocal(swimmer.position()), fruit = ship.toLocal(apple.position());
            double gone = ship.getZ() - start.z;
            int weeds = 0;
            for (int z = -20; z < 20; z++) if (level.getBlockState(BlockPos.containing(ship.toWorld(0, 2, z))).is(Blocks.KELP_PLANT)) weeds++;
            say("navire avance de " + gone + ", vitesse " + ship.pace() + ", cochon " + at + " mouille " + pig.isInWater() + ", pomme " + fruit + ", nageur " + cow + ", algues dedans " + weeds);
            return gone > 12 && at.y > 1.2 && at.y < 2.5 && !pig.isInWater() && ship.plan.dry(at.x, at.y, at.z) && fruit.y > 14 && !ship.plan.aboard(cow.x, cow.y, cow.z) && weeds == 0;
        });
        steps.add("Suite voilier, navire : le mur l'arrete, puis il recule", 230, () -> { }, () -> {
            say("navire arrete en " + ship.position() + ", voiles " + ship.sails() + ", cochon " + ship.toLocal(pig.position()));
            boolean ok = !ship.sails() && ship.getZ() < 80 - 26 && ship.getZ() > 25;
            ship.ghost = 0;
            return ok;
        });
        steps.add("Suite voilier, navire : coffres, portes et place des couchettes sont sauves, puis il se demonte", 5, () -> {
            ship.chest(70).setItem(4, new ItemStack(Items.DIAMOND, 7));
            player.setPos(ship.toWorld(0, 14.3, 0));
            ship.use(player, ShipPlan.DOOR + 11);
        }, () -> {
            CompoundTag tag = new CompoundTag();
            ship.saveWithoutId(tag);
            ShipEntity copy = OnePieceMod.GREAT_SHIP.get().create(level);
            copy.load(tag);
            boolean ok = copy.chest(70).getItem(4).getCount() == 7 && (copy.open() >> 11 & 1) != 0 && ShipLog.of(level.getServer()).find(ship.getUUID()).kind().equals("navire");
            player.gameMode.changeGameModeForPlayer(GameType.CREATIVE);
            for (int i = 0; i < 7; i++) ship.use(player, ShipPlan.STRIKE);
            player.gameMode.changeGameModeForPlayer(GameType.SURVIVAL);
            boolean diamonds = level.getEntitiesOfClass(ItemEntity.class, new AABB(ship.position(), ship.position()).inflate(20)).stream().anyMatch(e -> e.getItem().is(Items.DIAMOND));
            say("navire : sauve " + ok + ", demonte " + ship.isRemoved() + ", diamants " + diamonds);
            pig.discard();
            swimmer.discard();
            apple.discard();
            return ok && ship.isRemoved() && diamonds;
        });
    }

    /** Dans le meme bassin, les trois autres et leurs engins. */
    private static void launch(EntityType<ShipEntity> type, FakePlayer player) {
        if (ship != null && !ship.isRemoved()) ship.discard();
        player.moveTo(-49, 263, -57, 0, 20);
        ship = ShipEntity.launch(type, level, player, HIGH);
        // dans le sens du bassin, avec de l'eau devant lui
        ship.moveTo(-49, HIGH - ship.plan.draft, -56 + ship.plan.reach, 0, 0);
        start = ship.position();
        say(ship.plan.name + " a l'eau en " + start + " cap " + ship.getYRot());
    }

    private static boolean floats() { return Math.abs(ship.getY() + ship.plan.draft - HIGH) < 0.01; }

    private static void press(FakePlayer player, String gear) {
        int i = java.util.List.of(ship.plan.gearNames).indexOf(gear);
        double[] z = ship.plan.gears[i];
        player.setPos(ship.toWorld((z[0] + z[3]) / 2, z[1], (z[2] + z[5]) / 2));
        ship.use(player, ShipPlan.GEAR + i);
    }

    private static java.util.List<Capsule> pods() { return level.getEntitiesOfClass(Capsule.class, new AABB(ship.position(), ship.position()).inflate(60)); }

    private static ShipEntity copy() {
        CompoundTag tag = new CompoundTag();
        ship.saveWithoutId(tag);
        ShipEntity copy = (ShipEntity) ship.getType().create(level);
        copy.load(tag);
        return copy;
    }

    private static void crafts(Steps steps, FakePlayer player) {
        steps.add("Suite voilier, crabe : le four cuit et fume, la terrasse se replie, les pinces frappent", 140, () -> {
            launch(OnePieceMod.CRAB.get(), player);
            press(player, "terrasse");
            ship.gear.cook(new ItemStack(Items.COD, 3), new ItemStack(Items.COAL, 1));
            pig = EntityType.IRON_GOLEM.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            ((net.minecraft.world.entity.Mob) pig).setNoAi(true);
            pig.setPos(ship.toWorld(0, 1, -25.5));
            player.setPos(ship.toWorld(0, 9.5, -5.5));
            ship.use(player, ShipPlan.HELM);
            ship.use(player, ShipPlan.SNAP);
        }, () -> {
            float health = ((net.minecraft.world.entity.LivingEntity) pig).getHealth();
            ShipEntity copy = copy();
            say("crabe a " + ship.getY() + ", poisson cuit " + ship.gear.cooked() + ", feu " + ship.state(ShipGear.FIRE) + ", terrasse repliee " + ship.state(ShipGear.TERRACE) + " et apres sauvegarde " + copy.state(ShipGear.TERRACE)
                    + " " + copy.gear.cooked() + ", pinces " + ship.claps() + ", golem " + health + " en " + ship.toLocal(pig.position()));
            pig.discard();
            return floats() && ship.gear.cooked().is(Items.COOKED_COD) && copy.gear.cooked().is(Items.COOKED_COD) && ship.state(ShipGear.FIRE) && copy.state(ShipGear.TERRACE) && ship.claps() == 1 && health < 90;
        });
        steps.add("Suite voilier, tortue : la grue range ce qui flotte dans les coffres, l'etal vend, la ligne est a l'eau", 320, () -> {
            launch(OnePieceMod.TURTLE.get(), player);
            apple = new ItemEntity(level, 0, 0, 0, new ItemStack(Items.EMERALD, 5), 0, 0, 0);
            apple.setPos(ship.toWorld(8.6, 3.4, -17));
            level.addFreshEntity(apple);
            press(player, "grue");
            press(player, "etal_1");
            press(player, "canne");
        }, () -> {
            boolean line = ship.state(ShipGear.LINE) || ship.state(ShipGear.BITE);
            say("tortue a " + ship.getY() + ", coffre 1 " + ship.chest(0).getItem(0) + ", etal " + ship.gear.offers(java.util.List.of(ship.plan.gearNames).indexOf("etal_1")).size() + ", emeraudes " + (apple.isRemoved() ? "prises" : ship.toLocal(apple.position()).toString())
                    + ", bras " + ship.state(ShipGear.ARM) + ", ligne " + line);
            return floats() && ship.chest(0).getItem(0).is(Items.EMERALD) && ship.chest(0).getItem(0).getCount() == 5 && apple.isRemoved() && ship.gear.offers(java.util.List.of(ship.plan.gearNames).indexOf("etal_1")).size() == 8 && !ship.state(ShipGear.ARM);
        });
        steps.add("Suite voilier, raie : la potence met la capsule a l'eau", 175, () -> {
            launch(OnePieceMod.RAY.get(), player);
            press(player, "capsule");
        }, () -> {
            java.util.List<Capsule> pods = pods();
            say("raie a " + ship.getY() + ", capsules " + pods.stream().map(p -> p.which() + " en " + ship.toLocal(p.position())).toList() + ", apres sauvegarde " + copy().state(ShipGear.POD));
            return floats() && ship.state(ShipGear.POD) && pods.size() == 1 && pods.get(0).isInWater() && Math.abs(ship.toLocal(pods.get(0).position()).x + 9.4) < 2 && copy().state(ShipGear.POD);
        });
        // (plonger : voir la promenade cote client, le joueur factice des essais ne monte dans rien)
        steps.add("Suite voilier, raie : elle remonte la capsule", 40, () -> press(player, "capsule"), () -> {
            say("dehors " + pods().size() + ", potence " + ship.state(ShipGear.POD) + ", apres sauvegarde " + copy().state(ShipGear.POD));
            return pods().isEmpty() && !ship.state(ShipGear.POD) && !copy().state(ShipGear.POD);
        });
        steps.add("Suite voilier, corbeau : la brume le cache aux monstres, la vitrine garde l'objet", 30, () -> {
            launch(OnePieceMod.RAVEN.get(), player);
            pig = EntityType.ZOMBIE.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            pig.setPos(ship.toWorld(11, 9, 0));
            pig.setNoGravity(true);
            player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(Items.DIAMOND));
            press(player, "vitrine_2");
            ShipDeck.sit(player, ship, 0, 9.25, 0, true, false);
            ((net.minecraft.world.entity.Mob) pig).setTarget(player);
            say("avant la brume, il vise " + ((net.minecraft.world.entity.Mob) pig).getTarget());
            press(player, "brume");
        }, () -> {
            net.minecraft.world.entity.Mob zombie = (net.minecraft.world.entity.Mob) pig;
            net.minecraft.world.entity.LivingEntity then = zombie.getTarget();
            zombie.setTarget(player);
            say("corbeau a " + ship.getY() + ", brume " + ship.state(ShipGear.CLOAK) + ", cible " + then + " puis " + zombie.getTarget() + ", vitrine " + ship.relic(1) + ", apres sauvegarde " + copy().relic(1) + ", en main " + player.getMainHandItem());
            boolean ok = floats() && ship.state(ShipGear.CLOAK) && then == null && zombie.getTarget() == null && copy().relic(1).is(Items.DIAMOND) && player.getMainHandItem().isEmpty();
            pig.discard();
            return ok;
        });
        steps.add("Suite voilier, ecarlate : un canon touche, puis la bordee part a tribord, et le cabestan l'arrete", 80, () -> {
            launch(OnePieceMod.SCARLET.get(), player);
            pig = EntityType.IRON_GOLEM.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            ((net.minecraft.world.entity.Mob) pig).setNoAi(true);
            pig.setNoGravity(true);
            pig.setPos(ship.toWorld(22, 8.6, -12.5));
            press(player, "canon_3");
            press(player, "cabestan");
        }, () -> {
            float health = ((net.minecraft.world.entity.LivingEntity) pig).getHealth();
            say("ecarlate a " + ship.getY() + ", golem " + health + " en " + ship.toLocal(pig.position()) + ", ancre " + ship.state(ShipGear.ANCHOR));
            pig.discard();
            double[] helm = ship.plan.helms[0];
            player.setPos(ship.toWorld(helm[6], helm[7], helm[8]));
            player.setYRot(ship.getYRot() + 90);
            player.setXRot(0);
            ship.use(player, ShipPlan.HELM);
            ship.use(player, ShipPlan.SNAP);
            return floats() && health < 90 && ship.state(ShipGear.ANCHOR);
        });
        steps.add("Suite voilier, ecarlate : onze canons ont tire", 34, () -> { }, () -> {
            say("canons qui rechargent " + ship.gear.spent() + ", regard " + ship.toLocal(ship.position().add(player.getViewVector(1))));
            return ship.gear.spent() == 11;
        });
        small(steps, player);
        steps.add("Suite voilier, hirondelle : a l'ancre elle ne bouge pas, son canot devient une barque", 100, () -> {
            launch(OnePieceMod.SWALLOW.get(), player);
            press(player, "ancre");
            press(player, "canot");
            ship.ghost = ShipEntity.AHEAD;
        }, () -> {
            boolean boat = !level.getEntitiesOfClass(net.minecraft.world.entity.vehicle.Boat.class, new AABB(ship.position(), ship.position()).inflate(30)).isEmpty();
            say("hirondelle a " + ship.getY() + ", bougee de " + ship.position().distanceTo(start) + ", ancre " + ship.state(ShipGear.ANCHOR) + ", barque " + boat + ", apres sauvegarde " + copy().state(ShipGear.CANOE));
            return floats() && ship.position().distanceTo(start) < 0.05 && !ship.sails() && ship.state(ShipGear.ANCHOR) && boat && copy().state(ShipGear.CANOE);
        });
        steps.add("Suite voilier, hirondelle : l'ancre et le canot remontes, elle file a vingt-cinq blocs par seconde", 90, () -> {
            ship.ghost = 0;
            press(player, "ancre");
            press(player, "canot");
        }, () -> {
            boolean boat = !level.getEntitiesOfClass(net.minecraft.world.entity.vehicle.Boat.class, new AABB(ship.position(), ship.position()).inflate(30)).isEmpty();
            say("ancre " + ship.state(ShipGear.ANCHOR) + ", barque " + boat + ", canot " + ship.state(ShipGear.CANOE));
            ship.ghost = ShipEntity.AHEAD;
            return !ship.state(ShipGear.ANCHOR) && !boat && !ship.state(ShipGear.CANOE);
        });
        steps.add("Suite voilier, hirondelle : elle a pris de la vitesse", 65, () -> { }, () -> {
            double gone = ship.position().distanceTo(start);
            say("hirondelle partie de " + gone + ", vitesse " + ship.pace() * 20 + " blocs par seconde");
            ship.ghost = 0;
            boolean ok = gone > 30 && ship.pace() > 0.9;
            ship.discard();
            for (int x = -6; x <= -1; x++) for (int z = -4; z <= 5; z++) if (x < -4 || z < -2 || z > 4) level.setChunkForced(x, z, false);
            return ok;
        });
    }

    /** Les petits bateaux : chacun file a son allure, une bete reste a bord, et son engin marche. */
    private static void small(Steps steps, FakePlayer player) {
        steps.add("Suite voilier, radeau : le feu de camp cuit, un cochon reste a bord, il avance a douze blocs par seconde", 110, () -> {
            launch(OnePieceMod.RAFT.get(), player);
            load(0.4, -2);
            beyond(true);
            ship.gear.cook(new ItemStack(Items.COD, 3), new ItemStack(Items.COAL, 1));
        }, () -> {
            say("cuit " + ship.gear.cooked() + ", feu " + ship.state(ShipGear.FIRE));
            return ship.gear.cooked().is(Items.COOKED_COD) && ship.state(ShipGear.FIRE) && steady();
        });
        steps.add("Suite voilier, loutre : la ligne est a l'eau, un cochon reste a bord, elle avance a dix-neuf blocs par seconde", 90, () -> {
            launch(OnePieceMod.OTTER.get(), player);
            load(0, 2.4);
            ship.ghost = 0;
            press(player, "canne");
            say("ligne " + ship.state(ShipGear.LINE));
            player.setPos(ship.toWorld(0.7, 0.9, 1.85));
            if (ship.state(ShipGear.LINE)) ship.ghost = ShipEntity.AHEAD;
        }, ShipTest::steady);
        steps.add("Suite voilier, cocotte : le nid donne deux ou trois oeufs, une fois, un cochon reste a bord, elle avance a dix-sept blocs par seconde", 100, () -> {
            launch(OnePieceMod.HEN.get(), player);
            load(0, -0.6);
            player.getInventory().clearContent();
            press(player, "nid");
            press(player, "nid");
        }, () -> {
            int eggs = player.getInventory().countItem(Items.EGG);
            say("oeufs " + eggs + ", nid vide " + ship.state(ShipGear.LAID) + ", apres sauvegarde " + copy().state(ShipGear.LAID));
            return (eggs == 2 || eggs == 3) && ship.state(ShipGear.LAID) && copy().state(ShipGear.LAID) && steady();
        });
        steps.add("Suite voilier, radeau : quatre-vingt-dix niveaux paient ses voiles et ses coffres, et il les garde demonte", 110, () -> {
            launch(OnePieceMod.RAFT.get(), player);
            player.getInventory().clearContent();
            player.setPos(ship.toWorld(0, 0.8, 1));
            player.experienceLevel = 4;
            say("trop pauvre " + ShipRefit.buy(player, ship, ShipRefit.SPEED) + ", coffre " + (ship.chest(0).addItem(new ItemStack(Items.DIRT, 64 * 30)).getCount() / 64));
            player.experienceLevel = 90;
            for (int i = 0; i < 6; i++) ShipRefit.buy(player, ship, ShipRefit.SPEED);
            for (int i = 0; i < 4; i++) ShipRefit.buy(player, ship, ShipRefit.HOLD);
            ship.ghost = ShipEntity.AHEAD;
        }, () -> {
            ItemStack left = ship.chest(0).addItem(new ItemStack(Items.STONE, 64));
            boolean full = left.isEmpty() && ship.chest(0).getItem(27).is(Items.STONE);
            ShipEntity copy = copy(), other = OnePieceMod.RAFT.get().create(level);
            ItemStack item = ShipRefit.pack(ship, new ItemStack(OnePieceMod.RAFT_ITEM.get()));
            ShipRefit.unpack(item, other);
            say("niveaux restants " + player.experienceLevel + ", voiles " + ship.refit(ShipRefit.SPEED) + ", cale " + ship.refit(ShipRefit.HOLD) + ", " + ship.pace() * 20 + " blocs par seconde, case 28 " + full + ", apres sauvegarde " + copy.refit(ShipRefit.SPEED) + " " + copy.refit(ShipRefit.HOLD)
                    + " " + copy.chest(0).getItem(27) + ", dans l'objet " + item.getComponentsPatch() + ", remis a l'eau " + other.cruise() * 20);
            return player.experienceLevel == 5 && ship.refit(ShipRefit.SPEED) == 5 && ship.refit(ShipRefit.HOLD) == 3 && ship.pace() * 20 > 22.4 && ship.pace() * 20 < 24.01 && full && copy.refit(ShipRefit.SPEED) == 5 && copy.refit(ShipRefit.HOLD) == 3
                    && copy.chest(0).getItem(27).is(Items.STONE) && Math.abs(other.cruise() * 20 - 24) < 0.01 && other.refit(ShipRefit.HOLD) == 3;
        });
        steps.add("Suite voilier, espadon : il charge, embroche un golem, et file", 22, () -> {
            launch(OnePieceMod.SWORDFISH.get(), player);
            pig = EntityType.IRON_GOLEM.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
            ((net.minecraft.world.entity.Mob) pig).setNoAi(true);
            pig.setNoGravity(true);
            pig.setPos(ship.toWorld(0.4, 0.6, -20));
            double[] helm = ship.plan.helms[0];
            player.setPos(ship.toWorld(helm[6], helm[7], helm[8]));
            ShipDeck.sit(player, ship, helm[6], helm[7], helm[8], true, false);
            ship.use(player, ShipPlan.HELM);
            ship.use(player, ShipPlan.SNAP);
        }, () -> {
            float health = ((net.minecraft.world.entity.LivingEntity) pig).getHealth();
            say("espadon a " + ship.pace() * 20 + " blocs par seconde apres " + (ship.getZ() - start.z) + " blocs, golem " + health + " en " + ship.toLocal(pig.position()));
            pig.discard();
            ship.ghost = ShipEntity.AHEAD;
            return floats() && ship.pace() > 1.1 && ship.pace() < 1.26 && health < 90;
        });
        steps.add("Suite voilier, espadon : il garde vingt et un blocs par seconde", 60, () -> ship.steer(player, -1), () -> {
            say("espadon a " + ship.pace() * 20 + " blocs par seconde");
            return floats() && Math.abs(ship.pace() - 1.05) < 0.06;
        });
        steps.add("Suite voilier, espadon : avec les meilleures voiles il charge a cinquante, et bute contre le mur", 90, () -> {
            launch(OnePieceMod.SWORDFISH.get(), player);
            ship.refit(ShipRefit.SPEED, 5);
            lance(player);
            // le joueur factice ne tient pas la barre longtemps : une touche fantome
            ship.ghost = ShipEntity.AHEAD;
        }, () -> {
            say("espadon : au plus " + ship.most * 20 + " blocs par seconde, arrete en " + ship.getZ() + " a " + ship.pace() * 20);
            ship.ghost = 0;
            beyond(false);
            return ship.most > 2.4 && ship.most <= ShipRefit.TOP + 1.0E-6 && ship.getZ() < 80 - 9 && ship.getZ() > 40;
        });
    }

    /** Au bout du bassin, de quoi voir loin : un bateau rapide ralentit quand la suite n'est pas chargee. */
    private static void beyond(boolean ready) { for (int x = -6; x <= -1; x++) for (int z = 6; z <= 22; z++) level.setChunkForced(x, z, ready); }

    private static void lance(FakePlayer player) {
        double[] helm = ship.plan.helms[0];
        player.setPos(ship.toWorld(helm[6], helm[7], helm[8]));
        ShipDeck.sit(player, ship, helm[6], helm[7], helm[8], true, false);
        ship.use(player, ShipPlan.HELM);
        ship.use(player, ShipPlan.SNAP);
    }

    /** Un cochon sur le pont, et toutes voiles dehors. */
    private static void load(double x, double z) {
        pig = EntityType.PIG.spawn(level, BlockPos.containing(ship.position()), MobSpawnType.COMMAND);
        ((net.minecraft.world.entity.Mob) pig).setNoAi(true);
        pig.setPos(ship.toWorld(x, ship.plan.deck + 0.1, z));
        ship.riders.add(pig);
        ship.ghost = ShipEntity.AHEAD;
    }

    private static boolean steady() {
        Vec3 at = ship.toLocal(pig.position());
        say(ship.plan.name + " a " + ship.pace() * 20 + " blocs par seconde, cochon " + at + " mouille " + pig.isInWater());
        pig.discard();
        return floats() && Math.abs(ship.pace() - ship.cruise()) < 0.04 && Math.abs(at.y - ship.plan.deck) < 0.3 && ship.plan.aboard(at.x, at.y, at.z) && !pig.isInWater();
    }

    private static void basin() {
        BlockState stone = Blocks.STONE.defaultBlockState(), water = Blocks.WATER.defaultBlockState(), air = Blocks.AIR.defaultBlockState();
        for (int x = X0; x <= X1; x++) {
            for (int z = Z0; z <= Z1; z++) {
                boolean wall = x == X0 || x == X1 || z == Z0 || z == Z1;
                level.setBlock(new BlockPos(x, 199, z), stone, 2 | 16);
                for (int y = 200; y <= 203; y++) level.setBlock(new BlockPos(x, y, z), wall ? stone : y < 202 ? water : air, 2 | 16);
            }
        }
    }

    private static void say(String what) { OnePieceMod.LOGGER.info("[SELFTEST] voilier : {}", what); }

    private ShipTest() {}
}
