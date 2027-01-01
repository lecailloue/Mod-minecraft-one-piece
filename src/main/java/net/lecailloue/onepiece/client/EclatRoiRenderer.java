package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.EclatRoi;
import net.lecailloue.onepiece.RoiDechu;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Les branches de foudre du roi dechu (tools/vege/roi.py, faille), et ses eclairs, qui changent de forme a chaque instant. */
public class EclatRoiRenderer extends EntityRenderer<EclatRoi> {
    public EclatRoiRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(EclatRoi e) { return Sculpture.image("faille_roi"); }

    /** Un hasard qui ne change pas, entre -1 et 1. */
    static float hasard(int a, int b) { return Mth.sin((a * 12.9898F + b * 78.233F) % 1000) * 43758.5453F % 1; }

    /** Un eclair brise, de a jusqu'a b : du rouge autour, de l'or dedans. */
    static void eclair(VertexConsumer out, Vector3f a, Vector3f b, int graine, int n, float ecart, float large, float force) {
        Vector3f avant = a;
        for (int i = 1; i <= n; i++) {
            float f = i / (float) n, e = i == n ? 0 : ecart;
            Vector3f p = new Vector3f(a).lerp(b, f).add(hasard(graine, i) * e, hasard(graine + 7, i) * e * 0.4F, hasard(graine + 13, i) * e);
            SibylleRenderer.trait(out, avant, p, large, force * 0.8F, 1, 0.16F, 0.10F);
            SibylleRenderer.trait(out, avant, p, large * 0.42F, force, 1, 0.80F, 0.36F);
            avant = p;
        }
    }

    @Override
    public void render(EclatRoi e, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float t = e.tickCount + partialTick - e.delai();
        if (t < 0) return;
        if (e.genre() == EclatRoi.FOUDRE) {
            if (Glow.shadow()) return;
            float f = Mth.clamp(1 - t / EclatRoi.ECLAIR, 0, 1);
            VertexConsumer out = buffers.getBuffer(SibylleRenderer.RAI);
            Matrix4f m = pose.last().pose();
            Vector3f haut = m.transformPosition(new Vector3f(hasard(e.getId(), 1) * 1.5F, 17, hasard(e.getId(), 2) * 1.5F)), bas = m.transformPosition(new Vector3f());
            int graine = e.getId() * 31 + (int) (t / 1.5F);
            eclair(out, haut, bas, graine, 9, 1.0F, 0.34F * (0.4F + 0.6F * f), f);
            for (int i = 0; i < 2; i++) {   // deux branches qui s'en ecartent
                Vector3f de = new Vector3f(haut).lerp(bas, 0.4F + 0.22F * i), a = new Vector3f(bas).add(hasard(graine, 20 + i) * 3, 1.5F + i, hasard(graine, 30 + i) * 3);
                eclair(out, de, a, graine + 50 + i, 4, 0.6F, 0.15F, f * 0.8F);
            }
            for (int i = 0; i < 6; i++) {   // l'impact
                double an = i * 1.047 + hasard(graine, 40 + i);
                eclair(out, bas, m.transformPosition(new Vector3f((float) Math.cos(an) * 1.5F, 0.15F, (float) Math.sin(an) * 1.5F)), graine + 80 + i, 3, 0.3F, 0.11F, f);
            }
            return;
        }
        float k = RoiDechu.ECHELLE * 1.7F * e.taille(), f = Math.min(1, t / EclatRoi.SORT), sortie = f < 1 ? f * f * (3 - 2 * f) : 1 + 0.1F * Mth.sin(Math.min(1, (t - EclatRoi.SORT) / 4) * Mth.PI), rentre = Mth.clamp((t - EclatRoi.RESTE) / EclatRoi.RENTRE, 0, 1);
        pose.pushPose();
        pose.translate(0, -1.7F * e.taille() * (1 - sortie * (1 - rentre)), 0);
        pose.mulPose(Axis.YP.rotationDegrees(-e.getYRot()));
        pose.scale(k, k, k);
        Matrix3f n = new Matrix3f(pose.last().normal());
        Sculpture.dessine(Sculpture.lis("faille_roi").os[0], new Matrix4f(pose.last().pose()), new Matrix3f(n), n, buffers.getBuffer(Sculpture.matiere("faille_roi")), LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, -1, !Glow.shadow(), 0.7F, true);
        pose.popPose();
        super.render(e, entityYaw, partialTick, pose, buffers, light);
    }
}
