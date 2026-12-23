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
 * Le dragon des tempetes (modele storm_dragon, voir tools/dragonconvert.py), qu'il soit le boss ou un joueur change en dragon
 * (voir DragonBody). Ses quatre animations viennent de Blockbench et se melangent : enroule, en vol, souffle, foudre. En vol,
 * chaque vertebre prend en plus le cap que le poitrail avait en passant au meme endroit : le corps suit le chemin de la tete.
 * Le cou se tourne vers la proie, ou vers ce que le joueur regarde.
 */
public class StormDragonRenderer extends EntityRenderer<StormDragon> {
    private static final float UNIT = 1 / 16F;
    /** Le poitrail dans le modele (en pixels) : le dragon pivote autour de lui quand il monte ou descend. */
    private static final float CHEST_Y = 35.86F, CHEST_Z = -12.9F;
    /** Le sens du jet dans le repere de la tete, et sa pente quand la tete regarde droit devant (mesures dans l'animation du souffle). */
    private static final Vector3f JET = new Vector3f(-0.021F, -0.342F, -0.940F);
    static final float JET_SLOPE = 24;

    /** Tout ce qu'il faut savoir du dragon pour le dessiner. */
    static final class Shot {
        /** Le temps qui passe (ticks), l'avance du vol (secondes), en vol (0 a 1), pres du sol (0 a 1). */
        float time, stride, fly, near;
        /** L'attaque en cours, son avance (en ticks de l'animation) et sa force (0 a 1). */
        int action;
        float since, act;
        /** Le corps : cap et assiette ; la tete, par rapport au corps : tournee, baissee (en degres). */
        float yaw, pitch, look, nod;
        /** Un coup de dents (0 a 1) : il se jette en avant, la gueule ouverte. */
        float bite;
        float dying, size = 1, partialTick;
        boolean hurt;
        StormDragon.Trail trail;
        /** Sous cette distance de la camera, le corps ne se dessine pas : le joueur qui se regarde voler verrait l'interieur. */
        float clear;
        /** Releves pendant le dessin, depuis la camera : la gueule, et le sens du jet. */
        final Vector3f mouth = new Vector3f(), jet = new Vector3f();
    }

    /** Les numeros des os du cou, du dos et de la gueule, cherches une seule fois. */
    private static final class Bones {
        static final ZoanModel M = ZoanModel.of("storm_dragon");
        static final int BODY = M.bone("body"), HEAD = M.bone("head"), JAW = M.bone("jaw"), FIRE = M.bone("fx_breath");
        static final int[] NECK = new int[11], SPINE = new int[80];
        /** Ce que le souffle (ou le rugissement) anime meme en plein vol : la gueule et son feu. */
        static final boolean[] MOUTH = new boolean[M.name.length], BACK = new boolean[M.name.length];

        static {
            for (int i = 0; i < 10; i++) NECK[i] = M.bone("neck_" + (i + 1));
            NECK[10] = HEAD;
            for (int i = 0; i < 80; i++) BACK[SPINE[i] = M.bone(String.format("spine_%02d", i + 1))] = true;
            for (String name : new String[]{"jaw", "fx_breath", "breath_1", "breath_2", "breath_3"}) MOUTH[M.bone(name)] = true;
        }
    }

    public StormDragonRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override public ResourceLocation getTextureLocation(StormDragon dragon) { return Bones.M.texture; }

    private static float smooth(float k) { return VenomBits.smooth(k); }

    /** La force d'une attaque animee : elle monte en quatre ticks et retombe en sept. */
    static float strength(int action, float since) {
        return action == StormDragon.NONE ? 0 : smooth(since / 4) * smooth((StormDragon.ACTION_TIME - since) / 7);
    }

    @Override
    public void render(StormDragon dragon, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Shot s = new Shot();
        s.partialTick = partialTick;
        s.time = dragon.tickCount + partialTick;
        s.stride = Mth.lerp(partialTick, dragon.strideO, dragon.stride);
        s.fly = dragon.flight(partialTick);
        s.near = Mth.lerp(partialTick, dragon.nearO, dragon.near);
        s.action = dragon.action;
        s.since = s.time - dragon.actionStart;
        s.act = strength(s.action, s.since);
        s.yaw = Mth.rotLerp(partialTick, dragon.yRotO, dragon.getYRot());
        s.pitch = Mth.lerp(partialTick, dragon.xRotO, dragon.getXRot()) * s.fly;
        s.look = Mth.wrapDegrees(Mth.rotLerp(partialTick, dragon.yHeadRotO, dragon.yHeadRot) - s.yaw) * (1 - s.act);
        s.dying = dragon.deathTime > 0 ? Math.min(1, (dragon.deathTime + partialTick) / StormDragon.DEATH_TIME) : 0;
        s.hurt = dragon.hurtTime > 0;
        s.trail = dragon.trail;
        draw(s, pose, buffers, light);
        super.render(dragon, entityYaw, partialTick, pose, buffers, light);
    }

    static void draw(Shot s, PoseStack pose, MultiBufferSource buffers, int light) {
        // a la mort, il palit par eclats puis s'efface
        int alpha = (int) (255 * (1 - smooth((s.dying - 0.45F) / 0.5F)));
        if (alpha < 6) return;
        ZoanModel m = Bones.M;
        int n = m.name.length;
        float fly = s.fly, still = 1 - fly, calm = 1 - s.act;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        // en vol, une attaque n'anime que la gueule : le corps continue de voler
        m.anims.get("idle").apply(s.time / 20F, still * calm, still * calm, Bones.MOUTH, r, move, size);
        m.anims.get("fly").apply(s.stride, fly, fly * calm, Bones.MOUTH, r, move, size);
        if (s.act > 0) m.anims.get(s.action == StormDragon.BREATH ? "fire_breath" : "lightning").apply(s.since / 20F, still * s.act, s.act, Bones.MOUTH, r, move, size);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);
        neck(m, turn, s.look, s.nod + 10 * s.bite);
        turn[Bones.JAW].rotateX(-22 * s.bite * Mth.DEG_TO_RAD);
        if (fly > 0.02F && !s.trail.empty()) follow(m, turn, s);

