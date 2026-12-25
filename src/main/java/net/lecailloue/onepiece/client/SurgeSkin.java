package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.Util;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;

import java.io.IOException;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;

/** Quels pixels d'un skin se voient : ceux de la couche du dessus (cheveux, veste, manches) sont souvent presque tous transparents. */
final class SurgeSkin {
    /** "pixels" : 64 x 64, ou null si le skin n'a pas pu etre lu ; "worn" : ce morceau du corps a quelque chose sur lui. */
    record Seen(boolean[] pixels, boolean[] worn, int print, long when) {}

    private static final int KEEP = 32;
    /** Un skin en ligne peut s'annoncer un instant avant ses vrais pixels : deux secondes plus tard, on le relit. */
    private static final long CHECK = 2000;
    private static final Map<ResourceLocation, Seen> SEEN = new LinkedHashMap<>(16, 0.75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<ResourceLocation, Seen> eldest) { return size() > KEEP; }
    };
    private static boolean warned;

    /** Sur le fil du rendu. */
    static Seen of(PlayerSkin skin) {
        Seen seen = SEEN.get(skin.texture());
        long now = Util.getMillis();
        if (seen != null && (seen.when == 0 || now - seen.when < CHECK)) return seen;
        try {
            int[] raw = ColosseSkin.raw(skin);
            int print = Arrays.hashCode(raw);
            if (seen != null && seen.print == print) seen = new Seen(seen.pixels, seen.worn, print, 0);
            else {
                boolean[] pixels = new boolean[raw.length];
                for (int i = 0; i < raw.length; i++) pixels[i] = raw[i] >>> 24 > 25;
                seen = new Seen(pixels, SuppleBody.worn(pixels), print, now);
            }
        } catch (IOException | RuntimeException e) {
            if (!warned) OnePieceMod.LOGGER.warn("Seconde forme : le skin {} n'a pas pu etre lu", skin.texture(), e);
            warned = true;
            seen = new Seen(null, new boolean[SuppleBody.PARTS], 0, now);
        }
        SEEN.put(skin.texture(), seen);
        return seen;
    }

    private SurgeSkin() {}
}
