package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.PartEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;

/** Dessine un morceau isole avec le skin du joueur. */
public final class Limbs {
    private static PlayerModel<LivingEntity> wide, slim;

    public static void bake(EntityRendererProvider.Context context) {
        wide = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER), false);
        slim = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    public static PlayerSkin skin(Entity owner) {
        if (owner instanceof AbstractClientPlayer player) return player.getSkin();
        return DefaultPlayerSkin.get(Minecraft.getInstance().getUser().getProfileId());
    }

    public static PlayerModel<LivingEntity> model(PlayerSkin skin) { return skin.model() == PlayerSkin.Model.SLIM ? slim : wide; }

    /** Dessine le morceau, centre sur l'origine courante. */
    public static void draw(PartEntity.Limb limb, PlayerSkin skin, PoseStack pose, MultiBufferSource buffers, int light) {
        draw(limb, skin, skin.texture(), pose, buffers, light);
    }

    /** Meme morceau, avec une autre texture (le corps d'acier). */
    public static void draw(PartEntity.Limb limb, PlayerSkin skin, ResourceLocation texture, PoseStack pose,
                            MultiBufferSource buffers, int light) {
        PlayerModel<LivingEntity> model = skin.model() == PlayerSkin.Model.SLIM ? slim : wide;
        if (model == null) return;
        switch (limb) {
            case RIGHT_ARM -> part(pose, buffers, texture, light, -1, 4, model.rightArm, model.rightSleeve);
            case LEFT_ARM -> part(pose, buffers, texture, light, 1, 4, model.leftArm, model.leftSleeve);
            case RIGHT_LEG -> part(pose, buffers, texture, light, 0, 6, model.rightLeg, model.rightPants);
            case LEFT_LEG -> part(pose, buffers, texture, light, 0, 6, model.leftLeg, model.leftPants);
            case TORSO -> part(pose, buffers, texture, light, 0, 6, model.body, model.jacket);
        }
    }

    public static void head(PlayerSkin skin, PoseStack pose, MultiBufferSource buffers, int light) {
        head(skin, skin.texture(), pose, buffers, light);
    }

    public static void head(PlayerSkin skin, ResourceLocation texture, PoseStack pose, MultiBufferSource buffers, int light) {
        PlayerModel<LivingEntity> model = skin.model() == PlayerSkin.Model.SLIM ? slim : wide;
        if (model == null) return;
        part(pose, buffers, texture, light, 0, -4, model.head, model.hat);
    }

    private static void part(PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light,
                             float centerX, float centerY, ModelPart... parts) {
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucent(texture));
        pose.pushPose();
        pose.scale(-1.0F, -1.0F, 1.0F);
        for (ModelPart part : parts) {
            PartPose before = part.storePose();
            part.visible = true;
            part.setPos(-centerX, -centerY, 0);
            part.setRotation(0, 0, 0);
            part.render(pose, consumer, light, OverlayTexture.NO_OVERLAY);
            part.loadPose(before);
        }
        pose.popPose();
    }

    private Limbs() {}
}
