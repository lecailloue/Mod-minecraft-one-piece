package net.lecailloue.onepiece.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.resources.ResourceLocation;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * Un modele Blockbench de leopard (os + cubes en box UV), converti par tools/bbconvert.py. Les coordonnees sont
 * celles de Blockbench : l'avant est du cote -Z, la droite de la creature du cote +X, le haut vers +Y, une
 * unite = un seizieme de bloc.
 */
final class LeoModel {
    private static final Map<String, LeoModel> CACHE = new HashMap<>();
    /** Pour chaque face (nord, sud, est, ouest, haut, bas) : trois coins (dx,dy,dz) = sommet 0, +s, +t, comme Blockbench. */
    static final int[][][] CORNER = {
            {{1, 1, 0}, {0, 1, 0}, {1, 0, 0}},
            {{0, 1, 1}, {1, 1, 1}, {0, 0, 1}},
            {{1, 1, 1}, {1, 1, 0}, {1, 0, 1}},
            {{0, 1, 0}, {0, 1, 1}, {0, 0, 0}},
            {{0, 1, 0}, {1, 1, 0}, {0, 1, 1}},
            {{0, 0, 1}, {1, 0, 1}, {0, 0, 0}}};
    private static final int[][] NORMAL = {{0, 0, -1}, {0, 0, 1}, {1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}};

    final ResourceLocation texture;
    final String[] boneName;
    final int[] parent;
    final float[][] pivot, rest;
    /** Pour chaque cube : l'os, les coins, le pivot et la rotation propres, les rectangles UV en texels. */
    final int[] cubeBone;
    final float[][] from, to, origin, turn;
    final float[][][] uv;
    final float width, height, yoff;
    final Map<String, Integer> index = new HashMap<>();
    /** Les cubes de chaque os. */
    final int[][] cubesOf;
    final int[][] children;

    private LeoModel(String name) {
        JsonObject json = null;
        try (InputStream in = LeoModel.class.getResourceAsStream("/assets/onepiecemod/neko/" + name + ".json")) {
            json = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
        } catch (Exception e) {
            OnePieceMod.LOGGER.error("[NEKO] modele {} illisible", name, e);
        }
        texture = ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "textures/entity/" + name + ".png");
        JsonArray bones = json.getAsJsonArray("bones"), cubes = json.getAsJsonArray("cubes");
        width = json.get("w").getAsFloat();
        height = json.get("h").getAsFloat();
        yoff = json.get("yoff").getAsFloat();
        int nb = bones.size(), nc = cubes.size();
        boneName = new String[nb];
        parent = new int[nb];
        pivot = new float[nb][];
        rest = new float[nb][];
        for (int i = 0; i < nb; i++) {
            JsonObject b = bones.get(i).getAsJsonObject();
            boneName[i] = b.get("n").getAsString();
            parent[i] = b.get("p").getAsInt();
            pivot[i] = floats(b.getAsJsonArray("o"));
            rest[i] = floats(b.getAsJsonArray("r"));
            index.put(boneName[i], i);
        }
        cubeBone = new int[nc];
        from = new float[nc][];
        to = new float[nc][];
        origin = new float[nc][];
        turn = new float[nc][];
        uv = new float[nc][6][];
        int[] count = new int[nb];
        for (int i = 0; i < nc; i++) {
            JsonObject c = cubes.get(i).getAsJsonObject();
            cubeBone[i] = c.get("b").getAsInt();
            count[cubeBone[i]]++;
            from[i] = floats(c.getAsJsonArray("f"));
            to[i] = floats(c.getAsJsonArray("t"));
            origin[i] = floats(c.getAsJsonArray("o"));
            turn[i] = floats(c.getAsJsonArray("r"));
            JsonArray faces = c.getAsJsonArray("uv");
            for (int f = 0; f < 6; f++) uv[i][f] = floats(faces.get(f).getAsJsonArray());
        }
        cubesOf = new int[nb][];
        int[] fill = new int[nb];
        for (int i = 0; i < nb; i++) cubesOf[i] = new int[count[i]];
        for (int i = 0; i < nc; i++) cubesOf[cubeBone[i]][fill[cubeBone[i]]++] = i;
        int[] kids = new int[nb];
        for (int i = 0; i < nb; i++) if (parent[i] >= 0) kids[parent[i]]++;
        children = new int[nb][];
        for (int i = 0; i < nb; i++) children[i] = new int[kids[i]];
        int[] at = new int[nb];
        for (int i = 0; i < nb; i++) if (parent[i] >= 0) children[parent[i]][at[parent[i]]++] = i;
    }

    private static float[] floats(JsonArray array) {
        float[] out = new float[array.size()];
        for (int i = 0; i < out.length; i++) out[i] = array.get(i).getAsFloat();
        return out;
    }

    static synchronized LeoModel of(String name) {
        return CACHE.computeIfAbsent(name, LeoModel::new);
    }

    int bone(String name) {
        Integer i = index.get(name);
        return i == null ? -1 : i;
    }

    /** Les quatre sommets d'une face d'un cube (x, y, z, u, v par sommet, u et v en 0..1) et sa normale. */
    float[] quad(int cube, int face, float[] out) {
        float[] a = from[cube], b = to[cube];
        float[] size = {b[0] - a[0], b[1] - a[1], b[2] - a[2]};
        int[][] c = CORNER[face];
        float[] r = uv[cube][face];
        float[][] p = new float[4][3];
        for (int k = 0; k < 3; k++) {
            float p0 = a[k] + c[0][k] * size[k], p1 = a[k] + c[1][k] * size[k], p2 = a[k] + c[2][k] * size[k];
            p[0][k] = p0;
            p[1][k] = p1;
            p[2][k] = p2;
            p[3][k] = p1 + p2 - p0;
        }
        // sommet 0 en (x1,y1), +s en (x2,y1), +t en (x1,y2), le dernier en (x2,y2)
        float[][] t = {{r[0], r[1]}, {r[2], r[1]}, {r[0], r[3]}, {r[2], r[3]}};
        // ordre de dessin : dans le sens direct vu du dehors (un shader retourne la lumiere des faces dessinees a l'envers)
        int[] order = {0, 2, 3, 1};
        for (int k = 0; k < 4; k++) {
            int v = order[k];
            out[k * 5] = p[v][0];
            out[k * 5 + 1] = p[v][1];
            out[k * 5 + 2] = p[v][2];
            out[k * 5 + 3] = t[v][0] / width;
            out[k * 5 + 4] = t[v][1] / height;
        }
        return out;
    }

    static int[] normal(int face) { return NORMAL[face]; }
}
