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

/** Une promenade a bord du voilier, puis du grand navire, faite avec les vraies touches d'un joueur en survie : chaque etape dit ou il en est, et prend parfois une photo. */
final class ShipTrial {
    private record Step(String name, int ticks, Runnable first, IntConsumer each, BooleanSupplier check) {}

    private static final List<Step> STEPS = new ArrayList<>();
    private static final int X = -2700, Z = -1000;
    private static final String SHADER = System.getenv("SHADERTEST");
    /** Lesquels essayer ; et seulement le sillage. */
    private static final boolean VOILIER = true, NAVIRE = true, ONLY_WAKE = false;
    private static final java.util.Set<String> SHORT = java.util.Set.of("arrivee en mer", "il met le voilier a l'eau", "il monte a bord d'un clic sur la coque", "il marche jusqu'a l'avant",
            "il monte l'escalier", "il prend la barre", "il hisse les voiles", "photo voilier sillage de cote", "photo voilier sillage vu du ciel",
            "navire : arrivee en mer", "navire : a l'eau", "photo navire au mouillage", "navire : a bord", "photo navire salle commune", "navire : dans la cale", "photo navire cale", "photo navire escalier de la cale", "navire : a la barre", "navire : voiles", "photo navire pont",
            "photo navire sillage de cote", "photo navire sillage vu du ciel", "photo navire a la barre",
            "tortue : arrivee en mer", "tortue : a l'eau", "photo tortue au mouillage", "tortue : a bord", "tortue : dans la cale", "photo tortue cale", "photo tortue marche", "tortue : devant la barre", "tortue : prend la barre", "tortue : voiles", "photo tortue sillage",
            "crabe : arrivee en mer", "crabe : a l'eau", "photo crabe au mouillage", "crabe : a bord", "photo crabe restaurant",
            "hirondelle : arrivee en mer", "hirondelle : a l'eau", "photo hirondelle au mouillage", "hirondelle : a bord", "photo hirondelle cale",
            "raie : arrivee en mer", "raie : a l'eau", "photo raie au mouillage", "raie : a bord", "photo raie baie", "raie : il plonge avec celle de la baie", "raie : la capsule va ou il regarde", "photo raie capsule sous l'eau", "raie : il en sort et se retrouve dans la baie",
            "corbeau : arrivee en mer", "corbeau : a l'eau", "photo corbeau au mouillage", "corbeau : a bord", "corbeau : il leve la brume", "photo corbeau brume", "photo corbeau pont dans la brume",
            "ecarlate : arrivee en mer", "ecarlate : a l'eau", "photo ecarlate au mouillage", "ecarlate : a bord", "photo ecarlate batterie", "ecarlate : devant la barre", "ecarlate : prend la barre", "ecarlate : voiles", "ecarlate : la bordee", "photo ecarlate bordee", "photo ecarlate sous voiles",
            "radeau : arrivee en mer", "radeau : a l'eau", "photo radeau au mouillage", "radeau : a bord", "radeau : devant la barre", "radeau : prend la barre", "radeau : voiles", "photo radeau a la barre", "photo radeau sous voiles", "loutre : arrivee en mer", "loutre : a l'eau", "photo loutre au mouillage", "loutre : a bord", "loutre : devant la barre", "loutre : prend la barre", "loutre : voiles", "photo loutre a la barre", "photo loutre sous voiles", "cocotte : arrivee en mer", "cocotte : a l'eau", "photo cocotte au mouillage", "cocotte : a bord", "cocotte : devant la barre", "cocotte : prend la barre", "cocotte : voiles", "photo cocotte a la barre", "photo cocotte sous voiles", "espadon : arrivee en mer", "espadon : a l'eau", "photo espadon au mouillage", "espadon : a bord", "espadon : devant la barre", "espadon : prend la barre", "espadon : voiles", "photo espadon a la barre", "photo espadon sous voiles");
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
            others();
            // avec un shader, l'ordinateur d'essai est lent : seulement de quoi voir le sillage et les lanternes
            if (SHADER == null || COURSE) STEPS.removeIf(step -> step.name.endsWith("la nuit") || ONLY_WAKE && !SHORT.contains(step.name) && !step.name.startsWith("photo voilier sillage") && !step.name.startsWith("il vire"));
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
    private static int[] deep() { return deep(900, 0.9); }

