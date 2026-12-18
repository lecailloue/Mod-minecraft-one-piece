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

    private SeaModel(float[] corners, byte[] side, int[] argb, boolean[] glow, int faces, int zMin, int zMax) {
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
                    for (int k = 0; k < 4; k++) {
                        int[] p = origin.clone();
                        if (k == 1 || k == 2) p[u] += s;
                        if (k == 2 || k == 3) p[v] += s;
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
                    java.util.Arrays.copyOf(argb, count), java.util.Arrays.copyOf(glow, count), count, zLo, zHi);
        } catch (Exception e) {
            throw new IllegalStateException("modele marin introuvable : " + kind.id, e);
        }
    }
}
