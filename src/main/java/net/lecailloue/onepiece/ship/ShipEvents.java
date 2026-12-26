package net.lecailloue.onepiece.ship;

import java.util.UUID;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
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
        NeoForge.EVENT_BUS.addListener(ShipEvents::stowaway);
        NeoForge.EVENT_BUS.addListener(ShipEvents::lost);
        NeoForge.EVENT_BUS.addListener(ShipEvents::shield);
        NeoForge.EVENT_BUS.addListener(ShipGear::study);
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
        int berth = Integer.parseInt(w[1]);
        ShipLog.Place place = ShipLog.of(player.server).find(id);
        ServerLevel level = place == null ? null : player.server.getLevel(place.world());
        if (level == null) {
            player.setData(OnePieceMod.SHIP_BED, "");
            player.sendSystemMessage(Component.translatable("onepiecemod.voilier.perdu"));
            return;
        }
        double[] at = ShipPlan.of(place.kind()).sleepers[berth];
        Vec3 to = level.getEntity(id) instanceof ShipEntity ship ? ship.toWorld(at[6], at[7], at[8])
                : ShipEntity.toWorld(place.x(), place.y(), place.z(), place.yaw(), at[6], at[7], at[8]);
        player.setData(OnePieceMod.SHIP_PLACE, id + " " + at[6] + " " + at[7] + " " + at[8]);
        event.setDimensionTransition(new DimensionTransition(level, to, Vec3.ZERO, place.yaw(), 0, DimensionTransition.DO_NOTHING));
    }

    /** Sous le niveau de la mer, le jeu prend la cale pour de l'eau : ni poisson, ni noye, ni monstre marin n'y apparait. */
    private static void stowaway(FinalizeSpawnEvent event) {
        MobSpawnType how = event.getSpawnType();
        if (how != MobSpawnType.NATURAL && how != MobSpawnType.CHUNK_GENERATION && how != MobSpawnType.STRUCTURE && how != MobSpawnType.REINFORCEMENT) return;
        for (ShipEntity ship : ShipDeck.fleet(event.getLevel().getLevel())) {
            if (ship.isRemoved() || ship.level() != event.getLevel().getLevel()) continue;
            Vec3 at = ship.toLocal(new Vec3(event.getX(), event.getY(), event.getZ()));
            if (at.y < ship.plan.deck && ship.plan.aboard(at.x, Math.max(0.5, at.y), at.z) && at.y > -1) event.setSpawnCancelled(true);
        }
    }

    /** Un monstre ne voit pas a travers la brume du Corbeau : il ne peut prendre pour cible personne a son bord, sauf s'il y est lui-meme. */
    private static void lost(LivingChangeTargetEvent event) {
        if (!(event.getNewAboutToBeSetTarget() instanceof ServerPlayer player)) return;
        ShipEntity ship = ShipDeck.of(player);
        if (ship != null && ship.state(ShipGear.CLOAK) && !ship.gear.stowed(event.getEntity())) event.setCanceled(true);
    }

    /** Dans une capsule de plongee, c'est la coque qui prend les coups. */
    private static void shield(LivingIncomingDamageEvent event) {
        if (!(event.getEntity().getVehicle() instanceof Capsule pod) || pod.hull() <= 0 || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
        event.setCanceled(true);
        pod.hurt(event.getSource(), event.getAmount());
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
