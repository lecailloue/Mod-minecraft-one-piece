package net.lecailloue.onepiece.client;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BooleanSupplier;
import java.util.function.IntConsumer;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Powers;
import net.lecailloue.onepiece.ship.ShipDeck;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.CameraType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.commands.arguments.EntityAnchorArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/** Une promenade a bord du voilier, faite avec les vraies touches d'un joueur en survie : chaque etape dit ou il en est, et prend parfois une photo. */
final class ShipTrial {
    private record Step(String name, int ticks, Runnable first, IntConsumer each, BooleanSupplier check) {}

    private static final List<Step> STEPS = new ArrayList<>();
    private static final int X = -2700, Z = -1000;
    private static final String SHADER = System.getenv("SHADERTEST");
    /** Seulement le sillage. */
    private static final boolean ONLY_WAKE = false;
    private static final java.util.Set<String> SHORT = java.util.Set.of("arrivee en mer", "il met le voilier a l'eau", "il monte a bord d'un clic sur la coque", "il marche jusqu'a l'avant",
            "il monte l'escalier", "il prend la barre", "il hisse les voiles", "photo voilier sillage de cote", "photo voilier sillage vu du ciel");
    private static int index = -1, left;
    private static Vec3 from;
    private static float cap;
    private static double slip;
    private static int backs;
    private static Vec3 last;

    private static Minecraft mc() { return Minecraft.getInstance(); }

    private static void log(String s) { OnePieceMod.LOGGER.info("[CLIENTTEST] voilier : {}", s); }

    private static ShipEntity ship() {
        for (ShipEntity ship : ShipDeck.fleet(mc().level)) if (ship.level() == mc().level) return ship;
        return null;
    }

    static boolean tick(Minecraft mc) {
        if (STEPS.isEmpty()) {
            plan();
            // avec un shader, l'ordinateur d'essai est lent : seulement de quoi voir le sillage et les lanternes
            if (SHADER == null) STEPS.removeIf(step -> step.name.endsWith("la nuit") || ONLY_WAKE && !SHORT.contains(step.name) && !step.name.startsWith("photo voilier sillage") && !step.name.startsWith("il vire"));
            else STEPS.removeIf(step -> !SHORT.contains(step.name) && !step.name.endsWith("la nuit"));
        }
        if (index >= 0) {
            Step step = STEPS.get(index);
            if (step.each != null) step.each.accept(step.ticks - left);
            if (--left > 0) return false;
            release();
            boolean ok = step.check == null || step.check.getAsBoolean();
            log(step.name + " : " + (ok ? "ok" : "ECHEC") + " ; bateau " + (ship() == null ? "absent" : ship().position() + " cap " + ship().getYRot() + " vitesse " + ship().pace())
                    + " ; joueur " + mc.player.position() + ", a bord " + (ShipClient.mine() != null) + " en " + ShipClient.spot() + ", ecart du serveur " + Math.round(100 * mc.getSingleplayerServer().getPlayerList().getPlayers().get(0).position().distanceTo(mc.player.position())) / 100.0 + ", sol " + mc.player.onGround() + ", images " + mc.getFps());
            if (step.name.startsWith("photo")) Screenshot.grab(mc.gameDirectory, (SHADER == null ? "" : SHADER + "_") + step.name.replace(' ', '_') + ".png", mc.getMainRenderTarget(), c -> { });
            if (mc.getCameraEntity() != mc.player && step.name.startsWith("photo")) mc.setCameraEntity(mc.player);
        }
        if (++index >= STEPS.size()) return true;
        left = STEPS.get(index).ticks;
        STEPS.get(index).first.run();
        return false;
    }

    private static void release() {
        for (KeyMapping key : new KeyMapping[]{mc().options.keyUp, mc().options.keyDown, mc().options.keyLeft, mc().options.keyRight, mc().options.keyJump, mc().options.keyShift, mc().options.keySprint}) key.setDown(false);
    }

    private static void add(String name, int ticks, Runnable first, IntConsumer each, BooleanSupplier check) { STEPS.add(new Step(name, ticks, first, each, check)); }

    private static void server(java.util.function.Consumer<ServerPlayer> what) {
        var server = mc().getSingleplayerServer();
        server.execute(() -> what.accept(server.getPlayerList().getPlayers().get(0)));
    }

    /** Regarde un point du bateau. */
    private static void face(double x, double y, double z) { mc().player.lookAt(EntityAnchorArgument.Anchor.EYES, ship().toWorld(x, y, z)); }

    private static void click() { KeyMapping.click(mc().options.keyUse.getKey()); }

