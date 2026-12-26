package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipNet;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.lecailloue.onepiece.ship.ShipRefit;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * L'onglet Bateau de l'arbre de competences : le bateau ou l'on est (ou le plus proche) au milieu de la carte, amarre a ses deux ameliorations. A gauche
 * ses voiles, cinq niveaux ; a droite ses coffres, trois niveaux. On choisit l'une ou l'autre, et le bouton la paie (voir ShipRefit). Les portraits et
 * les deux images viennent de tools/portraits.py.
 */
final class ShipPanel {
    private static final int[] X = {110, 366}, TINT = {0xFF3CB4F0, 0xFFE89A2C};
    private static final int NODE = 24, NODE_Y = 134, PIP = 8;
    /** Les paliers, de bas en haut ; le dernier des coffres est au coeur de la rose des vents. */
    private static final int[][] PIPS = {{113, 99, 85, 71, 57}, {113, 92, 72}};
    private static final String[] ICONS = {"voiles", "cale"};
    private static final int INK = 0xFF3C220C, SOFT = 0xFF6A4A24;

    private int chosen;

    private static Component word(String key, Object... with) { return Component.translatable("onepiecemod.skills.ship." + key, with); }

    /** Ce que vaut cette amelioration a ce niveau : des noeuds, ou des cases. */
    private static String value(ShipPlan plan, int what, int level) { return what == ShipRefit.SPEED ? ShipRefit.knots(ShipRefit.cruise(plan, level)) : String.valueOf(ShipRefit.room(level)); }

    private static String full(ShipPlan plan, int what, int level) { return word(what == ShipRefit.SPEED ? "knots" : "slots", value(plan, what, level)).getString(); }

    void render(SkillScreen screen, GuiGraphics g, double mx, double my, boolean free, int levels) {
        Minecraft mc = Minecraft.getInstance();
        Font font = mc.font;
        ShipEntity ship = ShipClient.closest();
        if (ship == null) {
            int row = 0;
            for (FormattedCharSequence line : font.split(word("none"), 170)) g.drawString(font, line, 238 - font.width(line) / 2, 96 + row++ * 10, 0xFF4A2E12, false);
            return;
        }
        ShipPlan plan = ship.plan;
        long time = mc.level == null ? 0 : mc.level.getGameTime();

        // le bateau, et les deux amarres qui le tiennent
        for (int side = 0; side < 2; side++) for (int thick = 4; thick > 0; thick -= 2)
            SkillScreen.line(g, side == 0 ? X[0] + NODE / 2 : X[1] - NODE / 2, NODE_Y, side == 0 ? 186 : 290, NODE_Y - 2, thick == 4 ? 0xFF3A200C : 0xFFC89A54, thick);
        ResourceLocation portrait = OnePieceMod.id("textures/gui/ship/" + plan.name + ".png");
        mc.getTextureManager().getTexture(portrait).setFilter(true, false);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(portrait, 168, 51, 140, 92, 0F, 0F, 420, 276, 420, 276);
        RenderSystem.disableBlend();
        screen.text(g, ship.getDisplayName().getString(), 238, 41, INK, 150, 1.2F, false);
        int chests = plan.chests.length;
        screen.text(g, Component.translatable(chests == 1 ? "onepiecemod.skills.ship.now_one" : "onepiecemod.skills.ship.now", ShipRefit.knots(ship.cruise()), chests, ShipRefit.room(ship.refit(ShipRefit.HOLD))).getString(), 238, 149, SOFT, 150, 0.85F, false);

        for (int what = 0; what < 2; what++) {
            int max = ShipRefit.max(plan, what), level = ship.refit(what), x = X[what];
            if (max > 0) SkillScreen.line(g, x, NODE_Y - NODE / 2F, x, PIPS[what][max - 1], 0xFF3A200C, 4);
            if (max > 0) SkillScreen.line(g, x, NODE_Y - NODE / 2F, x, PIPS[what][max - 1], 0xFF8A6030, 2);
            if (level > 0) SkillScreen.line(g, x, NODE_Y - NODE / 2F, x, PIPS[what][level - 1], TINT[what], 2);
            for (int l = 1; l <= max; l++) {
                int px = x - PIP / 2, py = PIPS[what][l - 1] - PIP / 2;
                boolean next = l == level + 1;
                int rim = l <= level ? 0xFF22120A : next ? blink(time) : 0xFF6A4624;
                g.fill(px - 1, py - 1, px + PIP + 1, py + PIP + 1, rim);
                g.fill(px, py, px + PIP, py + PIP, l <= level ? TINT[what] : next ? 0xFFF0D08A : 0xFFA68C64);
                if (l <= level) g.fill(px + 1, py + 1, px + 4, py + 2, 0x90FFFFFF);
                tag(g, font, value(plan, what, l), x, py, what, l <= level ? INK : next ? 0xFF7A4A08 : 0xFF8E7048);
            }
            tag(g, font, value(plan, what, 0), x + (what == 0 ? 7 : -7), NODE_Y - 14, what, INK);
            boolean over = on(mx, my, x, NODE_Y, NODE / 2.0);
            int left = x - NODE / 2, top = NODE_Y - NODE / 2;
            if (what == chosen) g.renderOutline(left - 3, top - 3, NODE + 6, NODE + 6, 0xFFFFFFFF);
            g.fill(left - 1, top - 1, left + NODE + 1, top + NODE + 1, 0xFF22120A);
            g.fill(left, top, left + NODE, top + NODE, level >= max ? 0xFF2F7A34 : 0xFFE0A020);
            g.fill(left + 2, top + 2, left + NODE - 2, top + NODE - 2, over ? 0xFFF0CC8A : 0xFFDDB878);
            g.blit(OnePieceMod.id("textures/gui/ship/" + ICONS[what] + ".png"), x - 10, NODE_Y - 10, 0F, 0F, 20, 20, 20, 20);
            screen.text(g, word("name." + what).getString(), x, 149, INK, 62, 1F, false);
        }

        g.pose().pushPose();
        g.pose().translate(238 - 16, 168, 0);
        g.pose().scale(2, 2, 1);
        g.renderItem(new ItemStack(BuiltInRegistries.ITEM.get(OnePieceMod.id(plan.name))), 0, 0);
        g.pose().popPose();
        details(screen, g, font, mx, my, ship, free, levels);
    }

