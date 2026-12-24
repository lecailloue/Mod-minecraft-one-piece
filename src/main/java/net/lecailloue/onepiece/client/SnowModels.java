package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.world.entity.HumanoidArm;

/** Monet : l'epee, le bouclier et l'armure de glace portes par le joueur (modele snow_gear ; les soldats ont les leurs dans snow_soldier). */
final class SnowModels {
    /** L'epee tenue a la main, dans le repere d'un bras du joueur : la lame va le long de +y. */
    static void sword(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean firstPerson) {
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.56F, 0);
        if (firstPerson) {
            pose.mulPose(Axis.XP.rotationDegrees(-60));
            pose.mulPose(Axis.ZP.rotationDegrees(right ? 12 : -12));
            pose.scale(0.55F, 0.55F, 0.55F);
        } else {
            pose.mulPose(Axis.XP.rotationDegrees(-112));
        }
        // le fil vers l'avant
        pose.mulPose(Axis.YP.rotationDegrees(180));
        new ZoanShot("snow_gear").sky().draw(pose, 1, buffers, light, "epee");
        pose.popPose();
    }

    /** L'arme, le bouclier et l'armure de neige portes par le joueur. */
    static final class GearLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        GearLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            int id = player.getId();
            if (player.isInvisible() || ClientState.has(id, ClientState.SNOW_MELD)) return;
            PlayerModel<AbstractClientPlayer> model = getParentModel();
            boolean right = player.getMainArm() == HumanoidArm.RIGHT;
            if (ClientState.has(id, ClientState.SNOW_SWORD)) {
                pose.pushPose();
                (right ? model.rightArm : model.leftArm).translateAndRotate(pose);
                sword(pose, buffers, light, right, false);
                pose.popPose();
            }
            boolean shield = ClientState.has(id, ClientState.SNOW_SHIELD), armor = ClientState.has(id, ClientState.SNOW_ARMOR);
            if (!shield && !armor) return;
            ZoanShot gear = new ZoanShot("snow_gear");
            if (shield) gear.on(pose, right ? model.leftArm : model.rightArm, buffers, light, "bouclier");
            if (!armor) return;
            gear.on(pose, model.body, buffers, light, "torse");
            gear.on(pose, model.head, buffers, light, "casque");
            gear.on(pose, model.rightArm, buffers, light, "bras_right");
            gear.on(pose, model.leftArm, buffers, light, "bras_left");
            gear.on(pose, model.rightLeg, buffers, light, "jambe_right");
            gear.on(pose, model.leftLeg, buffers, light, "jambe_left");
        }
    }

    private SnowModels() {}
}
