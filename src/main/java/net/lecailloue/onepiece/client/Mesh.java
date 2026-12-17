package net.lecailloue.onepiece.client;

import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.Random;

/**
 * Un modele 3D fait de triangles. Presque toutes les formes sont des sections (anneaux de points) reliees entre
 * elles : spheres, cones, tubes courbes, cornes, lames, vagues.
 */
public final class Mesh {
    /** Par sommet : position (3), normale (3), texture (2). Trois sommets par triangle. */
    final float[] data;

    private Mesh(float[] data) { this.data = data; }

    /**
     * Relie des anneaux de meme taille. L'exterieur est du bon cote quand les points tournent dans le sens
     * direct autour de la direction qui va d'un anneau au suivant.
     *
     * @param facets true : facettes nettes (metal, lames) ; false : surface lisse
     */
    static Mesh loft(Vector3f[][] rings, boolean facets, float uRepeat, float vRepeat) {
        return loft(rings, facets, uRepeat, vRepeat, false);
    }

    /** Des anneaux relies en boucle fermee : le dernier rejoint le premier, l'ombre y est continue. */
    static Mesh loop(Vector3f[][] rings, float uRepeat, float vRepeat) {
        return loft(rings, false, uRepeat, vRepeat, true);
    }

    private static Mesh loft(Vector3f[][] rings, boolean facets, float uRepeat, float vRepeat, boolean closed) {
        int count = rings.length, around = rings[0].length;
        Vector3f[][] smooth = new Vector3f[count][around];
        for (Vector3f[] ring : smooth) for (int k = 0; k < around; k++) ring[k] = new Vector3f();
        int bands = closed ? count : count - 1;
        int quads = bands * around;
        int[][][] triangles = new int[quads * 2][][];
        for (int i = 0, t = 0; i < bands; i++) {
            for (int k = 0; k < around; k++) {
                // k + 1 peut valoir "around" : le point est le meme, mais la texture continue
                int[] a = {i, k}, b = {i, k + 1}, c = {i + 1, k + 1}, d = {i + 1, k};
                triangles[t++] = new int[][]{a, b, c};
                triangles[t++] = new int[][]{a, c, d};
            }
        }
        Vector3f[] face = new Vector3f[triangles.length];
        for (int t = 0; t < triangles.length; t++) {
            int[][] tri = triangles[t];
            Vector3f a = rings[tri[0][0] % count][tri[0][1] % around];
            face[t] = new Vector3f(rings[tri[1][0] % count][tri[1][1] % around]).sub(a)
                    .cross(new Vector3f(rings[tri[2][0] % count][tri[2][1] % around]).sub(a));
            for (int[] at : tri) smooth[at[0] % count][at[1] % around].add(face[t]);
        }
        float[] data = new float[triangles.length * 3 * 8];
        int n = 0;
        for (int t = 0; t < triangles.length; t++) {
            for (int[] at : triangles[t]) {
                Vector3f p = rings[at[0] % count][at[1] % around];
                Vector3f normal = new Vector3f(facets ? face[t] : smooth[at[0] % count][at[1] % around]);
                if (normal.lengthSquared() < 1.0E-12F) normal.set(0, 1, 0);
                normal.normalize();
                data[n++] = p.x;
                data[n++] = p.y;
                data[n++] = p.z;
                data[n++] = normal.x;
                data[n++] = normal.y;
                data[n++] = normal.z;
                data[n++] = at[1] * uRepeat / around;
                data[n++] = at[0] * vRepeat / bands;
            }
        }
        return new Mesh(data);
    }

    /** Un tube qui suit un chemin, avec son rayon en chaque point. Les bouts sont fermes. */
    static Mesh tube(Vector3f[] path, float[] radius, int sides, boolean facets) {
        return tube(path, radius, sides, facets, 0, 0);
    }

    /** Un tube de pate coulante : sa surface ondule, et bouge quand "phase" avance. */
    static Mesh goo(Vector3f[] path, float[] radius, int sides, float wobble, float phase) {
        return tube(path, radius, sides, false, wobble, phase);
    }

