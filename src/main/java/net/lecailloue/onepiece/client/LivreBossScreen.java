package net.lecailloue.onepiece.client;

import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.LivreBoss;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/**
 * Le livre des boss, ouvert (world/LivreBoss) : d'abord la table, puis une double page pour chacun. A gauche il se tient dans son cadre, et on peut le faire tourner ; a droite, comment l'appeler, pas a pas.
 * Les pastilles rouges menent sur place, le sceau du bas l'appelle tout de suite. Tout est mesure dans une double page de 384 sur 240, agrandie a la fenetre.
 */
public final class LivreBossScreen extends Screen {
    private static final ResourceLocation IMAGE = OnePieceMod.id("textures/gui/livre_boss.png");
    private static final int L = 384, H = 240, ENCRE = 0xFF3E2414, PALE = 0xFF8A6238, ROUGE = 0xFF9A2A22, OR = 0xFFF2D28A;

    /** Ce qu'on peut cliquer, dans les mesures de la page. */
    private record Zone(float x, float y, float l, float h, Runnable geste, Component bulle) {
        boolean la(double mx, double my) { return mx >= x && my >= y && mx < x + l && my < y + h; }
    }

    private final List<Zone> zones = new ArrayList<>();
    private int page;
    private float s, x0, y0, tour;
    private LivingEntity lui;
    private boolean casse;
    private int age;

    private LivreBossScreen(int page) {
        super(Component.translatable("item.onepiecemod.livre_boss"));
        this.page = page;
    }

    /** Ouvre le livre : 0, la table ; ensuite, un boss par double page. */
    public static void ouvre(int page) { Minecraft.getInstance().setScreen(new LivreBossScreen(page)); }

    @Override
    public boolean isPauseScreen() { return false; }

    @Override
    protected void init() {
        s = Math.min((width - 12F) / L, (height - 12F) / H);
        x0 = (width - L * s) / 2;
        y0 = (height - H * s) / 2;
        va(page);
    }

    private LivreBoss.Boss boss() { return page == 0 ? null : LivreBoss.TOUS.get(page - 1); }

    private void va(int p) {
        page = Math.floorMod(p, LivreBoss.TOUS.size() + 1);
        lui = null;
        casse = false;
        tour = 0;
        age = 0;
        if (page > 0 && minecraft.level != null) lui = boss().qui().get().create(minecraft.level);
    }

