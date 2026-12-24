package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;

/**
 * Gonfle, le corps de la troisieme forme du caoutchouc est un ballon cousu, avec la tete du joueur sur le col (modele gum_balloon). Le reste
 * du temps, c'est le Colosse : voir ColosseBody.
 */
final class GearBody {
    /** Le col du ballon, en pixels au-dessus du sol, et le bas de son corps. */
    private static final float NECK = 47, SEAT = 4;

    static void balloon(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ClientState.gearAge(player.getId()) + partialTick, body = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float walk = player.walkAnimation.position(partialTick) * 0.66F, pace = Math.min(1, player.walkAnimation.speed(partialTick));
        float swing = player.getAttackAnim(partialTick), hit = swing <= 0 ? 0 : Mth.sin(Mth.sqrt(swing) * Mth.PI);
        boolean bursting = ClientState.gear(player.getId()) == 3;
        ZoanShot ball = new ZoanShot("gum_balloon");
        if (bursting) ball.play("eclate", Math.min(age, 9.9F), 1);
        else if (age < 16) ball.play("gonfle", age, 1);
        else ball.play("respire", age, 1);
        // il se dandine : une jambe puis l'autre, les bras a contretemps, un petit rebond a chaque pas
        turn(ball, "jambe_d", Mth.cos(walk) * 34 * pace, 0);
        turn(ball, "jambe_g", -Mth.cos(walk) * 34 * pace, 0);
        turn(ball, "bras_d", -Mth.cos(walk) * 16 * pace - 55 * hit, -28 * hit);
        turn(ball, "bras_g", Mth.cos(walk) * 16 * pace, 0);
        pose.pushPose();
        pose.translate(0, Math.abs(Mth.sin(walk)) * 0.16F * pace, 0);
        ZoanShot.face(pose, body, 0);
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.sin(walk) * 5 * pace));
        ball.draw(pose, 1, buffers, light);
        // la tete du joueur suit son regard, posee sur le col
        float tall = ball.size[ball.m.bone("corps")][1];
        pose.translate(0, (SEAT + (NECK - SEAT) * tall) / 16F, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.clamp(Mth.wrapDegrees(player.getViewYRot(partialTick) - body), -75, 75)));
        pose.mulPose(Axis.XP.rotationDegrees(-Mth.clamp(player.getViewXRot(partialTick), -45, 35)));
        pose.translate(0, 0.27F, 0);
        pose.scale(1.2F, 1.2F, 1.2F);
        Limbs.head(player.getSkin(), pose, buffers, light);
        pose.popPose();
    }

    private static void turn(ZoanShot ball, String bone, float x, float y) {
        float[] r = ball.turns[ball.m.bone(bone)];
        r[0] += x;
        r[1] += y;
    }

    private GearBody() {}
}