    private static int blink(long time) { return (time / 8) % 2 == 0 ? 0xFFFFD54A : 0xFFE0A020; }

    private static boolean on(double mx, double my, double x, double y, double r) { return Math.abs(mx - x) <= r && Math.abs(my - y) <= r; }

    /** Le chiffre d'un palier, du cote du bateau. */
    private static void tag(GuiGraphics g, Font font, String text, int x, int y, int what, int color) { g.drawString(font, text, what == 0 ? x + 8 : x - 7 - font.width(text), y, color, false); }

    /** Ce qu'on a choisi, en bas : ce qu'on a, ce qu'on aurait, le prix et le bouton. */
    private void details(SkillScreen screen, GuiGraphics g, Font font, double mx, double my, ShipEntity ship, boolean free, int levels) {
        ShipPlan plan = ship.plan;
        int max = ShipRefit.max(plan, chosen), level = ship.refit(chosen), cost = ShipRefit.cost(plan, chosen, level);
        g.fill(94, 162, 100, 168, TINT[chosen]);
        g.drawString(font, font.plainSubstrByWidth(word("title." + chosen).getString(), 108), 103, 161, INK, false);
        String now = full(plan, chosen, level);
        int y = screen.paragraph(g, max == 0 ? now : Component.translatable("onepiecemod.skills.up.level", level, max).getString() + " : " + now, 94, 173, 118, INK, 0.75F, 2);
        screen.paragraph(g, (level < max ? word("next", full(plan, chosen, level + 1)) : max == 0 ? word("fastest") : word("best." + chosen)).getString(), 94, y + 2, 118, SOFT, 0.75F, 2);
        boolean more = level < max, enough = free || levels >= cost;
        String status = !more ? Component.translatable("onepiecemod.skills.button.max").getString() : free ? Component.translatable("onepiecemod.skills.price_free").getString() : Component.translatable("onepiecemod.skills.price", cost).getString();
        String label = !more ? status : Component.translatable(enough ? "onepiecemod.skills.button.upgrade" : "onepiecemod.skills.button.no_xp").getString();
        screen.text(g, status, 330, 166, !more ? 0xFF2E7D32 : enough ? 0xFF7A4A08 : 0xFFA02820, 108, 1F, false);
        SkillScreen.button(g, more && SkillScreen.onButton(mx, my), !more ? 0xFF2E6B34 : enough ? 0xFFD9A030 : 0xFF6A3A2C);
        screen.text(g, label, 329, 190, !more ? 0xFFD8F4D8 : enough ? 0xFF3A2204 : 0xFFE8C8B8, 98, 1F, false);
    }

    /** Un clic : choisir les voiles ou les coffres, ou payer. */
    boolean click(double mx, double my) {
        ShipEntity ship = ShipClient.closest();
        if (ship == null) return false;
        if (SkillScreen.onButton(mx, my)) {
            if (ship.refit(chosen) < ShipRefit.max(ship.plan, chosen)) PacketDistributor.sendToServer(new ShipNet.Refit(ship.getId(), chosen));
            return true;
        }
        for (int what = 0; what < 2; what++) {
            boolean hit = on(mx, my, X[what], NODE_Y, NODE / 2.0);
            for (int l = 0; l < ShipRefit.max(ship.plan, what); l++) hit |= on(mx, my, X[what] + (what == 0 ? 10 : -10), PIPS[what][l], 16) && Math.abs(my - PIPS[what][l]) < 7;
            if (!hit) continue;
            chosen = what;
            return true;
        }
        return false;
    }
}
