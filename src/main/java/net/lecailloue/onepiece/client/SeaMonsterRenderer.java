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
 * Un monstre marin geant, fait de cubes. Le corps ondule : chaque sommet est decale sur le cote d'une quantite
 * qui ne depend que de sa place le long du corps (donc les faces restent collees entre elles), de plus en plus
 * ample vers la queue.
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
        draw(monster.kind(), monster.tickCount + partialTick, Mth.rotLerp(partialTick, monster.yRotO, monster.getYRot()),
                Mth.lerp(partialTick, monster.xRotO, monster.getXRot()),
                monster.deathTime > 0 ? Math.min(monster.deathTime + partialTick, 20) / 20F : 0,
                LivingEntityRenderer.getOverlayCoords(monster, 0), pose, buffers, light);
        super.render(monster, yaw, partialTick, pose, buffers, light);
    }

    /** Dessine le monstre dans le repere de l'entite (pieds au centre, avant vers +Z). */
    static void draw(SeaMonster.Kind kind, float age, float yRot, float xRot, float dying, int overlay,
                     PoseStack pose, MultiBufferSource buffers, int light) {
        if (kind == SeaMonster.Kind.KRAKEN) {
            SeaFishRenderer.draw(FishModel.kraken(), age, yRot, xRot, dying, true, overlay, pose, buffers, light, SeaMonster.HEIGHT / 2, 0);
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

        // la vague : une valeur par demi-bloc le long du corps
        int span = model.zMax - model.zMin;
        float[] shift = new float[span + 1];
        float length = span / 2F, amplitude = length * 0.05F * (dying > 0 ? 0.3F : 1), phase = age * 0.115F;
        for (int i = 0; i <= span; i++) {
            float t = 1 - i / (float) span;          // 0 a la tete, 1 au bout de la queue
            shift[i] = amplitude * (0.06F + 0.94F * (float) Math.pow(t, 1.5)) * Mth.sin(phase - t * 6.6F);
        }
        float bob = Mth.sin(phase * 0.5F) * 0.8F;

        PoseStack.Pose last = pose.last();
        Matrix4f matrix = last.pose();
        new Matrix4f(matrix).invert().transformPosition(camera.set(0, 0, 0));
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        float[] c = model.corners;
        for (int f = 0; f < model.faces; f++) {
            int s = model.side[f], b = f * 12;
            int[] n = SeaModel.NORMAL[s];
            // les faces tournees dos a la camera ne servent a rien
            float dot = n[0] * (camera.x - c[b]) + n[1] * (camera.y - c[b + 1]) + n[2] * (camera.z - c[b + 2]);
            if (dot <= 0) continue;
            int argb = model.argb[f];
            int l = model.glow[f] ? LightTexture.FULL_BRIGHT : lit;
            for (int k = 0; k < 4; k++) {
                float x = c[b + k * 3], y = c[b + k * 3 + 1], z = c[b + k * 3 + 2];
                int index = Mth.clamp(Math.round(z * 2) - model.zMin, 0, span);
                consumer.addVertex(last, x + shift[index], y + bob * (1 - Math.abs(z) / length), z)
                        .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, 255)
                        .setUv(0.5F, 0.5F).setOverlay(overlay).setLight(l).setNormal(last, n[0], n[1], n[2]);
            }
        }
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(SeaMonster monster) { return Shapes.PLAIN; }
}
