package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.Locale;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;

/** Le panneau de bois qui donne la vitesse a celui qui tient la barre : un noeud vaut un bloc par seconde. Ses images viennent de tools/vitesse.py. */
final class SpeedSign {
    /** A cette vitesse, toutes les cases sont bleues ; au-dela, elles passent a l'or l'une apres l'autre, jusqu'au double. */
    private static final float FULL = 25;
    private static final int WIDE = 128, HIGH = 52, CASES = 13;
    /** Les chiffres, avec leurs empattements ; "k" et "n" pour les noeuds. */
    private static final String SIGNS = "0123456789.-kn ";
    private static final String[][] SHAPES = {
            {".####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."}, {"..##..", "####..", "..##..", "..##..", "..##..", "..##..", "..##..", "######"},
            {".####.", "##..##", "....##", "....##", "..###.", ".##...", "##..##", "######"}, {".####.", "##..##", "....##", "..###.", "....##", "....##", "##..##", ".####."},
            {"...###", "..####", ".##.##", "##..##", "######", "....##", "....##", "...###"}, {"######", "##....", "#####.", "....##", "....##", "##..##", "##..##", ".####."},
            {".####.", "##..##", "##....", "#####.", "##..##", "##..##", "##..##", ".####."}, {"######", "##..##", "....##", "...##.", "...##.", "..##..", "..##..", "..##.."},
            {".####.", "##..##", "##..##", ".####.", "##..##", "##..##", "##..##", ".####."}, {".####.", "##..##", "##..##", "##..##", ".#####", "....##", "##..##", ".####."},
            {"..", "..", "..", "..", "..", "..", "##", "##"}, {"....", "....", "....", "####", "####", "....", "....", "...."},
            {"###....", ".##....", ".##.###", ".##.##.", ".####..", ".##.##.", ".##..##", "####.##"}, {"........", "........", "####.##.", ".######.", ".##..##.", ".##..##.", ".##..##.", "####.###"}, {".."}};

    private SpeedSign() {}

    /** Le haut du panneau est a "top" ; "speed" en blocs par seconde, negative en marche arriere. */
    static void draw(GuiGraphics graphics, float speed, int top) {
        int scale = Math.max(1, (int) Math.round(Minecraft.getInstance().getWindow().getGuiScale())), size = scale > 4 ? 6 : scale, w = WIDE * size, h = HIGH * size;
        // tout se compte en vrais pixels de l'ecran : rien n'est flou
        int r0 = (int) Math.floor(386 / 606.0 * h), r1 = (int) Math.ceil(458 / 606.0 * h);
        ResourceLocation picture = OnePieceMod.id("textures/gui/vitesse/" + size + ".png");
        graphics.pose().pushPose();
        graphics.pose().translate(graphics.guiWidth() / 2 - WIDE / 2, top, 0);
        graphics.pose().pushPose();
        graphics.pose().scale(1F / size, 1F / size, 1);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        graphics.blit(picture, 0, 0, 0, 0, w, h, w, h + 2 * (r1 - r0));
        for (int lap = 0; lap < 2; lap++) {
            int lit = Math.min(CASES, (int) ((Math.abs(speed) / FULL - lap) * CASES + 0.03F));
            if (lit <= 0) break;
            int from = Math.round(304 / 1488F * w), to = Math.round((304.4F + 79.2F * lit) / 1488F * w);
            graphics.blit(picture, from, r0, from, h + lap * (r1 - r0), to - from, r1 - r0, w, h + 2 * (r1 - r0));
        }
        RenderSystem.disableBlend();
        graphics.pose().popPose();
        graphics.pose().scale(1F / scale, 1F / scale, 1);
        String text = String.format(Locale.ROOT, "%.1f kn", Math.abs(speed) < 0.05F ? 0 : speed);
        int cell = Math.max(1, (int) (scale * 1.3F)), gap = Math.max(1, Math.round(cell * 1.4F)), wide = -gap;
        for (int i = 0; i < text.length(); i++) wide += shape(text, i)[0].length() * cell + gap;
        int x = Math.round(66.3F * scale - wide / 2F), y = Math.round(22.6F * scale - 4 * cell), under = Math.max(1, cell / 2);
        for (int layer = 0; layer < 2; layer++) {
            int at = x, color = layer == 0 ? 0xFF170C06 : 0xFFFDEBC6;
            for (int i = 0; i < text.length(); i++) {
                String[] shape = shape(text, i);
                for (int row = 0; row < shape.length; row++) {
                    for (int a = 0, b; a < shape[row].length(); a = b + 1) {
                        for (b = a; b < shape[row].length() && shape[row].charAt(b) == '#'; b++) { }
                        if (b > a) graphics.fill(at + a * cell, y + row * cell + (layer == 0 ? under : 0), at + b * cell, y + (row + 1) * cell + (layer == 0 ? under : 0), color);
                    }
                }
                at += shape[0].length() * cell + gap;
            }
        }
        graphics.pose().popPose();
    }

    private static String[] shape(String text, int i) { return SHAPES[Math.max(0, SIGNS.indexOf(text.charAt(i)))]; }
}
