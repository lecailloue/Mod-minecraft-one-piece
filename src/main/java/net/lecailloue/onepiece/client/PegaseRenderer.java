package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.HommePegase;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * L'homme pegase et ses trois formes, sculptees os par os (tools/vege/pegase.py) : l'homme masque, l'hybride aux quatre sabots, le pegase. Ses flammes vertes montent toujours droit, a la tete, aux mains, aux chevilles ;
 * de ses plumes, de sa criniere et de sa queue s'envolent de petits cubes verts. Vaincu, le feu le quitte : il redevient blanc, comme sur les mosaiques.
 */
public class PegaseRenderer extends EntityRenderer<HommePegase> {
    private static final int LUEUR = 2, HALO = 8;
    /** Le jeu assombrit les faces des creatures : on les rend a leur teinte. */
    static final float CLAIR = 1.35F;
    private static final Squelette[] S = new Squelette[3];

    /** Une flamme : le nom de l'os qui la porte, sa place (en seiziemes), son dessin, sa taille. */
    private record Foyer(String os, float x, float y, float z, String flamme, float taille) {}

    private static final Foyer[][] FOYERS = {
            {new Foyer("tete", 1.5F, 11.5F, -3, "tete", 1), new Foyer("main_g", 0.9F, -3.8F, 0, "main", 1), new Foyer("main_d", -0.9F, -3.8F, 0, "main", 1), new Foyer("pied_g", -0.2F, 0.4F, 0.1F, "cheville", 1), new Foyer("pied_d", 0.2F, 0.4F, 0.1F, "cheville", 1)},
            {new Foyer("tete", 1.5F, 11.5F, -3, "tete", 1), new Foyer("main_g", 0.9F, -3.8F, 0, "main", 1), new Foyer("main_d", -0.9F, -3.8F, 0, "main", 1), new Foyer("av_pied_g", 0, -1.4F, 0, "patte", 1), new Foyer("av_pied_d", 0, -1.4F, 0, "patte", 1), new Foyer("ar_pied_g", 0, -1.4F, 0, "patte", 1), new Foyer("ar_pied_d", 0, -1.4F, 0, "patte", 1)},
            {}};

