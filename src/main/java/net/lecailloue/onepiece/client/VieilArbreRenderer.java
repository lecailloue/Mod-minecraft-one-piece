package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.VieilArbre;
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
 * Le vieil arbre (tools/vege/ancetre.py) : ses gestes sont deja calcules (Gestuelle). Il pousse d'une graine, grandit, se deplie ; son manteau de feuilles suit son pas, ses lanternes se balancent ;
 * sa rune respire, et flamboie quand il se fache ; sa tempete tourne autour de lui ; a la fin, il se defait en feuilles.
 */
public class VieilArbreRenderer extends EntityRenderer<VieilArbre> {
    private static final int TORSE = 1, TETE = 2, YEUX = 3, BARBE = 4, RUNE = 5, CAPE_A = 6, CAPE_B = 7, LANTERNE_D = 10, LANTERNE_G = 11, BATON = 30, LANTERNE_B = 31;
    /** Ce qu'un tour de son pas lui fait parcourir, en blocs. */
    private static final float TOUR = 3.0F, TOUR2 = 3.8F;

    public VieilArbreRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 2;
    }

    @Override
    public ResourceLocation getTextureLocation(VieilArbre g) { return Sculpture.image("ancetre"); }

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

    private static float[] pose(Gestuelle s, VieilArbre g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, mort = g.deathTime > 0 ? g.deathTime + partialTick : 0;
        float allure = Mth.lerp(partialTick, g.allureO, g.allure), pas = Mth.lerp(partialTick, g.marcheO, g.marche);
        float[] p;
        if (mort > 0) p = s.pose("mort", mort);
        else if (g.geste == VieilArbre.DEBOUT) {
            p = s.pose("garde", 0);
            if (allure > 0) p = Gestuelle.entre(p, s.boucle(g.furie ? "marche2" : "marche", pas / (g.furie ? TOUR2 : TOUR)), Gestuelle.doux(Math.min(1, allure)));
        } else p = s.pose(VieilArbre.nom(g.geste), depuis);
        float o = Mth.sin(t * 0.06F), calme = mort > 0 ? 0 : g.geste == VieilArbre.DEBOUT ? 1 : 0.3F, vent = 1 + 0.6F * Math.min(1, allure);
        if (g.geste == VieilArbre.TEMPETE && depuis > VieilArbre.VENT_A && depuis < VieilArbre.VENT_B) vent = 3.4F;
        if (calme > 0) {   // il respire
            tourne(p, TORSE, o * 1.2F * calme, 0, 0, false);
            tourne(p, TETE, -o * 0.9F * calme, 0, 0, false);
        }
        tourne(p, CAPE_A, (Mth.sin(t * 0.075F) * 1.4F + 0.6F) * vent, 0, Mth.sin(t * 0.055F) * 1.0F * vent, false);
        tourne(p, CAPE_B, (Mth.sin(t * 0.075F - 1) * 2.0F + 0.8F) * vent, 0, Mth.sin(t * 0.055F - 0.8F) * 1.6F * vent, false);
        tourne(p, BARBE, Mth.sin(t * 0.08F) * 1.8F, 0, Mth.sin(t * 0.065F) * 1.4F, false);
        for (int i : new int[] {LANTERNE_D, LANTERNE_G, LANTERNE_B}) tourne(p, i, Mth.sin(t * 0.09F + i) * 4 * vent, 0, Mth.sin(t * 0.075F + i * 2) * 5 * vent, false);
        if (g.quittee != null && mort == 0 && depuis < 6 && g.geste != VieilArbre.ARRIVE) p = Gestuelle.entre(g.quittee, p, Gestuelle.doux(depuis / 6));   // d'un geste a l'autre, il glisse
        g.affichee = p.clone();
        return p;
    }

    @Override
    public void render(VieilArbre g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Sculpture corps = Sculpture.lis("ancetre");
        Gestuelle s = Gestuelle.lis("ancetre_gestes");
        float t = g.tickCount + partialTick, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, depuis = t - g.debut, e = VieilArbre.ECHELLE;
        float[] p = pose(s, g, partialTick);
        if (mort == 0 && g.geste == VieilArbre.DEBOUT) tourne(p, TETE, Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -20, 30), -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -40, 40), 0, true);
        boolean ombre = Glow.shadow();
        int dessus = mort > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), jour = LightTexture.pack(Math.max(LightTexture.block(light), 7), LightTexture.sky(light)), n = corps.os.length, c = n * 4;
        float pousse = 1, enfonce = 0, tourneY = 0;
        if (mort == 0 && g.geste == VieilArbre.ARRIVE) {   // une pousse, puis un arbre
            float f = Mth.clamp((depuis - 3) / (VieilArbre.POUSSE - 3), 0, 1);
            pousse = 0.06F + 0.94F * f * f * (3 - 2 * f) + 0.04F * Mth.sin(f * 15) * (1 - f);
            tourneY = (1 - f) * (1 - f) * 260;
        }
        if (mort > VieilArbre.EFFEUILLE) {
            float f = Mth.clamp((mort - VieilArbre.EFFEUILLE) / (VieilArbre.T_MORT - VieilArbre.EFFEUILLE), 0, 1);
            pousse = 1 - 0.55F * f * f;
            enfonce = 3.6F * f * f;
        }
        pose.pushPose();
        pose.translate(0, -enfonce, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-yaw + tourneY));
        Matrix4f ici = new Matrix4f(pose.last().pose());
        pose.scale(e * pousse, e * pousse, e * pousse);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix3f normale = new Matrix3f(pose.last().normal());
        Matrix4f[] m = new Matrix4f[n];
        Matrix3f[] r = new Matrix3f[n];
        for (int i = 0; i < n; i++) {
            Sculpture.Os o = corps.os[i];
            Quaternionf q = new Quaternionf(p[i * 4], p[i * 4 + 1], p[i * 4 + 2], p[i * 4 + 3]);
            boolean racine = o.parent() < 0;
            m[i] = (racine ? new Matrix4f() : new Matrix4f(m[o.parent()])).translate(o.o()[0] + (racine ? p[c] : 0), o.o()[1] + (racine ? p[c + 1] : 0), o.o()[2] + (racine ? p[c + 2] : 0)).rotate(q);
            if (i == BATON) m[i].translate(0, -p[c + 3], 0);
            r[i] = (racine ? new Matrix3f() : new Matrix3f(r[o.parent()])).rotate(q);
        }
        float feu = Mth.lerp(partialTick, g.ardeurO, g.ardeur), bat = feu * (0.86F + 0.14F * Mth.sin(t * 0.22F));
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere("ancetre"));
        for (int i = 0; i < n; i++) {
            int teinte = -1;
            if (i == RUNE) {   // elle couve, puis elle brule
                float f = Mth.clamp(0.42F + bat * 0.75F, 0, 1);
                teinte = FastColor.ARGB32.color(255, (int) (255 * f), (int) (255 * f), (int) (255 * f * 0.96F));
            }
            if (i == YEUX && mort > 66) continue;
            Sculpture.dessine(corps.os[i], new Matrix4f(base).mul(m[i]), new Matrix3f(normale).mul(r[i]), normale, out, jour, dessus, teinte, !ombre, 0.7F, true);
        }
        if (!ombre) {
            if (mort == 0) lueurs(g, t, depuis, bat, ici, base, m, buffers);
            if (mort == 0 && g.geste == VieilArbre.TEMPETE) tempete(depuis, t, yaw, pose, ici, buffers, jour);
            if (mort > 62) envol(mort, ici, buffers, jour);
        }
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    private static Vector3f la(Matrix4f base, Matrix4f m, float x, float y, float z) { return base.transformPosition(m.transformPosition(new Vector3f(x, y, z))); }

    /** L'or de sa rune et de ses lanternes, la trainee de son baton. */
    private static void lueurs(VieilArbre g, float t, float depuis, float feu, Matrix4f ici, Matrix4f base, Matrix4f[] m, MultiBufferSource buffers) {
        VertexConsumer rai = buffers.getBuffer(SibylleRenderer.RAI);
        float appel = g.geste == VieilArbre.APPEL ? Mth.clamp((depuis - 18) / 14, 0, 1) * Mth.clamp((74 - depuis) / 8, 0, 1) : 0;
        EclatArbreRenderer.halo(rai, la(base, m[LANTERNE_D], 0, -12, 0), 0.34F + 0.06F * Mth.sin(t * 0.3F), 0.30F + 0.25F * feu);
        EclatArbreRenderer.halo(rai, la(base, m[LANTERNE_G], 0, -12, 0), 0.34F + 0.06F * Mth.sin(t * 0.3F + 2), 0.30F + 0.25F * feu);
        EclatArbreRenderer.halo(rai, la(base, m[LANTERNE_B], 0, -12, 0), 0.42F + 0.05F * Mth.sin(t * 0.26F + 1) + 1.3F * appel, 0.36F + 0.3F * feu + 0.34F * appel);
        if (feu > 0.3F) EclatArbreRenderer.halo(rai, la(base, m[RUNE], 0, 1, 3.4F), 0.95F * feu + 0.1F * Mth.sin(t * 0.2F), 0.42F * (feu - 0.2F));
        if (appel > 0.05F) {   // des rayons autour de la lanterne
            Vector3f o = la(base, m[LANTERNE_B], 0, -12, 0);
            for (int i = 0; i < 9; i++) {
                float a = i * 0.698F + t * 0.03F, l = (1.5F + 0.7F * Mth.sin(t * 0.25F + i * 1.9F)) * appel;
                SibylleRenderer.trait(rai, o, new Vector3f(o).add(Mth.cos(a) * l, Mth.sin(a) * l, Mth.sin(a * 2 + i) * 0.4F), 0.05F, 0.55F * appel, 1, 0.80F, 0.36F);
            }
        }
        if (g.geste != VieilArbre.BALAI) return;
        for (int k = 0; k < 16; k++) {   // l'arc d'or de la reference, que laisse le baton
            float a0 = depuis - k * 0.5F, a1 = depuis - (k + 1) * 0.5F;
            Vec3 a = VieilArbre.repere(g.geste, "crosse", a0), b = VieilArbre.repere(g.geste, "crosse", a1);
            if (a == null || a1 < 20 || a.distanceToSqr(b) < 0.10) continue;
            Vec3 c = VieilArbre.repere(g.geste, "hampe", a0), d = VieilArbre.repere(g.geste, "hampe", a1);
            float f = 1 - k / 16F;
            for (int j = 0; j < 5; j++) {
                float u = j / 4F * 0.55F;
                SibylleRenderer.trait(rai, vers(ici, a.lerp(c, u)), vers(ici, b.lerp(d, u)), j == 0 ? 0.15F : 0.26F, f * (j == 0 ? 0.95F : 0.34F * (1 - j * 0.15F)), 1, j == 0 ? 0.84F : 0.58F, j == 0 ? 0.42F : 0.10F);
            }
        }
    }

    /** Ses feuilles tournent autour de lui, sur plusieurs etages, de plus en plus large. */
    private static void tempete(float depuis, float t, float yaw, PoseStack pose, Matrix4f ici, MultiBufferSource buffers, int light) {
        float la = Mth.clamp((depuis - 8) / 20, 0, 1) * Mth.clamp((112 - depuis) / 14, 0, 1), r = (float) VieilArbre.vent(depuis);
        if (la <= 0) return;
        for (int i = 0; i < 130; i++) {
            float h = (i * 0.618F) % 1, a = i * 2.399F + t * (0.20F + 0.10F * ((i * 7) % 5) / 5F), rr = (r - 1.2F) * (0.62F + 0.5F * ((i * 0.381F) % 1)) * (0.72F + 0.5F * h) + 0.6F, y = 0.3F + h * 7.6F + 0.3F * Mth.sin(t * 0.11F + i);
            EclatArbreRenderer.feuille(ici, buffers, Mth.cos(a) * rr, y, Mth.sin(a) * rr, a, t * 0.3F + i, la * (1.0F + 0.5F * ((i * 0.27F) % 1)), i, light);
        }
        VertexConsumer rai = buffers.getBuffer(SibylleRenderer.RAI);
        for (int i = 0; i < 5; i++) for (int k = 0; k < 14; k++) {   // le vent, des filets d'or
            float a = i * 1.256F + t * 0.27F - k * 0.13F, b = a - 0.13F, rr = (r - 0.6F) * (0.8F + 0.08F * i), y = 0.7F + i * 1.35F + 0.05F * k;
            SibylleRenderer.trait(rai, ici.transformPosition(new Vector3f(Mth.cos(a) * rr, y, Mth.sin(a) * rr)), ici.transformPosition(new Vector3f(Mth.cos(b) * rr, y + 0.05F, Mth.sin(b) * rr)), 0.07F, 0.36F * la * (1 - k / 14F), 1, 0.66F, 0.22F);
        }
    }

    /** Il se defait : tout ce qui lui reste de feuilles monte en tournant. */
    private static void envol(float mort, Matrix4f ici, MultiBufferSource buffers, int light) {
        for (int i = 0; i < 110; i++) {
            float ne = 62 + i * 0.36F, f = (mort - ne) / 34;
            if (f <= 0 || f >= 1) continue;
            float a = i * 2.399F + f * 3.4F, r = 0.9F + 1.9F * ((i * 0.381F) % 1) + f * 1.6F, y = 0.8F + 3.6F * ((i * 0.618F) % 1) + f * f * 5;
            EclatArbreRenderer.feuille(ici, buffers, Mth.cos(a) * r, y, Mth.sin(a) * r, a, mort * 0.25F + i, 1.4F * Mth.clamp((1 - f) * 3, 0, 1), i, light);
        }
    }

    private static Vector3f vers(Matrix4f m, Vec3 p) { return m.transformPosition(new Vector3f((float) p.x, (float) p.y, (float) p.z)); }
}
