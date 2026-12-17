package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.ItoEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Se balancer aux fils, comme un homme-araignee : le fil retient le joueur comme la corde d'un pendule, se
 * raccourcit peu a peu, et le relacher le projette en avant. Calcule par le jeu du joueur lui-meme.
 */
public final class StringSwing {
    private static int current = -1;
    private static double rope;
    private static boolean airborne;

    static void tick(PlayerTickEvent.Pre event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || event.getEntity() != mc.player) return;
        LocalPlayer player = mc.player;
        ItoEntity string = null;
        for (ItoEntity found : player.level().getEntitiesOfClass(ItoEntity.class, player.getBoundingBox().inflate(64),
                s -> s.ownerId() == player.getId() && s.kind() == ItoEntity.Kind.SWING)) {
            if (string == null || found.getId() > string.getId()) string = found;
        }
        if (string == null) {
            // le fil vient d'etre lache : on file dans son elan
            if (current != -1 && !player.onGround()) {
                Vec3 v = player.getDeltaMovement();
                player.setDeltaMovement(v.x * 1.25, v.y + 0.3, v.z * 1.25);
            }
            current = -1;
            if (airborne && !player.isCreative() && !player.isSpectator()) player.getAbilities().flying = false;
            if (player.onGround()) airborne = false;
            return;
        }
        Vec3 to = string.anchor().subtract(player.position().add(0, 1, 0));
        double distance = to.length();
        if (distance < 0.1) return;
        Vec3 pull = to.scale(1 / distance);
        Vec3 velocity = player.getDeltaMovement();
        if (current != string.getId()) {
            current = string.getId();
            rope = Math.max(4, distance * 0.88);
            if (player.onGround()) velocity = new Vec3(velocity.x, Math.max(velocity.y, 0.6), velocity.z);
        }
        // Doflamingo enroule son fil : c'est ce qui donne l'elan
        rope = Math.max(4, Math.min(rope, distance + 1) - 0.42);
        if (distance > rope) {
            double radial = velocity.dot(pull);
            if (radial < 0) velocity = velocity.subtract(pull.scale(radial));
            velocity = velocity.add(pull.scale(Math.min(0.24, (distance - rope) * 0.09)));
        }
        velocity = velocity.add(pull.scale(0.02));
        // on se dirige en regardant, plus fort en avancant
        Vec3 look = Vec3.directionFromRotation(0, player.getYRot());
        double steer = player.input.forwardImpulse > 0 ? 0.06 : 0.015;
        velocity = velocity.add(look.scale(steer));
        // le jeu freine tout ce qui est en l'air : on compense en partie
        velocity = velocity.multiply(1.06, 1, 1.06);
        if (velocity.length() > 1.9) velocity = velocity.normalize().scale(1.9);
        airborne = true;
        player.getAbilities().flying = false;
        player.setDeltaMovement(velocity);
        player.fallDistance = 0;
    }

    private StringSwing() {}
}
