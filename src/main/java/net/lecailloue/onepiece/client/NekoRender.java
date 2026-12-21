package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.NekoForm;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;

/**
 * Dessine le joueur sous sa forme de leopard : les trois modeles Blockbench (humanoide, humanoide avec la fumee
 * violette de l'eveil, quatre pattes), animes os par os (marche, respiration, queue, tete qui suit le regard, coups).
 */
public final class NekoRender {
    /**
     * Blocs par unite du modele, choisis pour les tailles voulues : l'hybride fait 3,5 blocs de haut (56,5 unites),
     * l'eveille 4 blocs avec sa fumee (61 unites), la bete 2,8 blocs de long (80,75 unites).
     */
    private static final float HYBRID_UNIT = 3.5F / 56.47F, AWAKE_UNIT = 4F / 60.97F, BEAST_UNIT = 2.8F / 80.75F;

    public static void draw(AbstractClientPlayer player, int form, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean beast = form == NekoForm.BEAST, smoke = form == NekoForm.AWAKE;
        LeoModel model = LeoModel.of(beast ? "leo_quad" : smoke ? "leo_smoke" : "leo_humanoid");
        float unit = beast ? BEAST_UNIT : smoke ? AWAKE_UNIT : HYBRID_UNIT;
        float[][] delta = new float[model.boneName.length][3];
        animate(model, delta, player, partialTick, beast);

        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        int overlay = LivingEntityRenderer.getOverlayCoords(player, 0);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(model.texture));
        pose.pushPose();
        // le modele regarde vers -Z : on le retourne pour qu'il regarde vers l'avant du joueur
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.scale(unit, unit, unit);
        pose.translate(0, model.yoff, 0);
        for (int i = 0; i < model.boneName.length; i++) if (model.parent[i] < 0) bone(model, i, delta, pose, consumer, overlay, light);
        pose.popPose();
    }

    private static void bone(LeoModel model, int i, float[][] delta, PoseStack pose, VertexConsumer consumer, int overlay, int light) {
        pose.pushPose();
        float[] o = model.pivot[i], r = model.rest[i], d = delta[i];
        pose.translate(o[0], o[1], o[2]);
        turn(pose, r[0] + d[0], r[1] + d[1], r[2] + d[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        float[] quad = new float[20];
        for (int cube : model.cubesOf[i]) {
            boolean own = model.turn[cube][0] != 0 || model.turn[cube][1] != 0 || model.turn[cube][2] != 0;
            if (own) {
                float[] co = model.origin[cube], cr = model.turn[cube];
                pose.pushPose();
                pose.translate(co[0], co[1], co[2]);
                turn(pose, cr[0], cr[1], cr[2]);
                pose.translate(-co[0], -co[1], -co[2]);
            }
            PoseStack.Pose last = pose.last();
            for (int f = 0; f < 6; f++) {
                model.quad(cube, f, quad);
                int[] n = LeoModel.normal(f);
                for (int k = 0; k < 4; k++) {
                    consumer.addVertex(last, quad[k * 5], quad[k * 5 + 1], quad[k * 5 + 2]).setColor(255, 255, 255, 255)
                            .setUv(quad[k * 5 + 3], quad[k * 5 + 4]).setOverlay(overlay).setLight(light).setNormal(last, n[0], n[1], n[2]);
                }
            }
            if (own) pose.popPose();
        }
        for (int child : model.children[i]) bone(model, child, delta, pose, consumer, overlay, light);
        pose.popPose();
    }

    /** Rotation de Blockbench : angles en degres, ordre Z puis Y puis X (la matrice Rz . Ry . Rx). */
    private static void turn(PoseStack pose, float rx, float ry, float rz) {
        if (rz != 0) pose.mulPose(Axis.ZP.rotationDegrees(rz));
        if (ry != 0) pose.mulPose(Axis.YP.rotationDegrees(ry));
        if (rx != 0) pose.mulPose(Axis.XP.rotationDegrees(rx));
    }

    private static void add(LeoModel model, float[][] delta, String name, float rx, float ry, float rz) {
        int i = model.bone(name);
        if (i < 0) return;
        delta[i][0] += rx;
        delta[i][1] += ry;
        delta[i][2] += rz;
    }

    /**
     * Les mouvements, en degres ajoutes a la pose de depart. Dans les modeles : un rx positif envoie un membre qui
     * pend vers l'avant, un rx negatif plie coudes et genoux vers l'arriere et baisse le nez ; un ry positif tourne
     * le nez vers la gauche de la creature.
     */
    private static void animate(LeoModel m, float[][] d, AbstractClientPlayer player, float partialTick, boolean beast) {
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float headYaw = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot) - yaw), -70, 70);
        float pitch = Mth.clamp(Mth.lerp(partialTick, player.xRotO, player.getXRot()), -50, 50);
        float age = player.tickCount + partialTick;
        float walkPos = player.walkAnimation.position(partialTick), speed = Math.min(1F, player.walkAnimation.speed(partialTick));
        float phase = walkPos * 0.6662F;
        float swing = Mth.cos(phase) * speed, other = Mth.cos(phase + Mth.PI) * speed;
        float attack = player.getAttackAnim(partialTick);
        float punch = Mth.sin(attack * Mth.PI);
        boolean rightHanded = player.getMainArm() == HumanoidArm.RIGHT;
        float breathe = Mth.sin(age * 0.09F);

        // la tete suit le regard
        if (beast) {
            add(m, d, "neck", -pitch * 0.3F, -headYaw * 0.4F, 0);
            add(m, d, "head", -pitch * 0.5F, -headYaw * 0.6F, 0);
        } else {
            add(m, d, "neck", -pitch * 0.35F, -headYaw * 0.4F, 0);
            add(m, d, "head", -pitch * 0.6F, -headYaw * 0.6F, 0);
        }
        add(m, d, "jaw", -3F * breathe - 20F * punch, 0, 0);
        add(m, d, "chest", 1.6F * breathe, 0, 0);

        // la queue ondule, plus fort quand on court
        for (int i = 1; i <= 6; i++) {
            float wave = Mth.sin(age * 0.1F - i * 0.55F) * 4F + Mth.sin(phase - i * 0.7F) * 9F * speed;
            add(m, d, "tail_g" + i, Mth.sin(age * 0.07F - i * 0.4F) * 1.5F, wave, 0);
        }

        if (beast) {
            // allure diagonale : patte avant droite avec arriere gauche
            float a = 32F * swing, b = 32F * other;
            add(m, d, "shoulder_R", a, 0, 0);
            add(m, d, "hip_L", a, 0, 0);
            add(m, d, "shoulder_L", b, 0, 0);
            add(m, d, "hip_R", b, 0, 0);
            float kr = Math.max(0, -Mth.sin(phase)) * speed, kl = Math.max(0, Mth.sin(phase)) * speed;
            add(m, d, "elbow_R", -38F * kr, 0, 0);
            add(m, d, "knee_L", -38F * kr, 0, 0);
            add(m, d, "elbow_L", -38F * kl, 0, 0);
            add(m, d, "knee_R", -38F * kl, 0, 0);
            add(m, d, "spine", 2.2F * Mth.sin(phase * 2) * speed, 3F * swing, 0);
            add(m, d, "chest", 0, -4F * swing, 0);
            // un coup : les deux pattes avant se jettent en avant et la gueule s'ouvre
            add(m, d, "shoulder_R", 60F * punch, 0, 0);
            add(m, d, "shoulder_L", 60F * punch, 0, 0);
            add(m, d, "elbow_R", -20F * punch, 0, 0);
            add(m, d, "elbow_L", -20F * punch, 0, 0);
        } else {
            float a = 36F * swing, b = 36F * other;
            add(m, d, "hip_R", a, 0, 0);
            add(m, d, "hip_L", b, 0, 0);
            add(m, d, "shoulder_R", -26F * swing, 0, 0);
            add(m, d, "shoulder_L", -26F * other, 0, 0);
            float kr = Math.max(0, -Mth.sin(phase)) * speed, kl = Math.max(0, Mth.sin(phase)) * speed;
            add(m, d, "knee_R", -42F * kr, 0, 0);
            add(m, d, "knee_L", -42F * kl, 0, 0);
            add(m, d, "elbow_R", 12F * Math.max(0, swing), 0, 0);
            add(m, d, "elbow_L", 12F * Math.max(0, other), 0, 0);
            add(m, d, "spine", 0, 5F * swing, 0);
            add(m, d, "chest", 0, -8F * swing, 0);
            // un coup de griffes : le bras de la main forte part en avant, le buste suit
            String arm = rightHanded ? "R" : "L";
            add(m, d, "shoulder_" + arm, 80F * punch, 0, 0);
            add(m, d, "elbow_" + arm, 20F * punch, 0, 0);
            add(m, d, "chest", 0, (rightHanded ? 1 : -1) * 14F * punch, 0);
            // les bras ballants quand on est immobile
            add(m, d, "shoulder_R", 2F * breathe, 0, 1.5F * breathe);
            add(m, d, "shoulder_L", 2F * breathe, 0, -1.5F * breathe);
        }

        // la fumee de l'eveil ondule et monte en se tordant
        for (int i = 0; i < m.boneName.length; i++) {
            String n = m.boneName[i];
            if (n.startsWith("smoke_")) {
                d[i][0] += 4F * Mth.cos(age * 0.07F + i * 1.3F);
                d[i][2] += 5F * Mth.sin(age * 0.08F + i * 0.9F);
                d[i][1] += 6F * Mth.sin(age * 0.05F + i * 0.5F);
            }
        }
    }

    private NekoRender() {}
}
