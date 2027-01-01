package net.lecailloue.onepiece.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Une creature sculptee os par os (tools/vege/gardien.py, sibylle.py) : ses maillages, ses poses, ses gestes, lus une fois dans maillages/nom.json et maillages/nom_os.bin. */
final class Squelette {
    /** Un os : ses facettes a la suite (4 sommets de 11 nombres : place, image, teinte, normale), l'image et les marques de chacune. */
    record Os(String nom, int parent, float[] o, float[] sommets, int[] images, int[] marques, ResourceLocation[] noms) {}

    /** Une pose a un instant d'un geste. */
    private record Cle(float t, float[] pose) {}

    final List<Os> os = new ArrayList<>();
    /** Les os qui pendent toujours droit, quoi que fasse le reste. */
    final Set<String> pendent = new HashSet<>();
    /** Des points choisis : le rang de leur os, et leur place dans son repere. */
    final List<float[]> points = new ArrayList<>();
    private final Map<String, float[]> poses = new HashMap<>();
    private final Map<String, List<Cle>> gestes = new HashMap<>();
    private final Map<String, Integer> rang = new HashMap<>();

    private Squelette() {}

    static Squelette lis(String qui) {
        Squelette s = new Squelette();
        String ou = "/assets/onepiecemod/maillages/" + qui;
        try (var in = Squelette.class.getResourceAsStream(ou + ".json")) {
            JsonObject json = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (var e : json.getAsJsonArray("os")) {
                JsonObject o = e.getAsJsonObject();
                String nom = o.get("nom").getAsString();
                JsonArray a = o.getAsJsonArray("o"), im = o.getAsJsonArray("images");
                ResourceLocation[] noms = new ResourceLocation[im.size()];
                for (int i = 0; i < noms.length; i++) noms[i] = OnePieceMod.id("block/nature/" + im.get(i).getAsString());
                s.rang.put(nom, s.os.size());
                if (im.isEmpty()) {   // un os dont le maillage est ailleurs (client/Sculpture)
                    s.os.add(new Os(nom, s.rang.getOrDefault(o.get("parent").getAsString(), -1), new float[3], new float[0], new int[0], new int[0], noms));
                    continue;
                }
                try (var bin = new DataInputStream(new BufferedInputStream(Squelette.class.getResourceAsStream(ou + "_" + nom + ".bin")))) {
                    bin.readInt();
                    bin.readInt();
                    int n = bin.readInt();
                    float[] p = new float[n * 44];
                    int[] images = new int[n], marques = new int[n];
                    for (int q = 0, k = 0; q < n; q++) {
                        images[q] = bin.readUnsignedByte();
                        marques[q] = bin.readUnsignedByte();
                        for (int v = 0; v < 4; v++) {
                            for (int i = 0; i < 3; i++) p[k++] = bin.readShort() / 1024F;
                            for (int i = 0; i < 2; i++) p[k++] = bin.readUnsignedShort() / 4096F;
                            for (int i = 0; i < 3; i++) p[k++] = bin.readUnsignedByte() / 255F;
                            for (int i = 0; i < 3; i++) p[k++] = bin.readByte() / 127F;
                        }
                    }
                    s.os.add(new Os(nom, s.rang.getOrDefault(o.get("parent").getAsString(), -1), new float[] {a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}, p, images, marques, noms));
                }
            }
            for (var e : json.getAsJsonObject("poses").entrySet()) {
                float[] p = new float[s.os.size() * 3 + 2];
                for (var b : e.getValue().getAsJsonObject().entrySet()) {
                    if (b.getKey().equals("_y")) p[p.length - 1] = b.getValue().getAsFloat() / 16;
                    else if (b.getKey().equals("_z")) p[p.length - 2] = b.getValue().getAsFloat() / 16;
                    else for (int i = 0; i < 3; i++) p[s.rang.get(b.getKey()) * 3 + i] = b.getValue().getAsJsonArray().get(i).getAsFloat();
                }
                s.poses.put(e.getKey(), p);
            }
            for (var e : json.getAsJsonObject("gestes").entrySet()) {
                List<Cle> c = new ArrayList<>();
                for (var k : e.getValue().getAsJsonArray()) c.add(new Cle(k.getAsJsonArray().get(0).getAsFloat(), s.poses.get(k.getAsJsonArray().get(1).getAsString())));
                s.gestes.put(e.getKey(), c);
            }
            if (json.has("pend")) for (var e : json.getAsJsonArray("pend")) s.pendent.add(e.getAsString());
            if (json.has("points")) for (var e : json.getAsJsonArray("points")) {
                JsonArray a = e.getAsJsonArray();
                s.points.add(new float[] {s.rang.get(a.get(0).getAsString()), a.get(1).getAsFloat(), a.get(2).getAsFloat(), a.get(3).getAsFloat()});
            }
            return s;
        } catch (IOException e) {
            throw new IllegalStateException("maillages/" + qui + ".json illisible", e);
        }
    }

    /** Le rang d'un os, ou -1. */
    int rang(String nom) { return rang.getOrDefault(nom, -1); }

    float[] pose(String nom) { return poses.get(nom); }

    /** De combien la pose avance le corps. */
    float avance(float[] p) { return p[p.length - 2]; }

    static float[] entre(float[] a, float[] b, float f) {
        float[] p = new float[a.length];
        for (int i = 0; i < p.length; i++) p[i] = a[i] + (b[i] - a[i]) * f;
        return p;
    }

    static float doux(float f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }

    /** La pose d'un geste, a cet instant (en ticks). */
    float[] geste(String nom, float t) {
        List<Cle> c = gestes.get(nom);
        for (int i = 1; i < c.size(); i++) if (t < c.get(i).t) return entre(c.get(i - 1).pose, c.get(i).pose, doux((t - c.get(i - 1).t) / (c.get(i).t - c.get(i - 1).t)));
        return c.getLast().pose;
    }

    /** Amene un os vers cette rotation (en degres), de k (0 : il reste, 1 : il y est). */
    void pose(float[] p, String nom, float k, float x, float y, float z) {
        Integer i = rang.get(nom);
        if (i == null) return;
        p[i * 3] = Mth.lerp(k, p[i * 3], x);
        p[i * 3 + 1] = Mth.lerp(k, p[i * 3 + 1], y);
        p[i * 3 + 2] = Mth.lerp(k, p[i * 3 + 2], z);
    }

    /** Ajoute une rotation (en degres) a un os. */
    void ajoute(float[] p, String nom, float x, float y, float z) {
        Integer i = rang.get(nom);
        if (i == null) return;
        p[i * 3] += x;
        p[i * 3 + 1] += y;
        p[i * 3 + 2] += z;
    }
}
