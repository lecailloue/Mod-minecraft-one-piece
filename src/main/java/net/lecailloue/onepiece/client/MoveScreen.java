package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.Move;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Menu de choix de la technique. */
public class MoveScreen extends Screen {
    public MoveScreen() { super(Component.translatable("onepiecemod.menu.title")); }

    @Override
    protected void init() {
        Move[] moves = Move.values();
        for (int i = 0; i < moves.length; i++) {
            Move move = moves[i];
            addRenderableWidget(Button.builder(Component.translatable(move.translationKey()), button -> {
                ClientSetup.selected = move;
                onClose();
            }).bounds(width / 2 - 100, height / 2 - 100 + i * 22, 200, 20).build());
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, height / 2 - 114, 0xFFD54A);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
