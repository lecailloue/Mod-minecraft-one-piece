package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ship.ShipEntity;
import net.minecraft.util.Mth;

/** Ce qui bouge sur un bateau, tick apres tick : les voiles, la roue, le roulis, les machines, les portes et les coffres. */
final class ShipShow {
    /** D'abord les portes et les trappes, puis les coffres : ouverts a combien, et le nom de leur animation. */
    final float[] lid, lidO;
    final boolean[] opening;
    final ZoanModel.Anim[] opens, closes;
    float clock, steam, steamO, way, wayO, cloth, clothO, wheel, wheelO, heel, heelO;
    boolean hoisting, fresh = true;
    /** La derniere image ou le jeu l'a dessine, et ou un shader a dessine son ombre. */
    int drawn, cast;

    ShipShow(ShipEntity ship) {
        ZoanModel model = ShipRenderer.model(ship);
        int doors = ship.plan.doors.length, n = doors + ship.plan.chests.length;
        lid = new float[n];
        lidO = new float[n];
        opening = new boolean[n];
        opens = new ZoanModel.Anim[n];
        closes = new ZoanModel.Anim[n];
        for (int i = 0; i < n; i++) {
            String name = i < doors ? ship.plan.doorNames[i] : "chest_" + (i - doors + 1);
            opens[i] = model.anims.get(name + "_open");
            closes[i] = model.anims.get(name + "_close");
        }
    }

    void tick(ShipEntity ship) {
        clock++;
        steamO = steam;
        wayO = way;
        clothO = cloth;
        wheelO = wheel;
        heelO = heel;
        hoisting = ship.sails();
        way += (Mth.clamp(Math.abs(ship.pace()) / 0.45F, 0, 1) - way) * 0.06F;
        steam += way;
        cloth = Mth.clamp(cloth + (hoisting ? 1 / 40F : -1 / 44F), 0, 1);
        wheel += (ship.rudder() - wheel) * 0.35F;
        // il penche un peu dans les virages
        heel += (ship.turning() * 0.55F - heel) * 0.06F;
        for (int i = 0, doors = ship.plan.doors.length; i < lid.length; i++) {
            lidO[i] = lid[i];
            opening[i] = i < doors ? (ship.open() >> i & 1) != 0 : ship.lid(i - doors);
            lid[i] = Mth.clamp(lid[i] + (opening[i] ? 1 / (20 * opens[i].length) : -1 / (20 * closes[i].length)), 0, 1);
        }
        if (!fresh) return;
        // vu pour la premiere fois : tout est deja a sa place
        fresh = false;
        wayO = way = Math.abs(ship.pace()) > 0.1F ? 1 : 0;
        clothO = cloth = hoisting ? 1 : 0;
        for (int i = 0; i < lid.length; i++) lidO[i] = lid[i] = opening[i] ? 1 : 0;
    }
}
