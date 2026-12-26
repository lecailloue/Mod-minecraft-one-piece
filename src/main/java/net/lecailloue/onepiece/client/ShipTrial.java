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

/** Une promenade a bord du voilier, puis du grand navire, faite avec les vraies touches d'un joueur en survie : chaque etape dit ou il en est, et prend parfois une photo. */
final class ShipTrial {
    private record Step(String name, int ticks, Runnable first, IntConsumer each, BooleanSupplier check) {}

    private static final List<Step> STEPS = new ArrayList<>();
    private static final int X = -2700, Z = -1000;
    private static final String SHADER = System.getenv("SHADERTEST");
    /** Lesquels essayer ; et seulement le sillage. */
    private static final boolean VOILIER = false, NAVIRE = true, ONLY_WAKE = false;
    private static final java.util.Set<String> SHORT = java.util.Set.of("arrivee en mer", "il met le voilier a l'eau", "il monte a bord d'un clic sur la coque", "il marche jusqu'a l'avant",
            "il monte l'escalier", "il prend la barre", "il hisse les voiles", "photo voilier sillage de cote", "photo voilier sillage vu du ciel",
            "navire : arrivee en mer", "navire : a l'eau", "photo navire au mouillage", "navire : a bord", "photo navire salle commune", "navire : dans la cale", "photo navire cale", "photo navire escalier de la cale", "navire : a la barre", "navire : voiles", "photo navire pont",
            "photo navire sillage de cote", "photo navire sillage vu du ciel", "photo navire a la barre");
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
            if (VOILIER) plan();
            if (NAVIRE) great();
            // avec un shader, l'ordinateur d'essai est lent : seulement de quoi voir le sillage et les lanternes
            if (SHADER == null) STEPS.removeIf(step -> step.name.endsWith("la nuit") || ONLY_WAKE && !SHORT.contains(step.name) && !step.name.startsWith("photo voilier sillage") && !step.name.startsWith("il vire"));
            else STEPS.removeIf(step -> !SHORT.contains(step.name) && !step.name.endsWith("la nuit"));
        }
        ShipClient.witness = ShipTrial::log;
        try {
            return play(mc);
        } catch (RuntimeException e) {
            // le bateau a disparu : on passe au suivant
            OnePieceMod.LOGGER.error("[CLIENTTEST] voilier : " + STEPS.get(Math.min(index, STEPS.size() - 1)).name + " : ECHEC", e);
            while (++index < STEPS.size() && !STEPS.get(index).name.endsWith("arrivee en mer")) { }
            if (index >= STEPS.size()) return true;
            release();
            left = STEPS.get(index).ticks;
            STEPS.get(index).first.run();
            return false;
        }
    }

    private static boolean play(Minecraft mc) {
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
        }, () -> ship() != null && Math.abs(ship().getY() + ship().plan.draft - 62 - 8 / 9.0) < 0.01 && mc.player.getInventory().getItem(0).isEmpty());
        add("photo voilier au mouillage", 30, () -> outside(17, 7, -15), null, null);
        add("il monte a bord d'un clic sur la coque", 20, () -> face(3, 2.2, 0.8), t -> {
            if (t == 5) click();
        }, () -> at(ship().plan.gangways[0][0], ship().plan.gangways[0][1], ship().plan.gangways[0][2], 0.5));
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
        }, () -> at(1.3, 2.25, 3.6, 0.5) && (ship().open() & 1) != 0);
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
            log("coffre ouvert " + chest + ", couvercle " + ship().lid(1));
            return chest && ship().lid(1);
        });
        add("photo voilier cale", 6, () -> {
            mc.setScreen(null);
            face(-1, 1.2, -5.4);
        }, null, null);
        add("dans la cale, il passe a cote de l'echelle sans y monter", 110, () -> mc.player.closeContainer(), t -> {
            if (t < 30) walk(-0.8, -2.8);
            else if (t < 70) walk(-0.8, 1.2);
            else walk(-0.8, -2.8);
            slip = t == 0 ? 9 : t >= 30 && t < 70 ? Math.max(slip == 9 ? -9 : slip, ShipClient.spot().z) : slip;
        }, () -> {
            log("alle jusqu'en " + slip);
            return slip > 0.5 && Math.abs(ShipClient.spot().y - 0.75) < 0.3;
        });
        add("il remonte par l'echelle", 90, () -> { }, t -> {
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

    // ------------------------------------------------------------------ le grand navire

    /** Un coin de mer profonde, avec de quoi naviguer longtemps vers le nord puis le nord-est. */
    private static int[] deep() {
        for (int ring = 0; ring < 40; ring++) for (int k = 0; k < 8; k++) {
            int x = X + (int) (Math.cos(k * Math.PI / 4) * ring * 150), z = Z + (int) (Math.sin(k * Math.PI / 4) * ring * 150);
            double worst = 0;
            for (int dz = -60; dz <= 900 && worst < 52; dz += 30) for (int dx = -90; dx <= 0.9 * Math.max(0, dz) + 90 && worst < 52; dx += 30) worst = Math.max(worst, net.lecailloue.onepiece.world.Terrain.height(x + dx, z - dz));
            if (worst < 52) return new int[]{x, z, (int) worst};
        }
        return new int[]{X, Z, 99};
    }

    private static int leg;

    /** Les escaliers du navire, d'un etage a l'autre : de la cale a la salle commune puis aux cabines, au jardin, et a la barre. */
    private static final double[][] CABINS = {{0.6, -10.9}, {3, -10.9}, {3, -4.5}, {0.3, -4.6}, {0.3, 0.1}, {-6.4, 0.1}, {-6.4, 5.8}, {-3.5, 11.2}, {-3.5, 17}},
            BED = {{1, 16.9}, {1, 0.1}, {3.2, 0}, {7.05, -1.6}}, GARDEN = {{3.2, 0}, {1, 0.1}, {1, 16.9}, {3.5, 17.2}, {3.5, 12.1}, {0, 12.2}, {0, 6.5}, {-1.2, 5}, {-1.2, 3}, {-0.3, 2.3}},
            BOW = {{-2.9, 0}, {-4.2, -2}, {-4.2, -4.8}, {-7.2, -8.2}, {-7.2, -11.5}, {-6.8, -12.8}, {-6.8, -17.15}, {-0.05, -17.1}},
            AFT = {{-6.8, -17.15}, {-6.8, -12.8}, {-7.2, -11.5}, {-7.2, -8.2}, {-4.2, -4.8}, {-4.2, -2}, {-2.9, 0}, {-0.3, 2.3}},
            DOWN = {{-1.2, 3}, {-1.2, 5}, {0, 6.5}, {0, 12.2}, {3.5, 12.1}, {3.5, 17.2}, {1, 16.9}, {1, 0.1}, {3.2, 0}, {7.05, -1.6}},
            OUT = {{3.2, 0}, {1, 0.1}, {1, 16.9}, {-3.5, 17}, {-3.5, 11.2}, {5.4, 7}, {6.3, 5}, {6.3, 0.1}, {7.5, -1.5}};

    /** Suit ces etapes (x, z) l'une apres l'autre. */
    private static void route(int t, double[]... points) {
        if (t == 0) leg = 0;
        Vec3 at = ShipClient.spot();
        if (leg < points.length && mc().player.onGround() && Math.hypot(at.x - points[leg][0], at.z - points[leg][1]) < 0.17) leg++;
        mc().options.keyUp.setDown(leg < points.length);
        if (leg < points.length) face(points[leg][0], at.y + 1.62, points[leg][1]);
    }

    /** Une camera a cette place du navire, tournee vers cet autre point. */
    private static void view(double x, double y, double z, double tx, double ty, double tz) {
        outside(x, y, z);
        Vec3 at = ship().toWorld(x, y, z), to = ship().toWorld(tx, ty, tz).subtract(at);
        var eye = mc().getCameraEntity();
        eye.moveTo(at.x, at.y - eye.getEyeHeight(), at.z, (float) Math.toDegrees(Math.atan2(-to.x, to.z)), (float) -Math.toDegrees(Math.atan2(to.y, Math.hypot(to.x, to.z))));
        ((ArmorStand) eye).yHeadRot = ((ArmorStand) eye).yHeadRotO = eye.getYRot();
    }

    private static boolean dry() {
        var p = mc().player;
        var there = mc().getSingleplayerServer().getPlayerList().getPlayers().get(0);
        log("sec ? eau " + p.isInWater() + ", yeux " + p.isUnderWater() + ", camera " + mc().gameRenderer.getMainCamera().getFluidInCamera() + ", serveur " + there.isInWater() + " " + there.isUnderWater() + ", air " + there.getAirSupply()
                + ", bloc " + mc().level.getBlockState(p.blockPosition()));
        return !p.isInWater() && !p.isUnderWater() && !there.isInWater() && !there.isUnderWater() && mc().gameRenderer.getMainCamera().getFluidInCamera() == net.minecraft.world.level.material.FogType.NONE
                && there.getAirSupply() == there.getMaxAirSupply() && mc().level.getBlockState(p.blockPosition()).getFluidState().is(net.minecraft.tags.FluidTags.WATER);
    }

    private static void great() {
        Minecraft mc = mc();
        int[] spot = deep();
        int gx = spot[0], gz = spot[1];
        add("navire : arrivee en mer", 700, () -> {
            log("mer profonde en " + gx + " " + gz + ", fond au plus haut " + spot[2]);
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            server(p -> {
                var level = p.server.getLevel(Travel.GRAND_LINE);
                for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) level.setBlockAndUpdate(new BlockPos(gx + x, 63, gz + z), Blocks.OAK_PLANKS.defaultBlockState());
                Powers.setFruit(p, Fruit.NONE);
                p.setGameMode(GameType.SURVIVAL);
                for (ShipEntity old : ShipDeck.fleet(level)) old.discard();
                p.teleportTo(level, gx + 0.5, 64, gz + 0.5, 90, 24);
                p.setInvulnerable(true);
                p.server.overworld().setDayTime(4000);
                p.getInventory().setItem(0, new ItemStack(OnePieceMod.GREAT_SHIP_ITEM.get()));
                p.getInventory().selected = 0;
            });
        }, null, null);
        add("navire : a l'eau", 60, () -> {
            mc.player.getInventory().selected = 0;
            mc.player.setYRot(90);
            mc.player.setXRot(24);
        }, t -> {
            if (t == 8) click();
        }, () -> ship() != null && ship().plan.draft == 6 && Math.abs(ship().getY() + 6 - 62 - 8 / 9.0) < 0.01);
        add("photo navire au mouillage", 40, () -> view(52, 24, -44, 0, 15, -2), null, null);
        add("navire : a bord", 30, () -> {
            Vec3 at = ship().toLocal(mc.player.position());
            log("le joueur est en " + at);
            face(Math.signum(at.x) * 8.4, 8, at.z);
        }, t -> {
            if (t == 5) click();
        }, () -> Math.abs(ShipClient.spot().y - 6.25) < 0.05 && Math.abs(Math.abs(ShipClient.spot().x) - 7.5) < 0.5 && ShipClient.mine() != null);
        add("photo navire salle commune", 20, () -> {
            server(p -> {
                ShipEntity s = ShipDeck.fleet(p.level()).get(0);
                for (int i = 0; i < s.plan.doors.length; i++) if ((s.open() >> i & 1) == 0) s.use(p, net.lecailloue.onepiece.ship.ShipPlan.DOOR + i);
            });
            face(-2, 7.2, 12);
        }, null, null);
        // dans l'essai avec un shader, l'ordinateur est trop lent pour la promenade
        if (SHADER != null) add("navire : dans la cale", 40, () -> server(p -> ShipDeck.fleet(p.level()).get(0).put(p, 0.15, 1.25, -4.09)), null, ShipTrial::dry);
        else add("navire : descend a pied dans la cale", 190, () -> { }, t -> route(t, new double[]{5.4, -1.9}, new double[]{5.4, -5.6}, new double[]{3, -4.6}, new double[]{3, -10.9}, new double[]{0.6, -10.9}, new double[]{0.15, -4.1}), () -> at(0.15, 1.25, -4.09, 0.6) && dry());
        add("photo navire cale", 20, () -> face(-0.5, 2.2, 6), null, null);
        add("photo navire escalier de la cale", 20, () -> face(1.4, 6.2, -7), null, null);
        add("navire : il ouvre un coffre de la cale", 30, () -> face(-4.05, 2.9, -3.7), t -> {
            if (t == 6) click();
        }, () -> {
            boolean chest = mc.player.containerMenu instanceof ChestMenu;
            int open = -1;
            for (int i = 0; i < ship().plan.chests.length; i++) if (ship().lid(i)) open = i;
            log("coffre ouvert " + chest + ", numero " + (open + 1));
            return chest && open >= 0;
        });
        add("navire : remonte jusqu'aux cabines", 560, () -> mc.player.closeContainer(), t -> {
            if (t < 300) route(t, CABINS);
            else route(t - 300, BED);
        }, () -> at(7.05, 10.25, -1.6, 0.6));
        add("photo navire cabine", 12, () -> face(3, 11, 1.5), null, null);
        add("navire : monte au jardin", 340, () -> { }, t -> route(t, GARDEN), () -> at(-0.3, 14.25, 2.3, 0.6));
        add("photo navire jardin", 20, () -> face(0.5, 18, 14), null, null);
        add("navire : va a la proue", 230, () -> { }, t -> route(t, BOW), () -> at(-0.05, 17, -17.1, 0.6));
        if (SHADER != null) add("photo navire pont", 40, () -> {
            server(p -> {
                p.server.overworld().setDayTime(3000);
                ShipDeck.fleet(p.level()).get(0).put(p, -0.15, 14.25, 3);
            });
        }, t -> {
            if (t == 12) face(1, 13.5, -12);
        }, null);
        if (SHADER != null) add("navire : a la barre", 40, () -> server(p -> ShipDeck.fleet(p.level()).get(0).put(p, 0, 17, -17.06)), t -> {
            if (t == 12) face(0, 18.5, -18);
            else if (t == 16) click();
        }, () -> ShipClient.helm() != null);
        else add("navire : prend la barre", 40, () -> { }, t -> {
            if (t == 4) face(0, 18.5, -18);
            else if (t == 8) click();
        }, () -> ShipClient.helm() != null && at(0, 17, -17.0625, 0.05) && !mc.options.getCameraType().isFirstPerson());
        add("navire : voiles", 200, () -> from = ship().position(), t -> mc.options.keyUp.setDown(t < 12), () -> {
            double gone = ship().position().distanceTo(from);
            log("navire parcouru " + gone);
            return ship().sails() && gone > 80 && ship().pace() > 0.75;
        });
        add("photo navire a la barre", 12, () -> log("vue " + mc.options.getCameraType()), null, null);
        add("photo navire de derriere", 20, () -> {
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            mc.player.setXRot(24);
            mc.player.setYRot(ship().getYRot() + 20);
        }, null, null);
        add("photo navire sillage de cote", 4, () -> view(62, 30, 50, 0, 8, 14), null, null);
        add("photo navire sillage vu du ciel", 4, () -> view(26, 80, 74, 0, 6, 32), null, null);
        add("photo navire la nuit", 60, () -> server(p -> p.server.overworld().setDayTime(15000)), t -> {
            if (t == 50) view(50, 26, 46, 0, 12, 6);
        }, null);
        add("navire : vire a tribord", 70, () -> {
            server(p -> p.server.overworld().setDayTime(5000));
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            cap = ship().getYRot();
        }, t -> mc.options.keyRight.setDown(t < 45), () -> {
            float turned = net.minecraft.util.Mth.wrapDegrees(ship().getYRot() - cap);
            log("navire tourne de " + turned);
            return turned > 20;
        });
        add("navire : lache la barre et marche jusqu'au jardin en route", 230, () -> { }, t -> {
            mc.options.keyShift.setDown(t > 2 && t < 14);
            if (t >= 14) route(t - 14, AFT);
        }, () -> ShipClient.helm() == null && at(-0.3, 14.25, 2.3, 0.6) && ship().pace() > 0.7);
        add("navire : la nuit, descend dormir en route", 520, () -> server(p -> {
            p.server.overworld().setDayTime(13500);
            p.server.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(true, p.server);
        }), t -> {
            if (t < 440) route(t, DOWN);
            else if (t == 450) face(8.06, 10.9, -1.6);
            else if (t == 456) click();
        }, () -> {
            log("dort " + mc.player.isSleeping() + ", couchette " + ship().berth(mc.player));
            return mc.player.isSleeping();
        });
        add("navire : se reveille au pied du lit", 130, () -> { }, null, () -> !mc.player.isSleeping() && at(7.0938, 10.25, -1.625, 0.6) && ship().pace() > 0.7);
        add("navire : revient a la coupee et saute a la mer", 450, () -> mc.setScreen(null), t -> {
            if (t < 360) route(t, OUT);
            else {
                face(20, 6, -1.5);
                mc.options.keyUp.setDown(t < 410);
            }
        }, () -> {
            log("dans l'eau " + mc.player.isInWater() + ", bateau a " + ship().distanceTo(mc.player));
            return ShipClient.mine() == null && mc.player.isInWater();
        });
        add("barque : il monte dans une barque", 260, () -> server(p -> {
            var level = p.serverLevel();
            p.teleportTo(level, gx + 0.5, 64, gz + 12.5, 0, 24);
            var boat = new net.minecraft.world.entity.vehicle.Boat(level, gx + 0.5, 63.2, gz + 12.5);
            level.addFreshEntity(boat);
            p.startRiding(boat, true);
        }), t -> mc.options.keyUp.setDown(t > 190), () -> mc.player.getVehicle() instanceof net.minecraft.world.entity.vehicle.Boat);
        add("photo barque sillage", 50, () -> {
            server(p -> p.server.overworld().setDayTime(5000));
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            mc.player.setYRot(mc.player.getVehicle().getYRot());
            mc.player.setXRot(38);
        }, t -> {
            mc.options.keyUp.setDown(true);
            mc.player.setYRot(mc.player.getVehicle().getYRot());
        }, () -> {
            var boat = mc.player.getVehicle();
            log("barque " + Math.hypot(boat.getX() - boat.xo, boat.getZ() - boat.zo) + " blocs par tick, surface " + ShipWake.surface(boat) + ", barque a " + boat.getY());
            return true;
        });
        add("photo barque en virage", 40, () -> { }, t -> {
            mc.options.keyUp.setDown(true);
            mc.options.keyRight.setDown(true);
        }, null);
    }

    private ShipTrial() {}
}
