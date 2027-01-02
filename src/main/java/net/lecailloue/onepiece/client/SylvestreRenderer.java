package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.Sylvestre;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/** Le rejeton, la souche et la biche d'ecorce (tools/vege/ancetre.py) : leurs os, et leurs gestes, faits ici a la main. */
public class SylvestreRenderer extends EntityRenderer<Sylvestre> {
    private static final String[] NOMS = {"rejeton", "souche", "biche_ecorce"}, METIERS = {"", "glaneur", "colporteur", "vieille_souche", "biche_marchande", "farceur", "farceur"};
    /** Ce qu'un tour de leur pas leur fait parcourir, en blocs. */
    private static final float[] TOUR = {0.95F, 1.6F, 2.1F}, OMBRE = {0.35F, 0.95F, 0.6F};

    public SylvestreRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public ResourceLocation getTextureLocation(Sylvestre g) { return Sculpture.image(nom(g)); }

    private static String nom(Sylvestre g) { return g.metier() > 0 && g.metier() < METIERS.length ? METIERS[g.metier()] : NOMS[g.genre()]; }

    private static float doux(float f) { f = Mth.clamp(f, 0, 1); return f * f * (3 - 2 * f); }

    /** Monte de a a b, tient, et redescend de c a d. */
    private static float tient(float t, float a, float b, float c, float d) { return doux((t - a) / (b - a)) * (1 - doux((t - c) / (d - c))); }

    /** Les angles de chaque os, en degres (x, y, z), puis le decalage du corps (en unites). */
    private static float[][] pose(Sylvestre g, int n, float t, float depuis, float partialTick, float mort) {
        float[][] p = new float[n + 1][3];
        int genre = g.genre();
        float allure = Mth.lerp(partialTick, g.allureO, g.allure), a = Mth.lerp(partialTick, g.marcheO, g.marche) / TOUR[genre] * Mth.TWO_PI, s = Mth.sin(a), c = Mth.cos(a), o = Mth.sin(t * 0.1F + g.getId());
        int coupA = Sylvestre.COUP_A[genre], coupB = Sylvestre.COUP_B[genre], bondA = Sylvestre.BOND_A[genre], bondB = Sylvestre.BOND_B[genre];
        float arme = g.geste == Sylvestre.COUP ? tient(depuis, 0, coupA - 2, coupA - 1, coupA + 1) : 0, frappe = g.geste == Sylvestre.COUP ? tient(depuis, coupA - 2, coupA, coupA + 3, coupB) : 0;
        float plie = g.geste == Sylvestre.BOND ? tient(depuis, 0, bondA - 1, bondA, bondA + 2) : 0, vole = g.geste == Sylvestre.BOND ? tient(depuis, bondA - 1, bondA + 2, bondB - 10, bondB) : 0;
        if (genre == Sylvestre.REJETON) {   // corps 0, houppe 1, bras_d 2, main_d 3, cuisse_d 4, pied_d 5, bras_g 6, main_g 7, cuisse_g 8, pied_g 9
            p[0] = new float[] {3 + 6 * allure + 14 * plie - 16 * vole + 12 * frappe - 8 * arme, 0, 7 * s * allure + o * 1.5F};
            p[1] = new float[] {-4 * c * allure - 12 * vole, 0, 5 * Mth.sin(t * 0.14F)};
            p[2] = new float[] {-28 * s * allure + 20 * plie - 120 * vole - 110 * arme - 40 * frappe, 0, -6 - 14 * vole + o * 3};
            p[6] = new float[] {28 * s * allure + 20 * plie - 120 * vole - 20 * arme - 30 * frappe, 0, 6 + 14 * vole - o * 3};
            p[3][0] = p[7][0] = -12 - 20 * arme + 25 * frappe;
            p[4][0] = 34 * s * allure - 30 * plie + 40 * vole;
            p[8][0] = -34 * s * allure - 30 * plie + 24 * vole;
            p[5][0] = Math.max(0, c) * 24 * allure + 30 * plie;
            p[9][0] = Math.max(0, -c) * 24 * allure + 30 * plie;
            p[n][1] = Math.abs(c) * 1.4F * allure - 2.2F * plie;
            if (g.geste == Sylvestre.SALUE) {   // il agite la main
                float f = tient(depuis, 0, 6, 24, 30);
                p[2] = new float[] {-10 * f, 0, -150 * f - 6};
                p[3][2] = Mth.sin(depuis * 0.8F) * 34 * f;
                p[0][2] = 8 * f;
                p[n][1] += Math.abs(Mth.sin(depuis * 0.42F)) * 2.4F * f;
            }
        } else if (genre == Sylvestre.SOUCHE) {   // corps 0, face 1, bras_d 2, poing_d 3, jambe_d 4, bras_g 5, poing_g 6, jambe_g 7
            float leve = plie, abat = vole;
            p[0] = new float[] {4 + 3 * o * 0.4F - 16 * leve + 26 * abat - 6 * arme + 16 * frappe, 34 * arme - 40 * frappe, 5 * s * allure};
            p[1][0] = -6 * abat;
            p[2] = new float[] {-24 * s * allure - 150 * leve - 62 * abat + 30 * arme - 84 * frappe, 0, -8 * leve};
            p[5] = new float[] {24 * s * allure - 150 * leve - 62 * abat - 12 * frappe, 0, 8 * leve};
            p[3][0] = -16 * leve - 20 * frappe;
            p[6][0] = -16 * leve;
            p[4][0] = 30 * s * allure - 20 * abat;
            p[7][0] = -30 * s * allure - 20 * abat;
            p[n][1] = Math.abs(c) * 1.2F * allure + 1.5F * leve - 3 * abat;
        } else {   // corps 0, cou 1, tete 2, queue 3, puis haut et bas : avant droit 4, avant gauche 6, arriere droit 8, arriere gauche 10
            boolean court = g.geste == Sylvestre.BOND && depuis > bondA;
            float gal = court ? depuis * 0.62F : 0;
            p[0][0] = court ? 7 * Mth.sin(gal) * vole : -3 * arme + 5 * frappe - 4 * plie;
            p[1][0] = 30 * plie + 34 * vole - 16 * arme + 40 * frappe + 3 * c * allure + o * 1.6F;
            p[2][0] = 24 * plie + 22 * vole + 22 * frappe - o * 1.2F;
            p[3] = new float[] {-20 * vole, 0, 12 * Mth.sin(t * 0.18F)};
            for (int i = 0; i < 4; i++) {
                float w = a + (i == 0 || i == 3 ? 0 : Mth.PI), l = Mth.sin(w) * 26 * allure, k = Math.max(0, Mth.cos(w)) * 34 * allure;
                if (court) {
                    w = gal + (i < 2 ? 0 : 2.2F) + (i % 2) * 0.5F;
                    l = Mth.sin(w) * 46;
                    k = Math.max(0, Mth.cos(w)) * 60;
                }
                if (plie > 0 && i == 0) l += -40 * plie * Math.max(0, Mth.sin(depuis * 0.8F));   // elle gratte la terre
                p[4 + i * 2][0] = l;
                p[5 + i * 2][0] = i < 2 ? k : -k * 0.5F + k * 0.9F;
            }
            p[n][1] = Math.abs(c) * 0.8F * allure + (court ? 3 * Math.max(0, Mth.cos(gal)) : 0);
            if (g.geste == Sylvestre.SALUE) {   // elle s'incline
                float f = tient(depuis, 0, 9, 20, 30);
                p[1][0] += 34 * f;
                p[2][0] += 20 * f;
                p[4][0] -= 24 * f;
                p[5][0] += 50 * f;
                p[0][0] += 7 * f;
            }
        }
        if (mort > 0) {
            p[0][0] += 30 * doux(mort / 14);
            p[0][2] += 46 * doux(mort / 16);
        }
        return p;
    }

