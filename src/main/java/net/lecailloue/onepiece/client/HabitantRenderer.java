package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.Habitant;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.Map;

/**
 * Les habitants, sculptes os par os (tools/habitants.py) : le bassin et sa jupe, le torse, la tete, les bras en deux morceaux, les jambes. Chacun a sa pose (un panier au bras, un maillet leve) ; par-dessus, il marche, respire, regarde, s'incline.
 * De loin, on ne dessine plus que ses grandes facettes ; et jamais celles qui tournent le dos.
 */
public class HabitantRenderer extends EntityRenderer<Habitant> {
    private static final int BASSIN = 0, TORSE = 1, TETE = 2, BRAS_D = 3, BRAS_G = 4, AVANT_D = 5, AVANT_G = 6, JAMBE_D = 7, JAMBE_G = 8, OS = 9;
    /** Une unite de l'atelier : soixante-quatre du talon au sommet du crane. */
    private static final float UNITE = 0.0288F;
    /** Combien balance leur bras droit, quand ce n'est pas vingt degres : une cape, un cadre, un ciseau l'en empechent. */
    private static final Map<String, Float> BALANCE = Map.ofEntries(Map.entry("architecte", 3F), Map.entry("papetier", 6F), Map.entry("sculptrice", 9F), Map.entry("capitaine", 4F), Map.entry("pretresse", 1F), Map.entry("dame", 8F), Map.entry("servante", 10F),
            Map.entry("astronome", 6F), Map.entry("a_capitaine", 7F), Map.entry("a_ancien", 3F), Map.entry("a_grandmere", 3F), Map.entry("a_guerriere", 12F), Map.entry("a_archere", 10F), Map.entry("a_vieux_marin", 5F), Map.entry("a_marin", 9F),
            Map.entry("p_sabreur", 26F), Map.entry("p_lame", 12F), Map.entry("p_brute", 22F), Map.entry("a_mineur", 12F), Map.entry("a_messager", 14F), Map.entry("a_pecheur", 14F));
    /** Ceux qui, a leur poste, donnent quelques coups d'outil. */
    private static final java.util.Set<String> FRAPPE = java.util.Set.of("forgeron", "charpentier", "menuisier", "sculptrice", "a_forgeron", "a_charpentier");

    /** Un os : son parent, son pivot dans le sien, sa pose, ses facettes de la plus grande a la plus petite, et combien il en reste a mi-distance puis au loin. */
    private record Os(int parent, float[] o, float[] pose, float[] places, float[] images, float[] normales, int[] combien) {}

    private record Modele(Os[] os, RenderType matiere, float balance, boolean porte, boolean frappe, float tourne) {}

    /** Dans un cadre (client/DialogueScreen) : de tout pres, et sans perspective. */
    static boolean portrait;

    private static final Modele[] MODELES = new Modele[Habitant.METIERS.length];

