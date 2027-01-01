package net.lecailloue.onepiece.client;

import net.minecraft.util.Mth;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Des gestes deja calcules dans l'atelier (tools/vege/minier_gestes.py) : pour quelques instants choisis, le tour de chaque os (un quaternion), ou est le bassin, et de combien la pioche glisse dans la main.
 * Une pose : quatre nombres par os, puis quatre de plus.
 */
final class Gestuelle {
    private record Piste(int fin, int[] temps, float[][] cles) {}

    private static final Map<String, Gestuelle> TOUT = new HashMap<>();
    private final Map<String, Piste> pistes = new HashMap<>();
    final int os;

    private Gestuelle(int os) { this.os = os; }

    static Gestuelle lis(String nom) {
        return TOUT.computeIfAbsent(nom, cle -> {
            try (var in = new DataInputStream(new BufferedInputStream(Gestuelle.class.getResourceAsStream("/assets/onepiecemod/maillages/" + nom + ".bin"), 1 << 16))) {
                Gestuelle g = new Gestuelle(in.readUnsignedByte());
                int n = in.readUnsignedByte();
                for (int i = 0; i < n; i++) {
                    String geste = new String(in.readNBytes(in.readUnsignedByte()), java.nio.charset.StandardCharsets.US_ASCII);
                    int fin = in.readUnsignedShort(), k = in.readUnsignedShort();
                    int[] temps = new int[k];
                    float[][] cles = new float[k][g.os * 4 + 4];
                    for (int c = 0; c < k; c++) {
                        temps[c] = in.readUnsignedShort();
                        float[] p = cles[c];
                        for (int o = 0; o < g.os; o++) {
                            float x = in.readShort() / 32767F, y = in.readShort() / 32767F, z = in.readShort() / 32767F;
                            p[o * 4] = x;
                            p[o * 4 + 1] = y;
                            p[o * 4 + 2] = z;
                            p[o * 4 + 3] = Mth.sqrt(Math.max(0, 1 - x * x - y * y - z * z));
                        }
                        for (int j = 0; j < 4; j++) p[g.os * 4 + j] = in.readShort() / 128F;
                    }
                    g.pistes.put(geste, new Piste(fin, temps, cles));
                }
                return g;
            } catch (IOException | NullPointerException e) {
                throw new IllegalStateException("maillages/" + nom + ".bin illisible", e);
            }
        });
    }

    int fin(String geste) { return pistes.get(geste).fin; }

    /** La pose de ce geste, a cet instant (une copie). */
    float[] pose(String geste, float t) {
        Piste p = pistes.get(geste);
        int n = p.temps.length;
        if (t <= p.temps[0]) return p.cles[0].clone();
        if (t >= p.temps[n - 1]) return p.cles[n - 1].clone();
        int i = 1;
        while (p.temps[i] < t) i++;
        return entre(p.cles[i - 1], p.cles[i], (t - p.temps[i - 1]) / (p.temps[i] - p.temps[i - 1]));
    }

    /** Un geste qui tourne en rond : tour, de 0 a 1. */
    float[] boucle(String geste, float tour) {
        int fin = pistes.get(geste).fin;
        float t = Mth.positiveModulo(tour, 1) * (fin + 1);
        return t <= fin ? pose(geste, t) : entre(pose(geste, fin), pose(geste, 0), t - fin);
    }

    /** De a vers b : chaque os par le plus court chemin. */
    static float[] entre(float[] a, float[] b, float f) {
        if (f <= 0) return a.clone();
        if (f >= 1) return b.clone();
        float[] o = new float[a.length];
        int fin = a.length - 4;
        for (int i = 0; i < fin; i += 4) {
            float d = a[i] * b[i] + a[i + 1] * b[i + 1] + a[i + 2] * b[i + 2] + a[i + 3] * b[i + 3], g = d < 0 ? -f : f, l = 0;
            for (int k = 0; k < 4; k++) {
                o[i + k] = a[i + k] * (1 - f) + b[i + k] * g;
                l += o[i + k] * o[i + k];
            }
            l = Mth.invSqrt(l);
            for (int k = 0; k < 4; k++) o[i + k] *= l;
        }
        for (int i = fin; i < a.length; i++) o[i] = Mth.lerp(f, a[i], b[i]);
        return o;
    }

    static float doux(float f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }
}
