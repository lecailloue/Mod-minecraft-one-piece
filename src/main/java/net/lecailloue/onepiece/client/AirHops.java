package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Net;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/**
 * Les sauts en l'air de la troisieme forme du caoutchouc : chaque nouvel appui sur la touche de saut, loin du sol, en demande un au serveur
 * (GearForm.hop), qui compte les dix sauts et la seconde d'attente.
 */
final class AirHops {
    /** La touche etait enfoncee, il etait pose quelque part, et un appui trop bref pour etre vu a la fin d'un tick. */
    private static boolean down, resting = true, tapped;

    static void key(InputEvent.Key event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getAction() == GLFW.GLFW_PRESS && mc.screen == null && mc.options.keyJump.matches(event.getKey(), event.getScanCode())) tapped = true;
    }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        boolean held = mc.options.keyJump.isDown(), pressed = tapped || held && !down, rested = resting;
        down = held;
        tapped = false;
        if (player == null || ClientState.gear(player.getId()) == 0 && !ClientState.snake(player.getId())) {
            resting = true;
            return;
        }
        resting = player.onGround() || player.isInWater() || player.onClimbable() || player.isPassenger();
        // l'appui qui lui a fait quitter le sol est un saut comme les autres
        if (!pressed || rested || resting || mc.screen != null || player.getAbilities().flying || player.isFallFlying()) return;
        PacketDistributor.sendToServer(new Net.GumHop((int) Math.signum(player.input.forwardImpulse), (int) Math.signum(player.input.leftImpulse)));
    }

    private AirHops() {}
}
