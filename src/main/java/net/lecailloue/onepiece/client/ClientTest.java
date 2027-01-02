package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.GoroEntity;
import net.lecailloue.onepiece.MaximEntity;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Moves;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Powers;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** Test automatique du client (-Donepiece.clienttest) : cree un monde et prend des captures d'ecran. */
public final class ClientTest {
    private record Scene(String name, int ticks, CameraType camera, float turn, Consumer<ServerPlayer> setup) {}

    private static final List<Scene> SCENES = new ArrayList<>();
    private static int state, wait, index;

    public static void init() {
        NeoForge.EVENT_BUS.addListener(ClientTest::tick);
        NeoForge.EVENT_BUS.addListener(ClientTest::frame);
        // sur un film, la barre du boss et rien d'autre
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.RenderGuiLayerEvent.Pre event) -> {
            if (tripod != null && !event.getName().equals(net.neoforged.neoforge.client.gui.VanillaGuiLayers.BOSS_OVERLAY)) event.setCanceled(true);
        });
    }

    private static void log(String s) { OnePieceMod.LOGGER.info("[CLIENTTEST] {}", s); }

    private static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        try {
            switch (state) {
                case 0 -> {
                    if (mc.screen instanceof TitleScreen && mc.getOverlay() == null && ++wait > 60) {
                        wait = 0;
                        state = 1;
                        log("creation du monde");
                        mc.createWorldOpenFlows().createFreshLevel("op_test", new LevelSettings("op_test", GameType.CREATIVE, false, Difficulty.NORMAL, true,
                                new GameRules(), WorldDataConfiguration.DEFAULT), new WorldOptions(1L, false, false), WorldPresets::createNormalWorldDimensions, mc.screen);
                    }
                }
                case 1 -> {
                    if (mc.player != null && mc.level != null && mc.screen == null) {
                        if (++wait > 300) {
                            wait = 100;
                            state = 2;
                            scenes();
                            mc.getSingleplayerServer().execute(() -> stage(mc.getSingleplayerServer()));
                        }
                    } else if (++wait > 6000) {
                        throw new IllegalStateException("le monde ne s'est pas charge");
                    }
                }
                case 5 -> {
                    if (ShipTrial.tick(mc)) state = 4;
                }
                case 2 -> {
                    if (--wait > 0) return;
                    if (ONLY_SHIP) {
                        state = 5;
                        return;
                    }
                    if (index >= SCENES.size()) {
                        state = 4;
                        return;
                    }
                    Scene scene = SCENES.get(index);
                    log("scene " + scene.name);
                    if (SHADER != null) {
                        log("shader actif : " + Glow.shaders() + ", " + mc.getFps() + " images par seconde");
                        rate(mc, 3);
                    }
                    mc.setScreen(null);
                    mc.options.setCameraType(scene.camera);
                    MinecraftServer server = mc.getSingleplayerServer();
                    server.execute(() -> {
                        try {
                            ServerPlayer player = server.getPlayerList().getPlayers().get(0);
                            // les scenes des iles restent sur Grand Line
                            if (!scene.name.startsWith("L_") && !scene.name.startsWith("V_")) reset(player);
                            scene.setup.accept(player);
                        } catch (Throwable t) {
                            OnePieceMod.LOGGER.error("[CLIENTTEST] ECHEC scene " + scene.name, t);
                        }
                    });
                    if (scene.name.contains("menu")) mc.setScreen(new MoveScreen());
                    wait = scene.ticks;
                    state = 3;
                    if (FILMS.containsKey(scene.name)) rate(mc, 5);
                }
                case 3 -> {
                    if (wait == (SCENES.get(index).name.contains("_solar_") ? 14 : gum(SCENES.get(index).name) ? SCENES.get(index).name.contains("_dash") || SCENES.get(index).name.contains("_loin") ? 4 : 6 : PATES.containsKey(SCENES.get(index).name.substring(0, 2)) ? 6 : 3) && SCENES.get(index).name.endsWith("_cote")) sideCamera(mc, SCENES.get(index).name);
                    // tourne la camera apres le lancement pour voir la technique de cote
                    if (wait == 3 && SCENES.get(index).turn != 0) mc.player.setYRot(SCENES.get(index).turn);
                    if (wait == 3 && SCENES.get(index).name.startsWith("I5b")) mc.options.setCameraType(CameraType.FIRST_PERSON);
                    // le soleil est haut : on leve les yeux
                    if (wait == 3 && SCENES.get(index).name.startsWith("E5")) mc.player.setXRot(-22);
                    if (wait <= 6 && SCENES.get(index).name.startsWith("l8")) mc.player.setXRot(-24);
                    // le cratere se regarde de la-haut, en plein jour
                    if (wait <= 8 && SCENES.get(index).name.startsWith("lC")) mc.player.setXRot(62);
                    if (wait == 25 && SCENES.get(index).name.startsWith("lC")) mc.getSingleplayerServer().execute(() -> mc.getSingleplayerServer().overworld().setDayTime(6000));
                    if (wait == 3 && SCENES.get(index).name.startsWith("P6a")) mc.player.setXRot(38);
                    if (wait == 3 && (SCENES.get(index).name.startsWith("F7") || SCENES.get(index).name.startsWith("F8"))) mc.player.setXRot(-32);
                    if (FILMS.containsKey(SCENES.get(index).name)) aim(mc, SCENES.get(index));
                    // il monte a bord
                    if (SCENES.get(index).name.startsWith("VA") && wait == 25) mc.getSingleplayerServer().execute(() -> Moves.use(mc.getSingleplayerServer().getPlayerList().getPlayers().get(0), Move.MAXIM));
                    if (wait == WHEN.getOrDefault(SCENES.get(index).name.substring(0, 2), 30) && later(SCENES.get(index).name) != null) {
                        MinecraftServer server = mc.getSingleplayerServer();
                        Consumer<ServerPlayer> next = later(SCENES.get(index).name);
                        server.execute(() -> next.accept(server.getPlayerList().getPlayers().get(0)));
                    }
                    // on garde le dragon a l'oeil
                    if (wait <= 4 && SCENES.get(index).name.contains("_suivi")) for (var e : mc.level.entitiesForRendering()) {
                        if (e instanceof net.lecailloue.onepiece.StormDragon) mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, e.position().add(0, 2.2, 0));
                    }
                    if (SCENES.get(index).name.startsWith("D4")) mc.player.yBodyRot = mc.player.yBodyRotO = mc.player.getYRot();
                    // l'ecran s'ouvre quand le serveur a fini d'envoyer le fruit et les techniques
                    if (wait == 12 && SCENES.get(index).name.contains("_arbre"))
                        mc.setScreen(SCENES.get(index).name.contains("_branche") ? new SkillScreen(0, 1) : new SkillScreen());
                    if (wait == 12 && SCENES.get(index).name.contains("_haki")) mc.setScreen(new SkillScreen(2));
                    // la souris se pose sur une technique
                    if (wait == 9 && SCENES.get(index).name.endsWith("_info")) org.lwjgl.glfw.GLFW.glfwSetCursorPos(mc.getWindow().getWindow(), 672, 401);
                    if (wait == 12 && SCENES.get(index).name.contains("_liste")) mc.setScreen(new MoveScreen());
                    // phoenix et kitsune : avancer (et courir) comme un vrai joueur, monter, se baisser ou frapper
                    String zoan = SCENES.get(index).name;
                    if (zoan.startsWith("H9")) {
                        // un mur est dresse devant : le fantome doit le traverser
                        if (wait == 50) mc.getSingleplayerServer().execute(() -> {
                            for (int x = -4; x <= 4; x++) for (int y = 200; y <= 203; y++) mc.getSingleplayerServer().overworld().setBlockAndUpdate(new BlockPos(x, y, 5), Blocks.BRICKS.defaultBlockState());
                        });
                        mc.options.keyUp.setDown(wait < 40 && wait > 1);
                    }
                    // le Colosse marche, court, se met en garde ou donne un simple coup de poing
                    if (zoan.startsWith("r")) {
                        mc.options.keyUp.setDown((zoan.contains("_marche") || zoan.contains("_course")) && wait < 34 && wait > 1);
                        mc.options.keySprint.setDown(zoan.contains("_course") && wait < 34 && wait > 1);
                        mc.options.keyShift.setDown(zoan.contains("_garde") && wait < 24 && wait > 1);
                        if (zoan.contains("_frappe") && wait == 4) mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                    }
                    // la seconde forme : courir, dasher ou frapper
                    if (gum(zoan)) {
                        if (zoan.contains("_course") && wait < 30) {
                            mc.player.setSprinting(true);
                            mc.player.setDeltaMovement(0, mc.player.getDeltaMovement().y, 0.449);
                        }
                        if (zoan.contains("_frappe") && (wait == 9 && !zoan.contains("_loin") || wait == 5)) net.minecraft.client.KeyMapping.click(mc.options.keyAttack.getKey());
                        // deux appuis sur la touche pour avancer, comme un vrai joueur
                        if (zoan.contains("_dash") && (wait == 7 || wait == 6)) net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.client.event.InputEvent.Key(
                                mc.options.keyUp.getKey().getValue(), 0, org.lwjgl.glfw.GLFW.GLFW_PRESS, 0));
                        if (zoan.contains("_inventaire") && wait == 12) mc.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player));
                        if (zoan.contains("_menu") && wait == 12) mc.setScreen(new MoveScreen());
                        // un saut du sol, puis un deuxieme en l'air
                        // les grands bonds : il court, puis garde la touche de saut enfoncee
                        int from = zoan.contains("_bonds") ? 44 : 27;
                        if (zoan.contains("_bond")) {
                            mc.options.keyUp.setDown(wait > 1 && wait <= from + 6);
                            mc.options.keySprint.setDown(wait > 1 && wait <= from + 6);
                        }
                        mc.options.keyJump.setDown(zoan.contains("_saut") && (wait == 15 || wait == 14 || wait == 8 || wait == 7) || zoan.contains("_bond") && wait > 1 && wait <= from);
                        // la camera le suit
                        if (zoan.contains("_bond_") && wait < 6 && mc.getCameraEntity() instanceof net.minecraft.world.entity.decoration.ArmorStand eye) {
                            double[] at = PATES.get(zoan.substring(0, 2));
                            eye.moveTo(mc.player.getX() + at[0] - 0.5, mc.player.getY() + at[1] - 200, mc.player.getZ() + at[2] - 0.5, (float) at[4], (float) at[3]);
                        }
                    }
                    // le Bastion gonfle : marcher, rebondir, se mettre en garde ou frapper
                    if (zoan.startsWith("v")) {
                        if (zoan.contains("_marche") && wait < 30) mc.player.setDeltaMovement(0, mc.player.getDeltaMovement().y, 0.2);
                        mc.options.keyShift.setDown(zoan.contains("_garde") && wait < 24 && wait > 1);
                        mc.options.keyJump.setDown(zoan.contains("_rebond") && wait < 24 && wait > 1);
                        if (zoan.contains("_poing") && wait == 6) net.minecraft.client.KeyMapping.click(mc.options.keyAttack.getKey());
                        if (zoan.contains("_inventaire") && wait == 12) mc.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player));
                    }
                    if (zoan.startsWith("M") && (wait == (zoan.contains("_repos") ? 18 : 16) || !zoan.contains("_repos") && wait == (zoan.contains("_face") ? 9 : 5))) net.minecraft.client.KeyMapping.click(mc.options.keyAttack.getKey());
                    // sans la camera sur lui, le client n'envoie plus la place du joueur : une bete qui bondit ou qui vole a besoin qu'on le fasse
                    if ((zoan.startsWith("R") || zoan.startsWith("U")) && mc.getCameraEntity() != mc.player) mc.player.connection.send(new net.minecraft.network.protocol.game.ServerboundMovePlayerPacket.PosRot(
                            mc.player.getX(), mc.player.getY(), mc.player.getZ(), mc.player.getYRot(), mc.player.getXRot(), mc.player.onGround()));
                    // les attaques du phoenix
                    Cast cast = CASTS.getOrDefault(zoan, CASTS.get(zoan.replace("_nuit_", "_")));
                    if (cast != null && wait == cast.before && mc.getSingleplayerServer() != null) mc.getSingleplayerServer().execute(() ->
                            mc.getSingleplayerServer().getPlayerList().getPlayers().forEach(p -> Moves.use(p, cast.move)));
                    // le Titan de Kidd : un premier coup, et un deuxieme douze ticks plus tard
                    if (zoan.contains("_robot_") && (zoan.contains("_poing") && wait == (zoan.contains("_tot") ? 10 : 8) || zoan.contains("_deuxieme") && wait == 21 || zoan.contains("_arme") && wait == 5))
                        net.minecraft.client.KeyMapping.click(mc.options.keyAttack.getKey());
                    if (zoan.startsWith("Z")) {
                        mc.options.keyUp.setDown(zoan.contains("_avance") && wait < 34 && wait > 1);
                        if (zoan.contains("_court") && wait < 34) mc.player.setSprinting(true);
                        mc.options.keyJump.setDown(zoan.contains("_monte") && wait < 14 && wait > 1);
                        mc.options.keyShift.setDown(zoan.contains("_baisse") && wait < 30 && wait > 1);
                        if (zoan.contains("_morsure") && wait == 3) mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                        if (zoan.contains("_frappe") && wait == 8) mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                    }
                    if (--wait <= 0) {
                        log("joueur : x=" + mc.player.getX() + " y=" + mc.player.getY() + " z=" + mc.player.getZ() + " vole=" + mc.player.getAbilities().flying);
                        Screenshot.grab(mc.gameDirectory, (SHADER == null ? "" : SHADER + "_") + SCENES.get(index).name + ".png", mc.getMainRenderTarget(), c -> { });
                        if (SCENES.get(index).name.endsWith("_cote")) {
                            mc.options.hideGui = false;
                            mc.setCameraEntity(mc.player);
                        }
                        if (FILMS.containsKey(SCENES.get(index).name)) {
                            log("film a " + mc.getFps() + " images par seconde");
                            rate(mc, 20);
                            tripod = null;
                            mc.options.fov().set(70);
                            mc.setCameraEntity(mc.player);
                        }
                        index++;
                        state = 2;
                        wait = SHADER == null ? 100 : 24;
                    }
                }
                default -> {
                    if (++wait > 40) {
                        log("TERMINE");
                        mc.stop();
                    }
                }
            }
        } catch (Throwable t) {
            OnePieceMod.LOGGER.error("[CLIENTTEST] EXCEPTION", t);
            mc.stop();
        }
    }

    // ------------------------------------------------------------------ films

    /** Les scenes filmees : la place de la camera (x, y, z), et la part du regard donnee au dragon ; un tableau vide : les yeux du joueur. */
    private static final java.util.Map<String, double[]> FILMS = new java.util.HashMap<>();
    private static net.minecraft.world.entity.decoration.ArmorStand tripod;
    private static net.minecraft.world.phys.Vec3 gaze;
    private static int shot;

    /** Le jeu ralentit pendant qu'on filme : chaque tick a le temps d'etre dessine. */
    private static void rate(Minecraft mc, float ticks) {
        MinecraftServer server = mc.getSingleplayerServer();
        server.execute(() -> server.tickRateManager().setTickRate(ticks));
    }

    /** Une image par tick de jeu, ecrite dans film/<scene>/ (le script d'automatisation en fait une video). */
    private static void frame(net.neoforged.neoforge.client.event.RenderFrameEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (state != 3 || wait == shot || index >= SCENES.size() || !FILMS.containsKey(SCENES.get(index).name)) return;
        Scene scene = SCENES.get(index);
        shot = wait;
        if (scene.ticks - wait < 6) return;
        var image = Screenshot.takeScreenshot(mc.getMainRenderTarget());
        var file = mc.gameDirectory.toPath().resolve("film").resolve(scene.name).resolve(String.format("%05d.png", scene.ticks - wait));
        net.minecraft.Util.ioPool().execute(() -> {
            try (image) {
                java.nio.file.Files.createDirectories(file.getParent());
                image.writeToFile(file);
            } catch (Exception e) {
                OnePieceMod.LOGGER.error("[CLIENTTEST] image perdue : " + file, e);
            }
        });
    }

    /** Le joueur suit le dragon des yeux, et la camera les cadre tous les deux en douceur. */
    private static void aim(Minecraft mc, Scene scene) {
        var player = mc.player;
        int age = scene.ticks - wait;
        mc.getToasts().clear();
        if (scene.name.contains("fruit")) {
            fruitFilm(mc, scene, age);
            return;
        }
        net.lecailloue.onepiece.StormDragon dragon = null;
        for (var e : mc.level.entitiesForRendering()) if (e instanceof net.lecailloue.onepiece.StormDragon d) dragon = d;
        var beast = dragon == null ? player.position().add(0, 6, 14) : dragon.position().add(0, 2.2, 0);
        float[] way = angles(beast.subtract(player.getEyePosition()));
        player.setYRot(player.getYRot() + net.minecraft.util.Mth.clamp(net.minecraft.util.Mth.wrapDegrees(way[0] - player.getYRot()), -18, 18));
        player.setXRot(player.getXRot() + net.minecraft.util.Mth.clamp(way[1] - player.getXRot(), -12, 12));
        // le dragon reprend son souffle, ou n'a plus qu'un point de vie : le joueur court le frapper
        boolean open = dragon != null && dragon.isAlive() && (scene.name.contains("mort") ? age > 14
                : scene.name.contains("riposte") && dragon.actionStart > 0 && dragon.action == net.lecailloue.onepiece.StormDragon.NONE && dragon.flight(1) < 0.3F);
        if (open) {
            net.minecraft.world.entity.Entity near = dragon;
            for (var part : dragon.getParts()) if (part.distanceToSqr(player) < near.distanceToSqr(player)) near = part;
            var to = near.position().subtract(player.position());
            if (to.horizontalDistance() > 2.4) player.setDeltaMovement(to.multiply(1, 0, 1).normalize().scale(0.3).add(0, player.getDeltaMovement().y, 0));
            if (to.horizontalDistance() < 3.6 && age % 9 == 0) {
                log("coup d'epee sur " + near.getClass().getSimpleName() + " " + near.getId() + ", vie du dragon : " + dragon.getHealth());
                mc.gameMode.attack(player, near);
                player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
            }
        }
        // sous l'orage, il court pour ne pas rester sur les marques
        if (scene.name.contains("foudre")) player.setDeltaMovement(-Math.sin(age * 0.055) * 0.24, player.getDeltaMovement().y, Math.cos(age * 0.055) * 0.24);
        double[] eye = FILMS.get(scene.name);
        if (eye.length == 0) return;
        shoot(mc, age, eye, player.position().add(0, 1.2, 0).lerp(beast, eye[3]));
    }

    /** La camera sur pied se tourne doucement vers ce point. */
    private static void shoot(Minecraft mc, int age, double[] eye, net.minecraft.world.phys.Vec3 target) {
        var player = mc.player;
        if (tripod == null) {
            tripod = new net.minecraft.world.entity.decoration.ArmorStand(mc.level, eye[0], eye[1], eye[2]);
            tripod.setNoGravity(true);
            tripod.moveTo(eye[0], eye[1], eye[2], 0, 0);
            gaze = target;
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            mc.options.fov().set(48);
            mc.setCameraEntity(tripod);
        }
        gaze = gaze.lerp(target, 0.12);
        float[] way = angles(gaze.subtract(tripod.getEyePosition()));
        tripod.xRotO = age < 3 ? way[1] : tripod.getXRot();
        tripod.yRotO = tripod.yHeadRotO = age < 3 ? way[0] : tripod.yHeadRot;
        tripod.setXRot(way[1]);
        tripod.setYRot(way[0]);
        tripod.yHeadRot = way[0];
        // sans la camera sur lui, le client n'envoie plus la place du joueur : on le fait a la main
        player.connection.send(new net.minecraft.network.protocol.game.ServerboundMovePlayerPacket.PosRot(player.getX(), player.getY(), player.getZ(), player.getYRot(), player.getXRot(), player.onGround()));
    }

    /** Une technique du joueur, lancee par le serveur comme s'il avait appuye sur la touche. */
    private static void press(Minecraft mc, Move move) {
        MinecraftServer server = mc.getSingleplayerServer();
        server.execute(() -> log(move + " : " + Moves.use(server.getPlayerList().getPlayers().get(0), move)));
    }

    /** Le fruit du dragon : la transformation, le souffle et la foudre sur pied ; ou un vrai vol, touches enfoncees, vu de derriere. */
    private static void fruitFilm(Minecraft mc, Scene scene, int age) {
        var player = mc.player;
        double[] eye = FILMS.get(scene.name);
        if (scene.name.contains("pique")) {
            // de haut, il fond sur les cibles
            if (age == 3) press(mc, Move.DRAGONFORM);
            if (age == 30) press(mc, Move.DRAGONDIVE);
            player.setXRot(age < 20 ? 0 : age < 46 ? 25 : Math.max(0, 25 - (age - 46) * 3));
            return;
        }
        if (eye.length == 0) {
            if (age == 4) press(mc, Move.DRAGONFORM);
            boolean go = age > 16 && wait > 2;
            mc.options.keyUp.setDown(go);
            if (go) {
                player.setSprinting(true);
                player.setYRot(player.getYRot() + 2.9F);
                player.setXRot(6 + 12 * net.minecraft.util.Mth.sin(age * 0.06F));
            }
            if (age == 90) press(mc, Move.DRAGONBREATH);
            return;
        }
        if (age == 14) press(mc, Move.DRAGONFORM);
        if (age == 62) press(mc, Move.DRAGONBREATH);
        if (age == 134) press(mc, Move.DRAGONSTORM);
        player.setYRot(age < 134 ? 14 * net.minecraft.util.Mth.sin((age - 62) * 0.06F) : 0);
        player.setXRot(age < 40 ? 0 : 24);
        shoot(mc, age, eye, player.position().add(0, age < 16 ? 1.4 : 2.6, eye[3]));
    }

    private static float[] angles(net.minecraft.world.phys.Vec3 to) {
        return new float[]{(float) Math.toDegrees(Math.atan2(-to.x, to.z)), (float) -Math.toDegrees(Math.atan2(to.y, to.horizontalDistance()))};
    }

    private static void gura(String name, int ticks, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.GURA);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            // les coups qui partent du poing se tirent droit devant
            if (move == Move.KAISHIN || move == Move.BUBBLE) p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    private static void ito(String name, int ticks, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.ITO);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            // on vise droit devant ; le fil volant, lui, vise le ciel
            float pitch = move == Move.SWING ? -35 : 3;
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, move == Move.BIRDCAGE ? -5 : pitch);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** Les gravats des seismes precedents sont balayes. */
    private static void clearSky(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        for (var block : level.getEntitiesOfClass(net.minecraft.world.entity.item.FallingBlockEntity.class,
                player.getBoundingBox().inflate(64))) block.discard();
        for (BlockPos pos : BlockPos.betweenClosed(-28, 200, -28, 28, 214, 34)) {
            level.setBlockAndUpdate(pos, Blocks.AIR.defaultBlockState());
        }
        platform(level);
    }

    /** D'ou l'on regarde certaines scenes : x, hauteur des pieds, z, inclinaison. */
    private static final java.util.Map<String, double[]> SPOTS = java.util.Map.of("S1", new double[]{7, 199.8, 10, 4}, "S2", new double[]{36, 205, 8, -12}, "S3", new double[]{12, 207, 12, 32},
            "S4", new double[]{13, 200, 2.5, -22}, "S6", new double[]{5, 199.8, 3, 4}, "V1", new double[]{9, 200, 6, -14}, "V3", new double[]{10, 201, 0.5, 8}, "V4", new double[]{6, 200.4, 5.5, -2},
            "V5", new double[]{9, 200, 7, 0}, "V6", new double[]{22, 204, 17, -10});
    static final double[] FAR = {26, 203, 16, 0}, ARK = {-46, 230, 88, 8, -135}, PTERO = {11.5, 201, 4, 2};
    private static final java.util.Map<String, double[]> SOLAR = java.util.Map.of("O0", new double[]{3, 199.6, 9, -4, 166}, "O1", new double[]{4, 199.6, 13, -14, 164}, "O2", new double[]{3.5, 199.4, 14, -14, 168},
            "O3", new double[]{13, 207, 17, 24, 142}, "O4", new double[]{-9.5, 201, 15, -4, -140}, "O5", new double[]{4, 201, 19, -9, 169}, "O6", new double[]{12, 200, 10, -10, 130});

    /** Mochi, cire et neige : x, hauteur des pieds, z, inclinaison, angle. */
    private static final java.util.Map<String, double[]> PATES = new java.util.HashMap<>(java.util.Map.ofEntries(java.util.Map.entry("m1", new double[]{6.5, 200, 6, 4, 90}), java.util.Map.entry("m2", new double[]{6, 200, 6, 4, 90}),
            java.util.Map.entry("m3", new double[]{5.5, 200, 5, 4, 90}), java.util.Map.entry("m4", new double[]{9, 202, 13, 12, 125}), java.util.Map.entry("m5", new double[]{3.5, 199.8, 17, 4, 163}), java.util.Map.entry("m6", new double[]{7.5, 200.6, 9, -4, 131}),
            java.util.Map.entry("m7", new double[]{4.5, 200, 8.5, 4, 122}), java.util.Map.entry("w1", new double[]{5, 200, 6.5, 2, 90}), java.util.Map.entry("w2", new double[]{2.6, 199.6, 1.8, 14, 38}), java.util.Map.entry("w3", new double[]{6, 200.6, -4.5, 0, 36}),
            java.util.Map.entry("w4", new double[]{3.2, 200, 6.6, 6, 151}), java.util.Map.entry("w6", new double[]{8, 202, 4.5, 8, 50}), java.util.Map.entry("n1", new double[]{4.6, 200, 5, 2, 90}), java.util.Map.entry("n2", new double[]{8, 202, 18, 16, 138}),
            java.util.Map.entry("n3", new double[]{13, 207, -10, 28, 50}), java.util.Map.entry("n4", new double[]{2.6, 199.8, 7.6, 4, 160}), java.util.Map.entry("n7", new double[]{8, 203, -6.5, 16, 47}), java.util.Map.entry("n8", new double[]{34, 213, -30, 15, 48}),
            java.util.Map.entry("n9", new double[]{4.2, 200.4, 4, 10, 133}),
            java.util.Map.entry("j0", new double[]{2.6, 199.8, 3.6, 4, 146}), java.util.Map.entry("j1", new double[]{2.6, 199.8, 3.6, 4, 146}), java.util.Map.entry("j2", new double[]{4.4, 199.4, 6.6, -6, 148}), java.util.Map.entry("j3", new double[]{6.6, 200.4, 2.6, 4, 90}),
            java.util.Map.entry("y0", new double[]{2.0, 199.9, 6.0, 0, 154}), java.util.Map.entry("y1", new double[]{6.6, 200.6, 4, 4, 90}), java.util.Map.entry("y2", new double[]{6.4, 200.6, 1.6, 4, 90}),
            java.util.Map.entry("y3", new double[]{3.0, 200.2, 6.6, 0, 150}), java.util.Map.entry("y4", new double[]{7.5, 200.4, 5, 2, 90}), java.util.Map.entry("y8", new double[]{15, 206, 0, 12, 47}), java.util.Map.entry("y9", new double[]{6, 200, 3.5, -14, 29}),
            java.util.Map.entry("r3", new double[]{9.5, 200.8, 9, 5, 96}),
            java.util.Map.entry("r4", new double[]{4.4, 200.4, 3.4, 8, 133}),
            java.util.Map.entry("r5", new double[]{9.5, 200.6, 13, 5, 96}),
            java.util.Map.entry("r6", new double[]{8.5, 200.8, 11.5, 7, 61}),
            java.util.Map.entry("r7", new double[]{17, 209, -15, 24, 46}),
            java.util.Map.entry("r8", new double[]{12, 202.6, 3, 9, 62}),
            java.util.Map.entry("r9", new double[]{14, 213, -18, 30, 33}),
            java.util.Map.entry("rB", new double[]{5.2, 200.4, 4.2, 5, 128}),
            java.util.Map.entry("rC", new double[]{5.6, 200.6, 4.6, 3, 129}),
            java.util.Map.entry("rD", new double[]{36, 214, -28, 14, 51}),
            java.util.Map.entry("rL", new double[]{5, 200.6, 4.4, 10, 131}), java.util.Map.entry("kA", new double[]{11.5, 203, 4.5, 8, 97}),
            java.util.Map.entry("q1", new double[]{7.5, 202.2, 5.5, 8, 108}), java.util.Map.entry("q3", new double[]{11, 204.5, 1, 8, 92}), java.util.Map.entry("q4", new double[]{12, 204, 2, 10, 92}), java.util.Map.entry("q7", new double[]{10, 206, 6, 27, 120}), java.util.Map.entry("q5", new double[]{6.5, 203, 4.6, 18, 75}), java.util.Map.entry("q6", new double[]{19, 205, 10, 4, 92}), java.util.Map.entry("q8", new double[]{5.5, 201.8, 2.6, 2, 115}), 
            java.util.Map.entry("q9", new double[]{22, 206, 6, 4, 100}), java.util.Map.entry("qF", new double[]{19, 205, 10, 4, 92}), java.util.Map.entry("rS", new double[]{4.4, 200.4, 3.8, 8, 131}), java.util.Map.entry("r0", new double[]{6, 200.8, 6.5, 6, 125}),
            java.util.Map.entry("rU", new double[]{4.6, 200.4, 3.8, 4, 128}), java.util.Map.entry("rH", new double[]{3.4, 200.6, 4.2, 14, 140}), java.util.Map.entry("rZ", new double[]{-3.4, 200.8, 3.6, 12, -135}), java.util.Map.entry("rV", new double[]{4.6, 216, 3.8, 0, 128}),
            java.util.Map.entry("a1", new double[]{3.4, 200.2, 3.8, 6, 138}), java.util.Map.entry("a2", new double[]{5.4, 200.2, 6, 2, 90}), java.util.Map.entry("a3", new double[]{2.6, 200, 3.4, 8, 145}), java.util.Map.entry("a4", new double[]{4.6, 200, 7.5, 6, 105}), java.util.Map.entry("a5", new double[]{4.6, 200.4, 11, 2, 140}), java.util.Map.entry("g1", new double[]{8.5, 201, 9, 4, 92}), java.util.Map.entry("g2", new double[]{10, 206, 3, 28, 52}), java.util.Map.entry("g3", new double[]{15, 209, -9, 28, 48}), java.util.Map.entry("g4", new double[]{-19, 206, -13, 8, -58}), java.util.Map.entry("g5", new double[]{4, 200.4, 10, 0, 120}), java.util.Map.entry("g6", new double[]{11, 201, 11.5, 2, 92}), java.util.Map.entry("i1", new double[]{3.2, 200.3, 6, 2, 118}), java.util.Map.entry("i2", new double[]{8, 204, 9, 20, 128}), java.util.Map.entry("i3", new double[]{6, 200.5, 7.5, 2, 95}), java.util.Map.entry("i4", new double[]{5, 200.4, 5.5, -2, 95}), java.util.Map.entry("i5", new double[]{34, 213, -22, 12, 55}), java.util.Map.entry("i7", new double[]{6.5, 201, 11, 4, 95}),
            java.util.Map.entry("b1", new double[]{6.5, 200, 4.8, 2, 90}), java.util.Map.entry("b2", new double[]{11, 206, -7, 27, 51}), java.util.Map.entry("b3", new double[]{8, 201.2, 0.5, 6, 90}), java.util.Map.entry("b5", new double[]{4.6, 200.2, 2.6, 4, 90}), java.util.Map.entry("c1", new double[]{5, 200.4, 7, 2, 90}), java.util.Map.entry("c2", new double[]{6, 200.4, 9, 2, 90}), java.util.Map.entry("c3", new double[]{9, 201, 27.5, 4, 90}), java.util.Map.entry("f6", new double[]{2.6, 200, 2.6, 4, 135}), java.util.Map.entry("c4", new double[]{6, 200.6, 9.5, 4, 90}), java.util.Map.entry("c5", new double[]{10, 201, 9.5, 4, 90}), java.util.Map.entry("c6", new double[]{13, 202, 0.5, -4, 90}), java.util.Map.entry("c8", new double[]{9, 201.5, 0.5, -12, 90}), java.util.Map.entry("c9", new double[]{11, 203, 8, -2, 90}), java.util.Map.entry("cA", new double[]{18, 204, 14.5, 6, 90}), java.util.Map.entry("d1", new double[]{4.6, 200.3, 8.5, 4, 100}), java.util.Map.entry("d2", new double[]{5.5, 200.6, 11.5, 2, 112}), java.util.Map.entry("d3", new double[]{4, 200.2, 5.2, 6, 57}), java.util.Map.entry("d4", new double[]{13, 207, -10, 28, 50}), java.util.Map.entry("d6", new double[]{13, 207, -10, 28, 50}), java.util.Map.entry("e1", new double[]{7, 200.6, 11, 2, 106}), java.util.Map.entry("e2", new double[]{4.2, 200.2, 2.5, 4, 90}), java.util.Map.entry("e3", new double[]{5, 200.4, 9.5, 2, 112}), java.util.Map.entry("e4", new double[]{15, 203, 0, 2, 45}), java.util.Map.entry("e6", new double[]{10, 201, 9.5, 4, 90}), java.util.Map.entry("e7", new double[]{8, 206, 6, 36, 47}), java.util.Map.entry("f1", new double[]{8.5, 200.6, 8, 2, 90}), java.util.Map.entry("f2", new double[]{3.4, 200.4, 6, 0, 152}), java.util.Map.entry("f3", new double[]{5, 200.4, 6, 2, 90}), java.util.Map.entry("f4", new double[]{3.2, 200, 4.6, 2, 147}), java.util.Map.entry("f5", new double[]{5, 200.3, 9.6, 2, 90}),
            java.util.Map.entry("p1", new double[]{3.2, 200.2, 8.6, 4, 120}), java.util.Map.entry("p2", new double[]{2.6, 200.4, 6.2, 2, 130}), java.util.Map.entry("p3", new double[]{3.4, 200.6, 7.6, 12, 137}), java.util.Map.entry("p4", new double[]{4.6, 200.4, 9.6, 0, 116}), java.util.Map.entry("p7", new double[]{2.6, 200.4, 4.4, 2, 130}), java.util.Map.entry("s2", new double[]{5.6, 202, -3, 24, 56}), java.util.Map.entry("s3", new double[]{2.4, 200.2, 2, 2, 54}), java.util.Map.entry("s4", new double[]{7, 205, 2, 34, 45}), java.util.Map.entry("s6", new double[]{4.6, 200.6, 11, 8, 105}), java.util.Map.entry("l2", new double[]{7.5, 201.5, 8, 4, 70}), java.util.Map.entry("l3", new double[]{9, 201, 5.5, 2, 90}), java.util.Map.entry("l5", new double[]{8, 201, 7, 2, 90}), java.util.Map.entry("l6", new double[]{9, 205, -9, 22, 42}), java.util.Map.entry("l7", new double[]{9, 202, 5.5, 4, 90}), java.util.Map.entry("o1", new double[]{24, 206, -14, 10, 58}), java.util.Map.entry("o3", new double[]{7, 201.6, 3, 2, 58}), java.util.Map.entry("o4", new double[]{7, 201.6, 3, 6, 58}), java.util.Map.entry("o5", new double[]{10, 206, -6, 20, 36}), java.util.Map.entry("o8", new double[]{4.6, 200.3, 2.6, 2, 90}), java.util.Map.entry("oA", new double[]{8.5, 201, 4.5, 2, 90}), java.util.Map.entry("t1", new double[]{8, 202, 3, 4, 85}), java.util.Map.entry("t2", new double[]{9, 203, 10, 4, 90}), java.util.Map.entry("t3", new double[]{8, 203, 12, 12, 75}), java.util.Map.entry("t4", new double[]{8, 203, 2, 8, 58}), java.util.Map.entry("t5", new double[]{8, 203, 2, 14, 58}), java.util.Map.entry("t6", new double[]{5, 205, 14, 24, 145}), java.util.Map.entry("t7", new double[]{5, 205, 14, 24, 145}), java.util.Map.entry("t8", new double[]{7, 206, 16, 24, 141}), java.util.Map.entry("t9", new double[]{7, 206, 16, 24, 141}), java.util.Map.entry("tA", new double[]{4, 216, -16, 40, 12}), java.util.Map.entry("tC", new double[]{12, 202, -6, -4, 60}), java.util.Map.entry("tD", new double[]{13, 203, 8, 0, 80}), java.util.Map.entry("u1", new double[]{5.5, 200.6, 4, 2, 90}), java.util.Map.entry("u3", new double[]{3.4, 200.4, 8.6, 4, 126}), java.util.Map.entry("u5", new double[]{14, 204, -8, 6, 57}), java.util.Map.entry("u6", new double[]{13, 204, 8, 0, 80}), java.util.Map.entry("u7", new double[]{10, 202, 12.5, 4, 90}), java.util.Map.entry("u8", new double[]{30, 204, -12, -30, 53}), java.util.Map.entry("u9", new double[]{30, 204, -12, -30, 53}), java.util.Map.entry("uA", new double[]{16, 204, 0, 0, 60}), java.util.Map.entry("uB", new double[]{6, 201, 8, 2, 90}), java.util.Map.entry("uC", new double[]{6.4, 202, -3.4, 18, 56}), java.util.Map.entry("uD", new double[]{6, 202, 3, 6, 58}), java.util.Map.entry("uE", new double[]{9, 205, -7, 24, 50}),
            java.util.Map.entry("j4", new double[]{6.5, 203, 6, 24, 133}), java.util.Map.entry("j5", new double[]{7, 200.2, -1, 2, 92}), java.util.Map.entry("j6", new double[]{7, 200.4, 1, 2, 90})));

    /** Combien de ticks avant la photo part la suite de ces scenes. */
    private static final java.util.Map<String, Integer> WHEN = new java.util.HashMap<>(java.util.Map.of("t2", 6, "l8", 38, "O4", 21, "O8", 21, "j3", 9, "j4", 11, "j5", 15, "j7", 8, "j8", 10, "j9", 13));
    static {
        WHEN.put("lC", 106);
        WHEN.put("rC", 8);
        WHEN.put("rD", 19);
        WHEN.put("rN", 17);
    }

    /** Regarde de pres, par le cote, ce qui se passe devant le joueur. */
    private static void sideCamera(Minecraft mc, String scene) {
        mc.options.setCameraType(CameraType.FIRST_PERSON);
        boolean far = scene.startsWith("97b"), cage = scene.startsWith("A5b"), soul = scene.startsWith("B5_"), close = scene.startsWith("B5d") || scene.startsWith("B5e"), big = scene.startsWith("D3");
        double x = big ? 4.6 : close ? 3.0 : soul ? 7 : cage ? 52 : far ? 17 : 3.3, y = cage ? 214 : far ? 204 : big ? 199.9 : close ? 200.0 : soul ? 200.2 : 199.6, z = cage ? 2 : far ? 6 : 3;
        float pitch = cage ? 16 : far ? 20 : 0;
        if (scene.startsWith("C")) {
            // le joueur file : la camera se place la ou il sera a la photo
            var speed = mc.player.getDeltaMovement();
            x = mc.player.getX() + 4.5;
            y = mc.player.getY() + speed.y * 3 - 1.3;
            z = mc.player.getZ() + speed.z * 3;
        }
        double[] spot = PATES.containsKey(scene.substring(0, 2)) ? PATES.get(scene.substring(0, 2)) : SPOTS.getOrDefault(scene.substring(0, 2), scene.startsWith("V9") ? ARK : scene.startsWith("Z3") ? PTERO : scene.contains("_solar_") ? SOLAR.get(scene.substring(0, 2)) : scene.startsWith("V7") || scene.startsWith("V8") ? FAR : null);
        float turn = spot != null && spot.length > 4 ? (float) spot[4] : 90;
        if (spot != null) {
            x = spot[0];
            y = spot[1];
            z = spot[2];
            pitch = (float) spot[3];
        }
        if (gum(scene)) {
            // il court : la camera se place la ou il sera a la photo ; pour les bonds, elle reste plantee la
            if (scene.contains("_bonds")) mc.options.hideGui = true;
            double soon = scene.contains("_dash") ? 3.4 : scene.contains("_course") ? 6 : 0;
            if (!scene.contains("_bonds")) {
                x += mc.player.getX() - 0.5 + (mc.player.getX() - mc.player.xo) * soon;
                z += mc.player.getZ() - 0.5 + (mc.player.getZ() - mc.player.zo) * soon;
            }
        }
        var eye = new net.minecraft.world.entity.decoration.ArmorStand(mc.level, x, y, z);
        eye.setNoGravity(true);
        eye.moveTo(x, y, z, turn, pitch);
        eye.yHeadRot = eye.yHeadRotO = turn;
        mc.options.hideGui = true;
        mc.setCameraEntity(eye);
    }

    /** Une plateforme dans le ciel, a midi. */
    private static void stage(MinecraftServer server) {
        ServerLevel level = server.overworld();
        level.setDayTime(6000);
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_ANNOUNCE_ADVANCEMENTS).set(false, server);
        platform(level);
    }

    private static void platform(ServerLevel level) {
        for (int x = -3; x <= 3; x++) {
            for (int z = 1; z <= 5; z++) {
                for (int y = 200; y <= 202; y++) level.setBlockAndUpdate(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState());
            }
        }
        for (int x = -20; x <= 20; x++) {
            for (int z = -20; z <= 26; z++) {
                for (int y = 194; y <= 199; y++) {
                    level.setBlockAndUpdate(new BlockPos(x, y, z),
                            (y == 199 ? Blocks.SMOOTH_SANDSTONE : Blocks.STONE).defaultBlockState());
                }
            }
        }
    }

    private static void reset(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        for (var old : level.getEntitiesOfClass(net.lecailloue.onepiece.PowerEntity.class, player.getBoundingBox().inflate(96))) old.discard();
        platform(level);
        for (var mob : level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(40))) if (!(mob instanceof net.lecailloue.onepiece.Habitant) && !(mob instanceof net.minecraft.world.entity.animal.Animal)) mob.discard();
        player.setGameMode(GameType.CREATIVE);
        Powers.setFruit(player, Fruit.BARA);
        java.util.Arrays.fill(Powers.session(player).readyAt, 0);
        player.getInventory().clearContent();
        player.getAbilities().flying = false;
        player.onUpdateAbilities();
        player.teleportTo(level, 0.5, 200, 0.5, 0, 12);
    }

    private static Mob mob(ServerPlayer player, double x, double z) {
        Mob mob = EntityType.HUSK.spawn(player.serverLevel(), BlockPos.containing(x, 200, z), MobSpawnType.COMMAND);
        mob.setNoAi(true);
        return mob;
    }

    private static void scene(String name, int ticks, CameraType camera, Consumer<ServerPlayer> setup) {
        SCENES.add(new Scene(name, ticks, camera, 0, setup));
    }

    private static void mochi(String name, int ticks, Move move, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, 40, p -> {
            Powers.setFruit(p, Fruit.MOCHI);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            Moves.use(p, move);
        }));
    }

    /** Un vrai coup d'arme recu en survie, photographie au milieu de la decoupe. */
    private static void slash(String name, net.minecraft.world.item.Item weapon, int cut) {
        SCENES.add(new Scene(name, 12, CameraType.THIRD_PERSON_FRONT, 0, p -> {
            p.setGameMode(GameType.SURVIVAL);
            Mob attacker = mob(p, 6.5, 2.5);
            attacker.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new ItemStack(weapon));
            float health = p.getHealth();
            boolean hurt = p.hurt(p.serverLevel().damageSources().mobAttack(attacker), 6);
            log("coup " + name + " : touche=" + hurt + " vie=" + health + "->" + p.getHealth());
            if (cut >= 0) Powers.split(p, cut);
        }));
    }

    private static void fruit(String name, int ticks, Fruit fruit, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            Powers.setFruit(p, fruit);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            // le canon se tire droit devant, pas vers le sol
            if (move == Move.DAMNED) p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            // le temps que le client voie les cibles
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** Une meteorite pleine, lachee tout de suite sur une cible. */
    private static void giant(String name, int ticks) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, 0, p -> {
            Powers.setFruit(p, Fruit.ZUSHI);
            mob(p, 0.5, 16.5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.GIANT);
                Powers.session(p).meteor.preload(64);
                Moves.release(p);
                p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 16);
            }));
        }));
    }

    /** Pose un bloc devant le joueur et lui donne une ame. */
    private static void give(ServerPlayer p, net.minecraft.world.level.block.Block block, Move move) {
        p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
        p.serverLevel().setBlockAndUpdate(new BlockPos(0, 201, 3), block.defaultBlockState());
        Moves.use(p, move);
        p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 12);
    }

    private static void homie(String name, int ticks, CameraType camera, net.minecraft.world.level.block.Block block, Move move, double foe) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            Powers.setFruit(p, Fruit.SORU);
            if (foe > 0) mob(p, 0.5, foe);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> give(p, block, move)));
        }));
    }

    private static void twoHomies(String name, net.minecraft.world.level.block.Block first, Move a,
                                  net.minecraft.world.level.block.Block second, Move b) {
        SCENES.add(new Scene(name, 40, CameraType.THIRD_PERSON_FRONT, 0, p -> {
            Powers.setFruit(p, Fruit.SORU);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                give(p, first, a);
                give(p, second, b);
                p.serverLevel().setBlockAndUpdate(new BlockPos(0, 201, 3), Blocks.AIR.defaultBlockState());
            }));
        }));
    }

    /** Pour l'instant on ne photographie que les iles : les pouvoirs n'ont pas change. */
    private static final boolean ONLY_ISLANDS = false;
    /** Seulement ce que la carte du joueur ajoute a la mer : temples, volcans, icebergs, bord du monde. */
    private static final boolean ONLY_CARTE = false;
    /** Seulement la promenade a bord du voilier (ShipTrial). */
    private static final boolean ONLY_SHIP = false;
    /** Les quatre villes de l'ile 0. */
    private static final boolean ONLY_TOWN = true;
    /** Les attaques du Snakeman et l'onglet Haki. */
    private static final boolean ONLY_SNAKE = false;
    private static final java.util.Set<String> CARTE = java.util.Set.of();
    /** Pour l'instant on ne photographie que les monstres marins et les oceans profonds. */
    private static final boolean ONLY_SEA = false;
    private static final boolean ONLY_WRECKS = false;
    private static final boolean ONLY_FISH = false;
    private static final boolean ONLY_YUKI = false;
    private static final boolean ONLY_SEAMON = false;
    private static final boolean ONLY_LUNE = false;
    private static final boolean ONLY_BEACH = false;
    private static final boolean ONLY_CRAB = false;
    private static final boolean ONLY_NEKO = false;
    private static final boolean ONLY_ZOAN = false;
    private static final boolean ONLY_TRIO = false;
    private static final boolean ONLY_DRAGON = false;
    private static final boolean ONLY_BISCUIT = false, QUICK = false;
    /** Vide : toutes les scenes choisies ; sinon, seulement celles dont le nom commence ainsi. */
    private static final java.util.Set<String> FEW = java.util.Set.of();
    private static final boolean ONLY_TERRE = false;
    private static final boolean ONLY_FORET = false;
    private static final boolean ONLY_GUM = false;
    private static final boolean ONLY_TORNADO = false;
    private static final boolean ONLY_TSUNAMI = false;
    /** Pour l'instant on ne photographie qu'Ener : le reste n'a pas change. */
    private static final boolean ONLY_ENER = false;
    /** Pour l'instant on ne photographie que l'arbre de competences. */
    private static final boolean ONLY_SKILLS = false;

    private static void skillScene(String name, Fruit fruit, int count, int levels) {
        skillScene(name, fruit, count, levels, p -> {});
    }

    private static void skillScene(String name, Fruit fruit, int count, int levels, java.util.function.Consumer<net.minecraft.server.level.ServerPlayer> extra) {
        SCENES.add(new Scene(name, 30, CameraType.FIRST_PERSON, 0, p -> {
            clearSky(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, fruit);
            net.lecailloue.onepiece.Skills.clearUpgrades(p);
            net.lecailloue.onepiece.Skills.set(p, fruit, count);
            p.setExperienceLevels(levels);
            extra.accept(p);
        }));
    }

    private static void skillScenes() {
        skillScene("S1_arbre_goro", Fruit.GORO, 3, 12);
        skillScene("S2_arbre_bara_debut", Fruit.BARA, 1, 0);
        skillScene("S3_arbre_mochi_fini", Fruit.MOCHI, 8, 30);
        skillScene("S4_liste_techniques", Fruit.GORO, 3, 12);
        skillScene("S5_arbre_goro_fini", Fruit.GORO, 8, 30, p -> {
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.KARI, 0, 5);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.KARI, 1, 3);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.RAIKYU, 0, 2);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.HODEN, 1, 5);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.RAIGO, 0, 1);
        });
        skillScene("S6_arbre_branche", Fruit.GORO, 5, 20, p -> {
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.KARI, 0, 2);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.KARI, 1, 1);
        });
        skillScene("S8_arbre_ito", Fruit.ITO, 7, 10, p -> {
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.BIRDCAGE, 0, 3);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.SEW, 0, 1);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.GOSHIKI, 1, 2);
        });
        skillScene("S9_arbre_zushi", Fruit.ZUSHI, 6, 10, p -> {
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.GIANT, 0, 4);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.LIFT, 0, 2);
        });
        skillScene("S9b_arbre_gura", Fruit.GURA, 5, 10, p -> net.lecailloue.onepiece.Skills.setUpgrade(p, Move.QUAKE, 0, 5));
        skillScene("S7_arbre_bara_amelio", Fruit.BARA, 9, 4, p -> {
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.HO, 0, 3);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.CAR, 1, 4);
            net.lecailloue.onepiece.Skills.setUpgrade(p, Move.FESTIVAL, 0, 5);
        });
    }

    private static void enerScenes() {
        skyScene("H1_kari", 7, -8, Move.KARI, 4.5, 11.5);
        power("H2_raikyu", Fruit.GORO, 16, Move.RAIKYU, 40, 0.5, 16.5);
        power("H3_hoden", Fruit.GORO, 6, Move.HODEN, 20, 2.5, 4.5, -3.5, 3.5);
        power("H4_raiun", Fruit.GORO, 13, Move.RAIUN, 20, 0.5, 7.5);
        power("H5_dragon", Fruit.GORO, 8, Move.RAIRYU, 45, 0.5, 14.5);
        skyScene("H5b_morsure", 13, 8, Move.RAIRYU, 0.5, 12.5);
        skyScene("H6_raigo", 30, -14, Move.RAIGO, 0.5, 26.5);
        skyScene("H6b_impact", GoroEntity.RAIGO_FALL + 6, 4, Move.RAIGO, 0.5, 24.5);
        skyScene("H7_mamaragan", 34, -10, Move.MAMARAGAN, 0.5, 22.5, -3.5, 24.5, 3.5, 20.5);
        arkScene("H8_arche", 30, -20, p -> {});
        arkScene("H8b_arche_loin", 30, -12, p -> {
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), 0.5, 214, -34.5, 0, -6);
        });
        arkScene("H8c_pont", 30, 0, p -> {
            Moves.use(p, Move.MAXIM);
            p.teleportTo(p.serverLevel(), p.getX(), p.getY(), p.getZ(), p.getYRot(), -14);
        });
        arkScene("H8d_charge", 16, -20, p -> {
            var session = Powers.session(p);
            session.ark.feed(Move.MAMARAGAN);
            session.ark.feed(Move.MAMARAGAN);
        });
        arkScene("H8e_desintegration", MaximEntity.WARNING + 14, -20, p -> {
            var session = Powers.session(p);
            for (int i = 0; i < 3; i++) session.ark.feed(Move.MAMARAGAN);
        });
    }

    /** Comme "power", en levant les yeux pour voir ce qui vient du ciel. */
    private static void skyScene(String name, int ticks, int pitch, Move move, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.CREATIVE);
            Powers.setFruit(p, Fruit.GORO);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** Fait venir l'arche, la regarde (turn : l'inclinaison de la camera) et lui applique "then". */
    private static void arkScene(String name, int ticks, int pitch, Consumer<ServerPlayer> then) {
        SCENES.add(new Scene(name, ticks + 30, CameraType.FIRST_PERSON, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.CREATIVE);
            Powers.setFruit(p, Fruit.GORO);
            var session = Powers.session(p);
            if (session.ark != null) session.ark.discard();
            session.ark = null;
            java.util.Arrays.fill(session.readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            Moves.use(p, Move.MAXIM);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 28, () -> then.accept(p)));
        }));
    }

    /** Vue d'une ile depuis sa cote, un peu en hauteur. */
    private static void islandView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("L_" + String.format("%02d", island.index()) + "_" + island.key(), 320, CameraType.FIRST_PERSON, 0, p -> {
            var server = p.server;
            var pos = net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), pos.getX() + 0.5, pos.getY() + 34, pos.getZ() + 34.5, 180, 24);
            server.overworld().setDayTime(5000);
            log("ile " + island.id() + " : arrivee " + pos);
        }));
    }

    private static String idOf(String key) {
        for (var island : net.lecailloue.onepiece.world.Islands.ALL) if (island.key().equals(key)) return island.id();
        throw new IllegalArgumentException(key);
    }

    /** Vue plongeante depuis le sud de l'ile, comme sur l'image de reference. */
    private static void highView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("V_" + String.format("%02d", island.index()) + "_" + island.key(), 340, CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            double x = island.x(), z = island.z() + island.radius() * 0.3;
            double y = 0;
            for (int back = 0; back <= 60; back += 10) y = Math.max(y, net.lecailloue.onepiece.world.Terrain.height(x, z - back));
            p.teleportTo(p.serverLevel(), x + 0.5, y + 34, z + 0.5, 180, 22);
            p.server.overworld().setDayTime(5000);
        }));
    }

    /** La vue qui montre le mieux chaque ile, pour sa fiche. Combien au sud du milieu (en rayons), la hauteur au-dessus du relief, et de combien on baisse les yeux. */
    private static void cardView(net.lecailloue.onepiece.world.Islands.Island island) {
        double[] from = switch (island.relief()) {
            // de la-haut, on voit la lave dans le cratere
            case "volcan" -> new double[]{0.25, 34, 34};
            case "buttes" -> new double[]{0.3, 66, 24};
            case "gorge" -> new double[]{0, 0, 40};
            case "marineford" -> new double[]{0.14, 44, 16};
            case "plateau" -> new double[]{0.88, 62, 13};
            case "laugh_tale" -> new double[]{0.46, 40, 4};
            default -> new double[]{0.3, 34, 20};
        };
        SCENES.add(new Scene("V_" + String.format("%02d", island.index()) + "_" + island.key(), 620, CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            double x = island.x(), z = island.z() + island.radius() * from[0], y = 0;
            for (int back = 0; back <= 40; back += 10) y = Math.max(y, net.lecailloue.onepiece.world.Terrain.height(x, z - back));
            if (island.relief().equals("gorge")) {
                int[] river = net.lecailloue.onepiece.world.Terrain.riverPoint(island);
                x = river[0];
                z = river[1] + 40;
                y = 128;
            }
            p.teleportTo(p.serverLevel(), x + 0.5, y + from[1], z + 0.5, 180, (float) from[2]);
            p.server.overworld().setDayTime(4000);
        }));
    }

    /** Une vue des villes ; une hauteur negative se compte au-dessus du sol. */
    private static void townView(String name, double x, double y, double z, float yaw, float pitch) {
        SCENES.add(new Scene("W_" + name, 420, CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), x + 0.5, y > 0 ? y : net.lecailloue.onepiece.world.Terrain.height(x, z) - y - 1, z + 0.5, yaw, pitch);
            p.server.overworld().setDayTime(4000);
        }));
    }

    /** La riviere vue d'en haut, dans l'axe. */
    private static void riverView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("V_" + String.format("%02d", island.index()) + "_" + island.key() + "_riviere", 340,
                CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            int[] point = net.lecailloue.onepiece.world.Terrain.riverPoint(island);
            p.teleportTo(p.serverLevel(), point[0] + 0.5, 112, point[1] + 30.5, 180, 55);
        }));
    }

    /** La plage sud, vue un peu de haut. */
    private static void beachView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("P_" + String.format("%02d", island.index()) + "_" + island.key() + "_plage", 340,
                CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            int reach = 0;
            while (net.lecailloue.onepiece.world.Terrain.distance(island, island.x(), island.z() + reach) < 1) reach += 2;
            p.teleportTo(p.serverLevel(), island.x() + 0.5, 82, island.z() + reach - 26 + 0.5, 40, 28);
        }));
    }

    /** La plage au ras du sol, face a la mer. */
    private static void beachClose(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("P_" + String.format("%02d", island.index()) + "_" + island.key() + "_plage_pres", 300,
                CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            int reach = 0;
            while (net.lecailloue.onepiece.world.Terrain.distance(island, island.x(), island.z() + reach) < 1) reach += 2;
            p.teleportTo(p.serverLevel(), island.x() + 0.5, 72, island.z() + reach - 6 + 0.5, 150, 18);
        }));
    }

    /** A mi-hauteur, pour voir les couronnes des grands arbres. */
    private static void middleView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("M_" + String.format("%02d", island.index()) + "_" + island.key() + "_milieu", 340,
                CameraType.FIRST_PERSON, 0, p -> {
            var pos = net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), pos.getX() + 0.5, pos.getY() + 24, pos.getZ() + 0.5, 135, 12);
        }));
    }

    /** La meme ile, a hauteur d'homme. */
    private static void groundView(net.lecailloue.onepiece.world.Islands.Island island) {
        SCENES.add(new Scene("L_" + String.format("%02d", island.index()) + "_" + island.key() + "_sol", 260, CameraType.FIRST_PERSON, 0, p -> {
            var pos = net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, 135, 18);
        }));
    }

    /** La sucrerie de cette sorte la plus proche du milieu de l'ile, vue de face. */
    private static void sweetView(net.lecailloue.onepiece.world.Islands.Island island, net.lecailloue.onepiece.world.Sweets.Kind kind) {
        SCENES.add(new Scene("V_" + String.format("%02d", island.index()) + "_" + island.key() + "_" + kind.ordinal(), 200,
                CameraType.FIRST_PERSON, 0, p -> {
            net.lecailloue.onepiece.world.Travel.go(p, island);
            p.setGameMode(GameType.SPECTATOR);
            var level = p.serverLevel();
            var sweet = net.lecailloue.onepiece.world.Sweets
                    .between(level.getSeed(), island.x() - 200, island.z() - 200, island.x() + 200, island.z() + 200).stream()
                    .filter(s -> s.kind() == kind)
                    .min(java.util.Comparator.comparingDouble(s -> Math.hypot(s.x() - island.x(), s.z() - island.z())))
                    .orElseThrow();
            // vue de trois quarts, d'un peu au-dessus
            p.teleportTo(level, sweet.x() + 17.5, sweet.y() + 20, sweet.z() + 26.5, 147, 16);
            p.server.overworld().setDayTime(5000);
            log("sucrerie " + kind + " : " + sweet);
        }));
    }

    /** Un monstre marin immobile, de profil, a 75 blocs : on le voit en entier. */
    private static net.lecailloue.onepiece.SeaMonster seaMonster(ServerPlayer p, net.lecailloue.onepiece.SeaMonster.Kind kind,
                                                                 net.minecraft.server.level.ServerLevel level, double x, double y, double z) {
        for (var old : level.getEntitiesOfClass(net.lecailloue.onepiece.SeaMonster.class, p.getBoundingBox().inflate(400))) old.discard();
        var monster = net.lecailloue.onepiece.world.SeaMonsters.spawn(level, kind, x, y, z, 90);
        monster.setNoAi(true);
        return monster;
    }

    /** Un monstre marin de profil, immobile (sans IA) mais qui nage de ses cubes ; bite : on declenche une morsure juste avant la photo. */
    private static void seaMonView(String name, net.lecailloue.onepiece.SeaMonster.Kind kind, int ticks, boolean bite) {
        SCENES.add(new Scene(name, ticks, CameraType.FIRST_PERSON, 0, p -> {
            // dans le ciel, sans le brouillard de l'eau : on voit bien le mouvement
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int ox = 30000, oz = -30000, oy = 150;
            for (int cx = (ox - 70) >> 4; cx <= (ox + 70) >> 4; cx++) for (int cz = (oz - 20) >> 4; cz <= (oz + 100) >> 4; cz++) level.getChunk(cx, cz);
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(level, ox + 0.5, oy, oz + 0.5, 0, 0);
            var monster = seaMonster(p, kind, level, ox + 0.5, oy - 5, oz + 75.5);
            if (bite) {
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + ticks - 9, () -> level.broadcastEntityEvent(monster, (byte) 4)));
            }
        }));
    }

    private static void seaScenes() {
        // sous l'eau : chaque zone de mer, vue de pres, et le recif de plus haut
        for (var sea : net.lecailloue.onepiece.world.Terrain.Sea.values()) {
            seaView("V_mer_" + sea.name().toLowerCase(java.util.Locale.ROOT), sea, sea == net.lecailloue.onepiece.world.Terrain.Sea.DEEP ? 24 : 9, 6);
        }
        seaView("V_mer_corail_haut", net.lecailloue.onepiece.world.Terrain.Sea.CORAL, 20, 32);
        seaView("V_mer_kelp_dore_haut", net.lecailloue.onepiece.world.Terrain.Sea.KELP_GOLD, 30, 18);
    }

    /** Un plan pose dans le ciel de Grand Line a un endroit a lui, vu de cote, pour les photographier un par un. */
    private static void blueprintView(String name, int slot, net.lecailloue.onepiece.world.Blueprint plan, int length, double roll, double pitch) {
        SCENES.add(new Scene(name, 150, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int ox = 30000 + slot * 160, oz = -30000, oy = 140;
            for (int cx = (ox - 70) >> 4; cx <= (ox + 70) >> 4; cx++) for (int cz = (oz - 70) >> 4; cz <= (oz + 70) >> 4; cz++) level.getChunk(cx, cz);
            plan.paste(level, net.minecraft.util.RandomSource.create(5), ox, oy, oz, 0, roll, pitch, false, 0, 0, false);
            log("plan " + name + " : " + plan.size() + " blocs");
            p.setGameMode(GameType.SPECTATOR);
            double back = length * 1.05 + 14;
            p.teleportTo(level, ox + 0.5, oy + plan.height() / 2.0 + 3, oz - back, 0, 4);
        }));
    }

    private static void placeView(String name, int x, int z, double above, double back, float pitch) {
        SCENES.add(new Scene(name, 240, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            p.setGameMode(GameType.SPECTATOR);
            double floor = net.lecailloue.onepiece.world.Terrain.height(x, z);
            log(name + " en " + x + " " + z + " : fond " + floor);
            p.teleportTo(level, x + 0.5, Math.max(floor, 62) + above, z - back, 0, pitch);
        }));
    }

    /** Quelques animaux de mer en rang, vus de cote, sans cerveau pour qu'ils restent en place. */
    private static void fishView(String name, net.lecailloue.onepiece.SeaFish.Kind[] kinds) {
        SCENES.add(new Scene(name, 120, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int[] spot = net.lecailloue.onepiece.world.Terrain.findZone(net.lecailloue.onepiece.world.Terrain.Sea.DEEP, 0, -3250);
            double y = net.lecailloue.onepiece.world.Terrain.SEA - 16;
            for (var old : level.getEntitiesOfClass(net.lecailloue.onepiece.SeaFish.class, p.getBoundingBox().inflate(200))) old.discard();
            for (int i = 0; i < kinds.length; i++) {
                var fish = OnePieceMod.FISH.get(kinds[i]).get().create(level);
                fish.moveTo(spot[0] + (i - (kinds.length - 1) / 2.0) * 6.5 + 0.5, y, spot[1] + 14.5, -90, 0);
                fish.setNoAi(true);
                fish.setPersistenceRequired();
                level.addFreshEntity(fish);
            }
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(level, spot[0] + 0.5, y + 0.5, spot[1] + 0.5, 0, 0);
        }));
    }

    /** Un endroit de Grand Line, vu de "from" en regardant "to", sans rien a l'ecran. */
    private static void look(String name, int ticks, double[] from, double[] to) {
        SCENES.add(new Scene("V_" + name, ticks, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            Powers.setFruit(p, Fruit.NONE);
            p.setGameMode(GameType.SPECTATOR);
            p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.NIGHT_VISION, 30000, 0, false, false, false));
            double dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
            p.teleportTo(level, from[0], from[1] - 1.62, from[2], (float) Math.toDegrees(Math.atan2(-dx, dz)), (float) -Math.toDegrees(Math.atan2(dy, Math.hypot(dx, dz))));
            p.server.overworld().setDayTime(5000);
        }));
    }

    private static void chartScenes() {
        for (var t : net.lecailloue.onepiece.world.Chart.TEMPLES) {
            // devant l'entree, un peu sur le cote
            double x = t.index() == 3 ? 33 : 47, z = t.index() == 3 ? 17 : 27, wx = switch (t.rot() & 3) { case 1 -> -z; case 2 -> -x; case 3 -> z; default -> x; }, wz = switch (t.rot() & 3) { case 1 -> x; case 2 -> -z; case 3 -> -x; default -> z; };
            double floor = net.lecailloue.onepiece.world.Terrain.height(t.x(), t.z());
            look("temple_" + t.index() + "_" + t.design(), 680, new double[]{t.x() + wx, floor + 21, t.z() + wz}, new double[]{t.x(), floor + 10, t.z()});
        }
        var big = net.lecailloue.onepiece.world.Chart.VOLCANOES.get(4);
        look("volcan_dessus", 620, new double[]{big.x() - 62, 104, big.z() + 40}, new double[]{big.x(), 50, big.z()});
        look("volcan_cratere", 680, new double[]{big.x() + 25, 61, big.z() + 20}, new double[]{big.x() - 6, 36, big.z() - 5});
        look("volcan_flanc", 680, new double[]{big.x() + 178, 14, big.z() + 60}, new double[]{big.x() + 95, 16, big.z()});
        // la plus haute cheminee de ce volcan, de pres
        int[] vent = net.lecailloue.onepiece.world.VolcanoShape.tallest(big);
        look("volcan_cheminee", 680, new double[]{vent[0] + 13, vent[1] + 8, vent[2] + 12}, new double[]{vent[0], vent[1] + 7, vent[2]});
        var cold = net.lecailloue.onepiece.world.Chart.ICE.get(0);
        double far = (cold.inner() + cold.outer()) / 2.0;
        look("icebergs_haut", 620, new double[]{cold.x() + far, 112, cold.z() + 60}, new double[]{cold.x() + far - 40, 60, cold.z() - 80});
        look("icebergs_mer", 620, new double[]{cold.x() - far, 68, cold.z() + 40}, new double[]{cold.x() - far + 60, 72, cold.z() - 60});
        int[] edge = net.lecailloue.onepiece.world.Chart.EDGE;
        look("bord", 400, new double[]{edge[1] - 26, 74, 300}, new double[]{edge[1], 74, 285});
        for (var climate : new net.lecailloue.onepiece.world.MicroIsle.Climate[]{net.lecailloue.onepiece.world.MicroIsle.Climate.SNOW, net.lecailloue.onepiece.world.MicroIsle.Climate.ASH}) {
            var isle = net.lecailloue.onepiece.world.Terrain.MICRO.stream().filter(m -> net.lecailloue.onepiece.world.MicroIsle.climate(m) == climate).findFirst().orElseThrow();
            look("ilot_" + climate.name().toLowerCase(java.util.Locale.ROOT), 400, new double[]{isle.x() + 17, 76, isle.z() + 21}, new double[]{isle.x(), 66, isle.z()});
        }
        for (int[] at : new int[][]{{4210, -25360}, {-9470, -52700}}) {
            var wreck = net.lecailloue.onepiece.world.Shipwrecks.nearest(at[0], at[1]);
            int base = net.lecailloue.onepiece.world.Shipwrecks.baseY(wreck);
            look("epave_" + wreck.design().id(), 680, new double[]{wreck.x() + 21, base + 15, wreck.z() + 18}, new double[]{wreck.x(), base + 7, wreck.z()});
        }
    }

    private static void wreckScenes() {
        int slot = 0;
        for (var design : net.lecailloue.onepiece.world.Ships.ALL) {
            blueprintView("V_epave_" + design.id(), slot++, net.lecailloue.onepiece.world.Shipwrecks.plan(design, 4242), design.length() + 4, design.tilt(), design.pitch());
        }
        for (var kind : net.lecailloue.onepiece.world.GiantBones.Kind.values()) {
            blueprintView("V_squelette_" + kind.name().toLowerCase(java.util.Locale.ROOT), slot++, net.lecailloue.onepiece.world.GiantBones.plan(kind, 99), 70, 0, 0);
        }
        var micro = net.lecailloue.onepiece.world.Terrain.MICRO.get(3);
        placeView("V_microile", micro.x(), micro.z(), 14, 34, 18);
        long seed = 0;
        // une vraie epave, de vrais tonneaux et de vrais squelettes tels que le monde les genere (la graine du test de client est lue sur le monde)
        SCENES.add(new Scene("V_vraies_choses", 20, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            long worldSeed = level.getSeed();
            realWreck = net.lecailloue.onepiece.world.Shipwrecks.nearest(0, 0);
            outer2:
            for (int i = -8; i <= 8; i++) for (int k = -192; k <= 6; k++) {
                var c = net.lecailloue.onepiece.world.Cargo.cell(worldSeed, i, k);
                if (c != null) {
                    realCargo = c;
                    break outer2;
                }
            }
            outer3:
            for (int i = -150; i <= 150; i++) for (int k = -1000; k <= 10; k++) {
                var island = net.lecailloue.onepiece.world.Islands.byId("9.3");
                if (Math.abs(i * 70 - island.x()) > island.radius() || Math.abs(k * 70 - island.z()) > island.radius()) continue;
                var b = net.lecailloue.onepiece.world.GiantBones.cell(worldSeed, true, i, k);
                if (b != null) {
                    realBones = b;
                    break outer3;
                }
            }
            outer4:
            for (int i = -3; i <= 3; i++) for (int k = -14; k <= 1; k++) {
                var b = net.lecailloue.onepiece.world.GiantBones.cell(worldSeed, false, i, k);
                if (b != null) {
                    seaBones = b;
                    break outer4;
                }
            }
            log("vrai : epave=" + realWreck + " cargaison=" + realCargo + " os terre=" + realBones + " os mer=" + seaBones);
        }));
        SCENES.add(new Scene("V_vraie_epave", 260, CameraType.FIRST_PERSON, 0, p -> real(p, realWreck == null ? null : new int[]{realWreck.x(), realWreck.z(), net.lecailloue.onepiece.world.Shipwrecks.baseY(realWreck)}, 12, 40, 6, realWreck == null ? 0 : realWreck.rot())));
        SCENES.add(new Scene("V_vrais_tonneaux", 260, CameraType.FIRST_PERSON, 0, p -> real(p, realCargo == null ? null : new int[]{realCargo.x(), realCargo.z(), 63}, 7, 14, 22)));
        SCENES.add(new Scene("V_vrai_squelette_terre", 300, CameraType.FIRST_PERSON, 0, p -> real(p, realBones == null ? null : new int[]{realBones.x(), realBones.z(), net.lecailloue.onepiece.world.GiantBones.baseY(realBones, true)}, 58, 46, 38, realBones == null ? 0 : realBones.rot())));
        SCENES.add(new Scene("V_vrai_squelette_mer", 300, CameraType.FIRST_PERSON, 0, p -> real(p, seaBones == null ? null : new int[]{seaBones.x(), seaBones.z(), net.lecailloue.onepiece.world.GiantBones.baseY(seaBones, false)}, 16, 60, 10, seaBones == null ? 0 : seaBones.rot())));
    }

    private static net.lecailloue.onepiece.world.Shipwrecks.Wreck realWreck;
    private static net.lecailloue.onepiece.world.Cargo.Spot realCargo;
    private static net.lecailloue.onepiece.world.GiantBones.Skeleton realBones, seaBones;

    private static void real(ServerPlayer p, int[] at, double above, double back, float pitch) {
        real(p, at, above, back, pitch, 0);
    }

    private static void real(ServerPlayer p, int[] at, double above, double back, float pitch, int rot) {
        var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
        p.setGameMode(GameType.SPECTATOR);
        if (at == null) {
            log("rien de trouve pour cette scene");
            return;
        }
        log("vue reelle en " + at[0] + " " + at[1] + " base " + at[2]);
        boolean along = (rot & 1) == 1;
        p.teleportTo(level, along ? at[0] - back : at[0] + 0.5, at[2] + above, along ? at[1] + 0.5 : at[1] - back, along ? -90 : 0, pitch);
    }

    private static void seaView(String name, net.lecailloue.onepiece.world.Terrain.Sea sea, int above, float pitch) {
        SCENES.add(new Scene(name, 320, CameraType.FIRST_PERSON, 0, p -> {
            var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
            int[] spot = net.lecailloue.onepiece.world.Terrain.findZone(sea, 0, -3250);
            double floor = net.lecailloue.onepiece.world.Terrain.height(spot[0], spot[1]);
            log("mer " + sea + " en " + spot[0] + " " + spot[1] + " : fond " + floor);
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(level, spot[0] + 0.5, floor + above, spot[1] + 0.5, 20, pitch);
            if (sea == net.lecailloue.onepiece.world.Terrain.Sea.DEEP) {
                seaMonster(p, net.lecailloue.onepiece.SeaMonster.Kind.MORAY, level, spot[0] + 0.5, floor + 22, spot[1] + 36.5);
            }
        }));
    }

    private static void oceanLife() {
        for (String zone : new String[]{"vie_recif", "vie_large"}) {
            boolean reef = zone.endsWith("recif");
            SCENES.add(new Scene(zone, 260, CameraType.FIRST_PERSON, 0, p -> {
                var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
                int[] spot = net.lecailloue.onepiece.world.Terrain.findZone(reef ? net.lecailloue.onepiece.world.Terrain.Sea.CORAL : net.lecailloue.onepiece.world.Terrain.Sea.DEEP, 0, -3250);
                double floor = net.lecailloue.onepiece.world.Terrain.height(spot[0], spot[1]);
                p.setGameMode(GameType.CREATIVE);
                p.teleportTo(level, spot[0] + 0.5, Math.min(net.lecailloue.onepiece.world.Terrain.SEA - 6, floor + 8), spot[1] + 0.5, 0, 5);
                p.getAbilities().flying = true;
                p.onUpdateAbilities();
            }));
        }
    }

    /** Essai avec un shader (variable SHADERTEST : le nom du pack) : quelques scenes seulement, au ralenti, l'ordinateur d'essai n'a pas de carte graphique. */
    private static final String SHADER = System.getenv("SHADERTEST");
    private static final java.util.Set<String> SHADER_SCENES = java.util.Set.of("00", "M1", "M2", "M4", "R3");

    private static void scenes() {
        scene("00_mise_en_place", 60, CameraType.FIRST_PERSON, p -> { });
        if (SHADER != null) {
            elementScenes();
            sixScenes();
            captainScenes();
            gearScenes();
            robotScenes();
            birdScenes();
            surgeScenes();
            snakeScenes();
            punchScenes();
            bastionScenes();
            dinoScenes();
            SCENES.removeIf(s -> !SHADER_SCENES.contains(s.name.substring(0, 2)));
            // de jour, et quelques-unes de nuit aussi
            List<Scene> all = new ArrayList<>(List.of(SCENES.get(0)));
            for (Scene s : SCENES) if (!s.name.startsWith("00")) {
                all.add(new Scene(s.name, s.ticks, s.camera, s.turn, p -> {
                    s.setup.accept(p);
                    p.server.overworld().setDayTime(6000);
                }));
                if (java.util.Set.of("d3", "e7", "c8", "r1", "rS", "z2", "zE", "zH", "zJ", "x1", "v1", "v3", "q1", "q4", "q5", "q6", "q7", "q8", "q9", "R1", "R3", "R5", "U4", "U6", "M1").contains(s.name.substring(0, 2))) all.add(new Scene(s.name.replaceFirst("_", "_nuit_"), s.ticks, s.camera, s.turn, p -> {
                    s.setup.accept(p);
                    p.server.overworld().setDayTime(18000);
                }));
            }
            SCENES.clear();
            SCENES.addAll(all);
            if (SHADER_SCENES.contains("d3")) zoan("P0_phoenix_nuit_face", 50, CameraType.THIRD_PERSON_FRONT, 25, Fruit.PHOENIX, 0.5, false);
            if (SHADER_SCENES.contains("d3")) zoan("P2_phoenix_vol", 54, CameraType.THIRD_PERSON_FRONT, 50, Fruit.PHOENIX, -14, true);
            return;
        }
        if (ONLY_GUM) {
            gumScenes();
            return;
        }
        if (ONLY_NEKO) {
            nekoScenes();
            return;
        }
        if (ONLY_ZOAN) {
            zoanScenes();
            return;
        }
        if (ONLY_TRIO) {
            trioScenes();
            return;
        }
        if (ONLY_BISCUIT) {
            biscuitScenes();
            if (!FEW.isEmpty()) SCENES.removeIf(s -> !s.name.startsWith("00") && !FEW.contains(s.name.substring(0, 2)));
            return;
        }
        if (ONLY_DRAGON) {
            dragonScenes();
            return;
        }
        if (ONLY_TERRE) {
            earthScenes();
            return;
        }
        if (ONLY_FORET) {
            forestScenes();
            return;
        }
        if (ONLY_CRAB) {
            for (int t : new int[]{60, 140}) {
                SCENES.add(new Scene("C_crabes_" + t, t, CameraType.FIRST_PERSON, 0, p -> {
                    var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
                    int[] spot = net.lecailloue.onepiece.world.Terrain.findZone(net.lecailloue.onepiece.world.Terrain.Sea.DEEP, 0, -3250);
                    int by = 150;
                    for (int cx = -1; cx <= 1; cx++) for (int cz = -1; cz <= 1; cz++) {
                        level.getChunk((spot[0] >> 4) + cx, (spot[1] >> 4) + cz);
                        level.setChunkForced((spot[0] >> 4) + cx, (spot[1] >> 4) + cz, true);
                    }
                    for (int dx = -10; dx <= 10; dx++) for (int dz = -10; dz <= 10; dz++) {
                        { level.setBlockAndUpdate(new net.minecraft.core.BlockPos(spot[0] + dx, by - 1, spot[1] + dz), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()); level.setBlockAndUpdate(new net.minecraft.core.BlockPos(spot[0] + dx, by, spot[1] + dz), net.minecraft.world.level.block.Blocks.SAND.defaultBlockState()); }
                        for (int dy = 1; dy <= 3; dy++) level.setBlockAndUpdate(new net.minecraft.core.BlockPos(spot[0] + dx, by + dy, spot[1] + dz), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
                    }
                    if (p.tickCount % 2 == 0 || true) {
                        for (int i = 0; i < 4; i++) {
                            var crab = OnePieceMod.FISH.get(i % 2 == 0 ? net.lecailloue.onepiece.SeaFish.Kind.CRAB_RED : net.lecailloue.onepiece.SeaFish.Kind.CRAB_SPIDER).get().create(level);
                            crab.moveTo(spot[0] + 0.5 + (i - 1.5) * 1.6, by + 1, spot[1] + 3.5, i * 70, 0);
                            crab.setPersistenceRequired();
                            level.addFreshEntity(crab);
                        }
                    }
                    p.setGameMode(GameType.SPECTATOR);
                    p.teleportTo(level, spot[0] + 0.5, by + 3, spot[1] - 2.5, 0, 30);
                }));
            }
            return;
        }
        if (ONLY_BEACH) {
            int n = 0;
            for (var island : net.lecailloue.onepiece.world.Islands.ALL) {
                if (n++ >= 4) break;
                beachView(island);
                beachClose(island);
            }
            return;
        }
        if (ONLY_YUKI) {
            yukiScenes();
            return;
        }
        if (ONLY_TORNADO) {
            tornadoScenes();
            return;
        }
        if (ONLY_LUNE) {
            luneScenes();
            lunePremierePersonne();
            return;
        }
        if (ONLY_SEAMON) {
            tornadoScenes();
            oceanLife();
            for (var kind : net.lecailloue.onepiece.SeaMonster.Kind.values()) {
                for (int ticks : new int[]{80, 105}) seaMonView("M_" + kind.id + "_" + ticks, kind, ticks, false);
            }
            for (var kind : new net.lecailloue.onepiece.SeaMonster.Kind[]{net.lecailloue.onepiece.SeaMonster.Kind.HAMMER_SHARK,
                    net.lecailloue.onepiece.SeaMonster.Kind.MORAY, net.lecailloue.onepiece.SeaMonster.Kind.KRAKEN}) {
                seaMonView("M_" + kind.id + "_morsure", kind, 80, true);
            }
            return;
        }
        if (ONLY_TSUNAMI) {
            for (int t : new int[]{30, 55, 100, 140, 150}) gura("98_tsunami_" + t, t, Move.TILT, 0, 4.5, 9.5, -4.5, 12.5);
            return;
        }
        if (ONLY_FISH) {
            var kinds = net.lecailloue.onepiece.SeaFish.Kind.values();
            fishView("V_poissons_4", java.util.Arrays.copyOfRange(kinds, 11, 16));
            fishView("V_poissons_5", java.util.Arrays.copyOfRange(kinds, 16, 21));
            fishView("V_poissons_6", java.util.Arrays.copyOfRange(kinds, 21, kinds.length));
            SCENES.add(new Scene("V_kraken", 220, CameraType.FIRST_PERSON, 0, p -> {
                var level = p.server.getLevel(net.lecailloue.onepiece.world.Travel.GRAND_LINE);
                int[] spot = net.lecailloue.onepiece.world.Terrain.findZone(net.lecailloue.onepiece.world.Terrain.Sea.DEEP, 0, -3250);
                double floor = net.lecailloue.onepiece.world.Terrain.height(spot[0], spot[1]);
                double y = floor + (net.lecailloue.onepiece.world.Terrain.SEA - floor) * 0.5;
                p.setGameMode(GameType.SPECTATOR);
                p.teleportTo(level, spot[0] + 0.5, y, spot[1] + 0.5, 0, 0);
                seaMonster(p, net.lecailloue.onepiece.SeaMonster.Kind.KRAKEN, level, spot[0] + 15.5, y, spot[1] + 75.5);
            }));
            return;
        }
        if (ONLY_WRECKS) {
            wreckScenes();
            return;
        }
        if (ONLY_SEA) {
            seaScenes();
            return;
        }
        if (ONLY_SKILLS) {
            skillScenes();
            return;
        }
        if (ONLY_ENER) {
            enerScenes();
            return;
        }
        if (ONLY_CARTE) {
            chartScenes();
            if (!CARTE.isEmpty()) SCENES.removeIf(s -> s.name.startsWith("V_") && CARTE.stream().noneMatch(s.name::startsWith));
            return;
        }
        if (ONLY_SNAKE) {
            CameraType eyes = CameraType.FIRST_PERSON;
            snake("zG_brise_cote", 44, eyes, "steve", 14, cast(Move.GUMBROKEN), 14.5, 206.5, 9.5, 28, 90);
            snake("zH_cotes_cote", 40, eyes, "steve", 10, cast(Move.GUMSIDES), 0.5, 206.5, 12.5, 32, 180);
            snake("zI_saut_cote", 60, eyes, "steve", 45, cast(Move.GUMLEAP), 6.5, 201.5, 4.5, 8, 124);
            snake("zJ_fous_cote", 190, eyes, "steve", 150, cast(Move.GUMRICOCHET), 24.5, 214.5, 18.5, 32, 125);
            skillScene("S1_haki", Fruit.GOMU, 19, 30, p -> net.lecailloue.onepiece.Haki.set(p, 2));
            return;
        }
        if (ONLY_TOWN) {
            SCENES.add(new Scene("W_00_attente", 500, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -5880 + 0.5, 69.2 - 1.62, -6463 + 0.5, 90.0F, 11.3F);
                p.server.overworld().setDayTime(6000);
                
            }));
            SCENES.add(new Scene("W_a_propose", 170, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -5880 + 0.5, 69.2 - 1.62, -6463 + 0.5, 90.0F, 11.3F);
                p.server.overworld().setDayTime(6000);
                p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete oublie tout");p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.Habitant.class, p.getBoundingBox().inflate(9)).forEach(net.minecraft.world.entity.Entity::discard);net.lecailloue.onepiece.Habitant h = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h.sInstalle(net.lecailloue.onepiece.Habitant.rang("ancien"), "", net.minecraft.core.BlockPos.containing(-12380+6496, 68, 6529-12992), 3); h.moveTo(-12380+6496.5, 68, 6529-12991.5, -90, 0); h.yBodyRot = h.yHeadRot = -90; h.setNoAi(true); p.serverLevel().addFreshEntity(h);{ var sol = h.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h.setPos(h.getX(), sol.getY(), h.getZ()); }net.lecailloue.onepiece.world.Quetes.parle(h, p, 0);Thread t1500 = new Thread(() -> { try { Thread.sleep(1500); } catch (InterruptedException e) { return; } var mc = net.minecraft.client.Minecraft.getInstance(); mc.execute(() -> { if (mc.screen == null) return; float s = Math.min((mc.screen.width - 12F) / 384, (mc.screen.height - 12F) / 240); mc.screen.mouseClicked((mc.screen.width - 384 * s) / 2 + 292 * s, (mc.screen.height - 240 * s) / 2 + 92 * s, 0); }); }); t1500.start();
            }));
            SCENES.add(new Scene("W_b_signes", 60, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -5880 + 0.5, 69.6 - 1.62, -6463 + 0.5, 90.0F, 8.1F);
                p.server.overworld().setDayTime(6000);
                p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete finit accueil");p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete prend secret");p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete prend gardien");p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.Habitant.class, p.getBoundingBox().inflate(9)).forEach(net.minecraft.world.entity.Entity::discard);net.lecailloue.onepiece.Habitant h0 = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h0.sInstalle(net.lecailloue.onepiece.Habitant.rang("dame"), "", net.minecraft.core.BlockPos.containing(-12381+6496, 69, 6526-12992), 3); h0.moveTo(-12381+6496.5, 69, 6526-12991.5, -80, 0); h0.yBodyRot = h0.yHeadRot = -80; h0.setNoAi(true); p.serverLevel().addFreshEntity(h0);{ var sol = h0.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h0.setPos(h0.getX(), sol.getY(), h0.getZ()); } net.lecailloue.onepiece.Habitant h1 = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h1.sInstalle(net.lecailloue.onepiece.Habitant.rang("teinturiere"), "", net.minecraft.core.BlockPos.containing(-12382+6496, 69, 6528-12992), 3); h1.moveTo(-12382+6496.5, 69, 6528-12991.5, -90, 0); h1.yBodyRot = h1.yHeadRot = -90; h1.setNoAi(true); p.serverLevel().addFreshEntity(h1);{ var sol = h1.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h1.setPos(h1.getX(), sol.getY(), h1.getZ()); } net.lecailloue.onepiece.Habitant h2 = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h2.sInstalle(net.lecailloue.onepiece.Habitant.rang("boulangere"), "", net.minecraft.core.BlockPos.containing(-12382+6496, 69, 6530-12992), 3); h2.moveTo(-12382+6496.5, 69, 6530-12991.5, -90, 0); h2.yBodyRot = h2.yHeadRot = -90; h2.setNoAi(true); p.serverLevel().addFreshEntity(h2);{ var sol = h2.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h2.setPos(h2.getX(), sol.getY(), h2.getZ()); } net.lecailloue.onepiece.Habitant h3 = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h3.sInstalle(net.lecailloue.onepiece.Habitant.rang("ancien"), "", net.minecraft.core.BlockPos.containing(-12381+6496, 69, 6532-12992), 3); h3.moveTo(-12381+6496.5, 69, 6532-12991.5, -100, 0); h3.yBodyRot = h3.yHeadRot = -100; h3.setNoAi(true); p.serverLevel().addFreshEntity(h3);{ var sol = h3.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h3.setPos(h3.getX(), sol.getY(), h3.getZ()); }
            }));
            SCENES.add(new Scene("W_c_boutique", 90, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -5880 + 0.5, 69.2 - 1.62, -6463 + 0.5, 90.0F, 11.3F);
                p.server.overworld().setDayTime(6000);
                p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.Habitant.class, p.getBoundingBox().inflate(9)).forEach(net.minecraft.world.entity.Entity::discard);net.lecailloue.onepiece.Habitant h = net.lecailloue.onepiece.OnePieceMod.HABITANT.get().create(p.serverLevel()); h.sInstalle(net.lecailloue.onepiece.Habitant.rang("theiere"), "", net.minecraft.core.BlockPos.containing(-12380+6496, 68, 6529-12992), 3); h.moveTo(-12380+6496.5, 68, 6529-12991.5, -90, 0); h.yBodyRot = h.yHeadRot = -90; h.setNoAi(true); p.serverLevel().addFreshEntity(h);{ var sol = h.blockPosition(); while (!p.serverLevel().getBlockState(sol.below()).isFaceSturdy(p.serverLevel(), sol.below(), net.minecraft.core.Direction.UP) && sol.getY() > 50) sol = sol.below(); h.setPos(h.getX(), sol.getY(), h.getZ()); }net.lecailloue.onepiece.world.Quetes.parle(h, p, 0);
            }));
            SCENES.add(new Scene("W_f_feuilles", 120, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -5875 + 0.5, 70.4 - 1.62, -6458 + 0.5, 135.0F, 16.3F);
                p.server.overworld().setDayTime(6000);
                p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.Habitant.class, p.getBoundingBox().inflate(9)).forEach(net.minecraft.world.entity.Entity::discard);p.setGameMode(GameType.CREATIVE); p.getAbilities().flying = true; p.onUpdateAbilities();p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete prend brouillons");net.minecraft.client.Minecraft.getInstance().execute(() -> net.minecraft.client.Minecraft.getInstance().options.hideGui = false);
            }));
            SCENES.add(new Scene("W_i_attente", 300, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -6263 + 0.5, 94 - 1.62, -6416 + 0.5, 0.0F, 19.7F);
                p.server.overworld().setDayTime(6000);
                
            }));
            SCENES.add(new Scene("W_j_the", 100, CameraType.FIRST_PERSON, 0, p -> {
                if (p.level().dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) net.lecailloue.onepiece.world.Travel.go(p, net.lecailloue.onepiece.world.Islands.ALL.get(0));
                p.setGameMode(GameType.SPECTATOR); net.minecraft.client.Minecraft.getInstance().options.hideGui = true;
                p.teleportTo(p.serverLevel(), -6260 + 0.5, 91 - 1.62, -6410 + 0.5, 31.0F, 9.7F);
                p.server.overworld().setDayTime(6000);
                p.setGameMode(GameType.CREATIVE); p.getAbilities().flying = true; p.onUpdateAbilities();p.server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), "quete prend the");net.minecraft.client.Minecraft.getInstance().execute(() -> net.minecraft.client.Minecraft.getInstance().options.hideGui = false);
            }));
            return;
        }
        if (ONLY_ISLANDS) {
            for (var island : net.lecailloue.onepiece.world.Islands.ALL) cardView(island);
            var first = net.lecailloue.onepiece.world.Terrain.MICRO.get(3);
            placeView("V_microile", first.x(), first.z(), 14, 34, 18);
            return;
        }
        slash("20_epee", net.minecraft.world.item.Items.IRON_SWORD, -1);
        slash("21_taille", net.minecraft.world.item.Items.IRON_SWORD, ClientState.CUT_WAIST);
        slash("22_tete", net.minecraft.world.item.Items.IRON_SWORD, ClientState.CUT_NECK);
        slash("23_bras", net.minecraft.world.item.Items.IRON_SWORD, ClientState.CUT_ARM);
        slash("24_hache", net.minecraft.world.item.Items.IRON_AXE, -1);
        scene("10_mochi_fruit", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.MOCHI_FRUIT.get())));
        mochi("11_tsuki", 8, Move.TSUKI, 0.5, 14.5);
        mochi("12_yaki", 8, Move.YAKI, 0.5, 14.5);
        scene("93_poing_cote", 4, CameraType.FIRST_PERSON, p -> {
            Powers.setFruit(p, Fruit.MOCHI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            Moves.use(p, Move.YAKI);
        });
        mochi("18_tsuki_debut", 4, Move.TSUKI, 0.5, 14.5);
        mochi("19_yaki_debut", 4, Move.YAKI, 0.5, 14.5);
        mochi("13_kaku", 14, Move.KAKU, 0.5, 11.5);
        mochi("14_yanagi", 9, Move.YANAGI, 0.5, 9.5);
        mochi("15_nagare", 11, Move.NAGARE, 0.5, 11.5, 2.5, 11.5);
        mochi("16_donuts", 18, Move.DONUTS, 0.5, 12.5);
        mochi("17_zangiri", 7, Move.ZANGIRI, 0.5, 9.5);
        scene("30_fruit_robin", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.HANA_FRUIT.get())));
        fruit("31_dos", 14, Fruit.HANA, Move.DOS, 25, 0.5, 6.5);
        fruit("32_clutch", 18, Fruit.HANA, Move.CLUTCH, 25, 0.5, 6.5);
        fruit("33_cien", 16, Fruit.HANA, Move.CIEN, 0, 0.5, 6.5);
        fruit("34_gigante", 14, Fruit.HANA, Move.GIGANTE, 40, 0.5, 9.5);
        fruit("35_ailes", 25, Fruit.HANA, Move.WING, 0);
        scene("40_fruit_kidd", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.JIKI_FRUIT.get())));
        fruit("41_repel", 6, Fruit.JIKI, Move.REPEL, 0, 2.5, 3.5, -2.5, 3.5);
        fruit("42_pistols", 10, Fruit.JIKI, Move.PISTOLS, 40, 0.5, 14.5);
        fruit("43_gibson", 14, Fruit.JIKI, Move.GIBSON, 55, 0.5, 6.5);
        fruit("44_corna", 9, Fruit.JIKI, Move.CORNA, 40, 0.5, 14.5);
        fruit("45_rotten", 20, Fruit.JIKI, Move.ROTTEN, 0);
        fruit("46_damned", 36, Fruit.JIKI, Move.DAMNED, 45, 0.5, 14.5);
        scene("50_fruit_yami", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.YAMI_FRUIT.get())));
        fruit("51_kurouzu", 8, Fruit.YAMI, Move.KUROUZU, 45, 0.5, 14.5);
        fruit("52_blackhole", 40, Fruit.YAMI, Move.BLACK_HOLE, 0, 0.5, 5.5, 3.5, 4.5);
        fruit("53_liberation", 9, Fruit.YAMI, Move.LIBERATION, 0, 2.5, 4.5, -2.5, 4.5);
        fruit("54_absorb", 20, Fruit.YAMI, Move.ABSORB, 0);
        fruit("55_poing", 7, Fruit.YAMI, Move.DARK_FIST, 55, 0.5, 2.5);
        scene("60_fruit_supa", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.SUPA_FRUIT.get())));
        fruit("61_griffes", 5, Fruit.SUPA, Move.SPAR_CLAW, 40, 0.5, 2.5);
        fruit("62_atomic_spar", 8, Fruit.SUPA, Move.ATOMIC_SPAR, 40, 0.5, 8.5);
        fruit("63_spiral_hollow", 12, Fruit.SUPA, Move.SPIRAL_HOLLOW, 60, 0.5, 2.5);
        fruit("64_atomic_spurt", 7, Fruit.SUPA, Move.ATOMIC_SPURT, 60, 0.5, 9.5);
        fruit("65_daisy", 14, Fruit.SUPA, Move.DAISY, 45, 0.5, 7.5);
        fruit("66_spider_dos", 20, Fruit.SUPA, Move.SPIDER, 0);
        scene("67_spider_face", 20, CameraType.THIRD_PERSON_FRONT, pl -> {
            Powers.setFruit(pl, Fruit.SUPA);
            Moves.use(pl, Move.SPIDER);
        });
        scene("68_main_lame", 6, CameraType.FIRST_PERSON, p -> {
            Powers.setFruit(p, Fruit.SUPA);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2,
                    () -> p.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true)));
        });
        scene("69_main_lame_face", 16, CameraType.THIRD_PERSON_FRONT, p -> {
            Powers.setFruit(p, Fruit.SUPA);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2,
                    () -> p.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true)));
        });
        scene("90_vol", 40, CameraType.THIRD_PERSON_BACK, p -> {
            Powers.setFruit(p, Fruit.ZUSHI);
            p.teleportTo(p.serverLevel(), 0.5, 204, 0.5, 0, 24);
            p.getAbilities().flying = true;
            p.onUpdateAbilities();
            Moves.use(p, Move.ROCK);
        });
        scene("91_main_lame_repos", 18, CameraType.FIRST_PERSON, p -> {
            Powers.setFruit(p, Fruit.SUPA);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2,
                    () -> p.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true)));
        });
        scene("70_fruit_zushi", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.ZUSHI_FRUIT.get())));
        fruit("71_jigoku", 20, Fruit.ZUSHI, Move.JIGOKU, 35, 0.5, 9.5, 2.5, 10.5);
        fruit("72_moko", 7, Fruit.ZUSHI, Move.MOKO, 35, 0.5, 9.5);
        fruit("73_soulevement", 22, Fruit.ZUSHI, Move.LIFT, 0, 2.5, 5.5, -2.5, 6.5);
        fruit("74_meteore", 9, Fruit.ZUSHI, Move.METEOR, 0, 0.5, 14.5);
        fruit("75_impact", 17, Fruit.ZUSHI, Move.METEOR, 0, 0.5, 14.5);
        fruit("76_rocher", 30, Fruit.ZUSHI, Move.ROCK, 45);
        scene("77_charge", 115, CameraType.THIRD_PERSON_BACK, p -> {
            Powers.setFruit(p, Fruit.ZUSHI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, -28);
            Moves.use(p, Move.GIANT);
        });
        giant("78_en_vol", 9);
        giant("79_cratere", 70);
        scene("87_meteorite_3d", 40, CameraType.THIRD_PERSON_BACK, p -> {
            Powers.setFruit(p, Fruit.ZUSHI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, -30);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.GIANT);
                Powers.session(p).meteor.preload(64);
            }));
        });
        giant("88_meteorite_3d_chute", 9);
        scene("89_point_violet", 30, CameraType.FIRST_PERSON, p -> {
            Powers.setFruit(p, Fruit.ZUSHI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 14);
            Moves.use(p, Move.GIANT);
        });
        scene("92_bloc_vise", 30, CameraType.FIRST_PERSON, p -> {
            Powers.setFruit(p, Fruit.SORU);
            p.serverLevel().setBlockAndUpdate(new BlockPos(0, 200, 3), Blocks.TNT.defaultBlockState());
            p.serverLevel().setBlockAndUpdate(new BlockPos(1, 200, 3), Blocks.OAK_LOG.defaultBlockState());
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 21);
            // le temps que le client connaisse le fruit
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 8, () -> ClientSetup.selected = Move.PROMETHEUS));
        });
        scene("80_fruit_big_mom", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.SORU_FRUIT.get())));
        homie("81_promethee_pierre", 35, CameraType.THIRD_PERSON_BACK, Blocks.STONE, Move.PROMETHEUS, 9.5);
        homie("82_zeus_bois", 9, CameraType.THIRD_PERSON_BACK, Blocks.OAK_LOG, Move.ZEUS, 9.5);
        homie("83_napoleon_glace", 6, CameraType.THIRD_PERSON_BACK, Blocks.PACKED_ICE, Move.NAPOLEON, 8.5);
        homie("84_gardien_terre", 30, CameraType.THIRD_PERSON_BACK, Blocks.GRASS_BLOCK, Move.GUARDIAN, 0);
        twoHomies("85_deux_ames", Blocks.STONE, Move.PROMETHEUS, Blocks.TNT, Move.ZEUS);
        twoHomies("86_deux_autres", Blocks.DIAMOND_BLOCK, Move.NAPOLEON, Blocks.CHEST, Move.GUARDIAN);
        scene("01_fruit", 30, CameraType.FIRST_PERSON, p -> p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.BARA_FRUIT.get())));
        scene("02_menu", 20, CameraType.FIRST_PERSON, p -> { });
        scene("03_ho", 6, CameraType.THIRD_PERSON_BACK, p -> {
            mob(p, -0.5, 10.5);
            Moves.use(p, Move.HO);
        });
        scene("04_crawl", 8, CameraType.THIRD_PERSON_BACK, p -> {
            mob(p, 0.5, 9.5);
            Moves.use(p, Move.CRAWL);
        });
        scene("05_senbei", 6, CameraType.THIRD_PERSON_BACK, p -> {
            mob(p, 0.5, 9.5);
            Moves.use(p, Move.SENBEI);
        });
        scene("06_festival", 25, CameraType.THIRD_PERSON_BACK, p -> {
            mob(p, 3.5, 4.5);
            mob(p, -3.5, 4.5);
            Moves.use(p, Move.FESTIVAL);
        });
        scene("07_circus", 24, CameraType.THIRD_PERSON_BACK, p -> {
            mob(p, 0.5, 6.5);
            Moves.use(p, Move.CIRCUS);
        });
        scene("08_voiture", 30, CameraType.THIRD_PERSON_FRONT, p -> Moves.use(p, Move.CAR));
        scene("09_flottaison", 60, CameraType.THIRD_PERSON_FRONT, p -> {
            p.setGameMode(GameType.SURVIVAL);
            Moves.use(p, Move.FLOAT);
        });
        scene("94_fruit_barbe_blanche", 30, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.GURA_FRUIT.get()));
        });
        gura("95_kaishin", 6, Move.KAISHIN, 40, 0.5, 8.5);
        gura("95b_kaishin_onde", 11, Move.KAISHIN, 25, 0.5, 14.5);
        gura("96_crevasses", 14, Move.FISSURE, 0, 0.5, 9.5);
        gura("96b_crevasses_apres", 50, Move.FISSURE, 0, 0.5, 9.5);
        gura("97_tremblement", 25, Move.QUAKE, 0, 0.5, 8.5, 6.5, 6.5);
        gura("97b_tremblement_cote", 27, Move.QUAKE, 0, 0.5, 8.5);
        gura("98_ile_bascule", 20, Move.TILT, 0, 4.5, 9.5, -4.5, 12.5);
        scene("98b_ile_bascule_face", 8, CameraType.THIRD_PERSON_FRONT, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.GURA);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.TILT)));
        });
        scene("95c_poing_premiere", 5, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.GURA);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.FISSURE)));
        });
        gura("99_bulle", 6, Move.BUBBLE, 30, 0.5, 18.5);
        gura("99b_bulle_eclate", 16, Move.BUBBLE, 0, 0.5, 14.5);
        scene("A0_fruit_doflamingo", 30, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            p.getInventory().setItem(p.getInventory().selected, new ItemStack(OnePieceMod.ITO_FRUIT.get()));
        });
        ito("A1_tamaito", 6, Move.TAMAITO, 40, 0.5, 24.5);
        ito("A2_goshiki", 5, Move.GOSHIKI, 35, 0.5, 7.5, 2.5, 7.5);
        ito("A3_overheat", 6, Move.OVERHEAT, 35, 0.5, 18.5);
        ito("A3b_overheat_eclate", 9, Move.OVERHEAT, 25, 0.5, 11.5);
        ito("A4_parasite", 30, Move.PARASITE, 30, 0.5, 7.5, 3.5, 8.5);
        ito("A5_cage", 45, Move.BIRDCAGE, 0, 0.5, 9.5, 4.5, 7.5);
        scene("A5b_cage_dehors_cote", 45, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.ITO);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.BIRDCAGE)));
        });
        ito("A6_recoudre", 34, Move.SEW, 0);
        scene("A6b_recoudre_face", 34, CameraType.THIRD_PERSON_FRONT, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.ITO);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.SEW)));
        });
        ito("A7_fil_volant", 16, Move.SWING, 0);
        ito("A7b_fil_volant_loin", 28, Move.SWING, 35);
        yomi("B1_hitodama", 11, Move.HITODAMA, 30, 3, 0.5, 14.5, 3.5, 13.5);
        yomi("B2_coup_glace", 17, Move.SLASH, 40, 3, 0.5, 5.5);
        yomi("B3_berceuse", 36, Move.LULLABY, 0, 8, 0.5, 6.5, 3.5, 7.5);
        yomi("B4_ame_geante", 32, Move.PARADE, 0, -8, 0.5, 11.5, 4.5, 9.5);
        yomi("B4b_ame_geante_de_cote", 32, Move.PARADE, 28, -8, 0.5, 11.5);
        scene("B5_ame_sortie_cote", 40, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.YOMI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.SOUL);
                p.teleportTo(p.serverLevel(), 0.5, 201, 5.5, 180, 20);
            }));
        });
        scene("B5b_ame_vue_du_corps", 30, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.endSoul(p);
            Powers.setFruit(p, Fruit.YOMI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.SOUL);
                p.teleportTo(p.serverLevel(), 2.5, 201, 4.5, 154, 35);
            }));
        });
        // l'ame part loin puis rentre : le joueur doit se retrouver a son point de depart (0.5, 200, 0.5)
        scene("B5c_ame_rentree", 30, CameraType.THIRD_PERSON_BACK, p -> {
            clearSky(p);
            Powers.endSoul(p);
            Powers.setFruit(p, Fruit.YOMI);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.SOUL);
                p.teleportTo(p.serverLevel(), 8.5, 203, 8.5, 0, 5);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 10, () -> Moves.use(p, Move.SOUL)));
            }));
        });
        // les ailes de Robin : en vol, vues de derriere puis de cote
        for (String[] view : new String[][]{{"C1_ailes_vol", "34"}, {"C2_ailes_vol_de_cote", "34"}, {"C3_ailes_battement_cote", "45"}}) {
            SCENES.add(new Scene(view[0], Integer.parseInt(view[1]), CameraType.THIRD_PERSON_BACK, 0, p -> {
                clearSky(p);
                Powers.endSoul(p);
                Powers.setFruit(p, Fruit.HANA);
                p.teleportTo(p.serverLevel(), 0.5, 232, 0.5, 0, 8);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.WING)));
            }));
        }
        // Cracker : ses soldats, son armure, son epee
        cracker("D1_soldat", 30, Move.SOLDIER, 25, 0.5, 11.5);
        cracker("D2_armee", 30, Move.ARMY, 0, 0.5, 14.5);
        soldierView("D3_soldat_gros_plan_cote");
        cracker("D4_armure", 20, Move.ARMOR, 0);
        scene("D4b_armure_face", 25, CameraType.THIRD_PERSON_FRONT, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.BISU);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.ARMOR)));
        });
        scene("D4c_armure_main", 25, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.setFruit(p, Fruit.BISU);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.ARMOR)));
        });
        cracker("D5_pretzel", 6, Move.PRETZEL, 40, 0.5, 6.5);
        cracker("D6_disques", 6, Move.DISCS, 30, 0.5, 14.5);
        // les Logia : feu, glace et magma
        power("E1_higan", Fruit.MERA, 13, Move.HIGAN, 30, 0.5, 16.5);
        power("E2_hiken", Fruit.MERA, 9, Move.HIKEN, 40, 0.5, 24.5);
        power("E3_lucioles", Fruit.MERA, 24, Move.HOTARUBI, 0, 0.5, 9.5);
        power("E4_pilier", Fruit.MERA, 16, Move.HIBASHIRA, 0);
        power("E5_entei", Fruit.MERA, 28, Move.ENTEI, 25, 0.5, 24.5);
        power("F1_partisan", Fruit.HIE, 6, Move.PARTISAN, 40, 0.5, 24.5);
        power("F2_faisan", Fruit.HIE, 10, Move.PHEASANT, 40, 0.5, 24.5);
        power("F3_ice_time", Fruit.HIE, 14, Move.ICE_TIME, 25, 0.5, 7.5);
        power("F4_ice_age", Fruit.HIE, 30, Move.ICE_AGE, 25, 0.5, 8.5, -5.5, 6.5);
        power("G1_daifunka", Fruit.MAGU, 10, Move.DAIFUNKA, 40, 0.5, 24.5);
        power("G2_meigo", Fruit.MAGU, 6, Move.MEIGO, 55, 0.5, 3.0);
        power("G3_inugami", Fruit.MAGU, 8, Move.INUGAMI, 55, 0.5, 24.5);
        power("G4_ryusei", Fruit.MAGU, 27, Move.RYUSEI, 20, 0.5, 14.5);
        // la foudre et la lumiere
        power("I1_laser", Fruit.PIKA, 4, Move.LASER, 40, 0.5, 14.5);
        power("I2_yasakani", Fruit.PIKA, 12, Move.YASAKANI, 0, 0.5, 14.5);
        power("I2b_yasakani_tir", Fruit.PIKA, 24, Move.YASAKANI, 40, 0.5, 14.5);
        power("I3_yata", Fruit.PIKA, 4, Move.YATA, 35);
        power("I4_coup_de_pied", Fruit.PIKA, 5, Move.LIGHT_KICK, 45, 0.5, 10.5);
        power("I5_epee", Fruit.PIKA, 20, Move.MURAKUMO, 70);
        power("I5b_epee_main", Fruit.PIKA, 20, Move.MURAKUMO, 0);
        // la chirurgie et le sable
        operation("J1_room", 20, null, 0, 0.5, 8.5);
        operation("J2_takt", 18, Move.TAKT, 40, 0.5, 7.5, -3.5, 9.5);
        operation("J3_amputate", 6, Move.AMPUTATE, 0, 0.5, 9.5, 4.5, 8.5);
        operation("J4_mes", 16, Move.MES, 55, 0.5, 6.5);
        operation("J5_gamma_knife", 5, Move.GAMMA_KNIFE, 70, 0.5, 3.5);
        power("K1_spada", Fruit.SUNA, 9, Move.SPADA, 45);
        power("K2_sables", Fruit.SUNA, 34, Move.SABLES, 20, 0.5, 8.5);
        power("K3_girasole", Fruit.SUNA, 30, Move.GIRASOLE, 20, 0.5, 14.5, 3.5, 15.5);
        power("K4_grande_espada", Fruit.SUNA, 12, Move.GRANDE_ESPADA, 55);
        power("K5_ground_death", Fruit.SUNA, 6, Move.GROUND_DEATH, 70, 0.5, 3.5);
        // l'ame de pres, de face puis de trois quarts
        for (String[] view : new String[][]{{"B5d_ame_gros_plan_cote", "-90"}, {"B5e_ame_trois_quarts_cote", "-50"}}) {
            scene(view[0], 40, CameraType.FIRST_PERSON, p -> {
                clearSky(p);
                Powers.endSoul(p);
                Powers.setFruit(p, Fruit.YOMI);
                p.teleportTo(p.serverLevel(), -3.5, 200, 3, 0, 0);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                    Moves.use(p, Move.SOUL);
                    p.teleportTo(p.serverLevel(), 0.5, 200, 3, Float.parseFloat(view[1]), 0);
                }));
            });
        }
        bones("B6_retour", 14, CameraType.THIRD_PERSON_FRONT);
        bones("B6b_squelette", 60, CameraType.THIRD_PERSON_FRONT);
        bones("B6c_squelette_main", 60, CameraType.FIRST_PERSON);
    }

    /** Une technique de Brook : on donne l'inclinaison du regard puis les cibles. */
    private static void yomi(String name, int ticks, Move move, float turn, float pitch, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            Powers.endSoul(p);
            Powers.setFruit(p, Fruit.YOMI);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    private static void clearSoldiers(ServerPlayer player) {
        Powers.dismissSoldiers(player);
        for (var mob : player.serverLevel().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(64))) if (!(mob instanceof net.lecailloue.onepiece.Habitant) && !(mob instanceof net.minecraft.world.entity.animal.Animal)) mob.discard();
    }

    /** Une scene de Monet : un sol de neige, puis quelque chose a faire un tick plus tard. */
    private static void yuki(String name, int ticks, CameraType camera, float turn, int length, Consumer<ServerPlayer> after, double... targets) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.YUKI);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            for (BlockPos pos : BlockPos.betweenClosed(-7, 199, -7, 7, 199, length)) p.serverLevel().setBlockAndUpdate(pos, Blocks.SNOW_BLOCK.defaultBlockState());
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 8);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> after.accept(p)));
        }));
    }

    /** Une scene de la Lune : la nuit, l'epee en main, toutes les techniques debloquees. */
    private static void lune(String name, int ticks, CameraType camera, float turn, float pitch, int charge, boolean night, Consumer<ServerPlayer> after, double... targets) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.LUNE);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.server.overworld().setDayTime(night ? 15000 : 6000);
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(OnePieceMod.MOON_SWORD.get()));
            Powers.session(p).moonCharge = charge;
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Powers.sync(p);
                after.accept(p);
            }));
        }));
    }

    /** Le leopard : chaque forme vue de face, puis l'eveil vu de dos. */
    private static void neko(String name, int ticks, CameraType camera, int form, boolean walk) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.NEKO);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, form == 1 ? Move.NEKOHYBRID : form == 2 ? Move.NEKOBEAST : Move.NEKOAWAKE);
                Powers.sync(p);
                if (walk) {
                    for (int i = 0; i < 30; i++) {
                        p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2 + i, () ->
                                p.setDeltaMovement(0, p.getDeltaMovement().y, 0.18)));
                    }
                }
            }));
        }));
    }

    private static void gum(String name, int ticks, CameraType camera, Move move, boolean gear) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.GOMU);
            net.lecailloue.onepiece.GumForm.cleanup(p);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            net.lecailloue.onepiece.GumForm.setUsed(p, net.lecailloue.onepiece.GumForm.ALL_USED);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (gear) Moves.use(p, Move.GUMGEAR);
                Moves.use(p, move);
                Powers.sync(p);
            }));
        }));
    }

    private static void gumScenes() {
        gum("G1_pistolet", 6, CameraType.THIRD_PERSON_FRONT, Move.GUMPISTOL, false);
        gum("G2_fusee", 7, CameraType.THIRD_PERSON_FRONT, Move.GUMROCKET, false);
        gum("G3_rafale", 22, CameraType.THIRD_PERSON_FRONT, Move.GUMGATLING, false);
        gum("G4_fouet_horizontal", 6, CameraType.THIRD_PERSON_BACK, Move.GUMWHIP, false);
        gum("G5_fouet_vertical", 16, CameraType.THIRD_PERSON_BACK, Move.GUMWHIP, false);
        gum("G6_tornade", 20, CameraType.THIRD_PERSON_BACK, Move.GUMTORNADO, false);
        gum("G7_catapulte_charge", 45, CameraType.THIRD_PERSON_FRONT, Move.GUMCATAPULT, true);
        gum("G8_scie", 30, CameraType.THIRD_PERSON_BACK, Move.GUMSAW, true);
        gum("G9_claque_charge", 70, CameraType.THIRD_PERSON_FRONT, Move.GUMCLAP, true);
        gum("G10_poing_geant", 32, CameraType.THIRD_PERSON_BACK, Move.GUMGIANT, true);
    }


    /** Une technique du fruit de la terre : un ennemi plante devant, la technique, et une seconde touche au besoin. */
    private static void earth(String name, int ticks, CameraType camera, Move move, double enemyZ, int again) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.TSUCHI);
            net.lecailloue.onepiece.EarthForm.flush();
            net.lecailloue.onepiece.VenomEntity.dismiss(p);
            for (var old : p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.VenomEntity.class, p.getBoundingBox().inflate(64))) old.discard();
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (enemyZ > 0) {
                    var husk = net.minecraft.world.entity.EntityType.HUSK.create(p.serverLevel());
                    if (husk != null) {
                        husk.moveTo(0.5, 200, 0.5 + enemyZ, 180, 0);
                        husk.setNoAi(true);
                        p.serverLevel().addFreshEntity(husk);
                    }
                }
                Moves.use(p, move);
                Powers.sync(p);
            }));
            if (again > 0) {
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + again, () -> Moves.use(p, move)));
            }
        }));
    }

    private static void earthScenes() {
        earth("T1_rocher_charge", 50, CameraType.THIRD_PERSON_FRONT, Move.EARTHROCK, 0, 0);
        earth("T2_rocher_lance", 44, CameraType.THIRD_PERSON_BACK, Move.EARTHROCK, 9, 40);
        earth("T3_vague", 12, CameraType.THIRD_PERSON_BACK, Move.EARTHWAVE, 9, 0);
        earth("T4_ecrasement_fosse", 8, CameraType.THIRD_PERSON_BACK, Move.EARTHCRUSH, 6, 0);
        earth("T5_ecrasement_couvercle", 22, CameraType.THIRD_PERSON_BACK, Move.EARTHCRUSH, 6, 0);
        earth("T6_arene", 16, CameraType.THIRD_PERSON_BACK, Move.EARTHARENA, 0, 0);
        earth("T7_clap_dalles", 12, CameraType.THIRD_PERSON_BACK, Move.EARTHCLAP, 7, 0);
        earth("T8_clap_ferme", 22, CameraType.THIRD_PERSON_BACK, Move.EARTHCLAP, 7, 0);
        earth("T9_max_dalles", 14, CameraType.THIRD_PERSON_BACK, Move.EARTHMAX, 8, 0);
        earth("T10_max_fosse", 32, CameraType.THIRD_PERSON_BACK, Move.EARTHMAX, 8, 0);
        earth("T11_terre_cubes", 24, CameraType.THIRD_PERSON_BACK, Move.EARTHLAND, 14, 0);
        earth("T12_terre_lances", 40, CameraType.THIRD_PERSON_BACK, Move.EARTHLAND, 14, 0);
    }


    /** Une technique du fruit de la foret : un ennemi plante devant, la technique, puis (si on veut) la camera qui regarde en l'air. */
    private static void forest(String name, int ticks, CameraType camera, Move move, double enemyZ, boolean lookUp) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.MORI);
            net.lecailloue.onepiece.EarthForm.flush();
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (enemyZ > 0) {
                    var husk = (lookUp ? net.minecraft.world.entity.EntityType.IRON_GOLEM : net.minecraft.world.entity.EntityType.HUSK).create(p.serverLevel());
                    if (husk != null) {
                        husk.moveTo(0.5, 200, 0.5 + enemyZ, 180, 0);
                        husk.setNoAi(true);
                        p.serverLevel().addFreshEntity(husk);
                    }
                }
                Moves.use(p, move);
                Powers.sync(p);
            }));
        }));
    }

    private static void forestScenes() {
        forest("F1_racines", 16, CameraType.FIRST_PERSON, Move.FORESTROOTS, 7, false);
        forest("F2_entrave", 20, CameraType.FIRST_PERSON, Move.FORESTBIND, 6, false);
        forest("F3_transformation_geante", 24, CameraType.THIRD_PERSON_FRONT, Move.FORESTTREE, 0, false);
        forest("F4_chenes_poussent", 12, CameraType.THIRD_PERSON_BACK, Move.FORESTOAKS, 14, false);
        forest("F5_chenes_hauteur", 26, CameraType.THIRD_PERSON_BACK, Move.FORESTOAKS, 14, false);
        forest("F6_chenes_lances", 40, CameraType.THIRD_PERSON_BACK, Move.FORESTOAKS, 14, false);
        forest("F7_ciel_apparait", 20, CameraType.THIRD_PERSON_BACK, Move.FORESTSKY, 9, true);
        forest("F8_ciel_tombe", 36, CameraType.THIRD_PERSON_BACK, Move.FORESTSKY, 9, true);
        forest("F9_ciel_tronc", 56, CameraType.THIRD_PERSON_BACK, Move.FORESTSKY, 9, true);
        forest("F10_liane", 5, CameraType.THIRD_PERSON_BACK, Move.FORESTVINE, 9, false);
        forest("F11_feuilles", 22, CameraType.THIRD_PERSON_FRONT, Move.FORESTLEAVES, 0, false);
        forest("F12_graine_pousse", 60, CameraType.THIRD_PERSON_BACK, Move.FORESTSEED, 6, false);
        forest("F13_bosquet", 30, CameraType.THIRD_PERSON_BACK, Move.FORESTGROVE, 0, false);
    }

    private static void leoMove(String name, int ticks, CameraType camera, int form, Move move, double enemyZ) {
        SCENES.add(new Scene(name, ticks, camera, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.NEKO);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, form == 1 ? Move.NEKOHYBRID : form == 2 ? Move.NEKOBEAST : Move.NEKOAWAKE);
                java.util.Arrays.fill(Powers.session(p).readyAt, 0);
                if (enemyZ > 0) {
                    var husk = net.minecraft.world.entity.EntityType.HUSK.create(p.serverLevel());
                    if (husk != null) {
                        husk.moveTo(0.5, 200, 0.5 + enemyZ, 180, 0);
                        husk.setNoAi(true);
                        p.serverLevel().addFreshEntity(husk);
                    }
                }
                Moves.use(p, move);
                Powers.sync(p);
            }));
        }));
    }

    /** Une technique de poison, de cire ou de glisse, avec un ennemi plante devant (il tient une epee). */
    private static void trio(String name, int ticks, CameraType camera, float turn, Move move, double enemyZ) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.removeAllEffects();
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, move.fruit);
            net.lecailloue.onepiece.EarthForm.flush();
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            for (var old : p.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.monster.Monster.class, p.getBoundingBox().inflate(40))) old.discard();
            if (name.startsWith("DK3e")) for (int x = 3; x <= 9; x++) for (int z = -9; z <= 9; z++) {
                for (int y = 200; y < 200 + Math.min(2, (x - 1) / 2); y++) p.serverLevel().setBlockAndUpdate(new BlockPos(x, y, z), Blocks.STONE_BRICKS.defaultBlockState());
            }
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (enemyZ > 0) {
                    Mob husk = name.startsWith("DK5") ? EntityType.IRON_GOLEM.create(p.serverLevel()) : EntityType.HUSK.create(p.serverLevel());
                    if (husk != null) {
                        husk.moveTo(0.5, 200, 0.5 + enemyZ, 180, 0);
                        husk.setNoAi(move != Move.SLIPPUCK);
                        if (move == Move.HOROSHOT && ticks > 30) husk.setHealth(4);
                        husk.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
                        p.serverLevel().addFreshEntity(husk);
                    }
                }
                Moves.use(p, move);
                Powers.sync(p);
                // le geant de vingt blocs se regarde de loin : il ne bouge plus, et on s'eloigne
                if (name.matches("DK[56][abcdg].*")) {
                    for (var giant : p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.VenomEntity.class, p.getBoundingBox().inflate(64))) giant.still = true;
                    if (turn == 135) p.teleportTo(p.serverLevel(), 15, 200, 7, 135, -16);
                    else if (turn == 180) p.teleportTo(p.serverLevel(), 0.5, 200, 15, 180, -14);
                    else p.teleportTo(p.serverLevel(), -15, 200, 0, -90, -15);
                }
                if (name.startsWith("DK1b") || name.startsWith("DK1c")) p.teleportTo(p.serverLevel(), -5.5, 200, name.startsWith("DK1b") ? 8 : 7.5, -90, 8);
                // la maree et le nuage se regardent d'en haut, debout sur un bloc invisible
                if (name.matches("(DK2c|DK3[abe]).*")) {
                    p.serverLevel().setBlockAndUpdate(new BlockPos(-10, 205, name.startsWith("DK2") ? 6 : 0), Blocks.BARRIER.defaultBlockState());
                    p.teleportTo(p.serverLevel(), -9.5, 206, name.startsWith("DK2") ? 6.5 : 0.5, -90, 34);
                }
                // vus de face : on passe de l'autre cote
                if (name.startsWith("H4") || name.startsWith("H5b")) p.teleportTo(p.serverLevel(), 0.5, 200, name.startsWith("H4") ? 8.5 : 12.5, 180, 5);
            }));
        }));
    }

    /** Un dragon des tempetes : fige dans une pose (kind : 0 repos, 1 souffle, 2 foudre, 3 vol), ou libre de se battre (kind : -1). */
    private static void dragon(String name, int ticks, int kind, double x, double y, double z, float yaw, Consumer<ServerPlayer> after) {
        SCENES.add(new Scene(name, ticks, CameraType.FIRST_PERSON, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            ServerLevel level = p.serverLevel();
            for (var old : level.getEntitiesOfClass(net.lecailloue.onepiece.StormDragon.class, p.getBoundingBox().inflate(300))) old.discard();
            sweep(p);
            level.setDayTime(name.contains("nuit") ? 18000 : 6000);
            p.removeAllEffects();
            p.setGameMode(GameType.CREATIVE);
            p.teleportTo(level, 0.5, 200, 0.5, 0, -8);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (kind > -2) {
                    var dragon = net.lecailloue.onepiece.OnePieceMod.STORM_DRAGON.get().create(level);
                    dragon.moveTo(x, y, z, yaw, 0);
                    dragon.yHeadRot = dragon.yBodyRot = yaw;
                    dragon.setNoAi(kind >= 0);
                    level.addFreshEntity(dragon);
                    if (kind == 1 || kind == 2) dragon.act(kind);
                    if (kind == 3) dragon.pose(true);
                }
                after.accept(p);
            }));
        }));
    }

    private static void fighter(ServerPlayer p) {
        p.setGameMode(GameType.SURVIVAL);
        p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE, 2000, 4, false, false));
        p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE, 2000, 0, false, false));
    }

    /** Ce que les scenes d'avant ont laisse par terre. */
    private static void sweep(ServerPlayer p) {
        for (var e : p.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Entity.class, p.getBoundingBox().inflate(60),
                e -> e instanceof net.minecraft.world.entity.item.ItemEntity || e instanceof net.minecraft.world.entity.ExperienceOrb)) e.discard();
    }

    /** Un combat filme : le joueur est arme, et le dragon part de la. */
    private static void film(String name, int ticks, double x, double y, double z, float yaw, Consumer<net.lecailloue.onepiece.StormDragon> after, double... eye) {
        FILMS.put(name, eye);
        dragon(name, ticks, -1, x, y, z, yaw, p -> {
            Powers.setFruit(p, Fruit.NONE);
            p.setGameMode(GameType.SURVIVAL);
            p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE, 2000, 2, false, false));
            p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.REGENERATION, 2000, 2, false, false));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new ItemStack(net.minecraft.world.item.Items.DIAMOND_SWORD));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, new ItemStack(net.minecraft.world.item.Items.IRON_CHESTPLATE));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.LEGS, new ItemStack(net.minecraft.world.item.Items.IRON_LEGGINGS));
            for (var d : p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.StormDragon.class, p.getBoundingBox().inflate(100))) {
                d.setTarget(p);
                after.accept(d);
            }
        });
    }

    /** Le fruit du dragon : la forme animale prise par le joueur, puis une technique. */
    private static void ryu(String name, int ticks, CameraType camera, float turn, double x, double y, double z, float yaw, float pitch, boolean air, Consumer<ServerPlayer> after) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            for (var old : p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.StormDragon.class, p.getBoundingBox().inflate(300))) old.discard();
            sweep(p);
            p.serverLevel().setDayTime(name.contains("nuit") ? 18000 : 6000);
            p.removeAllEffects();
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.DRAGON);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), x, y, z, yaw, pitch);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                if (air) Moves.use(p, Move.DRAGONFORM);
                after.accept(p);
            }));
        }));
    }

    private static void ryuScenes() {
        FILMS.put("FILM6_fruit_dragon", new double[]{-10, 201.6, -5, 3});
        ryu("FILM6_fruit_dragon", 205, CameraType.FIRST_PERSON, 0, 0.5, 200, 0.5, 0, 0, false, p -> {
            mob(p, 3.5, 9.5);
            mob(p, -3.5, 11.5);
            mob(p, 0.5, 13.5);
        });
        FILMS.put("FILM7_fruit_vol", new double[0]);
        ryu("FILM7_fruit_vol", 170, CameraType.THIRD_PERSON_BACK, 0, 21.5, 206, 0.5, 0, 0, false, p -> {
            p.getAbilities().flying = false;
            p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 40, 0, false, false));
        });
        FILMS.put("FILM8_fruit_pique", new double[0]);
        ryu("FILM8_fruit_pique", 70, CameraType.THIRD_PERSON_BACK, 0, 0.5, 211, -26, 0, 0, false, p -> {
            p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 40, 0, false, false));
            for (int i = 0; i < 6; i++) mob(p, -2.5 + i % 3 * 2.5, -4.5 + i / 3 * 3);
        });
        ryu("Z20_dragon_forme_face", 70, CameraType.THIRD_PERSON_FRONT, 0, 0.5, 200, 0.5, 0, 0, true, p -> {});
        ryu("Z21_dragon_forme_dos", 70, CameraType.THIRD_PERSON_BACK, 0, 0.5, 200, 0.5, 0, 0, true, p -> {});
        ryu("Z22_dragon_avance_dos", 60, CameraType.THIRD_PERSON_BACK, 0, 0.5, 206, -18, 0, 0, true, p -> {});
        ryu("Z23_dragon_avance_cote", 60, CameraType.THIRD_PERSON_BACK, 1, -18, 204, 12, -90, 0, true, p -> {});
        ryu("Z24_dragon_souffle_dos", 34, CameraType.THIRD_PERSON_BACK, 0, 0.5, 200, 0.5, 0, 18, true, p -> {
            mob(p, 2.5, 11.5);
            mob(p, -1.5, 12.5);
            Moves.use(p, Move.DRAGONBREATH);
        });
        ryu("Z25_dragon_souffle_yeux", 34, CameraType.FIRST_PERSON, 0, 0.5, 200, 0.5, 0, 18, true, p -> {
            mob(p, 2.5, 11.5);
            mob(p, -1.5, 12.5);
            Moves.use(p, Move.DRAGONBREATH);
        });
        ryu("Z26_dragon_foudre_face_nuit", 30, CameraType.THIRD_PERSON_FRONT, 0, 0.5, 200, 0.5, 0, 0, true, p -> {
            mob(p, 5.5, 3.5);
            mob(p, -5.5, 2.5);
            Moves.use(p, Move.DRAGONSTORM);
        });
        ryu("Z26b_dragon_morsure", 70, CameraType.THIRD_PERSON_FRONT, 0, 0.5, 200, 0.5, 0, 10, true, p -> {});
        ryu("Z27_dragon_arbre", 40, CameraType.THIRD_PERSON_BACK, 0, 0.5, 200, 0.5, 0, 0, false, p -> {});
        ryu("Z27b_dragon_arbre_info", 40, CameraType.THIRD_PERSON_BACK, 0, 0.5, 200, 0.5, 0, 0, false, p -> {});
        ryu("Z28_dragon_liste", 40, CameraType.THIRD_PERSON_BACK, 0, 0.5, 200, 0.5, 0, 0, false, p -> {});
        ryu("Z29_dragon_fruit", 40, CameraType.FIRST_PERSON, 0, 0.5, 200, 0.5, 0, 0, false, p -> {
            Powers.setFruit(p, Fruit.NONE);
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(net.lecailloue.onepiece.OnePieceMod.DRAGON_FRUIT.get()));
            p.getInventory().setItem(1, new ItemStack(net.lecailloue.onepiece.OnePieceMod.STORM_HEART.get()));
            p.getInventory().setItem(2, new ItemStack(net.lecailloue.onepiece.OnePieceMod.AZURE_SCALE.get(), 4));
        });
    }

    /** Le golem croustillant fige dans une action, puis l'armure portee. */
    private static void golem(String name, int ticks, int kind, double z, float yaw) {
        SCENES.add(new Scene(name, ticks, CameraType.FIRST_PERSON, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, -10);
            var golem = net.lecailloue.onepiece.OnePieceMod.BISCUIT_GOLEM.get().create(p.serverLevel());
            golem.moveTo(0.5, 200, z, yaw, 0);
            golem.yBodyRot = golem.yHeadRot = yaw;
            golem.setNoAi(true);
            p.serverLevel().addFreshEntity(golem);
            if (kind > 0) golem.start(kind);
        }));
    }

    /** Une technique lancee au milieu de la plateforme, avec des proies aux endroits donnes (x, z). */
    private static void technique(String name, Fruit fruit, int ticks, CameraType view, Move move, double... prey) {
        SCENES.add(new Scene(name, ticks, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, fruit);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, move == Move.MAXIM ? -14 : 4);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** La suite d'une scene ; sa copie de nuit a la meme. */
    private static Consumer<ServerPlayer> later(String name) { return LATER.getOrDefault(name, LATER.get(name.replace("_nuit_", "_"))); }

    /** Ce qui n'arrive que trente ticks avant la photo. */
    private static final java.util.Map<String, Consumer<ServerPlayer>> LATER = new java.util.HashMap<>();

    /** Le fruit du pterosaure : la creature est sortie du tourbillon depuis longtemps quand la suite commence. */
    private static void ptero(String name, int ticks, CameraType camera, float turn, double z, float pitch, Consumer<ServerPlayer> after, double... prey) { beast(Fruit.PTERO, Move.PTEROFORM, name, ticks, camera, turn, z, pitch, after, prey); }

    private static void beast(Fruit fruit, Move form, String name, int ticks, CameraType camera, float turn, double z, float pitch, Consumer<ServerPlayer> after, double... prey) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, fruit);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, z, 0, pitch);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, form)));
        }));
        if (after != null) LATER.put(name, after);
    }

    private static void pteroScenes() {
        ptero("Z30_ptero_tourbillon", 27, CameraType.THIRD_PERSON_FRONT, 25, 0.5, 5, null);
        if (!QUICK) ptero("Z31_ptero_sur_place", 78, CameraType.THIRD_PERSON_FRONT, 32, 0.5, 0, null, 2.5, 0.5);
        if (!QUICK) ptero("Z32_ptero_avance_court", 92, CameraType.THIRD_PERSON_BACK, 0, -17.5, -6, null);
        if (!QUICK) ptero("Z33_ptero_rafale_cote", 78, CameraType.FIRST_PERSON, 0, 0.5, 12, p -> Moves.use(p, Move.PTEROBREATH), 0.5, 8.5);
        if (!QUICK) ptero("Z34_ptero_impact_cote", 78, CameraType.FIRST_PERSON, 0, 0.5, 60, p -> Moves.use(p, Move.PTERODIVE), 4.5, 4.5);
        ptero("Z35_ptero_yeux", 78, CameraType.FIRST_PERSON, 0, 0.5, 12, p -> Moves.use(p, Move.PTEROBREATH), 0.5, 8.5);
        if (!QUICK) ptero("Z36_ptero_pose", 90, CameraType.THIRD_PERSON_FRONT, 40, 0.5, 0, p -> {
            p.getAbilities().flying = false;
            p.onUpdateAbilities();
        });
    }

    /** Le titan solaire : quatre-vingt-seize ticks, le temps de se changer puis d'attaquer. */
    private static void solar(String name, CameraType camera, float turn, double z, float pitch, Move attack, double... prey) {
        beast(Fruit.SOLAR, Move.SOLARFORM, name, 98, camera, turn, z, pitch, attack == null ? null : p -> Moves.use(p, attack), prey);
    }

    private static void solarScenes() {
        beast(Fruit.SOLAR, Move.SOLARFORM, "O0_solar_colonne_cote", 18, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        beast(Fruit.SOLAR, Move.SOLARFORM, "O1_solar_jaillit_cote", 37, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        solar("O2_solar_paume_cote", CameraType.FIRST_PERSON, 0, 0.5, 10, Move.SOLARPALM, -5.5, 6.5);
        solar("O3_solar_onde_cote", CameraType.FIRST_PERSON, 0, 0.5, 0, Move.SOLARWAVE, 5.5, 5.5);
        solar("O4_solar_frappe_cote", CameraType.FIRST_PERSON, 0, 0.5, 32, Move.SOLARPUNCH, 0.5, 8.5);
        solar("O5_solar_garde_cote", CameraType.FIRST_PERSON, 0, 0.5, 0, Move.SOLARGUARD, 0.5, 7.5);
        solar("O6_solar_debout_cote", CameraType.FIRST_PERSON, 0, 0.5, 0, null, 3.5, 3.5);
        solar("O7_solar_yeux_paume", CameraType.FIRST_PERSON, 0, 0.5, 22, Move.SOLARPALM, 0.5, 11.5);
        solar("O8_solar_yeux_poing", CameraType.FIRST_PERSON, 0, 0.5, 38, Move.SOLARPUNCH, 0.5, 8.5);
        solar("O9_solar_yeux_garde", CameraType.FIRST_PERSON, 0, 0.5, 14, Move.SOLARGUARD, 0.5, 9.5);
        beast(Fruit.SOLAR, Move.SOLARFORM, "Z41_solar_frappe", 88, CameraType.THIRD_PERSON_FRONT, 38, 0.5, 4, null);
        beast(Fruit.SOLAR, Move.SOLARFORM, "Z40_solar_avance_court", 110, CameraType.THIRD_PERSON_BACK, 0, -17.5, 6, null);
    }

    /** Le predateur jurassique : la transformation, puis chaque attaque vue de cote et par ses propres yeux. */
    private static void juraScenes() {
        beast(Fruit.JURA, Move.JURAFORM, "j0_tourbillon_cote", 15, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        beast(Fruit.JURA, Move.JURAFORM, "j1_hybride_cote", 31, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        beast(Fruit.JURA, Move.JURAFORM, "j2_rugit_cote", 55, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        beast(Fruit.JURA, Move.JURAFORM, "j3_morsure_cote", 90, CameraType.FIRST_PERSON, 0, 0.5, 14, p -> Moves.use(p, Move.JURABITE), 0.5, 3.8);
        beast(Fruit.JURA, Move.JURAFORM, "j4_queue_cote", 90, CameraType.FIRST_PERSON, 0, 0.5, 0, p -> Moves.use(p, Move.JURATAIL), -3.5, 1.5);
        beast(Fruit.JURA, Move.JURAFORM, "j5_charge_cote", 90, CameraType.FIRST_PERSON, 0, -13.5, 0, p -> Moves.use(p, Move.JURACHARGE), 0.5, 4.5);
        beast(Fruit.JURA, Move.JURAFORM, "j6_profil_cote", 90, CameraType.FIRST_PERSON, 0, 0.5, 0, null);
        beast(Fruit.JURA, Move.JURAFORM, "j7_yeux_morsure", 90, CameraType.FIRST_PERSON, 0, 0.5, 24, p -> Moves.use(p, Move.JURABITE), 0.5, 4.2);
        beast(Fruit.JURA, Move.JURAFORM, "j8_yeux_queue", 90, CameraType.FIRST_PERSON, 0, 0.5, 24, p -> Moves.use(p, Move.JURATAIL), 0.5, 4.5);
        beast(Fruit.JURA, Move.JURAFORM, "j9_yeux_charge", 90, CameraType.FIRST_PERSON, 0, -13.5, 6, p -> Moves.use(p, Move.JURACHARGE), 0.5, 7.5);
        beast(Fruit.JURA, Move.JURAFORM, "Z50_jura_face", 90, CameraType.THIRD_PERSON_FRONT, 30, 0.5, 2, null);
        beast(Fruit.JURA, Move.JURAFORM, "Z51_jura_avance_court", 110, CameraType.THIRD_PERSON_BACK, 0, -17.5, 8, null);
    }

    /** Une grande attaque de dinosaure, sur de l'herbe : lancee "before" ticks avant la photo ; "spot" : la camera de cote (x, y, z, inclinaison, angle), ou rien. */
    private static void dino(String name, Move move, int before, float pitch, double[] spot, double... prey) {
        boolean jura = move.fruit == Fruit.JURA;
        String key = name.substring(0, 2);
        WHEN.put(key, before);
        if (spot != null) PATES.put(key, spot);
        beast(move.fruit, jura ? Move.JURAFORM : Move.PTEROFORM, name, before + (jura ? 72 : 52), CameraType.FIRST_PERSON, 0, 0.5, pitch, p -> Moves.use(p, move), prey);
        Scene s = SCENES.remove(SCENES.size() - 1);
        SCENES.add(new Scene(s.name, s.ticks, s.camera, s.turn, p -> {
            s.setup.accept(p);
            for (int x = -18; x <= 18; x++) for (int z = -10; z <= 25; z++) p.serverLevel().setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.GRASS_BLOCK.defaultBlockState());
        }));
    }

    private static double[] at(double... spot) { return spot; }

    /** Le fruit de la glace a main nue : deux vrais clics, seize et cinq ticks avant la photo. */
    private static void iceHand(String name, CameraType camera, float turn, double[] spot) {
        if (spot != null) PATES.put(name.substring(0, 2), spot);
        SCENES.add(new Scene(name, 40, camera, turn, p -> {
            clearSky(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.HIE);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 6);
            mob(p, 0.5, 3);
            for (int x = -18; x <= 18; x++) for (int z = -10; z <= 25; z++) p.serverLevel().setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.GRASS_BLOCK.defaultBlockState());
        }));
    }

    private static void dinoScenes() {
        iceHand("M1_lame_glace_cote", CameraType.FIRST_PERSON, 0, at(3.6, 200.2, 1.6, 6, 90));
        iceHand("M2_lame_glace_yeux", CameraType.FIRST_PERSON, 0, null);
        iceHand("M3_lame_glace_face", CameraType.THIRD_PERSON_FRONT, 34, null);
        iceHand("M4_lame_glace_repos_yeux", CameraType.FIRST_PERSON, 0, null);
        dino("R1_rugit_cote", Move.JURAROAR, 21, 0, at(14, 201.6, 8, 6, 92), 0.5, 7.5, 2.5, 10.5);
        dino("R2_griffes_cote", Move.JURACLAW, 18, 0, at(12, 201.6, 7.5, 6, 90), 0.5, 9.5, 1.5, 13.5);
        dino("R3_seisme_cote", Move.JURAQUAKE, 34, 0, at(13, 206, 1, 22, 62), 3.5, 9.5, -3.5, 8.5);
        dino("R4_cage_cote", Move.JURACAGE, 40, 0, at(11, 202.6, 6, 10, 70), 0.5, 10.5, 5.5, 6.5);
        dino("R5_meute_cote", Move.JURAPACK, 40, 0, at(9.5, 203, 3, 14, 62), 3.5, 11.5, -3.5, 12.5);
        dino("R6_meteore_cote", Move.JURAMETEOR, 32, 0, at(31, 203, 10, -10, 88), 0.5, 15.5, 3.5, 13.5);
        dino("R7_impact_cote", Move.JURAMETEOR, 46, 0, at(21, 207, 6, 14, 70), 0.5, 15.5, 3.5, 13.5);
        dino("R8_rugit_yeux", Move.JURAROAR, 20, 6, null, 0.5, 9.5);
        dino("R9_griffes_yeux", Move.JURACLAW, 14, 6, null, 0.5, 11.5);
        dino("RA_seisme_yeux", Move.JURAQUAKE, 34, 24, null, 0.5, 13.5);
        dino("U1_lames_cote", Move.PTEROBLADES, 16, 0, at(12, 202, 9, 6, 90), 0.5, 10.5, 1.5, 14.5);
        dino("U2_serres_cote", Move.PTEROGRAB, 25, 12, at(11, 209, 9, 0, 90), 0.5, 7.5, 2.5, 9.5);
        dino("U3_braises_cote", Move.PTEROEMBERS, 36, 0, at(16, 204, 2, 0, 88), 3.5, 3.5, -2.5, 4.5);
        dino("U4_tornade_cote", Move.PTEROTWISTER, 40, 0, at(19, 203, 9, -2, 86), 0.5, 11.5, 2.5, 13.5);
        dino("U5_nuee_cote", Move.PTEROFLOCK, 17, 0, at(12, 203.6, 7, 8, 80), 3.5, 14.5, -3.5, 15.5, 0.5, 17.5);
        dino("U6_volcan_cote", Move.PTEROVOLCANO, 56, 0, at(23, 206, 7, 2, 76), 0.5, 13.5, 6.5, 8.5);
        dino("U7_lames_yeux", Move.PTEROBLADES, 15, 0, null, 0.5, 11.5);
        dino("U8_volcan_yeux", Move.PTEROVOLCANO, 50, -4, null, 0.5, 15.5);
    }

    /** Les attaques de Katakuri, de Mr. 3 et de Monet en modeles 3D. */
    private static void pateScenes() {
        technique("m1b_tsuki_yeux", Fruit.MOCHI, 6, CameraType.FIRST_PERSON, Move.TSUKI);
        technique("m3b_kaku_yeux", Fruit.MOCHI, 12, CameraType.FIRST_PERSON, Move.KAKU, 0.5, 9.5);
        technique("m6b_donuts_yeux", Fruit.MOCHI, 24, CameraType.FIRST_PERSON, Move.DONUTS, 0.5, 14.5);
        technique("m7b_zangiri_yeux", Fruit.MOCHI, 9, CameraType.FIRST_PERSON, Move.ZANGIRI);
        technique("m8b_corps_yeux", Fruit.MOCHI, 34, CameraType.FIRST_PERSON, Move.BODY);
        technique("w1b_harpon_yeux", Fruit.DORU, 5, CameraType.FIRST_PERSON, Move.WAXSHOT);
        technique("w4b_doubles_yeux", Fruit.DORU, 34, CameraType.FIRST_PERSON, Move.WAXTWINS, 0.5, 9.5);
        technique("w6b_gateau_yeux", Fruit.DORU, 100, CameraType.FIRST_PERSON, Move.WAXCAKE, 0.5, 8.5);
        yuki("n2b_seisme_yeux", 11, CameraType.FIRST_PERSON, 0, 22, p -> Moves.use(p, Move.SNOWQUAKE));
        yuki("n3b_terre_yeux", 16, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.SNOWFIELD));
        yuki("n5b_equipement", 30, CameraType.THIRD_PERSON_FRONT, 0, 7, p -> net.lecailloue.onepiece.YukiEntity.startGear(p, 7));
        yuki("n7b_mini_yeux", 44, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.BLIZZARD));
        yuki("n8b_grand_yeux", 60, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.WHITEOUT));
        technique("m1_tsuki_cote", Fruit.MOCHI, 8, CameraType.FIRST_PERSON, Move.TSUKI);
        technique("m2_yaki_cote", Fruit.MOCHI, 9, CameraType.FIRST_PERSON, Move.YAKI);
        technique("m3_kaku_cote", Fruit.MOCHI, 14, CameraType.FIRST_PERSON, Move.KAKU);
        technique("m4_yanagi_cote", Fruit.MOCHI, 16, CameraType.FIRST_PERSON, Move.YANAGI, 0.5, 8.5);
        technique("m5_nagare_cote", Fruit.MOCHI, 14, CameraType.FIRST_PERSON, Move.NAGARE);
        technique("m6_donuts_cote", Fruit.MOCHI, 24, CameraType.FIRST_PERSON, Move.DONUTS, 0.5, 14.5);
        technique("m7_zangiri_cote", Fruit.MOCHI, 9, CameraType.FIRST_PERSON, Move.ZANGIRI);
        technique("m8_corps", Fruit.MOCHI, 34, CameraType.THIRD_PERSON_FRONT, Move.BODY);
        technique("m9_yaki_yeux", Fruit.MOCHI, 7, CameraType.FIRST_PERSON, Move.YAKI);
        technique("w1_harpon_cote", Fruit.DORU, 7, CameraType.FIRST_PERSON, Move.WAXSHOT);
        technique("w2_entrave_cote", Fruit.DORU, 34, CameraType.FIRST_PERSON, Move.WAXLOCK, 0.5, 4.5);
        technique("w3_mur_cote", Fruit.DORU, 34, CameraType.FIRST_PERSON, Move.WAXWALL);
        technique("w4_doubles_cote", Fruit.DORU, 34, CameraType.FIRST_PERSON, Move.WAXTWINS);
        technique("w5_armure", Fruit.DORU, 34, CameraType.THIRD_PERSON_FRONT, Move.WAXARMOR);
        technique("w6_gateau_cote", Fruit.DORU, 92, CameraType.FIRST_PERSON, Move.WAXCAKE, 0.5, 8.5);
        technique("w7_gant_yeux", Fruit.DORU, 34, CameraType.FIRST_PERSON, Move.WAXARMOR);
        yuki("n1_boules_cote", 14, CameraType.FIRST_PERSON, 0, 14, p -> Moves.use(p, Move.SNOWBALLS));
        yuki("n2_seisme_cote", 14, CameraType.FIRST_PERSON, 0, 22, p -> Moves.use(p, Move.SNOWQUAKE));
        yuki("n3_terre_cote", 16, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.SNOWFIELD));
        yuki("n4_soldats_cote", 44, CameraType.FIRST_PERSON, 0, 14, p -> {
            net.lecailloue.onepiece.SnowSoldier.summon(p, true);
            Powers.session(p).snowmen.get(0).give(7);
        });
        yuki("n5_equipement", 30, CameraType.THIRD_PERSON_FRONT, 0, 7, p -> net.lecailloue.onepiece.YukiEntity.startGear(p, 7));
        yuki("n6_epee_yeux", 30, CameraType.FIRST_PERSON, 0, 7, p -> net.lecailloue.onepiece.YukiEntity.startGear(p, 7));
        yuki("n7_mini_blizzard_cote", 44, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.BLIZZARD));
        yuki("n8_grand_blizzard_cote", 60, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.WHITEOUT));
        yuki("n9_fonte_cote", 7, CameraType.FIRST_PERSON, 0, 7, p -> Moves.use(p, Move.SNOWSTEP));
    }

    /** Brook : l'ame errante, son lien, les feux follets, le coup glace, la berceuse et le titan spectral. */
    private static void brookScenes() {
        soul("y0_ame_face_cote", 40, 0.5, 200, 3, 0);
        soul("y1_ame_lien_cote", 40, 0.5, 201.2, 6.5, -60);
        soul("y2_ame_part_cote", 9, 0.5, 200.6, 3.4, -40);
        technique("y3_hitodama_cote", Fruit.YOMI, 9, CameraType.FIRST_PERSON, Move.HITODAMA, 0.5, 14.5, 3.5, 13.5);
        technique("y4_coup_glace_cote", Fruit.YOMI, 19, CameraType.FIRST_PERSON, Move.SLASH, 0.5, 5.5);
        technique("y5_berceuse", Fruit.YOMI, 38, CameraType.THIRD_PERSON_BACK, Move.LULLABY, 0.5, 6.5, 3.5, 7.5);
        technique("y6_titan_crie_yeux", Fruit.YOMI, 24, CameraType.FIRST_PERSON, Move.PARADE, -3.5, 7.5);
        technique("y7_titan_griffe_yeux", Fruit.YOMI, 57, CameraType.FIRST_PERSON, Move.PARADE, 0.5, 4.5);
        technique("y8_titan_deferlante_cote", Fruit.YOMI, 95, CameraType.FIRST_PERSON, Move.PARADE);
        technique("y9_titan_cote", Fruit.YOMI, 36, CameraType.FIRST_PERSON, Move.PARADE);
    }

    /** L'ame sort du corps laisse en (0.5, 200, 0.5) et se place ici, tournee par la. */
    private static void soul(String name, int ticks, double x, double y, double z, float turn) {
        scene(name, ticks, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            Powers.endSoul(p);
            Powers.setFruit(p, Fruit.YOMI);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.SOUL);
                p.teleportTo(p.serverLevel(), x, y, z, turn, 0);
            }));
        });
    }

    /** Mr. 1, Barbe Blanche, Doflamingo et Big Mom en modeles 3D. */
    private static void captainScenes() {
        technique("a1_griffes_cote", Fruit.SUPA, 7, CameraType.FIRST_PERSON, Move.SPAR_CLAW, 0.5, 2.5);
        technique("a2_grand_x_cote", Fruit.SUPA, 7, CameraType.FIRST_PERSON, Move.ATOMIC_SPAR);
        technique("a3_forets_cote", Fruit.SUPA, 12, CameraType.FIRST_PERSON, Move.SPIRAL_HOLLOW);
        technique("a4_patins_cote", Fruit.SUPA, 7, CameraType.FIRST_PERSON, Move.ATOMIC_SPURT);
        technique("a5_fleur_cote", Fruit.SUPA, 12, CameraType.FIRST_PERSON, Move.DAISY);
        technique("a6_corps_acier", Fruit.SUPA, 30, CameraType.THIRD_PERSON_FRONT, Move.SPIDER);
        technique("a7_forets_yeux", Fruit.SUPA, 12, CameraType.FIRST_PERSON, Move.SPIRAL_HOLLOW);
        technique("g1_kaishin_cote", Fruit.GURA, 10, CameraType.FIRST_PERSON, Move.KAISHIN);
        technique("gA_kaishin_yeux", Fruit.GURA, 7, CameraType.FIRST_PERSON, Move.KAISHIN);
        technique("g2_crevasses_cote", Fruit.GURA, 13, CameraType.FIRST_PERSON, Move.FISSURE);
        technique("g3_tremblement_cote", Fruit.GURA, 26, CameraType.FIRST_PERSON, Move.QUAKE);
        technique("g4_tsunami_cote", Fruit.GURA, 42, CameraType.FIRST_PERSON, Move.TILT);
        technique("g5_bulle_cote", Fruit.GURA, 7, CameraType.FIRST_PERSON, Move.BUBBLE);
        technique("g6_bulle_eclate_cote", Fruit.GURA, 14, CameraType.FIRST_PERSON, Move.BUBBLE, 0.5, 12.5);
        technique("i1_balles_cote", Fruit.ITO, 8, CameraType.FIRST_PERSON, Move.TAMAITO);
        technique("i2_cinq_fils_cote", Fruit.ITO, 8, CameraType.FIRST_PERSON, Move.GOSHIKI);
        technique("iA_cinq_fils_yeux", Fruit.ITO, 5, CameraType.FIRST_PERSON, Move.GOSHIKI, 0.5, 5.5);
        technique("i3_lance_cote", Fruit.ITO, 6, CameraType.FIRST_PERSON, Move.OVERHEAT);
        technique("i7_lance_eclate_cote", Fruit.ITO, 8, CameraType.FIRST_PERSON, Move.OVERHEAT, 0.5, 10.5);
        technique("i4_marionnette_cote", Fruit.ITO, 30, CameraType.FIRST_PERSON, Move.PARASITE, 0.5, 5.5, 2.5, 7.5);
        technique("i5_cage_cote", Fruit.ITO, 60, CameraType.FIRST_PERSON, Move.BIRDCAGE);
        technique("i6_recoudre", Fruit.ITO, 34, CameraType.THIRD_PERSON_FRONT, Move.SEW);
        homie("h1_feu_face", 35, CameraType.THIRD_PERSON_FRONT, Blocks.MAGMA_BLOCK, Move.PROMETHEUS, 0);
        homie("h2_orage_face", 35, CameraType.THIRD_PERSON_FRONT, Blocks.LIGHT_GRAY_CONCRETE, Move.ZEUS, 0);
        homie("h3_sabres_face", 35, CameraType.THIRD_PERSON_FRONT, Blocks.IRON_BLOCK, Move.NAPOLEON, 0);
        homie("h4_gardien_face", 35, CameraType.THIRD_PERSON_FRONT, Blocks.SMOOTH_QUARTZ, Move.GUARDIAN, 0);
        homie("h5_boule_de_feu", 36, CameraType.THIRD_PERSON_BACK, Blocks.MAGMA_BLOCK, Move.PROMETHEUS, 9.5);
        homie("h6_foudre", 14, CameraType.THIRD_PERSON_BACK, Blocks.LIGHT_GRAY_CONCRETE, Move.ZEUS, 9.5);
        homie("h7_sabre_tranche", 14, CameraType.THIRD_PERSON_BACK, Blocks.IRON_BLOCK, Move.NAPOLEON, 6.5);
    }

    /** Barbe Noire, Ace, Aokiji, Akainu et Kizaru en modeles 3D. */
    private static void elementScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT;
        technique("b1_kurouzu_cote", Fruit.YAMI, 8, eyes, Move.KUROUZU, 0.5, 14.5);
        technique("b2_trou_noir_cote", Fruit.YAMI, 40, eyes, Move.BLACK_HOLE, 0.5, 5.5, 3.5, 4.5);
        technique("b3_liberation_cote", Fruit.YAMI, 9, eyes, Move.LIBERATION, 2.5, 4.5, -2.5, 4.5);
        technique("b4_absorbe", Fruit.YAMI, 20, front, Move.ABSORB);
        technique("b5_poing_cote", Fruit.YAMI, 7, eyes, Move.DARK_FIST, 0.5, 2.5);
        technique("b6_absorbe_yeux", Fruit.YAMI, 20, eyes, Move.ABSORB);
        technique("b7_poing_yeux", Fruit.YAMI, 6, eyes, Move.DARK_FIST, 0.5, 2.5);
        technique("b8_trou_noir_yeux", Fruit.YAMI, 40, eyes, Move.BLACK_HOLE, 0.5, 5.5, 3.5, 4.5);
        technique("b9_kurouzu_yeux", Fruit.YAMI, 6, eyes, Move.KUROUZU, 0.5, 14.5);
        technique("c1_higan_cote", Fruit.MERA, 13, eyes, Move.HIGAN, 0.5, 16.5);
        technique("c2_hiken_cote", Fruit.MERA, 9, eyes, Move.HIKEN);
        technique("c4_lucioles_cote", Fruit.MERA, 24, eyes, Move.HOTARUBI, 0.5, 9.5);
        technique("c5_lucioles_eclatent_cote", Fruit.MERA, 38, eyes, Move.HOTARUBI, 0.5, 9.5);
        technique("c6_pilier_cote", Fruit.MERA, 16, eyes, Move.HIBASHIRA);
        technique("c7_pilier_yeux", Fruit.MERA, 16, eyes, Move.HIBASHIRA);
        technique("c8_entei_cote", Fruit.MERA, 28, eyes, Move.ENTEI, 0.5, 24.5);
        technique("c9_entei_lance_cote", Fruit.MERA, 40, eyes, Move.ENTEI, 0.5, 24.5);
        technique("cA_entei_eclate_cote", Fruit.MERA, 53, eyes, Move.ENTEI, 0.5, 14.5);
        technique("d1_partisan_cote", Fruit.HIE, 7, eyes, Move.PARTISAN);
        technique("d2_faisan_cote", Fruit.HIE, 10, eyes, Move.PHEASANT);
        technique("d3_ice_time_cote", Fruit.HIE, 16, eyes, Move.ICE_TIME, 0.5, 7.5);
        technique("d4_ice_age_cote", Fruit.HIE, 30, eyes, Move.ICE_AGE, 0.5, 8.5, -5.5, 6.5);
        technique("d5_ice_age_yeux", Fruit.HIE, 30, eyes, Move.ICE_AGE, 0.5, 8.5, -5.5, 6.5);
        technique("d6_ice_age_onde_cote", Fruit.HIE, 10, eyes, Move.ICE_AGE, 0.5, 8.5, -5.5, 6.5);
        technique("e1_daifunka_cote", Fruit.MAGU, 10, eyes, Move.DAIFUNKA);
        technique("e2_meigo_cote", Fruit.MAGU, 8, eyes, Move.MEIGO, 0.5, 3);
        technique("e3_inugami_cote", Fruit.MAGU, 8, eyes, Move.INUGAMI);
        technique("e4_ryusei_cote", Fruit.MAGU, 27, eyes, Move.RYUSEI, 0.5, 14.5);
        technique("e5_meigo_yeux", Fruit.MAGU, 6, eyes, Move.MEIGO, 0.5, 3);
        technique("e6_daifunka_eclate_cote", Fruit.MAGU, 14, eyes, Move.DAIFUNKA, 0.5, 9.5);
        technique("e7_flaques_cote", Fruit.MAGU, 74, eyes, Move.RYUSEI, 0.5, 14.5);
        technique("f1_laser_cote", Fruit.PIKA, 7, eyes, Move.LASER, 0.5, 14.5);
        technique("f2_yasakani_cote", Fruit.PIKA, 14, eyes, Move.YASAKANI, 0.5, 14.5);
        technique("f3_yasakani_tir_cote", Fruit.PIKA, 24, eyes, Move.YASAKANI, 0.5, 14.5);
        technique("f4_yata_cote", Fruit.PIKA, 7, eyes, Move.YATA);
        technique("f5_coup_de_pied_cote", Fruit.PIKA, 7, eyes, Move.LIGHT_KICK, 0.5, 10.5);
        technique("f6_epee_cote", Fruit.PIKA, 20, eyes, Move.MURAKUMO);
        technique("f7_epee_yeux", Fruit.PIKA, 20, eyes, Move.MURAKUMO);
        technique("f8_laser_yeux", Fruit.PIKA, 5, eyes, Move.LASER, 0.5, 14.5);
        technique("fA_coup_de_pied_yeux", Fruit.PIKA, 5, eyes, Move.LIGHT_KICK, 0.5, 10.5);
        technique("f9_yata_yeux", Fruit.PIKA, 5, eyes, Move.YATA);
    }

    /** Une scene des six fruits de decembre : de nuit et l'epee en main pour la Lune ; "after" lance la technique. */
    private static void six(String name, Fruit fruit, int ticks, CameraType view, float pitch, Consumer<ServerPlayer> after, double... prey) {
        SCENES.add(new Scene(name, ticks, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, fruit);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.server.overworld().setDayTime(fruit == Fruit.LUNE && !name.startsWith("l1") ? 15000 : 6000);
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, fruit == Fruit.LUNE ? new net.minecraft.world.item.ItemStack(OnePieceMod.MOON_SWORD.get()) : net.minecraft.world.item.ItemStack.EMPTY);
            Powers.session(p).moonCharge = 7;
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Powers.sync(p);
                after.accept(p);
            }));
        }));
    }

    /** Sur un vrai terrain, dans la foret la plus proche du depart : ce qu'une technique en laisse. */
    private static void natural(ServerPlayer p, int behind, int above, float pitch, boolean day) {
        ServerLevel level = p.server.overworld();
        var found = level.findClosestBiome3d(biome -> biome.is(net.minecraft.tags.BiomeTags.IS_FOREST), level.getSharedSpawnPos(), 3000, 32, 64);
        BlockPos at = (found == null ? level.getSharedSpawnPos() : found.getFirst()).offset(0, 0, behind);
        level.getChunk(at.getX() >> 4, at.getZ() >> 4);
        Powers.setFruit(p, Fruit.LUNE);
        net.lecailloue.onepiece.Skills.unlockAll(p);
        java.util.Arrays.fill(Powers.session(p).readyAt, 0);
        level.setDayTime(day ? 6000 : 15000);
        p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, day ? net.minecraft.world.item.ItemStack.EMPTY : new net.minecraft.world.item.ItemStack(OnePieceMod.MOON_SWORD.get()));
        p.getAbilities().flying = day;
        p.onUpdateAbilities();
        p.teleportTo(level, at.getX() + 0.5, level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ()) + above, at.getZ() + 0.5, 0, pitch);
        p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Powers.sync(p)));
    }

    private static Consumer<ServerPlayer> cast(Move... moves) {
        return p -> {
            for (Move move : moves) Moves.use(p, move);
        };
    }

    /** Perona, la glisse, la Lune, Law, la terre et la foret. */
    private static void sixScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT, back = CameraType.THIRD_PERSON_BACK;
        six("p1_fantome_cote", Fruit.HORO, 10, eyes, 4, cast(Move.HOROSHOT), 0.5, 9.5);
        six("p2_deprime_cote", Fruit.HORO, 28, eyes, 4, p -> {
            for (var weak : p.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, p.getBoundingBox().inflate(12))) weak.setHealth(4);
            Moves.use(p, Move.HOROSHOT);
        }, 0.5, 4.5);
        six("p3_trio_cote", Fruit.HORO, 16, eyes, 4, cast(Move.HOROTRIO));
        six("p4_gros_cote", Fruit.HORO, 12, eyes, 4, cast(Move.HOROBIG), 0.5, 10.5);
        six("p5_forme_geante", Fruit.HORO, 24, front, 4, cast(Move.HOROGIANT));
        six("p6_mode_fantome", Fruit.HORO, 24, front, 4, cast(Move.HOROGHOST));
        six("p7_assomme_cote", Fruit.HORO, 18, eyes, 4, cast(Move.HOROTRIO), 0.5, 2.8);
        six("s1_glissade", Fruit.SUBE, 8, front, 4, cast(Move.SLIPDASH));
        six("s2_toupie_cote", Fruit.SUBE, 10, eyes, 4, cast(Move.SLIPSPIN));
        six("s3_mains_cote", Fruit.SUBE, 8, eyes, 4, cast(Move.SLIPHANDS), 0.5, 3.5);
        six("s4_sol_cote", Fruit.SUBE, 40, eyes, 4, cast(Move.SLIPFLOOR), 0.5, 8.5);
        six("s5_peau", Fruit.SUBE, 24, front, 4, cast(Move.SLIPSKIN));
        six("s7_peau_yeux", Fruit.SUBE, 24, eyes, 4, cast(Move.SLIPSKIN));
        six("s6_palet_cote", Fruit.SUBE, 8, eyes, 4, cast(Move.SLIPPUCK), 0.5, 3.5);
        six("l1_dechirure", Fruit.LUNE, 45, eyes, -55, cast(Move.MOONRIFT));
        six("l2_croissant_cote", Fruit.LUNE, 7, eyes, 0, cast(Move.MOONSLASH));
        six("l3_grande_lame_cote", Fruit.LUNE, 16, eyes, 5, cast(Move.MOONGROW));
        six("l4_grande_lame_yeux", Fruit.LUNE, 16, eyes, 5, cast(Move.MOONGROW));
        six("l5_percee_cote", Fruit.LUNE, 7, eyes, 0, cast(Move.MOONPIERCE), 0.5, 10.5);
        six("l6_lames_cote", Fruit.LUNE, 9, eyes, 5, cast(Move.MOONBLADES));
        six("l7_dash_cote", Fruit.LUNE, 12, eyes, 0, cast(Move.MOONDASH));
        six("l8_lune_tombe", Fruit.LUNE, 46, eyes, 4, p -> { });
        LATER.put("l8_lune_tombe", cast(Move.MOONFALL));
        six("l9_impact", Fruit.LUNE, 62, back, 50, p -> {
            Moves.use(p, Move.MOONFALL);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2, () -> p.setXRot(55)));
        });
        SCENES.add(new Scene("lC_cratere_foret", 180, eyes, 0, p -> natural(p, 0, 0, 14, false)));
        LATER.put("lC_cratere_foret", cast(Move.MOONFALL));
        SCENES.add(new Scene("lD_cratere_bord", 90, eyes, 0, p -> natural(p, -36, 9, 22, true)));
        six("lA_lune_rouge", Fruit.LUNE, 110, eyes, -8, cast(Move.BLOODMOON), 6.5, 12.5);
        six("lB_sceau_rouge", Fruit.LUNE, 100, back, 45, cast(Move.BLOODMOON), 6.5, 12.5);
        six("o1_room_cote", Fruit.OPE, 40, eyes, 5, cast(Move.ROOM));
        six("o2_room_yeux", Fruit.OPE, 40, eyes, 0, cast(Move.ROOM));
        six("o3_takt_cote", Fruit.OPE, 18, eyes, 5, cast(Move.ROOM, Move.TAKT), 2.5, 6.5, -2.5, 7.5);
        six("o4_takt_ecrase_cote", Fruit.OPE, 33, eyes, 5, cast(Move.ROOM, Move.TAKT), 2.5, 6.5, -2.5, 7.5);
        six("o5_amputate_cote", Fruit.OPE, 9, eyes, 5, cast(Move.ROOM, Move.AMPUTATE), 2.5, 8.5);
        six("o6_coeur", Fruit.OPE, 24, front, 5, cast(Move.ROOM, Move.MES), 0.5, 5.5);
        six("o7_coeur_yeux", Fruit.OPE, 40, eyes, 5, cast(Move.ROOM, Move.MES), 0.5, 5.5);
        six("o8_gamma_cote", Fruit.OPE, 7, eyes, 5, cast(Move.ROOM, Move.GAMMA_KNIFE), 0.5, 3.5);
        six("o9_gamma_yeux", Fruit.OPE, 5, eyes, 5, cast(Move.ROOM, Move.GAMMA_KNIFE), 0.5, 3.5);
        six("oA_shambles_cote", Fruit.OPE, 7, eyes, 5, cast(Move.ROOM, Move.SHAMBLES), 0.5, 8.5);
        six("t1_rocher_cote", Fruit.TSUCHI, 45, eyes, 4, cast(Move.EARTHROCK));
        six("t2_rocher_vole_cote", Fruit.TSUCHI, 44, eyes, 0, cast(Move.EARTHROCK));
        LATER.put("t2_rocher_vole_cote", cast(Move.EARTHROCK));
        six("t3_vague_cote", Fruit.TSUCHI, 14, eyes, 4, cast(Move.EARTHWAVE));
        six("t4_couvercle_cote", Fruit.TSUCHI, 10, eyes, 4, cast(Move.EARTHCRUSH), 0.5, 6.5);
        six("t5_ecrase_cote", Fruit.TSUCHI, 18, eyes, 4, cast(Move.EARTHCRUSH), 0.5, 6.5);
        six("t6_clap_cote", Fruit.TSUCHI, 14, eyes, 4, cast(Move.EARTHCLAP), 0.5, 7.5);
        six("t7_clap_ferme_cote", Fruit.TSUCHI, 24, eyes, 4, cast(Move.EARTHCLAP), 0.5, 7.5);
        six("t8_max_cote", Fruit.TSUCHI, 16, eyes, 4, cast(Move.EARTHMAX), 0.5, 8.5);
        six("t9_max_fin_cote", Fruit.TSUCHI, 34, eyes, 4, cast(Move.EARTHMAX), 0.5, 8.5);
        six("tA_arene_cote", Fruit.TSUCHI, 40, eyes, 4, cast(Move.EARTHARENA));
        six("tB_arene_yeux", Fruit.TSUCHI, 60, eyes, -6, cast(Move.EARTHARENA));
        six("tC_cubes_cote", Fruit.TSUCHI, 24, eyes, 4, cast(Move.EARTHLAND), 0.5, 14.5);
        six("tD_cubes_lances_cote", Fruit.TSUCHI, 40, eyes, 4, cast(Move.EARTHLAND), 0.5, 20.5);
        six("u1_racines_cote", Fruit.MORI, 16, eyes, 4, cast(Move.FORESTROOTS), 0.5, 7.5);
        six("u2_racines_yeux", Fruit.MORI, 16, eyes, 4, cast(Move.FORESTROOTS), 0.5, 7.5);
        six("u3_cage_cote", Fruit.MORI, 24, eyes, 4, cast(Move.FORESTBIND), 0.5, 6.5);
        six("u4_geant", Fruit.MORI, 30, front, 4, cast(Move.FORESTTREE));
        six("u5_chenes_cote", Fruit.MORI, 24, eyes, 4, cast(Move.FORESTOAKS), 0.5, 14.5);
        six("u6_chene_vole_cote", Fruit.MORI, 41, eyes, 4, cast(Move.FORESTOAKS), 0.5, 22.5);
        six("u7_chene_frappe_cote", Fruit.MORI, 42, eyes, 4, cast(Move.FORESTOAKS), 0.5, 12.5);
        six("u8_sceau_ciel_cote", Fruit.MORI, 22, eyes, 4, cast(Move.FORESTSKY), 0.5, 9.5);
        six("u9_chute_cote", Fruit.MORI, 32, eyes, 4, cast(Move.FORESTSKY), 0.5, 9.5);
        six("uA_ciel_frappe_cote", Fruit.MORI, 39, eyes, 4, cast(Move.FORESTSKY), 0.5, 9.5);
        six("uB_liane_cote", Fruit.MORI, 7, eyes, 4, cast(Move.FORESTVINE), 0.5, 13.5);
        six("uC_feuilles_cote", Fruit.MORI, 22, eyes, 4, cast(Move.FORESTLEAVES));
        six("uD_graine_cote", Fruit.MORI, 45, eyes, 4, cast(Move.FORESTSEED), 0.5, 6.5);
        six("uE_bosquet_cote", Fruit.MORI, 40, eyes, 4, cast(Move.FORESTGROVE));
        six("uF_geant_yeux", Fruit.MORI, 30, eyes, 4, cast(Move.FORESTTREE));
    }

    /** La troisieme forme du caoutchouc, prise d'avance pour ne pas voir l'eclat de la transformation. */
    private static void gear(String name, int ticks, CameraType view, float pitch, Consumer<ServerPlayer> after, double... prey) {
        SCENES.add(new Scene(name, ticks, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.GOMU);
            net.lecailloue.onepiece.GumForm.cleanup(p);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            net.lecailloue.onepiece.GumForm.setUsed(p, net.lecailloue.onepiece.GumForm.ALL_USED);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.server.overworld().setDayTime(6000);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            Powers.session(p).gear = 2;
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                after.accept(p);
                Powers.sync(p);
            }));
        }));
    }

    /** Une attaque du phoenix : quand elle part, en ticks avant la photo. */
    private record Cast(Move move, int before) {}

    private static final java.util.Map<String, Cast> CASTS = new java.util.HashMap<>();

    private static void bird(String name, CameraType view, float pitch, double y, double z, Move move, int before, double... prey) {
        if (move != null) CASTS.put(name, new Cast(move, before));
        SCENES.add(new Scene(name, before + 24, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.PHOENIX);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.server.overworld().setDayTime(name.contains("nuit") ? 18000 : 6000);
            p.teleportTo(p.serverLevel(), 0.5, y, z, 0, pitch);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.PHOENIXFORM);
                if (y > 200) {
                    p.getAbilities().flying = true;
                    p.onUpdateAbilities();
                }
                Powers.sync(p);
            }));
        }));
    }

    private static void birdScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT;
        bird("q1_plumes_cote", eyes, 8, 200, 0.5, Move.PHOENIXFEATHERS, 16, 0.5, 9.5);
        bird("q2_plumes_vol_face", front, 5, 206, 0.5, Move.PHOENIXFEATHERS, 14);
        bird("q3_pique_cote", eyes, 38, 207, -6, Move.PHOENIXDIVE, 11);
        bird("q4_pique_impact_cote", eyes, 42, 206, -6, Move.PHOENIXDIVE, 30, 2.5, 5.5);
        bird("q5_chaines_cote", eyes, 8, 200, 0.5, Move.PHOENIXCHAINS, 24, 0.5, 6.5, 3.5, 7.5, -2.5, 8);
        bird("q6_tornade_cote", eyes, 5, 200, 0.5, Move.PHOENIXTWISTER, 30, 0.5, 11.5);
        bird("q7_vie_cote", eyes, 8, 200, 0.5, Move.PHOENIXLIFE, 28);
        bird("q8_cocon_cote", eyes, 5, 200, 0.5, Move.PHOENIXREBIRTH, 27);
        bird("q9_renaissance_cote", eyes, 5, 200, 0.5, Move.PHOENIXREBIRTH, 64, 4.5, 6.5);
        bird("qA_renaissance_face", front, 8, 200, 0.5, Move.PHOENIXREBIRTH, 54);
        bird("qB_plumes_yeux", eyes, 5, 200, 0.5, Move.PHOENIXFEATHERS, 16, 0.5, 9.5);
        bird("qC_pique_yeux", eyes, 30, 210, -10, Move.PHOENIXDIVE, 13);
        bird("qD_cocon_yeux", eyes, 5, 200, 0.5, Move.PHOENIXREBIRTH, 27, 0.5, 9.5);
        bird("qE_renaissance_yeux", eyes, 5, 200, 0.5, Move.PHOENIXREBIRTH, 56, 0.5, 9.5);
        bird("qF_tornade_nuit_cote", eyes, 5, 200, 0.5, Move.PHOENIXTWISTER, 26, 0.5, 11.5);
        bird("qG_plumes_face", front, 5, 200, 0.5, Move.PHOENIXFEATHERS, 10);
        bird("qH_menu", eyes, 5, 200, 0.5, null, 20);
        bird("qI_arbre", eyes, 5, 200, 0.5, null, 20);
    }

    /** Le Titan de Kidd : le pilote donne des coups de la main, le Titan frappe du poing. */
    private static void robot(String name, int ticks, CameraType view, float pitch, double... prey) {
        SCENES.add(new Scene(name, ticks, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.JIKI);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.server.overworld().setDayTime(6000);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, pitch);
            for (int i = 0; i < prey.length; i += 2) mob(p, prey[i], prey[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.ROTTEN)));
        }));
    }

    private static void robotScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT;
        robot("kA_robot_poing_tot_cote", 70, eyes, 20, 0.5, 6.5);
        robot("kB_robot_poing_face", 70, front, 15);
        robot("kC_robot_deuxieme_poing_face", 82, front, 15);
        robot("kD_robot_repos_yeux", 70, eyes, 25, 0.5, 8.5);
        robot("kE_robot_poing_tot_yeux", 70, eyes, 25, 0.5, 8.5);
        robot("kF_robot_deuxieme_poing_tot_yeux", 82, eyes, 35, 0.5, 6.5);
        robot("kG_robot_poing_droit_devant_yeux", 70, eyes, 0, 0.5, 9.5);
        robot("kH_robot_arme_face", 70, front, 15);
        robot("kI_robot_poing_yeux", 70, eyes, 25, 0.5, 8.5);
        robot("kJ_robot_poing_dos", 70, CameraType.THIRD_PERSON_BACK, 20, 0.5, 6.5);
    }

    /** Les scenes de la seconde forme (x) et de la Fulgurance (z) : on y court, dashe, saute et frappe de la meme facon. */
    private static boolean gum(String scene) { return scene.startsWith("x") || scene.startsWith("z"); }

    /** La seconde forme du caoutchouc ("Surpression"). skin : null pour celui du joueur, sinon le nom d'un skin du jeu. */
    private static void surge(String name, int ticks, CameraType view, String skin, Consumer<ServerPlayer> before, Consumer<ServerPlayer> after, double... spot) {
        if (spot.length > 0) PATES.put(name.substring(0, 2), spot);
        SCENES.add(new Scene(name, ticks, view, 0, p -> {
            clearSky(p);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, Fruit.GOMU);
            net.lecailloue.onepiece.GumForm.cleanup(p);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            net.lecailloue.onepiece.GumForm.setUsed(p, net.lecailloue.onepiece.GumForm.ALL_USED);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.getInventory().clearContent();
            p.server.overworld().setDayTime(6000);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 4);
            SteamPuff.always = !name.contains("_yeux");
            boolean slim = skin != null && !skin.equals("steve");
            SurgeBody.forced = skin == null ? null : new net.minecraft.client.resources.PlayerSkin(net.minecraft.resources.ResourceLocation.withDefaultNamespace("textures/entity/player/" + (slim ? "slim/" : "wide/") + skin + ".png"),
                    null, null, null, slim ? net.minecraft.client.resources.PlayerSkin.Model.SLIM : net.minecraft.client.resources.PlayerSkin.Model.WIDE, true);
            before.accept(p);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                after.accept(p);
                Powers.sync(p);
            }));
        }));
    }

    private static void surgeScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT;
        Consumer<ServerPlayer> none = p -> { }, change = p -> Moves.use(p, Move.GUMGEAR);
        Consumer<ServerPlayer> dressed = p -> {
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_HELMET));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.DIAMOND_CHESTPLATE));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.LEGS, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.LEATHER_LEGGINGS));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.FEET, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.GOLDEN_BOOTS));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.DIAMOND_SWORD));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.OFFHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.SHIELD));
        };
        surge("x1_repos_face_cote", 40, eyes, null, none, change, 0.5, 199.3, 3.5, 10, 180);
        surge("x2_repos_profil_cote", 40, eyes, null, none, change, 3.5, 199.1, 0.5, 4, 90);
        surge("x3_repos_quart_cote", 40, eyes, null, none, change, -1.6, 199.5, 2.7, 15, 223.7);
        surge("x4_course_cote", 40, eyes, null, none, change, 3.8, 199.2, 0.2, 4, 90);
        surge("x5_course_face", 40, front, null, none, change);
        surge("x6_dash_cote", 40, eyes, null, none, change, 4.6, 199.2, -0.6, 4, 90);
        surge("x7_frappe_cote", 40, eyes, null, none, change, -2.2, 199.5, 2.9, 8, 228.4);
        surge("x8_yeux", 40, eyes, null, none, change);
        surge("x9_frappe_yeux", 40, eyes, null, none, change);
        surge("xA_fin_cote", 40, eyes, "alex", none, change, -1.6, 199.5, 2.7, 15, 223.7);
        surge("xB_armure_cote", 40, eyes, null, dressed, change, -1.6, 199.5, 2.7, 15, 223.7);
        surge("xC_activation_cote", 11, eyes, null, none, change, 0.5, 199.3, 3.8, 6, 180);
        surge("xD_catapulte_cote", 34, eyes, null, none, p -> {
            Moves.use(p, Move.GUMGEAR);
            Moves.use(p, Move.GUMCATAPULT);
        }, 5.6, 199.4, -1.4, 6, 90);
        surge("xE_claque_cote", 44, eyes, null, none, p -> {
            Moves.use(p, Move.GUMGEAR);
            Moves.use(p, Move.GUMCLAP);
        }, 0.5, 199.9, 6, 8, 180);
        surge("xF_inventaire", 40, eyes, null, dressed, change);
        surge("xH_nuit_cote", 40, eyes, null, p -> p.server.overworld().setDayTime(18000), change, -1.6, 199.5, 2.7, 15, 223.7);
        CameraType back = CameraType.THIRD_PERSON_BACK;
        surge("xI_scie", 40, back, null, none, change);
        WHEN.put("xI", 18);
        LATER.put("xI_scie", p -> Moves.use(p, Move.GUMSAW));
        surge("xJ_belier", 40, back, null, none, p -> {
            Moves.use(p, Move.GUMGEAR);
            mob(p, 0.5, 18.5);
        });
        WHEN.put("xJ", 7);
        LATER.put("xJ_belier", p -> Moves.use(p, Move.GUMRAM));
        surge("xK_poing_geant", 60, back, null, none, change);
        WHEN.put("xK", 36);
        LATER.put("xK_poing_geant", p -> Moves.use(p, Move.GUMGIANT));
        surge("xG_course_armure_cote", 40, eyes, "ari", dressed, change, 3.8, 199.2, 0.2, 4, 90);
    }

    /** La Fulgurance elastique ; "later" arrive "when" ticks avant la photo. */
    private static void snake(String name, int ticks, CameraType view, String skin, int when, Consumer<ServerPlayer> later, double... spot) {
        surge(name, ticks, view, skin, p -> { }, p -> {
            Powers.session(p).gear = 2;
            Powers.session(p).snake = true;
            if (name.contains("_ballon")) {
                Powers.session(p).snake = false;
                mob(p, 0.5, 4.2);
                Moves.use(p, Move.GUMBALLOON);
            }
            if (name.contains("_brise")) for (double[] at : new double[][]{{4.5, 11.5}, {-4.5, 15.5}, {3.5, 18.5}}) mob(p, at[0], at[1]);
            if (name.contains("_rafale")) mob(p, 0.5, 13.5);
            if (name.contains("_poing")) mob(p, 0.5, 8.5);
            if (name.contains("_bonds")) p.teleportTo(p.serverLevel(), 0.5, 200, -17.5, 0, 4);
        }, spot);
        if (later == null) return;
        WHEN.put(name.substring(0, 2), when);
        LATER.put(name, later);
    }

    private static void snakeScenes() {
        CameraType eyes = CameraType.FIRST_PERSON;
        snake("z1_face_cote", 40, eyes, "steve", 0, null, 0.5, 199.5, 3.5, 9, 180);
        snake("z2_quart_cote", 40, eyes, "steve", 0, null, -1.7, 199.7, 2.8, 13, 223.7);
        snake("z3_course_cote", 40, eyes, "steve", 0, null, 4, 199.3, 0.2, 4, 90);
        snake("z4_poing_frappe_cote", 40, eyes, "steve", 0, null, 6.4, 199.8, 4.4, 4, 90);
        snake("z5_extensible_cote", 40, eyes, "steve", 8, cast(Move.GUMLUNGE), 9.5, 199.9, 7.5, 4, 90);
        snake("z6_brise_cote", 40, eyes, "steve", 12, cast(Move.GUMBROKEN), 11.5, 203.5, 7.5, 26, 90);
        snake("z7_rafale_cote", 60, eyes, "steve", 26, cast(Move.GUMFLURRY), 7.5, 199.9, 5.5, 5, 100);
        snake("z8_extensible_yeux", 40, eyes, "steve", 7, cast(Move.GUMLUNGE));
        snake("z9_rafale_yeux", 60, eyes, "steve", 24, cast(Move.GUMFLURRY));
        snake("zA_activation_cote", 9, eyes, "steve", 0, null, -1.7, 199.7, 2.8, 13, 223.7);
        snake("zB_profil_cote", 40, eyes, "alex", 0, null, 3.4, 199.5, 0.5, 9, 90);
        snake("zC_menu", 40, eyes, "steve", 0, null);
        snake("zD_bonds_cote", 84, eyes, "steve", 0, null, 23, 206.8, 8.5, 0, 90);
        snake("zE_bond_cote", 60, eyes, "steve", 0, null, 6, 198.4, -1.4, 0, 90);
        snake("zF_poing_frappe_yeux", 40, eyes, "steve", 0, null);
    }

    /** Les coups du caoutchouc dans chaque forme : les bras en 3D et les impacts. "move" part "when" ticks avant la photo. */
    private static void punch(String name, int gear, double prey, int when, Move move, double... spot) {
        surge(name, name.contains("_geant") ? 64 : 40, CameraType.FIRST_PERSON, gear == 0 ? null : "steve", p -> { }, p -> {
            Powers.session(p).gear = gear;
            mob(p, 0.5, prey);
        }, spot);
        if (move == null) return;
        WHEN.put(name.substring(0, 2), when);
        LATER.put(name, cast(move));
    }

    private static void punchScenes() {
        punch("zH_coup_frappe_cote", 0, 3.2, 0, null, 4.2, 199.6, 2, 5, 90);
        punch("zI_coup_frappe_yeux", 0, 3.2, 0, null);
        punch("zJ_second_frappe_cote", 1, 3.2, 0, null, 4.2, 199.6, 2, 5, 90);
        punch("zK_second_frappe_yeux", 1, 3.2, 0, null);
        punch("zL_colosse_frappe_cote", 2, 3.3, 0, null, 6.4, 200.2, 2, 6, 90);
        // au bout de leur portee : le bras va jusqu'a l'ennemi
        punch("zV_coup_frappe_loin_cote", 0, 4.6, 0, null, 5.4, 199.8, 2.6, 5, 90);
        punch("zU_colosse_frappe_loin_cote", 2, 6.2, 0, null, 5.6, 200.2, 3, 6, 90);
        punch("zW_colosse_frappe_loin_face_cote", 2, 6.2, 0, null, 3.6, 201.2, 7.8, 10, 145);
        punch("zM_pistolet_cote", 0, 5.2, 7, Move.GUMPISTOL, 5.4, 199.7, 3, 5, 90);
        punch("zR_pistolet_yeux", 0, 5.2, 8, Move.GUMPISTOL);
        punch("zS_rafale_yeux", 0, 3.6, 16, Move.GUMGATLING);
        punch("zT_second_rafale_yeux", 1, 3.6, 16, Move.GUMGATLING);
        punch("zN_rafale_cote", 0, 3.6, 16, Move.GUMGATLING, 4.6, 199.6, 2.2, 5, 90);
        punch("zO_fouet_cote", 0, 4.6, 21, Move.GUMWHIP, 6, 200, 2.8, 8, 90);
        punch("zP_geant_cote", 1, 18, 47, Move.GUMGIANT, 24, 208, 11, 20, 90);
        snake("zQ_ballon_frappe_cote", 40, CameraType.FIRST_PERSON, "steve", 26, p -> p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 28), 8, 200.4, 2.2, 6, 90);
    }

    /** Le Bastion gonfle, la forme ballon : on gonfle au debut de la scene ; "later" arrive "when" ticks avant la photo. */
    private static void bastion(String name, int ticks, CameraType view, String skin, int when, Consumer<ServerPlayer> later, double... spot) {
        surge(name, ticks, view, skin, p -> { }, p -> {
            Powers.session(p).gear = 2;
            Moves.use(p, Move.GUMBALLOON);
        }, spot);
        if (later == null) return;
        WHEN.put(name.substring(0, 2), when);
        LATER.put(name, later);
    }

    private static void bastionScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT;
        bastion("v1_face_cote", 50, eyes, "steve", 0, null, 0.5, 201.5, 6.3, 13, 180);
        bastion("v2_dos_cote", 50, eyes, "steve", 0, null, 0.5, 201.5, -5.3, 13, 0);
        bastion("v3_garde_face", 50, front, "steve", 0, null);
        bastion("v4_rebond_face", 50, front, "steve", 26, p -> p.teleportTo(0.5, 207, 0.5));
        bastion("v5_gonfle_face", 7, front, "steve", 0, null);
        bastion("v6_poing_face", 50, front, "steve", 0, null);
        bastion("v7_yeux", 50, eyes, null, 0, null);
        bastion("v8_garde_yeux", 50, eyes, null, 0, null);
        bastion("v9_eclate_face", 50, front, null, 10, p -> {
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            Moves.use(p, Move.GUMBALLOON);
        });
        bastion("vA_marche_face", 50, front, null, 0, null);
        bastion("vB_autre_cote", 50, eyes, "alex", 0, null, 4.4, 201.7, 4.6, 14, 136.5);
        bastion("vC_inventaire", 50, eyes, null, 0, null);
        bastion("vD_nuit_cote", 50, eyes, "steve", 20, p -> p.server.overworld().setDayTime(18000), 0.5, 201.5, 6.3, 13, 180);
    }

    private static void gearScenes() {
        CameraType eyes = CameraType.FIRST_PERSON, front = CameraType.THIRD_PERSON_FRONT, back = CameraType.THIRD_PERSON_BACK;
        Consumer<ServerPlayer> again = p -> {
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            Moves.use(p, Move.GUMBALLOON);
        };
        gear("r1_forme_face", 40, front, 5, p -> { });
        gear("r2_forme_dos", 40, back, 5, p -> { });
        gear("r3_salve_cote", 34, eyes, 2, cast(Move.GUMVOLLEY), 0.5, 20.5);
        gear("r4_poing_charge_cote", 26, eyes, 2, cast(Move.GUMCANNON));
        gear("r5_poing_lance_cote", 37, eyes, 0, cast(Move.GUMCANNON));
        gear("r6_poing_impact_cote", 40, eyes, 0, cast(Move.GUMCANNON), 0.5, 16.5);
        gear("r7_chute_cote", 37, eyes, 5, cast(Move.GUMSTOMP), 8.5, 5.5, -6.5, 8.5);
        gear("r8_traqueurs_cote", 20, eyes, 0, cast(Move.GUMHUNT), 0.5, 20.5);
        gear("r9_tour_de_jambe_cote", 11, eyes, 5, cast(Move.GUMSWEEP), 8.5, 9.5, -8.5, 4.5, 6.5, -6.5);
        gear("rA_ballon_face", 44, front, 5, cast(Move.GUMBALLOON));
        gear("rB_ballon_cote", 60, eyes, 5, cast(Move.GUMBALLOON));
        gear("rC_ballon_enfle_cote", 50, eyes, 5, cast(Move.GUMBALLOON));
        LATER.put("rC_ballon_enfle_cote", again);
        gear("rD_explosion_cote", 60, eyes, 5, cast(Move.GUMBALLOON), 14.5, 10.5, -12.5, 6.5);
        LATER.put("rD_explosion_cote", again);
        gear("rE_poing_yeux", 26, eyes, 2, cast(Move.GUMCANNON), 0.5, 14.5);
        gear("rF_salve_yeux", 32, eyes, 2, cast(Move.GUMVOLLEY), 0.5, 20.5);
        gear("rG_jambe_yeux", 6, eyes, 6, cast(Move.GUMSWEEP), 0.5, 9.5);
        gear("rM_chute_yeux", 34, eyes, 12, cast(Move.GUMSTOMP), 0.5, 9.5);
        gear("rN_explosion_yeux", 60, eyes, 8, cast(Move.GUMBALLOON), 0.5, 14.5);
        LATER.put("rN_explosion_yeux", again);
        surge("xL_saut_cote", 40, eyes, "steve", p -> { }, p -> Powers.session(p).gear = 2, 11, 201.4, 0.5, -4, 90);
        surge("xM_saut_dos", 40, back, "steve", p -> { }, p -> Powers.session(p).gear = 2);
        gear("rJ_menu", 20, eyes, 5, p -> { });
        gear("rK_arbre", 24, eyes, 5, p -> { });
        Consumer<ServerPlayer> change = p -> {
            Powers.session(p).gear = 1;
            Moves.use(p, Move.GUMGEAR3);
        };
        gear("rL_transformation_cote", 16, eyes, 5, change);
        gear("rS_cristal_cote", 36, eyes, 5, change);
        gear("rX_transformation_yeux", 40, eyes, 8, change);
        gear("rO_marche_face", 40, front, 8, p -> { });
        gear("rP_course_face", 40, front, 8, p -> { });
        gear("rQ_garde_face", 40, front, 5, p -> { });
        gear("rR_frappe_face", 40, front, 5, p -> { });
        gear("r0_rafale_cote", 30, eyes, 0, cast(Move.GUMVOLLEY));
        gear("rT_poing_lance_yeux", 37, eyes, 0, cast(Move.GUMCANNON), 0.5, 14.5);
        gear("rU_bond_cote", 11, eyes, 5, cast(Move.GUMSTOMP));
        gear("rV_poings_leves_cote", 24, eyes, 5, cast(Move.GUMSTOMP));
        gear("rH_impact_cote", 34, eyes, 5, cast(Move.GUMSTOMP));
        gear("rZ_jambe_cote", 9, eyes, 5, cast(Move.GUMSWEEP));
        gear("rW_main_yeux", 30, eyes, 5, p -> { });
        gear("rY_garde_yeux", 30, eyes, 5, p -> { });
    }

    private static void biscuitScenes() {
        surgeScenes();
        snakeScenes();
        punchScenes();
        bastionScenes();
        gearScenes();
        robotScenes();
        birdScenes();
        sixScenes();
        if (!QUICK) elementScenes();
        if (!QUICK) captainScenes();
        if (!QUICK) zoan("P0_phoenix_nuit_face", 50, CameraType.THIRD_PERSON_FRONT, 25, Fruit.PHOENIX, 0.5, false);
        if (!QUICK) zoan("P1_phoenix_nuit_vol", 50, CameraType.THIRD_PERSON_FRONT, 40, Fruit.PHOENIX, -14, true);
        if (!QUICK) zoan("P2_phoenix_vol", 54, CameraType.THIRD_PERSON_FRONT, 50, Fruit.PHOENIX, -14, true);
        if (!QUICK) zoan("P3_phoenix_nuit_yeux", 50, CameraType.FIRST_PERSON, 0, Fruit.PHOENIX, 0.5, false);
        if (!QUICK) zoan("P4_phoenix_sol", 53, CameraType.THIRD_PERSON_FRONT, 0, Fruit.PHOENIX, 0.5, false);
        if (!QUICK) brookScenes();
        if (!QUICK) juraScenes();
        if (!QUICK) dinoScenes();
        if (!QUICK) pateScenes();
        if (!QUICK) solarScenes();
        if (!QUICK) pteroScenes();
        if (!QUICK) technique("V9_arche_cote", Fruit.GORO, 60, CameraType.FIRST_PERSON, Move.MAXIM);
        if (!QUICK) technique("VA_arche_pont", Fruit.GORO, 60, CameraType.FIRST_PERSON, Move.MAXIM);
        if (!QUICK) technique("VB_arche_dessous", Fruit.GORO, 60, CameraType.FIRST_PERSON, Move.MAXIM);
        if (!QUICK) technique("S1_spada_cote", Fruit.SUNA, 12, CameraType.FIRST_PERSON, Move.SPADA);
        if (!QUICK) technique("S2_tornade_cote", Fruit.SUNA, 45, CameraType.FIRST_PERSON, Move.SABLES);
        if (!QUICK) technique("S3_girasole_cote", Fruit.SUNA, 40, CameraType.FIRST_PERSON, Move.GIRASOLE, 0.5, 12.5);
        if (!QUICK) technique("S4_espada_levee_cote", Fruit.SUNA, 8, CameraType.FIRST_PERSON, Move.GRANDE_ESPADA);
        if (!QUICK) technique("S5_espada_impact", Fruit.SUNA, 14, CameraType.THIRD_PERSON_BACK, Move.GRANDE_ESPADA);
        if (!QUICK) technique("S6_main_cote", Fruit.SUNA, 14, CameraType.FIRST_PERSON, Move.GROUND_DEATH, 0.5, 4);
        if (!QUICK) technique("V1_kari_cote", Fruit.GORO, 6, CameraType.FIRST_PERSON, Move.KARI, 0.5, 6.5);
        if (!QUICK) technique("V2_tambours", Fruit.GORO, 16, CameraType.THIRD_PERSON_FRONT, Move.RAIKYU, 0.5, 16.5);
        if (!QUICK) technique("V3_hoden_cote", Fruit.GORO, 7, CameraType.FIRST_PERSON, Move.HODEN);
        if (!QUICK) technique("V4_raiun_cote", Fruit.GORO, 14, CameraType.FIRST_PERSON, Move.RAIUN, 0.5, 6.5);
        if (!QUICK) technique("V5_dragon_cote", Fruit.GORO, 13, CameraType.FIRST_PERSON, Move.RAIRYU, 0.5, 20.5);
        if (!QUICK) technique("V6_raigo_cote", Fruit.GORO, 38, CameraType.FIRST_PERSON, Move.RAIGO, 0.5, 20.5);
        if (!QUICK) technique("V7_raigo_impact_cote", Fruit.GORO, 46, CameraType.FIRST_PERSON, Move.RAIGO, 0.5, 20.5);
        if (!QUICK) technique("V8_mamaragan_cote", Fruit.GORO, 40, CameraType.FIRST_PERSON, Move.MAMARAGAN, 0.5, 14.5);
        if (QUICK) return;
        golem("G1_golem_face", 40, 0, 8.5, 180);
        golem("G2_golem_frappe", 16, net.lecailloue.onepiece.BiscuitGolem.STRIKE, 8.5, 160);
        for (int i = 0; i < 2; i++) {
            boolean back = i == 1;
            SCENES.add(new Scene(back ? "G4_armure_dos" : "G3_armure_face", 40, back ? CameraType.THIRD_PERSON_BACK : CameraType.THIRD_PERSON_FRONT, 0, p -> {
                Powers.setFruit(p, Fruit.BISU);
                net.lecailloue.onepiece.Skills.unlockAll(p);
                p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 8);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.ARMOR)));
            }));
        }
    }

    private static void dragonScenes() {
        ryuScenes();
        film("FILM1_arrivee", 185, 0.5, 212, 17, 180, d -> {}, -15, 202, -15, 0.7);
        film("FILM2_pique", 90, 24, 212, 26, 137, d -> {
            d.pose(true);
            d.pounce();
        });
        film("FILM3_souffle_riposte", 215, -12, 208, 24, 210, d -> {
            d.pose(true);
            d.come(net.lecailloue.onepiece.StormDragon.BREATH);
        }, -10, 201.4, -4, 0.55);
        film("FILM4_foudre", 175, 12, 210, 26, 150, d -> {
            d.pose(true);
            d.come(net.lecailloue.onepiece.StormDragon.STORM);
        }, -8, 202.5, -11, 0.65);
        film("FILM5_mort", 135, 0.5, 200, 10, 180, d -> {
            d.setHealth(1);
            d.setNoAi(true);
        }, -9, 201.5, -4, 0.7);
        dragon("DR1a_dragon_repos", 40, 0, 0.5, 200, 9.5, 180, p -> {});
        dragon("DR1b_dragon_profil", 60, 0, 0.5, 200, 10, -90, p -> {});
        dragon("DR2a_dragon_feu", 50, 1, -4, 200, 10.5, -90, p -> {});
        dragon("DR2b_dragon_feu_face", 44, 1, 0.5, 200, 10, 180, p -> {});
        dragon("DR3a_dragon_foudre", 35, 2, 0.5, 200, 13, 180, p -> {});
        dragon("DR3b_dragon_foudre_nuit", 44, 2, 0.5, 200, 13, 180, p -> {});
        dragon("DR4a_dragon_vol", 70, 3, -7, 203, 17, 90, p -> {});
        dragon("DR4b_dragon_vol_suivi", 120, -1, 0.5, 212, -16, 0, ClientTest::fighter);
        dragon("DR4c_dragon_virage_suivi", 150, -1, 0.5, 206, 20, 0, p -> {
            p.setGameMode(GameType.SPECTATOR);
            p.teleportTo(p.serverLevel(), 0.5, 232, 20.5, 0, 90);
        });
        dragon("DR5a_dragon_combat_suivi", 215, -1, 0.5, 210, 14, 180, ClientTest::fighter);
        dragon("DR5b_dragon_combat_suivi", 290, -1, 0.5, 210, 14, 180, ClientTest::fighter);
        dragon("DR5c_dragon_combat_suivi", 360, -1, 0.5, 210, 14, 180, ClientTest::fighter);
        dragon("DR6_dragon_butins", 30, -2, 0, 0, 0, 0, p -> {
            p.getInventory().setItem(0, new ItemStack(net.lecailloue.onepiece.OnePieceMod.STORM_HEART.get()));
            p.getInventory().setItem(1, new ItemStack(net.lecailloue.onepiece.OnePieceMod.AZURE_SCALE.get(), 6));
            p.getInventory().setItem(2, new ItemStack(net.lecailloue.onepiece.OnePieceMod.STORM_DRAGON_EGG.get()));
        });
        dragon("DR7_dragon_mort", 46, 0, 0.5, 200, 10, 180, p -> {
            for (var d : p.serverLevel().getEntitiesOfClass(net.lecailloue.onepiece.StormDragon.class, p.getBoundingBox().inflate(40))) d.hurt(p.damageSources().playerAttack(p), 9999);
        });
    }

    private static void trioScenes() {
        CameraType eye = CameraType.FIRST_PERSON, back = CameraType.THIRD_PERSON_BACK, front = CameraType.THIRD_PERSON_FRONT;
        trio("DK1a_crachat", 6, eye, 0, Move.POISONSHOT, 14);
        trio("DK1b_crachat_cote", 7, eye, -90, Move.POISONSHOT, 11);
        trio("DK1c_crachat_impact", 14, eye, -90, Move.POISONSHOT, 7);
        trio("DK2a_nuage", 47, eye, 0, Move.POISONCLOUD, 9);
        trio("DK2b_nuage_monte", 17, eye, 0, Move.POISONCLOUD, 9);
        trio("DK2c_nuage_haut", 90, eye, -90, Move.POISONCLOUD, 6);
        trio("DK3a_maree_vague", 9, eye, -90, Move.POISONPOOL, 0);
        trio("DK3b_maree_haut", 60, eye, -90, Move.POISONPOOL, 0);
        trio("DK3c_maree_yeux", 60, eye, 0, Move.POISONPOOL, 5);
        trio("DK3d_maree_dos", 78, back, 0, Move.POISONPOOL, 5);
        trio("DK3e_maree_marches", 60, eye, -90, Move.POISONPOOL, 0);
        trio("DK4a_corps_face", 30, front, 0, Move.POISONSKIN, 0);
        trio("DK4b_corps_dos", 30, back, 0, Move.POISONSKIN, 0);
        trio("DK4c_corps_yeux", 30, eye, 0, Move.POISONSKIN, 0);
        trio("DK5a_hydre_face", 50, eye, 180, Move.POISONHYDRA, 6);
        trio("DK5b_hydre_mord", 26, eye, -90, Move.POISONHYDRA, 7);
        trio("DK5c_hydre_souffle", 78, eye, -90, Move.POISONHYDRA, 8);
        trio("DK5d_hydre_trois_quarts", 80, eye, 135, Move.POISONHYDRA, 6);
        trio("DK5e_hydre_yeux", 80, eye, 0, Move.POISONHYDRA, 10);
        trio("DK5f_hydre_dos", 26, back, 0, Move.POISONHYDRA, 10);
        trio("DK6a_geant_rugit", 135, eye, 180, Move.POISONGIANT, 0);
        trio("DK6b_geant_repos", 70, eye, 180, Move.POISONGIANT, 0);
        trio("DK6c_geant_poing", 46, eye, -90, Move.POISONGIANT, 6);
        trio("DK6d_geant_lance", 48, eye, -90, Move.POISONGIANT, 14);
        trio("DK6e_geant_dos", 46, back, 0, Move.POISONGIANT, 6);
        trio("DK6f_geant_yeux", 46, eye, 0, Move.POISONGIANT, 6);
        trio("DK6g_geant_trois_quarts", 100, eye, 135, Move.POISONGIANT, 0);
        trio("W1_harpon", 5, eye, 0, Move.WAXSHOT, 12);
        trio("W2_entrave", 30, eye, 0, Move.WAXLOCK, 4);
        trio("W3_mur", 20, back, 0, Move.WAXWALL, 0);
        trio("W4_doubles", 24, back, 30, Move.WAXTWINS, 0);
        trio("W5a_armure_face", 30, front, 0, Move.WAXARMOR, 0);
        trio("W5b_armure_main", 30, eye, 0, Move.WAXARMOR, 0);
        trio("W6a_gateau", 50, eye, 0, Move.WAXCAKE, 9);
        trio("W6b_statue", 100, eye, 0, Move.WAXCAKE, 6);
        trio("G1_glissade", 8, back, 0, Move.SLIPDASH, 0);
        trio("G2_toupie", 9, front, 0, Move.SLIPSPIN, 0);
        trio("G3_mains", 8, eye, 0, Move.SLIPHANDS, 4);
        trio("G4_sol", 40, eye, 0, Move.SLIPFLOOR, 8);
        trio("G5_peau", 40, front, 0, Move.SLIPSKIN, 0);
        trio("G6_palet", 14, eye, 0, Move.SLIPPUCK, 3);
        trio("H1_fantome", 7, eye, 0, Move.HOROSHOT, 9);
        trio("H2_effraye", 60, eye, 0, Move.HOROSHOT, 4);
        trio("H3_trois_fantomes", 20, eye, 0, Move.HOROTRIO, 0);
        trio("H4_trois_face", 14, eye, 0, Move.HOROTRIO, 0);
        trio("H5_gros", 10, eye, 0, Move.HOROBIG, 12);
        trio("H5b_gros_face", 9, eye, 0, Move.HOROBIG, 14);
        trio("H6_geant_face", 40, front, 0, Move.HOROGIANT, 0);
        trio("H7_geant_yeux", 40, eye, 0, Move.HOROGIANT, 6);
        trio("H8_mode_fantome", 40, front, 0, Move.HOROGHOST, 0);
        trio("H9_mode_avance_mur", 60, front, 0, Move.HOROGHOST, 0);
        trio("X4_fantome_arbre", 40, back, 0, Move.HOROSHOT, 0);
        trio("X1_poison_arbre", 40, back, 0, Move.POISONSHOT, 0);
        trio("X2_cire_arbre", 40, back, 0, Move.WAXSHOT, 0);
        trio("X3_glisse_arbre", 40, back, 0, Move.SLIPDASH, 0);
    }

    /** Phoenix ou kitsune : la forme prise, au sol ou en l'air. */
    private static void zoan(String name, int ticks, CameraType camera, float turn, Fruit fruit, double z, boolean air) {
        SCENES.add(new Scene(name, ticks, camera, turn, p -> {
            clearSky(p);
            p.serverLevel().setDayTime(name.contains("nuit") ? 18000 : 6000);
            clearSoldiers(p);
            p.setGameMode(GameType.SURVIVAL);
            Powers.setFruit(p, fruit);
            net.lecailloue.onepiece.Skills.unlockAll(p);
            java.util.Arrays.fill(Powers.session(p).readyAt, 0);
            p.teleportTo(p.serverLevel(), 0.5, air ? 206 : 200, z, 0, air ? 0 : 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, fruit == Fruit.PHOENIX ? Move.PHOENIXFORM : Move.KITSUNEFORM);
                if (air) {
                    p.getAbilities().flying = true;
                    p.onUpdateAbilities();
                }
                Powers.sync(p);
            }));
        }));
    }

    private static void zoanScenes() {
        zoan("Z01_phoenix_sol_face", 50, CameraType.THIRD_PERSON_FRONT, 0, Fruit.PHOENIX, 0.5, false);
        zoan("Z02_phoenix_sol_dos", 50, CameraType.THIRD_PERSON_BACK, 0, Fruit.PHOENIX, 0.5, false);
        zoan("Z03_phoenix_plane_face", 50, CameraType.THIRD_PERSON_FRONT, 0, Fruit.PHOENIX, 0.5, true);
        zoan("Z04_phoenix_avance_dos", 50, CameraType.THIRD_PERSON_BACK, 0, Fruit.PHOENIX, -14, true);
        zoan("Z05_phoenix_avance_court_face", 46, CameraType.THIRD_PERSON_FRONT, 0, Fruit.PHOENIX, -14, true);
        zoan("Z06_phoenix_avance_trois_quarts", 50, CameraType.THIRD_PERSON_FRONT, 50, Fruit.PHOENIX, -14, true);
        zoan("Z07_kitsune_face", 180, CameraType.THIRD_PERSON_FRONT, 0, Fruit.KITSUNE, 0.5, false);
        zoan("Z08_kitsune_hurle", 56, CameraType.THIRD_PERSON_FRONT, 45, Fruit.KITSUNE, 0.5, false);
        zoan("Z09_kitsune_avance", 50, CameraType.THIRD_PERSON_FRONT, 50, Fruit.KITSUNE, -14, false);
        zoan("Z10_kitsune_avance_court", 46, CameraType.THIRD_PERSON_FRONT, 50, Fruit.KITSUNE, -14, false);
        zoan("Z11_kitsune_dos", 180, CameraType.THIRD_PERSON_BACK, 45, Fruit.KITSUNE, 0.5, false);
        zoan("Z12_kitsune_frappe", 180, CameraType.THIRD_PERSON_FRONT, 45, Fruit.KITSUNE, 0.5, false);
        zoan("Z13_phoenix_arbre", 40, CameraType.THIRD_PERSON_BACK, 0, Fruit.PHOENIX, 0.5, false);
        zoan("Z14_kitsune_liste", 40, CameraType.THIRD_PERSON_BACK, 0, Fruit.KITSUNE, 0.5, false);
        SCENES.add(new Scene("Z15_fruits", 40, CameraType.FIRST_PERSON, 0, p -> {
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(OnePieceMod.PHOENIX_FRUIT.get()));
            p.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, new ItemStack(OnePieceMod.KITSUNE_FRUIT.get()));
        }));
    }

    private static void nekoScenes() {
        leoMove("N7_gaichou", 8, CameraType.THIRD_PERSON_BACK, 1, Move.NEKOGAICHOU, 9);
        leoMove("N8_saidai", 8, CameraType.THIRD_PERSON_BACK, 1, Move.NEKOSAIDAI, 8);
        leoMove("N9_hyoubi", 6, CameraType.THIRD_PERSON_FRONT, 1, Move.NEKOHYOUBI, 3);
        leoMove("N10_kamisori", 10, CameraType.THIRD_PERSON_BACK, 1, Move.NEKOKAMISORI, 0);
        leoMove("N11_queue", 20, CameraType.THIRD_PERSON_BACK, 1, Move.NEKOTAIL, 6);
        leoMove("N12_fluide", 40, CameraType.THIRD_PERSON_FRONT, 3, Move.NEKOFLUID, 0);
        neko("N1_hybride_face", 40, CameraType.THIRD_PERSON_FRONT, 1, false);
        neko("N2_bete_face", 40, CameraType.THIRD_PERSON_FRONT, 2, false);
        neko("N3_eveille_face", 50, CameraType.THIRD_PERSON_FRONT, 3, false);
        neko("N4_eveille_dos", 70, CameraType.THIRD_PERSON_BACK, 3, false);
        neko("N5_hybride_marche", 24, CameraType.THIRD_PERSON_BACK, 1, true);
        neko("N6_bete_marche", 24, CameraType.THIRD_PERSON_BACK, 2, true);
    }

    private static void luneScenes() {
        lune("L0_epee_et_lune", 20, CameraType.FIRST_PERSON, 0, 25, 4, true, p -> { });
        lune("L1_fissure_30", 30, CameraType.FIRST_PERSON, 0, -55, 0, false, p -> Moves.use(p, Move.MOONRIFT));
        lune("L1_fissure_90", 90, CameraType.FIRST_PERSON, 0, -55, 0, false, p -> Moves.use(p, Move.MOONRIFT));
        lune("L2_croissant_5", 5, CameraType.THIRD_PERSON_BACK, 0, 0, 0, true, p -> Moves.use(p, Move.MOONSLASH), 0.5, 22.5, 3.5, 30.5);
        lune("L2_croissant_9", 9, CameraType.THIRD_PERSON_BACK, 0, 0, 0, true, p -> Moves.use(p, Move.MOONSLASH), 0.5, 22.5, 3.5, 30.5);
        lune("L3_grande_lame", 14, CameraType.THIRD_PERSON_BACK, 0, 5, 0, true, p -> {
            Moves.use(p, Move.MOONGROW);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 6, () -> p.swing(net.minecraft.world.InteractionHand.MAIN_HAND)));
        }, 0.5, 8.5, 3.5, 12.5);
        lune("L3_grande_lame_face", 40, CameraType.THIRD_PERSON_FRONT, 0, 5, 0, true, p -> Moves.use(p, Move.MOONGROW));
        lune("L4_percee", 4, CameraType.THIRD_PERSON_BACK, 0, 0, 0, true, p -> Moves.use(p, Move.MOONPIERCE), 0.5, 14.5, 3.5, 19.5);
        lune("L5_lames_7", 7, CameraType.THIRD_PERSON_BACK, 0, 10, 0, true, p -> Moves.use(p, Move.MOONBLADES), 0.5, 6.5, -4.5, 4.5);
        lune("L5_lames_14", 14, CameraType.THIRD_PERSON_BACK, 0, 10, 0, true, p -> Moves.use(p, Move.MOONBLADES), 0.5, 6.5, -4.5, 4.5);
        lune("L6_triple_dash_12", 12, CameraType.THIRD_PERSON_BACK, 0, 0, 0, true, p -> Moves.use(p, Move.MOONDASH));
        lune("L6_triple_dash_26", 26, CameraType.THIRD_PERSON_BACK, 0, 0, 0, true, p -> Moves.use(p, Move.MOONDASH));
        for (int t : new int[]{12, 38, 50}) {
            lune("L7_lune_ciel_" + t, t, CameraType.FIRST_PERSON, 0, 4, 0, true, p -> {
                Moves.use(p, Move.MOONFALL);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2, () -> p.setXRot(-30)));
            });
        }
        for (int t : new int[]{54, 62, 90}) {
            lune("L7_lune_impact_" + t, t, CameraType.THIRD_PERSON_BACK, 0, 50, 0, true, p -> {
                Moves.use(p, Move.MOONFALL);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 2, () -> p.setXRot(55)));
            }, 8.5, 8.5, -8.5, 8.5);
        }
        for (int t : new int[]{8, 24, 45, 80, 125, 136, 142}) {
            lune("L8_lune_rouge_" + t, t, CameraType.THIRD_PERSON_BACK, 0, 0, 7, true, p -> Moves.use(p, Move.BLOODMOON),
                    6.5, 12.5, -8.5, 9.5, 3.5, 25.5, -15.5, 30.5);
        }
    }

    private static void lunePremierePersonne() {
        for (int t : new int[]{60, 110}) {
            lune("L8_rouge_vue_joueur_" + t, t, CameraType.FIRST_PERSON, 0, -8, 7, true, p -> Moves.use(p, Move.BLOODMOON),
                    6.5, 12.5, -8.5, 9.5);
        }
    }

    private static void tornadoScenes() {
        for (int t : new int[]{20, 45, 75}) {
            SCENES.add(new Scene("T_tornade_" + t, t, CameraType.THIRD_PERSON_BACK, 0, p -> {
                clearSky(p);
                clearSoldiers(p);
                Powers.setFruit(p, Fruit.SUNA);
                net.lecailloue.onepiece.Skills.unlockAll(p);
                java.util.Arrays.fill(Powers.session(p).readyAt, 0);
                p.teleportTo(p.serverLevel(), 0.5, 200, -6.5, 0, 12);
                mob(p, 0.5, 12.5);
                p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, Move.SABLES)));
            }));
        }
    }

    private static void yukiScenes() {
        yuki("Y1_boules", 9, CameraType.THIRD_PERSON_BACK, 0, 9, p -> Moves.use(p, Move.SNOWBALLS), 0.5, 9.5, 2.5, 11.5);
        yuki("Y2_seisme", 13, CameraType.THIRD_PERSON_BACK, 25, 9, p -> Moves.use(p, Move.SNOWQUAKE), 0.5, 6.5, -2.5, 10.5);
        yuki("Y3_terre_de_neige", 40, CameraType.THIRD_PERSON_BACK, 0, 9, p -> Moves.use(p, Move.SNOWFIELD));
        yuki("Y4_soldats", 40, CameraType.THIRD_PERSON_FRONT, 0, 9, p -> {
            p.setShiftKeyDown(true);
            Moves.use(p, Move.SNOWMEN);
            p.setShiftKeyDown(false);
            var men = Powers.session(p).snowmen;
            if (men.size() >= 3) {
                men.get(0).give(net.lecailloue.onepiece.SnowSoldier.SWORD | net.lecailloue.onepiece.SnowSoldier.SHIELD | net.lecailloue.onepiece.SnowSoldier.ARMOR);
                men.get(1).give(net.lecailloue.onepiece.SnowSoldier.SWORD);
            }
        });
        yuki("Y5_mini_blizzard", 40, CameraType.THIRD_PERSON_BACK, 20, 9, p -> Moves.use(p, Move.BLIZZARD), 3.5, 1.5, -3.5, 5.5);
        yuki("Y6_grand_blizzard", 70, CameraType.THIRD_PERSON_BACK, 0, 9, p -> Moves.use(p, Move.WHITEOUT), 0.5, 10.5, 6.5, 19.5);
        yuki("Y7_equipement", 40, CameraType.THIRD_PERSON_FRONT, 0, 9, p -> Moves.use(p, Move.SNOWGEAR));
        yuki("Y8_fonte", 30, CameraType.THIRD_PERSON_BACK, 0, 9, p -> {
            boolean ok = Moves.use(p, Move.SNOWSTEP);
            log("fonte : " + ok + " fondue=" + Powers.session(p).snowMeld);
        });
        yuki("Y9_reapparition", 36, CameraType.THIRD_PERSON_BACK, 0, 30, p -> {
            Moves.use(p, Move.SNOWSTEP);
            var from = p.position();
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 14, () -> {
                p.setXRot(8);
                var aim = p.pick(160, 1, false);
                log("visee : " + aim.getType() + " " + aim.getLocation() + " tangage=" + p.getXRot() + " lacet=" + p.getYRot());
                boolean ok = Moves.use(p, Move.SNOWSTEP);
                log("reapparition : " + ok + " de " + from + " a " + p.position() + " fondue=" + Powers.session(p).snowMeld);
            }));
        });
    }

    private static void power(String name, Fruit fruit, int ticks, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, fruit);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 8);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** Ouvre la Room puis lance la technique. */
    private static void operation(String name, int ticks, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.OPE);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 8);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.ROOM);
                if (move != null) Moves.use(p, move);
            }));
        }));
    }

    private static void cracker(String name, int ticks, Move move, float turn, double... targets) {
        SCENES.add(new Scene(name, ticks, CameraType.THIRD_PERSON_BACK, turn, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.BISU);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 6);
            for (int i = 0; i < targets.length; i += 2) mob(p, targets[i], targets[i + 1]);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Moves.use(p, move)));
        }));
    }

    /** Un soldat seul, vu de cote et de pres. */
    private static void soldierView(String name) {
        scene(name, 30, CameraType.FIRST_PERSON, p -> {
            clearSky(p);
            clearSoldiers(p);
            Powers.setFruit(p, Fruit.BISU);
            p.teleportTo(p.serverLevel(), -3.5, 200, 3, 0, 0);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> {
                Moves.use(p, Move.SOLDIER);
                for (var soldier : Powers.session(p).soldiers) {
                    soldier.setNoAi(true);
                    soldier.moveTo(0.5, 200, 3, -65, 0);
                    soldier.yBodyRot = soldier.yHeadRot = -65;
                }
            }));
        });
    }

    private static void bones(String name, int ticks, CameraType camera) {
        scene(name, ticks, camera, p -> {
            clearSky(p);
            Powers.endSoul(p);
            Powers.setFruit(p, Fruit.BARA);
            Powers.setFruit(p, Fruit.YOMI);
            p.setData(OnePieceMod.REVIVE_AT, 0L);
            p.teleportTo(p.serverLevel(), 0.5, 200, 0.5, 0, 5);
            p.server.tell(new net.minecraft.server.TickTask(p.server.getTickCount() + 1, () -> Powers.revive(p)));
        });
    }

    private ClientTest() {}
}
