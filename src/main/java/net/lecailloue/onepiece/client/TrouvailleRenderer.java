package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Trouvaille;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;

/** Ce qu'une mission fait chercher : l'objet tourne au ras de l'herbe, dans un halo dore, sous un filet de lumiere qui depasse des buissons. */
public class TrouvailleRenderer extends EntityRenderer<Trouvaille> {
    private static final ResourceLocation LUEUR = OnePieceMod.id("textures/entity/trouvaille.png");

    public TrouvailleRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public ResourceLocation getTextureLocation(Trouvaille x) { return LUEUR; }

    @Override
    public boolean shouldRender(Trouvaille x, Frustum frustum, double cx, double cy, double cz) {
        var p = Minecraft.getInstance().player;
        return p != null && x.pour(p) && x.distanceToSqr(cx, cy, cz) < 64 * 64;
    }

    @Override
    public void render(Trouvaille x, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        if (Glow.shadow()) return;
        float t = x.tickCount + partial + x.getId() * 17 % 100, naissance = Math.min(1, (x.tickCount + partial) / 12F), haut = 0.35F + Mth.sin(t * 0.08F) * 0.07F;
        pose.pushPose();
        pose.translate(0, haut, 0);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(t * 2.2F));
        pose.scale(1.15F * naissance, 1.15F * naissance, 1.15F * naissance);
        Minecraft.getInstance().getItemRenderer().renderStatic(x.objet(), ItemDisplayContext.GROUND, Glow.light(), OverlayTexture.NO_OVERLAY, pose, buffers, x.level(), x.getId());
        pose.popPose();
        float bat = 0.85F + 0.15F * Mth.sin(t * 0.13F);
        VertexConsumer out = buffers.getBuffer(Glow.veil(LUEUR));
        // le halo, face a nous, un peu derriere l'objet
        pose.pushPose();
        pose.translate(0, 0.2F, 0);
        pose.mulPose(entityRenderDispatcher.cameraOrientation());
        carre(out, pose, -0.62F * bat, -0.62F * bat, 0.62F * bat, 0.62F * bat, -0.12F, 0, 0.5F, (int) (210 * naissance));
        pose.popPose();
        // le filet de lumiere, debout, qui tourne avec nous
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-entityRenderDispatcher.camera.getYRot()));
        carre(out, pose, -0.16F, 0.1F, 0.16F, 2.7F + 0.2F * bat, 0, 0.5F, 1, (int) (190 * bat * naissance));
        pose.popPose();
        pose.popPose();
    }

    private static void carre(VertexConsumer out, PoseStack pose, float x0, float y0, float x1, float y1, float z, float u0, float u1, int force) {
        var la = pose.last();
        int c = Glow.tint(), l = Glow.light();
        float[][] q = {{x0, y0, u0, 1}, {x1, y0, u1, 1}, {x1, y1, u1, 0}, {x0, y1, u0, 0}};
        for (float[] v : q) out.addVertex(la, v[0], v[1], z).setColor(c, c, c, force).setUv(v[2], v[3]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(l).setNormal(0, 1, 0);
        for (int i = 3; i >= 0; i--) out.addVertex(la, q[i][0], q[i][1], z).setColor(c, c, c, force).setUv(q[i][2], q[i][3]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(l).setNormal(0, 1, 0);
    }
}
