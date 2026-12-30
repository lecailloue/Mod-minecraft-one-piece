package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Sibylle;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * La Sibylle engloutie : vingt-deux os sculptes (tools/vege/sibylle.py). Elle flotte ; les etages de sa robe ondulent l'un apres l'autre et trainent derriere ce qu'elle fait ; manches et pendeloques
 * pendent droit. En colere, l'autre oeil s'ouvre, les fentes du monde s'emplissent de lumiere et l'aureole tourne. Son regard est un trait de lumiere.
 */
public class SibylleRenderer extends EntityRenderer<Sibylle> {
    private static final int LUEUR = 2, HALO = 8;
    private static final String[] ROBE = {"jupe_1", "jupe_2", "jupe_3", "traine"};
    /** L'oeil, depuis l'articulation de la tete, en blocs. */
    private static final Vector3f OEIL = new Vector3f(1.7F / 16, 6.5F / 16, 4.7F / 16);

    private static Squelette S;
    /** De la lumiere : doux sur les bords, elle s'ajoute a ce qui est derriere. En haut de l'image le trait est plein, en bas il s'est efface. */
    static final RenderType RAI = RenderType.eyes(OnePieceMod.id("textures/entity/rayon.png"));

    public SibylleRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(Sibylle s) { return TextureAtlas.LOCATION_BLOCKS; }

    private static float[] pose(Sibylle g, float partialTick) {
        float depuis = g.tickCount + partialTick - g.debut;
        if (g.deathTime > 0) return S.geste("mort", g.deathTime + partialTick);
        return switch (g.geste) {
            case Sibylle.EMERGE -> S.geste("emerge", depuis);
            case Sibylle.LARMES -> S.geste("orbes", depuis);
            case Sibylle.VAGUE -> S.geste("vague", depuis);
            case Sibylle.REGARD -> S.geste("regard", depuis);
            case Sibylle.GEYSERS -> S.geste("geysers", depuis);
            case Sibylle.PLONGE -> S.geste("plonge", depuis);
            case Sibylle.LASSE -> S.geste("lasse", depuis);
            default -> S.pose("flotte");
        };
    }

    /** Ce qui flotte : le souffle de l'eau, et le retard de l'etoffe sur le corps. */
    private static void ondule(float[] p, Sibylle g, float t, float partialTick) {
        float avance = Mth.lerp(partialTick, g.traineO, g.traine), cote = Mth.lerp(partialTick, g.deriveO, g.derive);
        p[p.length - 1] += Mth.sin(t * 0.055F) * 0.13F;
        S.ajoute(p, "corps", Mth.sin(t * 0.041F) * 1.6F + avance * 7, 0, Mth.sin(t * 0.033F) * 1.5F - cote * 6);
        for (int i = 0; i < ROBE.length; i++) {
            float k = 1 + i * 0.45F;
            S.ajoute(p, ROBE[i], Mth.sin(t * 0.07F - i * 0.95F) * 2.1F * k + avance * (3 + i * 2), Mth.sin(t * 0.047F - i * 0.8F) * 2.4F, Mth.sin(t * 0.058F - i * 0.9F + 1) * 1.7F * k + cote * (3 + i * 2));
        }
        S.ajoute(p, "aureole", Mth.sin(t * 0.05F + 2) * 1.5F, 0, g.colere() ? t * 1.1F : Mth.sin(t * 0.029F) * 3.5F);
        S.ajoute(p, "tete", Mth.sin(t * 0.045F + 1.4F) * 1.4F, 0, Mth.sin(t * 0.037F) * 1.6F);
        S.ajoute(p, "orbe", 0, t * (g.colere() ? 2.2F : 0.7F), 0);
    }

