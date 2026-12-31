package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ColosseDieu;
import net.lecailloue.onepiece.world.Offrande;
import net.lecailloue.onepiece.world.Travel;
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
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le colosse du dieu endormi : une quarantaine d'os tailles (tools/vege/titan.py). Il marche lourdement, d'un pied sur l'autre ; ses glands et ses papiers pendent droit. La fente de sa poitrine bat ; elle s'embrase
 * quand il est a genoux. Ses coups font sauter des pierres du sol, qu'on dessine ici ; mort, ses os tombent un par un.
 */
public class ColosseRenderer extends EntityRenderer<ColosseDieu> {
    private static final int LUEUR = 2, HALO = 8;
    /** Le chemin d'un cycle de marche, en blocs. */
    private static final float FOULEE = 5.4F;
    /** Le jeu assombrit les faces des creatures ; son marbre, lui, est clair au soleil. */
    private static final float CLAIR = 1.3F, ROC = 1.9F;
    /** Combien de facettes du quartier de roc suffisent pour une petite pierre. */
    private static final int PETITE = 40;

    private static Squelette S;

    public ColosseRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 2.4F;
    }

    @Override
    public ResourceLocation getTextureLocation(ColosseDieu c) { return TextureAtlas.LOCATION_BLOCKS; }

    private static void ajoute(float[] p, String nom, float x, float y, float z) { S.ajoute(p, nom, x, y, z); }

    /** Un pas pesant : la jambe se leve haut, le corps bascule sur celle qui porte, les bras balancent. */
    private static void marche(float[] p, float chemin, float a, float vite) {
        if (a <= 0) return;
        float w = chemin / FOULEE * Mth.TWO_PI, s = Mth.sin(w), c = Mth.cos(w), pd = Math.max(0, -c), pg = Math.max(0, c);
        ajoute(p, "cuisse_d", (-s * 24 - pd * 20) * a, 0, 0);
        ajoute(p, "cuisse_g", (s * 24 - pg * 20) * a, 0, 0);
        ajoute(p, "tibia_d", pd * 46 * a, 0, 0);
        ajoute(p, "tibia_g", pg * 46 * a, 0, 0);
        ajoute(p, "pied_d", (s * 22 - pd * 22) * a, 0, 0);
        ajoute(p, "pied_g", (-s * 22 - pg * 22) * a, 0, 0);
        ajoute(p, "jupe_d", jupe(-s * 24 - pd * 20) * a, 0, 0);
        ajoute(p, "jupe_g", jupe(s * 24 - pg * 20) * a, 0, 0);
        ajoute(p, "tablier", -Math.abs(s) * 7 * a, 0, 0);
        ajoute(p, "jupe_dos", Math.abs(s) * 7 * a, 0, 0);
        ajoute(p, "bassin", 2 * a, s * 5 * a, -c * 3.5F * a);
        ajoute(p, "torse", 3 * a * vite, -s * 11 * a, c * 5 * a);
        ajoute(p, "tete", 0, s * 6 * a, -c * 2 * a);
        ajoute(p, "bras_d", s * 18 * a, 0, 0);
        ajoute(p, "bras_g", -s * 18 * a, 0, 0);
        ajoute(p, "avant_d", (-8 + s * 6) * a, 0, 0);
        ajoute(p, "avant_g", (-8 - s * 6) * a, 0, 0);
        p[p.length - 1] -= (0.05F + Math.abs(s) * 0.17F) * a;
    }

    private static float jupe(float cuisse) { return cuisse * (cuisse < 0 ? 0.5F : 0.25F); }

    private static float[] pose(ColosseDieu g, float partialTick) {
        float t = g.tickCount + partialTick, depuis = t - g.debut, allure = Mth.lerp(partialTick, g.allureO, g.allure), chemin = Mth.lerp(partialTick, g.marcheO, g.marche);
        if (g.deathTime > 0) return S.geste("mort", g.deathTime + partialTick).clone();
        float[] p;
        switch (g.geste) {
            case ColosseDieu.EVEIL -> p = S.geste("eveil", depuis).clone();
            case ColosseDieu.POINGS -> p = S.geste("poings", depuis).clone();
            case ColosseDieu.FAILLE -> p = S.geste("frappe", depuis).clone();
            case ColosseDieu.SEISME -> p = S.geste("seisme", depuis).clone();
            case ColosseDieu.ROCHER -> p = S.geste("rocher", depuis).clone();
            case ColosseDieu.BOND -> p = S.geste("bond", depuis).clone();
            case ColosseDieu.LASSE -> {
                p = S.geste("lasse", depuis).clone();
                ajoute(p, "torse", Mth.sin(t * 0.13F) * 2.4F, 0, 0);
                ajoute(p, "tete", Mth.sin(t * 0.13F + 1) * 3, 0, 0);
            }
            case ColosseDieu.CHARGE -> {
                p = S.geste("charge", depuis).clone();
                float k = Squelette.doux((depuis - 12) / 4) * Squelette.doux((62 - depuis) / 6);
                float[] droit = S.pose("debout");
                for (int i = 0; i < S.os.size(); i++) if (S.os.get(i).nom().startsWith("cuisse") || S.os.get(i).nom().startsWith("tibia") || S.os.get(i).nom().startsWith("pied")) for (int j = 0; j < 3; j++) p[i * 3 + j] = Mth.lerp(k, p[i * 3 + j], droit[i * 3 + j]);
                p[p.length - 1] = Mth.lerp(k, p[p.length - 1], droit[p.length - 1]);
                marche(p, chemin, k, 1);
            }
            default -> {
                p = S.pose("debout").clone();
                marche(p, chemin, allure, 1);
            }
        }
        float souffle = g.geste == ColosseDieu.DEBOUT ? 1 : 0.3F;   // la pierre respire
        ajoute(p, "torse", Mth.sin(t * 0.06F) * 1.4F * souffle, 0, 0);
        ajoute(p, "bras_d", Mth.sin(t * 0.06F + 0.8F) * 1.3F * souffle, 0, -Mth.sin(t * 0.06F) * 1.1F * souffle);
        ajoute(p, "bras_g", Mth.sin(t * 0.06F + 0.8F) * 1.3F * souffle, 0, Mth.sin(t * 0.06F) * 1.1F * souffle);
        ajoute(p, "tete", Mth.sin(t * 0.06F + 2) * souffle, 0, 0);
        return p;
    }

    @Override
    public void render(ColosseDieu g, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (S == null) S = Squelette.lis("titan");
        float t = g.tickCount + partialTick, depuis = t - g.debut, yaw = Mth.rotLerp(partialTick, g.yBodyRotO, g.yBodyRot), mort = g.deathTime > 0 ? g.deathTime + partialTick : 0;
        float[] p = pose(g, partialTick);
        if (g.deathTime == 0 && g.geste != ColosseDieu.LASSE && g.geste != ColosseDieu.EVEIL) {
            float libre = g.geste == ColosseDieu.DEBOUT ? 1 : 0.35F;
            ajoute(p, "tete", Mth.clamp(Mth.lerp(partialTick, g.xRotO, g.getXRot()), -30, 35) * libre, -Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, g.yHeadRotO, g.yHeadRot) - yaw), -50, 50) * libre, 0);
        }
        float vie = mort > 0 ? 1 - Squelette.doux((mort - 36) / 22) : g.geste == ColosseDieu.EVEIL ? Squelette.doux((depuis - 66) / 18) : 1;
        boolean lasse = g.geste == ColosseDieu.LASSE;
        float pouls = 0.78F + 0.22F * Mth.sin(t * (lasse ? 0.7F : g.colere() ? 0.4F : 0.12F)), embrase = (lasse ? 1.15F : g.colere() ? 0.9F : 0.5F) * pouls;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        int rouge = g.deathTime > 0 ? OverlayTexture.NO_OVERLAY : LivingEntityRenderer.getOverlayCoords(g, 0), n = S.os.size(), jour = LightTexture.pack(Math.max(LightTexture.block(light), 4), LightTexture.sky(light));
        var atlas = Minecraft.getInstance().getTextureAtlas(TextureAtlas.LOCATION_BLOCKS);
        Matrix4f base = new Matrix4f(pose.last().pose());
        Matrix4f[] m = new Matrix4f[n], tours = new Matrix4f[n];
        int roche = -1, md = -1, mg = -1;
        float allure = Mth.lerp(partialTick, g.allureO, g.allure);
        for (int i = 0; i < n; i++) {
            Squelette.Os o = S.os.get(i);
            if (o.nom().equals("roche")) {
                roche = i;
                m[i] = base;
                tours[i] = new Matrix4f();
                continue;
            }
            if (o.nom().equals("doigts_d")) md = i;
            if (o.nom().equals("doigts_g")) mg = i;
            // meme ordre que tools/vege/atelier.rot : autour de z, puis x, puis y
            Quaternionf q = new Quaternionf().rotationY(p[i * 3 + 1] * Mth.DEG_TO_RAD).rotateX(p[i * 3] * Mth.DEG_TO_RAD).rotateZ(p[i * 3 + 2] * Mth.DEG_TO_RAD);
            if (S.pendent.contains(o.nom())) q = tours[o.parent()].getNormalizedRotation(new Quaternionf()).invert().rotateX((Mth.sin(t * 0.08F + i) * 3 + Mth.sin(t * 0.45F + i) * 9 * allure) * Mth.DEG_TO_RAD).rotateZ((Mth.sin(t * 0.067F + i * 2) * 3 + Mth.cos(t * 0.45F + i) * 5 * allure) * Mth.DEG_TO_RAD);
            m[i] = new Matrix4f(o.parent() < 0 ? base : m[o.parent()]).translate(o.o()[0], o.o()[1] + (o.parent() < 0 ? p[p.length - 1] : 0), o.o()[2] + (o.parent() < 0 ? S.avance(p) : 0)).rotate(q);
            tours[i] = (o.parent() < 0 ? new Matrix4f() : new Matrix4f(tours[o.parent()])).rotate(q);
        }
        Matrix4f[] vrais = m;
        if (mort > 58) {   // ses os se separent et tombent
            vrais = new Matrix4f[n];
            Matrix4f dedans = new Matrix4f(base).invert();
            for (int i = 0; i < n; i++) {
                float retard = (i * 7 % 13) * 1.1F, k = Math.max(0, mort - 58 - retard);
                Vector3f ici = dedans.transformPosition(m[i].transformPosition(new Vector3f()));
                float bas = Math.max(0, ici.y - 0.35F - (i % 4) * 0.12F), chute = Math.min(bas, 0.035F * k * k), roule = Math.min(1, k / 16) * Math.min(1, bas);
                Vector3f v = new Vector3f(ici.x * 0.35F * roule, -chute, ici.z * 0.35F * roule + 0.1F * roule);
                vrais[i] = new Matrix4f(base).translate(v).mul(new Matrix4f(dedans).mul(new Matrix4f(base).mul(new Matrix4f().translate(ici).rotateXYZ(roule * ((i * 5 % 7) - 3) * 0.3F, roule * ((i * 3 % 5) - 2) * 0.3F, roule * ((i * 11 % 9) - 4) * 0.25F).translate(new Vector3f(ici).negate())))).mul(new Matrix4f(dedans).mul(m[i]));
            }
        }
        Matrix3f normale = pose.last().normal();
        Vector3f v = new Vector3f();
        for (int passe = 0; passe < (vie > 0.05F ? 2 : 1); passe++) {
            // la matiere doit etre a l'ecran avant que la lumiere s'y ajoute (ce tampon-la, le jeu ne le vide sinon qu'a la fin)
            if (passe == 1 && buffers instanceof MultiBufferSource.BufferSource tout) tout.endBatch(RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS));
            VertexConsumer out = buffers.getBuffer(passe == 0 ? RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS) : RenderType.eyes(TextureAtlas.LOCATION_BLOCKS));
            for (int i = 0; i < n; i++) if (i != roche) {
                Squelette.Os o = S.os.get(i);
                TextureAtlasSprite[] im = images(atlas, o);
                for (int f = 0; f < o.images().length; f++) {
                    boolean lueur = (o.marques()[f] & LUEUR) != 0, halo = (o.marques()[f] & HALO) != 0;
                    if (passe == 1 ? !lueur : halo) continue;
                    float eclat = passe == 1 ? vie * embrase * (halo ? 0.75F : 0.6F) : lueur ? Mth.lerp(vie, 0.12F, 1) : CLAIR;
                    facette(out, vrais[i], tours[i], normale, o, f, im[o.images()[f]], eclat, lueur && vie > 0.4F ? LightTexture.FULL_BRIGHT : jour, rouge, lueur, v);
                }
            }
        }
        if (roche >= 0) pierres(g, S.os.get(roche), images(atlas, S.os.get(roche)), depuis, partialTick, yaw, base, normale, m, md, mg, buffers.getBuffer(RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS)), jour, pose);
        pose.popPose();
        super.render(g, entityYaw, partialTick, pose, buffers, light);
    }

    private static TextureAtlasSprite[] images(java.util.function.Function<ResourceLocation, TextureAtlasSprite> atlas, Squelette.Os o) {
        TextureAtlasSprite[] im = new TextureAtlasSprite[o.noms().length];
        for (int k = 0; k < im.length; k++) im[k] = atlas.apply(o.noms()[k]);
        return im;
    }

    private static void facette(VertexConsumer out, Matrix4f m, Matrix4f tour, Matrix3f normale, Squelette.Os o, int f, TextureAtlasSprite s, float eclat, int lu, int rouge, boolean lueur, Vector3f v) {
        float[] a = o.sommets();
        for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
            m.transformPosition(v.set(a[k], a[k + 1], a[k + 2]));
            float x = v.x, y = v.y, z = v.z;
            if (lueur) v.set(0, 1, 0);
            else tour.transformDirection(v.set(a[k + 8], a[k + 9], a[k + 10])).add(0, 0.35F, 0);   // un peu vers le ciel : ses flancs restent clairs
            normale.transform(v).normalize();
            out.addVertex(x, y, z).setColor(Math.min(1, a[k + 5] * eclat), Math.min(1, a[k + 6] * eclat), Math.min(1, a[k + 7] * eclat), 1).setUv(s.getU(a[k + 3]), s.getV(a[k + 4])).setOverlay(rouge).setLight(lu).setNormal(v.x, v.y, v.z);
        }
    }

    /** Le rocher dans ses mains, le rocher en vol, et les pierres que ses coups font sauter. */
    private static void pierres(ColosseDieu g, Squelette.Os o, TextureAtlasSprite[] im, float depuis, float partialTick, float yaw, Matrix4f base, Matrix3f normale, Matrix4f[] m, int md, int mg, VertexConsumer out, int jour, PoseStack pose) {
        if (g.deathTime > 0) return;
        if (g.geste == ColosseDieu.ROCHER && depuis > ColosseDieu.SAISIT - 2 && depuis < ColosseDieu.LANCE && md >= 0 && mg >= 0) {
            Vector3f a = m[md].transformPosition(new Vector3f(0, -0.4F, 0)), b = m[mg].transformPosition(new Vector3f(0, -0.4F, 0)), c = new Matrix4f(base).invert().transformPosition(a.add(b).mul(0.5F));
            float k = Squelette.doux((depuis - ColosseDieu.SAISIT + 2) / 5), haut = Squelette.doux((depuis - 26) / 12);
            c.y += -0.9F * (1 - k) + 1.0F * haut;
            pierre(out, base, normale, o, im, c.x, c.y, c.z, ROC * k, 0.3F, 0.2F, 0, o.images().length, jour);
        }
        if (g.vole) {
            Vec3 w = g.pierreO.lerp(g.pierre, partialTick).subtract(g.getPosition(partialTick)).yRot(yaw * Mth.DEG_TO_RAD);
            float t = g.tickCount + partialTick;
            pierre(out, base, normale, o, im, (float) w.x, (float) w.y, (float) w.z, ROC, t * 0.32F, t * 0.11F, t * 0.05F, o.images().length, jour);
        }
        if (g.geste == ColosseDieu.FAILLE) for (int r = g.colere() ? -1 : 0; r <= (g.colere() ? 1 : 0); r++) for (int i = 0; i < 16; i++) {
            float saut = saut(depuis - ColosseDieu.ABAT - i / (float) ColosseDieu.V_FAILLE, 16);
            if (saut <= 0) continue;
            float d = 3 + i, a = -r * 27 * Mth.DEG_TO_RAD;
            for (int k = 0; k < 2; k++) {
                float cote = (k * 2 - 1) * (0.35F + (i * 7 % 5) * 0.08F), x = Mth.sin(a) * d + Mth.cos(a) * cote, z = Mth.cos(a) * d - Mth.sin(a) * cote, h = (0.5F + (i * 3 + k * 5) % 4 * 0.22F) * (1 + i * 0.03F);
                pierre(out, base, normale, o, im, x, sol(g, x, z, yaw) - 0.55F + saut * h * 1.5F, z, 0.42F + h * 0.35F, (k * 2 - 1) * 0.5F * saut, i * 1.7F + k, 0.3F * saut, PETITE, jour);
            }
        }
        int coup = g.geste == ColosseDieu.SEISME ? ColosseDieu.ONDE : g.geste == ColosseDieu.BOND ? ColosseDieu.CHUTE : -1;
        if (coup > 0 && depuis > coup) for (int j = 0; j < 12; j++) {
            float r = 1.8F + j * 1.2F, saut = saut(depuis - coup - (r - 1.5F) / (float) ColosseDieu.V_ONDE, 9);
            if (saut <= 0) continue;
            for (int i = 0, k = 7 + j * 2; i < k; i++) {
                float a = i * Mth.TWO_PI / k + j * 0.7F, x = Mth.cos(a) * r, z = 3 + Mth.sin(a) * r;
                pierre(out, base, normale, o, im, x, sol(g, x, z, yaw) - 0.5F + saut * 0.8F, z, 0.38F + (i * 5 % 4) * 0.06F, a + saut, i * 2.1F, 0.4F * saut, PETITE, jour);
            }
        }
    }

    private static float saut(float t, float duree) { return t <= 0 || t >= duree ? 0 : Mth.sin(t / duree * Mth.PI); }

    /** La hauteur du sol, par rapport a ses pieds, a cet endroit de son repere. */
    private static float sol(ColosseDieu g, float x, float z, float yaw) {
        Vec3 w = new Vec3(x, 0, z).yRot(-yaw * Mth.DEG_TO_RAD).add(g.position());
        BlockPos.MutableBlockPos q = BlockPos.containing(w.x, g.getY() + 3, w.z).mutable();
        int n = 0;
        while (n++ < 9 && g.level().getBlockState(q).getCollisionShape(g.level(), q).isEmpty()) q.move(0, -1, 0);
        return n > 9 ? -20 : (float) (q.getY() + 1 - g.getY());
    }

    private static void pierre(VertexConsumer out, Matrix4f base, Matrix3f normale, Squelette.Os o, TextureAtlasSprite[] im, float x, float y, float z, float taille, float a, float b, float c, int nb, int jour) {
        Matrix4f tour = new Matrix4f().rotateXYZ(a, b, c), m = new Matrix4f(base).translate(x, y, z).mul(tour).scale(taille);
        Vector3f v = new Vector3f();
        for (int f = 0; f < Math.min(nb, o.images().length); f++) facette(out, m, tour, normale, o, f, im[o.images()[f]], CLAIR, jour, OverlayTexture.NO_OVERLAY, false, v);
    }

    /** Les yeux de la statue luisent tant que son colosse est debout. */
    static void yeux(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || mc.level == null || mc.level.dimension() != Travel.GRAND_LINE) return;
        Offrande.Plan plan = Offrande.plan();
        Vec3 cam = event.getCamera().getPosition();
        if (cam.distanceToSqr(Vec3.atCenterOf(plan.bassin())) > 90 * 90) return;
        ColosseDieu c = mc.level.getEntitiesOfClass(ColosseDieu.class, new AABB(plan.arene()).inflate(plan.rayon() + 24)).stream().findFirst().orElse(null);
        if (c == null) return;
        float part = event.getPartialTick().getGameTimeDeltaPartialTick(false), t = c.tickCount + part, a = c.deathTime > 0 ? 1 - Squelette.doux((c.deathTime + part) / 50) : Squelette.doux(t / 40);
        a *= 0.75F + 0.25F * Mth.sin(t * 0.09F);
        if (a < 0.02F) return;
        Matrix4f m = event.getPoseStack().last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer out = buffers.getBuffer(SibylleRenderer.RAI);
        Vec3 u = plan.cote(), w = plan.face(), v = w.cross(u).normalize();
        for (Vec3 o : plan.yeux()) for (int k = 0; k < 3; k++) {
            float l = new float[] {2.5F, 3.6F, 6}[k], h = new float[] {0.45F, 1.1F, 3.2F}[k], b = a * new float[] {1, 0.55F, 0.22F}[k];
            Vec3 q = o.add(w.scale(0.35 + k * 0.15)).subtract(cam);
            for (int e = 1; e >= -1; e -= 2) for (int s = -1; s <= 1; s += 2) {   // deux moities, chacune s'efface vers le coin de l'oeil
                Vec3 bout = q.add(u.scale(l * s));
                coin(out, m, q.add(v.scale(h * e)), 0, 0.1F, b);
                coin(out, m, q.subtract(v.scale(h * e)), 1, 0.1F, b);
                coin(out, m, bout.subtract(v.scale(h * 0.4 * e)), 1, 1, b);
                coin(out, m, bout.add(v.scale(h * 0.4 * e)), 0, 1, b);
            }
        }
        buffers.endBatch(SibylleRenderer.RAI);
    }

    private static void coin(VertexConsumer out, Matrix4f m, Vec3 p, float u, float v, float a) {
        Vector3f q = m.transformPosition(new Vector3f((float) p.x, (float) p.y, (float) p.z));
        SibylleRenderer.point(out, q.x, q.y, q.z, u, v, 0.30F * a, 0.95F * a, 0.90F * a);
    }
}
