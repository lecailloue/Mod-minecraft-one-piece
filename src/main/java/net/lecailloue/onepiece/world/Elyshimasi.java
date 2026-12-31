package net.lecailloue.onepiece.world;

import java.util.List;

/** Les lieux d'Elyshimasi (ile 1.1) : ou mene /ile, et le nom qui s'affiche quand on y entre. Reperes de tools/ile11 : le milieu de l'ile est 0, 0. */
final class Elyshimasi {
    /** cle : le nom tape et la cle de traduction ; y : la hauteur des pieds ; rayon : 0 = pas de titre a l'arrivee ; cap : vers ou l'on regarde. */
    record Lieu(String cle, int x, int y, int z, int rayon, float cap) {}

    static final List<Lieu> LIEUX = List.of(
            new Lieu("cite", 621, 67, 33, 0, 135), new Lieu("palais", 503, 125, 71, 0, 90), new Lieu("place_haute", 494, 119, 11, 0, 90),
            new Lieu("pont", 484, 119, -6, 0, 180), new Lieu("observatoire", 462, 141, -50, 0, 100), new Lieu("bibliotheque", 583, 84, 70, 0, 90),
            new Lieu("escalier", 560, 91, 98, 0, 90),
            new Lieu("port", 646, 66, 99, 0, -90), new Lieu("phare", 696, 66, 138, 0, -90), new Lieu("theatre", 616, 71, 172, 0, -90),
            new Lieu("marche", 634, 68, -113, 0, 180), new Lieu("temple", 603, 72, -133, 0, 90),
            new Lieu("bambous", 233, 89, 94, 58, 180), new Lieu("cerisiers", 193, 90, 316, 55, 180), new Lieu("oliviers", -413, 85, 56, 58, 180),
            new Lieu("lac", -256, 99, -127, 55, 180), new Lieu("prairie", -75, 80, 359, 58, 180), new Lieu("crique", -628, 74, 92, 52, 180),
            new Lieu("plage_sud", 325, 69, 526, 52, 180), new Lieu("plage_ouest", -248, 68, 495, 52, 180), new Lieu("lande", 469, 109, -291, 52, 180),
            new Lieu("cap", -266, 101, -463, 48, 180),
            new Lieu("plage", 646, 63, 24, 0, -90), new Lieu("lagon", -588, 64, -311, 60, -90), new Lieu("crique_blanche", 667, 65, 327, 55, 0),
            new Lieu("chantier", -327, 64, 494, 34, 180), new Lieu("embouchure", 56, 63, 649, 55, 0),
            new Lieu("ruine_temple", 326, 103, -169, 42, 180), new Lieu("parvis", -34, 141, -252, 20, 0), new Lieu("falaise", 22, 132, -238, 46, 135), new Lieu("englouti", 574, 65, 486, 46, 90),
            new Lieu("dieu", -444, 88, 198, 46, 180), new Lieu("porte_roi", -62, 113, -373, 0, 0));   // tools/ile11/ruines.py

    /** Les grottes (tools/ile11/grottes.py) : leur nom ne s'affiche que dessous. */
    static final List<Lieu> GROTTES = List.of(new Lieu("chambre_roi", -62, 113, -359, 14, 0), new Lieu("necropole", -62, 113, -392, 16, 0), new Lieu("cite_eteinte", -50, 109, -433, 36, 90),
            new Lieu("cristal", -3, 118, -362, 30, 45), new Lieu("lac_cristal", -5, 109, -430, 42, -90), new Lieu("grotte_bleue", 620, 64, 351, 27, 180),
            new Lieu("crypte", -404, 7, 759, 15, 0), new Lieu("sanctuaire", -404, 7, 691, 30, 0), new Lieu("epave", -444, 40, 634, 26, 40));   // sous la mer (tools/ile11/abysses.py)

    private Elyshimasi() {}

    static Lieu lieu(String cle) {
        for (Lieu l : LIEUX) if (l.cle.equals(cle)) return l;
        for (Lieu l : GROTTES) if (l.cle.equals(cle)) return l;
        return null;
    }

    /** Le hameau, la grotte ou la cite ou se trouve ce point du monde ; null ailleurs. */
    static String ici(double x, double y, double z, double marge) {
        x -= Town.EX;
        z -= Town.EZ;
        if (Math.abs(x) > 1000 || Math.abs(z) > 1000) return null;
        for (Lieu l : GROTTES) if (Math.abs(y - l.y) < 24 && Math.hypot(x - l.x, z - l.z) < l.rayon + marge / 3) return "ely_" + l.cle;
        if (Math.hypot((x - 570) / (150 + marge), z / (215 + marge)) < 1) return "ely_cite";
        for (Lieu l : LIEUX) if (l.rayon > 0 && Math.hypot(x - l.x, z - l.z) < l.rayon + marge) return "ely_" + l.cle;
        return null;
    }
}
