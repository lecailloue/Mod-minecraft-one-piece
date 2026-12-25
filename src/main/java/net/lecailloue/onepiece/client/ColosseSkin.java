package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.NativeImage;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.opengl.GL11;

import java.io.IOException;
import java.io.InputStream;
import java.util.Arrays;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * La texture du Colosse, faite une fois avec le skin de chaque joueur (voir ColosseSkinBaker) puis gardee : visage, cheveux, haut, manches,
 * pantalon, chaussures et peau viennent du skin ; les bras de cristal, la ceinture et les effets sont fixes.
 */
final class ColosseSkin {
    /** Celle du pack, avec son skin d'exemple : en secours. */
    private static final ResourceLocation EXAMPLE = OnePieceMod.id("textures/entity/zoan_colosse.png");
    private static final int W = 512, H = 1024, SKIN = 64, KEEP = 24;
    /** Une texture faite, l'empreinte du skin qui a servi, et quand (0 : verifiee, on n'y revient plus). */
    private record Made(ResourceLocation texture, int print, long when) {}

    /** Du skin vers la texture faite avec lui, la moins utilisee d'abord. Le skin en ligne a son propre nom : quand il arrive, on refait. */
    private static final Map<ResourceLocation, Made> MADE = new LinkedHashMap<>(16, 0.75F, true);
    /** Un skin en ligne peut s'annoncer un instant avant ses vrais pixels : deux secondes plus tard, on regarde s'il a change. */
    private static final long CHECK = 2000;
    private static int[] base, map, marks;
    private static int count;
    private static boolean warned;

    /** Sur le fil du rendu, bien sur. */
    static ResourceLocation of(AbstractClientPlayer player) {
        PlayerSkin skin = player.getSkin();
        Made made = MADE.get(skin.texture());
        long now = Util.getMillis();
        if (made != null && (made.when == 0 || now - made.when < CHECK)) return made.texture;
        try {
            int[] pixels = pixels(skin);
            int print = Arrays.hashCode(pixels);
            if (made != null && made.print == print) made = new Made(made.texture, print, 0);
            else {
                if (made != null) release(made.texture);
                made = new Made(bake(pixels), print, now);
            }
        } catch (IOException | RuntimeException e) {
            if (!warned) OnePieceMod.LOGGER.warn("Colosse : le skin {} n'a pas pu etre lu", skin.texture(), e);
            warned = true;
            made = new Made(EXAMPLE, 0, now);
        }
        MADE.put(skin.texture(), made);
        if (MADE.size() > KEEP) {
            Iterator<Made> oldest = MADE.values().iterator();
            release(oldest.next().texture);
            oldest.remove();
        }
        return made.texture;
    }

    /** On quitte le monde : les textures faites sont rendues. */
    static void clear() {
        MADE.values().forEach(made -> release(made.texture));
        MADE.clear();
    }

    private static void release(ResourceLocation made) {
        if (!made.equals(EXAMPLE)) Minecraft.getInstance().getTextureManager().release(made);
    }

    private static ResourceLocation bake(int[] skin) throws IOException {
        if (base == null) {
            map = read("colosse_carte");
            marks = read("colosse_marques");
            base = read("colosse_base");
        }
        int[] made = ColosseSkinBaker.fabriquer(base, map, marks, skin);
        NativeImage image = new NativeImage(W, H, false);
        for (int i = 0; i < made.length; i++) image.setPixelRGBA(i % W, i / W, swap(made[i]));
        ResourceLocation id = OnePieceMod.id("colosse/" + count++);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        return id;
    }

    private static int[] read(String name) throws IOException {
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(OnePieceMod.id("textures/entity/colosse/" + name + ".png")); NativeImage image = NativeImage.read(in)) {
            if (image.getWidth() != W || image.getHeight() != H) throw new IOException(name + " : " + image.getWidth() + " x " + image.getHeight());
            int[] out = new int[W * H];
            for (int i = 0; i < out.length; i++) out[i] = swap(image.getPixelRGBA(i % W, i / W));
            return out;
        }
    }

    /** Les pixels du skin, avec des bras de quatre pixels. */
    private static int[] pixels(PlayerSkin skin) throws IOException { return skin.model() == PlayerSkin.Model.SLIM ? widen(raw(skin)) : raw(skin); }

    /** Les pixels du skin tel que la carte graphique l'a : le meme chemin pour un skin en ligne, un skin par defaut ou un skin plus fin. */
    static int[] raw(PlayerSkin skin) throws IOException {
        AbstractTexture texture = Minecraft.getInstance().getTextureManager().getTexture(skin.texture());
        texture.bind();
        int w = GlStateManager._getTexLevelParameter(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH), h = GlStateManager._getTexLevelParameter(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_HEIGHT);
        if (w < SKIN || w != h) throw new IOException("skin de " + w + " x " + h);
        int[] out = new int[SKIN * SKIN];
        try (NativeImage image = new NativeImage(w, h, false)) {
            image.downloadTexture(0, false);
            for (int i = 0; i < out.length; i++) out[i] = swap(image.getPixelRGBA(i % SKIN * w / SKIN, i / SKIN * h / SKIN));
        }
        return out;
    }

    /** Un skin a bras fins (trois pixels) : la carte attend des bras de quatre, on double la colonne du milieu. */
    private static int[] widen(int[] skin) {
        int[] out = skin.clone(), third = {0, 1, 1, 2};
        for (int[] arm : new int[][]{{40, 16}, {40, 32}, {32, 48}, {48, 48}}) for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) {
            int from = y < 4 ? (x < 4 || x > 11 ? x : x < 8 ? 4 + third[x - 4] : 7 + third[x - 8])
                    : x < 4 ? x : x < 8 ? 4 + third[x - 4] : x < 12 ? x - 1 : 11 + third[x - 12];
            out[(arm[1] + y) * SKIN + arm[0] + x] = skin[(arm[1] + y) * SKIN + arm[0] + from];
        }
        return out;
    }

    /** Le jeu range ses pixels en bleu, vert, rouge ; ColosseSkinBaker en rouge, vert, bleu. */
    private static int swap(int pixel) { return pixel & 0xFF00FF00 | pixel >> 16 & 0xFF | (pixel & 0xFF) << 16; }

    private ColosseSkin() {}
}
