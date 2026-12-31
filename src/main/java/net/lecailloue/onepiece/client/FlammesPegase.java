package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.world.Parvis;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/**
 * Le feu vert de l'homme pegase : des flammes de petits cubes (tools/vege/pegase.py), vingt images par tour. Entre deux images elles ondulent, pour couler sans a-coup.
 * Chacune se dessine deux fois : sa matiere, puis sa lumiere par-dessus.
 */
final class FlammesPegase {
    private static final int IMAGES = 20;
    static final RenderType MATIERE = RenderType.entityCutoutNoCull(TextureAtlas.LOCATION_BLOCKS), LUMIERE = RenderType.eyes(TextureAtlas.LOCATION_BLOCKS);

    private static Squelette S;
    private static final Map<String, Squelette.Os[]> FLAMMES = new HashMap<>();
    private static Squelette.Os[] cubes;

    private static Squelette lit() {
        if (S != null) return S;
        S = Squelette.lis("pf");
        cubes = new Squelette.Os[7];
        for (int i = 0; i < 7; i++) cubes[i] = S.os.get(S.rang("cube_" + i));
        return S;
    }

    private static Squelette.Os image(String nom, int i) {
        return FLAMMES.computeIfAbsent(nom, n -> {
            Squelette.Os[] l = new Squelette.Os[IMAGES];
            for (int k = 0; k < IMAGES; k++) l[k] = lit().os.get(lit().rang(n + "_" + k));
            return l;
        })[Math.floorMod(i, IMAGES)];
    }

    static Squelette.Os plume() { return lit().os.get(lit().rang("plume")); }

    static TextureAtlasSprite[] sprites(Squelette.Os o) {
        var atlas = Minecraft.getInstance().getTextureAtlas(TextureAtlas.LOCATION_BLOCKS);
        TextureAtlasSprite[] im = new TextureAtlasSprite[o.noms().length];
        for (int k = 0; k < im.length; k++) im[k] = atlas.apply(o.noms()[k]);
        return im;
    }

    /** Une flamme, droite dans le repere m. vite : images par tick ; couche : de combien son haut part en arriere ; eclat : sa force dans cette passe (la lumiere s'ajoute : 0.3 suffit). */
    static void flamme(VertexConsumer out, Matrix4f m, String nom, float t, float phase, float vite, float couche, float eclat) {
        Squelette.Os o = image(nom, (int) Math.floor(t * vite + phase * IMAGES));
        TextureAtlasSprite[] im = sprites(o);
        float[] a = o.sommets();
        Vector3f v = new Vector3f();
        for (int f = 0; f < o.images().length; f++) {
            TextureAtlasSprite s = im[o.images()[f]];
            for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
                float y = a[k + 1], h = Math.max(0, y), w = t * 0.34F + phase * 6.28F;
                v.set(a[k] + Mth.sin(w - y * 3.4F) * 0.085F * h, y + Mth.sin(w * 1.3F + a[k] * 5) * 0.05F * h, a[k + 2] + Mth.cos(w * 0.8F - y * 2.9F) * 0.07F * h - couche * h * (0.6F + h * 0.4F));
                m.transformPosition(v);
                sommet(out, v, a, k, s, eclat, OverlayTexture.NO_OVERLAY);
            }
        }
    }

    /** Un petit cube de feu ; teinte : 0 le plus sombre, 6 presque blanc. */
    static void cube(VertexConsumer out, Matrix4f m, float x, float y, float z, float cote, float tour, int teinte, float eclat) {
        lit();
        Squelette.Os o = cubes[Mth.clamp(teinte, 0, 6)];
        TextureAtlasSprite[] im = sprites(o);
        float[] a = o.sommets();
        float s = cote * 16, cos = Mth.cos(tour), sin = Mth.sin(tour);
        Vector3f v = new Vector3f();
        for (int f = 0; f < o.images().length; f++) for (int c = 0, k = f * 44; c < 4; c++, k += 11) {
            float p = a[k] * s, q = a[k + 2] * s;
            m.transformPosition(v.set(x + p * cos - q * sin, y + a[k + 1] * s, z + p * sin + q * cos));
            sommet(out, v, a, k, im[o.images()[f]], eclat, OverlayTexture.NO_OVERLAY);
        }
    }

    private static void sommet(VertexConsumer out, Vector3f v, float[] a, int k, TextureAtlasSprite s, float eclat, int dessus) {
        out.addVertex(v.x, v.y, v.z).setColor(Math.min(1, eclat), Math.min(1, eclat), Math.min(1, eclat), 1).setUv(s.getU(a[k + 3]), s.getV(a[k + 4])).setOverlay(dessus).setLight(LightTexture.FULL_BRIGHT).setNormal(0, 1, 0);
    }

    /** Un nombre toujours le meme, entre 0 et 1. */
    static float hasard(int a, int b) {
        int h = a * 374761393 + b * 668265263;
        h = (h ^ h >>> 13) * 1274126177;
        return ((h ^ h >>> 16) & 0xFFFF) / 65536F;
    }

    /** Les flammes des quatre braseros du parvis ; elles s'etirent quand il arrive. */
    static void braseros(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.level == null || mc.level.dimension() != Travel.GRAND_LINE) return;
        Parvis.Plan plan = Parvis.plan();
        Vec3 cam = event.getCamera().getPosition();
        if (cam.distanceToSqr(Vec3.atCenterOf(plan.centre())) > 110 * 110) return;
        float t = mc.level.getGameTime() % 24000 + event.getPartialTick().getGameTimeDeltaPartialTick(false);
        var buffers = mc.renderBuffers().bufferSource();
        for (int passe = 0; passe < 2; passe++) {
            VertexConsumer out = null;
            for (int i = 0; i < plan.feux().length; i++) {
                BlockPos f = plan.feux()[i];
                if (!Parvis.brule(mc.level.getBlockState(f))) continue;
                if (out == null) out = buffers.getBuffer(passe == 0 ? MATIERE : LUMIERE);
                Matrix4f m = new Matrix4f(event.getPoseStack().last().pose()).translate((float) (f.getX() + 0.5 - cam.x), (float) (f.getY() + 1.12 - cam.y), (float) (f.getZ() + 0.5 - cam.z)).scale(1.25F);
                flamme(out, m, "brasier", t, i * 0.27F, 0.7F, 0, passe == 0 ? 1 : 0.28F);
                braises(out, m, t, i * 31, 5, 0.9F, passe == 0 ? 1 : 0.3F);
            }
            if (out != null) buffers.endBatch(passe == 0 ? MATIERE : LUMIERE);
        }
    }

    /** Quelques cubes qui montent d'un foyer et s'eteignent. */
    static void braises(VertexConsumer out, Matrix4f m, float t, int graine, int nb, float haut, float eclat) {
        for (int k = 0; k < nb; k++) {
            float duree = 22 + hasard(graine, k) * 18, f = t / duree + hasard(graine + 7, k), tour = Mth.floor(f), u = f - tour;
            float x = (hasard(graine + k, (int) tour) - 0.5F) * 0.7F, z = (hasard(graine + k, (int) tour + 91) - 0.5F) * 0.7F;
            cube(out, m, x + Mth.sin(u * 5 + k) * 0.12F, 0.5F + u * haut * 1.6F, z + Mth.cos(u * 4 + k) * 0.12F, 0.085F * (1 - u * u), u * 4 + k, 5 - (int) (u * 5), eclat);
        }
    }

    private FlammesPegase() {}
}
