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

/** Les essais du voilier sur un serveur (voir SelfTest) : un bassin, un bateau, une bete et un objet a bord. */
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
            ship = ShipEntity.launch(level, player, SURFACE);
        }, () -> {
            say("a l'eau " + (ship == null ? "non" : ship.position() + " cap " + ship.getYRot()));
            return ship != null && !ship.isRemoved() && Math.abs(ship.getY() + ShipPlan.DRAFT - SURFACE) < 0.01;
        });
        steps.add("Suite voilier : une bete et une pomme restent sur le pont pendant qu'il avance, un nageur est ecarte", 70, () -> {
            ship.moveTo((X0 + X1) / 2.0, SURFACE - ShipPlan.DRAFT, Z0 + 16, 0, 0);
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
            return ship.getZ() < Z1 - 8.3 && ship.getZ() > Z1 - 20 && !ship.sails() && Math.abs(at.y - 3.25) < 0.6 && ShipPlan.aboard(at.x, at.y, at.z);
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
            return ship.getYRot() - cap > 8 && ShipPlan.aboard(at.x, at.y, at.z);
        });
        steps.add("Suite voilier : ses coffres et ses portes sont sauves avec lui", 5, () -> {
            ship.chests[2].setItem(4, new ItemStack(Items.DIAMOND, 7));
            player.setPos(ship.toWorld(0, 3.3, 0));
            ship.use(player, ShipPlan.GATE);
        }, () -> {
            CompoundTag tag = new CompoundTag();
            ship.saveWithoutId(tag);
            ShipEntity copy = new ShipEntity(OnePieceMod.SHIP.get(), level);
            copy.load(tag);
            say("coffre " + copy.chests[2].getItem(4) + ", ouvert " + copy.open() + ", cap " + copy.getYRot());
            return copy.chests[2].getItem(4).is(Items.DIAMOND) && copy.chests[2].getItem(4).getCount() == 7 && (copy.open() & ShipPlan.DOOR) != 0 && Math.abs(copy.getYRot() - ship.getYRot()) < 0.01;
        });
        steps.add("Suite voilier : demonte, il rend ce qu'il porte", 3, () -> {
            player.gameMode.changeGameModeForPlayer(GameType.CREATIVE);
            for (int i = 0; i < 3; i++) ship.use(player, ShipEntity.STRIKE);
            player.gameMode.changeGameModeForPlayer(GameType.SURVIVAL);
        }, () -> {
            boolean diamonds = level.getEntitiesOfClass(ItemEntity.class, new AABB(ship.position(), ship.position()).inflate(12)).stream().anyMatch(e -> e.getItem().is(Items.DIAMOND));
            say("disparu " + ship.isRemoved() + ", diamants " + diamonds);
            pig.discard();
            swimmer.discard();
            apple.discard();
            return ship.isRemoved() && diamonds;
        });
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
