package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.fade;
import static net.lecailloue.onepiece.client.ElementModels.hash;
import static net.lecailloue.onepiece.client.Mesh.v;

/** L'eclair d'Ener, en voxels comme ses modeles : un trait brise a coeur blanc et ailettes bleues, qui change de forme avec "seed". */
final class VoltBits {
    private static final ResourceLocation TEXTURE = OnePieceMod.id("textures/entity/volt.png");
    /** Les couleurs de la texture, de gauche a droite. */
    private static final int WHITE = 0, PALE = 1, CYAN = 2, BLUE = 3;

    static void bolt(PoseStack pose, MultiBufferSource buffers, Vector3f from, Vector3f to, float width, int seed, float jag, float strength) {
        float length = from.distance(to);
        if (length < 0.05F || strength <= 0.02F) return;
        int pieces = Math.max(3, Math.min(22, (int) (length / 1.5F)));
        // les deux directions en travers de l'eclair
        Vector3f axis = new Vector3f(to).sub(from).normalize();
        Vector3f side = axis.cross(Math.abs(axis.y) < 0.9F ? v(0, 1, 0) : v(1, 0, 0), new Vector3f()).normalize();
        Vector3f up = axis.cross(side, new Vector3f());
        float swing = Math.min(jag * 1.35F, length * 0.13F), wide = width * (0.35F + 0.65F * strength);
        Vector3f[] path = new Vector3f[pieces + 1];
        for (int i = 0; i <= pieces; i++) {
            path[i] = new Vector3f(from).lerp(to, i / (float) pieces);
            if (i > 0 && i < pieces) {
                // brise, mais jamais regulier : souvent d'un cote puis de l'autre, parfois deux fois du meme
                boolean turn = i % 2 == 0 == hash(seed + i * 5 + 2) < 0.74F;
                float zig = (turn ? -1 : 1) * swing * (0.1F + 0.9F * hash(seed + i * 3)) * Math.min(1, 0.45F + Math.min(i, pieces - i) * 0.3F);
                path[i].add(new Vector3f(side).mul(zig)).add(new Vector3f(up).mul((hash(seed + i * 3 + 1) - 0.5F) * swing * 1.6F));
            }
        }
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(TEXTURE));
        for (int i = 0; i < pieces; i++) {
            float w = wide * (1 - 0.4F * i / pieces);
            segment(out, pose.last(), path[i], path[i + 1], w, true);
        }
        // des petites branches
        for (int i = 2; i < pieces; i += 3) {
            Vector3f end = new Vector3f(path[i]).add((hash(seed + i * 7) - 0.5F) * jag * 4, (hash(seed + i * 7 + 1) - 0.5F) * jag * 4, (hash(seed + i * 7 + 2) - 0.5F) * jag * 4);
            Vector3f middle = new Vector3f(path[i]).lerp(end, 0.5F).add(0, jag * 0.4F, 0);
            segment(out, pose.last(), path[i], middle, wide * 0.5F, false);
            segment(out, pose.last(), middle, end, wide * 0.32F, false);
        }
        // une lueur bleue tout autour
        Shapes.bright(Mesh.tube(path, Mesh.taper(pieces + 1, width * 1.7F, width * 0.8F), 4, false), pose, buffers, fade(0x3490D0FF, strength));
    }

    /** Un troncon : un coeur blanc, une croix de lames pales, une croix plus large et plus fine, bleue. */
    private static void segment(VertexConsumer out, PoseStack.Pose at, Vector3f a, Vector3f b, float w, boolean thick) {
        Vector3f d = new Vector3f(b).sub(a);
        float length = d.length();
        if (length < 0.001F || w <= 0) return;
        d.div(length);
        Vector3f x = d.cross(Math.abs(d.y) < 0.9F ? v(0, 1, 0) : v(1, 0, 0), new Vector3f()).normalize(), y = d.cross(x, new Vector3f());
        // les troncons se chevauchent aux coudes
        Vector3f p = new Vector3f(d).mul(-w * 0.3F).add(a), q = new Vector3f(d).mul(w * 0.3F).add(b);
        box(out, at, p, q, x, y, w * 0.86F, w * 0.86F, WHITE);
        box(out, at, a, b, x, y, w * 1.35F, w * 0.3F, PALE);
        box(out, at, a, b, x, y, w * 0.3F, w * 1.35F, thick ? CYAN : PALE);
        if (!thick) return;
        box(out, at, a, b, x, y, w * 1.8F, w * 0.12F, BLUE);
        box(out, at, a, b, x, y, w * 0.12F, w * 1.8F, BLUE);
    }

    private static void box(VertexConsumer out, PoseStack.Pose at, Vector3f a, Vector3f b, Vector3f x, Vector3f y, float w, float h, int color) {
        float[] sx = {-1, 1, 1, -1}, sy = {-1, -1, 1, 1};
        float u0 = color / 4F + 0.004F, u1 = (color + 1) / 4F - 0.004F;
        for (int i = 0; i < 4; i++) {
            int k = (i + 1) % 4;
            corner(out, at, a, x, y, sx[i] * w / 2, sy[i] * h / 2, u0, 0.02F);
            corner(out, at, a, x, y, sx[k] * w / 2, sy[k] * h / 2, u1, 0.02F);
            corner(out, at, b, x, y, sx[k] * w / 2, sy[k] * h / 2, u1, 0.98F);
            corner(out, at, b, x, y, sx[i] * w / 2, sy[i] * h / 2, u0, 0.98F);
        }
        for (Vector3f end : new Vector3f[]{a, b}) for (int i = 0; i < 4; i++) corner(out, at, end, x, y, sx[i] * w / 2, sy[i] * h / 2, i == 1 || i == 2 ? u1 : u0, i > 1 ? 0.98F : 0.02F);
    }

    private static void corner(VertexConsumer out, PoseStack.Pose at, Vector3f o, Vector3f x, Vector3f y, float i, float j, float u, float v) {
        out.addVertex(at, o.x + x.x * i + y.x * j, o.y + x.y * i + y.y * j, o.z + x.z * i + y.z * j).setColor(255, 255, 255, 255).setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT).setNormal(0, 1, 0);
    }

    private VoltBits() {}
}
