package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.Habitant;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.QueteNet;
import net.lecailloue.onepiece.world.Quetes;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Les missions, du cote de celui qui joue : ou elles en sont, le signe au-dessus des habitants, et le rappel au bord de l'ecran avec sa fleche. */
public final class QueteClient {
    public static final KeyMapping JOURNAL_KEY = new KeyMapping("key.onepiecemod.journal", InputConstants.KEY_J, "key.categories.onepiecemod");
    private static final int OR = 0xFFFFCF5A, BLANC = 0xFFF6EBD2, PALE = 0xFFC9B48C, ROUGE = 0xFFFF7A5A;

    private static final ResourceLocation SIGNES = OnePieceMod.id("textures/gui/signes.png");

    static Map<String, Integer> etats = new HashMap<>();
    private static final Map<String, Integer> MARQUES = new HashMap<>();
    private static long calcul = -100;
    private static Vec3 cible;
    private static List<Component> lignes = List.of();
    private static float cap;

    private QueteClient() {}

    static void init() {
        QueteNet.surSuivi = s -> {
            etats = new HashMap<>(s.etats());
            calcul = -100;
        };
        QueteNet.surDialogue = DialogueScreen::ouvre;
        NeoForge.EVENT_BUS.addListener(QueteClient::tick);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> {
            etats = new HashMap<>();
            MARQUES.clear();
        });
    }

    static long jour() { return Minecraft.getInstance().level == null ? 0 : Minecraft.getInstance().level.getDayTime() / 24000; }

    static void dit(int entite, String geste, String mission) { PacketDistributor.sendToServer(new QueteNet.Choix(entite, geste, mission)); }

    /** Celle que montre la fleche ; null s'il n'y en a pas. */
    static Quetes.Quete suivie() {
        int i = etats.getOrDefault("@suivi", -1);
        return i >= 0 && i < Quetes.TOUTES.size() && Quetes.encours(etats, Quetes.TOUTES.get(i)) ? Quetes.TOUTES.get(i) : null;
    }

    private static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        while (JOURNAL_KEY.consumeClick()) if (mc.player != null && mc.screen == null) mc.setScreen(new JournalScreen());
        if (mc.player == null || mc.level == null || mc.level.getGameTime() - calcul < 10 && mc.level.getGameTime() >= calcul) return;
        calcul = mc.level.getGameTime();
        MARQUES.clear();
        Quetes.Quete q = suivie();
        cible = q == null || mc.level.dimension() != Travel.GRAND_LINE ? null : Quetes.cible(mc.level, etats, q, mc.player);
        lignes = q == null ? List.of() : lignes(q, mc.player);
    }

    // ------------------------------------------------------------------ ce qu'il reste a faire, en mots

    static Component metier(String m) { return Component.translatable("onepiecemod.habitant." + m); }

    /** L'etape en cours, puis ce qu'il y manque. */
    static List<Component> lignes(Quetes.Quete q, Player p) {
        List<Component> l = new ArrayList<>();
        Quetes.Etape e = Quetes.etape(etats, q);
        if (Quetes.prete(etats, q, p)) {
            l.add(Component.translatable(q.rend().equals(q.donneur()) ? "onepiecemod.journal.rends" : "onepiecemod.journal.voir", metier(q.rend())));
            return l;
        }
        if (e == null) return l;
        MutableComponent t = Component.translatable("onepiecemod.quete." + q.id() + "." + q.etapes().indexOf(e));
        if (e.combien() > 1) t.append("  " + Quetes.compte(etats, q) + " / " + e.combien());
        l.add(t);
        if (e.genre() == Quetes.Genre.NUIT && !Quetes.nuit(p.level())) l.add(Component.translatable("onepiecemod.journal.nuit").withColor(PALE & 0xFFFFFF));
        if (e.genre() == Quetes.Genre.APPORTE) for (Quetes.Objet o : e.objets()) {
            int n = Math.min(o.n(), p.getInventory().countItem(o.quoi().get()));
            l.add(Component.literal(n + " / " + o.n() + "  ").append(o.quoi().get().getDescription()).withColor(n >= o.n() ? 0x8FD06A : PALE & 0xFFFFFF));
        }
        return l;
    }

    // ------------------------------------------------------------------ au bord de l'ecran

    static void hud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        Quetes.Quete q = suivie();
        if (mc.player == null || mc.options.hideGui || q == null || mc.getDebugOverlay().showDebugScreen() || mc.screen instanceof DialogueScreen || mc.screen instanceof JournalScreen) return;
        Font font = mc.font;
        int large = Math.min(168, mc.getWindow().getGuiScaledWidth() / 3), haut = 14;
        List<FormattedCharSequence> tout = new ArrayList<>();
        for (Component c : lignes) tout.addAll(font.split(c, large - 12));
        long reste = etats.containsKey(q.id() + "#t") ? etats.get(q.id() + "#t") - mc.level.getGameTime() / 20 : -1;
        int h = 17 + tout.size() * 10 + (reste >= 0 ? 11 : 0) + (cible != null ? 14 : 0), x = 5, y = Math.max(6, g.guiHeight() / 2 - h / 2 - 24);
        g.pose().pushPose();
        g.fill(x + 1, y, x + large - 1, y + h, 0xA0301C14);
        g.fill(x, y + 1, x + 1, y + h - 1, 0xA0301C14);
        g.fill(x + large - 1, y + 1, x + large, y + h - 1, 0xA0301C14);
        g.fill(x + 1, y + haut - 1, x + large - 1, y + haut, 0x70F0BE5E);
        g.fill(x + 2, y + 2, x + 4, y + haut - 3, q.momiji() ? 0xFFC8402E : 0xFF45B8B0);
        Component titre = q.titre();
        FormattedCharSequence t = font.split(titre, large - 14).get(0);
        g.drawString(font, t, x + 7, y + 3, OR);
        int yy = y + haut + 2;
        for (FormattedCharSequence s : tout) {
            g.drawString(font, s, x + 6, yy, BLANC);
            yy += 10;
        }
        if (reste >= 0) {
            g.drawString(font, reste / 60 + ":" + (reste % 60 < 10 ? "0" : "") + reste % 60, x + 6, yy, reste < 60 ? ROUGE : OR);
            yy += 11;
        }
        if (cible != null) {
            float partial = delta.getGameTimeDeltaPartialTick(false);
            Vec3 d = cible.subtract(mc.player.getEyePosition(partial));
            double loin = Math.hypot(d.x, d.z);
            float veut = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90 - mc.player.getViewYRot(partial);
            cap += Mth.wrapDegrees(veut - cap) * 0.25F;
            fleche(g, x + 13, yy + 5, cap);
            String m = (int) loin + " m";
            g.drawString(font, m, x + 24, yy + 1, BLANC);
            if (loin < 40 && Math.abs(d.y + 1.6) > 7) g.drawString(font, Component.translatable(d.y > 0 ? "onepiecemod.quete.loin_haut" : "onepiecemod.quete.loin_bas"), x + 30 + font.width(m), yy + 1, PALE);
        }
        g.pose().popPose();
    }

    /** Une fleche de cuivre qui montre le chemin ; 0 : droit devant. */
    private static void fleche(GuiGraphics g, float x, float y, float angle) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().mulPose(com.mojang.math.Axis.ZP.rotationDegrees(angle));
        int[] l = {0, 1, 2, 3, 4, 5, 1, 1, 1, 1};
        for (int i = 0; i < l.length; i++) g.fill(-l[i] - 1, i - 6, l[i] + 1, i - 5, 0xFF4A2014);
        for (int i = 1; i < l.length - 1; i++) if (l[i] > 0) g.fill(-Math.max(1, l[i] - 1), i - 6, Math.max(1, l[i] - 1), i - 5, i < 6 ? 0xFFFFCF5A : 0xFFE0963A);
        g.pose().popPose();
    }

    // ------------------------------------------------------------------ au-dessus des habitants

    /** Le signe : un point d'exclamation dore s'il a une mission, un point d'interrogation quand il attend. */
    static void signe(Habitant h, float partial, PoseStack pose, MultiBufferSource buffers, org.joml.Quaternionf camera) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.screen instanceof DialogueScreen || h.nom().startsWith("p_") || mc.player.distanceToSqr(h) > 40 * 40 || Glow.shadow()) return;
        int m = MARQUES.computeIfAbsent(h.nom(), k -> Quetes.marque(etats, k, mc.player, jour()));
        if (m == 0) return;
        float t = h.tickCount + partial + h.getId() * 13 % 100, u = (m == 2 ? 0 : m == 3 ? 1 : 2) / 3F, k = 0.36F;
        pose.pushPose();
        pose.translate(0, h.getBbHeight() + 0.52F + Mth.sin(t * 0.1F) * 0.05F, 0);
        pose.mulPose(camera);
        var la = pose.last();
        var out = buffers.getBuffer(RenderType.entityCutoutNoCull(SIGNES));
        for (int i = 0; i < 4; i++) {
            int x = i == 1 || i == 2 ? 1 : 0, y = i > 1 ? 1 : 0;
            out.addVertex(la, (x * 2 - 1) * k, (y * 2 - 1) * k, 0).setColor(-1).setUv(u + x / 3F, 1 - y).setOverlay(OverlayTexture.NO_OVERLAY).setLight(0xF000F0).setNormal(0, 1, 0);
        }
        pose.popPose();
    }
}
