package net.lecailloue.onepiece.client;

import java.util.ArrayList;
import java.util.List;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipGear;
import net.minecraft.util.Mth;

/** Ce qui bouge sur un bateau, tick apres tick : les voiles, la roue, le roulis, les machines, les portes, les coffres et les engins. */
final class ShipShow {
    /** Les engins qui bougent : leur nom dans le plan, l'etat qui les commande, et leurs deux animations, a l'aller et au retour. */
    private static final Object[][] GEARS = {{"terrasse", ShipGear.TERRACE, "terrace_close", "terrace_open"}, {"ancre", ShipGear.ANCHOR, "anchor_down", "anchor_up"},
            {"canot", ShipGear.CANOE, "canoe_down", "canoe_up"}, {"grue", ShipGear.ARM, "crane_swing", "crane_swing_back"}, {"grue", ShipGear.HOOK, "crane_lower", "crane_raise"}};
    /** D'abord les portes et les trappes, puis les coffres, puis les engins : ouverts a combien, et leurs animations. */
    final float[] lid, lidO;
    private final int[] state;
    /** Le canot, dans cette liste, ou -1. */
    int canoe = -1;
    /** Le claquement des pinces : ou il en est, en ticks, ou -1. */
    float clap = -1;
    private int claps;
    final boolean[] opening;
    final ZoanModel.Anim[] opens, closes;
    float clock, steam, steamO, way, wayO, cloth, clothO, wheel, wheelO, heel, heelO;
    boolean hoisting, fresh = true;
    /** La derniere image ou le jeu l'a dessine, et ou un shader a dessine son ombre. */
    int drawn, cast;

    ShipShow(ShipEntity ship) {
        ZoanModel model = ShipRenderer.model(ship);
        List<Object[]> gears = new ArrayList<>();
        for (Object[] gear : GEARS) if (List.of(ship.plan.gearNames).contains(gear[0])) gears.add(gear);
        int doors = ship.plan.doors.length, chests = doors + ship.plan.chests.length, n = chests + gears.size();
        state = new int[n];
        lid = new float[n];
        lidO = new float[n];
        opening = new boolean[n];
        opens = new ZoanModel.Anim[n];
        closes = new ZoanModel.Anim[n];
        for (int i = 0; i < n; i++) {
            String name = i < doors ? ship.plan.doorNames[i] : "chest_" + (i - doors + 1);
            Object[] gear = i < chests ? null : gears.get(i - chests);
            state[i] = i < doors ? i : i < chests ? -1 : (int) gear[1];
            opens[i] = model.anims.get(gear == null ? name + "_open" : (String) gear[2]);
            closes[i] = model.anims.get(gear == null ? name + "_close" : (String) gear[3]);
            if (state[i] == ShipGear.CANOE) canoe = i;
        }
        claps = ship.claps();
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
            opening[i] = state[i] < 0 ? ship.lid(i - doors) : ship.state(state[i]);
            lid[i] = Mth.clamp(lid[i] + (opening[i] ? 1 / (20 * opens[i].length) : -1 / (20 * closes[i].length)), 0, 1);
        }
        if (clap >= 0 && ++clap > 36) clap = -1;
        if (claps != ship.claps()) clap = 0;
        claps = ship.claps();
        if (!fresh) return;
        // vu pour la premiere fois : tout est deja a sa place
        fresh = false;
        wayO = way = Math.abs(ship.pace()) > 0.1F ? 1 : 0;
        clothO = cloth = hoisting ? 1 : 0;
        for (int i = 0; i < lid.length; i++) lidO[i] = lid[i] = opening[i] ? 1 : 0;
    }
}
