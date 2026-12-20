package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.NekoForm;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;

import java.util.Random;

/** Dessine le joueur sous sa forme de leopard : le corps en cubes qui marche, et les flammes noires de l'eveil. */
public final class NekoRender {
    /** Blocs par unite du modele (l'hybride fait environ 2,2 blocs, la bete 1,5 bloc de haut). */
    private static final float HYBRID_UNIT = 0.0524F, BEAST_UNIT = 0.044F;

    /** Les points d'attache (en cellules) : epaules, hanches, cou et queue, par forme. */
    private static final float[][] HYBRID_PIVOT = {
            {0, 0, 0},                 // corps (inutilise)
            {0, 54, 2.4F},             // tete
            {15.6F, 46.8F, 0},         // bras x > 0
            {-15.6F, 46.8F, 0},        // bras x < 0
            {6.6F, 27.4F, 0},          // jambe x > 0
            {-6.6F, 27.4F, 0},         // jambe x < 0
            {0, 27.7F, -5.6F}};        // queue
    private static final float[][] BEAST_PIVOT = {
            {0, 0, 0},
            {0, 35.5F, 22.6F},
            {6.5F, 27.4F, 14.5F},
            {-6.5F, 27.4F, 14.5F},
            {6.9F, 27.4F, -14.5F},
            {-6.9F, 27.4F, -14.5F},
            {0, 33.9F, -22.6F}};

