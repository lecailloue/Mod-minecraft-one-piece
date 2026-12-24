package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;

/** L'armure de cire : des plaques qui coulent, de gros gants, et des bougies allumees sur le casque et les epaules (modele wax_armor). */
final class WaxArmor {
    static void draw(PoseStack pose, MultiBufferSource buffers, int light, PlayerModel<AbstractClientPlayer> model, float age) {
        ZoanShot shot = new ZoanShot("wax_armor").play("brule", age, 1);
        shot.on(pose, model.body, buffers, light, "torse");
        shot.on(pose, model.head, buffers, light, "casque");
        shot.on(pose, model.rightArm, buffers, light, "bras_right");
        shot.on(pose, model.leftArm, buffers, light, "bras_left");
        shot.on(pose, model.rightLeg, buffers, light, "jambe_right");
        shot.on(pose, model.leftLeg, buffers, light, "jambe_left");
    }

    /** Le gros gant de cire, dans le repere d'un bras du joueur : a la premiere personne. */
    static void gauntlet(PoseStack pose, MultiBufferSource buffers, int light, boolean right) {
        new ZoanShot("wax_armor").on(pose, null, buffers, light, right ? "gant_right" : "gant_left");
    }

    private WaxArmor() {}
}
