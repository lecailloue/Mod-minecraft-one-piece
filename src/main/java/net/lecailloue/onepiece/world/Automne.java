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
            // le labyrinthe de grottes, sous la mine (tools/ile23/labyrinthe.py)
            new Lieu("labyrinthe", -350, 79, -359, 0, -90), new Lieu("labyrinthe_jour", -305, 79, -297, 0, 141), new Lieu("labyrinthe_camp", -213, 81, -350, 0, 90), new Lieu("labyrinthe_cascade", -226, 81, -290, 0, 162),
            new Lieu("labyrinthe_champignons", -388, 58, -286, 0, 0), new Lieu("labyrinthe_monstre", -239, 58, -282, 0, 173), new Lieu("labyrinthe_nid", -232, 59, -374, 0, 0), new Lieu("labyrinthe_lac", -324, 38, -279, 0, -170),
            new Lieu("labyrinthe_geode", -232, 38, -344, 0, 0), new Lieu("labyrinthe_sanctuaire", -396, 37, -332, 0, 180), new Lieu("labyrinthe_fournaise", -246, 18, -308, 0, 158), new Lieu("labyrinthe_coeur", -342, 18, -344, 0, 90),
            new Lieu("arbre_colossal", 391, 88, -132, 0, -90), new Lieu("arbre_creux", 430, 88, -132, 0, -90), new Lieu("arbre_branche", 407, 121, -116, 0, 64), new Lieu("arbre_galerie", 434, 98, -129, 0, -90), new Lieu("arbre_nid", 441, 134, -134, 0, 60));

    /** Les grandes cavernes du labyrinthe, celles qui ont un nom. */
    private record Grotte(String cle, int x, int y, int z, int rayon) {}

    private static final List<Grotte> GROTTES = List.of(new Grotte("jour", -309, 78, -302, 9), new Grotte("camp", -214, 80, -350, 8), new Grotte("cascade", -228, 80, -296, 10), new Grotte("champignons", -388, 57, -286, 13),
            new Grotte("monstre", -240, 57, -290, 14), new Grotte("nid", -232, 58, -374, 9), new Grotte("lac", -322, 37, -290, 18), new Grotte("geode", -232, 37, -344, 11), new Grotte("sanctuaire", -396, 36, -336, 13),
            new Grotte("fournaise", -250, 17, -318, 15), new Grotte("coeur", -350, 17, -344, 12));

    private Automne() {}

    static Lieu lieu(String cle) {
        for (Lieu l : LIEUX) if (l.cle().equals(cle)) return l;
        return null;
    }

    /** Le lieu de l'ile ou se trouve ce point du monde ; null ailleurs. */
    static String ici(double x, double y, double z, double marge) {
        x -= Town.AX;
        z -= Town.AZ;
        if (Math.abs(x) > 700 || Math.abs(z) > 700) return null;
        if (y < 66 && x > -440 && x < -190 && z > -406 && z < -248 || y < 93 && x > -331 && x < -190 && z > -406 && z < -248) {
            for (Grotte g : GROTTES) if (Math.hypot(x - g.x, z - g.z) < g.rayon + marge / 4 && y > g.y - 4 && y < g.y + 14) return "aut_lab_" + g.cle;
            return "aut_labyrinthe";
        }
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