    @Override
    public void render(Sibylle g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (S == null) S = Squelette.lis("sibylle");
        float t = g.tickCount + partialTick, depuis = t - g.debut, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot);
        float[] p = pose(g, partialTick).clone();
        ondule(p, g, t, partialTick);
        if (g.deathTime == 0) S.ajoute(p, "tete", Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -30, 35), -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -45, 45), 0);
        float vie = g.deathTime > 0 ? 1 - Squelette.doux((g.deathTime + partialTick - 20) / 30) : 1;
        boolean colere = g.colere(), agit = g.geste == Sibylle.LARMES || g.geste == Sibylle.VAGUE || g.geste == Sibylle.EMERGE;
        float pouls = 0.80F + 0.20F * Mth.sin(t * (colere ? 0.5F : 0.14F)), monde = (colere ? 1 : agit ? 0.9F : 0.42F) * pouls;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        int rouge = g.deathTime > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), n = S.os.size(), tete = -1;
        // le jour qui tombe sur elle : ses couleurs ne se perdent jamais dans le noir
        int jour = LightTexture.pack(Math.max(LightTexture.block(light), 12), Math.max(LightTexture.sky(light), 8));
        var atlas = Minecraft.getInstance().getTextureAtlas(TextureAtlas.LOCATION_BLOCKS);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix4f[] m = new Matrix4f[n], tours = new Matrix4f[n];
        for (int i = 0; i < n; i++) {
            Squelette.Os o = S.os.get(i);
            // meme ordre que tools/vege/atelier.rot : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            if (S.pendent.contains(o.nom())) q = tours[o.parent()].getNormalizedRotation(new Quaternionf()).invert().rotateX((Mth.sin(t * 0.09F + i) * 4 + Mth.lerp(partialTick, g.traineO, g.traine) * 16) * Mth.DEG_TO_RAD).rotateZ((Mth.sin(t * 0.073F + i * 2) * 4 + Mth.lerp(partialTick, g.deriveO, g.derive) * 14) * Mth.DEG_TO_RAD);
            m[i] = new Matrix4f(o.parent() < 0 ? base : m[o.parent()]).translate(o.o()[0], o.o()[1] + (o.parent() < 0 ? p[p.length - 1] : 0), o.o()[2]).rotate(q);
            tours[i] = (o.parent() < 0 ? new Matrix4f() : new Matrix4f(tours[o.parent()])).rotate(q);
            if (o.nom().equals("tete")) tete = i;
        }
        Matrix3f normale = pose.last().normal();
        Vector3f v = new Vector3f();
        // d'abord la matiere, puis la lumiere des yeux et du monde, par-dessus
        for (int passe = 0; passe < (vie > 0.05F ? 2 : 1); passe++) {
            // la matiere doit etre a l'ecran avant que la lumiere s'y ajoute (ce tampon-la, le jeu ne le vide sinon qu'a la fin)
            if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS));
            VertexConsumer out = buffers.getBuffer(passe == 0 ? RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS) : RenderType.eyes(TextureAtlas.LOCATION_BLOCKS));
            for (int i = 0; i < n; i++) {
                Squelette.Os o = S.os.get(i);
                boolean oeil = o.nom().startsWith("oeil");
                if (oeil && vie < 0.05F || o.nom().equals("oeil_2") && !colere) continue;
                TextureAtlasSprite[] im = new TextureAtlasSprite[o.noms().length];
                for (int k = 0; k < im.length; k++) im[k] = atlas.apply(o.noms()[k]);
                for (int f = 0; f < o.images().length; f++) {
                    boolean lueur = (o.marques()[f] & LUEUR) != 0, halo = (o.marques()[f] & HALO) != 0;
                    if (passe == 1 ? !lueur : halo) continue;
                    TextureAtlasSprite s = im[o.images()[f]];
                    float eclat = passe == 1 ? vie * (halo ? monde : pouls * 0.6F) : 1;
                    int lu = lueur ? LightTexture.FULL_BRIGHT : jour;
                    for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
                        float[] a = o.sommets();
                        m[i].transformPosition(v.set(a[k], a[k + 1], a[k + 2]));
                        float x = v.x, y = v.y, z = v.z;
                        if (lueur) v.set(0, 1, 0);
                        else tours[i].transformDirection(v.set(a[k + 8], a[k + 9], a[k + 10]));
                        normale.transform(v);
                        out.addVertex(x, y, z).setColor(Math.min(1, a[k + 5] * eclat), Math.min(1, a[k + 6] * eclat), Math.min(1, a[k + 7] * eclat), 1).setUv(s.getU(a[k + 3]), s.getV(a[k + 4])).setOverlay(rouge).setLight(lu).setNormal(v.x, v.y, v.z);
                    }
                }
            }
        }
        Vector3f oeil = m[tete].transformPosition(new Vector3f(OEIL));
        pose.popPose();
        if (g.geste == Sibylle.REGARD && g.deathTime == 0 && depuis > 5 && depuis < Sibylle.RAYON_A) {
            Vec3 b = g.boutO.lerp(g.bout, partialTick).subtract(g.getPosition(partialTick));
            Vector3f fin = pose.last().pose().transformPosition(new Vector3f((float) b.x, (float) b.y, (float) b.z));
            boolean plein = depuis >= Sibylle.RAYON_DE;
            float large = plein ? 0.16F + 0.035F * Mth.sin(t * 1.9F) : 0.03F, force = plein ? 1 : 0.45F * Squelette.doux((depuis - 5) / 8);
            VertexConsumer out = buffers.getBuffer(RAI);
            trait(out, oeil, fin, large, force, 0.92F, 1, 0.97F);
            trait(out, oeil, fin, large * 2.8F, 0.55F * force, 0.25F, 0.95F, 0.86F);
            trait(out, oeil, fin, large * 6.5F, 0.30F * force, 0.12F, 0.70F, 0.72F);
        }
        // la vague : un mur d'eau et de lumiere qui court autour d'elle, plein en bas, efface en haut
        if (g.geste == Sibylle.VAGUE && g.deathTime == 0) for (int w = 0; w < (colere ? 2 : 1); w++) {
            float f = depuis - 24 - w * 12;
            if (f < 0 || f > 28) continue;
            float r = 1.5F + f * 0.56F, a = 1 - f / 34, bas = (float) (g.eau() + 0.88 - Mth.lerp(partialTick, g.yo, g.getY())), h = 1.25F * Mth.sin(Math.min(1, (f + 3) / 8) * Mth.HALF_PI);
            VertexConsumer out = buffers.getBuffer(RAI);
            Matrix4f lieu = pose.last().pose();
            // deux etages : le corps de la vague, transparent, puis sa crete, claire, qui se perd vers le haut
            for (int etage = 0; etage < 2; etage++) for (int k = 0; k < 48; k++) for (int e = 1; e >= -1; e -= 2) for (int c = 0; c < 4; c++) {
                boolean loin = (c == 1 || c == 2) == (e > 0), haut = c > 1;
                float o = (k + (loin ? 1 : 0)) * Mth.TWO_PI / 48, crete = h * (0.80F + 0.13F * Mth.sin(o * 9 + t * 0.5F) + 0.07F * Mth.sin(o * 21 - t * 0.7F)), y = bas + (etage == 0 ? haut ? crete : 0 : haut ? crete + 0.45F : crete), q = r + (y - bas) * 0.25F;
                Vector3f x = lieu.transformPosition(new Vector3f(Mth.cos(o) * q, y, Mth.sin(o) * q));
                float b = etage == 0 ? haut ? 0.62F * a : 0.30F * a : 0.95F * a;
                point(out, x.x, x.y, x.z, 0.5F, etage == 1 && haut ? 0.97F : 0.08F, (etage == 0 ? 0.10F : 0.62F) * b, (etage == 0 ? 0.55F : 0.95F) * b, (etage == 0 ? 0.70F : 1) * b);
            }
        }
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    /** Un trait de lumiere : trois lames croisees autour de son axe, vues des deux cotes. */
    static void trait(VertexConsumer out, Vector3f a, Vector3f b, float r, float alpha, float rouge, float vert, float bleu) {
        Vector3f d = new Vector3f(b).sub(a);
        if (d.lengthSquared() < 1e-4F) return;
        d.normalize();
        Vector3f u = Math.abs(d.y) < 0.9F ? new Vector3f(0, 1, 0).cross(d).normalize() : new Vector3f(1, 0, 0).cross(d).normalize(), w = new Vector3f(d).cross(u);
        for (int i = 0; i < 3; i++) {
            float c = Mth.cos(i * Mth.PI / 3) * r, s = Mth.sin(i * Mth.PI / 3) * r, x = u.x * c + w.x * s, y = u.y * c + w.y * s, z = u.z * c + w.z * s;
            for (int k = 0; k < 2; k++) {
                float e = k == 0 ? 1 : -1;
                point(out, a.x - x * e, a.y - y * e, a.z - z * e, 0, 0.05F, rouge * alpha, vert * alpha, bleu * alpha);
                point(out, a.x + x * e, a.y + y * e, a.z + z * e, 1, 0.05F, rouge * alpha, vert * alpha, bleu * alpha);
                point(out, b.x + x * e, b.y + y * e, b.z + z * e, 1, 0.05F, rouge * alpha, vert * alpha, bleu * alpha);
                point(out, b.x - x * e, b.y - y * e, b.z - z * e, 0, 0.05F, rouge * alpha, vert * alpha, bleu * alpha);
            }
        }
    }

    static void point(VertexConsumer out, float x, float y, float z, float u, float v, float rouge, float vert, float bleu) {
        out.addVertex(x, y, z).setColor(rouge, vert, bleu, 1).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT).setNormal(0, 1, 0);
    }
}
