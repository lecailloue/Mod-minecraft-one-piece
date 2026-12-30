package net.lecailloue.onepiece.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;

/** Relit un modele anime serre par tools/serre.py : le meme json qu'avant, au chiffre pres, dans un fichier deux fois plus petit. */
final class Serre {
    private final ByteBuffer in;

    private Serre(byte[] bytes) { in = ByteBuffer.wrap(bytes); }

    static JsonObject lire(InputStream stream) throws IOException { return new Serre(stream.readAllBytes()).modele(); }

    /** Une colonne de nombres entiers : octets separes, zigzag, et parfois l'ecart avec la valeur d'avant. */
    private int[] colonne() {
        boolean ecart = in.get() == 1;
        int n = in.getInt(), at = in.position(), avant = 0;
        byte[] a = in.array();
        int[] out = new int[n];
        for (int i = 0; i < n; i++) {
            int z = (a[at + i] & 255) << 24 | (a[at + n + i] & 255) << 16 | (a[at + 2 * n + i] & 255) << 8 | a[at + 3 * n + i] & 255;
            int v = z >>> 1 ^ -(z & 1);
            out[i] = avant = ecart ? avant + v : v;
        }
        in.position(at + 4 * n);
        return out;
    }

    private static JsonPrimitive dix(long v) { return new JsonPrimitive(v / 10000.0); }

    private static JsonArray trio(int[] x, int[] y, int[] z, int i) {
        JsonArray out = new JsonArray(3);
        out.add(dix(x[i]));
        out.add(dix(y[i]));
        out.add(dix(z[i]));
        return out;
    }

    private JsonObject modele() {
        byte[] text = new byte[in.getInt()];
        in.get(text);
        JsonObject json = new Gson().fromJson(new String(text, StandardCharsets.UTF_8), JsonObject.class);
        int n = json.remove("nc").getAsInt(), avance = 0, u = 0, l = 0;
        int[] bone = colonne(), flags = colonne(), a = colonne();
        int[][] f = {colonne(), colonne(), colonne()}, t = {colonne(), colonne(), colonne()}, o = {colonne(), colonne(), colonne()}, r = {colonne(), colonne(), colonne()};
        int[] faces = colonne();
        int[][] uv = {colonne(), colonne(), colonne(), colonne()}, light = {colonne(), colonne(), colonne(), colonne()};
        for (int k = 0; k < 3; k++) for (int i = 0; i < n; i++) {
            t[k][i] += f[k][i];
            o[k][i] = (o[k][i] + f[k][i] + t[k][i]) / 2;
        }
        JsonArray cubes = new JsonArray(n);
        for (int i = 0; i < n; i++) {
            JsonObject c = new JsonObject();
            c.addProperty("b", bone[i]);
            c.add("f", trio(f[0], f[1], f[2], i));
            c.add("t", trio(t[0], t[1], t[2], i));
            c.add("o", trio(o[0], o[1], o[2], i));
            c.add("r", trio(r[0], r[1], r[2], i));
            JsonArray sides = new JsonArray(6), dim = new JsonArray(6);
            for (int s = 0; s < 6; s++) {
                if ((faces[i] >> s & 1) == 0) {
                    sides.add(JsonNull.INSTANCE);
                    dim.add(JsonNull.INSTANCE);
                    continue;
                }
                JsonArray q = new JsonArray(4);
                q.add(dix(uv[0][u]));
                q.add(dix(uv[1][u]));
                q.add(dix((long) uv[0][u] + uv[2][u]));
                q.add(dix((long) uv[1][u] + uv[3][u++]));
                sides.add(q);
                if ((flags[i] & 1) == 0) continue;
                JsonArray d = new JsonArray(4);
                for (int[] corner : light) d.add(corner[l]);
                l++;
                dim.add(d);
            }
            c.add("uv", sides);
            if ((flags[i] & 1) != 0) c.add("l", dim);
            if ((flags[i] & 2) != 0) c.addProperty("v", 1);
            if ((flags[i] & 4) != 0) c.addProperty("g", 1);
            if ((flags[i] & 8) != 0) c.addProperty("m", 1);
            if ((flags[i] & 16) != 0) c.addProperty("a", a[avance++]);
            cubes.add(c);
        }
        json.add("cubes", cubes);
        int[][][] suites = {{colonne(), colonne(), colonne()}, {colonne(), colonne(), colonne(), colonne()}};
        int[] at = {0, 0};
        if (json.has("anims")) for (JsonElement anim : json.getAsJsonObject("anims").asMap().values()) {
            int s = anim.getAsJsonObject().get("n").getAsInt() == 0 ? 1 : 0, pas = 3 + s;
            for (JsonElement channel : anim.getAsJsonObject().getAsJsonObject("ch").asMap().values()) for (java.util.Map.Entry<String, JsonElement> e : channel.getAsJsonObject().asMap().entrySet()) {
                int count = e.getValue().getAsInt();
                JsonArray v = new JsonArray(count);
                for (int k = 0; k < count; k += pas, at[s]++) for (int axe = 0; axe < pas; axe++) v.add(dix(suites[s][axe][at[s]]));
                e.setValue(v);
            }
        }
        return json;
    }
}
