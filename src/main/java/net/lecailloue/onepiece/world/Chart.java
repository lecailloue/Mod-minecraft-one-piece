package net.lecailloue.onepiece.world;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * La carte de Grand Line, dessinee par le joueur : les petites iles, les epaves, les temples, les volcans sous-marins, les champs d'icebergs et le
 * bord du monde. Tout est au meme endroit dans toutes les parties. Le fichier est ecrit par tools/carte.py.
 */
public final class Chart {
    public record Point(int x, int z) {}

    /** Un temple englouti : sa forme (TempleDesigns), sa place et ses quarts de tour. */
    public record Temple(int index, String design, int x, int z, int rot) {}

    /** Un volcan sous la mer : le rayon de sa base et la hauteur du bord de son cratere. */
    public record Volcano(int index, int x, int z, int radius, int top) {}

    /** Un champ d'icebergs : un anneau autour d'une ile, de "inner" a "outer" blocs de son milieu. */
    public record Ice(int x, int z, int inner, int outer) {}

    public static final List<Point> ISLETS = new ArrayList<>(), WRECKS = new ArrayList<>();
    public static final List<Temple> TEMPLES = new ArrayList<>();
    public static final List<Volcano> VOLCANOES = new ArrayList<>();
    public static final List<Ice> ICE = new ArrayList<>();
    /** Le bord du monde : ouest, est, nord, sud. */
    public static final int[] EDGE = new int[4];

    static {
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Objects.requireNonNull(Chart.class.getResourceAsStream("/onepiece_carte.txt")), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] w = line.split(" ");
                switch (w[0]) {
                    case "bord" -> { for (int i = 0; i < 4; i++) EDGE[i] = Integer.parseInt(w[i + 1]); }
                    case "ilot" -> ISLETS.add(new Point(n(w, 1), n(w, 2)));
                    case "epave" -> WRECKS.add(new Point(n(w, 1), n(w, 2)));
                    case "temple" -> TEMPLES.add(new Temple(TEMPLES.size(), w[1], n(w, 2), n(w, 3), n(w, 4)));
                    case "volcan" -> VOLCANOES.add(new Volcano(VOLCANOES.size(), n(w, 1), n(w, 2), n(w, 3), n(w, 4)));
                    case "glace" -> ICE.add(new Ice(n(w, 1), n(w, 2), n(w, 3), n(w, 4)));
                    default -> { }
                }
            }
        } catch (IOException e) {
            throw new UncheckedIOException("carte de Grand Line illisible", e);
        }
    }

    private static int n(String[] words, int i) { return Integer.parseInt(words[i]); }

    /** Quelque chose de la carte est deja ici, a moins de "margin" blocs : le hasard (squelettes, tonneaux) n'y pose rien. */
    public static boolean taken(double x, double z, int margin) {
        for (Point p : WRECKS) if (Math.abs(p.x() - x) < margin + 40 && Math.abs(p.z() - z) < margin + 40) return true;
        for (Temple t : TEMPLES) if (Math.abs(t.x() - x) < margin + 45 && Math.abs(t.z() - z) < margin + 45) return true;
        for (Volcano v : VOLCANOES) if (Math.hypot(v.x() - x, v.z() - z) < margin + v.radius() * 1.2) return true;
        return false;
    }

    /** Le plus proche de cette liste. */
    public static <T> T nearest(List<T> all, java.util.function.ToDoubleFunction<T> distance) {
        T best = null;
        for (T one : all) if (best == null || distance.applyAsDouble(one) < distance.applyAsDouble(best)) best = one;
        return best;
    }

    private Chart() {}
}
