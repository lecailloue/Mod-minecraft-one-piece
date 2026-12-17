package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.Skills;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.List;

/**
 * L'arbre de competences du fruit : un tronc au milieu, une technique de chaque cote a tour de role. On ne
 * debloque que la suivante, avec des niveaux d'experience.
 */
public class SkillScreen extends Screen {
    private static final int BOX_W = 170, BOX_H = 22, TOP = 56;
    private static final int GOLD = 0xFFFFD54A, GREEN = 0xFF4CD964, GREY = 0xFF5A5A5A, RED = 0xFFE05050;

    public SkillScreen() { super(Component.translatable("onepiecemod.skills.title")); }

    private Fruit fruit() { return MoveScreen.current(); }

    private int step(int count) { return Math.max(15, Math.min(34, (height - TOP - 30) / Math.max(1, count))); }

    private int boxLeft(int index) { return index % 2 == 0 ? width / 2 - 14 - BOX_W : width / 2 + 14; }

    private int boxTop(int index, int count) { return TOP + index * step(count) - BOX_H / 2; }

    private boolean free() { return minecraft != null && minecraft.player != null && minecraft.player.getAbilities().instabuild; }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        // le fond d'abord : "super.render" le dessine
        super.render(graphics, mouseX, mouseY, partialTick);
        Fruit fruit = fruit();
        List<Move> moves = Skills.order(fruit);
        int have = Math.min(moves.size(), ClientState.SKILLS[fruit.ordinal()]);
        int levels = minecraft.player == null ? 0 : minecraft.player.experienceLevel;
        graphics.drawCenteredString(font, title, width / 2, 10, GOLD);
        graphics.drawCenteredString(font, Component.translatable("onepiecemod.fruit.tooltip." + fruit.key), width / 2, 22, 0xFFBBBBBB);
        graphics.drawCenteredString(font, free() ? Component.translatable("onepiecemod.skills.free")
                : Component.translatable("onepiecemod.skills.levels", levels), width / 2, 34, 0xFF7CFC7C);
        int count = moves.size();
        // le tronc
        int spineX = width / 2;
        for (int i = 0; i + 1 < count; i++) {
            graphics.fill(spineX - 1, TOP + i * step(count), spineX + 1, TOP + (i + 1) * step(count), i + 1 < have ? GREEN : GREY);
        }
        Move hover = null;
        for (int i = 0; i < count; i++) {
            Move move = moves.get(i);
            int left = boxLeft(i), top = boxTop(i, count), centre = TOP + i * step(count);
            boolean open = i < have, next = i == have;
            boolean enough = free() || levels >= Skills.cost(i);
            int border = open ? GREEN : next ? (enough ? GOLD : RED) : GREY;
            // la branche entre le tronc et la technique
            int stubFrom = i % 2 == 0 ? left + BOX_W : spineX, stubTo = i % 2 == 0 ? spineX : left;
            graphics.fill(stubFrom, centre - 1, stubTo, centre + 1, open ? GREEN : GREY);
            graphics.fill(spineX - 3, centre - 3, spineX + 3, centre + 3, border);
            boolean over = mouseX >= left && mouseX < left + BOX_W && mouseY >= top && mouseY < top + BOX_H;
            if (over) hover = move;
            graphics.fill(left - 1, top - 1, left + BOX_W + 1, top + BOX_H + 1, border);
            graphics.fill(left, top, left + BOX_W, top + BOX_H, open ? 0xFF14301C : next ? (over ? 0xFF4A3E14 : 0xFF362E10) : 0xFF1B1B1B);
            int color = open ? 0xFFFFFFFF : next ? GOLD : 0xFF777777;
            Component price = Component.translatable("onepiecemod.skills.cost", Skills.cost(i));
            int room = BOX_W - 10 - (open ? 0 : font.width(price) + 8);
            String label = (i + 1) + ". " + Component.translatable(move.translationKey()).getString();
            if (font.width(label) > room) label = font.plainSubstrByWidth(label, room - font.width("...")) + "...";
            graphics.drawString(font, label, left + 5, top + 7, color, false);
            if (!open) {
                graphics.drawString(font, price, left + BOX_W - 4 - font.width(price), top + 7, next ? (enough ? GOLD : RED) : 0xFF666666, false);
            }
        }
        graphics.drawCenteredString(font, Component.translatable("onepiecemod.skills.hint"), width / 2, height - 14, 0xFF999999);
        if (hover != null) {
            graphics.renderComponentTooltip(font, List.of(Component.translatable(hover.translationKey()),
                    Component.translatable("onepiecemod.skills.cooldown", (hover.cooldown + 19) / 20)), mouseX, mouseY);
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        Fruit fruit = fruit();
        List<Move> moves = Skills.order(fruit);
        int have = ClientState.SKILLS[fruit.ordinal()];
        if (have < moves.size()) {
            int left = boxLeft(have), top = boxTop(have, moves.size());
            if (mouseX >= left && mouseX < left + BOX_W && mouseY >= top && mouseY < top + BOX_H) {
                PacketDistributor.sendToServer(new Net.Unlock());
                return true;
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
