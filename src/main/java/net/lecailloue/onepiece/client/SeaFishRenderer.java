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
    /** Reglages du kraken pour l'image en cours : morsure, virage, vitesse (0 pour tous les autres animaux). */
    static float lunge, bend, pace;

    public SeaFishRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.2F;
    }

    @Override
    public void render(SeaFish fish, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float yRot = Mth.rotLerp(partialTick, fish.yRotO, fish.getYRot()), xRot = Mth.lerp(partialTick, fish.xRotO, fish.getXRot());
        float dying = fish.deathTime > 0 ? Math.min(fish.deathTime + partialTick, 20) / 20F : 0;
        boolean walking = fish.getDeltaMovement().horizontalDistanceSqr() > 1.0E-5;
        // un crabe reste debout, sur ses pattes ; il ne bouge ses pattes que lorsqu'il marche
        draw(FishModel.of(fish.kind()), fish.crab() && !walking ? 0 : fish.tickCount + partialTick, yRot, fish.crab() ? 0 : xRot, dying,
                fish.isInWater() || fish.crab(), LivingEntityRenderer.getOverlayCoords(fish, 0),
                pose, buffers, light, fish.getBbHeight() / 2, fish.getId());
        super.render(fish, yaw, partialTick, pose, buffers, light);
    }

    /** Dessine un modele de cubes ; centerY : hauteur du centre du corps au-dessus des pieds. */
    static void draw(FishModel model, float age, float yRot, float xRot, float dying, boolean wet, int overlay,
                     PoseStack pose, MultiBufferSource buffers, int light, float centerY, int seed) {
        int lit = LightTexture.pack(Math.max(LightTexture.block(light), 6), Math.max(LightTexture.sky(light), 9));
        pose.pushPose();
        pose.translate(0, centerY, 0);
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
        float[] c = model.corners;
        float pulse = 1 + model.amp * Mth.sin(phase);
        for (int f = 0; f < model.faces; f++) {
            int s = model.side[f], b = f * 12;
            int[] n = FishModel.NORMAL[s];
            float vx = camera.x - c[b], vy = camera.y - c[b + 1], vz = camera.z - c[b + 2];
            float dot = n[0] * vx + n[1] * vy + n[2] * vz;
            // prudent : la bete se deforme, une face un peu de travers peut encore se voir (on ne retire que celles bien de dos)
            // (le kraken se deforme trop : ses tentacules retournent des faces, il les garde toutes pour ne jamais etre troue)
            if (model.wave != FishModel.Wave.KRAKEN && dot < -0.5F * Mth.sqrt(vx * vx + vy * vy + vz * vz)) continue;
            int argb = model.argb[f];
            int red = (argb >> 16) & 255, green = (argb >> 8) & 255, blue = argb & 255;
            int l = lit;
            if (model.glow[f]) {
                // les parties lumineuses scintillent chacune a son rythme
                float twinkle = 0.62F + 0.38F * Mth.sin(age * 0.23F + (f * 37 + seed * 11) % 100 * 0.37F);
                red = (int) (red * twinkle);
                green = (int) (green * twinkle);
                blue = (int) (blue * twinkle);
                l = LightTexture.FULL_BRIGHT;
            }
            for (int k = 0; k < 4; k++) {
                float x = c[b + k * 3], y = c[b + k * 3 + 1], z = c[b + k * 3 + 2];
                float tail = Mth.clamp((model.zMax - z) / length, 0, 1);
                switch (model.wave) {
                    case LATERAL -> x += model.amp * length * (float) Math.pow(tail, 1.4) * Mth.sin(phase - tail * 5.5F);
                    case VERTICAL -> y += model.amp * length * (float) Math.pow(tail, 1.4) * Mth.sin(phase - tail * 5.5F);
                    case FLAP -> y += model.amp * model.xMax * (float) Math.pow(Math.abs(x) / model.xMax, 1.6) * Mth.sin(phase * 1.2F);
                    case PULSE -> {
                        // la cloche se contracte et se detend, les tentacules suivent avec retard
                        float k2 = y > 0 ? pulse : 1 + (pulse - 1) * 0.35F;
                        x *= k2;
                        z = middle + (z - middle) * k2;
                        if (y < 0) y += 0.8F * Mth.sin(phase - 1F) * (-y / 14F);
                    }
                    case KRAKEN -> {
                        // le manteau respire ; chaque tentacule ondule a son rythme, de plus en plus vers le bout
                        float dz = z - 3F, rad = (float) Math.sqrt(x * x + dz * dz);
                        if (y > -5F) {
                            float breathe = 1 + 0.035F * Mth.sin(age * 0.11F) + 0.10F * lunge * Mth.sin(lunge * Mth.PI);
                            y = 6F + (y - 6F) * breathe;
                            x *= 1 + 0.5F * (breathe - 1);
                            x += 0.6F * Mth.sin(age * 0.07F);
                        } else {
                            float reach = Mth.clamp((rad - 6F) / 80F, 0, 1), side = x / Math.max(rad, 6F);
                            float vigour = (0.8F + 0.4F * Math.min(pace, 1.8F)) * (1 + 0.8F * lunge);
                            // une seule onde douce qui descend le long de tous les tentacules, presque en phase entre voisins
                            float wave = age * 0.1F - rad * 0.06F + side * 0.5F;
                            x += 8F * vigour * (float) Math.pow(reach, 1.3) * Mth.sin(wave) + bend * 22F * reach * reach;
                            y += 4F * vigour * (float) Math.pow(reach, 1.2) * Mth.sin(wave - 1.1F);
                            z += lunge * 24F * reach;
                        }
                    }
                    default -> { }
                }
                consumer.addVertex(last, x, y, z - middle)
                        .setColor(red, green, blue, 255)
                        .setUv(0.5F, 0.5F).setOverlay(overlay).setLight(l).setNormal(last, n[0], n[1], n[2]);
            }
        }
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(SeaFish fish) { return Shapes.PLAIN; }
}
