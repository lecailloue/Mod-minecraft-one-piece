package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GardienRoi;
import net.lecailloue.onepiece.OnePieceMod;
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
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Le gardien du roi : vingt-deux os sculptes (tools/vege/gardien.py) aux images du decor d'Elyshimasi. Les poses et les gestes sont dans maillages/gardien.json ;
 * endormi, il a la couleur de la vieille pierre et ses yeux sont eteints ; la couleur lui revient quand il se reveille.
 */
public class GardienRenderer extends EntityRenderer<GardienRoi> {
    /** Les marques d'une facette : elle luit ; elle n'est que lumiere (le feu du sabre), et ne se dessine qu'en s'ajoutant au reste. */
    private static final int LUEUR = 2, HALO = 8;
    /** Le chemin d'un pas complet, en blocs. */
    private static final float FOULEE = 3.6F;

    /** Ce que donne chaque matiere quand la pierre la recouvre : plus sombre pour le bronze et l'etoffe ; 0 : la mousse reste de la mousse. */
    private static final Map<String, Float> PIERRES = new HashMap<>();
    private static final ResourceLocation PIERRE = OnePieceMod.id("block/nature/sc_pierre_b");

    static {
        Object[] tons = {"sc_marbre_l", 1F, "sc_marbre_b", 0.95F, "sc_bronze", 0.72F, "sc_patine", 0.62F, "sc_dore", 0.88F, "sc_or", 0.96F, "sc_etoffe", 0.58F, "sc_bois", 0.6F, "sc_ebene", 0.36F, "sc_noire", 0.55F, "sc_grise", 0.8F, "sc_osseux", 1F, "sc_drape", 0.92F, "sc_toge", 0.95F, "sc_laque", 0.6F, "sc_laque_c", 0.7F, "sc_plaque", 0.62F, "sc_plaque_b", 0.62F, "sc_plaque_f", 0.62F, "sc_cordon", 0.58F, "sc_petale", 0.7F, "sc_rameau", 0.5F, "sc_or_v", 0.88F, "sc_bande", 0.7F};
        for (int i = 0; i < tons.length; i += 2) PIERRES.put("block/nature/" + tons[i], (Float) tons[i + 1]);
    }

    private static Squelette S;

