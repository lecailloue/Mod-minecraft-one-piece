package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.world.Chart;
import net.lecailloue.onepiece.world.Islands;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;

/** La carte posee sur la table de l'Hirondelle : toute la route de Grand Line, du depart (a gauche) a Laugh Tale (a droite), et le bateau dessus. */
final class ChartScreen extends Screen {
    private static final int INK = 0xFF5A3C22, PAPER = 0xFFEBDCB2, SHADE = 0xFFD8C08A, RED = 0xFFB3261E;
    private final ShipEntity ship;
    private int left, top, wide, tall;

    ChartScreen(ShipEntity ship) {
        super(Component.translatable("onepiecemod.bateau.carte_titre"));
        this.ship = ship;
    }

    @Override
    public boolean isPauseScreen() { return false; }

    @Override
    protected void init() {
        int[] edge = Chart.EDGE;
        double ratio = (edge[1] - edge[0]) / (double) (edge[3] - edge[2]);
        wide = Math.min(width - 28, (int) ((height - 78) / ratio));
        tall = (int) (wide * ratio);
        left = (width - wide) / 2;
        top = (height - tall) / 2;
    }

    /** Le nord est a droite : la route se lit comme une phrase. */
    private int px(double z) { return left + (int) Math.round(wide * (Chart.EDGE[3] - z) / (Chart.EDGE[3] - Chart.EDGE[2])); }

    private int py(double x) { return top + (int) Math.round(tall * (x - Chart.EDGE[0]) / (Chart.EDGE[1] - Chart.EDGE[0])); }

    private static void disc(GuiGraphics g, int x, int y, int r, int color) {
        for (int dy = -r; dy <= r; dy++) {
            int half = (int) Math.round(Math.sqrt(r * r + r * 0.6 - dy * dy));
            g.fill(x - half, y + dy, x + half + 1, y + dy + 1, color);
        }
    }

    private void words(GuiGraphics g, Component text, int x, int y, float scale, int color) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(scale, scale, 1);
        g.drawString(font, text, -font.width(text) / 2, 0, color, false);
        g.pose().popPose();
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.renderBackground(g, mouseX, mouseY, partial);
        g.fill(left - 10, top - 22, left + wide + 10, top + tall + 26, 0xFF3A2614);
        g.fill(left - 8, top - 20, left + wide + 8, top + tall + 24, PAPER);
        g.renderOutline(left - 5, top - 5, wide + 10, tall + 10, INK);
        // les plis du papier et le quadrillage du navigateur
        for (int i = 1; i < 12; i++) g.fill(left + wide * i / 12, top, left + wide * i / 12 + 1, top + tall, i % 3 == 0 ? SHADE : 0x40D8C08A);
        for (int i = 1; i < 4; i++) g.fill(left, top + tall * i / 4, left + wide, top + tall * i / 4 + 1, 0x60D8C08A);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.render(g, mouseX, mouseY, partial);
        words(g, title, left + wide / 2, top - 16, 1, INK);
        for (Chart.Point islet : Chart.ISLETS) g.fill(px(islet.z()), py(islet.x()), px(islet.z()) + 2, py(islet.x()) + 2, 0xFF9A7B4C);
        float small = Mth.clamp(wide / 900F, 0.5F, 0.9F);
        int r = Math.max(3, wide / 130);
        boolean here = minecraft.level != null && minecraft.level.dimension() == Travel.GRAND_LINE;
        Islands.Island near = null, pointed = null;
        for (Islands.Island island : Islands.ALL) {
            int x = px(island.z()), y = py(island.x()), size = island.radius() > 500 ? r + 2 : r;
            disc(g, x, y, size + 1, INK);
            disc(g, x, y, size, 0xFF000000 | island.color());
            // une colonne sur deux ecrit au-dessus, pour que les noms ne se touchent pas
            boolean above = Math.floorMod(Math.round(island.z() / 6500F), 2) == 0;
            words(g, name(island), x, above ? y - size - 3 - (int) (9 * small) : y + size + 4, small, INK);
            if (Math.abs(mouseX - x) <= size + 2 && Math.abs(mouseY - y) <= size + 2) pointed = island;
            if (here && (near == null || far(island) < far(near))) near = island;
        }
        Component line;
        if (here) {
            int x = px(ship.getZ()), y = py(ship.getX());
            // une croix rouge, et la route devant l'etrave
            double a = Math.toRadians(ship.getYRot()), ahead = Math.cos(a), side = -Math.sin(a);
            for (int i = 4; i < 13; i += 2) g.fill(x + (int) Math.round(-ahead * i), y + (int) Math.round(side * i), x + (int) Math.round(-ahead * i) + 1, y + (int) Math.round(side * i) + 1, RED);
            for (int i = -3; i <= 3; i++) {
                g.fill(x + i, y + i, x + i + 2, y + i + 1, RED);
                g.fill(x + i, y - i, x + i + 2, y - i + 1, RED);
            }
            line = Component.translatable("onepiecemod.bateau.carte_ici", (int) ship.getX(), (int) ship.getZ(), name(near), (int) Math.sqrt(far(near)));
        } else line = Component.translatable("onepiecemod.bateau.carte_ailleurs");
        if (pointed != null) line = Component.translatable("onepiecemod.bateau.carte_ile", name(pointed), pointed.x(), pointed.z());
        words(g, line, left + wide / 2, top + tall + 10, Math.min(1, (wide - 10F) / font.width(line)), INK);
    }

    private static Component name(Islands.Island island) { return Component.translatable("biome.onepiecemod." + island.key()); }

    private double far(Islands.Island island) { return Mth.square(island.x() - ship.getX()) + Mth.square(island.z() - ship.getZ()); }
}