    public PegaseRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.9F;
    }

    @Override
    public ResourceLocation getTextureLocation(HommePegase g) { return TextureAtlas.LOCATION_BLOCKS; }

    @Override
    protected float getShadowRadius(HommePegase g) { return g.forme == HommePegase.HUMAIN ? 0.8F : 1.5F; }

    private static Squelette os(int forme) {
        if (S[forme] == null) S[forme] = Squelette.lis(new String[] {"ph", "py", "pc"}[forme]);
        return S[forme];
    }

    // ------------------------------------------------------------------ ses mouvements

    /** Il court a deux jambes, penche en avant, les bras ouverts. */
    private static void court(Squelette s, float[] p, float chemin, float a) {
        if (a <= 0) return;
        float w = chemin / 3.5F * Mth.TWO_PI, k = Math.min(1, a), g = 0.55F + 0.45F * k;
        String[] cote = {"_d", "_g"};
        for (int i = 0; i < 2; i++) {
            float v = w + i * Mth.PI, sin = Mth.sin(v), leve = Math.max(0, Mth.cos(v)), sg = i == 0 ? 1 : -1;
            float cuisse = (-sin * 44 - 10 - leve * 14) * g;
            s.pose(p, "cuisse" + cote[i], k, cuisse, 0, -sg * 3);
            s.pose(p, "tibia" + cote[i], k, (12 + leve * 74) * g, 0, 0);
            s.pose(p, "pied" + cote[i], k, (sin * 14 + leve * 10) * g, 0, 0);
            s.pose(p, "jupe" + cote[i], k, Math.min(0, cuisse) * 0.52F + Math.max(0, cuisse) * 0.45F, 0, 0);
            s.pose(p, "bras" + cote[i], k * 0.8F, 26 + sin * 34, 0, -sg * 16);
            s.pose(p, "avant" + cote[i], k * 0.8F, -58 + sin * 14, 0, 0);
        }
        float bal = Mth.sin(w);
        s.pose(p, "tablier", k, -10 - Math.abs(bal) * 12, 0, 0);
        s.pose(p, "jupe_dos", k, 14 + Math.abs(bal) * 12, 0, 0);
        s.pose(p, "bassin", k, 10, bal * 8, -Mth.cos(w) * 3);
        s.pose(p, "torse", k, 14, -bal * 16, Mth.cos(w) * 3);
        s.pose(p, "tete", k, -18, bal * 8, 0);
        p[p.length - 1] = Mth.lerp(k, p[p.length - 1], -0.16F + Math.abs(Mth.cos(w)) * 0.16F);
    }

    /** Le galop : l'avant puis l'arriere, chaque sabot un peu apres l'autre ; le corps roule comme une vague. */
    private static void galope(Squelette s, float[] p, float chemin, float a, float long_) {
        if (a <= 0) return;
        float w = chemin / long_ * Mth.TWO_PI, k = Math.min(1, a), g = 0.5F + 0.5F * k;
        String[] noms = {"av_%s_g", "av_%s_d", "ar_%s_g", "ar_%s_d"};
        float[] phase = {0, 0.75F, 2.6F, 3.35F};
        for (int i = 0; i < 4; i++) {
            float v = w - phase[i], sin = Mth.sin(v), leve = Math.max(0, Mth.cos(v));
            boolean av = i < 2;
            s.pose(p, noms[i].formatted("cuisse"), k, ((av ? -8 : 0) - sin * (av ? 42 : 36) - leve * (av ? 16 : 8)) * g, 0, 0);
            s.pose(p, noms[i].formatted("tibia"), k, (4 + leve * (av ? 72 : 48)) * g, 0, 0);
            s.pose(p, noms[i].formatted("pied"), k, (sin * 12 + leve * 24) * g, 0, 0);
        }
        s.ajoute(p, "corps", Mth.sin(w - 1.1F) * 5 * k, 0, 0);
        s.ajoute(p, "cou", Mth.sin(w - 0.2F) * 6 * k + 6 * k, 0, 0);
        s.ajoute(p, "torse", 10 * k - Mth.sin(w - 1.1F) * 3 * k, 0, 0);
        s.ajoute(p, "tete", -8 * k, 0, 0);
        p[p.length - 1] += (Math.abs(Mth.sin(w - 0.6F)) * 0.22F - 0.06F) * k;
    }

    /** Ses ailes battent : le bras mene, la main suit. */
    private static void bat(Squelette s, float[] p, float t, float k) {
        if (k <= 0) return;
        float a = 12 + Mth.sin(t * 0.44F) * 34, b = 2 + Mth.sin(t * 0.44F - 1.0F) * 30, y = Mth.cos(t * 0.44F) * 10;
        s.pose(p, "aile_a_g", k, 0, y, a);
        s.pose(p, "aile_a_d", k, 0, -y, -a);
        s.pose(p, "aile_b_g", k, 0, y * 0.6F, b);
        s.pose(p, "aile_b_d", k, 0, -y * 0.6F, -b);
        p[p.length - 1] -= Mth.sin(t * 0.44F + 0.5F) * 0.16F * k;
    }

    /** Sa queue, sa criniere : une onde qui file vers la pointe ; elles flottent derriere lui quand il court. */
    private static void crins(Squelette s, float[] p, float t, float allure) {
        float v = 0.09F + 0.06F * Math.min(1, allure), f = Math.min(1, allure);
        for (int i = 0; i < 3; i++) s.ajoute(p, "queue_" + (char) ('a' + i), Mth.sin(t * v * 1.6F - i * 1.1F) * (3 + i * 2.5F) + f * (24 - i * 3), Mth.sin(t * v - i * 0.9F) * (5 + i * 4), 0);
        for (int i = 0; i < 2; i++) {
            char c = (char) ('a' + i);
            s.ajoute(p, "crin_h" + c, Mth.sin(t * v * 1.7F - i * 1.2F) * (3 + i * 5) - f * 6, Mth.sin(t * v * 1.1F - i) * (4 + i * 6), 0);
            s.ajoute(p, "crin_b" + c, Mth.sin(t * v * 1.5F - i * 1.2F + 1) * (3 + i * 5) + f * 10, Mth.sin(t * v * 1.2F - i + 2) * (4 + i * 6), 0);
        }
    }

    private static float[] pose(Squelette s, HommePegase g, int f, float partialTick, float allure) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, chemin = Mth.lerp(partialTick, g.marcheO, g.marche), vol = Mth.lerp(partialTick, g.volO, g.vol);
        if (g.deathTime > 0) return s.geste("mort", g.deathTime + partialTick).clone();
        float[] p;
        float libre = 0;   // combien ses jambes sont libres de courir
        switch (g.geste) {
            case HommePegase.ARRIVE -> p = s.geste("arrive", depuis).clone();
            case HommePegase.POINGS -> p = s.geste("poings", depuis).clone();
            case HommePegase.TRAITS -> p = s.geste("traits", depuis).clone();
            case HommePegase.FOULEE -> p = s.geste("foulee", depuis).clone();
            case HommePegase.CHANGE -> {
                p = s.geste("change", depuis).clone();
                float k = Mth.clamp((depuis - 14) / 26, 0, 1);   // il tremble de plus en plus fort
                if (depuis < 44) for (String n : new String[] {"torse", "tete", "bras_d", "bras_g"}) s.ajoute(p, n, Mth.sin(t * 2.7F + n.length()) * 2.6F * k, 0, Mth.cos(t * 3.1F + n.length()) * 2.6F * k);
            }
            case HommePegase.NAIT -> p = s.geste("nait", depuis).clone();
            case HommePegase.RUADE -> p = s.geste("ruade", f == HommePegase.COMPLET ? depuis < HommePegase.ABAT ? depuis * 31 / HommePegase.ABAT : depuis + 2 : depuis).clone();
            case HommePegase.PLUMES -> p = s.geste("plumes", depuis).clone();
            case HommePegase.SOUFFLE -> p = s.geste("souffle", depuis).clone();
            case HommePegase.LASSE -> {
                p = s.geste("lasse", depuis).clone();
                s.ajoute(p, "torse", Mth.sin(t * 0.2F) * 3, 0, 0);
                s.ajoute(p, "cou", Mth.sin(t * 0.2F) * 3, 0, 0);
                s.ajoute(p, "tete", Mth.sin(t * 0.2F + 1) * 3, 0, 0);
            }
            case HommePegase.RUEE -> {
                p = s.geste("ruee", depuis).clone();
                libre = Squelette.doux((depuis - 10) / 4) * Squelette.doux((60 - depuis) / 6);
                galope(s, p, chemin, libre, 5.6F);
            }
            case HommePegase.PIQUE -> {
                p = s.geste("pique", depuis).clone();
                bat(s, p, t, Squelette.doux((14 - depuis) / 5));
            }
            case HommePegase.PILIERS -> {
                p = s.pose("vol").clone();
                galope(s, p, t * 0.42F, 0.9F, 7);
                bat(s, p, t, 1);
                s.ajoute(p, "corps", -Mth.lerp(partialTick, g.pencheO, g.penche), 0, 0);
            }
            default -> {
                p = f == HommePegase.HUMAIN ? Squelette.entre(s.pose("debout"), s.pose("garde"), Squelette.doux(Mth.lerp(partialTick, g.combatO, g.combat))) : s.pose("debout").clone();
                if (f == HommePegase.HUMAIN) court(s, p, chemin, allure);
                else {
                    galope(s, p, chemin, allure, f == HommePegase.HYBRIDE ? 5.2F : 5.8F);
                    if (vol > 0) bat(s, p, t, vol);
                }
            }
        }
        float calme = g.geste == HommePegase.DEBOUT ? 1 : 0.35F, o = Mth.sin(t * 0.075F);   // il respire, ses ailes aussi
        s.ajoute(p, "torse", o * 1.6F * calme, 0, 0);
        s.ajoute(p, "bras_d", o * 1.6F * calme, 0, -o * 1.8F * calme);
        s.ajoute(p, "bras_g", o * 1.6F * calme, 0, o * 1.8F * calme);
        s.ajoute(p, "cou", o * 1.8F * calme, 0, 0);
        s.ajoute(p, "aile_a_g", 0, o * 2 * calme, o * 3.2F * calme);
        s.ajoute(p, "aile_a_d", 0, -o * 2 * calme, -o * 3.2F * calme);
        s.ajoute(p, "aile_b_g", 0, 0, Mth.sin(t * 0.075F - 0.8F) * 3 * calme);
        s.ajoute(p, "aile_b_d", 0, 0, -Mth.sin(t * 0.075F - 0.8F) * 3 * calme);
        crins(s, p, t, allure + (g.geste == HommePegase.RUEE ? libre : g.geste == HommePegase.PILIERS ? 0.8F : 0));
        return p;
    }

    // ------------------------------------------------------------------ le dessin

    @Override
    public void render(HommePegase g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        int f = Mth.clamp(g.forme, 0, 2);
        Squelette s = os(f);
        float t = g.tickCount + partialTick, depuis = t - g.debut, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, allure = g.deathTime > 0 ? 0 : Mth.lerp(partialTick, g.allureO, g.allure);
        float[] p = pose(s, g, f, partialTick, allure);
        if (mort == 0 && g.geste != HommePegase.LASSE && g.geste != HommePegase.CHANGE && g.geste != HommePegase.ARRIVE) {
            float libre = g.geste == HommePegase.DEBOUT ? 1 : 0.3F, x = Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -30, 35) * libre, y = -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -55, 55) * libre;
            if (f == HommePegase.COMPLET) {
                s.ajoute(p, "cou", x * 0.4F, y * 0.55F, 0);
                s.ajoute(p, "tete", x * 0.5F, y * 0.45F, 0);
            } else s.ajoute(p, "tete", x, y, 0);
        }
        // une forme nait en grandissant de la precedente
        float ech = HommePegase.ECHELLE[f] * (g.geste == HommePegase.NAIT ? Mth.lerp(Squelette.doux(depuis / 16), 0.72F, 1) : 1), feu = mort > 0 ? 1 - Squelette.doux((mort - 44) / 40) : g.geste == HommePegase.CHANGE ? 1 + 0.7F * Squelette.doux(depuis / 40) : 1, blanc = Squelette.doux((mort - 50) / 40);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.scale(ech, ech, ech);
        int dessus = mort > 0 ? OverlayTexture.pack(OverlayTexture.u(blanc), OverlayTexture.v(false)) : LivingEntityRenderer.getOverlayCoords(g, 0), n = s.os.size(), jour = LightTexture.pack(Math.max(LightTexture.block(light), 6), LightTexture.sky(light));
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix4f[] m = new Matrix4f[n], tours = new Matrix4f[n];
        for (int i = 0; i < n; i++) {
            Squelette.Os o = s.os.get(i);
            // meme ordre que tools/vege/atelier.rot : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            boolean racine = o.parent() < 0;
            // m : dans son repere a lui (pieds en 0) ; on le pose dans le monde au moment de dessiner
            m[i] = (racine ? new Matrix4f() : new Matrix4f(m[o.parent()])).translate(o.o()[0], o.o()[1] + (racine ? p[p.length - 1] : 0), o.o()[2] + (racine ? s.avance(p) : 0)).rotate(q);
            tours[i] = (racine ? new Matrix4f() : new Matrix4f(tours[o.parent()])).rotate(q);
        }
        Matrix3f normale = pose.last().normal();
        Vector3f v = new Vector3f();
        float pouls = 0.8F + 0.2F * Mth.sin(t * 0.16F), couche = Math.min(1.3F, allure) * 0.34F + (g.geste == HommePegase.FOULEE || g.geste == HommePegase.RUEE ? 0.25F : 0);
        for (int passe = 0; passe < 2; passe++) {
            if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(FlammesPegase.MATIERE);
            VertexConsumer out = buffers.getBuffer(passe == 0 ? FlammesPegase.MATIERE : FlammesPegase.LUMIERE);
            for (int i = 0; i < n; i++) {
                Squelette.Os o = s.os.get(i);
                TextureAtlasSprite[] im = FlammesPegase.sprites(o);
                Matrix4f la = new Matrix4f(base).mul(m[i]);
                for (int k = 0; k < o.images().length; k++) {
                    boolean lueur = (o.marques()[k] & LUEUR) != 0, halo = (o.marques()[k] & HALO) != 0;
                    if (passe == 1 ? !lueur : halo) continue;
                    float eclat = passe == 1 ? (halo ? 0.5F : 0.35F) * pouls * Math.min(1.3F, feu) : lueur ? Mth.lerp(Math.min(1, feu), 0.5F, 1) : CLAIR;
                    facette(out, la, tours[i], normale, o, k, im[o.images()[k]], eclat, lueur ? LightTexture.FULL_BRIGHT : jour, dessus, lueur, v);
                }
            }
            if (feu > 0.03F) flammes(s, g, f, t, feu, couche, allure, base, m, tours, out, passe == 0 ? 1 : 0.30F);
        }
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    private static void flammes(Squelette s, HommePegase g, int f, float t, float feu, float couche, float allure, Matrix4f base, Matrix4f[] m, Matrix4f[] tours, VertexConsumer out, float eclat) {
        Vector3f v = new Vector3f();
        int i = 0;
        for (Foyer y : FOYERS[f]) {
            int os = s.rang(y.os);
            m[os].transformPosition(v.set(y.x / 16, y.y / 16, y.z / 16));
            Matrix4f la = new Matrix4f(base).translate(v);
            float x = v.x, h = v.y, z = v.z;
            if (y.flamme.equals("tete")) {   // elle tourne avec la tete, mais reste droite
                tours[os].transformDirection(v.set(0, 0, 1));
                la.rotateY((float) Mth.atan2(v.x, v.z));
            }
            float taille = y.taille * feu * (g.geste == HommePegase.TRAITS && y.flamme.equals("main") || g.geste == HommePegase.POINGS && y.flamme.equals("main") ? 1.3F : 1);
            FlammesPegase.flamme(out, la.scale(taille), y.flamme, t, i * 0.31F, 0.62F, couche, eclat);
            for (int k = 0; k < 3; k++) envole(out, base, x, h + (y.flamme.equals("tete") ? 0.5F : 0.25F), z, t, i * 7 + k + 300, allure, feu, eclat);
            i++;
        }
        for (int k = 0; k < s.points.size(); k++) {
            float[] q = s.points.get(k);
            m[(int) q[0]].transformPosition(v.set(q[1], q[2], q[3]));
            for (int j = 0; j < 3; j++) envole(out, base, v.x, v.y, v.z, t, k * 5 + j, allure, feu, eclat);
        }
    }

    /** Un petit cube vert quitte ce point, monte, part en arriere et s'eteint. */
    private static void envole(VertexConsumer out, Matrix4f base, float x, float y, float z, float t, int graine, float allure, float feu, float eclat) {
        float duree = 16 + FlammesPegase.hasard(graine, 1) * 20, f = t / duree + FlammesPegase.hasard(graine, 2);
        int tour = Mth.floor(f);
        float u = f - tour, a = FlammesPegase.hasard(graine, tour) * Mth.TWO_PI, r = 0.10F + FlammesPegase.hasard(graine, tour + 50) * 0.42F, cote = (0.075F + FlammesPegase.hasard(graine, tour + 90) * 0.10F) * (1 - u) * Math.min(1, feu);
        if (cote < 0.012F) return;
        FlammesPegase.cube(out, base, x + Mth.cos(a) * r * u, y + u * 0.75F, z + Mth.sin(a) * r * u - u * (0.35F + allure * 1.3F), cote, 0, 4 - (int) (u * 4.6F) + (graine & 1), eclat);
    }

    static void facette(VertexConsumer out, Matrix4f m, Matrix4f tour, Matrix3f normale, Squelette.Os o, int f, TextureAtlasSprite s, float eclat, int lu, int dessus, boolean lueur, Vector3f v) {
        float[] a = o.sommets();
        for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
            m.transformPosition(v.set(a[k], a[k + 1], a[k + 2]));
            float x = v.x, y = v.y, z = v.z;
            if (lueur) v.set(0, 1, 0);
            else tour.transformDirection(v.set(a[k + 8], a[k + 9], a[k + 10])).add(0, 0.35F, 0);   // un peu vers le ciel : ses flancs restent clairs
            normale.transform(v).normalize();
            out.addVertex(x, y, z).setColor(Math.min(1, a[k + 5] * eclat), Math.min(1, a[k + 6] * eclat), Math.min(1, a[k + 7] * eclat), 1).setUv(s.getU(a[k + 3]), s.getV(a[k + 4])).setOverlay(dessus).setLight(lu).setNormal(v.x, v.y, v.z);
        }
    }
}
