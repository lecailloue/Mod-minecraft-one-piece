package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Haki;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.network.PacketDistributor;

/** L'onglet Haki de l'arbre de competences : l'oeil de l'observation, et les cinq niveaux de sa vision du futur (voir Haki). L'image : tools/gumicons.py. */
final class HakiPanel {
    private static final ResourceLocation EYE = OnePieceMod.id("textures/gui/skill/haki_future.png");
    private static final int X = 238, NODE = 24, NODE_Y = 134, PIP = 12, TINT = 0xFFE0445A, INK = 0xFF3C220C, SOFT = 0xFF6A4A24;
    /** Les cinq niveaux, en arc au-dessus de l'oeil. */
    private static final int[][] PIPS = {{134, 118}, {176, 84}, {238, 70}, {300, 84}, {342, 118}};

    void render(SkillScreen screen, GuiGraphics g, double mx, double my, boolean free, int levels) {
        Minecraft mc = Minecraft.getInstance();
        Font font = mc.font;
        int level = ClientState.future;
        long time = mc.level == null ? 0 : mc.level.getGameTime();
        int blink = (time / 8) % 2 == 0 ? 0xFFFFD54A : 0xFFE0A020;
        screen.text(g, Component.translatable("onepiecemod.haki.observation").getString(), X, 42, INK, 250, 1.2F, false);
        for (int l = 0; l < Haki.MAX; l++) {
            SkillScreen.line(g, X, NODE_Y, PIPS[l][0], PIPS[l][1], 0xFF3A200C, 4);
            SkillScreen.line(g, X, NODE_Y, PIPS[l][0], PIPS[l][1], l < level ? TINT : 0xFF8A6030, 2);
        }
        for (int l = 0; l < Haki.MAX; l++) {
            int x = PIPS[l][0] - PIP / 2, y = PIPS[l][1] - PIP / 2;
            boolean have = l < level, next = l == level;
            g.fill(x - 1, y - 1, x + PIP + 1, y + PIP + 1, have ? 0xFF22120A : next ? blink : 0xFF6A4624);
            g.fill(x, y, x + PIP, y + PIP, have ? TINT : next ? 0xFFF0D08A : 0xFFA68C64);
            screen.text(g, String.valueOf(l + 1), PIPS[l][0], y + 2, have ? 0xFFFFFFFF : INK, PIP, 1F, false);
        }
        int left = X - NODE / 2 - 6, top = NODE_Y - NODE / 2 - 6, size = NODE + 12;
        g.fill(left - 1, top - 1, left + size + 1, top + size + 1, 0xFF22120A);
        g.fill(left, top, left + size, top + size, level > 0 ? 0xFF2F7A34 : 0xFFE0A020);
        g.fill(left + 2, top + 2, left + size - 2, top + size - 2, 0xFFDDB878);
        g.blit(EYE, X - 15, NODE_Y - 15, 30, 30, 0F, 0F, 20, 20, 20, 20);

        g.fill(94, 162, 100, 168, TINT);
        g.drawString(font, font.plainSubstrByWidth(Component.translatable("onepiecemod.haki.future").getString(), 108), 103, 161, INK, false);
        int y = screen.paragraph(g, Component.translatable("onepiecemod.skills.up.level", level, Haki.MAX).getString(), 94, 173, 118, INK, 0.75F, 1);
        screen.paragraph(g, Component.translatable(level == 0 ? "onepiecemod.haki.future.first" : "onepiecemod.haki.future.desc").getString(), 94, y + 1, 118, SOFT, 0.75F, 4);
        g.blit(EYE, X - 13, 171, 26, 26, 0F, 0F, 20, 20, 20, 20);
        int cost = Haki.cost(level);
        boolean more = level < Haki.MAX, enough = free || levels >= cost;
        String status = !more ? Component.translatable("onepiecemod.skills.button.max").getString() : free ? Component.translatable("onepiecemod.skills.price_free").getString() : Component.translatable("onepiecemod.skills.price", cost).getString();
        String label = !more ? status : Component.translatable(!enough ? "onepiecemod.skills.button.no_xp" : level == 0 ? "onepiecemod.skills.button.unlock" : "onepiecemod.skills.button.upgrade").getString();
        screen.text(g, status, 330, 170, !more ? 0xFF2E7D32 : enough ? 0xFF7A4A08 : 0xFFA02820, 108, 1F, false);
        SkillScreen.button(g, more && SkillScreen.onButton(mx, my), !more ? 0xFF2E6B34 : enough ? 0xFFD9A030 : 0xFF6A3A2C);
        screen.text(g, label, 329, 190, !more ? 0xFFD8F4D8 : enough ? 0xFF3A2204 : 0xFFE8C8B8, 98, 1F, false);
    }

    /** Un clic sur le bouton, ou sur le prochain niveau : on le paie. */
    boolean click(double mx, double my) {
        if (ClientState.future >= Haki.MAX) return false;
        int[] next = PIPS[ClientState.future];
        if (!SkillScreen.onButton(mx, my) && (Math.abs(mx - next[0]) > PIP / 2.0 + 2 || Math.abs(my - next[1]) > PIP / 2.0 + 2)) return false;
        PacketDistributor.sendToServer(new Net.LearnHaki());
        return true;
    }
}
