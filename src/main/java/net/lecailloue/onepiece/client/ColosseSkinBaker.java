package net.lecailloue.onepiece.client;

import java.util.Arrays;

/**
 * Fabrique la texture du colosse a partir du skin 64x64 de n'importe quel joueur.
 * Classe independante de Minecraft : toutes les images sont des tableaux de pixels ARGB (0xAARRGGBB), ligne par ligne.
 */
public final class ColosseSkinBaker {
    private ColosseSkinBaker() {}

    /** Zones ou la 2e couche du skin (veste, manches, pantalon) est posee sur la 1re : x, y, largeur, hauteur, decalage x, decalage y. */
    private static final int[][] COUCHES = {
        {16, 16, 24, 16, 0, 16}, {40, 16, 16, 16, 0, 16}, {0, 16, 16, 16, 0, 16}, {16, 48, 16, 16, -16, 0}, {32, 48, 16, 16, 16, 0}
    };

    /**
     * @param base    colosse_base.png    (bras, ceinture, effets)
     * @param carte   colosse_carte.png   (rouge = x dans le skin, vert = y, bleu = ombre * 128)
     * @param marques colosse_marques.png (bandes cramoisies) ou null pour ne pas les mettre
     * @param skin    skin du joueur, 64x64
     * @return la texture finale, de la meme taille que la base
     */
    public static int[] fabriquer(int[] base, int[] carte, int[] marques, int[] skin) {
        int[] plat = Arrays.copyOf(skin, 64 * 64);
        for (int[] c : COUCHES)
            for (int y = c[1]; y < c[1] + c[3]; y++)
                for (int x = c[0]; x < c[0] + c[2]; x++) {
                    int dessus = skin[(y + c[5]) * 64 + x + c[4]];
                    if ((dessus >>> 24) > 127) plat[y * 64 + x] = dessus;
                }
        int[] sortie = base.clone();
        for (int i = 0; i < sortie.length; i++) {
            int m = carte[i];
            if ((m >>> 24) != 0) {
                int p = plat[((m >> 8) & 255) * 64 + ((m >> 16) & 255)];
                int k = m & 255;
                sortie[i] = (p >>> 24) > 127
                    ? 0xFF000000 | ombre((p >> 16) & 255, k) << 16 | ombre((p >> 8) & 255, k) << 8 | ombre(p & 255, k)
                    : 0;
            }
            if (marques != null && (marques[i] >>> 24) != 0) sortie[i] = marques[i];
        }
        return sortie;
    }

    private static int ombre(int couleur, int k) { return Math.min(255, couleur * k / 128); }
}
