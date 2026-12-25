package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.minecraft.util.Mth;

/** Ce qui bouge sur un voilier, tick apres tick : les voiles, la roue, le roulis, la porte, la trappe et les cinq coffres. */
final class ShipShow {
    /** Duree des ouvertures et des fermetures, en ticks : la porte, la trappe, les coffres. */
    private static final float[] OPENS = {14, 16, 10}, CLOSES = {12, 12, 9};
    final float[] lid = new float[7], lidO = new float[7];
    final boolean[] opening = new boolean[7];
    float clock, way, wayO, cloth, clothO, wheel, wheelO, heel, heelO;
    boolean hoisting, fresh = true;
    /** La derniere image ou le jeu l'a dessine. */
    int drawn;

    void tick(ShipEntity ship) {
        clock++;
        wayO = way;
        clothO = cloth;
        wheelO = wheel;
        heelO = heel;
        hoisting = ship.sails();
        way += (Mth.clamp(Math.abs(ship.pace()) / 0.45F, 0, 1) - way) * 0.06F;
        cloth = Mth.clamp(cloth + (hoisting ? 1 / 40F : -1 / 44F), 0, 1);
        wheel += (ship.rudder() - wheel) * 0.35F;
        // il penche un peu dans les virages
        heel += (ship.turning() * 0.55F - heel) * 0.06F;
        for (int i = 0; i < lid.length; i++) {
            int kind = Math.min(i, 2);
            lidO[i] = lid[i];
            opening[i] = (ship.open() & (i < 2 ? ShipPlan.DOOR << i : ShipPlan.CHEST << (i - 2))) != 0;
            lid[i] = Mth.clamp(lid[i] + (opening[i] ? 1 / OPENS[kind] : -1 / CLOSES[kind]), 0, 1);
        }
        if (!fresh) return;
        // vu pour la premiere fois : tout est deja a sa place
        fresh = false;
        wayO = way = Math.abs(ship.pace()) > 0.1F ? 1 : 0;
        clothO = cloth = hoisting ? 1 : 0;
        for (int i = 0; i < lid.length; i++) lidO[i] = lid[i] = opening[i] ? 1 : 0;
    }
}
