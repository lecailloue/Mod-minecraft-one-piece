package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.RoiDechu;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le roi dechu (tools/vege/roi.py) : ses gestes sont deja calcules (Gestuelle). Endormi, on ne voit que son epee, plantee dans ses gravats ; puis l'armure se recompose, morceau par morceau, encore rouge.
 * Sa cape suit son pas et le vent ; sa lame laisse une trainee ; sa couronne s'embrase a la moitie de sa vie ; a la fin, tout se defait.
 */
public class RoiRenderer extends EntityRenderer<RoiDechu> {
    private static final int TORSE = 1, TETE = 2, YEUX = 3, COURONNE = 4, PAGNE = 5, PAGNE_B = 6, CAPE = 7, MAIN_D = 13, EPEE = 29;
    /** Ce qu'un tour de son pas lui fait parcourir, en blocs. */
    private static final float TOUR = 2.25F, TOUR2 = 3.0F;
    /** Quand chaque morceau revient, pendant son eveil. */
    private static final int[] VIENT = {16, 20, 38, 54, 48, 26, 28, 32, 34, 36, 38, 24, 27, 30, 31, 32, 31, 10, 6, 2, 25, 28, 31, 32, 33, 32, 12, 8, 4, -99};

    public RoiRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 1.3F;
    }

    @Override
    public ResourceLocation getTextureLocation(RoiDechu g) { return Sculpture.image("roi"); }

    /** Tourne un os de plus, en degres, apres sa pose (avant : dans le repere de son parent). */
    private static void tourne(float[] p, int os, float x, float y, float z, boolean avant) {
        int i = os * 4;
        Quaternionf q = new Quaternionf(p[i], p[i + 1], p[i + 2], p[i + 3]), r = new Quaternionf().rotationY(y * Mth.DEG_TO_RAD).rotateX(x * Mth.DEG_TO_RAD).rotateZ(z * Mth.DEG_TO_RAD);
        if (avant) q.premul(r);
        else q.mul(r);
        p[i] = q.x;
        p[i + 1] = q.y;
        p[i + 2] = q.z;
        p[i + 3] = q.w;
    }

    private static float[] pose(Gestuelle s, RoiDechu g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, mort = g.deathTime > 0 ? g.deathTime + partialTick : 0;
        if (mort == 0 && g.geste == RoiDechu.DORT) return s.pose("arrive", 0);
        float allure = Mth.lerp(partialTick, g.allureO, g.allure), pas = Mth.lerp(partialTick, g.marcheO, g.marche);
        float[] p;
        if (mort > 0) p = s.pose("mort", mort);
        else if (g.geste == RoiDechu.DEBOUT) {
            p = s.pose("garde", 0);
            if (allure > 0) p = Gestuelle.entre(p, s.boucle("marche", pas / TOUR), Gestuelle.doux(Math.min(1, allure)));
            if (allure > 1.25F) p = Gestuelle.entre(p, s.boucle("marche2", pas / TOUR2), Gestuelle.doux(Math.min(1, (allure - 1.25F) / 0.5F)));
        } else p = s.pose(RoiDechu.nom(g.geste), depuis);
        float o = Mth.sin(t * 0.07F), calme = mort > 0 ? 0 : g.geste == RoiDechu.DEBOUT ? 1 : 0.3F;
        if (calme > 0) {   // il respire
            tourne(p, TORSE, o * 1.1F * calme, 0, 0, false);
            tourne(p, TETE, -o * 0.8F * calme, 0, 0, false);
        }
        // l'etoffe : le vent, et le pas
        float vent = 1 + 0.5F * Math.min(1, allure);
        for (int i = 0; i < 4; i++) tourne(p, CAPE + i, (Mth.sin(t * 0.085F - i * 0.9F) * 1.5F + 0.8F) * vent, 0, Mth.sin(t * 0.06F - i * 0.7F) * 1.2F * vent, false);
        tourne(p, PAGNE, Mth.sin(t * 0.09F) * 1.2F - Math.min(1, allure) * 5, 0, 0, false);
        tourne(p, PAGNE_B, Mth.sin(t * 0.09F - 1) * 2 - Math.min(1, allure) * 4, 0, 0, false);
        if (g.quittee != null && mort == 0 && depuis < 6 && g.geste != RoiDechu.ARRIVE) p = Gestuelle.entre(g.quittee, p, Gestuelle.doux(depuis / 6));   // d'un geste a l'autre, il glisse
        g.affichee = p.clone();
        return p;
    }

    @Override
    public void render(RoiDechu g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Sculpture corps = Sculpture.lis("roi");
        Gestuelle s = Gestuelle.lis("roi_gestes");
        float t = g.tickCount + partialTick, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, depuis = t - g.debut, e = RoiDechu.ECHELLE;
        float[] p = pose(s, g, partialTick);
        if (mort == 0 && g.geste == RoiDechu.DEBOUT) tourne(p, TETE, Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -25, 34), -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -45, 45), 0, true);
        boolean ombre = Glow.shadow(), dort = mort == 0 && g.geste == RoiDechu.DORT, arrive = mort == 0 && g.geste == RoiDechu.ARRIVE;
        int dessus = mort > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), jour = LightTexture.pack(Math.max(LightTexture.block(light), 6), LightTexture.sky(light)), n = corps.os.length, c = n * 4;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        Matrix4f ici = new Matrix4f(pose.last().pose());
        pose.scale(e, e, e);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix3f normale = new Matrix3f(pose.last().normal());
        Matrix4f[] m = new Matrix4f[n];
        Matrix3f[] r = new Matrix3f[n];
        for (int i = 0; i < n; i++) {
            Sculpture.Os o = corps.os[i];
            Quaternionf q = new Quaternionf(p[i * 4], p[i * 4 + 1], p[i * 4 + 2], p[i * 4 + 3]);
            boolean racine = o.parent() < 0;
            m[i] = (racine ? new Matrix4f() : new Matrix4f(m[o.parent()])).translate(o.o()[0] + (racine ? p[c] : 0), o.o()[1] + (racine ? p[c + 1] : 0), o.o()[2] + (racine ? p[c + 2] : 0)).rotate(q);
            if (i == EPEE) m[i].translate(0, -p[c + 3], 0);
            r[i] = (racine ? new Matrix3f() : new Matrix3f(r[o.parent()])).rotate(q);
        }
        float feu = Mth.lerp(partialTick, g.ardeurO, g.ardeur);
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere("roi"));
        for (int i = 0; i < n; i++) {
            if (dort && i != EPEE) continue;
            float la = 1;   // ce morceau est-il la ? il arrive de loin, rouge ; a la fin, il s'en va, dore
            if (arrive) la = Mth.clamp((depuis - VIENT[i]) / 13, 0, 1);
            if (mort > RoiDechu.ECROULE && i != EPEE) la = 1 - Mth.clamp((mort - RoiDechu.ECROULE - (54 - VIENT[i]) * 0.14F) / 11, 0, 1);
            if (la <= 0 || i == YEUX && mort > 62) continue;
            Matrix4f w = new Matrix4f(base);
            int teinte = -1, clair = jour;
            if (la < 1) {
                float loin = (1 - la) * (1 - la), a = i * 2.4F + t * 0.05F;
                w.translate(Mth.cos(a) * loin * 42, (arrive ? -18 : 46) * loin + Mth.sin(i * 1.7F) * loin * 20, Mth.sin(a) * loin * 42);
                teinte = arrive ? FastColor.ARGB32.color(255, 255, (int) (70 + 185 * la), (int) (40 + 215 * la)) : FastColor.ARGB32.color(255, 255, (int) (200 + 55 * la), (int) (110 + 145 * la));
                clair = LightTexture.FULL_BRIGHT;
            }
            if (i == YEUX && feu > 0) teinte = FastColor.ARGB32.color(255, 255, (int) (255 - 90 * feu), (int) (255 - 150 * feu));
            Sculpture.dessine(corps.os[i], w.mul(m[i]), new Matrix3f(normale).mul(r[i]), normale, out, clair, dessus, teinte, !ombre, 0.7F, true);
        }
        if (dort || arrive && depuis < RoiDechu.ARRIVE_SOL - 6) {   // les gravats autour de la lame
            float tombe = arrive ? Mth.clamp((depuis - 110) / 20, 0, 1) * 12 : 0;
            Sculpture.dessine(Sculpture.lis("gravats_roi").os[0], new Matrix4f(base).translate(0, -tombe, 25), new Matrix3f(normale), normale, buffers.getBuffer(Sculpture.matiere("gravats_roi")), jour, OverlayTexture.NO_OVERLAY, -1, !ombre, 0.7F, true);
        }
        if (!ombre && mort == 0) lueurs(g, t, depuis, feu, ici, base, m, buffers);
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    /** La trainee de la lame, le feu de la couronne, la foudre dans sa main. */
    private static void lueurs(RoiDechu g, float t, float depuis, float feu, Matrix4f ici, Matrix4f base, Matrix4f[] m, MultiBufferSource buffers) {
        VertexConsumer rai = null;
        boolean coupe = g.geste == RoiDechu.FAUCHE || g.geste == RoiDechu.REVERS || g.geste == RoiDechu.FEND || g.geste == RoiDechu.RIPOSTE || g.geste == RoiDechu.ESTOC || g.geste == RoiDechu.ARRIVE;
        if (coupe) for (int k = 0; k < 12; k++) {
            Vec3 a = RoiDechu.repere(g.geste, "pointe", depuis - k * 0.45F), b = RoiDechu.repere(g.geste, "pointe", depuis - (k + 1) * 0.45F);
            if (a == null || depuis - (k + 1) * 0.45F < 0 || a.distanceToSqr(b) < 0.14) continue;
            Vec3 c = RoiDechu.repere(g.geste, "milieu", depuis - k * 0.45F), d = RoiDechu.repere(g.geste, "milieu", depuis - (k + 1) * 0.45F);
            if (rai == null) rai = buffers.getBuffer(SibylleRenderer.RAI);
            float f = (1 - k / 12F) * (0.55F + 0.45F * feu);
            for (int j = 0; j < 4; j++) {
                float u = j / 3F;
                SibylleRenderer.trait(rai, vers(ici, a.lerp(c, u * 0.8)), vers(ici, b.lerp(d, u * 0.8)), j == 0 ? 0.11F : 0.20F, f * (j == 0 ? 0.9F : 0.34F), 1, j == 0 ? 0.62F : 0.14F, j == 0 ? 0.30F : 0.10F);
            }
        }
        if (feu > 0.02F) {
            if (rai == null) rai = buffers.getBuffer(SibylleRenderer.RAI);
            for (int i = 0; i < 14; i++) {
                float a = i * Mth.TWO_PI / 14, h = (9 + 6 * Mth.sin(t * 0.45F + i * 2.1F) + (i % 3) * 3) * feu;
                Vector3f o = new Vector3f(Mth.cos(a) * 7.6F, 5.5F, Mth.sin(a) * 7);
                Vector3f bas = base.transformPosition(m[COURONNE].transformPosition(new Vector3f(o))), haut = base.transformPosition(m[COURONNE].transformPosition(new Vector3f(o.x * 0.8F + Mth.sin(t * 0.3F + i) * 1.4F, o.y + h, o.z * 0.8F)));
                SibylleRenderer.trait(rai, bas, haut, 0.13F, 0.55F * feu, 1, 0.34F, 0.08F);
                SibylleRenderer.trait(rai, bas, new Vector3f(bas).lerp(haut, 0.6F), 0.06F, 0.8F * feu, 1, 0.80F, 0.32F);
            }
        }
        if (g.geste == RoiDechu.FOUDRE && depuis > 12 && depuis < 62 || g.geste == RoiDechu.COLERE && depuis > RoiDechu.EMBRASE && depuis < 92) {
            if (rai == null) rai = buffers.getBuffer(SibylleRenderer.RAI);
            float f = g.geste == RoiDechu.FOUDRE ? Mth.clamp((depuis - 12) / 10, 0, 1) * Mth.clamp((62 - depuis) / 12, 0, 1) : Mth.clamp((92 - depuis) / 10, 0, 1);
            Vector3f main = base.transformPosition(m[MAIN_D].transformPosition(new Vector3f(-1, -9, 2)));
            for (int i = 0; i < 3; i++) {   // des rubans brises qui tournent autour de sa main
                Vector3f avant = null;
                for (int j = 0; j <= 9; j++) {
                    float a = t * 0.16F + i * 2.09F + j * 0.55F, rr = 0.35F + j * 0.13F;
                    Vector3f q = new Vector3f(main).add(Mth.cos(a) * rr, (j - 3) * 0.16F + EclatRoiRenderer.hasard(i * 9 + (int) (t / 3), j) * 0.14F, Mth.sin(a) * rr);
                    if (avant != null) {
                        SibylleRenderer.trait(rai, avant, q, 0.085F, 0.7F * f, 1, 0.16F, 0.10F);
                        SibylleRenderer.trait(rai, avant, q, 0.035F, f, 1, 0.80F, 0.36F);
                    }
                    avant = q;
                }
            }
        }
    }

    private static Vector3f vers(Matrix4f m, Vec3 p) { return m.transformPosition(new Vector3f((float) p.x, (float) p.y, (float) p.z)); }
}
