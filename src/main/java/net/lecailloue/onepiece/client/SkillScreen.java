package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Skills;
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
 * L'arbre de competences du fruit, sur une carte au tresor : le fruit en bas, ses techniques en eventail au milieu
 * (de la plus faible a la plus forte) et, au-dessus de chacune, deux branches de 5 niveaux : recharge plus rapide a
 * gauche, plus de degats a droite. On clique un element pour le lire en bas, et le bouton le debloque ou l'ameliore.
 * Le troisieme onglet est celui du haki (HakiPanel), le sixieme celui du bateau (ShipPanel). Le fond est dessine par tools/skillgui.py : les positions ci-dessous doivent rester les memes.
 */
public class SkillScreen extends Screen {
    private static final ResourceLocation BG = OnePieceMod.id("textures/gui/skills.png");
    private static final int W = 400, H = 226;
    private static final int TAB_X = 8, TAB_Y = 44, TAB_W = 70, TAB_H = 20, TAB_STEP = 24;
    private static final int NODE = 24, NODE_Y = 134, PIP = 6;
    private static final int FRUIT_X = 238, FRUIT_TOP = 166;
    private static final int[] BUTTON = {276, 186, 106, 16};
    private static final int COOL = 0xFF3CB4F0, FORCE = 0xFFF0643C;
    private static final Map<String, Boolean> ICONS = new HashMap<>();

    private static final int TABS = 6, HAKI = 2, SHIP = 5;
    /** Le dernier onglet ouvert : on y revient. */
    private static int last = 1;

    private int tab = fruit() == Fruit.NONE ? SHIP : last;
    private final ShipPanel ships = new ShipPanel();
    private final HakiPanel haki = new HakiPanel();
    private int selIndex = -1, selKind = 0, lastHave = -1;
    private float scale = 1;
    private int left, top;

    public SkillScreen() { super(Component.translatable("onepiecemod.skills.title")); }

    /** Pour les captures : ouvre directement cet onglet. */
    SkillScreen(int tab) {
        this();
        this.tab = tab;
    }

    /** Pour les captures : ouvre l'arbre avec un element deja choisi. */
    public SkillScreen(int index, int kind) {
        this();
        tab = 1;
        selIndex = index;
        selKind = kind;
    }

    /** Le fruit de ce joueur, ou NONE s'il n'en a mange aucun. */
    private static Fruit fruit() {
        var player = net.minecraft.client.Minecraft.getInstance().player;
        return player == null || ClientState.fruit(player.getId()) == Fruit.NONE ? Fruit.NONE : MoveScreen.current();
    }

    private boolean free() { return minecraft != null && minecraft.player != null && minecraft.player.getAbilities().instabuild; }

    private int levels() { return minecraft == null || minecraft.player == null ? 0 : minecraft.player.experienceLevel; }

    private int have(Fruit fruit, int size) { return Math.min(size, ClientState.SKILLS[fruit.ordinal()]); }

    /** Ecran vers fond : un point de la souris vu depuis le dessin de 400 x 226. */
    private double ux(double mouse) { return (mouse - left) / scale; }

    private double uy(double mouse) { return (mouse - top) / scale; }

    // ---- la disposition

    /** Au-dela de onze techniques, elles se touchent : on les montre six par six, une page par forme pour le caoutchouc. */
    private static final int CROWD = 11, PAGE = 6;
    private static final int[] ARROW_X = {97, 363};
    private static final int ARROW = 14;

    private static int page(int size) { return size > CROWD ? PAGE : Math.max(1, size); }

    /** La premiere technique de la page ou se trouve celle qui est choisie. */
    private int first(int size) { return Math.max(0, selIndex) / page(size) * page(size); }

    /** Celle qui suit la derniere de la page. */
    private int last(int size) { return Math.min(size, first(size) + page(size)); }

    private static float spacing(int count) { return Math.min(44f, 284f / count); }

    private static float nodeX(int i, int count) { return FRUIT_X + (i - (count - 1) / 2f) * spacing(count); }

    /** Le centre du palier l (1 a 5) de la branche : recharge a gauche (kind 1), force a droite (kind 0). */
    private static float[] pip(int i, int count, int kind, int l) {
        float k = Math.min(3.6f, (spacing(count) - 12f) / 10f);
        float dx = k * l * (kind == Skills.COOLDOWN ? -1 : 1);
        return new float[]{nodeX(i, count) + dx, NODE_Y - NODE / 2f - 9 - 9 * l};
    }

