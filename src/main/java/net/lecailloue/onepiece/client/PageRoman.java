package net.lecailloue.onepiece.client;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/** Une fenetre mesuree dans une page de 384 sur 240, agrandie a l'ecran : de quoi ecrire, des boutons de bois, des choses a survoler. */
abstract class PageRoman extends Screen {
    protected static final int L = 384, H = 240, ENCRE = 0xFF3E2414, PALE = 0xFF8A6238, ROUGE = 0xFF9A2A22, OR = 0xFFF2D28A, VERT = 0xFF4E7A2E;

    /** Ce qu'on peut cliquer, dans les mesures de la page. */
    protected record Zone(float x, float y, float l, float h, Runnable geste) {
        boolean la(double mx, double my) { return mx >= x && my >= y && mx < x + l && my < y + h; }
    }

    protected final List<Zone> zones = new ArrayList<>();
    protected float s, x0, y0;
    protected double mx, my;
    protected ItemStack montre;
    /** Les planches prennent le turquoise et le rose d'Elyshimasi. */
    protected boolean ely;

    protected PageRoman(Component titre) { super(titre); }

    @Override
    public boolean isPauseScreen() { return false; }

    @Override
    protected void init() {
        s = Math.min((width - 12F) / L, (height - 12F) / H);
        x0 = (width - L * s) / 2;
        y0 = (height - H * s) / 2;
    }

    protected abstract void page(GuiGraphics g, float partial);

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.render(g, mouseX, mouseY, partial);
        zones.clear();
        montre = null;
        mx = (mouseX - x0) / s;
        my = (mouseY - y0) / s;
        g.pose().pushPose();
        g.pose().translate(x0, y0, 0);
        g.pose().scale(s, s, 1);
        page(g, partial);
        g.pose().popPose();
        if (montre != null) g.renderTooltip(font, montre, mouseX, mouseY);
    }

    protected boolean sur(float x, float y, float l, float h) { return mx >= x && my >= y && mx < x + l && my < y + h; }

    protected void mot(GuiGraphics g, Component t, float x, float y, float k, int couleur, boolean milieu) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(k, k, 1);
        g.drawString(font, t, milieu ? -font.width(t) / 2 : 0, 0, couleur, false);
        g.pose().popPose();
    }

    /** Un texte qui revient a la ligne. Rend la hauteur prise. */
    protected float bloc(GuiGraphics g, Component t, float x, float y, float l, float k, int couleur) {
        List<FormattedCharSequence> lignes = font.split(t, (int) (l / k));
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(k, k, 1);
        for (int i = 0; i < lignes.size(); i++) g.drawString(font, lignes.get(i), 0, i * 10, couleur, false);
        g.pose().popPose();
        return lignes.size() * 10 * k;
    }

    /** Une planche de bois au bord dore. */
    protected void planche(GuiGraphics g, float x, float y, float l, float h, Component t, int signe, Runnable geste) {
        boolean dessus = sur(x, y, l, h);
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        int n = (int) l, b = (int) h;
        g.fill(1, 0, n - 1, b, 0xFF2C1610);
        g.fill(0, 1, n, b - 1, 0xFF2C1610);
        g.fill(1, 1, n - 1, b - 1, ely ? dessus ? 0xFFD65E8C : 0xFF2C6E78 : dessus ? 0xFFB23A2C : 0xFF7A4A2E);
        g.fill(1, 1, n - 1, 2, ely ? dessus ? 0xFFF7A4C0 : 0xFF57A8AC : dessus ? 0xFFE27A5A : 0xFFA87048);
        g.fill(1, b - 2, n - 1, b - 1, ely ? dessus ? 0xFF9C3A62 : 0xFF1D4C56 : dessus ? 0xFF7E221C : 0xFF55301E);
        if (!dessus) for (int i = 0; i < 3; i++) g.fill(4 + i * 31 % Math.max(8, n - 24), 4 + i * 4, Math.min(n - 3, 24 + i * 47 % Math.max(20, n - 8)), 5 + i * 4, 0x18000000);
        g.renderOutline(2, 2, n - 4, b - 4, dessus ? 0xA0FFE0A0 : 0x50F2D28A);
        g.pose().popPose();
        float k = Math.min(0.82F, (l - (signe == 0 ? 10 : 20)) / font.width(t));
        if (signe != 0) mot(g, Component.literal(String.valueOf((char) signe)).withStyle(net.minecraft.ChatFormatting.BOLD), x + 6, y + h / 2 - 4, 1, 0xFFFFC93C, false);
        mot(g, t, signe == 0 ? x + l / 2 : x + 15, y + h / 2 - 4 * k, k, 0xFFFFF0D0, signe == 0);
        zones.add(new Zone(x, y, l, h, geste));
    }

    /** Des recompenses, en petites cases. Rend ou l'on s'arrete. */
    protected float cases(GuiGraphics g, List<ItemStack> quoi, float x, float y) {
        for (ItemStack pile : quoi) {
            g.pose().pushPose();
            g.pose().translate(x, y, 0);
            g.fill(0, 0, 18, 18, 0x50603818);
            g.renderOutline(0, 0, 18, 18, 0xFFA87838);
            g.renderItem(pile, 1, 1);
            g.renderItemDecorations(font, pile, 1, 1);
            g.pose().popPose();
            if (sur(x, y, 18, 18)) montre = pile;
            x += 20;
        }
        return x;
    }

    /** Ce que donne une mission, vu d'ici : l'argent, puis les objets. */
    protected static List<ItemStack> gains(net.lecailloue.onepiece.world.Quetes.Quete q) {
        List<ItemStack> l = new ArrayList<>();
        int b = q.berrys() / 100;
        int[] n = {b % 10, b / 10 % 10, b / 100};
        for (int i = 2; i >= 0; i--) if (n[i] > 0) l.add(new ItemStack(net.lecailloue.onepiece.OnePieceMod.BERRYS.get(i).get(), n[i]));
        q.gain().forEach(o -> l.add(o.pile()));
        return l;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int bouton) {
        double a = (mouseX - x0) / s, b = (mouseY - y0) / s;
        if (bouton == 0) for (Zone z : List.copyOf(zones)) if (z.la(a, b)) {
            z.geste.run();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, bouton);
    }
}