    public static void draw(AbstractClientPlayer player, int form, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean beast = form == NekoForm.BEAST;
        NekoModel model = NekoModel.of(beast ? "beast" : form == NekoForm.AWAKE ? "awakened" : "hybrid");
        float[][] pivot = beast ? BEAST_PIVOT : HYBRID_PIVOT;
        float unit = beast ? BEAST_UNIT : HYBRID_UNIT, size = model.cell * unit;
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float headYaw = Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot) - yaw);
        float pitch = Mth.lerp(partialTick, player.xRotO, player.getXRot());
        float age = player.tickCount + partialTick;
        float walkPos = player.walkAnimation.position(partialTick), walkSpeed = Math.min(1F, player.walkAnimation.speed(partialTick));
        float swing = Mth.cos(walkPos * 0.6662F) * (beast ? 0.95F : 1.15F) * walkSpeed;
        float attack = player.getAttackAnim(partialTick);
        boolean rightHanded = player.getMainArm() == HumanoidArm.RIGHT;
        int overlay = LivingEntityRenderer.getOverlayCoords(player, 0);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.scale(size, size, size);
        // legere respiration
        float breathe = 1 + 0.008F * Mth.sin(age * 0.09F);
        pose.scale(1, breathe, 1);
        for (int p = 0; p < NekoModel.PARTS; p++) {
            NekoModel.Part part = model.parts[p];
            if (part.faces == 0) continue;
            pose.pushPose();
            float[] at = pivot[p];
            if (p != NekoModel.BODY) pose.translate(at[0], at[1], at[2]);
            switch (p) {
                case NekoModel.HEAD -> {
                    pose.mulPose(Axis.YP.rotationDegrees(-Mth.clamp(headYaw, -65, 65)));
                    pose.mulPose(Axis.XP.rotationDegrees(Mth.clamp(pitch, -50, 50)));
                }
                case NekoModel.ARM_R, NekoModel.ARM_L, NekoModel.LEG_R, NekoModel.LEG_L -> {
                    // un bras d'un cote va avec la jambe de l'autre ; chez la bete, la patte avant avec l'arriere oppose
                    boolean right = p == NekoModel.ARM_R || p == NekoModel.LEG_R;
                    boolean arm = p == NekoModel.ARM_R || p == NekoModel.ARM_L;
                    float angle = (right == arm ? -swing : swing);
                    if (beast) angle = (right == arm ? -swing : swing);
                    if (arm && !beast && attack > 0 && right != rightHanded) angle = -Mth.sin(attack * Mth.PI) * 2.0F - 0.2F;
                    if (arm && beast && attack > 0 && right != rightHanded) angle = -Mth.sin(attack * Mth.PI) * 1.4F;
                    pose.mulPose(Axis.XP.rotationDegrees(angle * Mth.RAD_TO_DEG));
                }
                case NekoModel.TAIL -> {
                    pose.mulPose(Axis.YP.rotationDegrees(14 * Mth.sin(age * 0.12F) + 22 * walkSpeed * Mth.sin(walkPos * 0.6662F)));
                    pose.mulPose(Axis.XP.rotationDegrees(-6 * walkSpeed));
                }
                default -> { }
            }
            if (p != NekoModel.BODY) pose.translate(-at[0], -at[1], -at[2]);
            faces(consumer, pose, part, overlay, light);
            pose.popPose();
        }
        pose.popPose();

        if (form == NekoForm.AWAKE) flames(player, age, pose, buffers, yaw, unit);
    }

    private static void faces(VertexConsumer consumer, PoseStack pose, NekoModel.Part part, int overlay, int light) {
        PoseStack.Pose last = pose.last();
        float[] c = part.corners;
        for (int f = 0; f < part.faces; f++) {
            int[] n = NekoModel.normal(part.side[f]);
            int argb = part.argb[f];
            int r = (argb >> 16) & 255, g = (argb >> 8) & 255, b = argb & 255;
            for (int k = 0; k < 4; k++) {
                consumer.addVertex(last, c[f * 12 + k * 3], c[f * 12 + k * 3 + 1], c[f * 12 + k * 3 + 2])
                        .setColor(r, g, b, 255).setUv(0.5F, 0.5F).setOverlay(overlay).setLight(light).setNormal(last, n[0], n[1], n[2]);
            }
        }
    }

    // ------------------------------------------------------------------ les flammes noires

    private static final int STRANDS = 26, SAMPLES = 30;
    private static final float[][] STRAND = new float[STRANDS][];

    static {
        Random random = new Random(7);
        for (int k = 0; k < STRANDS; k++) {
            float side = k % 2 == 0 ? 1 : -1;
            float x0, y0, z0, height, drift, fat;
            if (k < 18) {
                // de chaque cote du corps, des hanches jusqu'au dessus des epaules
                x0 = side * (13.5F + random.nextFloat() * 7.5F);
                y0 = 5 + random.nextFloat() * 15;
                z0 = -4 + random.nextFloat() * 8;
                height = 13 + random.nextFloat() * 11;
                drift = side * random.nextFloat() * 4;
                fat = 0.95F + random.nextFloat() * 0.3F;
            } else if (k < 22) {
                x0 = side * (9 + random.nextFloat() * 4);
                y0 = 27 + random.nextFloat() * 5;
                z0 = -4 + random.nextFloat() * 5;
                height = 9 + random.nextFloat() * 6;
                drift = side * random.nextFloat() * 4;
                fat = 0.9F + random.nextFloat() * 0.2F;
            } else {
                // dans le dos
                x0 = -8 + random.nextFloat() * 16;
                y0 = 14 + random.nextFloat() * 14;
                z0 = -9 + random.nextFloat() * 3;
                height = 12 + random.nextFloat() * 8;
                drift = 0;
                fat = 0.9F + random.nextFloat() * 0.2F;
            }
            STRAND[k] = new float[]{x0, y0, z0, height, drift, fat,
                    random.nextFloat() * 6.283F, random.nextFloat() * 6.283F, 1.8F + random.nextFloat() * 1.4F,
                    1.0F + random.nextFloat() * 1.2F, 0.5F + random.nextFloat() * 0.5F};
        }
    }

    /** Des rubans noirs qui montent de chaque cote du corps en ondulant et en se tordant. */
    private static void flames(AbstractClientPlayer player, float age, PoseStack pose, MultiBufferSource buffers, float yaw, float unit) {
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        int overlay = LivingEntityRenderer.getOverlayCoords(player, 0);
        int light = LightTexture.FULL_BRIGHT;
        float time = age * 0.07F;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        PoseStack.Pose last = pose.last();
        for (int k = 0; k < STRANDS; k++) {
            float[] s = STRAND[k];
            float breathe = 0.88F + 0.12F * Mth.sin(time * 1.3F + s[6]);
            for (int i = 0; i < SAMPLES; i++) {
                float t = i / (float) (SAMPLES - 1);
                float x = s[0] + s[4] * t + s[8] * 0.8F * Mth.sin(t * 5.2F + s[6] + time * 1.9F) + s[9] * 0.7F * Mth.cos(t * s[8] * 6.283F + s[7] - time * 2.6F);
                float y = s[1] + s[3] * t * breathe;
                float z = s[2] + s[8] * 0.5F * Mth.sin(t * 4.1F + s[7] + time * 1.5F) + s[9] * 0.7F * Mth.sin(t * s[8] * 6.283F + s[7] - time * 2.6F);
                float flicker = 0.78F + 0.22F * Mth.sin(t * 9F - time * 3.4F + s[6]);
                float r = Math.max(0.34F, s[5] * (float) Math.pow(Mth.sin(Mth.PI * Math.min(1, t * 1.1F)), 0.5) * (1 - 0.3F * t)) * flicker * unit;
                int h = (k * 131 + i * 17) % 23;
                int cr = 22, cg = 17, cb = 36;
                if (h == 0 || (h == 7 && i % 3 == 0)) { cr = 214; cg = 220; cb = 244; }
                else if (h % 3 == 0) { cr = 40; cg = 32; cb = 62; }
                cube(consumer, last, x * unit, y * unit, z * unit, r, cr, cg, cb, overlay, light);
            }
        }
        pose.popPose();
    }

    private static void cube(VertexConsumer consumer, PoseStack.Pose last, float x, float y, float z, float h, int r, int g, int b, int overlay, int light) {
        for (int f = 0; f < 6; f++) {
            int[] n = NekoModel.normal(f);
            int axis = n[0] != 0 ? 0 : n[1] != 0 ? 1 : 2, u = (axis + 1) % 3, w = (axis + 2) % 3;
            for (int k = 0; k < 4; k++) {
                float[] q = {-h, -h, -h};
                q[axis] = n[axis] > 0 ? h : -h;
                if (k == 1 || k == 2) q[u] = h;
                if (k == 2 || k == 3) q[w] = h;
                consumer.addVertex(last, x + q[0], y + q[1], z + q[2]).setColor(r, g, b, 255).setUv(0.5F, 0.5F)
                        .setOverlay(overlay).setLight(light).setNormal(last, n[0], n[1], n[2]);
            }
        }
    }

    private NekoRender() {}
}
