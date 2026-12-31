package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.FeuPegase;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Ce que lance l'homme pegase : sa boule de feu, ses plumes, ses colonnes et le cercle qui les annonce, ses trainees (FeuPegase). */
public class FeuPegaseRenderer extends EntityRenderer<FeuPegase> {
    public FeuPegaseRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(FeuPegase f) { return TextureAtlas.LOCATION_BLOCKS; }

    @Override
    public void render(FeuPegase e, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float t = e.tickCount + partialTick, force = e.force(partialTick), phase = (e.getId() * 0.37F) % 1;
        int g = e.genre();
        pose.pushPose();
        if (g <= FeuPegase.PLUME) {
            pose.translate(0, e.getBbHeight() / 2, 0);
            pose.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partialTick, e.yRotO, e.getYRot())));
            pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partialTick, e.xRotO, e.getXRot())));
        }
        if (g == FeuPegase.PLUME) plume(e, t, force, pose, buffers, light);
        else {
            if (g == FeuPegase.PILIER && e.attente() > 0 && t < e.attente() + 10) cercle(t, e.attente(), pose, buffers);
            for (int passe = 0; passe < 2; passe++) {
                if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(FlammesPegase.MATIERE);
                VertexConsumer out = buffers.getBuffer(passe == 0 ? FlammesPegase.MATIERE : FlammesPegase.LUMIERE);
                float eclat = passe == 0 ? 1 : 0.32F;
                Matrix4f m = new Matrix4f(pose.last().pose());
                switch (g) {
                    case FeuPegase.BOULE -> {
                        FlammesPegase.flamme(out, m.scale(1.15F * Math.max(0.2F, force)), "boule", t, phase, 1.4F, 0, eclat);
                        for (int k = 0; k < 7; k++) {
                            float u = (t / 9 + k / 7F) % 1;
                            FlammesPegase.cube(out, m, Mth.sin(k * 2.4F) * 0.35F * (0.4F + u), Mth.cos(k * 2.4F) * 0.35F * (0.4F + u), -0.6F - u * 1.9F, 0.11F * (1 - u), t * 0.3F + k, 5 - (int) (u * 5), eclat);
                        }
                    }
                    case FeuPegase.PILIER -> {
                        float s = e.taille() == 1 ? 2.1F : 1.5F;
                        if (t > e.attente() && force > 0.02F) {
                            FlammesPegase.flamme(out, new Matrix4f(m).scale(s * (0.65F + 0.35F * force), s * force, s * (0.65F + 0.35F * force)), "pilier", t, phase, 1.2F, 0, eclat);
                            FlammesPegase.flamme(out, new Matrix4f(m).rotateY(2.1F).scale(s * 0.8F, s * force * 0.7F, s * 0.8F), "pilier", t + 9, phase, 1.2F, 0, eclat);
                            FlammesPegase.braises(out, new Matrix4f(m).scale(s * 1.4F), t * 1.6F, e.getId(), 12, 2.2F, eclat);
                        } else if (t <= e.attente()) FlammesPegase.braises(out, m, t * 1.4F, e.getId(), 7, 0.9F, eclat);
                    }
                    default -> {
                        FlammesPegase.flamme(out, m.rotateY(phase * 6.28F).scale(1.05F, 0.95F * force, 1.05F), "brasier", t, phase, 0.7F, 0, eclat);
                        FlammesPegase.braises(out, m, t, e.getId(), 3, 0.7F, eclat * force);
                    }
                }
            }
        }
        pose.popPose();
        super.render(e, entityYaw, partialTick, pose, buffers, light);
    }

    /** Sa pointe vers l'avant ; plantee, elle vibre puis s'en va en rapetissant. */
    private static void plume(FeuPegase e, float t, float force, PoseStack pose, MultiBufferSource buffers, int light) {
        Squelette.Os o = FlammesPegase.plume();
        TextureAtlasSprite[] im = FlammesPegase.sprites(o);
        Matrix4f tour = new Matrix4f().rotateZ(e.plantee() ? e.getId() * 0.7F : t * 0.9F), m = new Matrix4f(pose.last().pose()).mul(tour).scale(0.75F * force);
        Matrix3f normale = pose.last().normal();
        Vector3f v = new Vector3f();
        for (int passe = 0; passe < 2; passe++) {
            if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(FlammesPegase.MATIERE);
            VertexConsumer out = buffers.getBuffer(passe == 0 ? FlammesPegase.MATIERE : FlammesPegase.LUMIERE);
            for (int f = 0; f < o.images().length; f++) if (passe == 0 || (o.marques()[f] & 2) != 0)
                PegaseRenderer.facette(out, m, tour, normale, o, f, im[o.images()[f]], passe == 1 ? 0.4F : (o.marques()[f] & 2) != 0 ? 1 : PegaseRenderer.CLAIR, light, OverlayTexture.NO_OVERLAY, (o.marques()[f] & 2) != 0, v);
            if (!e.plantee()) for (int k = 0; k < 3; k++) {
                float u = (t / 7 + k / 3F) % 1;
                FlammesPegase.cube(out, new Matrix4f(pose.last().pose()), Mth.sin(k * 2.1F) * 0.1F, Mth.cos(k * 2.1F) * 0.1F, -0.5F - u * 1.2F, 0.07F * (1 - u), t * 0.3F, 5 - (int) (u * 4), passe == 0 ? 1 : 0.3F);
            }
        }
    }

    /** L'annonce d'une colonne : un disque vert qui se remplit, un anneau vif autour. */
    private static void cercle(float t, float attente, PoseStack pose, MultiBufferSource buffers) {
        VertexConsumer out = buffers.getBuffer(SibylleRenderer.RAI);
        Matrix4f m = pose.last().pose();
        float k = Squelette.doux(t / attente), fin = t > attente ? Math.max(0, 1 - (t - attente) / 10) : 1, r = 1.35F, bat = 0.8F + 0.2F * Mth.sin(t * 1.1F);
        Vector3f v = new Vector3f();
        for (int i = 0; i < 28; i++) {
            float a = i * Mth.TWO_PI / 28, b = (i + 1) * Mth.TWO_PI / 28;
            for (int e = 1; e >= -1; e -= 2) {
                bande(out, m, v, a, b, e, r - 0.02F, r + 0.16F, 0.08F, 0.08F, 0.95F * fin * bat);
                bande(out, m, v, a, b, e, r + 0.16F, r + 0.55F, 0.08F, 0.97F, 0.45F * fin * bat);
                bande(out, m, v, a, b, e, 0, r * k, 0.6F, 0.08F, 0.5F * fin);
            }
        }
    }

    private static void bande(VertexConsumer out, Matrix4f m, Vector3f v, float a, float b, int sens, float r0, float r1, float v0, float v1, float force) {
        for (int c = 0; c < 4; c++) {
            boolean loin = c == 1 || c == 2;   // les deux sens : on le voit d'en haut comme d'en bas
            float o = c < 2 == sens > 0 ? a : b, r = loin ? r1 : r0;
            m.transformPosition(v.set(Mth.cos(o) * r, 0.06F, Mth.sin(o) * r));
            SibylleRenderer.point(out, v.x, v.y, v.z, 0.5F, loin ? v1 : v0, 0.10F * force, 0.95F * force, 0.55F * force);
        }
    }
}
