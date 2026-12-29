package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.Oiseau;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.HashMap;
import java.util.Map;

/** Dessine les oiseaux et les papillons : des morceaux a facettes (assets/onepiecemod/betes, ecrits par tools/vege/betes.py) qui pivotent autour de leur attache. */
public class OiseauRenderer extends EntityRenderer<Oiseau> {
    /** Un morceau : son attache, puis par facette douze coordonnees, trois couleurs et une normale. */
    private record Morceau(float x, float y, float z, float[] p, int[] rgb, float[] n) {}

    private static final Map<String, Map<String, Morceau>> MODELES = new HashMap<>();
    private static final String[] PAPILLONS = {"papillon_monarque", "papillon_azur", "papillon_blanc"};

    public OiseauRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.15F;
    }

    private static Map<String, Morceau> lit(String nom) {
        Map<String, Morceau> parts = new HashMap<>();
        try (var file = OiseauRenderer.class.getResourceAsStream("/assets/onepiecemod/betes/" + nom + ".bin"); var in = new DataInputStream(new BufferedInputStream(file))) {
            for (int k = in.readInt(); k > 0; k--) {
                String cle = in.readUTF();
                float x = in.readFloat(), y = in.readFloat(), z = in.readFloat();
                int q = in.readInt();
                Morceau m = new Morceau(x, y, z, new float[q * 12], new int[q], new float[q * 3]);
                for (int i = 0; i < q; i++) {
                    for (int j = 0; j < 12; j++) m.p[i * 12 + j] = in.readFloat();
                    m.rgb[i] = in.readUnsignedByte() << 16 | in.readUnsignedByte() << 8 | in.readUnsignedByte();
                    for (int j = 0; j < 3; j++) m.n[i * 3 + j] = in.readByte() / 127F;
                }
                parts.put(cle, m);
            }
        } catch (IOException e) {
            throw new UncheckedIOException(nom, e);
        }
        return parts;
    }

    @Override
    public void render(Oiseau o, float yaw, float t, PoseStack pose, MultiBufferSource buffers, int light) {
        String nom = o.kind() == Oiseau.Kind.PAPILLON ? PAPILLONS[Math.floorMod(o.robe(), 3)] : o.kind().id.substring("oiseau_".length());
        Map<String, Morceau> m = MODELES.computeIfAbsent(nom, OiseauRenderer::lit);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        int overlay = LivingEntityRenderer.getOverlayCoords(o, 0);
        float vol = Mth.lerp(t, o.volO, o.vol), penche = Mth.lerp(t, o.pencheO, o.penche), bec = Mth.lerp(t, o.becO, o.bec), age = o.tickCount + t;
        float mort = o.deathTime > 0 ? Math.min(1, (o.deathTime + t) / 12F) : 0;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-(o.kind() == Oiseau.Kind.GRUE ? Mth.rotLerp(t, o.yBodyRotO, o.yBodyRot) : Mth.rotLerp(t, o.yRotO, o.getYRot()))));
        if (mort > 0) pose.mulPose(Axis.ZP.rotationDegrees(mort * 88));
        float u = o.kind() == Oiseau.Kind.GRUE ? 1 / 16F : o.kind() == Oiseau.Kind.PAPILLON ? 0.055F : 0.062F;
        if (o.enVol()) {
            float milieu = o.getBbHeight() / 2;
            pose.translate(0, milieu, 0);
            pose.mulPose(Axis.XP.rotationDegrees(Mth.clamp(Mth.lerp(t, o.xRotO, o.getXRot()), -40, 40) * (o.kind() == Oiseau.Kind.PAPILLON ? 0.2F : 0.8F)));
            pose.mulPose(Axis.ZP.rotationDegrees(penche));
            pose.translate(0, -milieu, 0);
        }
        pose.scale(u, u, u);
        dessine(m.get("corps"), pose, out, light, overlay);
        switch (o.kind()) {
            case MOUETTE -> {
                tourne(m.get("tete"), pose, out, light, overlay, o.enVol() ? 0 : 7 * Mth.sin(age * 0.05F + o.getId()), o.enVol() ? 0 : 26 * palier(age * 0.021F + o.getId()), 0);
                if (o.enVol()) ailes(m, pose, out, light, overlay, 5 + 30 * Mth.sin(vol), -13 - 24 * Mth.sin(vol - 0.9F));
                else {
                    dessine(m.get("replie"), pose, out, light, overlay);
                    dessine(m.get("pattes"), pose, out, light, overlay);
                }
            }
            case HIRONDELLE -> ailes(m, pose, out, light, overlay, 8 + 38 * Mth.sin(vol), -6 - 22 * Mth.sin(vol - 0.8F));
            case GRUE -> {
                float pas = o.walkAnimation.position(t) * 0.9F, force = Math.min(1, o.walkAnimation.speed(t) * 1.6F);
                tourne(m.get("patte_g"), pose, out, light, overlay, 34 * force * Mth.sin(pas), 0, 0);
                tourne(m.get("patte_d"), pose, out, light, overlay, -34 * force * Mth.sin(pas), 0, 0);
                float coup = bec * (104 + 9 * Mth.sin(age * 0.55F)), tete = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(t, o.yHeadRotO, o.yHeadRot) - Mth.rotLerp(t, o.yBodyRotO, o.yBodyRot)), -60, 60);
                tourne(m.get("cou"), pose, out, light, overlay, coup + 3 * force * Mth.sin(pas * 2) + 2 * Mth.sin(age * 0.06F), -tete * (1 - bec), 0);
            }
            default -> {
                float a = o.enVol() ? 34 + 44 * Mth.sin(vol) : 52 + 28 * Mth.sin(vol);
                tourne(m.get("aile_g"), pose, out, light, overlay, 0, 0, a);
                tourne(m.get("aile_d"), pose, out, light, overlay, 0, 0, -a);
            }
        }
        pose.popPose();
        super.render(o, yaw, t, pose, buffers, light);
    }

    /** Un regard qui se pose a gauche, puis a droite, sans balancer sans cesse. */
    private static float palier(float x) { return Mth.clamp(Mth.sin(x) * 2.4F, -1, 1); }

    private static void ailes(Map<String, Morceau> m, PoseStack pose, VertexConsumer out, int light, int overlay, float dedans, float bout) {
        for (int c = 0; c < 2; c++) {
            Morceau a = m.get(c == 0 ? "aile_g" : "aile_d"), b = m.get(c == 0 ? "bout_g" : "bout_d");
            float s = c == 0 ? 1 : -1;
            pose.pushPose();
            autour(a, pose, 0, 0, s * dedans);
            dessine(a, pose, out, light, overlay);
            autour(b, pose, 0, 0, s * bout);
            dessine(b, pose, out, light, overlay);
            pose.popPose();
        }
    }

    private static void autour(Morceau m, PoseStack pose, float rx, float ry, float rz) {
        pose.translate(m.x, m.y, m.z);
        if (ry != 0) pose.mulPose(Axis.YP.rotationDegrees(ry));
        if (rx != 0) pose.mulPose(Axis.XP.rotationDegrees(rx));
        if (rz != 0) pose.mulPose(Axis.ZP.rotationDegrees(rz));
        pose.translate(-m.x, -m.y, -m.z);
    }

    private static void tourne(Morceau m, PoseStack pose, VertexConsumer out, int light, int overlay, float rx, float ry, float rz) {
        pose.pushPose();
        autour(m, pose, rx, ry, rz);
        dessine(m, pose, out, light, overlay);
        pose.popPose();
    }

    private static void dessine(Morceau m, PoseStack pose, VertexConsumer out, int light, int overlay) {
        PoseStack.Pose last = pose.last();
        for (int i = 0; i < m.rgb.length; i++) {
            int c = m.rgb[i];
            for (int k = 0; k < 4; k++) {
                int b = i * 12 + k * 3;
                out.addVertex(last, m.p[b], m.p[b + 1], m.p[b + 2]).setColor(c >> 16 & 255, c >> 8 & 255, c & 255, 255).setUv(0.5F, 0.5F).setOverlay(overlay).setLight(light)
                        .setNormal(last, m.n[i * 3], m.n[i * 3 + 1], m.n[i * 3 + 2]);
            }
        }
    }

    @Override
    public ResourceLocation getTextureLocation(Oiseau o) { return Shapes.PLAIN; }
}
