package net.lecailloue.onepiece.client;

import com.mojang.math.Axis;
import net.lecailloue.onepiece.Habitant;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.QueteNet;
import net.lecailloue.onepiece.world.Quetes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.List;

/** Quelqu'un nous parle : son portrait qui respire, sa phrase qui s'ecrit, et ce qu'on peut repondre (une mission, sa boutique, au revoir). Le monde reste visible derriere. */
public final class DialogueScreen extends PageRoman {
    private static final ResourceLocation IMAGE = OnePieceMod.id("textures/gui/dialogue.png"), IMAGE_ELY = OnePieceMod.id("textures/gui/dialogue_ely.png"), TEMPLE = OnePieceMod.id("textures/gui/dialogue_ely_temple.png");

    private QueteNet.Dialogue d;
    private Habitant lui;
    private int age, ecrit;
    private Quetes.Quete lit, touche;

    private DialogueScreen(QueteNet.Dialogue d) {
        super(Component.empty());
        recoit(d);
    }

    static void ouvre(QueteNet.Dialogue d) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof DialogueScreen la && la.d.entite() == d.entite()) la.recoit(d);
        else if (mc.screen == null || mc.screen instanceof DialogueScreen) mc.setScreen(new DialogueScreen(d));
    }

    private void recoit(QueteNet.Dialogue d) {
        this.d = d;
        ecrit = 0;
        lit = null;
        touche = Quetes.quete(d.gain());
        Minecraft mc = Minecraft.getInstance();
        if (lui == null && mc.level != null && mc.level.getEntity(d.entite()) instanceof Habitant h) {
            lui = OnePieceMod.HABITANT.get().create(mc.level);
            if (lui != null) lui.devient(h.metier());
            ely = !h.nom().startsWith("a_");
        }
    }

    private Component phrase() { return Component.translatable(lit == null ? d.phrase() : "onepiecemod.quete." + lit.id() + ".dit"); }

    @Override
    public void tick() {
        age++;
        ecrit += 3;
        if (lui != null) lui.tickCount++;
        if (age % 30 == 0) QueteClient.dit(d.entite(), "ecoute", "");   // il nous ecoute tant qu'on est la
        if (minecraft.player == null || minecraft.level == null || !(minecraft.level.getEntity(d.entite()) instanceof Habitant h) || !h.isAlive() || h.distanceToSqr(minecraft.player) > 100) onClose();
    }

    /** Pas de flou : une ombre en bas, et le bourg derriere. */
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) { g.fillGradient(0, height / 2, width, height, 0x00100804, 0xB0100804); }

    private void clic(float ton) { minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, ton)); }

    @Override
    protected void page(GuiGraphics g, float partial) {
        g.blit(ely ? IMAGE_ELY : IMAGE, 0, 0, L, H, 0, 0, 768, 480, 768, 480);
        if (lui == null) return;
        portrait(g, partial);
        float dx = 0;
        if (ely) {   // les deux colonnes et le fronton passent devant lui ; le texte se pousse un peu
            g.pose().pushPose();
            g.pose().translate(0, 0, 190);
            g.blit(TEMPLE, 0, 0, L, H, 0, 0, 768, 480, 768, 480);
            g.pose().popPose();
            dx = 7;
        }
        Component nom = QueteClient.metier(lui.nom());
        mot(g, nom, 170.5F + dx, 128.2F, Math.min(0.95F, 112F / font.width(nom)), OR, true);
        // ce qu'il dit, lettre a lettre
        float y = 147;
        if (lit != null) {
            mot(g, lit.titre(), 110 + dx, y, 0.95F, ROUGE, false);
            if (lit.jour()) mot(g, Component.translatable("onepiecemod.journal.jour"), 116 + dx + font.width(lit.titre()) * 0.95F, y + 1.5F, 0.66F, PALE, false);
            y += 12;
        }
        List<FormattedCharSequence> lignes = font.split(phrase(), (int) ((250 - dx) / 0.84F));
        int[] reste = {ecrit};
        g.pose().pushPose();
        g.pose().translate(110 + dx, y, 0);
        g.pose().scale(0.84F, 0.84F, 1);
        for (int i = 0; i < lignes.size() && reste[0] > 0; i++) {
            FormattedCharSequence l = lignes.get(i);
            g.drawString(font, sink -> l.accept((p, style, c) -> reste[0]-- <= 0 || sink.accept(p, style, c)), 0, i * 11, ENCRE, false);
        }
        g.pose().popPose();
        boolean fini = reste[0] > 0;
        Quetes.Quete gain = lit != null ? lit : touche;
        if (gain != null && fini) {
            mot(g, Component.translatable("onepiecemod.journal.gain"), 110 + dx, 211, 0.72F, PALE, false);
            g.pose().pushPose();
            g.pose().translate(0, 0, 60);
            cases(g, gains(gain), 114 + dx + font.width(Component.translatable("onepiecemod.journal.gain")) * 0.72F, 205);
            g.pose().popPose();
        }
        // ce qu'on repond, de bas en haut
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        float b = 104;
        if (lit != null) {
            b = repond(g, b, "onepiecemod.dialogue.tard", 0, () -> {
                lit = null;
                ecrit = 999;
                clic(1.1F);
            });
            Quetes.Quete q = lit;
            repond(g, b, "onepiecemod.dialogue.accepter", '!', () -> {
                QueteClient.dit(d.entite(), "prend", q.id());
                onClose();
            });
        } else {
            b = repond(g, b, "onepiecemod.dialogue.revoir", 0, this::onClose);
            if (d.boutique()) b = repond(g, b, "onepiecemod.dialogue.boutique", 0, () -> {
                onClose();   // l'etal s'ouvre a sa place
                QueteClient.dit(d.entite(), "boutique", "");
            });
            for (int i = d.missions().size() - 1; i >= 0; i--) {
                String[] m = d.missions().get(i).split(":");
                Quetes.Quete q = Quetes.quete(m[0]);
                if (q == null) continue;
                switch (m[1]) {
                    case "fin" -> b = planche(g, b, Component.translatable("onepiecemod.dialogue.terminer", q.titre()), '?', () -> QueteClient.dit(d.entite(), "fin", q.id()));
                    case "prend" -> b = planche(g, b, Component.translatable("onepiecemod.dialogue.mission", q.titre()), '!', () -> {
                        lit = q;
                        ecrit = 0;
                        clic(1);
                    });
                    default -> b = planche(g, b, Component.translatable("onepiecemod.dialogue.encours", q.titre()), 0, () -> minecraft.setScreen(new JournalScreen(q)));
                }
            }
        }
        g.pose().popPose();
    }

    private float repond(GuiGraphics g, float y, String cle, int signe, Runnable geste) { return planche(g, y, Component.translatable(cle), signe, geste); }

    private float planche(GuiGraphics g, float y, Component t, int signe, Runnable geste) {
        planche(g, 212, y, 160, 17, t, signe, geste);
        return y - 20;
    }

    /** En buste, dans son cadre. */
    private void portrait(GuiGraphics g, float partial) {
        g.enableScissor((int) (x0 + 15 * s), (int) (y0 + 95 * s), (int) (x0 + 98 * s), (int) (y0 + 228 * s));
        g.pose().pushPose();
        g.pose().translate(0, 0, 50);
        float t = age + partial, yaw = 180 + 20 + 3 * Mth.sin(t * 0.04F);
        lui.yBodyRot = lui.yBodyRotO = yaw;
        lui.yHeadRot = lui.yHeadRotO = yaw - 10 + 4 * Mth.sin(t * 0.027F);
        HabitantRenderer.portrait = true;
        try {
            InventoryScreen.renderEntityInInventory(g, 56.5F, 283, 88, new Vector3f(), new Quaternionf().rotateZ(Mth.PI).mul(Axis.XP.rotationDegrees(-4)), null, lui);
        } finally {
            HabitantRenderer.portrait = false;
        }
        g.pose().popPose();
        g.disableScissor();
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int bouton) {
        if (super.mouseClicked(mouseX, mouseY, bouton)) return true;
        ecrit = 9999;   // un clic ailleurs : il finit sa phrase
        return true;
    }
}
