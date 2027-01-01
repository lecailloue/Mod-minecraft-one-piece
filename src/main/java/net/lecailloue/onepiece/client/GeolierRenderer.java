package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.Geolier;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le geolier (tools/vege/geolier.py) : son corps, ses poses ; son boulet, la ou il est vraiment (Geolier.la) ; et la chaine, maillon par maillon, du gantelet au boulet. Quand la chaine se tend, ses bras suivent le boulet.
 * Sa cape, son tablier et ses clefs pendent et retardent.
 */
public class GeolierRenderer extends EntityRenderer<Geolier> {
    private static final float PAS = 6.2F, REPOS = 34;
    private static Squelette S;
    private final Vector3f depart = new Vector3f();

    public GeolierRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 1.5F;
    }

    @Override
    public ResourceLocation getTextureLocation(Geolier g) { return Sculpture.image("geolier"); }

    private static Squelette os() {
        if (S == null) S = Squelette.lis("geolier");
        return S;
    }

    // ------------------------------------------------------------------ ses mouvements

    /** Il marche lourdement : les epaules roulent, chaque pas pese, le bras du boulet reste en arriere. */
    private static void marche(Squelette s, float[] p, float chemin, float a) {
        if (a <= 0) return;
        float w = chemin / 3.1F * Mth.TWO_PI, k = Math.min(1, a), bal = Mth.sin(w);
        String[] cote = {"_d", "_g"};
        for (int i = 0; i < 2; i++) {
            float v = w + i * Mth.PI, sin = Mth.sin(v), leve = Math.max(0, Mth.cos(v)), sg = i == 0 ? 1 : -1;
            s.pose(p, "cuisse" + cote[i], k, -sin * 26 - 8 - leve * 14, 0, -sg * 2);
            s.pose(p, "tibia" + cote[i], k, 12 + leve * 40, 0, 0);
            s.pose(p, "pied" + cote[i], k, sin * 12 - 4 - leve * 6, 0, sg * 2);
        }
        s.pose(p, "bras_d", k * 0.8F, 18 + bal * 7, 0, -10);
        s.pose(p, "avant_d", k * 0.8F, -8, 0, 0);
        s.pose(p, "bras_g", k * 0.7F, bal * 24 - 6, 0, 6);
        s.pose(p, "avant_g", k * 0.7F, -24 + bal * 12, 0, 0);
        s.ajoute(p, "bassin", 2 * k, bal * 6 * k, Mth.cos(w) * 4 * k);
        s.ajoute(p, "torse", 5 * k, -bal * 10 * k, -Mth.cos(w) * 5 * k);
        s.ajoute(p, "tete", -4 * k, bal * 5 * k, Mth.cos(w) * 2 * k);
        p[p.length - 1] = Mth.lerp(k, p[p.length - 1], -2.4F + Math.abs(Mth.cos(w)) * 2.2F);
    }

    private static float[] pose(Squelette s, Geolier g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, mort = g.deathTime > 0 ? g.deathTime + partialTick : 0;
        float[] p;
        if (mort > 0) p = s.geste("mort", mort).clone();
        else if (g.geste == Geolier.DEBOUT) {
            p = Squelette.entre(s.pose("debout"), s.pose("garde"), Squelette.doux(Mth.lerp(partialTick, g.combatO, g.combat)));
            marche(s, p, Mth.lerp(partialTick, g.marcheO, g.marche), Mth.lerp(partialTick, g.allureO, g.allure));
        } else {
            p = s.geste(Geolier.nom(g.geste), depuis).clone();
            if (g.geste == Geolier.LASSE) {   // la tete lui tourne
                s.ajoute(p, "torse", Mth.sin(t * 0.17F) * 4, 0, Mth.cos(t * 0.17F) * 5);
                s.ajoute(p, "tete", Mth.sin(t * 0.17F + 1) * 7, 0, Mth.cos(t * 0.17F + 1) * 9);
            }
            if (g.geste == Geolier.RAGE && depuis > 30 && depuis < 58 || g.geste == Geolier.ARRIVE && depuis > 74 && depuis < 92) {   // il rugit : il en tremble
                s.ajoute(p, "torse", Mth.sin(t * 3.1F) * 1.3F, 0, Mth.cos(t * 2.7F) * 1.1F);
                s.ajoute(p, "tete", Mth.sin(t * 3.7F) * 1.6F, 0, 0);
            }
        }
        float o = Mth.sin(t * 0.07F), calme = mort > 40 ? 0 : g.geste == Geolier.DEBOUT ? 1 : 0.4F;   // il respire
        s.ajoute(p, "torse", o * 1.5F * calme, 0, 0);
        s.ajoute(p, "tete", -o * 1.1F * calme, 0, 0);
        s.ajoute(p, "bras_d", o * 1.2F * calme, 0, -(1 + o) * 1.1F * calme);
        s.ajoute(p, "bras_g", o * 1.2F * calme, 0, (1 + o) * 1.1F * calme);
        // d'un geste a l'autre, il glisse de la pose qu'il quitte
        if (g.quittee != null && mort == 0 && depuis < 5) p = Squelette.entre(g.quittee, p, Squelette.doux(depuis / 5));
        g.affichee = p.clone();
        int b = s.rang("bassin") * 3 + 1;
        if (mort == 0 && g.geste != Geolier.DEBOUT) {
            float tour = Geolier.tour(g.geste, depuis);
            p[b] += tour % 360;
            float vite = Geolier.tour(g.geste, depuis + 0.5F) - Geolier.tour(g.geste, depuis - 0.5F);
            s.ajoute(p, "cape_a", Math.min(1, Math.abs(vite) / 30) * 26, 0, -vite * 0.5F);   // elle s'ouvre quand il tourne
            s.ajoute(p, "cape_b", Math.min(1, Math.abs(vite) / 30) * 12, 0, -vite * 0.3F);
        }
        return p;
    }

    /** L'etoffe et les clefs : le vent, la marche, et l'aplomb. */
    private static void pend(Squelette s, float[] p, float t, float allure, float monte) {
        int to = s.rang("torse") * 3, ba = s.rang("bassin") * 3, ta = s.rang("tablier_a") * 3, cd = s.rang("cuisse_d") * 3, cg = s.rang("cuisse_g") * 3;
        float penche = p[to] + p[ba], f = Math.min(1.2F, allure);
        for (int i = 0; i < 3; i++) s.ajoute(p, "cape_" + (char) ('a' + i), Mth.sin(t * (0.09F + 0.07F * f) - i * 0.9F) * (1.6F + i * 1.4F) * (1 + f) + f * (11 - i * 2) - monte * 30 + (i == 0 ? Math.max(0, -penche) * 0.8F : 0), Mth.sin(t * 0.06F - i) * (1 + i), 0);
        s.ajoute(p, "tablier_a", Mth.sin(t * 0.08F + 1) * 1.6F - f * 5 + monte * 20, 0, Mth.sin(t * 0.07F) * 1.2F);
        s.ajoute(p, "tablier_b", Mth.sin(t * 0.08F + 0.2F) * 2.6F - f * 4, 0, Mth.sin(t * 0.07F - 0.8F) * 1.8F);
        p[ta] = Math.min(p[ta], Math.min(p[cd], p[cg]) * 0.42F + 2);   // ses genoux poussent le tablier
        for (String c : new String[] {"cle_g", "cle_d"}) {
            int k = s.rang(c) * 3;
            p[k] += Math.min(-p[ba], 0) + Math.min(0, Math.min(p[cd], p[cg]) * 0.35F) + Mth.sin(t * 0.13F + k) * (1.6F + f * 9) - f * 4;
            p[k + 2] += Mth.cos(t * 0.11F + k) * (1.2F + f * 6);
        }
    }

    // ------------------------------------------------------------------ le dessin

    @Override
    public void render(Geolier g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Squelette s = os();
        Sculpture corps = Sculpture.lis("geolier");
        float t = g.tickCount + partialTick, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, allure = mort > 0 ? 0 : Mth.lerp(partialTick, g.allureO, g.allure);
        float[] p = pose(s, g, partialTick);
        if (mort == 0 && g.geste != Geolier.LASSE && g.geste != Geolier.ARRIVE && g.geste != Geolier.RAGE && g.geste != Geolier.BALAI && g.geste != Geolier.TOURBILLON) {
            float libre = g.geste == Geolier.DEBOUT ? 1 : 0.3F;
            s.ajoute(p, "tete", Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -25, 32) * libre, -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -45, 45) * libre, 0);
        }
        pend(s, p, t, allure, (float) Mth.clamp(g.getY() - g.yo, -1, 0.4));
        // le boulet, dans son repere a lui
        Vec3 ou = g.la == null ? null : g.laO.lerp(g.la, partialTick).subtract(g.getPosition(partialTick));
        float a = yaw * Mth.DEG_TO_RAD, ca = Mth.cos(a), sa = Mth.sin(a), e = Geolier.ECHELLE;
        Vector3f b = ou == null ? new Vector3f(-52, 13, 0) : new Vector3f((float) (ou.x * ca + ou.z * sa) / e, (float) ou.y / e, (float) (-ou.x * sa + ou.z * ca) / e);

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.scale(e, e, e);
        boolean ombre = Glow.shadow();
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix3f normale = new Matrix3f(pose.last().normal());
        int n = corps.os.length, dessus = mort > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), jour = LightTexture.pack(Math.max(LightTexture.block(light), 5), LightTexture.sky(light)), v = s.rang("vise") * 3;
        float droite = Mth.clamp(p[v], 0, 1), gauche = Mth.clamp(p[v + 1], 0, 1);
        Matrix4f[] m = new Matrix4f[n];
        Matrix3f[] r = new Matrix3f[n];
        int avant = s.rang("avant_d"), brasD = s.rang("bras_d"), brasG = s.rang("bras_g"), avantG = s.rang("avant_g");
        for (int i = 0; i < n; i++) {
            Sculpture.Os o = corps.os[i];
            // meme ordre que l'atelier : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            m[i] = (o.parent() < 0 ? new Matrix4f() : new Matrix4f(m[o.parent()])).translate(o.o()[0], o.o()[1] + (o.parent() < 0 ? p[p.length - 1] : 0), o.o()[2]);
            float w = i == brasD || i == avant ? droite : i == brasG || i == avantG ? gauche : 0;
            if (w > 0) {   // ce bras se tend vers le boulet
                Quaternionf tend = new Quaternionf();
                if (i == brasD || i == brasG) {
                    Vector3f but = new Matrix4f(m[i]).invertAffine().transformPosition(new Vector3f(b)).normalize();
                    tend.rotationTo(new Vector3f(i == brasD ? -12.4F : 12.4F, -32.4F, 0.8F).normalize(), but);
                }
                q.slerp(tend, w);
            }
            m[i].rotate(q);
            r[i] = (o.parent() < 0 ? new Matrix3f() : new Matrix3f(r[o.parent()])).rotate(q);
        }
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere("geolier"));
        for (int i = 0; i < n; i++) Sculpture.dessine(corps.os[i], new Matrix4f(base).mul(m[i]), new Matrix3f(normale).mul(r[i]), normale, out, jour, dessus, -1, !ombre);
        // d'ou part la chaine : du gantelet, ou du poing quand elle se tend
        float x = Mth.lerp(droite, -41.4F, -35.6F), y = Mth.lerp(droite, 54.5F, 40.6F), z = Mth.lerp(droite, 2, 0.8F);
        m[avant].transformPosition(depart.set(x + 29, y - 60, z));
        float feu = Mth.lerp(partialTick, g.rougeurO, g.rougeur);
        boolean libre = g.geste == Geolier.ARRIVE && t - g.debut < 58;   // il ne l'a pas encore en main
        boulet(base, normale, buffers, b, libre ? null : depart, droite, feu, jour, !ombre);
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    /** Le boulet et sa chaine, dans un repere ou l'unite est celle de l'atelier. tendu : 0, il pend ou il est pose ; 1, il tire droit. */
    static void boulet(Matrix4f base, Matrix3f normale, MultiBufferSource buffers, Vector3f b, Vector3f main, float tendu, float feu, int light, boolean face) {
        Sculpture fer = Sculpture.lis("boulet"), maille = Sculpture.lis("maillon");
        Vector3f haut = new Vector3f(0, 1, 0);
        if (main != null) {
            Vector3f d = new Vector3f(main).sub(b);
            float l = d.length();
            haut.lerp(d.div(Math.max(l, 1e-3F)), Math.max(tendu, Mth.clamp((l - 46) / 30, 0, 1))).normalize();
        }
        Quaternionf q = new Quaternionf().rotationTo(new Vector3f(0, 1, 0), haut);
        Matrix3f tour = new Matrix3f().rotate(q);
        boolean rouge = feu > 0.02F;
        int teinte = rouge && feu < 1 ? net.minecraft.util.FastColor.ARGB32.color(255, 255, (int) (255 * Mth.lerp(feu, 0.5F, 1)), (int) (255 * Mth.lerp(feu, 0.4F, 1))) : -1;
        Sculpture.dessine(fer.os[0], new Matrix4f(base).translate(b).rotate(q), new Matrix3f(normale).mul(tour), normale, buffers.getBuffer(Sculpture.matiere(rouge ? "boulet_braise" : "boulet")), rouge ? LightTexture.FULL_BRIGHT : light, OverlayTexture.NO_OVERLAY, teinte, face);
        if (main == null) return;
        Vector3f anneau = new Vector3f(haut).mul(18.6F).add(b), d = new Vector3f(main).sub(anneau);
        float l = d.length(), mou = l < REPOS ? (float) Math.sqrt(REPOS * REPOS - l * l) * 0.5F * (1 - tendu) : 0, long_ = Math.max(l, mou > 0 ? REPOS : 0);
        int n = Math.max(1, Mth.ceil(long_ / PAS));
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere("maillon"));
        Vector3f ici = new Vector3f(), suite = new Vector3f();
        for (int i = 0; i < n; i++) {
            fil(anneau, d, mou, Math.min(1, (i + 0.25F) * PAS / long_), ici);
            fil(anneau, d, mou, Math.min(1.02F, (i + 0.75F) * PAS / long_), suite);
            Vector3f sens = new Vector3f(suite).sub(ici);
            if (sens.lengthSquared() < 1e-4F) continue;
            ici.add(suite).mul(0.5F);
            Quaternionf k = new Quaternionf().rotationTo(new Vector3f(0, 1, 0), sens.normalize()).rotateY((i & 1) * Mth.HALF_PI);
            float chaud = rouge ? Mth.clamp(1 - i / 4F, 0, 1) * feu : 0;
            int c = chaud > 0 ? net.minecraft.util.FastColor.ARGB32.color(255, 255, (int) (255 - 120 * chaud), (int) (255 - 190 * chaud)) : -1;
            Sculpture.dessine(maille.os[0], new Matrix4f(base).translate(ici).rotate(k), new Matrix3f(normale).mul(new Matrix3f().rotate(k)), normale, out, chaud > 0.3F ? LightTexture.FULL_BRIGHT : light, OverlayTexture.NO_OVERLAY, c, face);
        }
    }

    private static void fil(Vector3f o, Vector3f d, float mou, float f, Vector3f la) { la.set(d).mul(f).add(o).sub(0, 4 * mou * f * (1 - f), 0); }
}
