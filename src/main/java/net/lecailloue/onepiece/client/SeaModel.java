package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SeaMonster;

import java.io.DataInputStream;
import java.io.InputStream;
import java.util.EnumMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Le modele en cubes d'un monstre marin : seules les faces visibles sont gardees (les cubes enfouis ou colles
 * les uns aux autres n'en ont pas). Le fichier contient une liste de cubes en demi-blocs : position, taille
 * (1 = petit cube de detail, 2 = bloc), couleur et lueur. L'avant du monstre est du cote +Z.
 */
final class SeaModel {
    private static final Map<SeaMonster.Kind, SeaModel> CACHE = new EnumMap<>(SeaMonster.Kind.class);
    /** Normales des six faces : +X -X +Y -Y +Z -Z. */
    static final int[][] NORMAL = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};

    /** Quatre coins par face, en blocs. */
    final float[] corners;
    final byte[] side;
    final int[] argb;
    final boolean[] glow;
    final int faces;
    /** Etendue du corps le long de l'axe Z, en demi-blocs. */
    final int zMin, zMax;
    /**
     * Le squelette, une valeur par demi-bloc le long du corps (en blocs) : la ligne du centre (x et y) et le rayon
     * du coeur du corps. Ce qui depasse du coeur (nageoires, cotes, pointes, moustaches) bouge a part.
     */
    final float[] centerX, centerY, core;

    private SeaModel(float[] corners, byte[] side, int[] argb, boolean[] glow, int faces, int zMin, int zMax, float[][] bones) {
        this.centerX = bones[0];
        this.centerY = bones[1];
        this.core = bones[2];
        this.corners = corners;
        this.side = side;
        this.argb = argb;
        this.glow = glow;
        this.faces = faces;
        this.zMin = zMin;
        this.zMax = zMax;
    }

    static synchronized SeaModel of(SeaMonster.Kind kind) {
        return CACHE.computeIfAbsent(kind, SeaModel::load);
    }

    /** Mediane ponderee : entries = {valeur, poids}. */
    private static float quantile(java.util.List<float[]> entries, float q) {
        entries.sort((a, b) -> Float.compare(a[0], b[0]));
        float total = 0;
        for (float[] e : entries) total += e[1];
        float acc = 0;
        for (float[] e : entries) {
            acc += e[1];
            if (acc >= total * q) return e[0];
        }
        return entries.get(entries.size() - 1)[0];
    }

    /** Remplit les trous puis lisse sur +-radius cases. */
    private static float[] smooth(float[] a, boolean[] known, int radius) {
        int n = a.length;
        float[] f = a.clone();
        int last = -1;
        for (int i = 0; i < n; i++) {
            if (!known[i]) continue;
            if (last < 0) for (int j = 0; j < i; j++) f[j] = a[i];
            else for (int j = last + 1; j < i; j++) f[j] = a[last] + (a[i] - a[last]) * (j - last) / (float) (i - last);
            last = i;
        }
        if (last < 0) return f;
        for (int j = last + 1; j < n; j++) f[j] = a[last];
        float[] out = new float[n];
        for (int i = 0; i < n; i++) {
            float sum = 0;
            int count = 0;
            for (int j = Math.max(0, i - radius); j <= Math.min(n - 1, i + radius); j++) {
                sum += f[j];
                count++;
            }
            out[i] = sum / count;
        }
        return out;
    }

    private static float[][] skeleton(int[][] cubes, int zLo, int zHi) {
        int n = zHi - zLo + 1;
        java.util.List<java.util.List<float[]>> xs = new java.util.ArrayList<>(), ys = new java.util.ArrayList<>();
        for (int i = 0; i < n; i++) {
            xs.add(new java.util.ArrayList<>());
            ys.add(new java.util.ArrayList<>());
        }
        for (int[] cube : cubes) {
            int s = cube[3];
            for (int d = 0; d < s; d++) {
                int i = cube[2] + d - zLo;
                xs.get(i).add(new float[]{(cube[0] + s / 2F) / 2F, s * s});
                ys.get(i).add(new float[]{(cube[1] + s / 2F) / 2F, s * s});
            }
        }
        float[] cx = new float[n], cy = new float[n], radius = new float[n];
        boolean[] known = new boolean[n];
        for (int i = 0; i < n; i++) {
            if (xs.get(i).isEmpty()) continue;
            known[i] = true;
            cx[i] = quantile(new java.util.ArrayList<>(xs.get(i)), 0.5F);
            cy[i] = quantile(new java.util.ArrayList<>(ys.get(i)), 0.5F);
        }
        cx = smooth(cx, known, 6);
        cy = smooth(cy, known, 6);
        for (int i = 0; i < n; i++) {
            if (!known[i]) continue;
            java.util.List<float[]> far = new java.util.ArrayList<>();
            for (int e = 0; e < xs.get(i).size(); e++) {
                far.add(new float[]{Math.max(Math.abs(xs.get(i).get(e)[0] - cx[i]), Math.abs(ys.get(i).get(e)[0] - cy[i])), xs.get(i).get(e)[1]});
            }
            radius[i] = Math.max(0.9F, quantile(far, 0.62F));
        }
        radius = smooth(radius, known, 3);
        return new float[][]{cx, cy, radius};
    }

    private static long key(int x, int y, int z) { return ((long) (x + 1024) << 24) | ((long) (y + 1024) << 12) | (z + 1024); }

    private static SeaModel load(SeaMonster.Kind kind) {
        try (InputStream in = SeaModel.class.getResourceAsStream("/assets/onepiecemod/sea/" + kind.id + ".bin");
             DataInputStream data = new DataInputStream(new java.io.BufferedInputStream(in))) {
            int n = data.readInt();
            int[][] cubes = new int[n][];
            Set<Long> filled = new HashSet<>(n * 6);
            int zLo = Integer.MAX_VALUE, zHi = Integer.MIN_VALUE;
            for (int i = 0; i < n; i++) {
                int x = data.readShort(), y = data.readShort(), z = data.readShort(), s = data.readUnsignedByte();
                int r = data.readUnsignedByte(), g = data.readUnsignedByte(), b = data.readUnsignedByte(), lit = data.readUnsignedByte();
                cubes[i] = new int[]{x, y, z, s, 0xFF000000 | r << 16 | g << 8 | b, lit};
                zLo = Math.min(zLo, z);
                zHi = Math.max(zHi, z + s);
                for (int a = 0; a < s; a++) for (int c = 0; c < s; c++) for (int d = 0; d < s; d++) filled.add(key(x + a, y + c, z + d));
            }
            float[] corners = new float[n * 6 * 12];
            byte[] side = new byte[n * 6];
            int[] argb = new int[n * 6];
            boolean[] glow = new boolean[n * 6];
            int count = 0;
            for (int[] cube : cubes) {
                int s = cube[3];
                for (int f = 0; f < 6; f++) {
                    int[] nrm = NORMAL[f];
                    int axis = nrm[0] != 0 ? 0 : nrm[1] != 0 ? 1 : 2, u = (axis + 1) % 3, v = (axis + 2) % 3;
                    // la face est cachee seulement si tous les petits cubes derriere elle sont pleins
                    boolean hidden = true;
                    for (int a = 0; a < s && hidden; a++) {
                        for (int c = 0; c < s; c++) {
                            int[] p = new int[3];
                            p[axis] = nrm[axis] > 0 ? cube[axis] + s : cube[axis] - 1;
                            p[u] = cube[u] + a;
                            p[v] = cube[v] + c;
                            if (!filled.contains(key(p[0], p[1], p[2]))) {
                                hidden = false;
                                break;
                            }
                        }
                    }
                    if (hidden) continue;
                    int base = count * 12;
                    int[] origin = {cube[0], cube[1], cube[2]};
                    if (nrm[axis] > 0) origin[axis] += s;
                    // toujours dans le sens direct vu du dehors
                    int one = nrm[axis] > 0 ? u : v, two = nrm[axis] > 0 ? v : u;
                    for (int k = 0; k < 4; k++) {
                        int[] p = origin.clone();
                        if (k == 1 || k == 2) p[one] += s;
                        if (k == 2 || k == 3) p[two] += s;
                        corners[base + k * 3] = p[0] / 2F;
                        corners[base + k * 3 + 1] = p[1] / 2F;
                        corners[base + k * 3 + 2] = p[2] / 2F;
                    }
                    side[count] = (byte) f;
                    argb[count] = cube[4];
                    glow[count] = cube[5] != 0;
                    count++;
                }
            }
            OnePieceMod.LOGGER.info("[SEA] {} : {} cubes, {} faces visibles, longueur {} blocs", kind.id, n, count, (zHi - zLo) / 2);
            return new SeaModel(java.util.Arrays.copyOf(corners, count * 12), java.util.Arrays.copyOf(side, count),
                    java.util.Arrays.copyOf(argb, count), java.util.Arrays.copyOf(glow, count), count, zLo, zHi, skeleton(cubes, zLo, zHi));
        } catch (Exception e) {
            throw new IllegalStateException("modele marin introuvable : " + kind.id, e);
        }
    }
}
