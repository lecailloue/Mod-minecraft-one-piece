package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

/** De vraies formes 3D (courbes, pointues, lisses), dessinees triangle par triangle. */
public final class Shapes {
    /** Texture unie : la couleur vient des sommets. */
    public static final ResourceLocation PLAIN = OnePieceMod.id("textures/entity/plain.png");

    static final ResourceLocation MOCHI = block("mochi_block");
    static final ResourceLocation HAKI = block("mochi_haki_block");
    static final ResourceLocation STEEL = block("blade_block");
    static final ResourceLocation EDGE = block("blade_edge_block");
    static final ResourceLocation SCRAP = block("scrap_block");
    static final ResourceLocation IRON = block("scrap_dark_block");
    static final ResourceLocation DARK = block("dark_block");

    private static ResourceLocation block(String name) { return OnePieceMod.id("textures/block/" + name + ".png"); }

    private static void emit(Mesh mesh, PoseStack.Pose pose, VertexConsumer consumer, int light, int argb) {
        float[] d = mesh.data;
        for (int i = 0; i < d.length; i += 24) {
            // les buffers attendent des quadrilateres : le dernier sommet est repete
            for (int k = 0; k < 4; k++) {
                int c = i + Math.min(k, 2) * 8;
                vertex(consumer, pose, d[c], d[c + 1], d[c + 2], argb, d[c + 6], d[c + 7], light, d[c + 3], d[c + 4], d[c + 5]);
            }
        }
    }

    /** Un objet solide, eclaire comme le reste du monde. */
    static void solid(Mesh mesh, PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light) {
        tinted(mesh, pose, buffers, texture, light, 0xFFFFFFFF);
    }

    static void tinted(Mesh mesh, PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light, int argb) {
        emit(mesh, pose.last(), buffers.getBuffer(RenderType.entityCutoutNoCull(texture)), light, argb);
    }

    /** De la glace : la texture laisse voir au travers. */
    static void glass(Mesh mesh, PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light, int argb) {
        emit(mesh, pose.last(), buffers.getBuffer(RenderType.entityTranslucent(texture)), light, argb);
    }

    /** Lumiere, flammes, tenebres : la couleur ne depend pas de l'eclairage, l'alpha rend transparent. */
    static void shine(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int argb) {
        emit(mesh, pose.last(), glow(buffers), LightTexture.FULL_BRIGHT, argb);
    }

