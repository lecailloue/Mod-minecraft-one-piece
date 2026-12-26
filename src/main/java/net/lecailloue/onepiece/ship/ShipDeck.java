package net.lecailloue.onepiece.ship;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Marcher a bord : le jeu ne connait que des boites droites, un bateau tourne. Chaque deplacement est donc ramene dans le repere du voilier, arrete par
 * ses parois, puis rendu au monde. Appele par les greffes de "mixin" : Entity, Player et LivingEntity.
 *
 * <p>Un joueur ne se cogne que chez lui : son ordinateur decide de sa place, comme pour les blocs, et la signale au serveur ({@link ShipNet.Step}). Les
 * betes et les objets se cognent sur le serveur, qui les emmene avec le bateau.
 */
public final class ShipDeck {
    /** Les voiliers a flot, cote serveur et cote client. */
    private static final List<ShipEntity> HARBOUR = new CopyOnWriteArrayList<>(), SIGHT = new CopyOnWriteArrayList<>();
    private static final ThreadLocal<ShipPlan.Step> STEP = ThreadLocal.withInitial(ShipPlan.Step::new);
    private static final ThreadLocal<Slide> SLIDE = ThreadLocal.withInitial(Slide::new);

    /** Ou se tient un joueur, d'apres son propre ordinateur. */
    record Seat(ShipEntity ship, double x, double y, double z, boolean stands, boolean climbs, int time) {}

    private static final Map<UUID, Seat> SEATS = new HashMap<>();

    /** Cote client : le bateau que je viens de toucher ; ai-je ses planches sous les pieds, une echelle en main ? */
    public static ShipEntity touched;
    public static boolean stood, grip;

    /** L'elan qui reste apres avoir glisse le long d'une paroi. */
    private static final class Slide {
        Entity who;
        double x, z;
    }

    public static List<ShipEntity> fleet(Level level) { return level.isClientSide ? SIGHT : HARBOUR; }

    static void join(ShipEntity ship) { if (!fleet(ship.level()).contains(ship)) fleet(ship.level()).add(ship); }

    static void leave(ShipEntity ship) {
        fleet(ship.level()).remove(ship);
        if (touched == ship) touched = null;
    }

    /** Cote client, en changeant de monde, les bateaux de l'ancien ne disent pas adieu. */
    public static void forget(Level now) {
        for (ShipEntity ship : SIGHT) if (ship.level() != now) SIGHT.remove(ship);
    }

    /** La partie se ferme. */
    public static void clear() {
        HARBOUR.clear();
        SEATS.clear();
    }

    static ShipPlan.Step tool() { return STEP.get(); }

    /** Ce qui reste d'un deplacement, apres les blocs, une fois les parois des voiliers rencontrees. */
    public static Vec3 collide(Entity e, Vec3 move) {
        List<ShipEntity> fleet = fleet(e.level());
        if (fleet.isEmpty() || e instanceof ShipEntity || e.getBbWidth() > 3) return move;
        if (e instanceof ServerPlayer player) {
            // il a deja choisi sa place : le serveur le sait seulement debout sur le pont
            Seat seat = seat(player);
            return seat != null && seat.stands && move.y < 0 ? new Vec3(move.x, 0, move.z) : move;
        }
        for (ShipEntity ship : fleet) if (ship.level() == e.level() && !ship.isRemoved() && ship.close(e)) move = hold(ship, e, move);
        return move;
    }

    private static Vec3 hold(ShipEntity ship, Entity e, Vec3 move) {
        double c = ship.cos(), s = ship.sin(), mx = -c * move.x - s * move.z, mz = s * move.x - c * move.z;
        Vec3 at = ship.toLocal(e.position());
        ShipPlan.Step step = STEP.get();
        ship.plan.move(at.x, at.y, at.z, e.getBbWidth() / 2, e.getBbHeight(), mx, move.y, mz, e.maxUpStep(), e.onGround(), ship.open(), step);
        if (step.floor) touch(ship, e, true);
        if (!step.stopX && !step.stopZ) return step.y == move.y ? move : new Vec3(move.x, step.y, move.z);
        Slide slide = SLIDE.get();
        Vec3 v = e.getDeltaMovement();
        double vx = step.stopX ? 0 : -c * v.x - s * v.z, vz = step.stopZ ? 0 : s * v.x - c * v.z;
        slide.who = e;
        slide.x = -c * vx + s * vz;
        slide.z = -s * vx - c * vz;
        return new Vec3(-c * step.x + s * step.z, step.y, -s * step.x - c * step.z);
    }

