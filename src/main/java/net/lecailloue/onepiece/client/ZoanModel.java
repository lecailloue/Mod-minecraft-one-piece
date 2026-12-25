package net.lecailloue.onepiece.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.resources.ResourceLocation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Un modele Blockbench anime (phoenix, kitsune, poison, dragon des tempetes), prepare par les outils de tools/. Reperes de
 * Blockbench : avant = -Z, droite de la creature = +X, haut = +Y, une unite = un seizieme de bloc. Les cubes sont
 * calcules une fois pour toutes dans le repere de leur os ; seuls les os bougent.
 */
final class ZoanModel {
    private static final Map<String, ZoanModel> CACHE = new HashMap<>();
    /** Nombres par sommet : x y z u v puis la normale. */
    static final int STRIDE = 8;

    final ResourceLocation texture, glowTexture;
    /** Pour un modele dont les ombres sont deja peintes : ses faces se tournent d'autant vers le haut, et le jeu ne l'assombrit pas deux fois. */
    final float lift;
    /** Fait de brume et de flammes a demi transparentes : voir ZoanRender.mist. */
    final boolean mist;
    /** Un feu dessine image par image : combien d'images, et leur ecart dans la texture ; "frame" est celle du moment. */
    final int frames;
    final float band;
    int frame;
    /** Le haut de la creature qu'on est en train de dessiner. */
    final Vector3f up = new Vector3f(0, 1, 0);
    final String[] name;
    final int[] parent;
    final float[][] pivot, rest;
    final int[][] children;
    /** Par os : les sommets des faces ordinaires, puis ceux des flammes (toujours eclairees), puis les faces transparentes. */
    final float[][] solid, glow, veil;
    /** Les faces ordinaires sans les plus petites (moins de deux pixels carres) : de loin, on ne voit pas la difference. */
    final float[][] coarse;
    /** Les faces dont une partie seulement brille : elles sont dans "solid", et se redessinent avec la texture de lueur. */
    final float[][] partial;
    /** Par sommet des faces ordinaires : la lumiere des lanternes du modele et la part de ciel qu'il voit (tools/voilier.py), ou "null". */
    final byte[][] shade;
    final Map<String, Integer> index = new HashMap<>();
    final Map<String, Pose> poses = new HashMap<>();
    final Map<String, Anim> anims = new HashMap<>();

    /** Une pose complete : la hauteur qui met les pattes au sol, et la rotation de chaque os. */
    record Pose(float y, Quaternionf[] turn) {}

    /**
     * Une animation de Blockbench (tableaux par os, vides si l'os ne bouge pas) : soit echantillonnee a 24 images par seconde,
     * soit gardee avec ses images cles (temps, x, y, z, temps, x, y, z...) quand "frames" vaut 0.
     */
    static final class Anim {
        float length;
        boolean loop;
        int frames;
        float[][] turn, move, size;

        /** Ajoute a "out" la valeur a cet instant (en secondes), avec ce poids ; "base" est la valeur de repos (0, ou 1 pour la taille). */
        private void add(float[][] channel, int bone, float time, float weight, float base, float[] out) {
            float[] v = channel[bone];
            if (v == null) return;
            float at = loop ? time % length : Math.min(time, length);
            if (at < 0) at += length;
            if (frames == 0) {
                key(v, at, weight, base, out);
                return;
            }
            float f = Math.min(at / length * (frames - 1), frames - 1.001F);
            int i = (int) f;
            float k = f - i;
            for (int a = 0; a < 3; a++) out[a] += weight * (v[i * 3 + a] * (1 - k) + v[(i + 1) * 3 + a] * k - base);
        }

        /** Entre deux images cles, tout est en ligne droite. */
        private static void key(float[] k, float at, float weight, float base, float[] out) {
            int lo = 0, hi = k.length / 4 - 1;
            if (at <= k[0]) hi = 0;
            else if (at >= k[hi * 4]) lo = hi;
            else while (hi - lo > 1) {
                int mid = (lo + hi) >>> 1;
                if (k[mid * 4] <= at) lo = mid;
                else hi = mid;
            }
            float from = k[lo * 4], to = k[hi * 4], f = to > from ? (at - from) / (to - from) : 0;
            for (int a = 1; a <= 3; a++) out[a - 1] += weight * (k[lo * 4 + a] * (1 - f) + k[hi * 4 + a] * f - base);
        }

        void apply(float time, float weight, float[][] turns, float[][] moves, float[][] sizes) { apply(time, weight, weight, null, turns, moves, sizes); }

        /** La meme chose, mais les os "apart" ont leur propre poids. */
        void apply(float time, float weight, float other, boolean[] apart, float[][] turns, float[][] moves, float[][] sizes) {
            if (weight <= 0.001F && other <= 0.001F) return;
            for (int b = 0; b < turns.length; b++) {
                float w = apart != null && apart[b] ? other : weight;
                if (w <= 0.001F) continue;
                add(turn, b, time, w, 0, turns[b]);
                add(move, b, time, w, 0, moves[b]);
                add(size, b, time, w, 1, sizes[b]);
            }
        }
    }

