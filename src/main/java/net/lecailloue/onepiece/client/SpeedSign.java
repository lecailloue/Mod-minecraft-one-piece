package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.Locale;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;

/**
 * Le petit panneau de bois qui donne la vitesse a celui qui tient la barre, juste au-dessus de sa barre de vie : un noeud vaut un bloc par seconde. Ses
 * images viennent de tools/vitesse.py : le panneau, la bande des cases bleues, celle des cases d'or, puis les signes du nombre.
 */
final class SpeedSign {
    /** A cette vitesse, toutes les cases sont bleues ; au-dela, elles passent a l'or l'une apres l'autre, jusqu'au double. */
    private static final float FULL = 25;
    private static final int WIDE = 48, HIGH = 20, CASES = 13;
    /** Les signes, dans l'ordre de l'image, et leur largeur en demi-pixels d'interface. */
    private static final String SIGNS = "0123456789.-kn";
    private static final int[] COLUMNS = {6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 2, 4, 7, 8};

    private SpeedSign() {}

    /** "speed" en blocs par seconde, negative en marche arriere. */
    static void draw(GuiGraphics graphics, float speed) {
        Minecraft mc = Minecraft.getInstance();
        // tout se compte en vrais pixels de l'ecran : rien n'est flou
        int s = Math.max(1, Math.min(6, (int) Math.round(mc.getWindow().getGuiScale()))), w = WIDE * s, h = HIGH * s;
        int r0 = (int) Math.floor(386 / 606.0 * h), strip = (int) Math.ceil(458 / 606.0 * h) - r0, tall = (int) Math.ceil(4.25 * s) + 1, tw = w + 16, th = h + 2 * strip + tall;
        ResourceLocation picture = OnePieceMod.id("textures/gui/vitesse/" + s + ".png");
        graphics.pose().pushPose();
        // il se pose sur la derniere rangee : les coeurs, l'armure ou les bulles d'air
        graphics.pose().translate(graphics.guiWidth() / 2 - WIDE / 2, graphics.guiHeight() - Math.max(mc.gui.leftHeight, mc.gui.rightHeight) + 7 - HIGH, 0);
        graphics.pose().scale(1F / s, 1F / s, 1);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        graphics.blit(picture, 0, 0, 0, 0, w, h, tw, th);
        for (int lap = 0; lap < 2; lap++) {
            int lit = Math.min(CASES, (int) ((Math.abs(speed) / FULL - lap) * CASES + 0.03F));
            if (lit <= 0) break;
            int from = Math.round(304 / 1488F * w), to = Math.round((304.4F + 79.2F * lit) / 1488F * w);
            graphics.blit(picture, from, r0, from, h + lap * strip, to - from, strip, tw, th);
        }
        String text = String.format(Locale.ROOT, "%.1f kn", Math.abs(speed) < 0.05F ? 0 : speed);
        int gap = Math.max(1, s / 2), wide = -gap;
        for (int i = 0; i < text.length(); i++) wide += width(text.charAt(i), s) + gap;
        int x = Math.round(24.86F * s - wide / 2F), y = Math.round(6.65F * s);
        for (int i = 0; i < text.length(); i++) {
            int sign = SIGNS.indexOf(text.charAt(i)), at = 0;
            for (int k = 0; k < sign; k++) at += (COLUMNS[k] * s + 1) / 2 + 1;
            if (sign >= 0) graphics.blit(picture, x, y, at, h + 2 * strip, width(text.charAt(i), s), tall, tw, th);
            x += width(text.charAt(i), s) + gap;
        }
        RenderSystem.disableBlend();
        graphics.pose().popPose();
    }

    /** La largeur de ce signe, en pixels de l'ecran ; une espace est mince. */
    private static int width(char sign, int s) {
        int i = SIGNS.indexOf(sign);
        return ((i < 0 ? 2 : COLUMNS[i]) * s + 1) / 2;
    }
}
