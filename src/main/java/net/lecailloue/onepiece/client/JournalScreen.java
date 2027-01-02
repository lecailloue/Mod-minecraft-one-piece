package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Quetes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;

import java.util.ArrayList;
import java.util.List;

/** Le journal des missions (touche J) : a gauche toutes celles qu'on connait, a droite celle qu'on lit, ce qu'il y reste a faire, et ce qu'on y gagne. */
public final class JournalScreen extends PageRoman {
    private static final ResourceLocation IMAGE = OnePieceMod.id("textures/gui/livre_boss_table.png");
    private static final int LIGNE = 13, LIGNES = 13;

    private Quetes.Quete lue;
    private int defile;
    /** L'ile dont on lit les missions. */
    private boolean momiji;

    public JournalScreen() { this(QueteClient.suivie()); }

    JournalScreen(Quetes.Quete lue) {
        super(Component.translatable("onepiecemod.journal.titre"));
        this.lue = lue;
        var p = net.minecraft.client.Minecraft.getInstance().player;
        momiji = lue != null ? lue.momiji() : p == null || p.getX() > 0;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.renderBackground(g, mouseX, mouseY, partial);
        g.pose().pushPose();
        g.pose().translate(x0, y0, 0);
        g.pose().scale(s, s, 1);
        g.blit(IMAGE, 0, 0, L, H, 0, 0, 768, 480, 768, 480);
        g.pose().popPose();
    }

