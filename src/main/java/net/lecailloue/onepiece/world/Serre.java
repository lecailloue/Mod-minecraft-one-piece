package net.lecailloue.onepiece.world;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.Arrays;

/**
 * Ouvre les plans des iles, serres bien plus fort que par gzip (LZMA ; ecrits par tools/serre.py) : la taille une fois ouverts, un octet de reglages, puis les donnees.
 * Le tableau de sortie sert de memoire au decodeur : rien d'autre a garder.
 */
final class Serre {
    private static final int UN = 1 << 11;
    private final byte[] in, out;
    private final int lc, lp, pb;
    private int lu = 1, range = -1, code;

    private Serre(byte[] in, int taille, int reglages) {
        this.in = in;
        out = new byte[taille];
        lc = reglages % 9;
        lp = reglages / 9 % 5;
        pb = reglages / 45;
        for (int i = 0; i < 4; i++) code = code << 8 | suite();
    }

    static byte[] ouvre(InputStream flux) throws IOException {
        try (DataInputStream in = new DataInputStream(flux)) {
            int taille = in.readInt(), reglages = in.readUnsignedByte();
            Serre s = new Serre(in.readAllBytes(), taille, reglages);
            s.decode();
            return s.out;
        }
    }

    private static short[] neuf(int n) {
        short[] p = new short[n];
        Arrays.fill(p, (short) (UN / 2));
        return p;
    }

    private int suite() { return lu < in.length ? in[lu++] & 0xFF : 0; }

    private int bit(short[] p, int i) {
        int q = p[i], borne = (range >>> 11) * q, b;
        if (Integer.compareUnsigned(code, borne) < 0) {
            range = borne;
            p[i] = (short) (q + (UN - q >> 5));
            b = 0;
        } else {
            range -= borne;
            code -= borne;
            p[i] = (short) (q - (q >> 5));
            b = 1;
        }
        if ((range & 0xFF000000) == 0) {
            range <<= 8;
            code = code << 8 | suite();
        }
        return b;
    }

    private int direct(int n) {
        int r = 0;
        for (; n > 0; n--) {
            range >>>= 1;
            int t = code - range >>> 31;   // 1 : le code est plus petit
            code -= range & t - 1;
            r = r << 1 | 1 - t;
            if ((range & 0xFF000000) == 0) {
                range <<= 8;
                code = code << 8 | suite();
            }
        }
        return r;
    }

    private int arbre(short[] p, int de, int n) {
        int m = 1;
        for (int i = 0; i < n; i++) m = m << 1 | bit(p, de + m);
        return m - (1 << n);
    }

    private int envers(short[] p, int de, int n) {
        int m = 1, r = 0;
        for (int i = 0; i < n; i++) {
            int b = bit(p, de + m);
            m = m << 1 | b;
            r |= b << i;
        }
        return r;
    }

    /** Les longueurs : le choix (2), les courtes (16 x 8), les moyennes (16 x 8), les longues (256). */
    private int longueur(short[] p, int ou) {
        if (bit(p, 0) == 0) return arbre(p, 2 + ou * 8, 3);
        return bit(p, 1) == 0 ? 8 + arbre(p, 130 + ou * 8, 3) : 16 + arbre(p, 258, 8);
    }

    private void decode() throws IOException {
        short[] lettres = neuf(0x300 << lc + lp), copie = neuf(192), rep = neuf(12), rep0 = neuf(12), rep1 = neuf(12), rep2 = neuf(12), court = neuf(192), cases = neuf(256), places = neuf(128), fines = neuf(16), longs = neuf(514), longsRep = neuf(514);
        int r0 = 0, r1 = 0, r2 = 0, r3 = 0, etat = 0, n = 0, masqueP = (1 << pb) - 1, masqueL = (1 << lp) - 1;
        while (n < out.length) {
            int ou = n & masqueP;
            if (bit(copie, (etat << 4) + ou) == 0) {
                int avant = n > 0 ? out[n - 1] & 0xFF : 0, base = 0x300 * (((n & masqueL) << lc) + (avant >> 8 - lc)), m = 1;
                if (etat >= 7) {
                    int modele = out[n - r0 - 1] & 0xFF;
                    do {
                        int b = modele >> 7 & 1;
                        modele <<= 1;
                        int v = bit(lettres, base + (1 + b << 8) + m);
                        m = m << 1 | v;
                        if (b != v) break;
                    } while (m < 0x100);
                }
                while (m < 0x100) m = m << 1 | bit(lettres, base + m);
                out[n++] = (byte) m;
                etat = etat < 4 ? 0 : etat < 10 ? etat - 3 : etat - 6;
                continue;
            }
            int l;
            if (bit(rep, etat) == 0) {
                r3 = r2;
                r2 = r1;
                r1 = r0;
                l = longueur(longs, ou);
                etat = etat < 7 ? 7 : 10;
                int c = arbre(cases, Math.min(l, 3) << 6, 6);
                if (c < 4) r0 = c;
                else {
                    int k = (c >> 1) - 1;
                    r0 = (2 | c & 1) << k;
                    r0 += c < 14 ? envers(places, r0 - c, k) : (direct(k - 4) << 4) + envers(fines, 0, 4);
                }
                if (r0 == -1) break;
            } else {
                if (bit(rep0, etat) == 0) {
                    if (bit(court, (etat << 4) + ou) == 0) {
                        etat = etat < 7 ? 9 : 11;
                        out[n] = out[n - r0 - 1];
                        n++;
                        continue;
                    }
                } else {
                    int d;
                    if (bit(rep1, etat) == 0) d = r1;
                    else {
                        if (bit(rep2, etat) == 0) d = r2;
                        else {
                            d = r3;
                            r3 = r2;
                        }
                        r2 = r1;
                    }
                    r1 = r0;
                    r0 = d;
                }
                l = longueur(longsRep, ou);
                etat = etat < 7 ? 8 : 11;
            }
            l = Math.min(l + 2, out.length - n);
            int de = n - r0 - 1;
            if (de < 0) throw new IOException("plan d'ile abime");
            if (r0 + 1 >= l) System.arraycopy(out, de, out, n, l);
            else for (int i = 0; i < l; i++) out[n + i] = out[de + i];
            n += l;
        }
        if (n < out.length) throw new IOException("plan d'ile trop court");
    }
}
