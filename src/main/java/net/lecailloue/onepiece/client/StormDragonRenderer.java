package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.StormDragon;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le dragon des tempetes (modele storm_dragon, voir tools/dragonconvert.py). Ses quatre animations viennent de Blockbench et se
 * melangent : enroule, en vol, souffle, foudre. En vol, chaque vertebre prend en plus le cap que le poitrail avait en passant au
 * meme endroit : le corps suit le chemin de la tete. Le cou se tourne vers la proie.
 */
public class StormDragonRenderer extends EntityRenderer<StormDragon> {
    private static final float UNIT = 1 / 16F;
    /** Le poitrail dans le modele (en pixels) : le dragon pivote autour de lui quand il monte ou descend. */
    private static final float CHEST_Y = 35.86F, CHEST_Z = -12.9F;

    /** Les numeros des os du cou et du dos, cherches une seule fois. */
    private static final class Bones {
        static final ZoanModel M = ZoanModel.of("storm_dragon");
        static final int BODY = M.bone("body");
        static final int[] NECK = new int[11], SPINE = new int[80];

        static {
            for (int i = 0; i < 10; i++) NECK[i] = M.bone("neck_" + (i + 1));
            NECK[10] = M.bone("head");
            for (int i = 0; i < 80; i++) SPINE[i] = M.bone(String.format("spine_%02d", i + 1));
        }
    }

    public StormDragonRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override public ResourceLocation getTextureLocation(StormDragon dragon) { return Bones.M.texture; }

    private static float smooth(float k) { return VenomBits.smooth(k); }

    @Override
    public void render(StormDragon dragon, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanModel m = Bones.M;
        int n = m.name.length;
        float t = dragon.tickCount + partialTick, fly = dragon.flight(partialTick), since = t - dragon.actionStart;
        float act = dragon.action == StormDragon.NONE ? 0 : smooth(since / 4) * smooth((StormDragon.ACTION_TIME - since) / 7);
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        m.anims.get("idle").apply(t / 20F, (1 - fly) * (1 - act), r, move, size);
        m.anims.get("fly").apply(Mth.lerp(partialTick, dragon.strideO, dragon.stride), fly * (1 - act), r, move, size);
        if (act > 0) m.anims.get(dragon.action == StormDragon.BREATH ? "fire_breath" : "lightning").apply(since / 20F, act, r, move, size);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);

        float yaw = Mth.rotLerp(partialTick, dragon.yRotO, dragon.getYRot()), pitch = Mth.lerp(partialTick, dragon.xRotO, dragon.getXRot()) * fly;
        neck(m, turn, Mth.wrapDegrees(Mth.rotLerp(partialTick, dragon.yHeadRotO, dragon.yHeadRot) - yaw) * (1 - act));
        if (fly > 0.02F && !dragon.trail.empty()) follow(m, turn, dragon.trail, fly, partialTick);

        // a la mort, il palit par eclats puis s'efface
        float dying = dragon.deathTime > 0 ? Math.min(1, (dragon.deathTime + partialTick) / StormDragon.DEATH_TIME) : 0;
        int alpha = (int) (255 * (1 - smooth((dying - 0.45F) / 0.5F)));
        if (alpha < 6) return;
        float white = dying > 0 ? 0.55F * Math.max(0, Mth.sin(t * 0.78F)) : 0;
        int overlay = OverlayTexture.pack(OverlayTexture.u(white), OverlayTexture.v(dragon.hurtTime > 0 && dying == 0));
        int lit = LightTexture.pack(Math.max(LightTexture.block(light), 7), Math.max(LightTexture.sky(light), 5));

