package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SeaMonster;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Un monstre marin geant, fait de cubes. Chaque sommet est decale d'une quantite qui ne depend que de sa place
 * (donc les faces restent collees entre elles) : le corps ondule en suivant sa propre courbe, la tete frappe quand
 * il mord, il se courbe dans les virages, et tout ce qui depasse du corps (nageoires, cotes, pointes, rubans)
 * bat a part.
 */
public class SeaMonsterRenderer extends EntityRenderer<SeaMonster> {
    private static final Vector3f camera = new Vector3f();

    public SeaMonsterRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public boolean shouldRender(SeaMonster monster, Frustum frustum, double x, double y, double z) {
        return true;
    }

    @Override
    public void render(SeaMonster monster, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float lunge = monster.lunge > 0 ? Mth.clamp((monster.lunge - partialTick) / SeaMonster.LUNGE_TIME, 0, 1) : 0;
        draw(monster.kind(), monster.tickCount + partialTick, Mth.rotLerp(partialTick, monster.yRotO, monster.getYRot()),
                Mth.lerp(partialTick, monster.xRotO, monster.getXRot()),
                monster.deathTime > 0 ? Math.min(monster.deathTime + partialTick, 20) / 20F : 0,
                LivingEntityRenderer.getOverlayCoords(monster, 0), pose, buffers, light,
                lunge, monster.bend, Mth.clamp(monster.pace / (float) monster.kind().speed, 0, 1.8F));
        super.render(monster, yaw, partialTick, pose, buffers, light);
    }

    /** Reglages du mouvement de chaque espece : nageoires qui battent, pointes qui ondulent, force de la nage. */
    private static float[] tuning(SeaMonster.Kind kind) {
        // {battement des nageoires, balancement des pointes et rubans, amplitude de la nage}
        return switch (kind) {
            case BONE_EEL -> new float[]{0.08F, 0.24F, 1.2F};
            case SWORDFISH -> new float[]{0.26F, 0.12F, 1.0F};
            case RIBBONFISH -> new float[]{0.10F, 0.34F, 1.3F};
            case CLOUD_DRAGON -> new float[]{0.12F, 0.30F, 1.2F};
            case MORAY -> new float[]{0.10F, 0.14F, 1.3F};
            case HAMMER_SHARK -> new float[]{0.28F, 0.10F, 1.0F};
            case ICE_SERPENT -> new float[]{0.05F, 0.08F, 1.1F};
            default -> new float[]{0.1F, 0.1F, 1F};
        };
    }

    private static float smooth(float a, float b, float v) {
        float t = Mth.clamp((v - a) / (b - a), 0, 1);
        return t * t * (3 - 2 * t);
    }

    /** Comme sample, mais la ligne de base (droite entre les deux bouts) est retiree au point demande. */
    private static float sampleCurve(float[] a, float at, int span) {
        float j = Mth.clamp(at, 0, span);
        return sample(a, j) - (a[0] + (a[span] - a[0]) * j / span);
    }

    /** La valeur du tableau entre deux cases. */
    private static float sample(float[] a, float at) {
        float c = Mth.clamp(at, 0, a.length - 1);
        int i = (int) c;
        return i >= a.length - 1 ? a[a.length - 1] : a[i] + (a[i + 1] - a[i]) * (c - i);
    }

