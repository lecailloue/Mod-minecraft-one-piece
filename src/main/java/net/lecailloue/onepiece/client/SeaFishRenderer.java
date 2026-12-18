package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SeaFish;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Dessine les animaux de mer en petits cubes ; le corps ondule (ou bat des ailes pour la raie). */
public class SeaFishRenderer extends EntityRenderer<SeaFish> {
    private static final Vector3f camera = new Vector3f();

    public SeaFishRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.2F;
    }

    @Override
    public void render(SeaFish fish, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        FishModel model = FishModel.of(fish.kind());
        float age = fish.tickCount + partialTick;
        float yRot = Mth.rotLerp(partialTick, fish.yRotO, fish.getYRot()), xRot = Mth.lerp(partialTick, fish.xRotO, fish.getXRot());
        float dying = fish.deathTime > 0 ? Math.min(fish.deathTime + partialTick, 20) / 20F : 0;
        boolean wet = fish.isInWater();
        int lit = LightTexture.pack(Math.max(LightTexture.block(light), 6), Math.max(LightTexture.sky(light), 9));
        pose.pushPose();
        pose.translate(0, fish.getBbHeight() / 2, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        pose.mulPose(Axis.XP.rotationDegrees(xRot));
        if (dying > 0 || !wet) pose.mulPose(Axis.ZP.rotationDegrees(Math.max(dying, wet ? 0 : 1) * 85));
        pose.scale(model.unit, model.unit, model.unit);

        float length = model.zMax - model.zMin, phase = age * model.speed * (wet && dying == 0 ? 1 : 0.2F);
        float middle = (model.zMax + model.zMin) / 2;
        PoseStack.Pose last = pose.last();
        Matrix4f matrix = last.pose();
        new Matrix4f(matrix).invert().transformPosition(camera.set(0, 0, 0));
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        int overlay = LivingEntityRenderer.getOverlayCoords(fish, 0);
        float[] c = model.corners;
        for (int f = 0; f < model.faces; f++) {
            int s = model.side[f], b = f * 12;
            int[] n = FishModel.NORMAL[s];
            float dot = n[0] * (camera.x - c[b]) + n[1] * (camera.y - c[b + 1]) + n[2] * (camera.z - c[b + 2]);
            if (dot <= 0) continue;
            int argb = model.argb[f];
            int l = model.glow[f] ? LightTexture.FULL_BRIGHT : lit;
            for (int k = 0; k < 4; k++) {
                float x = c[b + k * 3], y = c[b + k * 3 + 1], z = c[b + k * 3 + 2];
                float tail = Mth.clamp((model.zMax - z) / length, 0, 1);
                switch (model.wave) {
                    case LATERAL -> x += model.amp * length * (float) Math.pow(tail, 1.4) * Mth.sin(phase - tail * 5.5F);
                    case VERTICAL -> y += model.amp * length * (float) Math.pow(tail, 1.4) * Mth.sin(phase - tail * 5.5F);
                    case FLAP -> y += model.amp * model.xMax * (float) Math.pow(Math.abs(x) / model.xMax, 1.6) * Mth.sin(phase * 1.2F);
                    default -> { }
                }
                // le centre du corps est au centre de la boite
                consumer.addVertex(last, x, y, z - middle)
                        .setColor((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, 255)
                        .setUv(0.5F, 0.5F).setOverlay(overlay).setLight(l).setNormal(last, n[0], n[1], n[2]);
            }
        }
        pose.popPose();
        super.render(fish, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(SeaFish fish) { return Shapes.PLAIN; }
}