    public HabitantRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.45F;
    }

    private static ResourceLocation image(String nom) { return OnePieceMod.id("textures/entity/habitants/" + nom + ".png"); }

    @Override
    public ResourceLocation getTextureLocation(Habitant h) { return image(h.nom()); }

    private static Modele modele(int metier) {
        if (MODELES[metier] != null) return MODELES[metier];
        String nom = Habitant.METIERS[metier];
        try (var in = new DataInputStream(new BufferedInputStream(HabitantRenderer.class.getResourceAsStream("/assets/onepiecemod/habitants/" + nom + ".bin"), 1 << 16))) {
            Os[] os = new Os[OS];
            for (int i = 0; i < OS; i++) {
                int parent = in.readByte();
                float[] o = {in.readFloat(), in.readFloat(), in.readFloat()}, p = {in.readFloat(), in.readFloat(), in.readFloat()};
                int n = in.readUnsignedShort();
                int[] combien = {n, in.readUnsignedShort(), in.readUnsignedShort()};
                float[] places = new float[n * 12], images = new float[n * 8], normales = new float[n * 3];
                for (int q = 0; q < n; q++) {
                    for (int v = 0; v < 4; v++) {
                        for (int k = 0; k < 3; k++) places[q * 12 + v * 3 + k] = in.readShort() / 256F;
                        for (int k = 0; k < 2; k++) images[q * 8 + v * 2 + k] = in.readUnsignedShort() / 65535F;
                    }
                    for (int k = 0; k < 3; k++) normales[q * 3 + k] = in.readByte() / 127F;
                }
                os[i] = new Os(parent, o, p, places, images, normales, combien);
            }
            ResourceLocation image = image(nom);
            Minecraft.getInstance().getTextureManager().register(image, new TextureReduite(image));
            boolean deuxMains = os[AVANT_D].pose[0] < -25;
            return MODELES[metier] = new Modele(os, RenderType.entityCutoutNoCull(image), deuxMains ? 2 : BALANCE.getOrDefault(nom, 20F), os[AVANT_G].pose[0] < -30, FRAPPE.contains(nom), nom.equals("pretresse") ? 18 : 52);
        } catch (IOException | NullPointerException e) {
            throw new IllegalStateException("habitants/" + nom + ".bin illisible", e);
        }
    }

    // ------------------------------------------------------------------ sa pose

    /** Trois angles par os (autour de x, y, z), puis de combien le bassin monte. */
    private static float[] pose(Modele m, Habitant h, float partialTick, float corps) {
        float[] p = new float[OS * 3 + 1];
        for (int i = 0; i < OS; i++) System.arraycopy(m.os[i].pose, 0, p, i * 3, 3);
        float t = h.tickCount + partialTick + h.getId() * 37 % 1000, pas = h.walkAnimation.position(partialTick) * 0.75F, a = h.isAlive() ? Math.min(1, h.walkAnimation.speed(partialTick) * 1.9F) : 0, sin = Mth.sin(pas), cos = Mth.cos(pas);
        // il marche : les jambes sous la jupe, le bras libre a contretemps, les epaules qui tournent un peu
        p[JAMBE_D * 3] += cos * 25 * a;
        p[JAMBE_G * 3] -= cos * 25 * a;
        p[BRAS_D * 3] -= cos * m.balance * a;
        p[AVANT_D * 3] -= (1 - cos) * m.balance * 0.35F * a;
        p[BRAS_G * 3] += cos * (m.porte ? 2.5F : m.balance) * a;
        if (!m.porte) p[AVANT_G * 3] -= (1 + cos) * m.balance * 0.35F * a;
        p[TORSE * 3] += 2.5F * a;
        p[TORSE * 3 + 1] += cos * 3.5F * a;
        p[BASSIN * 3 + 2] += sin * 1.4F * a;
        p[TORSE * 3 + 2] -= sin * 1.8F * a;
        p[OS * 3] = -Math.abs(cos) * 0.7F * a;
        // il respire
        float o = Mth.sin(t * 0.07F), calme = 1 - a;
        p[TORSE * 3] += o * 0.7F * calme;
        p[BRAS_D * 3 + 2] -= (0.5F + o * 0.5F) * 1.3F * calme;
        p[BRAS_G * 3 + 2] += (0.5F + o * 0.5F) * (m.porte ? 0.4F : 1.3F) * calme;
        p[AVANT_G * 3] += Mth.sin(t * 0.07F - 0.8F) * (m.porte ? 1.2F : 0.6F) * calme;
        // de temps en temps, trois coups d'outil
        if (m.frappe && a < 0.05F && h.salue == 0) {
            float f = t % 260;
            if (f < 72) p[AVANT_G * 3] += (float) (Math.pow(Math.abs(Math.sin(f / 24 * Math.PI)), 1.6) * -20 + Math.max(0, Math.sin(f / 12 * Math.PI)) * 14);
        }
        if (h.joue() && a < 0.05F && h.salue == 0) {   // le musicien gratte ses cordes et bat la mesure
            p[AVANT_D * 3] += Mth.sin(t * 1.05F) * 7;
            p[AVANT_D * 3 + 1] += Mth.cos(t * 1.05F) * 4;
            p[TORSE * 3 + 2] += Mth.sin(t * 0.26F) * 2.2F;
            p[TETE * 3 + 2] += Mth.sin(t * 0.26F) * 4;
        }
        // sa tete suit son regard, son buste un peu aussi
        float y = -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, h.yHeadRotO, h.yHeadRot) - corps), -m.tourne, m.tourne), x = Mth.clamp(Mth.lerp(partialTick, h.xRotO, h.getXRot()), -25, 28);
        p[TORSE * 3 + 1] += y * 0.12F;
        p[TETE * 3 + 1] += y * 0.88F;
        p[TETE * 3] += x * 0.8F;
        if (h instanceof net.lecailloue.onepiece.Pirate) {   // il arme son coup, et il frappe ; lance sur quelqu'un, il se penche
            float f = h.getAttackAnim(partialTick);
            if (f > 0) {
                float leve = Squelette.doux(Math.min(1, f / 0.3F)) * (1 - Squelette.doux(Mth.clamp((f - 0.3F) / 0.25F, 0, 1))), abat = Squelette.doux(Mth.clamp((f - 0.3F) / 0.25F, 0, 1)) * (1 - Squelette.doux(Mth.clamp((f - 0.6F) / 0.4F, 0, 1)));
                p[BRAS_G * 3] += -75 * leve - 35 * abat;
                p[AVANT_G * 3] += 15 * leve + 40 * abat;
                p[TORSE * 3 + 1] += 18 * leve - 24 * abat;
                p[TORSE * 3] += -6 * leve + 14 * abat;
            }
            p[TORSE * 3] += 5 * a;
        }
        if (h.salue > 0) {   // il s'incline
            float f = Squelette.doux(Math.min(h.salue - partialTick, Habitant.SALUT - h.salue + partialTick) / 8);
            p[TORSE * 3] += 15 * f;
            p[TETE * 3] += 12 * f;
        }
        return p;
    }

    // ------------------------------------------------------------------ le dessin

    @Override
    public void render(Habitant h, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (!h.isInvisible()) {
            Modele m = modele(h.metier());
            float corps = Mth.rotLerp(partialTick, h.yBodyRotO, h.yBodyRot);
            float[] p = pose(m, h, partialTick, corps);
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(-corps));
            if (h.deathTime > 0) pose.mulPose(Axis.ZP.rotationDegrees(Math.min(1, Mth.sqrt((h.deathTime + partialTick - 1) / 20F * 1.6F)) * 90));
            boolean ombre = Glow.shadow();
            Matrix4f ici = pose.last().pose();
            float loin = ici.m30() * ici.m30() + ici.m31() * ici.m31() + ici.m32() * ici.m32();
            int detail = portrait ? 0 : ombre ? 1 : loin < 15 * 15 ? 0 : loin < 34 * 34 ? 1 : 2;
            dessine(m, p, pose.last(), buffers.getBuffer(m.matiere), light, LivingEntityRenderer.getOverlayCoords(h, 0), detail, !ombre && !portrait);
            pose.popPose();
            if (!portrait) QueteClient.signe(h, partialTick, pose, buffers, entityRenderDispatcher.cameraOrientation());
        }
        super.render(h, entityYaw, partialTick, pose, buffers, light);
    }

    private static void dessine(Modele m, float[] p, PoseStack.Pose pose, VertexConsumer out, int light, int overlay, int detail, boolean face) {
        Matrix4f[] la = new Matrix4f[OS];
        Matrix3f[] tour = new Matrix3f[OS];
        for (int i = 0; i < OS; i++) {
            Os o = m.os[i];
            // meme ordre que l'atelier : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            la[i] = (o.parent < 0 ? new Matrix4f(pose.pose()).scale(UNITE) : new Matrix4f(la[o.parent])).translate(o.o[0], o.o[1] + (o.parent < 0 ? p[OS * 3] : 0), o.o[2]).rotate(q);
            tour[i] = (o.parent < 0 ? new Matrix3f(pose.normal()) : new Matrix3f(tour[o.parent])).rotate(q);
        }
        Matrix3f n = pose.normal();
        float hx = n.m10() * 0.35F, hy = n.m11() * 0.35F, hz = n.m12() * 0.35F;   // un peu vers le ciel : les flancs restent clairs
        for (int i = 0; i < OS; i++) {
            Os o = m.os[i];
            Matrix4f a = la[i];
            Matrix3f r = tour[i];
            float a0 = a.m00(), a1 = a.m01(), a2 = a.m02(), b0 = a.m10(), b1 = a.m11(), b2 = a.m12(), c0 = a.m20(), c1 = a.m21(), c2 = a.m22(), d0 = a.m30(), d1 = a.m31(), d2 = a.m32();
            float[] v = o.places, u = o.images, w = o.normales;
            for (int q = 0, total = o.combien[detail]; q < total; q++) {
                float x = w[q * 3], y = w[q * 3 + 1], z = w[q * 3 + 2], nx = r.m00() * x + r.m10() * y + r.m20() * z, ny = r.m01() * x + r.m11() * y + r.m21() * z, nz = r.m02() * x + r.m12() * y + r.m22() * z;
                int k = q * 12;
                float px = a0 * v[k] + b0 * v[k + 1] + c0 * v[k + 2] + d0, py = a1 * v[k] + b1 * v[k + 1] + c1 * v[k + 2] + d1, pz = a2 * v[k] + b2 * v[k + 1] + c2 * v[k + 2] + d2;
                if (face && nx * px + ny * py + nz * pz > 0.004F) continue;   // elle nous tourne le dos
                nx += hx;
                ny += hy;
                nz += hz;
                float l = Mth.invSqrt(nx * nx + ny * ny + nz * nz);
                nx *= l;
                ny *= l;
                nz *= l;
                out.addVertex(px, py, pz, -1, u[q * 8], u[q * 8 + 1], overlay, light, nx, ny, nz);
                for (int c = 1; c < 4; c++) {
                    k += 3;
                    out.addVertex(a0 * v[k] + b0 * v[k + 1] + c0 * v[k + 2] + d0, a1 * v[k] + b1 * v[k + 1] + c1 * v[k + 2] + d1, a2 * v[k] + b2 * v[k + 1] + c2 * v[k + 2] + d2, -1, u[q * 8 + c * 2], u[q * 8 + c * 2 + 1], overlay, light, nx, ny, nz);
                }
            }
        }
    }
}
