package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ColosseMine;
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
 * Le colosse de la mine (tools/vege/minier.py) : ses gestes sont deja calcules (Gestuelle), les deux mains restent sur le manche. Il respire, tourne la tete vers sa proie, marche au pas du chemin qu'il fait.
 * Quand il lache sa pioche, elle bascule et reste par terre, la ou elle est tombee. A la fin, il s'ecroule pierre par pierre.
 */
public class ColosseMineRenderer extends EntityRenderer<ColosseMine> {
    private static final int TORSE = 1, TETE = 2, PAGNE = 3, YEUX = 4, COEUR = 5, MAIN_D = 8, PIOCHE = 24;
    /** Ce qu'un tour de sa marche lui fait parcourir, en blocs. */
    private static final float TOUR = 3.45F;
    private static float[][] milieux;

    public ColosseMineRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 2;
    }

    @Override
    public ResourceLocation getTextureLocation(ColosseMine g) { return Sculpture.image("minier"); }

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

    private static float[] pose(Gestuelle s, ColosseMine g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, mort = g.deathTime > 0 ? g.deathTime + partialTick : 0;
        float[] p;
        boolean deux = g.aTerre() != null;
        float allure = Gestuelle.doux(Mth.lerp(partialTick, g.allureO, g.allure));
        if (mort > 0) p = s.pose("mort", mort);
        else if (g.geste == ColosseMine.DEBOUT) {
            p = deux ? s.pose("debout2", 0) : Gestuelle.entre(s.pose("debout", 0), s.pose("garde", 0), Gestuelle.doux(Mth.lerp(partialTick, g.combatO, g.combat)));
            if (allure > 0) p = Gestuelle.entre(p, s.boucle(deux ? "marche2" : "marche", Mth.lerp(partialTick, g.marcheO, g.marche) / TOUR), allure);
        } else if (g.geste == ColosseMine.CHARGE && depuis > ColosseMine.ELAN) {
            p = s.boucle("course", (depuis - ColosseMine.ELAN) / 14);
            if (depuis < ColosseMine.ELAN + 4) p = Gestuelle.entre(s.pose("charge", ColosseMine.ELAN), p, (depuis - ColosseMine.ELAN) / 4);
        } else {
            p = s.pose(ColosseMine.nom(g.geste), depuis);
            boolean rugit = g.geste == ColosseMine.RAGE && depuis > ColosseMine.EMBRASE && depuis < 82 || g.geste == ColosseMine.ARRIVE && depuis > 76 && depuis < 91 || g.geste == ColosseMine.COEUR && depuis > ColosseMine.TIR && depuis < ColosseMine.TIR_FIN;
            if (rugit) {   // il en tremble
                tourne(p, TORSE, Mth.sin(t * 3.1F) * 1.1F, 0, Mth.cos(t * 2.7F), false);
                tourne(p, TETE, Mth.sin(t * 3.7F) * 1.5F, 0, 0, false);
            }
            if (g.geste == ColosseMine.SONNE) {   // la tete lui tourne
                float f = Math.min(1, (74 - depuis) / 12);
                if (f > 0) tourne(p, TETE, Mth.sin(t * 0.17F) * 8 * f, 0, Mth.cos(t * 0.17F) * 10 * f, false);
            }
        }
        float o = Mth.sin(t * 0.06F), calme = mort > 0 || g.geste == ColosseMine.DORT ? 0 : g.geste == ColosseMine.DEBOUT ? 1 : 0.3F;   // il respire
        if (calme > 0) {
            tourne(p, TORSE, o * 1.3F * calme, 0, 0, false);
            tourne(p, TETE, -o * calme, 0, 0, false);
            tourne(p, PAGNE, Mth.sin(t * 0.08F) * calme - allure * 5, 0, 0, false);
        }
        // d'un geste a l'autre, il glisse de la pose qu'il quitte
        if (g.quittee != null && mort == 0 && depuis < 6) p = Gestuelle.entre(g.quittee, p, Gestuelle.doux(depuis / 6));
        g.affichee = p.clone();
        return p;
    }

    /** Le milieu et la demi-hauteur de chaque morceau, quand il s'ecroule. */
    private static float[][] milieux(Sculpture corps) {
        if (milieux != null) return milieux;
        float[][] m = new float[corps.os.length][];
        for (int i = 0; i < m.length; i++) {
            float[] v = corps.os[i].places(), lo = {99, 99, 99}, hi = {-99, -99, -99};
            for (int k = 0; k < v.length; k++) {
                lo[k % 3] = Math.min(lo[k % 3], v[k]);
                hi[k % 3] = Math.max(hi[k % 3], v[k]);
            }
            m[i] = new float[] {(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, Math.min(hi[1] - lo[1], Math.min(hi[0] - lo[0], hi[2] - lo[2])) * 0.42F};
        }
        return milieux = m;
    }

    @Override
    public void render(ColosseMine g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Sculpture corps = Sculpture.lis("minier");
        Gestuelle s = Gestuelle.lis("minier_gestes");
        float t = g.tickCount + partialTick, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0, depuis = t - g.debut, e = ColosseMine.ECHELLE;
        float[] p = pose(s, g, partialTick);
        if (mort == 0 && (g.geste == ColosseMine.DEBOUT || g.geste == ColosseMine.FILON || g.geste == ColosseMine.PIETINE)) {
            float libre = g.geste == ColosseMine.DEBOUT ? 1 : 0.3F;
            tourne(p, TETE, Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -25, 34) * libre, -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -45, 45) * libre, 0, true);
        }
        boolean ombre = Glow.shadow();
        int dessus = mort > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), jour = LightTexture.pack(Math.max(LightTexture.block(light), 6), LightTexture.sky(light)), n = corps.os.length;
        float creuse = mort > 116 ? (mort - 116) * 1.1F : 0;   // a la fin, le tas de pierres s'enfonce

        // sa pioche, par terre
        Quaternionf ou = g.aTerre();
        if (ou != null) {
            Vec3 ici = g.getPosition(partialTick);
            boolean chute = g.geste == ColosseMine.RAGE && depuis < ColosseMine.TOMBE;
            float f = chute ? Mth.clamp((depuis - ColosseMine.LACHE) / (ColosseMine.TOMBE - ColosseMine.LACHE), 0, 1) : 1, rebond = g.geste == ColosseMine.RAGE && depuis >= ColosseMine.TOMBE && depuis < ColosseMine.TOMBE + 6 ? Mth.sin((depuis - ColosseMine.TOMBE) / 6 * Mth.PI) * 4 : 0;
            pose.pushPose();
            pose.translate(ou.x - ici.x, ou.y - ici.y, ou.z - ici.z);
            pose.mulPose(Axis.YP.rotationDegrees(-ou.w));
            pose.scale(e, e, e);
            Matrix4f base = new Matrix4f(pose.last().pose());
            Matrix3f normale = new Matrix3f(pose.last().normal());
            Quaternionf q = new Quaternionf().rotationX((Mth.lerp(f * f, 5.8F, 88) - rebond) * Mth.DEG_TO_RAD).rotateZ(-9.3F * (1 - f) * Mth.DEG_TO_RAD);
            Matrix4f m = new Matrix4f().translate(29.3F, Mth.lerp(f, -4.2F, 5.2F) - creuse, 8.6F).rotate(q).translate(0, 50, 0);
            Sculpture.dessine(corps.os[PIOCHE], base.mul(m), new Matrix3f(normale).mul(new Matrix3f().rotate(q)), normale, buffers.getBuffer(Sculpture.matiere("minier")), jour, OverlayTexture.NO_OVERLAY, -1, !ombre, 0.7F, true);
            pose.popPose();
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.scale(e, e, e);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix3f normale = new Matrix3f(pose.last().normal());
        Matrix4f[] m = new Matrix4f[n];
        Matrix3f[] r = new Matrix3f[n];
        int c = n * 4;
        for (int i = 0; i < n; i++) {
            Sculpture.Os o = corps.os[i];
            Quaternionf q = new Quaternionf(p[i * 4], p[i * 4 + 1], p[i * 4 + 2], p[i * 4 + 3]);
            boolean racine = o.parent() < 0;
            m[i] = (racine ? new Matrix4f() : new Matrix4f(m[o.parent()])).translate(o.o()[0] + (racine ? p[c] : 0), o.o()[1] + (racine ? p[c + 1] : 0), o.o()[2] + (racine ? p[c + 2] : 0)).rotate(q);
            if (i == PIOCHE) m[i].translate(0, -p[c + 3], 0);
            r[i] = (racine ? new Matrix3f() : new Matrix3f(r[o.parent()])).rotate(q);
        }
        if (mort > ColosseMine.ECROULE) ecroule(corps, m, r, mort - ColosseMine.ECROULE, creuse);

        // l'ardeur : eteint quand il dort, elle monte quand il s'eveille, et bat plus fort ensuite
        float feu = Mth.lerp(partialTick, g.ardeurO, g.ardeur), vie = mort > 0 ? Mth.clamp(1 - (mort - 50) / 14, 0, 1) : g.geste == ColosseMine.DORT ? 0 : g.geste == ColosseMine.ARRIVE ? Mth.clamp((depuis - 22) / 14, 0, 1) : 1, bat = Mth.lerp(feu, 0.86F + 0.14F * Mth.sin(t * 0.11F), 0.84F + 0.16F * Mth.sin(t * 0.5F));
        int braise = FastColor.ARGB32.color(255, (int) (255 * vie * bat), (int) (255 * vie * bat * Mth.lerp(feu, 0.94F, 1)), (int) (255 * vie * bat));
        VertexConsumer out = buffers.getBuffer(Sculpture.matiere("minier"));
        for (int i = 0; i < n; i++) {
            if (i == PIOCHE && ou != null || (i == YEUX || i == COEUR) && vie <= 0.02F) continue;
            Sculpture.dessine(corps.os[i], new Matrix4f(base).mul(m[i]), new Matrix3f(normale).mul(r[i]), normale, out, jour, dessus, i == YEUX || i == COEUR ? braise : -1, !ombre, 0.7F, true);
        }
        // les morceaux de son coeur, qu'on lui a rendus : ils se rejoignent dans sa poitrine, et disparaissent quand elle s'embrase
        int bits = g.morceaux();
        if (bits != 0 && mort == 0 && (g.geste == ColosseMine.DORT || g.geste == ColosseMine.ARRIVE && depuis < 36)) for (int i = 0; i < 3; i++) if ((bits >> i & 1) != 0) {
            PoseStack a = new PoseStack();
            a.last().pose().set(new Matrix4f(base).mul(m[TORSE]).translate(0, 11, 13.6F).scale(12.6F));
            a.last().normal().set(1, 0, 0, 0, 1, 0, 0, 1, 0);   // une braise : pas d'ombre, d'ou qu'on la regarde
            net.minecraft.client.Minecraft.getInstance().getItemRenderer().renderStatic(new net.minecraft.world.item.ItemStack(net.lecailloue.onepiece.OnePieceMod.COEUR_OR.get(i).get()), net.minecraft.world.item.ItemDisplayContext.NONE, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, a, buffers, g.level(), i);
        }
        // le rocher, dans sa main droite
        if (g.geste == ColosseMine.ROC && mort == 0 && depuis > 19 && depuis < ColosseMine.LANCE + 0.5F) {
            Vector3f o = new Vector3f(-16.5F, -37, 6);
            m[MAIN_D].transformPosition(o);
            float sorti = Mth.clamp((depuis - 19) / 5, 0, 1);
            Quaternionf q = new Quaternionf().rotationXYZ(0.4F, depuis * 0.03F, 0.2F);
            Sculpture.dessine(Sculpture.lis("roc_mine").os[0], new Matrix4f(base).translate(o.x, o.y - 26 * (1 - sorti), o.z).rotate(q).scale(2), new Matrix3f(normale).mul(new Matrix3f().rotate(q)), normale, buffers.getBuffer(Sculpture.matiere("roc_mine")), jour, OverlayTexture.NO_OVERLAY, -1, !ombre, 0.7F, true);
        }
        Vector3f coeur = m[TORSE].transformPosition(new Vector3f(0, 11, 14.5F)), devant = m[TORSE].transformPosition(new Vector3f(0, 11, 20));
        base.transformPosition(coeur);
        base.transformPosition(devant);
        pose.popPose();
        if (!ombre && mort == 0) {
            float force = feu * 0.34F * bat, charge = 0;
            if (g.geste == ColosseMine.COEUR) charge = depuis < ColosseMine.TIR ? Mth.clamp((depuis - 8) / 34, 0, 1) : depuis < ColosseMine.TIR_FIN ? 1 : Mth.clamp(1 - (depuis - ColosseMine.TIR_FIN) / 8, 0, 1);
            if (g.geste == ColosseMine.RAGE) charge = Mth.clamp((depuis - 34) / 22, 0, 1) * Mth.clamp(1 - (depuis - 70) / 20, 0, 1);
            force += charge * 0.5F;
            if (g.geste == ColosseMine.DORT) force = Integer.bitCount(bits) * 0.05F * (0.8F + 0.2F * Mth.sin(t * 0.18F));
            if (force > 0.02F) {   // un halo devant la poitrine
                VertexConsumer lueur = buffers.getBuffer(SibylleRenderer.RAI);
                SibylleRenderer.trait(lueur, coeur, devant, 0.75F + charge * 0.5F, force, 1, 0.52F, 0.10F);
                SibylleRenderer.trait(lueur, coeur, devant, 0.38F + charge * 0.25F, force, 1, 0.80F, 0.36F);
            }
            if (g.geste == ColosseMine.COEUR && depuis > ColosseMine.TIR && depuis < ColosseMine.TIR_FIN + 4 && g.bout != null) {
                Vec3 b = g.boutO.lerp(g.bout, partialTick).subtract(g.getPosition(partialTick));
                Vector3f fin = pose.last().pose().transformPosition(new Vector3f((float) b.x, (float) b.y, (float) b.z));
                float f = Math.min(1, (depuis - ColosseMine.TIR) / 4) * Mth.clamp((ColosseMine.TIR_FIN + 4 - depuis) / 4, 0, 1), large = (0.34F + 0.05F * Mth.sin(t * 1.9F)) * f;
                VertexConsumer rai = buffers.getBuffer(SibylleRenderer.RAI);
                SibylleRenderer.trait(rai, coeur, fin, large, f, 1, 0.96F, 0.72F);
                SibylleRenderer.trait(rai, coeur, fin, large * 2.1F, 0.75F * f, 1, 0.62F, 0.12F);
                SibylleRenderer.trait(rai, coeur, fin, large * 4, 0.30F * f, 1, 0.34F, 0.06F);
            }
        }
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    /** Chaque pierre tombe a son tour, roule un peu, et reste ou elle est. */
    private static void ecroule(Sculpture corps, Matrix4f[] m, Matrix3f[] r, float t, float creuse) {
        float[][] milieux = milieux(corps);
        for (int i = 0; i < m.length; i++) {
            float a = (i * 0.618F) % 1, tau = t - a * 7;
            if (tau <= 0) continue;
            float[] k = milieux[i];
            Vector3f o = m[i].transformPosition(new Vector3f(k[0], k[1], k[2]));
            float bas = k[3] + (a > 0.7F ? 3.5F : a > 0.4F ? 1.5F : 0), chute = 0.55F * tau * tau, y = Math.max(Math.min(o.y, bas), o.y - chute), pose = Math.min(tau, Mth.sqrt(Math.max(0, o.y - bas) / 0.55F) + 2), an = i * 2.4F;
            Quaternionf q = new Quaternionf().rotationAxis(pose * 0.055F * (a - 0.3F) * 2, Mth.cos(an), 0, Mth.sin(an));
            m[i] = new Matrix4f().translate(o.x + Mth.cos(an) * pose * 0.9F, y - creuse, o.z + Mth.sin(an) * pose * 0.9F).rotate(q).translate(-o.x, -o.y, -o.z).mul(m[i]);
            r[i] = new Matrix3f().rotate(q).mul(r[i]);
        }
    }
}