    private void tourne(int p) {
        va(p);
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1));
    }

    private void commande(String c) {
        onClose();
        if (minecraft.player != null) minecraft.player.connection.sendCommand("livre_boss " + c);
    }

    @Override
    public void tick() {
        age++;
        if (lui != null) lui.tickCount++;
    }

    // ------------------------------------------------------------------ ecrire

    private void mot(GuiGraphics g, Component t, float x, float y, float k, int couleur, boolean milieu) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(k, k, 1);
        g.drawString(font, t, milieu ? -font.width(t) / 2 : 0, 0, couleur, false);
        g.pose().popPose();
    }

    /** Un texte qui revient a la ligne. Rend la hauteur prise. */
    private float bloc(GuiGraphics g, Component t, float x, float y, float l, float k, int couleur) {
        List<FormattedCharSequence> lignes = font.split(t, (int) (l / k));
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(k, k, 1);
        for (int i = 0; i < lignes.size(); i++) g.drawString(font, lignes.get(i), 0, i * 10, couleur, false);
        g.pose().popPose();
        return lignes.size() * 10 * k;
    }

    private static Component dit(String cle, Object... quoi) { return Component.translatable("onepiecemod.livre." + cle, quoi); }

    /** Une pastille de cire, avec son chiffre ou sa fleche. */
    private void pastille(GuiGraphics g, float x, float y, String signe, boolean dessus, Runnable geste, Component bulle) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        int c = dessus ? 0xFFC8443A : ROUGE;
        g.fill(1, 0, 10, 11, 0xFF5E1612);
        g.fill(0, 1, 11, 10, 0xFF5E1612);
        g.fill(1, 1, 10, 10, c);
        g.fill(2, 1, 9, 2, dessus ? 0xFFE67A68 : 0xFFC25A4C);
        g.pose().popPose();
        mot(g, Component.literal(signe), x + 5.5F + 0.3F, y + 2.4F, 0.8F, 0xFFFFF0D0, true);
        zones.add(new Zone(x, y, 11, 11, geste, bulle));
    }

    private void bouton(GuiGraphics g, float x, float y, float l, Component t, boolean dessus, Runnable geste, Component bulle) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        int n = (int) l;
        g.fill(0, 0, n, 15, 0xFF4E1410);
        g.fill(1, 1, n - 1, 14, dessus ? 0xFFC8443A : ROUGE);
        g.fill(2, 2, n - 2, 3, dessus ? 0xFFE67A68 : 0xFFC25A4C);
        g.renderOutline(2, 2, n - 4, 11, 0x60F2D28A);
        g.pose().popPose();
        mot(g, t, x + l / 2, y + 4.4F, 0.78F, OR, true);
        zones.add(new Zone(x, y, l, 15, geste, bulle));
    }

    // ------------------------------------------------------------------ la page

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.renderBackground(g, mouseX, mouseY, partial);
        g.pose().pushPose();
        g.pose().translate(x0, y0, 0);
        g.pose().scale(s, s, 1);
        if (page > 0) g.blit(IMAGE, 0, 0, L, H, 0, 0, 768, 480, 768, 480);
        else {   // la table : deux pages de droite, sans le cadre
            g.pose().pushPose();
            g.blit(IMAGE, L / 2, 0, L / 2, H, 384, 0, 384, 480, 768, 480);
            g.blit(IMAGE, 0, 0, 14, H, 0, 0, 28, 480, 768, 480);
            g.blit(IMAGE, 14, 0, L / 2 - 14, 46, 28, 0, 356, 92 - 8, 768, 480);
            g.blit(IMAGE, 14, 186, L / 2 - 14, H - 186, 28, 372, 356, 108, 768, 480);
            g.pose().translate(0, 0, 1);
            for (int i = 0; i < 2; i++) g.blit(IMAGE, 14, 42 + i * 72, L / 2 - 14, 72, 412, 70 + i * 144, 356 - 30, 144, 768, 480);
            g.pose().popPose();
        }
        g.pose().popPose();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.render(g, mouseX, mouseY, partial);
        zones.clear();
        double mx = (mouseX - x0) / s, my = (mouseY - y0) / s;
        g.pose().pushPose();
        g.pose().translate(x0, y0, 0);
        g.pose().scale(s, s, 1);
        ItemStack montre = page == 0 ? table(g, mx, my) : double_(g, mx, my, partial);
        g.pose().translate(0, 0, 400);
        fleche(g, 24, 214, false, mx, my);
        fleche(g, 346, 214, true, mx, my);
        mot(g, Component.literal(page == 0 ? "" : page + " / " + LivreBoss.TOUS.size()), 288, 221, 0.6F, PALE, true);
        g.pose().popPose();
        if (montre != null) g.renderTooltip(font, montre, mouseX, mouseY);
        else for (Zone z : zones) if (z.bulle != null && z.la(mx, my)) g.renderTooltip(font, z.bulle, mouseX, mouseY);
    }

    private void fleche(GuiGraphics g, int x, int y, boolean droite, double mx, double my) {
        boolean dessus = mx >= x && my >= y && mx < x + 16 && my < y + 11;
        for (int i = 0; i < 6; i++) {
            int a = droite ? x + 9 + i : x + 6 - i;
            g.fill(a, y + i, a + 1, y + 11 - i, dessus ? ROUGE : PALE);
        }
        g.fill(droite ? x + 1 : x + 7, y + 4, droite ? x + 9 : x + 15, y + 7, dessus ? ROUGE : PALE);
        zones.add(new Zone(x, y, 16, 11, () -> tourne(page + (droite ? 1 : -1)), null));
    }

    private ItemStack table(GuiGraphics g, double mx, double my) {
        mot(g, title, 102, 22, 1.25F, ENCRE, true);
        mot(g, dit("combien", LivreBoss.TOUS.size()), 282, 20, 0.95F, ENCRE, true);
        float y = bloc(g, dit("intro"), 26, 48, 152, 0.78F, ENCRE) + 56;
        pastille(g, 26, y, ">", false, () -> {}, null);
        y += bloc(g, dit("aide_lieu"), 42, y + 1, 136, 0.72F, ENCRE) + 8;
        g.fill(26, (int) y, 37, (int) y + 9, 0xFF4E1410);
        g.fill(27, (int) y + 1, 36, (int) y + 8, ROUGE);
        y += bloc(g, dit("aide_appel"), 42, y, 136, 0.72F, ENCRE) + 8;
        bloc(g, dit("aide_repos"), 26, y, 152, 0.72F, PALE);
        for (int i = 0; i < LivreBoss.TOUS.size(); i++) {
            LivreBoss.Boss b = LivreBoss.TOUS.get(i);
            float h = 40 + i * 17;
            boolean dessus = mx >= 202 && mx < 362 && my >= h - 2 && my < h + 14;
            if (dessus) g.fill(202, (int) h - 2, 362, (int) h + 14, 0x28A06020);
            mot(g, Component.literal((i + 1) + "."), 206, h + 1, 0.8F, ROUGE, false);
            Component nom = b.qui().get().getDescription();
            mot(g, nom, 219, h + 1, Math.min(0.8F, 138F / font.width(nom)), dessus ? ROUGE : ENCRE, false);
            mot(g, Component.translatable(b.ile()), 219, h + 8.4F, 0.5F, PALE, false);
            int p = i + 1;
            zones.add(new Zone(202, h - 2, 160, 16, () -> tourne(p), null));
        }
        return null;
    }

    private ItemStack double_(GuiGraphics g, double mx, double my, float partial) {
        LivreBoss.Boss b = boss();
        Component nom = b.qui().get().getDescription(), ile = Component.translatable(b.ile());
        mot(g, nom, 102, 16, Math.min(1.25F, 152F / font.width(nom)), ENCRE, true);
        mot(g, ile, 102, 28, 0.7F, PALE, true);
        portrait(g, b, partial);
        // ce qu'il a de vie, ce qu'il laisse
        mot(g, dit("vie", b.vie()), 26, 190, 0.78F, ENCRE, false);
        mot(g, dit("laisse"), 26, 202, 0.72F, PALE, false);
        ItemStack montre = null;
        float x = 28 + font.width(dit("laisse")) * 0.72F;
        for (var item : b.butin()) {
            ItemStack stack = new ItemStack(item.get());
            g.fill((int) x, 196, (int) x + 18, 214, 0x50603818);
            g.renderOutline((int) x, 196, 18, 18, 0xFFA87838);
            g.renderItem(stack, (int) x + 1, 197);
            if (mx >= x && mx < x + 18 && my >= 196 && my < 214) montre = stack;
            x += 21;
        }
        // comment l'appeler
        mot(g, dit("comment"), 282, 19, 1, ENCRE, true);
        int n = page - 1;
        float y = 40, k = 0.78F;
        for (int i = 0; i < b.etapes().size(); i++) {
            mot(g, Component.literal((i + 1) + "."), 205, y, 0.95F, ROUGE, false);
            String[] ou = b.etapes().get(i).ou();
            float h = bloc(g, dit(b.id() + "." + (i + 1)), 217, y + 0.6F, ou.length == 1 ? 128 : 143, k, ENCRE);
            int e = i;
            if (ou.length == 1) pastille(g, 349, y - 1.5F, ">", mx >= 349 && mx < 360 && my >= y - 1.5F && my < y + 9.5F, () -> commande("va " + n + " " + e + " 0"), dit("y_aller"));
            else if (ou.length > 1) {
                for (int j = 0; j < ou.length; j++) {
                    int q = j;
                    float a = 217 + j * 14, c = y + h + 1;
                    pastille(g, a, c, String.valueOf(j + 1), mx >= a && mx < a + 11 && my >= c && my < c + 11, () -> commande("va " + n + " " + e + " " + q), dit("y_aller"));
                }
                h += 14;
            }
            y += Math.max(h, 9) + 6;
        }
        g.fill(205, (int) y, 360, (int) y + 1, 0x60966634);
        mot(g, dit("faible"), 205, y + 5, 0.8F, ROUGE, false);
        bloc(g, dit(b.id() + ".faible"), 205, y + 15, 155, 0.72F, ENCRE);
        bouton(g, 237, 200, 90, dit("appeler"), mx >= 237 && mx < 327 && my >= 200 && my < 215, () -> commande("appeler " + n), dit(b.id().equals("gardien") ? "appeler_gardien" : b.appel().isEmpty() ? "appeler_seul" : "appeler_bulle"));
        return montre;
    }

    /** Il se tient dans son cadre, et tourne doucement ; on peut le tourner a la souris. */
    private void portrait(GuiGraphics g, LivreBoss.Boss b, float partial) {
        if (lui == null || casse) return;
        g.enableScissor((int) (x0 + 25 * s), (int) (y0 + 48 * s), (int) (x0 + 179 * s), (int) (y0 + 181 * s));
        g.pose().pushPose();
        g.pose().translate(0, 0, 120);
        float yaw = 180 + tour + 24 * Mth.sin((age + partial) * 0.035F);
        lui.yBodyRot = lui.yBodyRotO = lui.yHeadRot = lui.yHeadRotO = yaw;
        lui.setYRot(yaw);
        lui.yRotO = yaw;
        try {
            InventoryScreen.renderEntityInInventory(g, 102, 168, 112F / b.taille(), new Vector3f(), new Quaternionf().rotateZ(Mth.PI).mul(Axis.XP.rotationDegrees(-8)), null, lui);
        } catch (RuntimeException e) {   // un portrait qui ne veut pas se dessiner ne ferme pas le livre
            OnePieceMod.LOGGER.warn("livre des boss : pas de portrait pour {}", b.id(), e);
            casse = true;
        }
        g.pose().popPose();
        g.disableScissor();
    }

    // ------------------------------------------------------------------ la souris, le clavier

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int bouton) {
        double mx = (mouseX - x0) / s, my = (mouseY - y0) / s;
        if (bouton == 0) for (Zone z : List.copyOf(zones)) if (z.la(mx, my)) {
            z.geste.run();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, bouton);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int bouton, double dx, double dy) {
        if (page > 0 && mouseX < x0 + L * s / 2) tour -= (float) dx * 1.2F;
        return super.mouseDragged(mouseX, mouseY, bouton, dx, dy);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double dx, double dy) {
        if (dy != 0) tourne(page + (dy < 0 ? 1 : -1));
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_RIGHT || key == GLFW.GLFW_KEY_LEFT) {
            tourne(page + (key == GLFW.GLFW_KEY_RIGHT ? 1 : -1));
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }
}
