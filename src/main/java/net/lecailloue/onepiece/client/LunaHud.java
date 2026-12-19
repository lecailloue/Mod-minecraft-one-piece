package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.ViewportEvent;

/** Les phases de la lune a cote des techniques, et le ciel qui rougit sous la lune rouge. */
public final class LunaHud {
    /** 0 : rien ; 1 : tout le ciel est rouge. */
    private static float red;

    private LunaHud() {}

    public static float red() { return red; }

    public static void draw(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        boolean blood = false;
        for (AbstractClientPlayer other : mc.level.players()) {
            if (ClientState.has(other.getId(), ClientState.MOON_BLOOD) && other.distanceTo(mc.player) < 150) blood = true;
        }
        red += ((blood ? 1F : 0F) - red) * Math.min(1F, 0.03F * delta.getRealtimeDeltaTicks());
        if (red > 0.01F) {
            int alpha = (int) (0x2C * red);
            int w = graphics.guiWidth(), h = graphics.guiHeight();
            graphics.fill(0, 0, w, h, (alpha << 24) | 0x900010);
            // un vignettage sombre et rouge sur les bords
            int band = Math.max(2, h / 36);
            for (int i = 0; i < 14; i++) {
                float f = 1F - i / 14F;
                int c = ((int) (0x78 * red * f * f) << 24) | 0x1A0004;
                graphics.fill(0, i * band, w, (i + 1) * band, c);
                graphics.fill(0, h - (i + 1) * band, w, h - i * band, c);
                graphics.fill(0, i * band, (i + 1) * band, h, c);
                graphics.fill(w - (i + 1) * band, 0, w - i * band, h, c);
            }
        }
        if (mc.options.hideGui || ClientState.fruit(mc.player.getId()) != Fruit.LUNE) return;
        int charge = ClientState.moonCharge(mc.player.getId());
        int cx = 20, cy = graphics.guiHeight() - 30 - 16, r = 10;
        float full = charge >= 7 ? 1F : (charge + 0.45F) / 7.45F;
        boolean pulse = charge >= 7;
        float beat = 0.5F + 0.5F * Mth.sin((mc.player.tickCount + delta.getGameTimeDeltaPartialTick(false)) * 0.35F);
        int lit = pulse ? lerp(0xFFE8EEFF, 0xFFE02030, beat) : 0xFFE8EEFF;
        int edge = pulse ? lerp(0xFF8090D0, 0xFFFF5060, beat) : 0xFF8090D0;
        for (int dy = -r - 1; dy <= r + 1; dy++) {
            int outer = (int) Math.round(Math.sqrt(Math.max(0, (r + 1) * (r + 1) - dy * dy)));
            graphics.fill(cx - outer, cy + dy, cx + outer + 1, cy + dy + 1, edge);
        }
        for (int dy = -r; dy <= r; dy++) {
            int half = (int) Math.round(Math.sqrt(Math.max(0, r * r - dy * dy)));
            graphics.fill(cx - half, cy + dy, cx + half + 1, cy + dy + 1, 0xFF12163A);
            int from = (int) Math.round(half * Math.cos(Math.PI * full));
            if (from <= half) graphics.fill(cx + from, cy + dy, cx + half + 1, cy + dy + 1, lit);
        }
        graphics.drawString(mc.font, charge + "/7", cx + r + 5, cy - 4, pulse ? 0xFF5060 : 0xC8D4FF);
    }

    private static int lerp(int a, int b, float t) {
        int out = 0xFF000000;
        for (int shift = 0; shift <= 16; shift += 8) {
            int x = (a >> shift) & 255, y = (b >> shift) & 255;
            out |= ((int) (x + (y - x) * t) & 255) << shift;
        }
        return out;
    }

    /** Le ciel et le brouillard virent au rouge sang. */
    public static void fog(ViewportEvent.ComputeFogColor event) {
        if (red < 0.01F) return;
        event.setRed(Mth.lerp(red, event.getRed(), 0.34F));
        event.setGreen(Mth.lerp(red, event.getGreen(), 0.0F));
        event.setBlue(Mth.lerp(red, event.getBlue(), 0.03F));
    }
}
