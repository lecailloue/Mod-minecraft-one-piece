package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.HanaEntity;
import net.lecailloue.onepiece.PartEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

/** Les bras qui eclosent ont le skin du lanceur. */
public class HanaRenderer extends EntityRenderer<HanaEntity> {
    public HanaRenderer(EntityRendererProvider.Context context) {
        super(context);
        Limbs.bake(context);
    }

    /**
     * Un bras attache par l'epaule au point courant. Angle autour de X : -180 = vers le haut, -90 = vers l'avant.
     */
    private static void arm(PoseStack pose, MultiBufferSource buffers, int light, PlayerSkin skin, float angle, float scale) {
        pose.pushPose();
        pose.mulPose(Axis.XP.rotationDegrees(angle));
        pose.translate(0, -0.375F * scale, 0);
        pose.scale(scale, scale, scale);
        Limbs.draw(PartEntity.Limb.RIGHT_ARM, skin, pose, buffers, light);
        pose.popPose();
    }

    @Override
    public void render(HanaEntity hana, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        PlayerSkin skin = Limbs.skin(hana.level().getEntity(hana.ownerId()));
        float age = hana.tickCount + partialTick;
        float grow = Math.min(1, age / 5F);
        float yRot = hana.getYRot();
        pose.pushPose();
        switch (hana.kind()) {
            case GRAB, CLUTCH, SLAP -> {
                Entity target = hana.level().getEntity(hana.aux());
                float width = target == null ? 0.6F : target.getBbWidth();
                float height = target == null ? 1.8F : target.getBbHeight();
                int arms = hana.kind() == HanaEntity.Kind.GRAB ? 2 : hana.kind() == HanaEntity.Kind.CLUTCH ? 6 : 4;
                for (int i = 0; i < arms; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.YP.rotationDegrees(-yRot + 90 + i * 360F / arms));
                    float level = height * (arms == 2 ? 0.7F : 0.3F + 0.5F * (i % 3) / 2F);
                    // le bras sort du cote et revient vers la cible
                    float reach = width / 2 + 0.6F;
                    if (hana.kind() == HanaEntity.Kind.SLAP) reach += 0.25F * Mth.sin(age * 1.3F + i * 1.7F);
                    pose.translate(0, level, -reach);
                    arm(pose, buffers, light, skin, -90, grow);
                    pose.popPose();
                }
            }
            case FIELD -> {
                pose.mulPose(Axis.YP.rotationDegrees(-yRot));
                float sway = Mth.sin(age * 0.4F + hana.getId()) * 20;
                arm(pose, buffers, light, skin, -180 + sway, 1.5F * grow);
            }
            case GIANT -> {
                pose.mulPose(Axis.YP.rotationDegrees(-yRot));
                // le bras se dresse, reste un instant en l'air puis s'abat
                float t = Mth.clamp((age - 12) / 6F, 0, 1);
                float angle = -200 + (200 - 75) * t * t;
                pose.translate(0, 0.8F, 0);
                arm(pose, buffers, light, skin, angle, 6F * Math.min(1, age / 10F));
            }
        }
        pose.popPose();
        super.render(hana, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(HanaEntity hana) { return Limbs.skin(hana.level().getEntity(hana.ownerId())).texture(); }
}
