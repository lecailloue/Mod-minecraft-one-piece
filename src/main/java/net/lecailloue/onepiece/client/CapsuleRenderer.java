package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ship.Capsule;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Une capsule de plongee : le meme dessin que sur le pont ou dans la baie de la Raie d'Orage. */
final class CapsuleRenderer extends EntityRenderer<Capsule> {
    /** Le milieu du dessous de chacune, dans le modele du bateau. */
    private static final float[][] FOOT = {{0.625F * 16, 9.25F * 16, 6.25F * 16}, {0, 1.75F * 16, -2.125F * 16}};

    CapsuleRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.9F;
    }

    @Override
    public ResourceLocation getTextureLocation(Capsule pod) { return ZoanModel.of("raie").texture; }

    @Override
    public void render(Capsule pod, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        super.render(pod, yaw, partial, pose, buffers, light);
        Minecraft mc = Minecraft.getInstance();
        // du dedans, elle ne cache pas la mer
        if (mc.player != null && mc.player.getVehicle() == pod && mc.options.getCameraType().isFirstPerson()) return;
        ZoanModel m = ZoanModel.of("raie");
        int which = Mth.clamp(pod.which(), 0, 1), bone = m.bone(which == 0 ? "capsule" : "capsule_baie");
        if (bone < 0) return;
        float[] foot = FOOT[which];
        pose.pushPose();
        pose.translate(0, 1.2F, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partial, pod.yRotO, pod.getYRot())));
        pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partial, pod.xRotO, pod.getXRot())));
        pose.translate(0, -1.2F, 0);
        // dans le modele, elle est en travers du bateau
        pose.mulPose(Axis.YP.rotationDegrees(-90));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        pose.translate(-foot[0], -foot[1], -foot[2]);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture));
        PoseStack.Pose at = pose.last();
        float[] v = m.solid[bone];
        for (int p = 0; p < v.length; p += ZoanModel.STRIDE) {
            out.addVertex(at, v[p], v[p + 1], v[p + 2]).setColor(255, 255, 255, 255).setUv(v[p + 3], v[p + 4]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(at, v[p + 5], v[p + 6], v[p + 7]);
        }
        ZoanRender.shine(m.glow[bone], at, out, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }
}