    /** Marche jusqu'a cet endroit du pont. */
    private static void walk(double x, double z) {
        Vec3 at = ship().toLocal(mc().player.position());
        boolean far = Math.hypot(at.x - x, at.z - z) > 0.3;
        if (far) face(x, at.y + 1.62, z);
        mc().options.keyUp.setDown(far);
    }

    private static boolean at(double x, double y, double z, double off) { return ShipClient.mine() != null && ShipClient.spot().distanceTo(new Vec3(x, y, z)) < off; }

    /** Une camera sur l'eau, a cette place du bateau, qui le regarde. */
    private static void outside(double x, double y, double z) {
        Minecraft mc = mc();
        Vec3 at = ship().toWorld(x, y, z), to = ship().toWorld(0, 5, 3).subtract(at);
        ArmorStand eye = new ArmorStand(mc.level, at.x, at.y, at.z);
        eye.setNoGravity(true);
        eye.moveTo(at.x, at.y - eye.getEyeHeight(), at.z, (float) Math.toDegrees(Math.atan2(-to.x, to.z)), (float) -Math.toDegrees(Math.atan2(to.y, Math.hypot(to.x, to.z))));
        eye.yHeadRot = eye.yHeadRotO = eye.getYRot();
        mc.options.setCameraType(CameraType.FIRST_PERSON);
        mc.setCameraEntity(eye);
    }