    static void line(GuiGraphics g, float x0, float y0, float x1, float y1, int color, int thick) {
        int steps = Math.max(1, (int) Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)));
        for (int s = 0; s <= steps; s++) {
            int x = Math.round(x0 + (x1 - x0) * s / steps), y = Math.round(y0 + (y1 - y0) * s / steps);
            g.fill(x - thick / 2, y - thick / 2, x - thick / 2 + thick, y - thick / 2 + thick, color);
        }
    }

    /** Du texte centre, reduit s'il ne tient pas dans la largeur donnee. */
    void text(GuiGraphics g, String text, int cx, int y, int color, int max, float size, boolean shadow) {
        float f = Math.min(size, max / (float) Math.max(1, font.width(text)));
        g.pose().pushPose();
        g.pose().translate(cx, y + (8 * (size - f)) / 2f, 0);
        g.pose().scale(f, f, 1f);
        g.drawString(font, text, -font.width(text) / 2, 0, color, shadow);
        g.pose().popPose();
    }

    /** Du texte aligne a gauche, en petits caracteres, a la ligne dans la largeur donnee. Rend la ligne suivante. */
    int paragraph(GuiGraphics g, String text, int x, int y, int width, int color, float size, int maxLines) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(size, size, 1f);
        int line = 0, room = Math.round(width / size);
        var parts = font.getSplitter().splitLines(text, room, net.minecraft.network.chat.Style.EMPTY);
        for (var part : parts) {
            if (line >= maxLines) break;
            String words = part.getString();
            // le texte continue : il se lit en entier en passant la souris dessus
            if (line == maxLines - 1 && parts.size() > maxLines) words = font.plainSubstrByWidth(words, room - font.width("...")).stripTrailing() + "...";
            g.drawString(font, words, 0, line++ * 9, color, false);
        }
        g.pose().popPose();
        return y + Math.round(line * 9 * size);
    }

    private ResourceLocation icon(Move move) {
        ResourceLocation id = OnePieceMod.id("textures/gui/skill/" + move.key + ".png");
        boolean there = ICONS.computeIfAbsent(move.key, k -> minecraft.getResourceManager().getResource(id).isPresent());
        return there ? id : null;
    }

    private static ItemStack fruitStack(Fruit fruit) {
        return new ItemStack(BuiltInRegistries.ITEM.get(OnePieceMod.id(fruit.key + "_" + fruit.key + "_fruit")));
    }

    private static String pct(float value) { return String.valueOf(Math.round(value * 100)); }

    private static String boostKey(Move move) { return "onepiecemod.skills.boost." + Skills.boost(move).name().toLowerCase(java.util.Locale.ROOT); }

    /** Ce que donne la branche de recharge a ce niveau ; certaines techniques durent aussi plus longtemps. */
    private static String faster(Move move, int level) {
        String less = pct(Skills.COOLDOWN_STEP * level);
        return (Skills.lasts(move) ? Component.translatable("onepiecemod.skills.up.lasts.effect", less, pct(Skills.LAST_STEP * level)) : Component.translatable("onepiecemod.skills.up.cooldown.effect", less)).getString();
    }

    /** Ce que donne la branche de force a ce niveau : "+40 % de degats", "+6 boules"... */
    private static String effect(Move move, int level) {
        return Component.translatable(boostKey(move) + ".effect", Skills.amount(Skills.boost(move), level)).getString();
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
            if (selIndex < 0 || (selKind == 0 && selIndex == lastHave) || selIndex >= size) {
                selIndex = Math.max(0, Math.min(have, size - 1));
                selKind = 0;
            }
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
        for (int i = 0; i < TABS; i++) {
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

        if (tab == SHIP) {
            ships.render(this, g, mx, my, free(), levels());
            g.pose().popPose();
            return;
        }
        if (tab == HAKI) {
            haki.render(this, g, mx, my, free(), levels());
            g.pose().popPose();
            return;
        }
        if (tab != 1 || fruit == Fruit.NONE || moves.isEmpty()) {
            Component message = Component.translatable(tab != 1 ? "onepiecemod.skills.soon" : "onepiecemod.skills.nofruit");
            int row = 0;
            for (FormattedCharSequence line : font.split(message, 150)) {
                g.drawString(font, line, 238 - font.width(line) / 2, 100 + row++ * 10, 0xFF4A2E12, false);
            }
            g.pose().popPose();
            return;
        }

        selIndex = Math.max(0, Math.min(selIndex, size - 1));

        // la legende des deux branches
        g.fill(92, 41, 98, 47, COOL);
        String legend1 = Component.translatable("onepiecemod.skills.up.cooldown").getString();
        g.drawString(font, legend1, 101, 40, 0xFF3C220C, false);
        int legendX = 101 + font.width(legend1) + 12;
        g.fill(legendX, 41, legendX + 6, 47, FORCE);
        g.drawString(font, Component.translatable("onepiecemod.skills.legend.force"), legendX + 9, 40, 0xFF3C220C, false);

        int first = first(size), last = last(size), shown = last - first;
        // le tronc : du fruit vers chaque technique
        for (int i = first; i < last; i++) {
            boolean open = i < have;
            line(g, FRUIT_X, FRUIT_TOP, nodeX(i - first, shown), NODE_Y + NODE / 2f + 1, 0xFF3A200C, 4);
            line(g, FRUIT_X, FRUIT_TOP, nodeX(i - first, shown), NODE_Y + NODE / 2f + 1, open ? 0xFFFFC832 : 0xFF8A6030, 2);
        }
        // les branches
        for (int i = first; i < last; i++) {
            boolean open = i < have;
            for (int kind = 0; kind < 2; kind++) {
                if (!Skills.hasBranch(moves.get(i), kind)) continue;
                int lvl = open ? ClientState.upgrade(moves.get(i), kind) : 0;
                int color = kind == Skills.COOLDOWN ? COOL : FORCE;
                float px = nodeX(i - first, shown), py = NODE_Y - NODE / 2f;
                for (int l = 1; l <= Skills.MAX_UP; l++) {
                    float[] p = pip(i - first, shown, kind, l);
                    line(g, px, py, p[0], p[1], 0xFF3A200C, 2);
                    if (l <= lvl) line(g, px, py, p[0], p[1], color, 1);
                    px = p[0];
                    py = p[1];
                }
            }
        }
        // les techniques et leurs paliers
        for (int i = first; i < last; i++) {
            Move move = moves.get(i);
            boolean open = i < have, next = i == have;
            float cx = nodeX(i - first, shown);
            int x = Math.round(cx) - NODE / 2, y = NODE_Y - NODE / 2;
            boolean over = mx >= x && mx < x + NODE && my >= y && my < y + NODE;
            for (int kind = 0; kind < 2; kind++) {
                if (!Skills.hasBranch(move, kind)) continue;
                int lvl = open ? ClientState.upgrade(move, kind) : 0;
                int color = kind == Skills.COOLDOWN ? COOL : FORCE;
                for (int l = 1; l <= Skills.MAX_UP; l++) {
                    float[] p = pip(i - first, shown, kind, l);
                    int px = Math.round(p[0]) - PIP / 2, py = Math.round(p[1]) - PIP / 2;
                    boolean chosen = selIndex == i && selKind == kind + 1;
                    boolean nextPip = open && l == lvl + 1;
                    int rim = l <= lvl ? 0xFF22120A : nextPip ? ((time / 8) % 2 == 0 ? 0xFFFFD54A : 0xFFE0A020) : 0xFF6A4624;
                    g.fill(px - 1, py - 1, px + PIP + 1, py + PIP + 1, chosen ? 0xFFFFFFFF : rim);
                    g.fill(px, py, px + PIP, py + PIP, !open ? 0xFFB8A27E : l <= lvl ? color : nextPip ? 0xFFF0D08A : 0xFFA68C64);
                    if (l <= lvl) g.fill(px + 1, py + 1, px + 3, py + 2, 0x90FFFFFF);
                }
            }
            if (i == selIndex && selKind == 0) g.renderOutline(x - 3, y - 3, NODE + 6, NODE + 6, 0xFFFFFFFF);
            int rim = open ? 0xFF2F7A34 : next ? ((time / 8) % 2 == 0 ? 0xFFFFD54A : 0xFFE0A020) : 0xFF5A3C20;
            int fill = open ? 0xFF62AA52 : next ? 0xFFDDB878 : 0xFF8E7656;
            if (over) fill = open ? 0xFF74BE62 : next ? 0xFFF0CC8A : 0xFF9E8666;
            g.fill(x - 1, y - 1, x + NODE + 1, y + NODE + 1, 0xFF22120A);
            g.fill(x, y, x + NODE, y + NODE, rim);
            g.fill(x + 2, y + 2, x + NODE - 2, y + NODE - 2, fill);
            ResourceLocation icon = icon(move);
            if (icon == null) {
                text(g, String.valueOf(i + 1), Math.round(cx), NODE_Y - 6, open ? 0xFFFFFFFF : next ? 0xFF4A2A08 : 0xFF3E2E1E, 18, 1.5f, open);
            } else {
                if (!open && !next) RenderSystem.setShaderColor(0.42f, 0.42f, 0.42f, 1f);
                g.blit(icon, Math.round(cx) - 10, NODE_Y - 10, 0f, 0f, 20, 20, 20, 20);
                RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
            }
            if (!open && !next) {
                g.fill(x + NODE - 9, y + NODE - 8, x + NODE - 3, y + NODE - 3, 0xFFC8B070);
                g.fill(x + NODE - 8, y + NODE - 11, x + NODE - 7, y + NODE - 8, 0xFF2A1A0C);
                g.fill(x + NODE - 5, y + NODE - 11, x + NODE - 4, y + NODE - 8, 0xFF2A1A0C);
                g.fill(x + NODE - 8, y + NODE - 11, x + NODE - 4, y + NODE - 10, 0xFF2A1A0C);
            }
        }

        // le fruit, au pied de l'arbre
        g.pose().pushPose();
        g.pose().translate(FRUIT_X - 16, FRUIT_TOP + 2, 0);
        g.pose().scale(2f, 2f, 1f);
        g.renderItem(fruitStack(fruit), 0, 0);
        g.pose().popPose();

        if (size > page(size)) arrows(g, mx, my, size);
        renderDetails(g, mx, my, moves, have);
        g.pose().popPose();
        // la souris sur une technique, ou sur sa description : le texte en entier
        int read = selKind == 0 && mx >= 92 && mx < 214 && my >= 157 && my < 206 ? selIndex : -1;
        for (int i = first; i < last; i++) if (Math.abs(mx - nodeX(i - first, shown)) <= NODE / 2.0 && Math.abs(my - NODE_Y) <= NODE / 2.0) read = i;
        if (read < 0) return;
        String key = moves.get(read).translationKey();
        List<FormattedCharSequence> lines = new java.util.ArrayList<>(font.split(Component.translatable(key).withStyle(net.minecraft.ChatFormatting.GOLD), 200));
        if (I18n.exists(key + ".desc")) lines.addAll(font.split(Component.translatable(key + ".desc"), 200));
        g.renderTooltip(font, lines, mouseX, mouseY);
    }

    private static boolean onArrow(int side, double mx, double my) {
        return mx >= ARROW_X[side] - 2 && mx < ARROW_X[side] + ARROW + 2 && my >= NODE_Y - 9 && my < NODE_Y + 9;
    }

    /** Une fleche de chaque cote des techniques, et le numero de la page. */
    private void arrows(GuiGraphics g, double mx, double my, int size) {
        int first = first(size), pages = (size + PAGE - 1) / PAGE;
        for (int side = 0; side < 2; side++) {
            boolean there = side == 0 ? first > 0 : first + PAGE < size;
            int x = ARROW_X[side], color = !there ? 0x606A4624 : onArrow(side, mx, my) ? 0xFFFFD54A : 0xFF8A5A24;
            for (int k = 0; k < 7; k++) {
                int at = side == 0 ? x + 3 + k : x + ARROW - 4 - k;
                g.fill(at, NODE_Y - k - 2, at + 1, NODE_Y + k + 2, 0xFF22120A);
                if (k > 0) g.fill(at, NODE_Y - k - 1, at + 1, NODE_Y + k + 1, color);
            }
        }
        text(g, (first / PAGE + 1) + " / " + pages, 334, 40, 0xFF3C220C, 40, 1f, false);
    }

    /** Ce qu'on a choisi, en bas : sa description a gauche, son prix et le bouton a droite. */
    private void renderDetails(GuiGraphics g, double mx, double my, List<Move> moves, int have) {
        Move move = moves.get(selIndex);
        boolean open = selIndex < have, next = selIndex == have;
        String full = Component.translatable(move.translationKey()).getString();
        int paren = full.indexOf('(');
        String name = paren > 0 ? full.substring(0, paren).trim() : full;
        int force = ClientState.upgrade(move, Skills.FORCE), cool = ClientState.upgrade(move, Skills.COOLDOWN);
        String price = "", status = "";
        int statusColor = 0xFF3C220C;
        String label;
        int back, ink;
        boolean active = false;
        boolean enough;

        if (selKind == 0) {
            String detail = paren > 0 && full.endsWith(")") ? full.substring(paren + 1, full.length() - 1) : "";
            if (!detail.isEmpty()) detail = Character.toUpperCase(detail.charAt(0)) + detail.substring(1);
            String descKey = move.translationKey() + ".desc";
            if (I18n.exists(descKey)) detail = I18n.get(descKey);
            g.drawString(font, font.plainSubstrByWidth(name, 118), 94, 159, 0xFF3C220C, false);
            int y = paragraph(g, detail, 94, 169, 118, 0xFF3C220C, 0.75f, 3);
            String info = Component.translatable("onepiecemod.skills.cooldown", (Skills.cooldownWith(move, cool) + 19) / 20).getString();
            if (force > 0) info += "  " + effect(move, force);
            if (!Skills.hasCooldownBranch(move)) info = effect(move, force);
            paragraph(g, info, 94, Math.min(y + 1, 197), 118, 0xFF6A4A24, 0.75f, 2);
            enough = free() || levels() >= Skills.cost(selIndex);
            if (open) {
                status = Component.translatable("onepiecemod.skills.button.done").getString();
                statusColor = 0xFF2E7D32;
                label = status;
                back = 0xFF2E6B34;
                ink = 0xFFD8F4D8;
            } else if (next) {
                status = free() ? Component.translatable("onepiecemod.skills.price_free").getString()
                        : Component.translatable("onepiecemod.skills.price", Skills.cost(selIndex)).getString();
                statusColor = enough ? 0xFF7A4A08 : 0xFFA02820;
                label = Component.translatable(enough ? "onepiecemod.skills.button.unlock" : "onepiecemod.skills.button.no_xp").getString();
                back = enough ? 0xFFD9A030 : 0xFF6A3A2C;
                ink = enough ? 0xFF3A2204 : 0xFFE8C8B8;
                active = true;
            } else {
                status = Component.translatable("onepiecemod.skills.button.locked").getString();
                statusColor = 0xFF5A4A3A;
                label = status;
                back = 0xFF444038;
                ink = 0xFF9A9288;
            }
        } else {
            int kind = selKind - 1;
            int lvl = kind == Skills.FORCE ? force : cool;
            String title = Component.translatable(kind == Skills.FORCE ? boostKey(move) : Skills.lasts(move) ? "onepiecemod.skills.up.lasts" : "onepiecemod.skills.up.cooldown").getString();
            g.fill(94, 159, 100, 165, kind == Skills.FORCE ? FORCE : COOL);
            g.drawString(font, font.plainSubstrByWidth(title, 108), 103, 158, 0xFF3C220C, false);
            g.drawString(font, font.plainSubstrByWidth(name, 118), 94, 170, 0xFF6A4A24, false);
            String now = kind == Skills.FORCE ? effect(move, lvl)
                    : faster(move, lvl);
            String each = kind == Skills.FORCE ? effect(move, 1)
                    : faster(move, 1);
            int y = paragraph(g, Component.translatable("onepiecemod.skills.up.level", lvl, Skills.MAX_UP).getString() + " : " + now,
                    94, 182, 118, 0xFF3C220C, 0.75f, 2);
            paragraph(g, Component.translatable("onepiecemod.skills.up.step", each).getString(), 94, Math.min(y + 1, 198), 118, 0xFF6A4A24, 0.75f, 1);
            int cost = Skills.upCost(selIndex, lvl);
            enough = free() || levels() >= cost;
            if (!open) {
                status = Component.translatable("onepiecemod.skills.button.locked").getString();
                statusColor = 0xFF5A4A3A;
                label = Component.translatable("onepiecemod.skills.button.need").getString();
                back = 0xFF444038;
                ink = 0xFF9A9288;
            } else if (lvl >= Skills.MAX_UP) {
                status = Component.translatable("onepiecemod.skills.button.max").getString();
                statusColor = 0xFF2E7D32;
                label = status;
                back = 0xFF2E6B34;
                ink = 0xFFD8F4D8;
            } else {
                status = free() ? Component.translatable("onepiecemod.skills.price_free").getString()
                        : Component.translatable("onepiecemod.skills.price", cost).getString();
                statusColor = enough ? 0xFF7A4A08 : 0xFFA02820;
                label = Component.translatable(enough ? "onepiecemod.skills.button.upgrade" : "onepiecemod.skills.button.no_xp").getString();
                back = enough ? 0xFFD9A030 : 0xFF6A3A2C;
                ink = enough ? 0xFF3A2204 : 0xFFE8C8B8;
                active = true;
            }
        }
        text(g, status, 330, 166, statusColor, 108, 1f, false);
        button(g, active && onButton(mx, my), back);
        text(g, label, BUTTON[0] + BUTTON[2] / 2, BUTTON[1] + 4, ink, BUTTON[2] - 8, 1f, false);
    }

    static boolean onButton(double mx, double my) { return mx >= BUTTON[0] && mx < BUTTON[0] + BUTTON[2] && my >= BUTTON[1] && my < BUTTON[1] + BUTTON[3]; }

    static void button(GuiGraphics g, boolean over, int back) {
        g.fill(BUTTON[0], BUTTON[1], BUTTON[0] + BUTTON[2], BUTTON[1] + BUTTON[3], over ? brighten(back) : back);
        g.fill(BUTTON[0], BUTTON[1], BUTTON[0] + BUTTON[2], BUTTON[1] + 1, 0x40FFFFFF);
    }

    private static int brighten(int color) {
        int r = Math.min(255, ((color >> 16) & 255) + 24), gr = Math.min(255, ((color >> 8) & 255) + 24), b = Math.min(255, (color & 255) + 24);
        return 0xFF000000 | r << 16 | gr << 8 | b;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double mx = ux(mouseX), my = uy(mouseY);
        for (int i = 0; i < TABS; i++) {
            int x = TAB_X, y = TAB_Y + i * TAB_STEP;
            if (mx >= x && mx < x + TAB_W && my >= y && my < y + TAB_H) {
                last = tab = i;
                return true;
            }
        }
        if (tab == HAKI) return haki.click(mx, my) || super.mouseClicked(mouseX, mouseY, button);
        if (tab == SHIP) return ships.click(mx, my) || super.mouseClicked(mouseX, mouseY, button);
        Fruit fruit = fruit();
        if (tab != 1 || fruit == Fruit.NONE) return super.mouseClicked(mouseX, mouseY, button);
        List<Move> moves = Skills.order(fruit);
        int size = moves.size(), have = have(fruit, size);
        // le bouton : debloquer ou ameliorer ce qui est choisi
        if (onButton(mx, my) && selIndex >= 0 && selIndex < size) {
            if (selKind == 0) {
                if (selIndex == have && have < size) PacketDistributor.sendToServer(new Net.Unlock());
            } else if (selIndex < have) {
                int lvl = ClientState.upgrade(moves.get(selIndex), selKind - 1);
                if (lvl < Skills.MAX_UP) PacketDistributor.sendToServer(new Net.Upgrade(moves.get(selIndex).ordinal(), selKind - 1));
            }
            return true;
        }
        int first = first(size), last = last(size), shown = last - first;
        // les fleches : la page d'avant ou d'apres
        if (size > page(size)) for (int side = 0; side < 2; side++) {
            int to = side == 0 ? first - PAGE : last;
            if (to < 0 || to >= size || !onArrow(side, mx, my)) continue;
            selIndex = to;
            selKind = 0;
            return true;
        }
        for (int i = first; i < last; i++) {
            float cx = nodeX(i - first, shown);
            if (Math.abs(mx - cx) <= NODE / 2.0 && Math.abs(my - NODE_Y) <= NODE / 2.0) {
                selIndex = i;
                selKind = 0;
                return true;
            }
            for (int kind = 0; kind < 2; kind++) {
                if (!Skills.hasBranch(moves.get(i), kind)) continue;
                for (int l = 1; l <= Skills.MAX_UP; l++) {
                    float[] p = pip(i - first, shown, kind, l);
                    if (Math.abs(mx - p[0]) <= PIP / 2.0 + 1.5 && Math.abs(my - p[1]) <= PIP / 2.0 + 1.5) {
                        selIndex = i;
                        selKind = kind + 1;
                        return true;
                    }
                }
            }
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
