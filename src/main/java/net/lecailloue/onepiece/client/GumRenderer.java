package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GumEntity;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Dessine un bras ou une jambe de caoutchouc etire, avec le skin du joueur. */
public class GumRenderer extends EntityRenderer<GumEntity> {
    /** Un bras du skin fait 12 pixels, soit 0,75 bloc, et 4 pixels (0,25 bloc) de large. */
    private static final float MODEL_LENGTH = 0.75F;

    public GumRenderer(EntityRendererProvider.Context context) {
        super(context);
        Limbs.bake(context);
    }

    @Override
    public void render(GumEntity gum, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        // dans la seconde forme, le membre est celui du corps souple, teinte de rose
        if (gum.level().getEntity(gum.ownerId()) instanceof AbstractClientPlayer owner && SurgeBody.limb(gum, owner, partialTick, pose, buffers, light)) return;
        float yRot = Mth.rotLerp(partialTick, gum.yRotO, gum.getYRot());
        float xRot = Mth.rotLerp(partialTick, gum.xRotO, gum.getXRot());
        float length = Math.max(0.2F, gum.length());
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        pose.mulPose(Axis.XP.rotationDegrees(xRot - 90));
        // apres cette rotation, le poing est du cote -Y du repere (comme pour les membres detaches) :
        // le membre est centre a mi-longueur de l'epaule, et etire sur son axe long
        pose.translate(0, -length / 2, 0);
        pose.scale(gum.thick(), length / MODEL_LENGTH, gum.thick());
        Limbs.draw(gum.limb(), Limbs.skin(gum.level().getEntity(gum.ownerId())), pose, buffers, light);
        pose.popPose();
        super.render(gum, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(GumEntity gum) {
        return gum.level().getEntity(gum.ownerId()) instanceof AbstractClientPlayer player
                ? player.getSkin().texture() : Limbs.skin(null).texture();
    }
}
