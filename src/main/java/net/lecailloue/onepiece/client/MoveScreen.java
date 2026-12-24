package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Skills;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Menu de choix de la technique : les techniques verrouillees sont grisees. */
public class MoveScreen extends Screen {
    static Fruit current() {
        Minecraft mc = Minecraft.getInstance();
        Fruit fruit = mc.player == null ? Fruit.NONE : ClientState.fruit(mc.player.getId());
        return fruit == Fruit.NONE ? ClientSetup.selected.fruit : fruit;
    }

    private final Fruit fruit = current();
    private int top;

    public MoveScreen() { super(Component.translatable("onepiecemod.menu.title." + current().key)); }

    @Override
    protected void init() {
        List<Move> moves = Skills.order(fruit);
        // une longue liste se range en colonnes, pour tenir dans l'ecran
        int rows = Math.max(6, (height - 60) / 20), columns = (moves.size() + rows - 1) / rows;
        if (columns > 1) rows = columns == 3 && moves.size() == 18 ? 6 : (moves.size() + columns - 1) / columns;
        rows = Math.min(rows, moves.size());
        int wide = columns == 1 ? 260 : Math.min(200, (width - 12) / columns - 4), first = columns == 1 ? height / 2 - 100 : height / 2 - rows * 10 - 8;
        top = first;
        for (int i = 0; i < moves.size(); i++) {
            Move move = moves.get(i);
            boolean open = ClientState.unlocked(move);
            Component name = Component.translatable(move.translationKey());
            Button button = Button.builder(open ? name : Component.literal(name.getString() + "  (" + Component.translatable("onepiecemod.skill.locked_tag").getString() + ")"), b -> {
                ClientSetup.selected = move;
                onClose();
            }).bounds(width / 2 - columns * (wide + 4) / 2 + 2 + i / rows * (wide + 4), first + i % rows * 20, wide, 18).build();
            button.active = open;
            addRenderableWidget(button);
        }
        addRenderableWidget(Button.builder(Component.translatable("onepiecemod.skills.title"), b -> minecraft.setScreen(new SkillScreen()))
                .bounds(width / 2 - 130, first + rows * 20 + 6, 260, 18).build());
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, top - 14, 0xFFD54A);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
