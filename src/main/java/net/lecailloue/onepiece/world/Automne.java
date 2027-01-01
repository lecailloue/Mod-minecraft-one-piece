package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.world.Elyshimasi.Lieu;

import java.util.List;

/** Les lieux de l'ile d'Automne (2.3) : ou mene /ile, et le nom qui s'affiche quand on y entre. Reperes de tools/ile23 : le milieu de l'ile est 0, 0. */
final class Automne {
    static final List<Lieu> LIEUX = List.of(
            new Lieu("ville_forte", 0, 81, 72, 0, 180), new Lieu("porte", 0, 81, 156, 0, 180), new Lieu("donjon", 0, 95, -28, 0, 180),
            new Lieu("jardin", -74, 81, 12, 0, 180), new Lieu("marche_fort", 12, 81, 80, 0, 150), new Lieu("port_automne", -6, 66, 411, 0, 180),
            new Lieu("chantier_automne", -122, 66, 411, 40, 180), new Lieu("pecheurs", 212, 68, 404, 44, 180), new Lieu("phare_automne", 366, 75, 388, 40, 0),
            new Lieu("fort_capitaine", -296, 83, 372, 46, 0), new Lieu("pont_fort", -124, 79, 226, 34, 90), new Lieu("bourg", -28, 82, 240, 44, 0),
            new Lieu("bucherons", -330, 77, 222, 40, 0), new Lieu("scierie", -182, 72, 128, 34, 100), new Lieu("lac_automne", -176, 80, -8, 0, 80),
            new Lieu("grande_chute", -124, 90, -132, 44, 150), new Lieu("vieille_mine", -88, 98, -299, 38, 180), new Lieu("pavillon_chasse", 65, 89, -285, 32, 180),
            new Lieu("vieux_chateau", 257, 99, -338, 0, -90), new Lieu("hameau_puits", 92, 104, -161, 36, 180), new Lieu("moulin_eau", 170, 87, -98, 30, 0),
            new Lieu("moulin_vent", 313, 100, -82, 34, -90), new Lieu("ferme", 323, 82, 28, 46, -90), new Lieu("ecuries", 246, 97, 134, 32, 180),
            new Lieu("vignoble", 384, 81, 193, 40, 180), new Lieu("auberge_riviere", 200, 71, 264, 40, -90), new Lieu("vigie", -436, 74, 148, 30, 0),
            new Lieu("camp_arbres", -372, 86, 8, 40, 0), new Lieu("arche", 440, 74, -330, 58, -120), new Lieu("grotte_mer", -436, 65, -84, 44, 90),
            new Lieu("crique_nord", 70, 67, -438, 46, 180), new Lieu("plage_est", 408, 64, 92, 50, -90), new Lieu("plage_ouest", -352, 65, 296, 42, 90),
            // les quatre grands repaires, et leurs salles
            new Lieu("prison", -316, 82, -95, 0, 180), new Lieu("prison_puits", -316, 85, -157, 0, 180), new Lieu("prison_arene", -316, 71, -203, 0, 180),
            new Lieu("chateau_trone", 357, 103, -331, 0, 180), new Lieu("chateau_crypte", 368, 103, -367, 0, 90), new Lieu("chateau_cour", 303, 99, -338, 0, -90), new Lieu("mine_or", -398, 92, -308, 0, 180), new Lieu("mine_caverne", -371, 79, -376, 0, 0),
            new Lieu("mine_reserve", -421, 79, -348, 0, 90), new Lieu("mine_fours", -408, 79, -332, 0, 0), new Lieu("mine_chantier", -387, 79, -332, 0, 0), new Lieu("mine_dortoir", -421, 79, -363, 0, 90), new Lieu("mine_veine", -409, 70, -327, 0, -90),
            new Lieu("arbre_colossal", 391, 88, -132, 0, -90), new Lieu("arbre_creux", 430, 88, -132, 0, -90), new Lieu("arbre_branche", 407, 121, -116, 0, 64));

    private Automne() {}

    static Lieu lieu(String cle) {
        for (Lieu l : LIEUX) if (l.cle().equals(cle)) return l;
        return null;
    }

    /** Le lieu de l'ile ou se trouve ce point du monde ; null ailleurs. */
    static String ici(double x, double z, double marge) {
        x -= Town.AX;
        z -= Town.AZ;
        if (Math.abs(x) > 700 || Math.abs(z) > 700) return null;
        if (Math.abs(x) < 118 + marge && z > -92 - marge && z < 128 + marge) return "aut_ville_forte";
        if (x > -72 - marge && x < 84 + marge && z > 345 - marge && z < 448 + marge) return "aut_port_automne";
        if (x > -346 - marge && x < -286 + marge && z > -246 - marge && z < -92 + marge) return "aut_prison";
        if (x > 254 - marge && x < 392 + marge && z > -394 - marge && z < -284 + marge) return "aut_vieux_chateau";
        if (x > -460 - marge && x < -325 + marge && z > -408 - marge && z < -302 + marge) return "aut_mine_or";
        if (Math.hypot(x - 444, z + 132) < 60 + marge) return "aut_arbre_colossal";
        for (Lieu l : LIEUX) if (l.rayon() > 0 && Math.hypot(x - l.x(), z - l.z()) < l.rayon() + marge) return "aut_" + l.cle();
        return null;
    }
}
