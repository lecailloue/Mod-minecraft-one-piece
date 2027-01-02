package net.lecailloue.onepiece.world;

import net.minecraft.ChatFormatting;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Islands.Island;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.SleepFinishedTimeEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Les deplacements : le livre du depart, la commande /ile et les noms des iles a l'arrivee. */
public final class Travel {
    public static final ResourceKey<Level> GRAND_LINE = ResourceKey.create(Registries.DIMENSION, OnePieceMod.id("grand_line"));

    private static final Map<UUID, Integer> WHERE = new HashMap<>();

    static void init() {
        NeoForge.EVENT_BUS.addListener(Travel::onLogin);
        NeoForge.EVENT_BUS.addListener(Travel::onCommands);
        NeoForge.EVENT_BUS.addListener(Travel::onTick);
        NeoForge.EVENT_BUS.addListener(Travel::onSleep);
    }

    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer) return;
        if (player.getData(WorldContent.GOT_BOOK)) return;
        player.setData(WorldContent.GOT_BOOK, true);
        ItemStack book = new ItemStack(WorldContent.BOOK.get());
        if (!player.getInventory().add(book)) player.drop(book, false);
    }

    /** Le point d'arrivee sur une ile : de preference sur la cote sud, les pieds au sec. */
    public static BlockPos arrival(ServerLevel level, Island island) {
        // Elyshimasi : sur la place du port
        if (island.key().equals("cerisiers")) return surface(level, Town.EX + 622, Town.EZ + 24);
        // l'ile d'Automne : sur le quai du port
        if (island.key().equals("automne")) return surface(level, Town.AX - 6, Town.AZ + 411);
        double south = switch (island.relief()) {
            case "marineford" -> -0.55;
            case "collines" -> island.index() == 0 ? 0.905 : 0.66;
            case "atoll" -> 0.74;
            case "plateau" -> 0.93;
            default -> 0.66;
        };
        int x = island.x(), z = island.z() + (int) (island.radius() * south);
        for (int ring = 0; ring <= 30; ring++) {
            for (int i = -ring; i <= ring; i++) {
                for (int k = -ring; k <= ring; k++) {
                    if (Math.max(Math.abs(i), Math.abs(k)) != ring) continue;
                    BlockPos pos = surface(level, x + i * 6, z + k * 6);
                    BlockState ground = level.getBlockState(pos.below());
                    if (pos.getY() > Terrain.SEA && (ground.is(BlockTags.DIRT) || ground.is(BlockTags.SAND))
                            && level.getBlockState(pos.above()).isAir()) return pos;
                }
            }
        }
        return surface(level, x, z);
    }

    private static BlockPos surface(ServerLevel level, int x, int z) {
        level.getChunk(x >> 4, z >> 4);
        return new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
    }

    public static BlockPos go(ServerPlayer player, Island island) {
        ServerLevel level = player.server.getLevel(GRAND_LINE);
        if (level == null) return null;
        BlockPos pos = arrival(level, island);
        player.stopRiding();
        player.teleportTo(level, pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 180, 0);
        player.fallDistance = 0;
        return pos;
    }

    /** Le grand depart : on arrive sur la premiere ile et on y reapparaitra. */
    public static void depart(ServerPlayer player) {
        BlockPos pos = go(player, Islands.ALL.get(0));
        if (pos == null) return;
        player.setRespawnPosition(GRAND_LINE, pos, 180, true, false);
        player.sendSystemMessage(Component.translatable("onepiecemod.book.depart"));
    }

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("ile").requires(source -> source.hasPermission(2))
                .then(Commands.argument("numero", StringArgumentType.word())
                        .suggests((context, builder) -> SharedSuggestionProvider.suggest(java.util.stream.Stream.concat(Islands.ALL.stream().map(Island::id), java.util.stream.Stream.concat(java.util.stream.Stream.of("pepiniere"), java.util.stream.Stream.concat(Elyshimasi.LIEUX.stream(), Elyshimasi.GROTTES.stream()).map(Elyshimasi.Lieu::cle))), builder))
                        .executes(context -> command(context.getSource().getPlayerOrException(),
                                StringArgumentType.getString(context, "numero")))));
        event.getDispatcher().register(Commands.literal("mer").requires(source -> source.hasPermission(2))
                .then(Commands.argument("endroit", StringArgumentType.word())
                        .suggests((context, builder) -> SharedSuggestionProvider.suggest(PLACES, builder))
                        .executes(context -> sea(context.getSource().getPlayerOrException(), StringArgumentType.getString(context, "endroit")))));
        event.getDispatcher().register(Commands.literal("monstre").requires(source -> source.hasPermission(2))
                .then(Commands.argument("nom", StringArgumentType.word())
                        .suggests((context, builder) -> SharedSuggestionProvider.suggest(java.util.Arrays.stream(net.lecailloue.onepiece.SeaMonster.Kind.values())
                                .map(k -> k.name().toLowerCase(java.util.Locale.ROOT)), builder))
                        .executes(context -> monster(context.getSource().getPlayerOrException(), StringArgumentType.getString(context, "nom")))));
    }

    private static final String[] PLACES = {"ocean", "kelp_dore", "kelp_sombre", "recif", "haut_fond", "herbiers", "sable", "icebergs", "volcan", "ilot", "epave", "squelette", "temple"};

    /** /mer <endroit> : va au plus proche des zones de mer, micro-ile, epave, temple, volcan, champ d'icebergs ou squelette geant. */
    private static int sea(ServerPlayer player, String place) {
        ServerLevel level = player.server.getLevel(GRAND_LINE);
        if (level == null) return 0;
        int x = (int) player.getX(), z = (int) player.getZ();
        if (player.level().dimension() != GRAND_LINE) {
            x = 0;
            z = -3250;
        }
        int[] spot = null;
        double ground = 0;
        int up = 3;
        for (int i = 0; i < Terrain.Sea.values().length; i++) {
            if (PLACES[i].equals(place)) {
                spot = Terrain.findZone(Terrain.Sea.values()[i], x, z);
                up = switch (place) { case "ocean" -> 10; case "volcan" -> 30; default -> 12; };
            }
        }
        switch (place) {
            case "ilot" -> {
                Terrain.Micro best = null;
                for (Terrain.Micro m : Terrain.MICRO) if (best == null || Math.hypot(m.x() - x, m.z() - z) < Math.hypot(best.x() - x, best.z() - z)) best = m;
                spot = new int[]{best.x(), best.z() - 18};
                up = 6;
            }
            case "epave" -> {
                Shipwrecks.Wreck w = Shipwrecks.nearest(x, z);
                spot = new int[]{w.x(), w.z() - 40};
                up = 14;
            }
            case "temple" -> {
                double fromX = x, fromZ = z;
                Chart.Temple t = Chart.nearest(Chart.TEMPLES, o -> Math.hypot(o.x() - fromX, o.z() - fromZ));
                spot = new int[]{t.x(), t.z() - 52};
                up = 24;
            }
            case "squelette" -> {
                double bestD = 1e18;
                long seed = level.getSeed();
                for (int i = Math.floorDiv(x, GiantBones.SEA_CELL) - 4; i <= Math.floorDiv(x, GiantBones.SEA_CELL) + 4; i++) for (int k = Math.floorDiv(z, GiantBones.SEA_CELL) - 4; k <= Math.floorDiv(z, GiantBones.SEA_CELL) + 4; k++) {
                    GiantBones.Skeleton s = GiantBones.cell(seed, false, i, k);
                    if (s != null && Math.hypot(s.x() - x, s.z() - z) < bestD) {
                        bestD = Math.hypot(s.x() - x, s.z() - z);
                        spot = new int[]{s.x(), s.z() - 50};
                    }
                }
                up = 16;
            }
            default -> { }
        }
        if (spot == null) {
            player.sendSystemMessage(Component.literal("Rien de trouve par ici."));
            return 0;
        }
        for (int cx = (spot[0] >> 4) - 1; cx <= (spot[0] >> 4) + 1; cx++) for (int cz = (spot[1] >> 4) - 1; cz <= (spot[1] >> 4) + 1; cz++) level.getChunk(cx, cz);
        ground = Terrain.height(spot[0], spot[1]);
        player.stopRiding();
        // sur la glace, pas dedans
        double y = place.equals("icebergs") ? level.getHeight(Heightmap.Types.MOTION_BLOCKING, spot[0], spot[1]) : Math.max(ground + up, Terrain.SEA - 2);
        player.teleportTo(level, spot[0] + 0.5, y, spot[1] + 0.5, 0, 10);
        player.fallDistance = 0;
        return 1;
    }

    /** /monstre <nom> : fait apparaitre un monstre marin dans l'eau, devant soi. */
    private static int monster(ServerPlayer player, String name) {
        for (net.lecailloue.onepiece.SeaMonster.Kind kind : net.lecailloue.onepiece.SeaMonster.Kind.values()) {
            if (!kind.name().toLowerCase(java.util.Locale.ROOT).equals(name)) continue;
            ServerLevel level = player.serverLevel();
            var look = player.getLookAngle();
            double x = player.getX() + look.x * 45, z = player.getZ() + look.z * 45, y = player.getY() + 4;
            SeaMonsters.spawn(level, kind, x, y, z, player.getYRot() + 180);
            return 1;
        }
        player.sendSystemMessage(Component.literal("Monstre inconnu."));
        return 0;
    }

    private static final int PEPINIERE_X = 194, PEPINIERE_Z = 435;

    /** Mene a ce lieu de /ile (world/LivreBoss). */
    static boolean va(ServerPlayer player, String id) {
        try {
            return command(player, id) == 1;
        } catch (CommandSyntaxException e) {
            return false;
        }
    }

    static boolean existe(String id) { return Elyshimasi.lieu(id) != null || Automne.lieu(id) != null || Islands.byId(id) != null; }

    private static int command(ServerPlayer player, String id) throws CommandSyntaxException {
        ServerLevel level = player.server.getLevel(GRAND_LINE);
        if (id.equals("pepiniere") && level != null) {   // le jardin ou chaque arbre d'Elyshimasi est montre a part (tools/ile11/vegetation.py)
            Island ely = Islands.byId("1.1");
            BlockPos pos = surface(level, ely.x() + PEPINIERE_X, ely.z() + PEPINIERE_Z);
            player.stopRiding();
            player.teleportTo(level, pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0, 0);
            return 1;
        }
        Elyshimasi.Lieu lieu = Elyshimasi.lieu(id);
        if (lieu != null && level != null) {   // un quartier de la cite ou un hameau
            player.stopRiding();
            player.teleportTo(level, Town.EX + lieu.x() + 0.5, lieu.y(), Town.EZ + lieu.z() + 0.5, lieu.cap(), 0);
            return 1;
        }
        lieu = Automne.lieu(id);
        if (lieu != null && level != null) {   // un lieu de l'ile d'Automne
            player.stopRiding();
            player.teleportTo(level, Town.AX + lieu.x() + 0.5, lieu.y(), Town.AZ + lieu.z() + 0.5, lieu.cap(), 0);
            return 1;
        }
        Island island = Islands.byId(id);
        if (island == null) {
            player.sendSystemMessage(Component.translatable("onepiecemod.island.unknown"));
            return 0;
        }
        go(player, island);
        return 1;
    }

    private static final Map<UUID, String> VILLAGE = new HashMap<>();

    private static String nom(double x, double y, double z, double marge) {
        String ely = Elyshimasi.ici(x, y, z, marge);
        if (ely == null) ely = Automne.ici(x, y, z, marge);
        return ely != null ? ely : Town.village(x, z, marge);
    }

    /** Le nom d'une des villes de l'ile 0 s'affiche en grand quand on y entre ; il faut en sortir pour de bon avant de le revoir. */
    private static void village(ServerPlayer player) {
        double x = player.getX(), y = player.getY(), z = player.getZ();
        String here = nom(x, y, z, 0), before = VILLAGE.get(player.getUUID());
        if (here == null) {
            if (before != null && !before.equals(nom(x, y, z, 30))) VILLAGE.remove(player.getUUID());
            return;
        }
        if (here.equals(before)) return;
        VILLAGE.put(player.getUUID(), here);
        if (here.equals("aut_labyrinthe") && before != null && before.startsWith("aut_lab_")) return;   // en sortant d'une caverne, on est toujours dans le labyrinthe
        player.connection.send(new ClientboundSetTitlesAnimationPacket(12, 60, 24));
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable("title.onepiecemod." + here + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
        player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable("title.onepiecemod." + here).withStyle(ChatFormatting.BOLD, ChatFormatting.GOLD)));
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 30 != 0) return;
        if (player.level().dimension() != GRAND_LINE) {
            WHERE.remove(player.getUUID());
            VILLAGE.remove(player.getUUID());
            return;
        }
        int index = Terrain.islandAt(player.getX(), player.getZ());
        Integer before = WHERE.put(player.getUUID(), index);
        village(player);
        if (index < 0 || before != null && before == index) return;
        // si l'on arrive droit dans un village, c'est son nom qui reste affiche
        if (index == 0 && VILLAGE.containsKey(player.getUUID())) return;
        Island island = Islands.ALL.get(index);
        player.connection.send(new ClientboundSetTitlesAnimationPacket(10, 50, 20));
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable("onepiecemod.island.subtitle", island.id())));
        player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable("biome.onepiecemod." + island.key())));
    }

    /** Dormir sur Grand Line fait aussi passer la nuit. */
    private static void onSleep(SleepFinishedTimeEvent event) {
        if (event.getLevel() instanceof ServerLevel level && level.dimension() == GRAND_LINE) {
            level.getServer().overworld().setDayTime(event.getNewTime());
        }
    }

    private Travel() {}
}