        Vector3f bright = pose.last().transformNormal(0, 1, 0, new Vector3f());
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.scale(UNIT, UNIT, UNIT);
        pose.translate(0, CHEST_Y, CHEST_Z);
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
        // l'animation de vol leve le corps : on le redescend pour que le poitrail reste au milieu de sa boite
        pose.translate(0, -CHEST_Y - 18 * fly, -CHEST_Z);
        for (int pass = 0; pass < 2; pass++) {
            ResourceLocation texture = pass == 0 ? m.texture : m.glowTexture;
            VertexConsumer consumer = buffers.getBuffer(alpha < 255 ? RenderType.entityTranslucent(texture) : RenderType.entityCutoutNoCull(texture));
            for (int i = 0; i < n; i++) if (m.parent[i] < 0) bone(m, i, turn, move, size, pose, consumer, pass, overlay, lit, alpha, bright);
        }
        pose.popPose();
        super.render(dragon, entityYaw, partialTick, pose, buffers, light);
    }

    /** Ce cap et cette assiette, du repere du modele (avant = -Z) a celui du monde. */
    private static Quaternionf heading(float yaw, float pitch) {
        return new Quaternionf().rotationY((180 - yaw) * Mth.DEG_TO_RAD).rotateX(-pitch * Mth.DEG_TO_RAD);
    }

    /** Le cou se tourne vers la proie, chaque vertebre un peu plus que la precedente. */
    private static void neck(ZoanModel m, Quaternionf[] turn, float look) {
        if (Math.abs(look) < 0.5F) return;
        Quaternionf old = new Quaternionf(turn[m.parent[Bones.BODY]]).mul(turn[Bones.BODY]), before = new Quaternionf(old);
        for (int k = 0; k < Bones.NECK.length; k++) {
            int i = Bones.NECK[k];
            old.mul(turn[i]);
            Quaternionf now = new Quaternionf().rotationY(-look * smooth((k + 1F) / Bones.NECK.length) * Mth.DEG_TO_RAD).mul(old);
            turn[i] = before.conjugate().mul(now);
            before = new Quaternionf(now);
        }
    }

    /** Chaque vertebre du dos prend le cap et l'assiette que le poitrail avait en passant la ou elle est. */
    private static void follow(ZoanModel m, Quaternionf[] turn, StormDragon.Trail trail, float fly, float partialTick) {
        float[] head = trail.heading(0, partialTick);
        Quaternionf home = heading(head[0], head[1] * fly).conjugate();
        Quaternionf old = new Quaternionf(turn[m.parent[Bones.BODY]]).mul(turn[Bones.BODY]), before = new Quaternionf(old);
        for (int i : Bones.SPINE) {
            old.mul(turn[i]);
            float[] h = trail.heading((m.pivot[i][2] - m.pivot[Bones.BODY][2]) / 16, partialTick);
            Quaternionf now = new Quaternionf(home).mul(heading(head[0] + (h[0] - head[0]) * fly, h[1] * fly)).mul(old);
            turn[i] = before.conjugate().mul(now);
            before = new Quaternionf(now);
        }
    }

    private static void bone(ZoanModel m, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, VertexConsumer consumer,
                             int pass, int overlay, int light, int alpha, Vector3f bright) {
        float[] o = m.pivot[i], d = move[i], k = size[i];
        // le feu et les eclairs au repos sont reduits a rien : inutile de les dessiner
        if (k[0] < 0.05F) return;
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        if (pass == 0) {
            emit(m.solid[i], pose.last(), consumer, overlay, light, alpha, null);
            emit(m.glow[i], pose.last(), consumer, overlay, LightTexture.FULL_BRIGHT, alpha, bright);
        } else emit(m.partial[i], pose.last(), consumer, overlay, LightTexture.FULL_BRIGHT, alpha, bright);
        for (int child : m.children[i]) bone(m, child, turn, move, size, pose, consumer, pass, overlay, light, alpha, bright);
        pose.popPose();
    }

    /** Ce qui brille est eclaire de partout pareil : sa normale regarde le ciel. */
    private static void emit(float[] v, PoseStack.Pose at, VertexConsumer consumer, int overlay, int light, int alpha, Vector3f bright) {
        for (int i = 0; i < v.length; i += ZoanModel.STRIDE) {
            VertexConsumer c = consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(255, 255, 255, alpha).setUv(v[i + 3], v[i + 4]).setOverlay(overlay).setLight(light);
            if (bright != null) c.setNormal(bright.x, bright.y, bright.z);
            else c.setNormal(at, v[i + 5], v[i + 6], v[i + 7]);
        }
    }
}
