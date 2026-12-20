package net.lecailloue.onepiece.client;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import net.lecailloue.onepiece.OnePieceMod;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Un corps de leopard en petits cubes (hybride, bete ou eveil), lu dans les ressources et decoupe en parties
 * (corps, tete, bras ou pattes avant, jambes ou pattes arriere, queue) pour pouvoir les bouger. Seules les faces
 * visibles sont gardees. Les coordonnees sont des cellules ; l'avant est du cote +Z, le haut vers +Y.
 */
final class NekoModel {
    static final int BODY = 0, HEAD = 1, ARM_R = 2, ARM_L = 3, LEG_R = 4, LEG_L = 5, TAIL = 6, PARTS = 7;
    private static final int[][] NORMAL = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    private static final Map<String, NekoModel> CACHE = new HashMap<>();

    /** Une partie : ses faces (4 sommets x 3 nombres chacune), leur normale et leur couleur. */
    static final class Part {
        float[] corners = new float[0];
        byte[] side = new byte[0];
        int[] argb = new int[0];
        int faces;
    }

    final Part[] parts = new Part[PARTS];
    /** Cellule en blocs, sommet du modele, pivots (en cellules) des parties mobiles. */
    final float cell;
    final float top;

    private NekoModel(String name) {
        Map<Long, int[]> cells = new HashMap<>();
        float cellSize = 0.62F;
        int topY = 0;
        try (InputStream in = NekoModel.class.getResourceAsStream("/assets/onepiecemod/neko/" + name + ".json")) {
            JsonObject json = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
            cellSize = json.get("cell").getAsFloat();
            var x = json.getAsJsonArray("x");
            var y = json.getAsJsonArray("y");
            var z = json.getAsJsonArray("z");
            var c = json.getAsJsonArray("c");
            var p = json.getAsJsonArray("p");
            for (int i = 0; i < x.size(); i++) {
                int cx = x.get(i).getAsInt(), cy = y.get(i).getAsInt(), cz = z.get(i).getAsInt();
                cells.put(key(cx, cy, cz), new int[]{c.get(i).getAsInt(), p.get(i).getAsInt()});
                topY = Math.max(topY, cy + 1);
            }
        } catch (Exception e) {
            OnePieceMod.LOGGER.error("[NEKO] modele {} illisible", name, e);
        }
        this.cell = cellSize;
        this.top = topY;
        List<List<float[]>> corners = new ArrayList<>();
        for (int i = 0; i < PARTS; i++) corners.add(new ArrayList<>());
        List<List<int[]>> info = new ArrayList<>();
        for (int i = 0; i < PARTS; i++) info.add(new ArrayList<>());
        for (Map.Entry<Long, int[]> e : cells.entrySet()) {
            int[] p = unkey(e.getKey());
            int part = Math.max(0, Math.min(PARTS - 1, e.getValue()[1]));
            for (int f = 0; f < 6; f++) {
                int[] n = NORMAL[f];
                if (cells.containsKey(key(p[0] + n[0], p[1] + n[1], p[2] + n[2]))) continue;
                int axis = n[0] != 0 ? 0 : n[1] != 0 ? 1 : 2, u = (axis + 1) % 3, w = (axis + 2) % 3;
                int[] origin = {p[0], p[1], p[2]};
                if (n[axis] > 0) origin[axis]++;
                float[] q4 = new float[12];
                for (int k = 0; k < 4; k++) {
                    int[] q = origin.clone();
                    if (k == 1 || k == 2) q[u]++;
                    if (k == 2 || k == 3) q[w]++;
                    q4[k * 3] = q[0];
                    q4[k * 3 + 1] = q[1];
                    q4[k * 3 + 2] = q[2];
                }
                corners.get(part).add(q4);
                info.get(part).add(new int[]{f, e.getValue()[0]});
            }
        }
        for (int i = 0; i < PARTS; i++) {
            Part part = new Part();
            part.faces = corners.get(i).size();
            part.corners = new float[part.faces * 12];
            part.side = new byte[part.faces];
            part.argb = new int[part.faces];
            for (int f = 0; f < part.faces; f++) {
                System.arraycopy(corners.get(i).get(f), 0, part.corners, f * 12, 12);
                part.side[f] = (byte) info.get(i).get(f)[0];
                part.argb[f] = info.get(i).get(f)[1];
            }
            parts[i] = part;
        }
        OnePieceMod.LOGGER.info("[NEKO] {} : {} cubes", name, cells.size());
    }

    static int[] normal(int side) { return NORMAL[side]; }

    static synchronized NekoModel of(String name) { return CACHE.computeIfAbsent(name, NekoModel::new); }

    private static long key(int x, int y, int z) { return ((long) (x + 1024) << 22) | ((long) (y + 1024) << 11) | (z + 1024); }

    private static int[] unkey(long k) { return new int[]{(int) ((k >> 22) & 2047) - 1024, (int) ((k >> 11) & 2047) - 1024, (int) (k & 2047) - 1024}; }

    @SuppressWarnings("unused")
    private static final Set<Long> UNUSED = new HashSet<>();
}