    /** Fin du deplacement : le jeu vient d'arreter tout elan en travers des axes du monde, on rend celui qui longe la paroi. */
    public static void moved(Entity e) {
        if (fleet(e.level()).isEmpty()) return;
        Slide slide = SLIDE.get();
        if (slide.who != e) return;
        slide.who = null;
        if (e.horizontalCollision) e.setDeltaMovement(slide.x, e.getDeltaMovement().y, slide.z);
    }

    private static void touch(ShipEntity ship, Entity e, boolean floor) {
        if (!e.level().isClientSide) ship.riders.add(e);
        else if (e instanceof Player player && player.isLocalPlayer()) {
            touched = ship;
            stood |= floor;
        }
    }

    /** Accroupi au bord : y a-t-il des planches la-dessous ? */
    public static boolean supported(Player player, double dx, double dz, float depth) {
        List<ShipEntity> fleet = fleet(player.level());
        if (fleet.isEmpty()) return false;
        if (player instanceof ServerPlayer there) {
            Seat seat = seat(there);
            return seat != null && seat.stands;
        }
        for (ShipEntity ship : fleet) {
            if (ship.level() != player.level() || !ship.close(player)) continue;
            Vec3 at = ship.toLocal(player.position().add(dx, 0, dz));
            if (ship.plan.floor(at.x, at.y, at.z, player.getBbWidth() / 2, depth, ship.open(), STEP.get())) return true;
        }
        return false;
    }

    /** Est-il a l'interieur d'une coque, sous le niveau de la mer ? Le jeu croit alors qu'il y a de l'eau : il n'y en a pas. */
    public static boolean dry(Entity e) {
        List<ShipEntity> fleet = fleet(e.level());
        if (fleet.isEmpty() || e instanceof ShipEntity) return false;
        if (e instanceof ServerPlayer player) {
            Seat seat = seat(player);
            return seat != null && seat.ship.plan.dry(seat.x, seat.y, seat.z);
        }
        for (ShipEntity ship : fleet) {
            if (ship.plan.draft < 1 || ship.level() != e.level() || !ship.close(e)) continue;
            Vec3 at = ship.toLocal(e.position());
            if (ship.plan.dry(at.x, at.y, at.z)) return true;
        }
        return false;
    }

    /** Est-il accroche a une echelle ou aux haubans ? */
    public static boolean climbing(LivingEntity e) {
        if (!(e instanceof Player player) || fleet(e.level()).isEmpty()) return false;
        if (player instanceof ServerPlayer there) {
            Seat seat = seat(there);
            return seat != null && seat.climbs;
        }
        return player.isLocalPlayer() && grip;
    }

    // ------------------------------------------------------------------ ce que le serveur sait des joueurs

    /** Un ordinateur qui se fige se tait : pendant vingt secondes au plus, le bateau garde sa place a celui qui etait a bord. */
    static final int FROZEN = 400;

    /** Et il l'emmene : sinon, en quelques secondes, il serait trop loin pour que le joueur le voie encore, et l'aurait laisse dans la mer. */
    static void haul(ShipEntity ship) {
        for (Player one : ship.level().players()) {
            Seat seat = one instanceof ServerPlayer player ? seat(player) : null;
            if (seat == null || seat.ship != ship || one.isPassenger() || one.isSleeping()) continue;
            ServerPlayer player = (ServerPlayer) one;
            if (player.server.getTickCount() - seat.time < 14) continue;
            player.setPos(ship.toWorld(seat.x, seat.y, seat.z));
            player.connection.resetPosition();
            player.serverLevel().getChunkSource().move(player);
        }
    }

    static Seat seat(ServerPlayer player) {
        Seat seat = SEATS.get(player.getUUID());
        if (seat == null) return null;
        if (seat.ship.isRemoved() || seat.ship.level() != player.level() || player.server.getTickCount() - seat.time > FROZEN) {
            SEATS.remove(player.getUUID());
            return null;
        }
        return seat;
    }

    static void sit(ServerPlayer player, ShipEntity ship, double x, double y, double z, boolean stands, boolean climbs) {
        SEATS.put(player.getUUID(), new Seat(ship, x, y, z, stands, climbs, player.server.getTickCount()));
    }

    static void rise(ServerPlayer player) { SEATS.remove(player.getUUID()); }

    /** Le voilier ou se trouve ce joueur, ou "null". */
    public static ShipEntity of(ServerPlayer player) {
        Seat seat = seat(player);
        return seat == null ? null : seat.ship;
    }

    /** Un joueur a bord dit etre la : c'est bien la que son bateau l'a emmene, meme s'il a l'air d'avoir fait un bond. */
    public static boolean carried(ServerPlayer player, double x, double y, double z) {
        Seat seat = seat(player);
        return seat != null && seat.ship.holds(x, y, z);
    }

    private ShipDeck() {}
}
