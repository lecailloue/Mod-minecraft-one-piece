package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/** Un modele de zoan/ (voir tools/voxel) fige a un instant de ses animations, pret a etre dessine ou retouche. L'avant du modele est -Z. */
final class ZoanShot {
    final ZoanModel m;
    final float[][] turns, move, size;
    /** Un objet tenu de travers est quand meme eclaire par le ciel, pas par son propre haut. */
    private boolean sky;
    /** 0 : tout ; 1 : le solide seulement ; 2 : le transparent seulement. */
    private int pass;
    /** Une autre texture que celle du modele, avec les memes places (le Colosse, au skin de chaque joueur). */
    private net.minecraft.resources.ResourceLocation cloth;
    private boolean dull;
    private Quaternionf[] held;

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

    ZoanShot dress(net.minecraft.resources.ResourceLocation texture) {
        cloth = texture;
        return this;
    }

    /** D'autres couleurs, sans la lueur du modele. */
    ZoanShot recolor(net.minecraft.resources.ResourceLocation texture) {
        dull = true;
        return dress(texture);
    }

    private net.minecraft.resources.ResourceLocation cloth() { return cloth == null ? m.texture : cloth; }

    /** Ou se trouve ce point du modele, porte par cet os, dans le repere ou on le dessine a cette echelle. */
    org.joml.Vector3f where(String bone, float x, float y, float z, float scale) {
        PoseStack probe = new PoseStack();
        probe.scale(scale / 16F, scale / 16F, scale / 16F);
        ZoanRender.to(m, m.bone(bone), turned(), move, size, probe);
        return probe.last().pose().transformPosition(x, y, z, new org.joml.Vector3f());
    }

    ZoanShot sky() {
        sky = true;
        return this;
    }

    /** Pour dessiner beaucoup de pieces d'affilee : tout le solide (1), puis tout le transparent (2), en deux lots au lieu de deux par piece. */
    ZoanShot pass(int which) {
        pass = which;
        return this;
    }

    /** Retaille un os, en plus de ce que fait son animation. */
    ZoanShot resize(String bone, float k) {
        float[] v = size[m.bone(bone)];
        v[0] *= k;
        v[1] *= k;
        v[2] *= k;
        return this;
    }

    /** Ne garde que cet os et ce qu'il porte (parmi les os sans parent). */
    ZoanShot only(String root) {
        int kept = m.bone(root);
        for (int i = 0; i < size.length; i++) if (m.parent[i] < 0 && i != kept) size[i][0] = 0;
        return this;
    }

    void draw(PoseStack pose, float scale, MultiBufferSource buffers, int light) { draw(pose, scale, buffers, light, OverlayTexture.NO_OVERLAY); }

    void draw(PoseStack pose, float scale, MultiBufferSource buffers, int light, int overlay) {
        pose.pushPose();
        pose.scale(scale / 16F, scale / 16F, scale / 16F);
        ZoanRender.lit(m, cloth(), turned(), move, size, pose, buffers, overlay, light);
        pose.popPose();
    }