    @Override
    public void render(Sylvestre g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (g.geste == Sylvestre.CACHE) return;
        int genre = g.genre();
        String nom = nom(g);
        Sculpture corps = Sculpture.lis(nom);
        int n = corps.os.length, jour = LightTexture.pack(Math.max(LightTexture.block(light), 6), LightTexture.sky(light)), dessus = LivingEntityRenderer.getOverlayCoords(g, 0);
        float t = g.tickCount + partialTick, depuis = t - g.debut, mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, e = Sylvestre.ECHELLE[genre] * g.getScale(), haut = g.getBbHeight() * 1.2F;
        float[][] p = pose(g, n, t, depuis, partialTick, mort);
        float sous = 0, tourne = 0;
        if (g.geste == Sylvestre.SORT) {   // il pousse, en vrille
            float f = doux(depuis / 20);
            sous = (1 - f) * haut;
            tourne = (1 - f) * 200;
            if (genre == Sylvestre.REJETON) for (int i : new int[] {2, 6}) p[i][0] -= 160 * tient(depuis, 6, 12, 18, 26);
        } else if (g.geste == Sylvestre.RETOUR) {
            float f = doux(depuis / Sylvestre.T_RETOUR);
            sous = f * haut;
            tourne = f * 260;
        }
        shadowRadius = sous > 0 ? 0 : OMBRE[genre];
        pose.pushPose();
        pose.translate(0, -sous, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot) + tourne));
        pose.scale(e, e, e);
        float regard = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot)), -50, 50);
        if (genre == Sylvestre.BICHE) p[1][1] -= regard * 0.7F;
        else p[0][1] -= regard * 0.35F;
        Matrix4f base = pose.last().pose();
        Matrix3f normale = new Matrix3f(pose.last().normal());
        Matrix4f[] m = new Matrix4f[n];
        Matrix3f[] r = new Matrix3f[n];
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere(nom));
        for (int i = 0; i < n; i++) {
            Sculpture.Os o = corps.os[i];
            boolean racine = o.parent() < 0;
            Quaternionf q = new Quaternionf().rotationY(p[i][1] * Mth.DEG_TO_RAD).rotateX(p[i][0] * Mth.DEG_TO_RAD).rotateZ(p[i][2] * Mth.DEG_TO_RAD);
            m[i] = (racine ? new Matrix4f(base) : new Matrix4f(m[o.parent()])).translate(o.o()[0] + (racine ? p[n][0] : 0), o.o()[1] + (racine ? p[n][1] : 0), o.o()[2] + (racine ? p[n][2] : 0)).rotate(q);
            r[i] = (racine ? new Matrix3f(normale) : new Matrix3f(r[o.parent()])).rotate(q);
            Sculpture.dessine(o, m[i], r[i], normale, out, jour, dessus, -1, !Glow.shadow(), 0.7F, true);
        }
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }
}