    /**
     * Dessine le monstre dans le repere de l'entite (pieds au centre, avant vers +Z).
     * lunge : 1 quand il vient de mordre, 0 au repos ; bend : virage en cours (-1 a 1) ; pace : vitesse de nage.
     */
    static void draw(SeaMonster.Kind kind, float age, float yRot, float xRot, float dying, int overlay,
                     PoseStack pose, MultiBufferSource buffers, int light, float lunge, float bend, float pace) {
        if (kind == SeaMonster.Kind.KRAKEN) {
            SeaFishRenderer.lunge = lunge;
            SeaFishRenderer.bend = bend;
            SeaFishRenderer.pace = pace;
            SeaFishRenderer.draw(FishModel.kraken(), age, yRot, xRot, dying, true, overlay, pose, buffers, light, SeaMonster.HEIGHT / 2, 0);
            SeaFishRenderer.lunge = 0;
            SeaFishRenderer.bend = 0;
            SeaFishRenderer.pace = 0;
            return;
        }
        SeaModel model = SeaModel.of(kind);
        // le fond de l'eau est sombre : on garde un minimum de lumiere pour que l'on voie la bete
        int lit = LightTexture.pack(Math.max(LightTexture.block(light), 9), Math.max(LightTexture.sky(light), 11));
        pose.pushPose();
        pose.translate(0, SeaMonster.HEIGHT / 2, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        pose.mulPose(Axis.XP.rotationDegrees(xRot));
        if (dying > 0) pose.mulPose(Axis.ZP.rotationDegrees(dying * 85));
        pose.translate(0, -SeaMonster.HEIGHT / 2, 0);

        // ---- le mouvement, calcule une fois par demi-bloc le long du corps
        int span = model.zMax - model.zMin;
        float[] tune = tuning(kind);
        float length = span / 2F, calm = dying > 0 ? 0.3F : 1;
        // il nage plus fort quand il avance vite
        float power = (0.7F + 0.4F * Math.min(pace, 1.8F)) * calm;
        float phase = age * 0.125F;
        // le corps ondule surtout de droite a gauche, comme un serpent qui nage
        float amplitude = length * 0.085F * tune[2] * power;
        // les courbes du corps glissent le long de leur propre ligne : le serpent ondule vraiment
        float slide = length * 0.07F * Mth.sin(phase) * power;
        float flapSpeed = 0.9F + 0.35F * Math.min(pace, 1.8F);
        float[] shiftX = new float[span + 1], shiftY = new float[span + 1], shiftZ = new float[span + 1];
        float[] flap = new float[span + 1], sway = new float[span + 1];
        for (int i = 0; i <= span; i++) {
            float t = 1 - i / (float) span;          // 0 a la tete, 1 au bout de la queue
            float env = 0.1F + 0.9F * (float) Math.pow(t, 1.4);
            float wave = amplitude * env * Mth.sin(phase - t * 6.6F);
            float follow = (0.25F + 0.75F * t) * (sample(model.centerX, i + slide * 2) - model.centerX[i]);
            // les courbes que le modele a dans le plan vertical sont couchees sur le cote : le corps serpente de droite a gauche
            float yBase = model.centerY[0] + (model.centerY[span] - model.centerY[0]) * i / (float) span;
            float flatten = model.centerY[i] - yBase;
            float coil = sampleCurve(model.centerY, i + slide * 2, span);
            float followY = -flatten;
            // virage : le corps se courbe, la queue part du cote oppose
            float turn = bend * length * 0.16F * t * t;
            // le corps monte et descend doucement, plus fort vers la queue
            float rise = amplitude * 0.06F * env * Mth.sin(phase * 0.5F - t * 4F + 1F) + Mth.sin(phase * 0.5F) * 0.12F * calm * (1 - Math.abs(i - span / 2F) / (span / 2F));
            // la morsure : la tete se rejette en arriere, puis frappe vers l'avant
            float th = smooth(0.5F, 1F, 1 - t);
            float tau = 1 - lunge;
            float rear = lunge > 0 ? Mth.sin(Math.min(tau / 0.4F, 1) * Mth.HALF_PI) * (1 - smooth(0.4F, 0.55F, tau)) : 0;
            float strike = lunge > 0 ? smooth(0.4F, 0.55F, tau) * (1 - smooth(0.7F, 1F, tau)) : 0;
            shiftX[i] = wave + follow + turn + coil;
            shiftY[i] = rise + followY + rear * length * 0.07F * th * th;
            shiftZ[i] = (strike * 0.13F - rear * 0.04F) * length * th;
            // nageoires, cotes, pointes : elles battent a part, un peu en retard sur le corps
            flap[i] = Mth.sin(phase * flapSpeed * 2.2F - t * 2.5F) * tune[0] * calm;
            sway[i] = Mth.sin(phase * 1.7F - t * 7F + 0.8F) * tune[1] * calm * (1 + 0.6F * lunge);
        }

        PoseStack.Pose last = pose.last();
        Matrix4f matrix = last.pose();
        new Matrix4f(matrix).invert().transformPosition(camera.set(0, 0, 0));
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        float[] c = model.corners;
        for (int f = 0; f < model.faces; f++) {
            int s = model.side[f], b = f * 12;
            int[] n = SeaModel.NORMAL[s];
            // les faces tournees dos a la camera ne servent a rien
            float vx = camera.x - c[b], vy = camera.y - c[b + 1], vz = camera.z - c[b + 2];
            float dot = n[0] * vx + n[1] * vy + n[2] * vz;
            // prudent : la bete se deforme, une face un peu de travers peut encore se voir (on ne retire que celles bien de dos)
            if (dot < -0.5F * Mth.sqrt(vx * vx + vy * vy + vz * vz)) continue;
            int argb = model.argb[f];
            int l = model.glow[f] ? LightTexture.FULL_BRIGHT : lit;
            for (int k = 0; k < 4; k++) {
                float x = c[b + k * 3], y = c[b + k * 3 + 1], z = c[b + k * 3 + 2];
                int index = Mth.clamp(Math.round(z * 2) - model.zMin, 0, span);
                float rx = x - model.centerX[index], ry = y - model.centerY[index];
                // ce qui depasse du coeur du corps est une nageoire, une cote, une pointe...
                float out = Math.max(Math.abs(rx), Math.abs(ry)) - model.core[index];
                float ox = shiftX[index], oy = shiftY[index];
                if (out > 0) {
                    float w = Math.min(out / 2.5F, 1);
                    // la tete du requin-marteau est rigide : seules les nageoires battent
                    if (kind == SeaMonster.Kind.HAMMER_SHARK) w *= 1 - smooth(24F, 28F, z);
                    oy += flap[index] * w * Math.abs(rx);
                    ox += sway[index] * w * Math.abs(ry);
                }
                consumer.addVertex(last, x + ox, y + oy, z + shiftZ[index])
                        .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, 255)
                        .setUv(0.5F, 0.5F).setOverlay(overlay).setLight(l).setNormal(last, n[0], n[1], n[2]);
            }
        }
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(SeaMonster monster) { return Shapes.PLAIN; }
}
