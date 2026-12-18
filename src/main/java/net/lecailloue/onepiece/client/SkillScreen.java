package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Skills;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * L'arbre de competences du fruit, sur une carte au tresor : un chemin de techniques de la plus faible a la plus
 * forte. On clique une technique pour la lire a droite, et le bouton debloque la suivante contre des niveaux.
 * Le fond est dessine par tools/skillgui.py : les positions ci-dessous doivent rester les memes.
 */
public class SkillScreen extends Screen {
    private static final ResourceLocation BG = OnePieceMod.id("textures/gui/skills.png");
    private static final int W = 400, H = 226;
    private static final int TAB_X = 8, TAB_Y = 44, TAB_W = 70, TAB_H = 20, TAB_STEP = 24;
    private static final int[] COL = {121, 179, 237}, ROW = {70, 118, 166};
    private static final int NODE = 26;
    private static final int PANEL_CX = 336;
    private static final int[] BUTTON = {288, 190, 96, 16};

    private static final Map<String, Boolean> ICONS = new HashMap<>();

    private int tab = 1;
    private int selected = -1, lastHave = -1;
    private float scale = 1;
    private int left, top;

    public SkillScreen() { super(Component.translatable("onepiecemod.skills.title")); }

    private Fruit fruit() { return MoveScreen.current(); }

    private boolean free() { return minecraft != null && minecraft.player != null && minecraft.player.getAbilities().instabuild; }

    private int levels() { return minecraft == null || minecraft.player == null ? 0 : minecraft.player.experienceLevel; }

    private static int nodeX(int i) {
        int row = i / 3, in = i % 3;
        return COL[row % 2 == 0 ? in : 2 - in];
    }

    private static int nodeY(int i) { return ROW[Math.min(2, i / 3)]; }

    private int have(Fruit fruit, int size) { return Math.min(size, ClientState.SKILLS[fruit.ordinal()]); }

    /** Ecran vers fond : un point de la souris vu depuis le dessin de 400 x 226. */
    private double ux(double mouse) { return (mouse - left) / scale; }

    private double uy(double mouse) { return (mouse - top) / scale; }

    /** Du texte centre, reduit s'il ne tient pas dans la largeur donnee. */
    private void text(GuiGraphics g, String text, int cx, int y, int color, int max, float size, boolean shadow) {
        float f = Math.min(size, max / (float) Math.max(1, font.width(text)));
        g.pose().pushPose();
        g.pose().translate(cx, y + (8 * (size - f)) / 2f, 0);
        g.pose().scale(f, f, 1f);
        g.drawString(font, text, -font.width(text) / 2, 0, color, shadow);
        g.pose().popPose();
    }

    /** L'icone de la technique, si on en a dessine une. */
    private ResourceLocation icon(Move move) {
        ResourceLocation id = OnePieceMod.id("textures/gui/skill/" + move.key + ".png");
        boolean there = ICONS.computeIfAbsent(move.key, k -> minecraft.getResourceManager().getResource(id).isPresent());
        return there ? id : null;
    }