    private static void plan() {
        Minecraft mc = mc();
        add("arrivee en mer", 700, () -> server(p -> {
            var level = p.server.getLevel(Travel.GRAND_LINE);
            for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) level.setBlockAndUpdate(new BlockPos(X + x, 63, Z + z), Blocks.OAK_PLANKS.defaultBlockState());
            Powers.setFruit(p, Fruit.NONE);
            p.setGameMode(GameType.SURVIVAL);
            p.teleportTo(level, X + 0.5, 64, Z + 0.5, 90, 24);
            p.setInvulnerable(true);
            p.server.overworld().setDayTime(4000);
            p.getInventory().setItem(0, new ItemStack(OnePieceMod.SHIP_ITEM.get()));
            p.getInventory().selected = 0;
        }), null, null);
        add("il met le voilier a l'eau", 40, () -> {
            mc.player.getInventory().selected = 0;
            mc.player.setYRot(90);
            mc.player.setXRot(24);
        }, t -> {
            if (t == 8) click();
        }, () -> ship() != null && Math.abs(ship().getY() + ShipPlan.DRAFT - 62 - 8 / 9.0) < 0.01 && mc.player.getInventory().getItem(0).isEmpty());
        add("photo voilier au mouillage", 30, () -> outside(17, 7, -15), null, null);
        add("il monte a bord d'un clic sur la coque", 20, () -> face(3, 2.2, 0.8), t -> {
            if (t == 5) click();
        }, () -> at(ShipPlan.GANGWAY[0], ShipPlan.GANGWAY[1], ShipPlan.GANGWAY[2], 0.5));
        add("il marche jusqu'a l'avant", 60, () -> { }, t -> walk(0, -6), () -> at(0, 3.25, -6, 0.5));
        add("il monte l'escalier", 90, () -> { }, t -> {
            if (t < 40) walk(-1.2, -0.4);
            else walk(-1.5, 3.6);
        }, () -> at(-1.5, 4.75, 3.6, 0.5));
        add("il prend la barre", 50, () -> { }, t -> {
            if (t < 32) walk(0.3, 5.3);
            else if (t == 34) face(0, 5.9, 4.4);
            else if (t == 38) click();
        }, () -> ShipClient.helm() != null && at(0, 4.75, 5.25, 0.05));
        add("il hisse les voiles", 150, () -> {
            from = ship().position();
            // une passagere, que le serveur emmene
            server(p -> {
                var pig = net.minecraft.world.entity.EntityType.PIG.spawn(p.serverLevel(), p.blockPosition(), net.minecraft.world.entity.MobSpawnType.COMMAND);
                pig.setPos(ShipDeck.fleet(p.level()).get(0).toWorld(1.4, 3.3, -3.6));
            });
        }, t -> mc.options.keyUp.setDown(t < 12), () -> {
            double gone = ship().position().distanceTo(from);
            log("parcouru " + gone);
            return ship().sails() && gone > 60 && ship().pace() > 0.7 && at(0, 4.75, 5.25, 0.05);
        });
        add("photo voilier a la barre", 20, () -> log("vue " + mc.options.getCameraType()), null, () -> !mc.options.getCameraType().isFirstPerson());
        add("photo voilier sillage de derriere", 20, () -> {
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            mc.player.setXRot(24);
            mc.player.setYRot(ship().getYRot() + 22);
        }, null, null);
        add("photo voilier sillage de cote", 4, () -> outside(24, 10, 16), null, null);
        add("photo voilier sillage vu du ciel", 4, () -> outside(9, 25, 31), null, null);
        add("photo voilier sillage la nuit", 40, () -> server(p -> p.server.overworld().setDayTime(15000)), t -> {
            if (t == 30) outside(24, 10, 16);
        }, null);
        add("il vire a tribord, son regard tourne avec le pont", 60, () -> {
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            mc.player.setYRot(ship().getYRot());
            cap = ship().getYRot();
        }, t -> mc.options.keyRight.setDown(t < 50), () -> {
            float turned = net.minecraft.util.Mth.wrapDegrees(ship().getYRot() - cap), view = net.minecraft.util.Mth.wrapDegrees(mc.player.getYRot() - ship().getYRot());
            log("tourne de " + turned + ", ecart du regard " + view);
            return turned > 25 && Math.abs(view) < 4;
        });
        add("photo voilier sillage en virage", 4, () -> outside(16, 30, 22), null, null);
        add("il lache la barre, le voilier garde son cap", 40, () -> { }, t -> mc.options.keyShift.setDown(t > 2 && t < 12), () -> ShipClient.helm() == null && ShipClient.mine() != null && ship().pace() > 0.6);
        add("il reste debout sans glisser", 60, () -> {
            from = ShipClient.spot();
            slip = 0;
            backs = 0;
            last = null;
        }, t -> {
            slip = Math.max(slip, ShipClient.spot().distanceTo(from));
            for (var e : mc.level.entitiesForRendering()) if (e instanceof net.minecraft.world.entity.animal.Pig) {
                Vec3 at = ship().toLocal(e.position());
                if (last != null && at.distanceTo(last) > 0.3) backs++;
                last = at;
            }
        }, () -> {
            log("glisse de " + slip + ", la bete est en " + last + ", ses sauts " + backs);
            return slip < 0.01 && ship().pace() > 0.6;
        });
        add("en route, il descend et marche jusqu'a l'avant", 110, () -> { }, t -> {
            if (t < 25) walk(-1.5, 3.6);
            else if (t < 60) walk(-1.4, -0.4);
            else walk(0.6, -6);
        }, () -> at(0.6, 3.25, -6, 0.5));
        add("en route, il saute sur place", 50, () -> {
            from = ShipClient.spot();
            slip = 0;
        }, t -> {
            mc.options.keyJump.setDown(t < 40 && t % 14 < 2);
            slip = Math.max(slip, ShipClient.spot().y);
        }, () -> {
            log("plus haut " + slip);
            return slip > 4.2 && ShipClient.spot().distanceTo(from) < 0.05;
        });
        add("accroupi, il avance quand meme", 50, () -> { }, t -> {
            face(0.6, 4.8, 2);
            mc.options.keyShift.setDown(t < 45);
            mc.options.keyUp.setDown(t < 45);
        }, () -> ShipClient.mine() != null && ShipClient.spot().z > -4.6);
        add("il longe le bastingage", 30, () -> { }, t -> {
            // de biais contre la paroi : il doit garder son elan
            if (t < 12) walk(2.2, -4);
            else {
                face(ShipClient.spot().x + 3, 4.8, ShipClient.spot().z + 3);
                mc.options.keyUp.setDown(true);
                if (t == 12) from = ShipClient.spot();
            }
        }, () -> {
            log("longe sur " + (ShipClient.spot().z - from.z));
            return ShipClient.mine() != null && Math.abs(ShipClient.spot().y - 3.25) < 0.01;
        });
        add("il ouvre la porte et entre dans la cabine", 130, () -> { }, t -> {
            if (t < 45) walk(1.6, 0.2);
            else if (t < 65) walk(1.6, 1.5);
            else if (t == 68) face(1.5, 3.2, 2.6);
            else if (t == 72) click();
            else if (t > 90) walk(1.3, 3.6);
        }, () -> at(1.3, 2.25, 3.6, 0.5) && (ship().open() & ShipPlan.DOOR) != 0);
        add("photo voilier cabine", 12, () -> face(-0.6, 2.9, 6.6), null, null);
        add("la nuit, il dort dans une couchette", 40, () -> server(p -> {
            p.server.overworld().setDayTime(14000);
            p.server.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(true, p.server);
        }), t -> {
            if (t < 20) walk(-0.7, 5.4);
            else if (t == 22) face(-1.9, 2.9, 5.6);
            else if (t == 26) click();
        }, () -> {
            log("dort " + mc.player.isSleeping() + ", heure " + mc.level.getDayTime() % 24000);
            return mc.player.isSleeping();
        });
        add("il se reveille le matin au pied du lit", 130, () -> { }, null, () -> {
            log("dort " + mc.player.isSleeping() + ", heure " + mc.level.getDayTime() % 24000 + ", bateau vitesse " + ship().pace());
            return !mc.player.isSleeping() && mc.level.getDayTime() % 24000 < 3000 && at(-0.9742, 2.25, 5.75, 0.6);
        });
        add("il ressort", 110, () -> {
            mc.setScreen(null);
            server(p -> p.server.overworld().setDayTime(5000));
        }, t -> {
            if (t < 25) walk(1.4, 4.4);
            else if (t < 60) walk(1.5, 1.4);
            else walk(0.2, -4.4);
        }, () -> at(0.2, 3.25, -4.4, 0.5));
        add("il ouvre la trappe et descend dans la cale", 90, () -> { }, t -> {
            if (t == 2) face(0, 3.4, -2.7);
            else if (t == 6) click();
            else if (t > 30 && t < 60) walk(0, -2.4);
            else if (t >= 60) walk(-0.4, -3.4);
        }, () -> at(-0.4, 0.75, -3.4, 0.5));
        add("il ouvre un coffre", 30, () -> face(-1.6, 1.4, -3.4), t -> {
            if (t == 4) click();
        }, () -> {
            boolean chest = mc.player.containerMenu instanceof ChestMenu;
            log("coffre ouvert " + chest + ", couvercles " + ship().open());
            return chest && (ship().open() & ShipPlan.CHEST << 1) != 0;
        });
        add("photo voilier cale", 6, () -> {
            mc.setScreen(null);
            face(-1, 1.2, -5.4);
        }, null, null);
        add("il remonte par l'echelle", 90, () -> mc.player.closeContainer(), t -> {
            if (t < 30) walk(0, -2.35);
            else {
                face(0, 6, 3);
                mc.options.keyUp.setDown(ShipClient.spot().z < 0.2);
            }
        }, () -> ShipClient.mine() != null && Math.abs(ShipClient.spot().y - 3.25) < 0.4);
        add("il grimpe aux haubans jusqu'au nid", 150, () -> { }, t -> {
            if (t < 40) walk(2.3, 0.8);
            else {
                Vec3 at = ShipClient.spot();
                if (at.y < 12) face(at.x + 1, at.y + 2.4, 0.7);
                mc.options.keyUp.setDown(at.y < 12);
            }
        }, () -> at(0.6375, 12.3125, 0, 0.6));
        add("photo voilier depuis le nid", 10, () -> {
            face(0.2, 4, 14);
        }, null, null);
        add("il meurt et renait dans sa couchette", 300, () -> server(net.minecraft.server.level.ServerPlayer::kill), t -> {
            if (t == 100) {
                mc.player.respawn();
                mc.setScreen(null);
            }
        }, () -> ShipClient.mine() != null && at(-0.9742, 2.25, 5.75, 0.6));
        add("il quitte la partie et revient", 900, () -> {
            from = ShipClient.spot();
            mc.level.disconnect();
            mc.disconnect(new net.minecraft.client.gui.screens.GenericMessageScreen(net.minecraft.network.chat.Component.empty()));
            mc.setScreen(new net.minecraft.client.gui.screens.TitleScreen());
        }, t -> {
            if (t == 60) mc.createWorldOpenFlows().openWorld("op_test", () -> log("le monde ne se rouvre pas"));
            // le jeu demande s'il faut une copie de secours : le deuxieme bouton continue sans
            if (mc.screen instanceof net.minecraft.client.gui.screens.BackupConfirmScreen ask) for (var child : List.copyOf(ask.children())) {
                if (child instanceof net.minecraft.client.gui.components.Button button && button.getMessage().getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents words
                        && words.getKey().equals("selectWorld.backupJoinSkipButton")) button.onPress();
            }
            if (t % 200 == 0) log("ecran " + (mc.screen == null ? "aucun" : mc.screen.getClass().getSimpleName()) + ", bateau " + (mc.level == null || ship() == null ? "absent" : "la"));
        }, () -> {
            log("etait en " + from);
            return ShipClient.mine() != null && ShipClient.spot().distanceTo(from) < 0.2;
        });
        add("il remonte sur le pont", 110, () -> { }, t -> {
            if (t < 25) walk(1.4, 4.4);
            else if (t < 60) walk(1.5, 1.4);
            else walk(1.4, -1.6);
        }, () -> at(1.4, 3.25, -1.6, 0.5));
        add("il saute a la mer", 90, () -> {
            from = ship().position();
        }, t -> {
            // par la coupee, a tribord
            if (t < 20) walk(1.8, -0.3);
            else {
                face(12, 3, -0.3);
                mc.options.keyUp.setDown(t < 70);
            }
        }, () -> {
            log("dans l'eau " + mc.player.isInWater() + ", bateau a " + ship().distanceTo(mc.player));
            return ShipClient.mine() == null;
        });
    }

    private ShipTrial() {}
}