    private final Map<Float, float[][]> lean = new HashMap<>();

    /** Les faces ordinaires d'au moins cette surface, en pixels carres : pour de petites copies, dessinees par groupes. */
    float[][] lean(float least) {
        return lean.computeIfAbsent(least, k -> {
            float[][] out = new float[solid.length][];
            Vector3f a = new Vector3f(), b = new Vector3f();
            for (int i = 0; i < solid.length; i++) {
                List<float[]> kept = new ArrayList<>();
                float[] v = solid[i];
                for (int q = 0; q < v.length; q += 4 * STRIDE) {
                    int p1 = q + STRIDE, p3 = q + 3 * STRIDE;
                    a.set(v[p1] - v[q], v[p1 + 1] - v[q + 1], v[p1 + 2] - v[q + 2]);
                    b.set(v[p3] - v[q], v[p3 + 1] - v[q + 1], v[p3 + 2] - v[q + 2]);
                    if (a.cross(b).length() >= least) kept.add(java.util.Arrays.copyOfRange(v, q, q + 4 * STRIDE));
                }
                out[i] = join(kept);
            }
            return out;
        });
    }

    static synchronized ZoanModel of(String name) { return CACHE.computeIfAbsent(name, ZoanModel::new); }

    static Quaternionf euler(float x, float y, float z) {
        return new Quaternionf().rotationZYX((float) Math.toRadians(z), (float) Math.toRadians(y), (float) Math.toRadians(x));
    }

    int bone(String bone) { return index.getOrDefault(bone, -1); }

    private ZoanModel(String file) {
        JsonObject json;
        try (InputStream in = ZoanModel.class.getResourceAsStream("/assets/onepiecemod/zoan/" + file + ".json")) {
            json = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
        } catch (Exception e) {
            throw new IllegalStateException("modele " + file + " illisible", e);
        }
        texture = OnePieceMod.id("textures/entity/zoan_" + file + ".png");
        // un modele qui brille tout entier n'a qu'une texture
        glowTexture = ZoanModel.class.getResource("/assets/onepiecemod/textures/entity/zoan_" + file + "_glow.png") == null ? texture : OnePieceMod.id("textures/entity/zoan_" + file + "_glow.png");
        float width = json.get("w").getAsFloat(), height = json.get("h").getAsFloat();
        lift = json.has("lift") ? json.get("lift").getAsFloat() : 0;
        mist = json.has("mist");
        frames = json.has("frames") ? json.get("frames").getAsInt() : 0;
        band = frames > 0 ? json.get("band").getAsFloat() : 0;
        JsonArray bones = json.getAsJsonArray("bones");
        int n = bones.size();
        name = new String[n];
        parent = new int[n];
        pivot = new float[n][];
        rest = new float[n][];
        List<List<Integer>> kids = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            JsonObject b = bones.get(i).getAsJsonObject();
            name[i] = b.get("n").getAsString();
            parent[i] = b.get("p").getAsInt();
            pivot[i] = floats(b.get("o"));
            rest[i] = floats(b.get("r"));
            index.put(name[i], i);
            kids.add(new ArrayList<>());
            if (parent[i] >= 0) kids.get(parent[i]).add(i);
        }
        children = new int[n][];
        for (int i = 0; i < n; i++) children[i] = kids.get(i).stream().mapToInt(Integer::intValue).toArray();