    /** Seulement ces os et ce qu'ils portent, a leur place dans le modele. */
    void draw(PoseStack pose, float scale, MultiBufferSource buffers, int light, String... parts) {
        light = Glow.tame(light);
        Quaternionf[] turn = turned();
        VertexConsumer consumer = pass == 2 ? null : buffers.getBuffer(RenderType.entityCutoutNoCull(cloth()));
        ZoanRender.upright(m, pose);
        if (sky && m.lift > 0) m.up.set(0, m.lift, 0);
        if (consumer != null) for (String part : parts) {
            int i = m.bone(part);
            pose.pushPose();
            pose.scale(scale / 16F, scale / 16F, scale / 16F);
            if (m.parent[i] >= 0) ZoanRender.to(m, m.parent[i], turn, move, size, pose);
            ZoanRender.bone(m, m.solid, i, turn, move, size, pose, consumer, OverlayTexture.NO_OVERLAY, light);
            pose.popPose();
        }
        // la lueur du cristal : seulement pour un modele habille, les autres n'en ont pas besoin ici
        if (cloth != null && !dull) {
            VertexConsumer shine = buffers.getBuffer(RenderType.entityCutoutNoCull(m.glowTexture));
            for (String part : parts) glow(pose, scale, shine, turn, m.bone(part));
        }
        if (!m.mist || pass == 1 || Glow.shadow()) return;
        consumer = buffers.getBuffer(Glow.veil(cloth()));
        for (String part : parts) {
            int i = m.bone(part);
            pose.pushPose();
            pose.scale(scale / 16F, scale / 16F, scale / 16F);
            if (m.parent[i] >= 0) ZoanRender.to(m, m.parent[i], turn, move, size, pose);
            ZoanRender.mist(m, i, turn, move, size, pose, consumer, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
    }

    /** Une petite creature faite d'une seule matiere qui eclaire (l'energie, le feu) : d'autres couleurs, et sans ses plus petites faces. */
    void spirit(PoseStack pose, float scale, MultiBufferSource buffers, net.minecraft.resources.ResourceLocation texture, float least) {
        Quaternionf[] turn = turned();
        float[][] mesh = m.lean(least);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(texture));
        pose.pushPose();
        pose.scale(scale / 16F, scale / 16F, scale / 16F);
        ZoanRender.upright(m, pose);
        for (int i = 0; i < m.name.length; i++) if (m.parent[i] < 0) ZoanRender.bone(m, mesh, i, turn, move, size, pose, consumer, OverlayTexture.NO_OVERLAY, Glow.light());
        pose.popPose();
    }

    private void glow(PoseStack pose, float scale, VertexConsumer consumer, Quaternionf[] turn, int i) {
        if (size[i][0] < 0.05F) return;
        if (m.partial[i].length > 0) {
            pose.pushPose();
            pose.scale(scale / 16F, scale / 16F, scale / 16F);
            ZoanRender.to(m, i, turn, move, size, pose);
            ZoanRender.shine(m.partial[i], pose.last(), consumer, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
        for (int child : m.children[i]) glow(pose, scale, consumer, turn, child);
    }

    /**
     * Pose cet os sur un membre du joueur. Le modele est fait sur un joueur debout, 1 unite par pixel, sa droite vers +X ;
     * sans membre, on est deja dans le repere du bras (premiere personne).
     */
    void on(PoseStack pose, ModelPart limb, MultiBufferSource buffers, int light, String bone) {
        int root = m.bone(bone);
        while (m.parent[root] >= 0) root = m.parent[root];
        float[] o = m.pivot[root];
        pose.pushPose();
        if (limb != null) limb.translateAndRotate(pose);
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.translate(-o[0] / 16F, -o[1] / 16F, -o[2] / 16F);
        draw(pose, 1, buffers, light, bone);
        pose.popPose();
    }

    private Quaternionf[] turned() {
        Quaternionf[] turn = new Quaternionf[m.name.length];
        for (int i = 0; i < turn.length; i++) turn[i] = held != null && held[i] != null ? held[i] : turned(i);
        return turn;
    }

    private Quaternionf turned(int i) { return ZoanModel.euler(m.rest[i][0] + turns[i][0], m.rest[i][1] + turns[i][1], m.rest[i][2] + turns[i][2]); }

    /** Tourne un os exactement comme ca, par rapport a celui qui le porte, au lieu de suivre son animation (weight : 0, l'animation ; 1, ce tour). */
    ZoanShot hold(String bone, Quaternionf turn, float weight) {
        if (held == null) held = new Quaternionf[m.name.length];
        int i = m.bone(bone);
        held[i] = turned(i).slerp(turn, weight);
        return this;
    }

    /** Tend une piece d'un bloc de long (faite vers -Z) entre deux points du repere courant. */
    void span(PoseStack pose, Vec3 from, Vec3 to, float thick, MultiBufferSource buffers, int light, String part) {
        Vec3 way = to.subtract(from);
        double length = way.length();
        if (length < 0.01) return;
        pose.pushPose();
        pose.translate(from.x, from.y, from.z);
        face(pose, yaw(way.x, way.z), (float) (Mth.atan2(-way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG));
        pose.scale(thick, thick, (float) length);
        draw(pose, 1, buffers, light, part);
        pose.popPose();
    }

    /** Ce que porte le lanceur le suit image par image, sans attendre le serveur ; rend vrai s'il le voit par ses propres yeux. */
    static boolean carry(net.lecailloue.onepiece.PowerEntity made, float partialTick, PoseStack pose) {
        net.minecraft.world.entity.Entity owner = made.level().getEntity(made.ownerId());
        if (owner == null) return false;
        Vec3 way = owner.getPosition(partialTick).subtract(made.getPosition(partialTick));
        pose.translate(way.x, way.y, way.z);
        return eyes(made);
    }

    /** Vrai si celui qui regarde est le lanceur, par ses propres yeux : on degage alors sa vue. */
    static boolean eyes(net.lecailloue.onepiece.PowerEntity made) {
        net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
        return mc.player != null && mc.player.getId() == made.ownerId() && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == mc.player;
    }

    /** Plusieurs listes d'os bout a bout. */
    static String[] join(String[]... lists) {
        java.util.List<String> all = new java.util.ArrayList<>();
        for (String[] list : lists) all.addAll(java.util.List.of(list));
        return all.toArray(new String[0]);
    }

    /** Une liste d'os : ceux de "alone", puis prefixe_1, prefixe_2... jusqu'a "count". */
    static String[] parts(String prefix, int count, String... alone) {
        String[] names = java.util.Arrays.copyOf(alone, alone.length + count);
        for (int i = 1; i <= count; i++) names[alone.length + i - 1] = prefix + "_" + i;
        return names;
    }

    /** L'angle d'une direction horizontale. */
    static float yaw(double x, double z) { return (float) (Mth.atan2(-x, z) * Mth.RAD_TO_DEG); }

    /** Tourne le modele dans cette direction. */
    static void face(PoseStack pose, float yaw, float pitch) {
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
    }
}