    private static ItemStack fruitStack(Fruit fruit) {
        return new ItemStack(BuiltInRegistries.ITEM.get(OnePieceMod.id(fruit.key + "_" + fruit.key + "_fruit")));
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        scale = Math.min(1f, Math.min((width - 6) / (float) W, (height - 6) / (float) H));
        left = Math.round((width - W * scale) / 2f);
        top = Math.round((height - H * scale) / 2f);
        double mx = ux(mouseX), my = uy(mouseY);

        Fruit fruit = fruit();
        List<Move> moves = fruit == Fruit.NONE ? List.of() : Skills.order(fruit);
        int size = moves.size(), have = fruit == Fruit.NONE ? 0 : have(fruit, size);
        if (have != lastHave) {
            if (selected < 0 || selected == lastHave || selected >= size) selected = Math.max(0, Math.min(have, size - 1));
            lastHave = have;
        }
        long time = minecraft.level == null ? 0 : minecraft.level.getGameTime();

        g.pose().pushPose();
        g.pose().translate(left, top, 0);
        g.pose().scale(scale, scale, 1f);
        g.blit(BG, 0, 0, 0f, 0f, W, H, W, H);

        // titre et points
        text(g, Component.translatable("onepiecemod.skills.banner").getString(), 118, 12, 0xFF3C220C, 190, 1.7f, false);
        String points = free() ? Component.translatable("onepiecemod.skills.free").getString()
                : Component.translatable("onepiecemod.skills.points", levels()).getString();
        text(g, points, 294, 14, 0xFFFFD54A, 92, 1f, true);

        // les onglets
        for (int i = 0; i < 5; i++) {
            int x = TAB_X, y = TAB_Y + i * TAB_STEP;
            boolean over = mx >= x && mx < x + TAB_W && my >= y && my < y + TAB_H;
            if (i == tab) {
                g.renderOutline(x - 1, y - 1, TAB_W + 2, TAB_H + 2, 0xFFFFC832);
                g.renderOutline(x, y, TAB_W, TAB_H, 0xFFFFE27A);
            } else if (over) {
                g.fill(x + 1, y + 1, x + TAB_W - 1, y + TAB_H - 1, 0x30FFFFFF);
            }
            text(g, Component.translatable("onepiecemod.skills.tab." + i).getString(), x + TAB_W / 2, y + 6,
                    i == tab ? 0xFFFFFFFF : 0xFFF3DCA8, TAB_W - 8, 1f, true);
        }

        if (tab != 1 || fruit == Fruit.NONE || moves.isEmpty()) {
            Component message = Component.translatable(tab != 1 ? "onepiecemod.skills.soon" : "onepiecemod.skills.nofruit");
            int row = 0;
            for (FormattedCharSequence line : font.split(message, 150)) {
                g.drawString(font, line, 179 - font.width(line) / 2, 100 + row++ * 10, 0xFF4A2E12, false);
            }
            g.pose().popPose();
            return;
        }

        // le chemin entre les techniques
        for (int i = 0; i + 1 < size; i++) {
            int ax = nodeX(i), ay = nodeY(i), bx = nodeX(i + 1), by = nodeY(i + 1);
            int x0 = Math.min(ax, bx), x1 = Math.max(ax, bx), y0 = Math.min(ay, by), y1 = Math.max(ay, by);
            int gold = i + 1 < have ? 0xFFFFC832 : 0xFF8A6030;
            g.fill(x0 - 2, y0 - 2, x1 + 2, y1 + 2, 0xFF3A200C);
            if (ay == by) g.fill(x0, ay - 1, x1, ay + 1, gold);
            else g.fill(ax - 1, y0, ax + 1, y1, gold);
        }

        // les techniques
        for (int i = 0; i < size; i++) {
            int cx = nodeX(i), cy = nodeY(i), x = cx - NODE / 2, y = cy - NODE / 2;
            boolean open = i < have, next = i == have;
            boolean over = mx >= x && mx < x + NODE && my >= y && my < y + NODE;
            if (i == selected) g.renderOutline(x - 3, y - 3, NODE + 6, NODE + 6, 0xFFFFFFFF);
            int rim = open ? 0xFF2F7A34 : next ? ((time / 8) % 2 == 0 ? 0xFFFFD54A : 0xFFE0A020) : 0xFF5A3C20;
            int fill = open ? 0xFF62AA52 : next ? 0xFFDDB878 : 0xFF8E7656;
            if (over) fill = open ? 0xFF74BE62 : next ? 0xFFF0CC8A : 0xFF9E8666;
            g.fill(x - 1, y - 1, x + NODE + 1, y + NODE + 1, 0xFF22120A);
            g.fill(x, y, x + NODE, y + NODE, rim);
            g.fill(x + 2, y + 2, x + NODE - 2, y + NODE - 2, fill);
            g.fill(x + 2, y + 2, x + NODE - 2, y + 4, open ? 0x40FFFFFF : 0x30FFFFFF);
            ResourceLocation icon = icon(moves.get(i));
            if (icon == null) {
                text(g, String.valueOf(i + 1), cx, cy - 6, open ? 0xFFFFFFFF : next ? 0xFF4A2A08 : 0xFF3E2E1E, 20, 1.6f, open);
            } else {
                if (!open && !next) RenderSystem.setShaderColor(0.42f, 0.42f, 0.42f, 1f);
                g.blit(icon, cx - 10, cy - 10, 0f, 0f, 20, 20, 20, 20);
                RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
            }
            if (!open && !next) {
                // le cadenas
                g.fill(x + NODE - 10, y + NODE - 8, x + NODE - 3, y + NODE - 3, 0xFFC8B070);
                g.fill(x + NODE - 9, y + NODE - 11, x + NODE - 8, y + NODE - 8, 0xFF2A1A0C);
                g.fill(x + NODE - 5, y + NODE - 11, x + NODE - 4, y + NODE - 8, 0xFF2A1A0C);
                g.fill(x + NODE - 9, y + NODE - 11, x + NODE - 4, y + NODE - 10, 0xFF2A1A0C);
            }
        }

        // le panneau de droite : la technique choisie
        selected = Math.max(0, Math.min(selected, size - 1));
        Move move = moves.get(selected);
        boolean isOpen = selected < have, isNext = selected == have;
        String full = Component.translatable(move.translationKey()).getString();
        int paren = full.indexOf('(');
        String name = paren > 0 ? full.substring(0, paren).trim() : full;
        String detail = paren > 0 && full.endsWith(")") ? full.substring(paren + 1, full.length() - 1) : "";
        if (!detail.isEmpty()) detail = Character.toUpperCase(detail.charAt(0)) + detail.substring(1);
        String descKey = move.translationKey() + ".desc";
        if (I18n.exists(descKey)) detail = I18n.get(descKey);
        text(g, name, PANEL_CX, 50, 0xFF3C220C, 94, 1f, false);
        g.pose().pushPose();
        g.pose().translate(318, 70, 0);
        g.pose().scale(2f, 2f, 1f);
        g.renderItem(fruitStack(fruit), 0, 0);
        g.pose().popPose();
        if (!isOpen) g.fill(318, 70, 350, 102, 0x70201408);
        // la description, en petits caracteres pour qu'elle tienne dans le cadre
        float small = 0.75f;
        g.pose().pushPose();
        g.pose().translate(PANEL_CX - 48, 108, 0);
        g.pose().scale(small, small, 1f);
        int line = 0;
        if (!detail.isEmpty()) {
            for (FormattedCharSequence part : font.split(Component.literal(detail), Math.round(96 / small))) {
                if (line >= 5) break;
                g.drawString(font, part, 0, line++ * 9, 0xFF3C220C, false);
            }
        }
        g.drawString(font, Component.translatable("onepiecemod.skills.cooldown", (move.cooldown + 19) / 20), 0, Math.min(line, 5) * 9 + 2, 0xFF6A4A24, false);
        g.pose().popPose();
        text(g, Component.translatable("onepiecemod.skills.count", have, size).getString(), PANEL_CX, 158, 0xFF3C220C, 96, 1f, false);
        int price = Skills.cost(selected);
        boolean enough = free() || levels() >= price;
        String status;
        int statusColor;
        if (isOpen) {
            status = Component.translatable("onepiecemod.skills.button.done").getString();
            statusColor = 0xFF2E7D32;
        } else if (isNext) {
            status = free() ? Component.translatable("onepiecemod.skills.price_free").getString()
                    : Component.translatable("onepiecemod.skills.price", price).getString();
            statusColor = enough ? 0xFF7A4A08 : 0xFFA02820;
        } else {
            status = Component.translatable("onepiecemod.skills.button.locked").getString();
            statusColor = 0xFF5A4A3A;
        }
        text(g, status, PANEL_CX, 173, statusColor, 96, 1f, false);

        // le bouton
        boolean overButton = isNext && mx >= BUTTON[0] && mx < BUTTON[0] + BUTTON[2] && my >= BUTTON[1] && my < BUTTON[1] + BUTTON[3];
        String label;
        int back, ink;
        if (isOpen) {
            label = Component.translatable("onepiecemod.skills.button.done").getString();
            back = 0xFF2E6B34;
            ink = 0xFFD8F4D8;
        } else if (isNext) {
            label = Component.translatable(enough ? "onepiecemod.skills.button.unlock" : "onepiecemod.skills.button.no_xp").getString();
            back = enough ? (overButton ? 0xFFF0B83C : 0xFFD9A030) : 0xFF6A3A2C;
            ink = enough ? 0xFF3A2204 : 0xFFE8C8B8;
        } else {
            label = Component.translatable("onepiecemod.skills.button.locked").getString();
            back = 0xFF444038;
            ink = 0xFF9A9288;
        }
        g.fill(BUTTON[0], BUTTON[1], BUTTON[0] + BUTTON[2], BUTTON[1] + BUTTON[3], back);
        g.fill(BUTTON[0], BUTTON[1], BUTTON[0] + BUTTON[2], BUTTON[1] + 1, 0x40FFFFFF);
        text(g, label, BUTTON[0] + BUTTON[2] / 2, BUTTON[1] + 4, ink, BUTTON[2] - 8, 1f, false);
        g.pose().popPose();
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double mx = ux(mouseX), my = uy(mouseY);
        for (int i = 0; i < 5; i++) {
            int x = TAB_X, y = TAB_Y + i * TAB_STEP;
            if (mx >= x && mx < x + TAB_W && my >= y && my < y + TAB_H) {
                tab = i;
                return true;
            }
        }
        Fruit fruit = fruit();
        if (tab != 1 || fruit == Fruit.NONE) return super.mouseClicked(mouseX, mouseY, button);
        List<Move> moves = Skills.order(fruit);
        int have = have(fruit, moves.size());
        for (int i = 0; i < moves.size(); i++) {
            if (Math.abs(mx - nodeX(i)) <= NODE / 2.0 && Math.abs(my - nodeY(i)) <= NODE / 2.0) {
                selected = i;
                return true;
            }
        }
        if (selected == have && have < moves.size() && mx >= BUTTON[0] && mx < BUTTON[0] + BUTTON[2]
                && my >= BUTTON[1] && my < BUTTON[1] + BUTTON[3]) {
            PacketDistributor.sendToServer(new Net.Unlock());
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (ClientSetup.SKILLS_KEY.matches(keyCode, scanCode)) {
            onClose();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