        List<List<float[]>> plain = new ArrayList<>(), fire = new ArrayList<>(), clear = new ArrayList<>(), half = new ArrayList<>(), big = new ArrayList<>();
        List<List<byte[]>> dim = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            dim.add(new ArrayList<>());
            plain.add(new ArrayList<>());
            fire.add(new ArrayList<>());
            clear.add(new ArrayList<>());
            half.add(new ArrayList<>());
            big.add(new ArrayList<>());
        }
        for (JsonElement element : json.getAsJsonArray("cubes")) {
            JsonObject c = element.getAsJsonObject();
            float[] from = floats(c.get("f")), to = floats(c.get("t")), o = floats(c.get("o")), r = floats(c.get("r"));
            Quaternionf q = euler(r[0], r[1], r[2]);
            JsonArray faces = c.getAsJsonArray("uv");
            List<List<float[]>> list = c.has("g") ? fire : c.has("v") ? clear : plain;
            for (int f = 0; f < 6; f++) {
                if (faces.get(f).isJsonNull()) continue;
                float[] face = face(f, from, to, o, q, floats(faces.get(f)), width, height);
                // une flamme animee n'a pas besoin de normale : on y range son avance sur les autres
                if (frames > 0) for (int v = 0; v < 4 && list != plain; v++) face[v * STRIDE + 5] = c.has("a") ? c.get("a").getAsInt() : 0;
                list.get(c.get("b").getAsInt()).add(face);
                if (list == plain && c.has("l")) {
                    float[] corners = floats(c.getAsJsonArray("l").get(f));
                    byte[] four = new byte[4];
                    for (int v = 0; v < 4; v++) four[(4 - v) % 4] = (byte) (int) corners[v];
                    dim.get(c.get("b").getAsInt()).add(four);
                }
                float wide = f == 2 || f == 3 ? to[2] - from[2] : to[0] - from[0], tall = f > 3 ? to[2] - from[2] : to[1] - from[1];
                if (list == plain && Math.abs(wide * tall) >= 2) big.get(c.get("b").getAsInt()).add(face);
                if (c.has("m")) half.get(c.get("b").getAsInt()).add(face);
            }
        }
        solid = new float[n][];
        glow = new float[n][];
        veil = new float[n][];
        partial = new float[n][];
        coarse = new float[n][];
        shade = dim.stream().allMatch(List::isEmpty) ? null : new byte[n][];
        for (int i = 0; i < n; i++) {
            if (shade != null) {
                shade[i] = new byte[dim.get(i).size() * 4];
                for (int k = 0; k < dim.get(i).size(); k++) System.arraycopy(dim.get(i).get(k), 0, shade[i], k * 4, 4);
            }
            solid[i] = join(plain.get(i));
            glow[i] = join(fire.get(i));
            veil[i] = join(clear.get(i));
            partial[i] = join(half.get(i));
            coarse[i] = join(big.get(i));
        }

        if (json.has("poses")) for (Map.Entry<String, JsonElement> e : json.getAsJsonObject("poses").entrySet()) {
            JsonObject p = e.getValue().getAsJsonObject();
            Quaternionf[] turn = new Quaternionf[n];
            for (int i = 0; i < n; i++) {
                float[] r = floats(p.getAsJsonArray("r").get(i));
                turn[i] = euler(r[0], r[1], r[2]);
            }
            poses.put(e.getKey(), new Pose(p.get("y").getAsFloat(), turn));
        }
        if (json.has("anims")) for (Map.Entry<String, JsonElement> e : json.getAsJsonObject("anims").entrySet()) {
            JsonObject a = e.getValue().getAsJsonObject();
            Anim anim = new Anim();
            anim.length = a.get("len").getAsFloat();
            anim.loop = a.get("loop").getAsBoolean();
            anim.frames = a.get("n").getAsInt();
            anim.turn = new float[n][];
            anim.move = new float[n][];
            anim.size = new float[n][];
            for (Map.Entry<String, JsonElement> ch : a.getAsJsonObject("ch").entrySet()) {
                int bone = Integer.parseInt(ch.getKey());
                JsonObject v = ch.getValue().getAsJsonObject();
                if (v.has("r")) anim.turn[bone] = floats(v.get("r"));
                if (v.has("p")) anim.move[bone] = floats(v.get("p"));
                if (v.has("s")) anim.size[bone] = floats(v.get("s"));
            }
            anims.put(e.getKey(), anim);
        }
    }

    /** Les quatre sommets d'une face, tournes comme leur cube, dans l'ordre de dessin. */
    private static float[] face(int f, float[] from, float[] to, float[] o, Quaternionf q, float[] uv, float width, float height) {
        int[][] c = LeoModel.CORNER[f];
        int[] normal = LeoModel.normal(f);
        Vector3f nv = q.transform(new Vector3f(normal[0], normal[1], normal[2]));
        float[][] p = new float[4][3];
        for (int k = 0; k < 3; k++) {
            float size = to[k] - from[k];
            p[0][k] = from[k] + c[0][k] * size;
            p[1][k] = from[k] + c[1][k] * size;
            p[3][k] = from[k] + c[2][k] * size;
            p[2][k] = p[1][k] + p[3][k] - p[0][k];
        }
        float[][] t = {{uv[0], uv[1]}, {uv[2], uv[1]}, {uv[2], uv[3]}, {uv[0], uv[3]}};
        float[] out = new float[4 * STRIDE];
        for (int v = 0; v < 4; v++) {
            Vector3f at = q.transform(new Vector3f(p[v][0] - o[0], p[v][1] - o[1], p[v][2] - o[2])).add(o[0], o[1], o[2]);
            // dans le sens direct vu du dehors : un shader retourne la lumiere des faces dessinees a l'envers
            int i = (4 - v) % 4 * STRIDE;
            out[i] = at.x;
            out[i + 1] = at.y;
            out[i + 2] = at.z;
            out[i + 3] = t[v][0] / width;
            out[i + 4] = t[v][1] / height;
            out[i + 5] = nv.x;
            out[i + 6] = nv.y;
            out[i + 7] = nv.z;
        }
        return out;
    }

    private static float[] join(List<float[]> list) {
        float[] out = new float[list.size() * 4 * STRIDE];
        for (int i = 0; i < list.size(); i++) System.arraycopy(list.get(i), 0, out, i * 4 * STRIDE, 4 * STRIDE);
        return out;
    }

    private static float[] floats(JsonElement element) {
        JsonArray array = element.getAsJsonArray();
        float[] out = new float[array.size()];
        for (int i = 0; i < out.length; i++) out[i] = array.get(i).getAsFloat();
        return out;
    }
}