    private void clic() { minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1.1F)); }

    @Override
    protected void page(GuiGraphics g, float partial) {
        var m = QueteClient.etats;
        if (lue == null && QueteClient.suivie() != null && QueteClient.suivie().momiji() == momiji) lue = QueteClient.suivie();
        onglet(g, 24, false);
        onglet(g, 103, true);
        // trois listes l'une sous l'autre : une ligne est un titre de liste (Component) ou une mission
        List<Object> tout = new ArrayList<>();
        long jour = QueteClient.jour();
        liste(tout, "onepiecemod.journal.encours", Quetes.TOUTES.stream().filter(q -> q.momiji() == momiji && Quetes.encours(m, q)).toList());
        liste(tout, "onepiecemod.journal.dispo", Quetes.TOUTES.stream().noneMatch(q -> q.momiji() == momiji && m.containsKey(q.id())) ? List.of() : Quetes.TOUTES.stream().filter(q -> q.momiji() == momiji && Quetes.libre(m, q, jour)).toList());
        liste(tout, "onepiecemod.journal.finies", Quetes.TOUTES.stream().filter(q -> q.momiji() == momiji && (Quetes.finie(m, q) || q.jour() && !Quetes.encours(m, q) && !Quetes.libre(m, q, jour) && m.containsKey(q.id() + "#f"))).toList());
        defile = Mth.clamp(defile, 0, Math.max(0, tout.size() - LIGNES));
        if (tout.isEmpty()) bloc(g, Component.translatable("onepiecemod.journal.vide"), 26, 50, 152, 0.8F, ENCRE);
        for (int i = 0; i < Math.min(LIGNES, tout.size()); i++) {
            float y = 45 + i * LIGNE;
            if (tout.get(i + defile) instanceof Component c) {
                mot(g, c, 26, y + 3, 0.72F, PALE, false);
                int a = 30 + (int) (font.width(c) * 0.72F);
                g.fill(a, (int) y + 6, 178, (int) y + 7, 0x50966634);
                continue;
            }
            Quetes.Quete q = (Quetes.Quete) tout.get(i + defile);
            boolean dessus = sur(24, y, 156, LIGNE), finie = !Quetes.encours(m, q) && !Quetes.libre(m, q, jour);
            if (q == lue || dessus) g.fill(24, (int) y, 180, (int) y + LIGNE - 1, q == lue ? 0x40A05020 : 0x22A06020);
            String signe = Quetes.encours(m, q) ? q == QueteClient.suivie() ? ">" : "-" : finie ? "*" : "!";
            mot(g, Component.literal(signe), 28, y + 2.6F, 0.85F, finie ? VERT : ROUGE, false);
            Component t = q.titre();
            mot(g, t, 37, y + 2.6F, Math.min(0.85F, 138F / font.width(t)), finie ? PALE : q.histoire() ? ROUGE : ENCRE, false);
            zones.add(new Zone(24, y, 156, LIGNE, () -> {
                lue = q;
                clic();
            }));
        }
        if (tout.size() > LIGNES) {   // ou l'on en est de la liste
            int h = LIGNES * LIGNE, a = 45 + defile * h / tout.size();
            g.fill(182, 45, 184, 45 + h, 0x30603818);
            g.fill(182, a, 184, a + h * LIGNES / tout.size(), 0xA0966634);
        }
        mot(g, Component.translatable("onepiecemod.journal.renom", Quetes.finies(m, momiji), Quetes.remise(m, momiji)), 26, 219, 0.66F, PALE, false);
        if (lue == null) mot(g, Component.translatable("onepiecemod.journal.choisis"), 282, 50, 0.8F, PALE, true);
        else droite(g, lue);
    }

    /** Le nom d'une ile, en haut de la page : on lit ses missions. */
    private void onglet(GuiGraphics g, float x, boolean a) {
        Component t = Component.translatable(a ? "onepiecemod.journal.momijima" : "onepiecemod.journal.elyshimasi");
        boolean ici = a == momiji, dessus = sur(x, 16, 76, 15);
        g.pose().pushPose();
        g.pose().translate(x, 16, 0);
        g.fill(1, 0, 75, 15, ici ? a ? 0xFFA83428 : 0xFF2C7A82 : dessus ? 0x50A06020 : 0x28805020);
        g.fill(0, 1, 76, 14, ici ? a ? 0xFFA83428 : 0xFF2C7A82 : dessus ? 0x50A06020 : 0x28805020);
        if (ici) g.renderOutline(2, 2, 72, 11, 0x90FFE0A0);
        g.pose().popPose();
        mot(g, t, x + 38, 20, 0.85F, ici ? 0xFFFFF0D0 : PALE, true);
        zones.add(new Zone(x, 16, 76, 15, () -> {
            if (momiji != a) {
                momiji = a;
                lue = null;
                defile = 0;
                clic();
            }
        }));
    }

    private static void liste(List<Object> tout, String cle, List<Quetes.Quete> l) {
        if (l.isEmpty()) return;
        tout.add(Component.translatable(cle));
        tout.addAll(l);
    }

    private void droite(GuiGraphics g, Quetes.Quete q) {
        var m = QueteClient.etats;
        boolean encours = Quetes.encours(m, q), finie = !encours && !Quetes.libre(m, q, QueteClient.jour());
        mot(g, q.titre(), 282, 17, Math.min(1.05F, 150F / font.width(q.titre())), ENCRE, true);
        float y = 37;
        Component chez = Component.translatable("onepiecemod.journal.chez", QueteClient.metier(q.donneur()));
        mot(g, chez, 205, y, 0.7F, PALE, false);
        if (q.jour()) {
            Component j = Component.translatable("onepiecemod.journal.jour");
            mot(g, j, 360 - font.width(j) * 0.7F, y, 0.7F, ROUGE, false);
        }
        y += 11;
        y += bloc(g, Component.translatable("onepiecemod.quete." + q.id() + (finie ? ".fin" : ".dit")), 205, y, 155, 0.74F, ENCRE) + 6;
        if (encours) {
            g.fill(205, (int) y, 360, (int) y + 1, 0x60966634);
            y += 5;
            boolean premier = true;
            for (Component c : QueteClient.lignes(q, minecraft.player)) {
                if (premier) mot(g, Component.literal(">"), 205, y, 0.8F, ROUGE, false);
                int couleur = premier ? ROUGE : ENCRE;
                y += bloc(g, premier ? c : Component.literal(c.getString()), 214, y, 146, 0.78F, couleur) + 1;
                premier = false;
            }
            String indice = "onepiecemod.quete." + q.id() + ".indice";
            if (Language.getInstance().has(indice) && Quetes.etape(m, q) != null) y += 3 + bloc(g, Component.translatable(indice).withStyle(net.minecraft.ChatFormatting.ITALIC), 205, y + 3, 155, 0.7F, PALE);
        }
        mot(g, Component.translatable("onepiecemod.journal.gain"), 205, 183, 0.72F, PALE, false);
        cases(g, gains(q), 205, 191);
        if (encours) {
            boolean suivie = q == QueteClient.suivie();
            if (suivie) mot(g, Component.translatable("onepiecemod.journal.suivie"), 241, 218, 0.8F, VERT, true);
            else planche(g, 205, 213, 72, 15, Component.translatable("onepiecemod.journal.suivre"), 0, () -> QueteClient.dit(0, "suit", q.id()));
            planche(g, 288, 213, 72, 15, Component.translatable("onepiecemod.journal.laisser"), 0, () -> QueteClient.dit(0, "laisse", q.id()));
        }
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double dx, double dy) {
        defile -= (int) Math.signum(dy) * 2;
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (QueteClient.JOURNAL_KEY.matches(key, scan)) {
            onClose();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }
}
