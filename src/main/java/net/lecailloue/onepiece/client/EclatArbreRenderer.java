package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.EclatArbre;
import net.lecailloue.onepiece.VieilArbre;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Les racines du vieil arbre, qui jaillissent et retombent, et ses feuilles coupantes (tools/vege/ancetre.py : racine, volee). */
public class EclatArbreRenderer extends EntityRenderer<EclatArbre> {
    /** Les teintes de ses feuilles : rouge, carmin, or, orange. */
    private static final int[] TEINTES = {0xFFFFFFFF, 0xFFD8B8C0, 0xFFFFFFFF, 0xFFFFE08A, 0xFFE8C0A0};

    public EclatArbreRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(EclatArbre e) { return Sculpture.image("racine"); }

    /** Une lueur ronde et douce, faite de traits qui se croisent. */
    static void halo(VertexConsumer out, Vector3f p, float r, float force) {
        if (p.lengthSquared() < 0.01F) return;
        Vector3f d = new Vector3f(p).normalize(), u = new Vector3f(0, 1, 0).cross(d).normalize(), v = new Vector3f(d).cross(u);   // face a l'oeil
        for (int i = 0; i < 4; i++) {
            float a = i * Mth.PI / 4, x = Mth.cos(a) * r, y = Mth.sin(a) * r;
            Vector3f w = new Vector3f(u).mul(x).add(v.x * y, v.y * y, v.z * y);
            SibylleRenderer.trait(out, new Vector3f(p).sub(w), new Vector3f(p).add(w), r * 0.55F, force * 0.30F, 1, 0.62F, 0.16F);
        }
    }

    /** Une feuille de son manteau, la, tournee. */
    static void feuille(Matrix4f ici, MultiBufferSource buffers, float x, float y, float z, float a, float vrille, float taille, int i, int light) {
        float k = VieilArbre.ECHELLE * 0.9F * taille;
        Matrix4f m = new Matrix4f(ici).translate(x, y, z).rotateY(-a).rotateX(0.7F + vrille * 0.8F).rotateZ(vrille).scale(k, k, k);
        Matrix3f n = new Matrix3f().set(ici);
        Sculpture.dessine(Sculpture.lis("feuille_vol").os[0], m, new Matrix3f(n).rotateY(-a), n, buffers.getBuffer(Sculpture.matiere("feuille_vol")), LightTexture.pack(Math.max(LightTexture.block(light), 9), LightTexture.sky(light)), OverlayTexture.NO_OVERLAY, TEINTES[i % TEINTES.length], false, 1.2F, true);
    }

    @Override
    public void render(EclatArbre e, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float t = e.tickCount + partialTick - e.delai();
        if (e.genre() == EclatArbre.FEUILLE) {
            feuille(pose.last().pose(), buffers, 0, 0.25F, 0, t * 0.7F, t * 0.5F, 2.1F, e.getId(), light);
            return;
        }
        if (t < 0) return;
        float k = VieilArbre.ECHELLE * 1.05F * e.taille(), f = Math.min(1, t / EclatArbre.SORT), sortie = f < 1 ? f * f * (3 - 2 * f) : 1 + 0.08F * Mth.sin(Math.min(1, (t - EclatArbre.SORT) / 5) * Mth.PI), rentre = Mth.clamp((t - EclatArbre.RESTE) / EclatArbre.RENTRE, 0, 1), vie = sortie * (1 - rentre * rentre);
        pose.pushPose();
        pose.translate(0, -2.0F * e.taille() * (1 - vie), 0);
        pose.mulPose(Axis.YP.rotationDegrees(-e.getYRot() + (e.getId() % 5 - 2) * 9));
        pose.scale(k * (0.75F + 0.25F * vie), k * (0.8F + 0.2F * vie), k * (0.75F + 0.25F * vie));
        Matrix3f n = new Matrix3f(pose.last().normal());
        Sculpture.dessine(Sculpture.lis("racine").os[0], new Matrix4f(pose.last().pose()), new Matrix3f(n), n, buffers.getBuffer(Sculpture.matiere("racine")), LightTexture.pack(Math.max(LightTexture.block(light), 8), LightTexture.sky(light)), OverlayTexture.NO_OVERLAY, -1, !Glow.shadow(), 0.7F, true);
        pose.popPose();
        super.render(e, entityYaw, partialTick, pose, buffers, light);
    }
}
