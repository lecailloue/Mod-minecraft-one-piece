package net.lecailloue.onepiece.world;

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
        double south = switch (island.relief()) {
            case "marineford" -> -0.55;
            case "atoll" -> 0.74;
            case "plateau" -> 0.93;
            default -> 0.66;
        };
        int x = island.x(), z = island.z() + (int) (island.radius() * south);
        for (int ring = 0; ring <= 12; ring++) {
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
                        .suggests((context, builder) -> SharedSuggestionProvider.suggest(Islands.ALL.stream().map(Island::id), builder))
                        .executes(context -> command(context.getSource().getPlayerOrException(),
                                StringArgumentType.getString(context, "numero")))));
    }

    private static int command(ServerPlayer player, String id) throws CommandSyntaxException {
        Island island = Islands.byId(id);
        if (island == null) {
            player.sendSystemMessage(Component.translatable("onepiecemod.island.unknown"));
            return 0;
        }
        go(player, island);
        return 1;
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 30 != 0) return;
        if (player.level().dimension() != GRAND_LINE) {
            WHERE.remove(player.getUUID());
            return;
        }
        int index = Terrain.islandAt(player.getX(), player.getZ());
        Integer before = WHERE.put(player.getUUID(), index);
        if (index < 0 || before != null && before == index) return;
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
