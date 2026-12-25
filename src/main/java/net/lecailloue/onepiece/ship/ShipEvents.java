package net.lecailloue.onepiece.ship;

import java.util.UUID;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.CanContinueSleepingEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerRespawnPositionEvent;
import net.neoforged.neoforge.event.entity.player.PlayerSetSpawnEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/** Dormir, renaitre et revenir a bord. */
public final class ShipEvents {
    public static void init() {
        NeoForge.EVENT_BUS.addListener(ShipEvents::dream);
        NeoForge.EVENT_BUS.addListener(ShipEvents::home);
        NeoForge.EVENT_BUS.addListener(ShipEvents::otherBed);
        NeoForge.EVENT_BUS.addListener(ShipEvents::away);
        NeoForge.EVENT_BUS.addListener(ShipEvents::back);
        NeoForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> ShipDeck.clear());
    }

    /** Une couchette n'est pas un bloc : le jeu croirait que le lit a disparu. */
    private static void dream(CanContinueSleepingEvent event) {
        if (event.getProblem() != Player.BedSleepingProblem.NOT_POSSIBLE_HERE || !(event.getEntity() instanceof Player player)) return;
        for (ShipEntity ship : ShipDeck.fleet(player.level())) if (!ship.isRemoved() && ship.berth(player) >= 0) event.setContinueSleeping(true);
    }

    /** Il renait dans sa couchette, ou que soit alle le bateau. */
    private static void home(PlayerRespawnPositionEvent event) {
        if (event.isFromEndFight() || !(event.getEntity() instanceof ServerPlayer player)) return;
        String[] w = player.getData(OnePieceMod.SHIP_BED).split(" ");
        if (w.length != 2) return;
        UUID id = UUID.fromString(w[0]);
        double[] at = ShipPlan.BERTHS_AT[Integer.parseInt(w[1])];
        ShipLog.Place place = ShipLog.of(player.server).find(id);
        ServerLevel level = place == null ? null : player.server.getLevel(place.world());
        if (level == null) {
            player.setData(OnePieceMod.SHIP_BED, "");
            player.sendSystemMessage(Component.translatable("onepiecemod.voilier.perdu"));
            return;
        }
        Vec3 to = level.getEntity(id) instanceof ShipEntity ship ? ship.toWorld(at[3], at[4], at[5])
                : ShipEntity.toWorld(place.x(), place.y(), place.z(), place.yaw(), at[3], at[4], at[5]);
        player.setData(OnePieceMod.SHIP_PLACE, id + " " + at[3] + " " + at[4] + " " + at[5]);
        event.setDimensionTransition(new DimensionTransition(level, to, Vec3.ZERO, place.yaw(), 0, DimensionTransition.DO_NOTHING));
    }

    /** Il a dormi dans un lit a terre : c'est la qu'il renaitra. */
    private static void otherBed(PlayerSetSpawnEvent event) {
        if (event.getNewSpawn() != null && event.getEntity() instanceof ServerPlayer player) player.setData(OnePieceMod.SHIP_BED, "");
    }

    private static void away(PlayerEvent.PlayerLoggedOutEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        ShipDeck.Seat seat = ShipDeck.seat(player);
        player.setData(OnePieceMod.SHIP_PLACE, seat == null ? "" : seat.ship().getUUID() + " " + seat.x() + " " + seat.y() + " " + seat.z());
        ShipDeck.rise(player);
    }

    /** Le bateau est parti sans lui : il le rejoint. */
    private static void back(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        String[] w = player.getData(OnePieceMod.SHIP_PLACE).split(" ");
        if (w.length != 4) return;
        ShipLog.Place place = ShipLog.of(player.server).find(UUID.fromString(w[0]));
        if (place == null || place.world() != player.level().dimension()) {
            player.setData(OnePieceMod.SHIP_PLACE, "");
            return;
        }
        Vec3 to = ShipEntity.toWorld(place.x(), place.y(), place.z(), place.yaw(), Double.parseDouble(w[1]), Double.parseDouble(w[2]), Double.parseDouble(w[3]));
        if (player.distanceToSqr(to) > 100) player.teleportTo(to.x, to.y, to.z);
    }

    private ShipEvents() {}
}