    private static int[] deep(int length, double slant) {
        for (int ring = 0; ring < 40; ring++) for (int k = 0; k < 8; k++) {
            int x = X + (int) (Math.cos(k * Math.PI / 4) * ring * 150), z = Z + (int) (Math.sin(k * Math.PI / 4) * ring * 150);
            double worst = 0;
            for (int dz = -60; dz <= length && worst < 52; dz += 30) for (int dx = -90; dx <= slant * Math.max(0, dz) + 90 && worst < 52; dx += 30) worst = Math.max(worst, net.lecailloue.onepiece.world.Terrain.height(x + dx, z - dz));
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
                for (int i = 0; i < s.plan.doors.length; i++) if ((s.open() >> i & 1) == 0) s.use(p, ShipPlan.DOOR + i);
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
        look("navire pied de l'escalier du jardin", v(4.69, 10.25, 18.28), v(0, 10.4, 17.4));
        add("navire : du couloir, il rejoint l'escalier du jardin et le monte sans sauter", 120, () -> put(0.4, 10.25, 16.9), t -> {
            if (t >= 12) route(t - 12, new double[][]{{1.1, 18.1}, {3.2, 18.1}, {3.5, 12.1}});
        }, () -> at(3.5, 14.25, 12.1, 0.6));
        add("navire : il le monte de biais, le long de la rampe", 80, () -> put(3, 10.25, 17.5), t -> {
            if (t < 12) return;
            Vec3 at = ShipClient.spot();
            face(at.x + 2.4, at.y + 1.62, at.z - 4);
            mc.options.keyUp.setDown(true);
        }, () -> Math.abs(ShipClient.spot().y - 14.25) < 0.05);
        add("navire : revient a sa couchette", 20, () -> put(7.05, 10.25, -1.6), null, null);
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
            else if (t == 450) face(7.62, 10.7, -1.7);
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

    // ------------------------------------------------------------------ le Crabe Rouge, la Tortue d'Ambre et l'Hirondelle

    /** Lesquels essayer. */
    private static final java.util.Set<String> OTHERS = java.util.Set.of("crabe", "tortue", "hirondelle", "raie", "corbeau", "ecarlate", "radeau", "loutre", "cocotte", "espadon");
    /** De la coupee a la barre, a pied. */
    private static final double[][] CRAB_UP = {{2.44, 4}, {0.52, -0.33}, {-0.74, 8.26}, {-0.61, 15.63}, {-3.0, 15.93}}, CRAB_ROOF = {{-2.9, 8.52}, {-4.57, 0.04}, {-0.14, -5.53}},
            TURTLE_UP = {{4.39, 0.73}, {0.53, 0.55}, {-2.85, -0.79}, {-5.11, 6.05}, {-5.1, 8.07}, {-4.2, 10.76}, {-0.12, 13.04}}, SWALLOW_UP = {{-0.44, -5.97}, {-3.45, -1.96}, {-3.77, 2.26}, {1.72, 4.45}},
            RAY_UP = {{3.78, 13.85}, {0.15, 14.46}}, RAVEN_UP = {{5.45, 2.89}, {3.17, 14.66}, {0.18, 15.7}}, SCARLET_UP = {{5.59, 9.51}, {5.55, 13.53}, {0.16, 16.08}};

    /** Le serveur le pose la, toutes portes ouvertes. */
    private static void put(double x, double y, double z) {
        server(p -> {
            ShipEntity s = ShipDeck.fleet(p.level()).get(0);
            for (int i = 0; i < s.plan.doors.length; i++) if (!s.state(i)) s.use(p, ShipPlan.DOOR + i);
            s.put(p, x, y, z);
        });
    }

    /** Pose la, il vise ce point et clique. */
    private static void press(String name, double[] from, double[] to, int wait, BooleanSupplier check) {
        add(name, 26 + wait, () -> {
            mc().player.closeContainer();
            mc().setScreen(null);
            put(from[0], from[1], from[2]);
        }, t -> {
            if (t == 14) face(to[0], to[1], to[2]);
            else if (t == 20) click();
        }, check);
    }

    private static double[] v(double... v) { return v; }

    /** L'onglet Bateau, vu de ce bateau. */
    private static void tab(String name) {
        Minecraft mc = mc();
        add(name + " : ouvre l'onglet Bateau", 12, () -> {
            mc.player.closeContainer();
            mc.setScreen(new SkillScreen());
        }, t -> {
            if (t == 4) poke(43, 174);
        }, () -> mc.screen instanceof SkillScreen);
        add("photo " + name + " onglet bateau", 3, () -> { }, null, null);
        add(name + " : le referme", 3, () -> mc.setScreen(null), null, null);
    }

    /** Clique dans l'arbre de competences, en pixels de son dessin de 400 sur 226. */
    private static void poke(double x, double y) {
        Minecraft mc = mc();
        if (!(mc.screen instanceof SkillScreen screen)) return;
        float scale = Math.min(1F, Math.min((screen.width - 6) / 400F, (screen.height - 6) / 226F));
        screen.mouseClicked(Math.round((screen.width - 400 * scale) / 2F) + x * scale, Math.round((screen.height - 226 * scale) / 2F) + y * scale, 0);
    }

    /** Une photo prise par ses propres yeux, de cette place. */
    private static void look(String name, double[] from, double[] to) {
        add("photo " + name, 30, () -> {
            mc().player.closeContainer();
            mc().setScreen(null);
            mc().options.setCameraType(CameraType.FIRST_PERSON);
            put(from[0], from[1], from[2]);
        }, t -> {
            if (t == 14) face(to[0], to[1], to[2]);
        }, null);
    }

    private static void sea(String name, java.util.function.Supplier<? extends net.minecraft.world.item.Item> item, int wait, int gx, int gz) {
        Minecraft mc = mc();
        add(name + " : arrivee en mer", wait, () -> {
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            server(p -> {
                var level = p.server.getLevel(Travel.GRAND_LINE);
                for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) level.setBlockAndUpdate(new BlockPos(gx + x, 63, gz + z), Blocks.OAK_PLANKS.defaultBlockState());
                Powers.setFruit(p, Fruit.NONE);
                p.stopRiding();
                p.setGameMode(GameType.SURVIVAL);
                for (ShipEntity old : ShipDeck.fleet(level)) old.discard();
                p.teleportTo(level, gx + 0.5, 64, gz + 0.5, 90, 24);
                p.setInvulnerable(true);
                p.server.overworld().setDayTime(4000);
                p.getInventory().setItem(0, new ItemStack(item.get()));
                p.getInventory().selected = 0;
            });
        }, null, null);
        add(name + " : a l'eau", 60, () -> {
            mc.player.getInventory().selected = 0;
            mc.player.setYRot(90);
            mc.player.setXRot(24);
        }, t -> {
            if (t == 8) click();
        }, () -> ship() != null && ship().plan.name.equals(name) && Math.abs(ship().getY() + ship().plan.draft - 62 - 8 / 9.0) < 0.01);
        add(name + " : a bord", 30, () -> {
            Vec3 at = ship().toLocal(mc.player.position());
            log("le joueur est en " + at);
            if (ship().plan.reach < 11) face(Math.signum(at.x) * Math.max(0.3, Math.abs(at.x) - 3.2), ship().plan.deck + 0.2, at.z);
            else face(Math.signum(at.x) * (ship().plan.beam - 0.6), ship().plan.draft + 1.6, at.z);
        }, t -> {
            if (t == 5) click();
        }, () -> ShipClient.mine() != null && java.util.Arrays.stream(ship().plan.gangways).anyMatch(g -> at(g[0], g[1], g[2], 0.3)));
    }

    /** Il prend la barre et file toutes voiles dehors. */
    private static void sail(String name, double[] seat, double[] wheel) {
        Minecraft mc = mc();
        if (SHADER != null) add(name + " : devant la barre", 20, () -> put(seat[0], seat[1], seat[2]), null, null);
        add(name + " : prend la barre", 40, () -> { }, t -> {
            if (t == 4) face(wheel[0], wheel[1], wheel[2]);
            else if (t == 8) click();
        }, () -> ShipClient.helm() != null && at(seat[0], seat[1], seat[2], 0.05) && !mc.options.getCameraType().isFirstPerson());
        add(name + " : voiles", 260, () -> from = ship().position(), t -> mc.options.keyUp.setDown(t < 12), () -> {
            log(name + " parcouru " + ship().position().distanceTo(from) + ", " + ship().pace() * 20 + " blocs par seconde");
            return ship().sails() && ship().pace() > 0.96 * ship().cruise();
        });
    }

    /** Son ordinateur se fige pendant que le bateau file : quand il se reveille, il est toujours a la barre. */
    private static void freeze(String name, int seconds) {
        add(name + " : son ordinateur se fige " + seconds + " secondes", 50, () -> {
            from = ship().position();
            try {
                Thread.sleep(seconds * 1000L);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, null, () -> {
            log("apres le gel : bateau " + (ship() == null ? "absent" : ship().position().distanceTo(from) + " plus loin, " + ship().pace() * 20 + " blocs par seconde") + ", a la barre " + (ShipClient.helm() != null));
            return ship() != null && ShipClient.helm() != null && ship().position().distanceTo(from) > seconds * 20 * 0.8 * ship().cruise();
        });
    }

    /** Seulement la course : au dernier niveau, tient-elle ses cinquante blocs par seconde dans une mer jamais vue, quelle que soit la distance de rendu ? */
    private static final boolean COURSE = false;
    private static double least, sum, worst;
    private static int slow, still, count;
    private static long clock;

    private static void course() {
        Minecraft mc = mc();
        int[] spot = deep(2600, 0);
        log("la course part de " + spot[0] + ", " + spot[1] + ", fond " + spot[2]);
        sea("hirondelle", OnePieceMod.SWALLOW_ITEM, 700, spot[0], spot[1]);
        // une petite fenetre : sans carte graphique, c'est l'image qui prendrait tout le temps du processeur
        add("course : petite fenetre", 20, () -> org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().getWindow(), 320, 180), null, null);
        add("course : devant la barre", 20, () -> put(1.75, 7.875, 4.5), null, null);
        sail("hirondelle", v(1.75, 7.875, 4.5), v(1.75, 9.4, 3.5));
        run(8);
        add("course : il lache la barre", 40, () -> { }, t -> mc.options.keyShift.setDown(t > 2 && t < 8), null);
        add("course : les meilleures voiles", 30, () -> server(p -> p.giveExperienceLevels(60)), t -> {
            if (t >= 10 && t < 20 && t % 2 == 0) net.neoforged.neoforge.network.PacketDistributor.sendToServer(new net.lecailloue.onepiece.ship.ShipNet.Refit(ship().getId(), 0));
        }, () -> ship().refit(0) == 5 && Math.abs(ship().cruise() - 2.5) < 1.0E-6);
        add("course : encore a la barre", 20, () -> put(1.75, 7.875, 4.5), null, null);
        sail("hirondelle", v(1.75, 7.875, 4.5), v(1.75, 9.4, 3.5));
        add("photo course a la barre", 4, () -> { }, null, null);
        add("photo course sillage", 4, () -> view(34, 22, 40, 0, 4, 12), null, null);
        add("course : de nouveau par ses yeux", 6, () -> mc.setCameraEntity(mc.player), null, null);
        freeze("hirondelle", 3);
        for (int view : new int[]{6, 8, 10}) run(view);
    }

    /** Ce que le joueur voit de la mer autour du bateau : les colonnes a moins de trois cases de lui qui sont arrivees, et celles qui sont dessinees. */
    private static int here, seen, all;

    private static void run(int view) {
        Minecraft mc = mc();
        add("course, distance de rendu " + view, 480, () -> {
            mc.options.renderDistance().set(view);
            least = 99;
            sum = worst = 0;
            slow = still = count = here = seen = all = 0;
        }, t -> {
            if (t == 100) {
                from = ship().position();
                clock = System.nanoTime();
            }
            if (t < 100) return;
            double pace = ship().pace() * 20;
            count++;
            BlockPos at = ship().blockPosition();
            for (int x = -3; x <= 3; x++) for (int z = -3; z <= 3; z++) {
                BlockPos p = new BlockPos(at.getX() + 16 * x, 62, at.getZ() + 16 * z);
                all++;
                if (mc.level.getChunkSource().hasChunk(p.getX() >> 4, p.getZ() >> 4)) here++;
                if (mc.levelRenderer.isSectionCompiled(p)) seen++;
            }
            sum += pace;
            least = Math.min(least, pace);
            if (pace < 0.98 * 20 * ship().cruise()) slow++;
            if (pace < 1) still++;
            if (t % 40 == 0) for (long tick : mc.getSingleplayerServer().getTickTimesNanos()) worst = Math.max(worst, tick / 1.0E6);
        }, () -> {
            log("distance de rendu " + view + " : moyenne " + sum / count + ", au moins " + least + ", " + slow + " ticks plus lents et " + still + " a l'arret sur " + count + ", pour de vrai "
                    + ship().position().distanceTo(from) * 1.0E9 / (System.nanoTime() - clock) + " blocs par seconde ; un tick du serveur " + mc.getSingleplayerServer().getAverageTickTimeNanos() / 1.0E6 + " ms, au pire " + worst + " ; mer arrivee "
                    + 100 * here / all + " %, dessinee " + 100 * seen / all + " %, " + mc.getFps() + " images par seconde");
            return slow < 20;
        });
    }

    private static void others() {
        Minecraft mc = mc();
        if (COURSE) {
            course();
            return;
        }
        int[] spot = deep();
        int gx = spot[0], gz = spot[1];
        if (OTHERS.contains("crabe")) {
            sea("crabe", OnePieceMod.CRAB_ITEM, 700, gx, gz);
            add("photo crabe au mouillage", 30, () -> view(-33, 13, -31, 0, 6, -1), null, null);
            look("crabe restaurant", v(0.8, 2, -4.5), v(-0.5, 2.9, -13));
            press("crabe : le four s'ouvre", v(1.1, 2, -12.64), v(0, 3.38, -14.75), 10, () -> {
                boolean stove = mc.player.containerMenu instanceof net.minecraft.world.inventory.SmokerMenu;
                server(p -> {
                    p.containerMenu.getSlot(0).set(new ItemStack(net.minecraft.world.item.Items.COD, 8));
                    p.containerMenu.getSlot(1).set(new ItemStack(net.minecraft.world.item.Items.COAL, 4));
                });
                return stove;
            });
            press("crabe : l'ilot de cuisine sert d'etabli", v(1.68, 2, -11.63), v(0, 2.63, -10.25), 10, () -> mc.player.containerMenu instanceof net.minecraft.world.inventory.CraftingMenu);
            press("crabe : la terrasse se replie", v(-4.4, 2, 1.4), v(-5.6, 3.25, 3.63), 64, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.TERRACE) && ship().state(net.lecailloue.onepiece.ship.ShipGear.FIRE));
            add("photo crabe terrasse repliee", 4, () -> view(-30, 12, 20, 0, 6, 2), null, null);
            add("crabe : il monte a pied, puis par l'echelle, jusqu'a la barre", 520, () -> put(5.125, 2, 1.25), t -> {
                Vec3 at = ShipClient.spot();
                if (t < 12) return;
                if (t < 240) route(t - 12 == 0 ? 0 : t, CRAB_UP);
                else if (at.y < 9.4 || at.z > 14.4 && t < 320) {
                    face(-3.125, at.y + 1.8, 13.6);
                    mc.options.keyUp.setDown(true);
                    leg = 0;
                } else route(t, CRAB_ROOF);
            }, () -> at(-0.14, 9.5, -5.53, 0.6));
            sail("crabe", v(0, 9.5, -5.5), v(0, 11, -6.5));
            add("photo crabe a la barre et ses pinces", 9, () -> KeyMapping.click(mc.options.keyAttack.getKey()), null, () -> ship().claps() > 0);
            add("photo crabe sillage", 4, () -> view(40, 26, 44, 0, 4, 10), null, null);
            add("crabe : la nuit, il dort en route", 60, () -> {
                mc.options.setCameraType(CameraType.FIRST_PERSON);
                server(p -> {
                    p.server.overworld().setDayTime(13500);
                    p.server.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(true, p.server);
                });
            }, t -> {
                mc.options.keyShift.setDown(t > 2 && t < 14);
                if (t == 18) put(2.43, 6, 6.01);
                else if (t == 34) face(4.22, 6.49, 6.63);
                else if (t == 40) click();
            }, () -> mc.player.isSleeping());
            add("crabe : se reveille au pied du lit", 130, () -> { }, null, () -> !mc.player.isSleeping() && at(3.25, 6, 6.625, 0.4));
        }
        if (OTHERS.contains("tortue")) {
            sea("tortue", OnePieceMod.TURTLE_ITEM, OTHERS.contains("crabe") ? 260 : 700, gx, gz);
            add("photo tortue au mouillage", 30, () -> view(35, 17, -36, 0, 9, -2), null, null);
            add("tortue : dans la cale", 40, () -> put(-1.2, 1.25, 2.16), null, ShipTrial::dry);
            add("photo tortue cale", 16, () -> face(0.4, 2.4, -9), null, null);
            look("tortue marche", v(2.1, 9.25, 7.4), v(0, 10, -6));
            press("tortue : le comptoir vend", v(1.6, 5.25, 5.9), v(2.5, 6.19, 8.25), 12, () -> {
                log("menu " + mc.player.containerMenu.getClass().getSimpleName() + ", ecran " + mc.screen);
                return mc.player.containerMenu instanceof net.minecraft.world.inventory.MerchantMenu menu && menu.getOffers().size() == 8;
            });
            add("photo tortue comptoir", 4, () -> server(p -> p.getInventory().setItem(20, new ItemStack(net.minecraft.world.item.Items.EMERALD, 9))), null, null);
            add("tortue : il achete trois perles d'un coup", 40, () -> { }, t -> {
                if (t == 6) mc.getConnection().send(new net.minecraft.network.protocol.game.ServerboundSelectTradePacket(2));
                else if (t == 14) mc.gameMode.handleInventoryMouseClick(mc.player.containerMenu.containerId, 2, 0, net.minecraft.world.inventory.ClickType.QUICK_MOVE, mc.player);
                else if (t == 24) mc.player.closeContainer();
            }, () -> {
                int pearls = mc.player.getInventory().countItem(net.minecraft.world.item.Items.ENDER_PEARL), left = mc.player.getInventory().countItem(net.minecraft.world.item.Items.EMERALD);
                log("perles " + pearls + ", emeraudes " + left);
                return pearls == 3 && left == 0;
            });
            press("tortue : il jette la ligne", v(-3.24, 10.5625, 19.86), v(-2.75, 10.5, 21.5), 4, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.LINE));
            add("tortue : ca mord, il ferre", 380, () -> backs = 0, t -> {
                if (ship().state(net.lecailloue.onepiece.ship.ShipGear.BITE)) backs++;
                else if (backs > 0) backs = -1;
                if (backs == 8) click();
            }, () -> {
                StringBuilder all = new StringBuilder();
                for (ItemStack stack : mc.player.getInventory().items) if (!stack.isEmpty()) all.append(stack).append(' ');
                log("dans la poche : " + all + ", ligne " + ship().state(net.lecailloue.onepiece.ship.ShipGear.LINE));
                return backs == -1 && !ship().state(net.lecailloue.onepiece.ship.ShipGear.LINE);
            });
            press("tortue : la grue descend sa caisse", v(2.35, 10.25, -13.64), v(0, 11.38, -13.56), 118, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.HOOK));
            add("photo tortue grue", 4, () -> view(24, 12, -34, 3, 8, -13), null, null);
            add("tortue : il monte a pied a la barre", 260, () -> put(5.5, 9.25, -1.5), t -> {
                if (t >= 12) route(t - 12, TURTLE_UP);
            }, () -> at(-0.12, 12.875, 13.04, 0.6));
            sail("tortue", v(0, 12.875, 13), v(0, 14.4, 12));
            add("photo tortue a la barre", 4, () -> { }, null, null);
            add("photo tortue sillage", 4, () -> view(42, 28, 46, 0, 6, 10), null, null);
        }
        if (OTHERS.contains("hirondelle")) {
            sea("hirondelle", OnePieceMod.SWALLOW_ITEM, OTHERS.size() > 1 ? 260 : 700, gx, gz);
            add("photo hirondelle au mouillage", 30, () -> view(-28, 12, -26, 0, 6, -1), null, null);
            tab("hirondelle");
            look("hirondelle cale", v(0.4, 1.25, -3.9), v(0.3, 2.2, 8));
            press("hirondelle : il lit la carte", v(-1.03, 4.75, -2.1), v(0.38, 5.75, -0.25), 6, () -> mc.screen instanceof ChartScreen);
            add("photo hirondelle carte", 4, () -> { }, null, null);
            press("hirondelle : il jette l'ancre", v(0.54, 4.75, -9.27), v(2.13, 5.63, -7.63), 4, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.ANCHOR));
            press("hirondelle : il met le canot a l'eau", v(-1.43, 10.625, 13.07), v(0, 11.18, 14.7), 84, () -> {
                for (var e : mc.level.entitiesForRendering()) if (e instanceof net.minecraft.world.entity.vehicle.Boat) return true;
                return false;
            });
            add("photo hirondelle canot et ancre", 4, () -> view(20, 11, 34, 0, 5, 8), null, null);
            press("hirondelle : il regarde dans la longue-vue", v(0.39, 10.625, 11.04), v(-1.88, 11.75, 10.44), 14, ShipClient::scoping);
            add("photo hirondelle longue-vue", 14, () -> {
                mc.player.setYRot(-60);
                mc.player.setXRot(3);
            }, null, ShipClient::scoping);
            press("hirondelle : il remonte le canot", v(-1.43, 10.625, 13.07), v(0, 11.18, 14.7), 80, () -> !ship().state(net.lecailloue.onepiece.ship.ShipGear.CANOE));
            press("hirondelle : il leve l'ancre", v(0.54, 4.75, -9.27), v(2.13, 5.63, -7.63), 4, () -> !ship().state(net.lecailloue.onepiece.ship.ShipGear.ANCHOR));
            add("hirondelle : il monte a pied a la barre", 220, () -> put(3.5, 4.75, -2.125), t -> {
                if (t >= 12) route(t - 12, SWALLOW_UP);
            }, () -> at(1.72, 7.875, 4.45, 0.6));
            sail("hirondelle", v(1.75, 7.875, 4.5), v(1.75, 9.4, 3.5));
            freeze("hirondelle", 5);
            add("photo hirondelle a la barre", 4, () -> { }, null, null);
            add("photo hirondelle sillage", 4, () -> view(32, 20, 38, 0, 4, 8), null, null);
        }
        if (OTHERS.contains("raie")) raie(gx, gz);
        if (OTHERS.contains("corbeau")) corbeau(gx, gz);
        if (OTHERS.contains("ecarlate")) ecarlate(gx, gz);
        if (OTHERS.contains("radeau")) radeau(gx, gz);
        if (OTHERS.contains("loutre")) loutre(gx, gz);
        if (OTHERS.contains("cocotte")) cocotte(gx, gz);
        if (OTHERS.contains("espadon")) espadon(gx, gz);
    }

    // ------------------------------------------------------------------ les petits bateaux

    private static void radeau(int gx, int gz) {
        Minecraft mc = mc();
        sea("radeau", OnePieceMod.RAFT_ITEM, STEPS.isEmpty() ? 700 : 400, gx, gz);
        press("radeau : le feu de camp sert a cuire", v(0.1, 0.76, -1.1), v(1.12, 1.1, -1.75), 24, () -> {
            boolean stove = mc.player.containerMenu instanceof net.minecraft.world.inventory.SmokerMenu;
            server(p -> {
                p.containerMenu.getSlot(0).set(new ItemStack(net.minecraft.world.item.Items.COD, 8));
                p.containerMenu.getSlot(1).set(new ItemStack(net.minecraft.world.item.Items.COAL, 4));
            });
            return stove;
        });
        // l'onglet Bateau : il paie un niveau de voiles et deux de coffres
        add("radeau : l'onglet Bateau", 24, () -> {
            mc.player.closeContainer();
            server(p -> {
                p.experienceLevel = 0;
                p.giveExperienceLevels(23);
            });
        }, t -> {
            if (t == 6) mc.setScreen(new SkillScreen());
            else if (t == 8) poke(110, 99);
            else if (t == 10) poke(330, 193);
            else if (t == 14) poke(366, 134);
            else if (t == 16) poke(330, 193);
            else if (t == 20) poke(330, 193);
        }, () -> {
            log("voiles " + ship().refit(0) + ", cale " + ship().refit(1) + ", niveaux " + mc.player.experienceLevel);
            return ship().refit(0) == 1 && ship().refit(1) == 2 && mc.player.experienceLevel == 2;
        });
        add("photo radeau onglet bateau", 3, () -> { }, null, null);
        press("radeau : son coffre a cinq rangees", v(0.5, 0.76, 1.05), v(1.5, 1.05, 1.05), 8, () -> mc.player.containerMenu instanceof ChestMenu menu && menu.getRowCount() == 5);
        add("photo radeau coffre agrandi", 3, () -> { }, null, null);
        add("photo radeau au mouillage", 40, () -> {
            mc.player.closeContainer();
            mc.setScreen(null);
            view(-6, 4.2, -7.5, 0, 1.9, 0);
        }, null, () -> SHADER != null || ship().state(net.lecailloue.onepiece.ship.ShipGear.FIRE));
        look("radeau pont", v(-0.28, 0.76, 2.9), v(0.4, 1.6, -2));
        add("radeau : il marche jusqu'a l'aviron", 60, () -> put(1.5, 0.76, -0.3), t -> {
            if (t >= 12) route(t - 12, new double[][]{{0.5, 1.4}, {-0.28, 2.4}});
        }, () -> at(-0.28, 0.76, 2.4, 0.5));
        sail("radeau", v(-0.28, 0.76, 2.5), v(0.36, 1.72, 2));
        add("photo radeau a la barre", 4, () -> { }, null, null);
        add("radeau : une armure sur le dos", 12, () -> server(p -> p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, new ItemStack(net.minecraft.world.item.Items.IRON_CHESTPLATE))), null, null);
        add("photo radeau a la barre en armure", 4, () -> { }, null, null);
        add("photo radeau sous voiles", 5, () -> view(6.5, 4, 8, 0, 2, 0), null, null);
    }

    private static void loutre(int gx, int gz) {
        Minecraft mc = mc();
        sea("loutre", OnePieceMod.OTTER_ITEM, STEPS.isEmpty() ? 700 : 260, gx, gz);
        press("loutre : il jette la ligne", v(0.7, 0.9, 1.85), v(1.85, 1.75, 1.85), 4, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.LINE));
        add("photo loutre au mouillage", 30, () -> view(-7.5, 4.5, -9.5, 0, 2.8, -0.5), null, null);
        look("loutre pont", v(0.3, 0.9, 4.6), v(-0.2, 1.5, -2));
        add("loutre : il marche du pont avant a la barre", 90, () -> put(0, 1.72, -3.2), t -> {
            if (t >= 12) route(t - 12, new double[][]{{0.45, -2}, {0.5, 0.6}, {0.55, 3.5}, {0.05, 4.1}});
        }, () -> at(0.05, 0.9, 4.1, 0.5));
        sail("loutre", v(0, 0.9, 4.05), v(0, 2, 3.35));
        add("photo loutre a la barre", 4, () -> { }, null, null);
        add("photo loutre sous voiles", 5, () -> view(7, 4.5, 10, 0, 3, 0), null, null);
    }

    private static void cocotte(int gx, int gz) {
        Minecraft mc = mc();
        sea("cocotte", OnePieceMod.HEN_ITEM, STEPS.isEmpty() ? 700 : 260, gx, gz);
        press("cocotte : il ramasse les oeufs", v(0.35, 0.95, 0.9), v(1.3, 1.25, 0.55), 8, () -> {
            log("oeufs " + mc.player.getInventory().countItem(net.minecraft.world.item.Items.EGG));
            return ship().state(net.lecailloue.onepiece.ship.ShipGear.LAID) && mc.player.getInventory().countItem(net.minecraft.world.item.Items.EGG) >= 2;
        });
        press("cocotte : le fourneau s'ouvre", v(0, 0.95, -0.55), v(0, 1.6, -1.6), 10, () -> mc.player.containerMenu instanceof net.minecraft.world.inventory.SmokerMenu);
        add("photo cocotte au mouillage", 30, () -> {
            mc.player.closeContainer();
            mc.setScreen(null);
            view(-6.8, 4.2, -8, 0, 1.9, -0.3);
        }, null, null);
        tab("cocotte");
        look("cocotte pont", v(0, 0.95, 2.45), v(0.4, 1.4, -1.5));
        sail("cocotte", v(0, 0.95, 2.45), v(0, 2.05, 1.75));
        add("photo cocotte a la barre", 4, () -> { }, null, null);
        add("photo cocotte sous voiles", 5, () -> view(7, 4.4, 8.5, 0, 2.2, 0), null, null);
    }

    private static void espadon(int gx, int gz) {
        Minecraft mc = mc();
        sea("espadon", OnePieceMod.SWORDFISH_ITEM, STEPS.isEmpty() ? 700 : 260, gx, gz);
        add("photo espadon au mouillage", 30, () -> view(-8, 5, -11.5, 0, 3.6, -1), null, null);
        look("espadon pont", v(0.35, 0.95, 4.5), v(-0.2, 1.5, -2));
        add("espadon : il marche du pont avant a la barre", 90, () -> put(0.2, 1.74, -3.9), t -> {
            if (t >= 12) route(t - 12, new double[][]{{0.55, -2.2}, {0.3, 0.3}, {0.45, 3.4}, {0.05, 4.05}});
        }, () -> at(0.05, 0.95, 4.05, 0.5));
        sail("espadon", v(0, 0.95, 4), v(0, 2.02, 3.3));
        add("espadon : il charge a vingt-cinq blocs par seconde", 22, () -> KeyMapping.click(mc.options.keyAttack.getKey()), null, () -> {
            log("elan " + ship().claps() + ", " + ship().pace() * 20 + " blocs par seconde");
            return ship().claps() > 0 && ship().pace() > 1.18;
        });
        add("photo espadon a la barre", 3, () -> { }, null, null);
        add("photo espadon sous voiles", 5, () -> view(8, 5, 12, 0, 3.6, 0), null, null);
        add("espadon : il lache la barre et dort", 60, () -> {
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            server(p -> p.server.overworld().setDayTime(13500));
        }, t -> {
            mc.options.keyShift.setDown(t > 2 && t < 14);
            if (t == 18) put(-0.2, 0.95, 1.4);
            else if (t == 34) face(-1.02, 1.4, 1.35);
            else if (t == 40) click();
        }, () -> mc.player.isSleeping());
        add("photo espadon couchette", 20, () -> mc.options.setCameraType(CameraType.THIRD_PERSON_BACK), null, null);
    }

    private static net.lecailloue.onepiece.ship.Capsule pod() { return mc().player.getVehicle() instanceof net.lecailloue.onepiece.ship.Capsule pod ? pod : null; }

    private static void raie(int gx, int gz) {
        Minecraft mc = mc();
        sea("raie", OnePieceMod.RAY_ITEM, STEPS.isEmpty() ? 700 : 400, gx, gz);
        add("photo raie au mouillage", 30, () -> view(-46, 20, -44, 0, 10, -2), null, null);
        look("raie baie", v(3.4, 1.25, -5), v(0, 2.4, -2));
        press("raie : l'enclume de l'atelier", v(-1.17, 5.25, 0.69), v(-2.75, 5.94, 2.25), 10, () -> mc.player.containerMenu instanceof net.minecraft.world.inventory.AnvilMenu);
        press("raie : il regarde dans le telescope", v(1.72, 16.5, 22.81), v(0, 17.5, 23.69), 14, ShipClient::scoping);
        press("raie : la potence met la capsule a l'eau", v(-5.02, 9.25, 2.67), v(-4.38, 10.19, 4.88), 170, () -> {
            for (var e : mc.level.entitiesForRendering()) if (e instanceof net.lecailloue.onepiece.ship.Capsule pod) {
                log("capsule en " + ship().toLocal(pod.position()) + ", dans l'eau " + pod.isInWater());
                return pod.isInWater();
            }
            return false;
        });
        add("photo raie capsule a l'eau", 4, () -> view(-24, 14, -8, -7, 7, 6), null, null);
        press("raie : il la remonte", v(-5.02, 9.25, 2.67), v(-4.38, 10.19, 4.88), 170, () -> !ship().state(net.lecailloue.onepiece.ship.ShipGear.POD));
        press("raie : il plonge avec celle de la baie", v(1.75, 1.25, -3.77), v(0, 2.75, -2.13), 20, () -> {
            log("capsule " + pod() + ", air " + mc.player.getAirSupply());
            return pod() != null;
        });
        add("raie : la capsule va ou il regarde", 46, () -> from = mc.player.position(), t -> {
            // le long de la quille, vers la poupe, en descendant un peu
            mc.player.setYRot(ship().getYRot() + 180);
            mc.player.setXRot(12);
            mc.options.keyUp.setDown(t < 40);
        }, () -> {
            Vec3 gone = mc.player.position().subtract(from);
            log("parti de " + gone + ", coque " + pod().hull() + ", effets " + mc.player.getActiveEffects().size());
            return pod() != null && gone.horizontalDistance() > 6 && gone.y < 0.2;
        });
        add("photo raie poste de pilotage de la capsule", 3, () -> { }, null, null);
        add("photo raie capsule sous l'eau", 6, () -> mc.options.setCameraType(CameraType.THIRD_PERSON_BACK), null, null);
        add("raie : il en sort et se retrouve dans la baie", 30, () -> mc.options.setCameraType(CameraType.FIRST_PERSON), t -> mc.options.keyShift.setDown(t > 2 && t < 8),
                () -> pod() == null && at(0, 1.25, -4.375, 0.5) && !ship().state(net.lecailloue.onepiece.ship.ShipGear.BAY));
        add("raie : il monte a pied a la barre", 190, () -> put(6, 9.25, -1.875), t -> {
            if (t >= 12) route(t - 12, RAY_UP);
        }, () -> at(0.15, 13, 14.46, 0.6));
        sail("raie", v(0, 13, 14.5), v(0, 14.5, 13.5));
        freeze("raie", 5);
        add("photo raie a la barre", 4, () -> { }, null, null);
        add("photo raie sous voiles", 5, () -> view(-30, 15, -42, 0, 11, -4), null, null);
        add("photo raie sillage", 4, () -> view(48, 28, 52, 0, 6, 10), null, null);
    }

    private static void corbeau(int gx, int gz) {
        Minecraft mc = mc();
        sea("corbeau", OnePieceMod.RAVEN_ITEM, STEPS.isEmpty() ? 700 : 400, gx, gz);
        add("photo corbeau au mouillage", 30, () -> view(-48, 20, -48, 0, 12, -2), null, null);
        press("corbeau : la table d'enchantements vaut quinze etageres", v(1.15, 1.25, -3.41), v(0, 2.31, -1.38), 26, () -> {
            boolean table = mc.player.containerMenu instanceof net.minecraft.world.inventory.EnchantmentMenu;
            log("menu " + mc.player.containerMenu.getClass().getSimpleName());
            server(p -> {
                p.containerMenu.getSlot(0).set(new ItemStack(net.minecraft.world.item.Items.DIAMOND_SWORD));
                p.containerMenu.getSlot(1).set(new ItemStack(net.minecraft.world.item.Items.LAPIS_LAZULI, 9));
            });
            return table;
        });
        add("corbeau : trente niveaux", 14, () -> { }, null, () -> {
            int[] costs = mc.player.containerMenu instanceof net.minecraft.world.inventory.EnchantmentMenu menu ? menu.costs : new int[3];
            log("niveaux " + java.util.Arrays.toString(costs));
            return costs[2] == 30;
        });
        add("photo corbeau enchantement", 4, () -> { }, null, null);
        add("corbeau : un trident en main", 12, () -> mc.player.closeContainer(), t -> {
            if (t == 6) server(p -> {
                p.getInventory().clearContent();
                p.getInventory().setItem(p.getInventory().selected, new ItemStack(net.minecraft.world.item.Items.TRIDENT));
            });
        }, null);
        press("corbeau : il expose un trident", v(0.86, 5.25, -10.7), v(3.13, 6.88, -9.88), 10, () -> {
            log("vitrine " + ship().relic(0));
            return ship().relic(0).is(net.minecraft.world.item.Items.TRIDENT);
        });
        add("photo corbeau vitrine", 4, () -> { }, null, null);
        press("corbeau : il leve la brume", v(0.67, 5.25, 18.4), v(0, 8.06, 20.38), 40, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.CLOAK));
        add("photo corbeau brume", 60, () -> view(-48, 20, -48, 0, 12, -2), null, null);
        look("corbeau pont dans la brume", v(0, 9.25, 6), v(0, 11, -20));
        press("corbeau : il la dissipe", v(0.67, 5.25, 18.4), v(0, 8.06, 20.38), 10, () -> !ship().state(net.lecailloue.onepiece.ship.ShipGear.CLOAK));
        add("corbeau : il monte a pied a la barre", 210, () -> put(5.375, 9.25, -7.5), t -> {
            if (t >= 12) route(t - 12, RAVEN_UP);
        }, () -> at(0.18, 13.25, 15.7, 0.6));
        sail("corbeau", v(0, 13.25, 15.75), v(0, 14.75, 14.75));
        add("photo corbeau a la barre", 4, () -> { }, null, null);
        add("photo corbeau sous voiles", 5, () -> view(-32, 16, -46, 0, 12, -6), null, null);
        add("photo corbeau sillage", 4, () -> view(48, 28, 52, 0, 6, 10), null, null);
    }

    private static void ecarlate(int gx, int gz) {
        Minecraft mc = mc();
        sea("ecarlate", OnePieceMod.SCARLET_ITEM, STEPS.isEmpty() ? 700 : 400, gx, gz);
        add("photo ecarlate au mouillage", 30, () -> view(-54, 24, -52, 0, 16, -2), null, null);
        look("ecarlate batterie", v(0.5, 8, -19), v(6, 9, -8));
        press("ecarlate : il tire au canon", v(5.24, 8, -14.34), v(6.45, 8.75, -12.5), 5, () -> {
            int balls = 0;
            for (var e : mc.level.entitiesForRendering()) if (e instanceof net.lecailloue.onepiece.ship.Cannonball) balls++;
            log("boulets " + balls + ", canon 3 " + ShipClient.show(ship()).shots[2]);
            return balls == 1 && ShipClient.show(ship()).shots[2] >= 0;
        });
        press("ecarlate : il jette l'ancre au cabestan", v(2.3, 15, -13.41), v(0, 15.94, -13.5), 4, () -> ship().state(net.lecailloue.onepiece.ship.ShipGear.ANCHOR));
        add("ecarlate : il monte a la vigie", 150, () -> put(0, 15, -16.6), t -> {
            if (t < 14) return;
            Vec3 at = ShipClient.spot();
            face(0, at.y + 1.8, -18);
            mc.options.keyUp.setDown(at.y < 30.8);
        }, () -> at(1.05, 30.875, -17.95, 0.3));
        add("photo ecarlate vigie", 6, () -> face(14, 26, -50), null, null);
        add("ecarlate : il en redescend", 120, () -> { }, t -> mc.options.keyShift.setDown(t < 14), () -> {
            log("en " + ShipClient.spot());
            return ShipClient.mine() != null && ShipClient.spot().y < 20;
        });
        press("ecarlate : il leve l'ancre", v(2.3, 15, -13.41), v(0, 15.94, -13.5), 4, () -> !ship().state(net.lecailloue.onepiece.ship.ShipGear.ANCHOR));
        add("ecarlate : il monte a pied a la barre", 200, () -> put(6.75, 15, -3.125), t -> {
            if (t >= 12) route(t - 12, SCARLET_UP);
        }, () -> at(0.16, 18.5, 16.08, 0.6));
        sail("ecarlate", v(0, 18.5, 16.125), v(0, 20, 15));
        add("photo ecarlate a la barre", 4, () -> { }, null, null);
        add("ecarlate : la bordee", 16, () -> mc.player.setYRot(ship().getYRot() + 90), t -> {
            if (t == 3) KeyMapping.click(mc.options.keyAttack.getKey());
        }, () -> {
            int firing = 0;
            for (float shot : ShipClient.show(ship()).shots) if (shot >= 0) firing++;
            log("canons qui tirent " + firing + ", rugit " + ShipClient.show(ship()).roar);
            return firing > 3 && ShipClient.show(ship()).roar >= 0;
        });
        add("photo ecarlate bordee", 3, () -> view(52, 22, -30, 4, 12, -4), null, null);
        add("photo ecarlate sous voiles", 5, () -> view(-36, 20, -52, 0, 17, -6), null, null);
        add("photo ecarlate sillage", 4, () -> view(56, 32, 60, 0, 8, 10), null, null);
    }

    private ShipTrial() {}
}