        float white = s.dying > 0 ? 0.55F * Math.max(0, Mth.sin(s.time * 0.78F)) : 0;
        int overlay = OverlayTexture.pack(OverlayTexture.u(white), OverlayTexture.v(s.hurt && s.dying == 0));
        int lit = LightTexture.pack(Math.max(LightTexture.block(light), 7), Math.max(LightTexture.sky(light), 5));

        Vector3f bright = pose.last().transformNormal(0, 1, 0, new Vector3f());
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180F - s.yaw));
        pose.scale(UNIT * s.size, UNIT * s.size, UNIT * s.size);
        // l'animation de vol leve le corps : on le redescend pour que le poitrail reste au milieu de sa boite, un peu moins pres du sol
        pose.translate(0, CHEST_Y + 13 * s.near * fly, CHEST_Z - 15 * s.bite);
        pose.mulPose(Axis.XP.rotationDegrees(-s.pitch));
        pose.translate(0, -CHEST_Y - 18 * fly, -CHEST_Z);
        for (int pass = 0; pass < 2; pass++) {
            ResourceLocation texture = pass == 0 ? m.texture : m.glowTexture;
            VertexConsumer consumer = buffers.getBuffer(alpha < 255 ? RenderType.entityTranslucent(texture) : RenderType.entityCutoutNoCull(texture));
            for (int i = 0; i < n; i++) if (m.parent[i] < 0) bone(m, i, turn, move, size, pose, consumer, pass, overlay, lit, alpha, bright, s);
        }
        pose.popPose();
    }

    /** Ce cap et cette assiette, du repere du modele (avant = -Z) a celui du monde. */
    private static Quaternionf heading(float yaw, float pitch) {
        return new Quaternionf().rotationY((180 - yaw) * Mth.DEG_TO_RAD).rotateX(-pitch * Mth.DEG_TO_RAD);
    }

    /** Le cou se tourne et se baisse, chaque vertebre un peu plus que la precedente. */
    private static void neck(ZoanModel m, Quaternionf[] turn, float look, float nod) {
        if (Math.abs(look) < 0.5F && Math.abs(nod) < 0.5F) return;
        Quaternionf old = new Quaternionf(turn[m.parent[Bones.BODY]]).mul(turn[Bones.BODY]), before = new Quaternionf(old);
        for (int k = 0; k < Bones.NECK.length; k++) {
            int i = Bones.NECK[k];
            float share = smooth((k + 1F) / Bones.NECK.length) * Mth.DEG_TO_RAD;
            old.mul(turn[i]);
            Quaternionf now = new Quaternionf().rotationY(-look * share).rotateX(-nod * share).mul(old);
            turn[i] = before.conjugate().mul(now);
            before = new Quaternionf(now);
        }
    }

    /** Chaque vertebre du dos prend le cap et l'assiette que le poitrail avait en passant la ou elle est ; au ras du sol, le dos ondule moins. */
    private static void follow(ZoanModel m, Quaternionf[] turn, Shot s) {
        float[] head = s.trail.heading(0, s.partialTick);
        float flat = 0.65F * s.near * s.fly;
        Quaternionf home = heading(head[0], head[1] * s.fly).conjugate(), straight = new Quaternionf();
        Quaternionf old = new Quaternionf(turn[m.parent[Bones.BODY]]).mul(turn[Bones.BODY]), before = new Quaternionf(old);
        for (int i : Bones.SPINE) {
            old.mul(turn[i]);
            float[] h = s.trail.heading((m.pivot[i][2] - m.pivot[Bones.BODY][2]) / 16, s.partialTick);
            Quaternionf now = new Quaternionf(home).mul(heading(head[0] + (h[0] - head[0]) * s.fly, h[1] * s.fly)).mul(new Quaternionf(old).slerp(straight, flat));
            turn[i] = before.conjugate().mul(now);
            before = new Quaternionf(now);
        }
    }

    private static void bone(ZoanModel m, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, VertexConsumer consumer,
                             int pass, int overlay, int light, int alpha, Vector3f bright, Shot s) {
        float[] o = m.pivot[i], d = move[i], k = size[i];
        // le feu et les eclairs au repos sont reduits a rien : inutile de les dessiner
        if (k[0] < 0.05F) return;
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        boolean hidden = s.clear > 0 && Bones.BACK[i] && pose.last().pose().getTranslation(new Vector3f()).length() < s.clear;
        pose.mulPose(turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        if (i == Bones.HEAD && pass == 0) {
            float[] f = m.pivot[Bones.FIRE];
            pose.last().pose().transformPosition(f[0], f[1], f[2], s.mouth);
            pose.last().pose().transformDirection(JET, s.jet).normalize();
        }
        if (!hidden) {
            if (pass == 0) {
                emit(m.solid[i], pose.last(), consumer, overlay, light, alpha, null);
                emit(m.glow[i], pose.last(), consumer, overlay, LightTexture.FULL_BRIGHT, alpha, bright);
            } else emit(m.partial[i], pose.last(), consumer, overlay, LightTexture.FULL_BRIGHT, alpha, bright);
        }
        for (int child : m.children[i]) bone(m, child, turn, move, size, pose, consumer, pass, overlay, light, alpha, bright, s);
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
