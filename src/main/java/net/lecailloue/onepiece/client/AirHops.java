package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.GearForm;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.SnakeForm;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ComputeFovModifierEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/**
 * Les sauts en l'air de la troisieme forme du caoutchouc : chaque nouvel appui sur la touche de saut, loin du sol, en demande un au serveur
 * (GearForm.hop), qui compte les dix sauts et l'attente. Pour la Fulgurance ce sont de grands bonds vers l'avant : aussi depuis le sol quand il
 * court, et l'un apres l'autre tant que la touche reste enfoncee ; pendant un bond, il garde ici sa vitesse.
 */
final class AirHops {
    /** Pendant combien de ticks un bond garde sa vitesse, et de combien il peut tourner a chaque tick, en radians. */
    private static final int GLIDE = 14;
    private static final double TURN = 0.09;
    /** La touche etait enfoncee, il etait pose quelque part, au sol, et un appui trop bref pour etre vu a la fin d'un tick. */
    private static boolean down, resting = true, ground, tapped;
    /** L'heure du dernier bond, combien de ticks il y a, et s'il a deja demande le suivant en gardant la touche enfoncee. */
    private static int last, since = 1000;
    private static boolean asked;

    static void key(InputEvent.Key event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getAction() == GLFW.GLFW_PRESS && mc.screen == null && mc.options.keyJump.matches(event.getKey(), event.getScanCode())) tapped = true;
    }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        boolean held = mc.options.keyJump.isDown(), pressed = tapped || held && !down, rested = resting, grounded = ground;
        down = held;
        tapped = false;
        if (player == null || ClientState.gear(player.getId()) == 0 && !ClientState.snake(player.getId())) {
            resting = true;
            return;
        }
        ground = player.onGround();
        resting = ground || player.isInWater() || player.onClimbable() || player.isPassenger();
        boolean free = !resting && mc.screen == null && !player.getAbilities().flying && !player.isFallFlying();
        if (ClientState.snake(player.getId())) {
            since++;
            if (ClientState.gearPose(player.getId()) == GearForm.Pose.BOUND && ClientState.gearPoseAt(player.getId()) != last) {
                last = ClientState.gearPoseAt(player.getId());
                since = ClientState.gearPoseAge(player.getId());
                asked = false;
            }
            if (!free) return;
            // il quitte le sol en courant ; un nouvel appui en l'air ; ou la touche encore enfoncee quand le bond commence a redescendre
            boolean chain = held && !asked && since < 60 && player.getDeltaMovement().y < -0.42;
            if (rested ? grounded && (held || pressed) && player.isSprinting() : pressed || chain) {
                asked = chain;
                ask(player);
            }
            glide(player);
            return;
        }
        // l'appui qui lui a fait quitter le sol est un saut comme les autres
        if (pressed && !rested && free) ask(player);
    }

    private static void ask(LocalPlayer player) { PacketDistributor.sendToServer(new Net.GumHop((int) Math.signum(player.input.forwardImpulse), (int) Math.signum(player.input.leftImpulse))); }

    /** L'air ne le freine pas : il file a la meme vitesse jusqu'en haut de l'arc, et tourne doucement vers ou il va. */
    private static void glide(LocalPlayer player) {
        Vec3 v = player.getDeltaMovement();
        if (since < 2 || since > GLIDE || player.horizontalCollision || player.input.forwardImpulse < 0 || v.horizontalDistanceSqr() < 0.04) return;
        double f = Math.signum(player.input.forwardImpulse), l = Math.signum(player.input.leftImpulse);
        Vec3 front = Vec3.directionFromRotation(0, player.getYRot()), want = f == 0 && l == 0 ? front : front.scale(f).add(new Vec3(front.z, 0, -front.x).scale(l));
        double now = Math.atan2(v.z, v.x), turn = Math.atan2(want.z, want.x) - now, speed = Math.max(SnakeForm.BOUND_SPEED, v.horizontalDistance());
        now += Mth.clamp(Math.atan2(Math.sin(turn), Math.cos(turn)), -TURN, TURN);
        player.setDeltaMovement(Math.cos(now) * speed, v.y, Math.sin(now) * speed);
    }

    /** Si rapide que le jeu elargirait la vue meme a l'arret : on garde un regard normal, et un peu plus large quand il court. */
    static void view(ComputeFovModifierEvent event) {
        if (!ClientState.snake(event.getPlayer().getId()) || event.getPlayer().isUsingItem()) return;
        float most = event.getPlayer().isSprinting() ? 1.32F : 1.1F;
        event.setNewFovModifier(Math.min(event.getNewFovModifier(), Mth.lerp(Minecraft.getInstance().options.fovEffectScale().get().floatValue(), 1, most)));
    }

    private AirHops() {}
}