    public GardienRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 1.5F;
    }

    @Override
    public ResourceLocation getTextureLocation(GardienRoi g) { return TextureAtlas.LOCATION_BLOCKS; }

    // ------------------------------------------------------------------ les poses

    private static void ajoute(float[] p, String nom, float x, float y, float z) { S.ajoute(p, nom, x, y, z); }

    /** Les jambes et le balancement de la marche, par-dessus une pose. */
    private static void marche(float[] p, float chemin, float a, float ampleur) {
        float w = chemin / FOULEE * Mth.TWO_PI, s = Mth.sin(w), c = Mth.cos(w);
        float[] repos = S.pose("debout");
        for (int i = 0; i < S.os.size(); i++) if (S.os.get(i).nom().startsWith("cuisse") || S.os.get(i).nom().startsWith("tibia") || S.os.get(i).nom().startsWith("jupe")) for (int k = 0; k < 3; k++) p[i * 3 + k] = Mth.lerp(a, p[i * 3 + k], repos[i * 3 + k]);
        ajoute(p, "cuisse_d", -s * 30 * a * ampleur - 4 * a, 0, 0);
        ajoute(p, "cuisse_g", s * 30 * a * ampleur - 4 * a, 0, 0);
        // les plaques de la jupe suivent les cuisses, la cape se souleve
        ajoute(p, "jupe_d", jupe(-s * 30 * a * ampleur - 4 * a), 0, 0);
        ajoute(p, "jupe_g", jupe(s * 30 * a * ampleur - 4 * a), 0, 0);
        ajoute(p, "cape_a", (9 + c * c * 4) * a, 0, 0);
        ajoute(p, "cape_b", (12 + c * s * 10) * a, 0, 0);
        ajoute(p, "cape_c", (7 + c * c * 4) * a, 0, 0);
        ajoute(p, "cape_d", (13 - c * s * 8) * a, 0, 0);
        ajoute(p, "tibia_d", Math.max(0, -c) * 44 * a * ampleur, 0, 0);
        ajoute(p, "tibia_g", Math.max(0, c) * 44 * a * ampleur, 0, 0);
        ajoute(p, "torse", 2 * a, s * 7 * a, c * 2 * a);
        ajoute(p, "tete", 0, -s * 6 * a, 0);
        ajoute(p, "bras_d", s * 8 * a, 0, 0);
        p[p.length - 1] += (Math.abs(s) * -0.10F + 0.02F) * a;
    }

    private static float jupe(float cuisse) { return cuisse * (cuisse < 0 ? 0.6F : 0.22F); }

    /** Un souffle d'air dans la cape. */
    private static void vent(float[] p, float t, float force) {
        ajoute(p, "cape_a", Mth.sin(t * 0.06F) * 1.6F * force, 0, Mth.sin(t * 0.043F) * 1.2F * force);
        ajoute(p, "cape_b", (Mth.sin(t * 0.06F - 1.1F) + 0.6F) * 3.2F * force, 0, Mth.sin(t * 0.043F - 1) * 1.6F * force);
        ajoute(p, "cape_c", Mth.sin(t * 0.06F + 0.5F) * 1.4F * force, 0, 0);
        ajoute(p, "cape_d", (Mth.sin(t * 0.06F - 0.7F) + 0.6F) * 3 * force, 0, 0);
    }

    /** La pose du moment. */
    private static float[] pose(GardienRoi g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, allure = Mth.lerp(partialTick, g.allureO, g.allure), chemin = Mth.lerp(partialTick, g.marcheO, g.marche);
        if (g.deathTime > 0) return S.geste("mort", g.deathTime + partialTick);
        float[] garde = S.pose("garde").clone(), p;
        ajoute(garde, "torse", Mth.sin(t * 0.07F) * 1.6F, 0, 0);
        ajoute(garde, "bras_g", Mth.sin(t * 0.07F + 1) * 2, 0, 0);
        ajoute(garde, "tete", Mth.sin(t * 0.07F + 2) * 1.2F, 0, 0);
        switch (g.geste) {
            case GardienRoi.DORT -> { return S.pose("endormi"); }
            case GardienRoi.REVEIL -> p = S.geste("reveil", depuis);
            case GardienRoi.ESTOC -> p = S.geste("estoc", depuis);
            case GardienRoi.FRACAS -> p = S.geste("fracas", depuis);
            case GardienRoi.CHARGE -> {
                p = S.geste("charge", depuis).clone();
                marche(p, chemin, Squelette.doux((depuis - 8) / 4), 1.25F);
            }
            case GardienRoi.SONNE -> {
                p = Squelette.entre(garde, S.pose("ploie"), Squelette.doux(depuis / 6) * Squelette.doux((GardienRoi.T_SONNE - depuis) / 12)).clone();
                ajoute(p, "tete", 0, Mth.sin(depuis * 0.35F) * 9, 0);
            }
            default -> {
                p = garde;
                marche(p, chemin, allure, 1);
            }
        }
        return p;
    }

    private static float allureDe(GardienRoi g, float partialTick) { return Mth.lerp(partialTick, g.allureO, g.allure); }

    // ------------------------------------------------------------------ le dessin

    @Override
    public void render(GardienRoi g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (S == null) S = Squelette.lis("gardien");
        List<Squelette.Os> os = S.os;
        float t = g.tickCount + partialTick, depuis = t - g.debut;
        float[] p = pose(g, partialTick).clone();
        boolean dort = g.geste == GardienRoi.DORT;
        float vie = dort ? 0 : g.geste == GardienRoi.REVEIL ? Squelette.doux((depuis - 6) / 44) : g.deathTime > 0 ? 1 - Squelette.doux((g.deathTime + partialTick - 14) / 14) : 1;
        float yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot);
        if (!dort && g.deathTime == 0) {
            float libre = g.geste == GardienRoi.GARDE ? 1 : 0.3F;
            ajoute(p, "tete", Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -30, 40) * libre, -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -45, 45) * libre, 0);
        }
        if (!dort) vent(p, t, g.geste == GardienRoi.CHARGE ? 3 : 1);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        // tombe, il s'enfonce dans la poussiere
        if (g.deathTime > 26) pose.translate(0, -2.8 * Squelette.doux((g.deathTime + partialTick - 26) / 20F), 0);
        int rouge = g.deathTime > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), n = os.size();
        float pouls = 0.82F + 0.18F * Mth.sin(t * (g.colere() ? 0.55F : 0.16F));
        var atlas = Minecraft.getInstance().getTextureAtlas(TextureAtlas.LOCATION_BLOCKS);
        TextureAtlasSprite pierre = atlas.apply(PIERRE);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix4f[] m = new Matrix4f[n], tours = new Matrix4f[n];
        for (int i = 0; i < n; i++) {
            Squelette.Os o = os.get(i);
            // meme ordre que tools/vege/atelier.rot : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            // le gland du pommeau pend toujours droit, quoi que fasse le sabre
            if (o.nom().equals("gland")) q = tours[o.parent()].getNormalizedRotation(new Quaternionf()).invert().rotateX(dort ? 0 : (Mth.sin(t * 0.11F) * 4 + allureDe(g, partialTick) * Mth.sin(t * 0.5F) * 14) * Mth.DEG_TO_RAD);
            m[i] = new Matrix4f(o.parent() < 0 ? base : m[o.parent()]).translate(o.o()[0], o.o()[1] + (o.parent() < 0 ? p[p.length - 1] : 0), o.o()[2]).rotate(q);
            tours[i] = (o.parent() < 0 ? new Matrix4f() : new Matrix4f(tours[o.parent()])).rotate(q);
        }
        Matrix3f normale = pose.last().normal();
        Vector3f v = new Vector3f();
        // d'abord la matiere, puis la lueur des yeux et du sabre, par-dessus
        for (int passe = 0; passe < (vie > 0.05F ? 2 : 1); passe++) {
            // la matiere doit etre a l'ecran avant que la lumiere s'y ajoute (ce tampon-la, le jeu ne le vide sinon qu'a la fin)
            if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS));
            VertexConsumer out = buffers.getBuffer(passe == 0 ? RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS) : RenderType.eyes(TextureAtlas.LOCATION_BLOCKS));
            for (int i = 0; i < n; i++) {
                Squelette.Os o = os.get(i);
                boolean feu = o.nom().equals("yeux");
                if (feu && vie < 0.05F) continue;
                TextureAtlasSprite[] im = new TextureAtlasSprite[o.noms().length];
                for (int k = 0; k < im.length; k++) im[k] = atlas.apply(o.noms()[k]);
                for (int f = 0; f < o.images().length; f++) {
                    boolean lueur = (o.marques()[f] & LUEUR) != 0;
                    boolean halo = (o.marques()[f] & HALO) != 0;
                    if (passe == 1 ? !lueur : halo) continue;
                    // la pierre qui le recouvre s'en va facette par facette
                    float seuil = 0.08F + 0.9F * ((f * 7919 + i * 104729 & 1023) / 1023F), ton = PIERRES.getOrDefault(o.noms()[o.images()[f]].getPath(), 0.8F);
                    boolean roche = !lueur && ton > 0 && vie < seuil;
                    TextureAtlasSprite s = roche ? pierre : im[o.images()[f]];
                    float eclat = passe == 1 ? vie * pouls * (halo ? 1 : 0.45F) : lueur ? Mth.lerp(vie, 0.35F, 1) : roche ? ton : 1;
                    int lu = lueur && vie > 0.4F ? LightTexture.FULL_BRIGHT : light;
                    for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
                        float[] a = o.sommets();
                        m[i].transformPosition(v.set(a[k], a[k + 1], a[k + 2]));
                        float x = v.x, y = v.y, z = v.z;
                        if (lueur) v.set(0, 1, 0);   // ce qui luit n'a pas de cote a l'ombre
                        else tours[i].transformDirection(v.set(a[k + 8], a[k + 9], a[k + 10]));
                        normale.transform(v);
                        out.addVertex(x, y, z).setColor(Math.min(1, a[k + 5] * eclat), Math.min(1, a[k + 6] * eclat), Math.min(1, a[k + 7] * eclat), 1).setUv(s.getU(a[k + 3]), s.getV(a[k + 4])).setOverlay(rouge).setLight(lu).setNormal(v.x, v.y, v.z);
                    }
                }
            }
        }
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }
}
