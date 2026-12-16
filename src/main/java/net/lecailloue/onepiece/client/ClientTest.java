package net.lecailloue.onepiece.client;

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
    private record Scene(String name, int ticks, CameraType camera, Consumer<ServerPlayer> setup) {}

    private static final List<Scene> SCENES = new ArrayList<>();
    private static int state, wait, index;

    public static void init() {
        NeoForge.EVENT_BUS.addListener(ClientTest::tick);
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
                case 2 -> {
                    if (--wait > 0) return;
                    if (index >= SCENES.size()) {
                        state = 4;
                        return;
                    }
                    Scene scene = SCENES.get(index);
                    log("scene " + scene.name);
                    mc.setScreen(null);
                    mc.options.setCameraType(scene.camera);
                    MinecraftServer server = mc.getSingleplayerServer();
                    server.execute(() -> {
                        try {
                            ServerPlayer player = server.getPlayerList().getPlayers().get(0);
                            reset(player);
                            scene.setup.accept(player);
                        } catch (Throwable t) {
                            OnePieceMod.LOGGER.error("[CLIENTTEST] ECHEC scene " + scene.name, t);
                        }
                    });
                    if (scene.name.contains("menu")) mc.setScreen(new MoveScreen());
                    wait = scene.ticks;
                    state = 3;
                }
                case 3 -> {
                    if (--wait <= 0) {
                        log("joueur : y=" + mc.player.getY() + " vole=" + mc.player.getAbilities().flying);
                        Screenshot.grab(mc.gameDirectory, SCENES.get(index).name + ".png", mc.getMainRenderTarget(), c -> { });
                        index++;
                        state = 2;
                        wait = 100;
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

    /** Une plateforme dans le ciel, a midi. */
    private static void stage(MinecraftServer server) {
        ServerLevel level = server.overworld();
        level.setDayTime(6000);
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, server);
        for (int x = -20; x <= 20; x++) {
            for (int z = -20; z <= 20; z++) level.setBlockAndUpdate(new BlockPos(x, 199, z), Blocks.SMOOTH_SANDSTONE.defaultBlockState());
        }
    }

    private static void reset(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        for (var mob : level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(40))) mob.discard();
        Powers.setFruit(player, true);
        Powers.stopCar(player);
        Powers.stopFloat(player);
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
        SCENES.add(new Scene(name, ticks, camera, setup));
    }

    private static void scenes() {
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
    }

    private ClientTest() {}
}