    private static Mesh tube(Vector3f[] path, float[] radius, int sides, boolean facets, float wobble, float phase) {
        int points = path.length;
        Vector3f[][] rings = new Vector3f[points + 2][sides];
        Vector3f side = null;
        float length = 0;
        for (int i = 0; i < points; i++) {
            Vector3f tangent = new Vector3f(path[Math.min(points - 1, i + 1)]).sub(path[Math.max(0, i - 1)]);
            if (tangent.lengthSquared() < 1.0E-10F) tangent.set(0, 0, 1);
            tangent.normalize();
            if (side == null) {
                side = Math.abs(tangent.y) < 0.9F ? new Vector3f(0, 1, 0) : new Vector3f(1, 0, 0);
            }
            // le repere suit la courbe sans se vriller
            side = new Vector3f(side).sub(new Vector3f(tangent).mul(side.dot(tangent)));
            if (side.lengthSquared() < 1.0E-8F) side = Math.abs(tangent.x) < 0.9F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0);
            side.normalize();
            Vector3f other = new Vector3f(tangent).cross(side);
            if (i > 0) length += path[i].distance(path[i - 1]);
            for (int k = 0; k < sides; k++) {
                float a = k * Mth.TWO_PI / sides;
                float r = radius[i] * (1 + wobble * (0.6F * Mth.sin(2 * a + length * 6 + phase)
                        + 0.4F * Mth.sin(3 * a - length * 11 - phase * 1.4F)));
                rings[i + 1][k] = new Vector3f(path[i])
                        .add(new Vector3f(side).mul(Mth.cos(a) * r))
                        .add(new Vector3f(other).mul(Mth.sin(a) * r));
            }
        }
        for (int k = 0; k < sides; k++) {
            rings[0][k] = new Vector3f(path[0]);
            rings[points + 1][k] = new Vector3f(path[points - 1]);
        }
        return loft(rings, facets, 1, Math.max(1, length));
    }

    /** Tube droit ou effile entre deux points. */
    static Mesh cone(Vector3f from, Vector3f to, float fromRadius, float toRadius, int sides, boolean facets) {
        return tube(new Vector3f[]{from, to}, new float[]{fromRadius, toRadius}, sides, facets);
    }

    /** Une courbe de Bezier a trois points, pour les cornes, les bras et les flammes. */
    static Vector3f[] curve(Vector3f a, Vector3f b, Vector3f c, int steps) {
        Vector3f[] path = new Vector3f[steps + 1];
        for (int i = 0; i <= steps; i++) {
            float t = i / (float) steps, s = 1 - t;
            path[i] = new Vector3f(a).mul(s * s).add(new Vector3f(b).mul(2 * s * t)).add(new Vector3f(c).mul(t * t));
        }
        return path;
    }

    /** Des rayons qui vont d'une valeur a une autre le long d'un chemin. */
    static float[] taper(int points, float from, float to) {
        float[] radius = new float[points];
        for (int i = 0; i < points; i++) radius[i] = Mth.lerp(i / (float) (points - 1), from, to);
        return radius;
    }

    /** Une corne, une griffe, une meche de flamme : courbe et pointue. */
    static Mesh horn(Vector3f a, Vector3f b, Vector3f c, float radius, int sides) {
        return tube(curve(a, b, c, 10), taper(11, radius, 0), sides, false);
    }

    /** Un anneau epais dans le plan XY, face a +z. */
    static Mesh torus(float radius, float thickness, int pieces, int sides) {
        Vector3f[][] rings = new Vector3f[pieces + 1][sides];
        for (int i = 0; i <= pieces; i++) {
            float a = i * Mth.TWO_PI / pieces;
            for (int k = 0; k < sides; k++) {
                float b = -k * Mth.TWO_PI / sides;
                float r = radius + Mth.cos(b) * thickness;
                rings[i][k] = new Vector3f(Mth.cos(a) * r, Mth.sin(a) * r, Mth.sin(b) * thickness);
            }
        }
        return loft(rings, false, 1, Math.max(1, Math.round(radius * 6)));
    }

    /**
     * Une boule : etiree, et bosselee si "rough" est positif.
     *
     * @param detail nombre de tranches ; avec des facettes et peu de tranches on obtient un eclat
     */
    static Mesh ball(float rx, float ry, float rz, int detail, float rough, int seed, boolean facets) {
        Random random = new Random(seed);
        int around = detail * 2;
        Vector3f[][] rings = new Vector3f[detail + 1][around];
        for (int i = 0; i <= detail; i++) {
            float lat = -Mth.HALF_PI + Mth.PI * i / detail;
            float pole = 1 + (random.nextFloat() * 2 - 1) * rough;
            for (int k = 0; k < around; k++) {
                float lon = -k * Mth.TWO_PI / around;
                float r = i == 0 || i == detail ? pole : 1 + (random.nextFloat() * 2 - 1) * rough;
                rings[i][k] = new Vector3f(Mth.cos(lat) * Mth.cos(lon) * rx * r, Mth.sin(lat) * ry * r,
                        Mth.cos(lat) * Mth.sin(lon) * rz * r);
            }
        }
        return loft(rings, facets, 2, 1);
    }

    /** Une masse molle et bosselee, qui remue quand "phase" avance. */
    static Mesh lump(float rx, float ry, float rz, float amount, float phase) {
        int detail = 12, around = 22;
        Vector3f[][] rings = new Vector3f[detail + 1][around];
        for (int i = 0; i <= detail; i++) {
            float lat = -Mth.HALF_PI + Mth.PI * i / detail;
            for (int k = 0; k < around; k++) {
                float lon = -k * Mth.TWO_PI / around;
                float r = 1 + amount * Mth.cos(lat) * (0.6F * Mth.sin(3 * lon + 2 * lat + phase)
                        + 0.5F * Mth.sin(5 * lon - 4 * lat - phase * 1.4F));
                rings[i][k] = new Vector3f(Mth.cos(lat) * Mth.cos(lon) * rx * r, Mth.sin(lat) * ry * r,
                        Mth.cos(lat) * Mth.sin(lon) * rz * r);
            }
        }
        return loft(rings, false, 2, 1);
    }

    /**
     * Une lame : section en losange, donc un tranchant de chaque cote.
     *
     * @param flat  la direction perpendiculaire au plat de la lame
     * @param width demi-largeur en chaque point (0 pour une pointe)
     */
    static Mesh blade(Vector3f[] path, float[] width, Vector3f flat, float thickness) {
        int points = path.length;
        Vector3f[][] rings = new Vector3f[points][4];
        for (int i = 0; i < points; i++) {
            Vector3f tangent = new Vector3f(path[Math.min(points - 1, i + 1)]).sub(path[Math.max(0, i - 1)]).normalize();
            Vector3f up = new Vector3f(flat).sub(new Vector3f(tangent).mul(flat.dot(tangent))).normalize();
            Vector3f edge = new Vector3f(up).cross(tangent).normalize();
            float thick = width[i] <= 0 ? 0 : thickness / 2;
            rings[i][0] = new Vector3f(path[i]).add(new Vector3f(edge).mul(width[i]));
            rings[i][1] = new Vector3f(path[i]).add(new Vector3f(up).mul(thick));
            rings[i][2] = new Vector3f(path[i]).sub(new Vector3f(edge).mul(width[i]));
            rings[i][3] = new Vector3f(path[i]).sub(new Vector3f(up).mul(thick));
        }
        return loft(rings, true, 2, 2);
    }

    /** Une lame courbe en feuille : large au milieu, pointue au bout. */
    static Mesh leaf(Vector3f a, Vector3f b, Vector3f c, float width, Vector3f flat, float thickness) {
        Vector3f[] path = curve(a, b, c, 10);
        float[] widths = new float[path.length];
        for (int i = 0; i < widths.length; i++) {
            float t = i / (float) (widths.length - 1);
            widths[i] = width * Mth.sin(Mth.PI * (0.12F + 0.88F * t));
        }
        widths[widths.length - 1] = 0;
        return blade(path, widths, flat, thickness);
    }

    /** Le meme modele, deplace. */
    Mesh moved(float x, float y, float z) {
        float[] copy = data.clone();
        for (int i = 0; i < copy.length; i += 8) {
            copy[i] += x;
            copy[i + 1] += y;
            copy[i + 2] += z;
        }
        return new Mesh(copy);
    }

    static Vector3f v(float x, float y, float z) { return new Vector3f(x, y, z); }
}
