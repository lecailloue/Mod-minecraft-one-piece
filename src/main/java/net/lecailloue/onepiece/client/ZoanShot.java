package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import org.joml.Quaternionf;

/** Un modele de zoan/ (voir tools/voxel) fige a un instant de ses animations, pret a etre dessine ou retouche. L'avant du modele est -Z. */
final class ZoanShot {
    final ZoanModel m;
    final float[][] turns, move, size;

    ZoanShot(String model) {
        m = ZoanModel.of(model);
        int n = m.name.length;
        turns = new float[n][3];
        move = new float[n][3];
        size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
    }

    ZoanShot play(String anim, float ticks, float weight) {
        m.anims.get(anim).apply(Math.max(0, ticks) / 20F, weight, turns, move, size);
        return this;
    }

    /** Ne garde que cet os et ce qu'il porte (parmi les os sans parent). */
    ZoanShot only(String root) {
        int kept = m.bone(root);
        for (int i = 0; i < size.length; i++) if (m.parent[i] < 0 && i != kept) size[i][0] = 0;
        return this;
    }

    void draw(PoseStack pose, float scale, MultiBufferSource buffers, int light) {
        Quaternionf[] turn = new Quaternionf[m.name.length];
        for (int i = 0; i < turn.length; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + turns[i][0], m.rest[i][1] + turns[i][1], m.rest[i][2] + turns[i][2]);
        pose.pushPose();
        pose.scale(scale / 16F, scale / 16F, scale / 16F);
        ZoanRender.lit(m, turn, move, size, pose, buffers, OverlayTexture.NO_OVERLAY, light);
        pose.popPose();
    }

    /** Tourne le modele dans cette direction. */
    static void face(PoseStack pose, float yaw, float pitch) {
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
    }
}