    /** Comme "shine", sans aucune ombre : la normale regarde toujours le ciel. Pour la foudre. */
    static void bright(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int argb) {
        VertexConsumer consumer = glow(buffers);
        float[] d = mesh.data;
        for (int i = 0; i < d.length; i += 24) {
            for (int k = 0; k < 4; k++) {
                int c = i + Math.min(k, 2) * 8;
                consumer.addVertex(pose.last(), d[c], d[c + 1], d[c + 2])
                        .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, argb >>> 24)
                        .setUv(d[c + 6], d[c + 7]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT)
                        .setNormal(0, 1, 0);
            }
        }
    }

    /** De l'or : solide, mais dont les ombres sont adoucies (les normales sont relevees vers le ciel). */
    static void gleam(Mesh mesh, PoseStack pose, MultiBufferSource buffers, ResourceLocation texture, int light, int argb) {
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(texture));
        float[] d = mesh.data;
        Vector3f n = new Vector3f();
        for (int i = 0; i < d.length; i += 24) {
            for (int k = 0; k < 4; k++) {
                int c = i + Math.min(k, 2) * 8;
                pose.last().normal().transform(d[c + 3], d[c + 4], d[c + 5], n).normalize().add(0, 0.9F, 0).normalize();
                consumer.addVertex(pose.last(), d[c], d[c + 1], d[c + 2])
                        .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, argb >>> 24)
                        .setUv(d[c + 6], d[c + 7]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                        .setNormal(n.x, n.y, n.z);
            }
        }
    }

    /** Surface lumineuse, qui garde sa couleur meme sur un ciel clair. */
    static VertexConsumer glow(MultiBufferSource buffers) {
        return buffers.getBuffer(RenderType.entityTranslucentEmissive(PLAIN));
    }

    static void vertex(VertexConsumer consumer, PoseStack.Pose pose, float x, float y, float z, int argb,
                       float u, float v, int light, float nx, float ny, float nz) {
        consumer.addVertex(pose, x, y, z)
                .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, argb >>> 24)
                .setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose, nx, ny, nz);
    }

    private static void corner(VertexConsumer consumer, PoseStack.Pose pose, Vector3f p, int argb) {
        vertex(consumer, pose, p.x, p.y, p.z, argb, 0.5F, 0.5F, LightTexture.FULL_BRIGHT, 0, 1, 0);
    }

    private static int fade(int argb, float amount) {
        return (int) ((argb >>> 24) * Mth.clamp(amount, 0, 1)) << 24 | (argb & 0xFFFFFF);
    }

    /**
     * Un trait lumineux comme un coup de crayon : deux lames croisees, epaisses au milieu et pointues aux bouts.
     */
    static void stroke(VertexConsumer consumer, PoseStack.Pose pose, Vector3f from, Vector3f to, float width, int argb) {
        Vector3f along = new Vector3f(to).sub(from);
        Vector3f side = Math.abs(along.y) > Math.abs(along.x) + Math.abs(along.z)
                ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0);
        side.sub(new Vector3f(along).mul(side.dot(along) / along.lengthSquared())).normalize();
        Vector3f other = new Vector3f(along).cross(side).normalize();
        Vector3f low = new Vector3f(from).lerp(to, 0.18F);
        Vector3f high = new Vector3f(from).lerp(to, 0.82F);
        for (Vector3f axis : new Vector3f[]{side, other}) {
            Vector3f half = new Vector3f(axis).mul(width / 2);
            Vector3f tip = new Vector3f(axis).mul(width / 8);
            Vector3f[] left = {new Vector3f(from).sub(tip), new Vector3f(low).sub(half), new Vector3f(high).sub(half), new Vector3f(to).sub(tip)};
            Vector3f[] right = {new Vector3f(from).add(tip), new Vector3f(low).add(half), new Vector3f(high).add(half), new Vector3f(to).add(tip)};
            for (int i = 0; i < 3; i++) {
                corner(consumer, pose, left[i], argb);
                corner(consumer, pose, right[i], argb);
                corner(consumer, pose, right[i + 1], argb);
                corner(consumer, pose, left[i + 1], argb);
            }
        }
    }

    /** Un anneau continu pose au sol : une bande plate et un petit bord releve. */
    static void ring(VertexConsumer consumer, PoseStack.Pose pose, float radius, float width, float height, float y, int argb) {
        int pieces = 72;
        float inner = radius - width / 2, outer = radius + width / 2;
        for (int i = 0; i < pieces; i++) {
            float a = i * Mth.TWO_PI / pieces, b = (i + 1) * Mth.TWO_PI / pieces;
            float ca = Mth.cos(a), sa = Mth.sin(a), cb = Mth.cos(b), sb = Mth.sin(b);
            corner(consumer, pose, new Vector3f(ca * inner, y, sa * inner), argb);
            corner(consumer, pose, new Vector3f(cb * inner, y, sb * inner), argb);
            corner(consumer, pose, new Vector3f(cb * outer, y, sb * outer), argb);
            corner(consumer, pose, new Vector3f(ca * outer, y, sa * outer), argb);
            if (height > 0) {
                corner(consumer, pose, new Vector3f(ca * radius, y, sa * radius), argb);
                corner(consumer, pose, new Vector3f(cb * radius, y, sb * radius), argb);
                corner(consumer, pose, new Vector3f(cb * radius, y + height, sb * radius), fade(argb, 0.1F));
                corner(consumer, pose, new Vector3f(ca * radius, y + height, sa * radius), fade(argb, 0.1F));
            }
        }
    }

    /** Un disque au sol, plein au centre et de plus en plus transparent vers le bord. */
    static void disc(VertexConsumer consumer, PoseStack.Pose pose, float radius, float y, int centre, int edge) {
        int pieces = 40;
        for (int i = 0; i < pieces; i++) {
            float a = i * Mth.TWO_PI / pieces, b = (i + 1) * Mth.TWO_PI / pieces;
            corner(consumer, pose, new Vector3f(0, y, 0), centre);
            corner(consumer, pose, new Vector3f(Mth.cos(a) * radius, y, Mth.sin(a) * radius), edge);
            corner(consumer, pose, new Vector3f(Mth.cos(b) * radius, y, Mth.sin(b) * radius), edge);
            corner(consumer, pose, new Vector3f(0, y, 0), centre);
        }
    }

    /**
     * Une lame d'energie en croissant, couchee, pointue aux deux bouts : la pointe de l'arc est en z = 0.
     */
    static void crescent(VertexConsumer consumer, PoseStack.Pose pose, float halfWidth, float bend, float height,
                         float depth, int argb) {
        int pieces = 24;
        Vector3f[] previous = null;
        for (int i = 0; i <= pieces; i++) {
            float t = i * 2F / pieces - 1;
            float thick = 1 - t * t;
            float x = t * halfWidth, z = -t * t * bend;
            Vector3f[] section = {new Vector3f(x, 0, z + depth * thick * 0.35F), new Vector3f(x, height * thick / 2, z),
                    new Vector3f(x, 0, z - depth * thick), new Vector3f(x, -height * thick / 2, z)};
            if (previous != null) {
                for (int k = 0; k < 4; k++) {
                    int next = (k + 1) % 4;
                    // le tranchant avant est vif, l'arriere s'efface
                    corner(consumer, pose, previous[k], k == 2 ? fade(argb, 0.25F) : argb);
                    corner(consumer, pose, section[k], k == 2 ? fade(argb, 0.25F) : argb);
                    corner(consumer, pose, section[next], next == 2 ? fade(argb, 0.25F) : argb);
                    corner(consumer, pose, previous[next], next == 2 ? fade(argb, 0.25F) : argb);
                }
            }
            previous = section;
        }
    }

    private Shapes() {}
}
