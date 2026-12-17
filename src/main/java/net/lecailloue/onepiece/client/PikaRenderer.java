package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.PikaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La lumiere de Kizaru. */
public class PikaRenderer extends EntityRenderer<PikaEntity> {
    private static final Mesh ROD = Mesh.cone(v(0, 0, 0), v(0, 0, 1), 1, 1, 12, false);
    private static final Mesh MIRROR_EDGE = Mesh.torus(1, 0.07F, 32, 6);

    public PikaRenderer(EntityRendererProvider.Context context) { super(context); }

    private static void rod(PoseStack pose, MultiBufferSource buffers, float radius, float length, int argb) {
        pose.pushPose();
        pose.scale(radius, radius, length);
        Shapes.shine(ROD, pose, buffers, argb);
        pose.popPose();
    }

    @Override
    public void render(PikaEntity light_, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = light_.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-light_.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(light_.getXRot()));
        switch (light_.kind()) {
            case BEAM -> {
                float left = Mth.clamp((PikaEntity.BEAM_TIME + 1 - age) / 6, 0, 1), length = light_.value();
                float wide = 0.6F + 0.4F * left;
                rod(pose, buffers, 0.09F * wide, length, fade(0xFFFFFFF0, left * 2));
                rod(pose, buffers, 0.2F * wide, length, fade(0xA8FFF070, left));
                rod(pose, buffers, 0.38F * wide, length, fade(0x58FFC800, left));
                orb(pose, buffers, 0, 0, 0, 0.3F * left, 0xD0FFFFC0);
                orb(pose, buffers, 0, 0, length, 0.9F * wide, fade(0xA0FFF090, left));
                var glow = Shapes.glow(buffers);
                for (int i = 0; i < 7; i++) {
                    float a = i * Mth.TWO_PI / 7;
                    Shapes.stroke(glow, pose.last(), v(0, 0, length), v(Mth.cos(a) * 2.2F, Mth.sin(a) * 2.2F, length), 0.12F * left, 0xE0FFF8B0);
                }
            }
            case BULLET -> {
                if (age < light_.aux()) {
                    // le joyau se forme avant de partir
                    // une petite etoile qui scintille
                    float grow = Mth.clamp(age / 4, 0.2F, 1);
                    float twinkle = 0.8F + 0.2F * Mth.sin(age * 1.7F + light_.getId());
                    orb(pose, buffers, 0, 0, 0, 0.08F * grow, 0xFFFFFFF0);
                    orb(pose, buffers, 0, 0, 0, 0.17F * grow, 0x48FFE850);
                    var glow = Shapes.glow(buffers);
                    for (int i = 0; i < 4; i++) {
                        float a = i * Mth.HALF_PI + age * 0.15F, far = 0.5F * grow * twinkle;
                        Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(Mth.cos(a) * far, Mth.sin(a) * far, 0), 0.07F * grow, 0xF0FFFFD0);
                    }
                } else {
                    pose.pushPose();
                    pose.scale(0.13F, 0.13F, 0.45F);
                    Shapes.shine(ORB, pose, buffers, 0xFFFFFFD0);
                    pose.popPose();
                    orb(pose, buffers, 0, 0, 0, 0.19F, 0x60FFD820);
                    var glow = Shapes.glow(buffers);
                    Shapes.stroke(glow, pose.last(), v(0, 0, -2.4F), v(0, 0, 0), 0.16F, 0x90FFE860);
                }
            }
            case MIRROR -> {
                float done = age / PikaEntity.MIRROR_TIME, left = Mth.clamp((1 - done) * 1.6F, 0, 1);
                float size = 0.6F + 1.2F * Mth.sqrt(Mth.clamp(done, 0, 1));
                pose.pushPose();
                pose.mulPose(Axis.ZP.rotationDegrees(age * 12));
                pose.scale(size, size, size);
                Shapes.shine(MIRROR_EDGE, pose, buffers, fade(0xF0FFF4A0, left));
                pose.scale(0.93F, 0.93F, 0.04F);
                Shapes.shine(ORB, pose, buffers, fade(0x58FFFFD8, left));
                pose.popPose();
                var glow = Shapes.glow(buffers);
                for (int i = 0; i < 8; i++) {
                    float a = i * Mth.TWO_PI / 8 + 0.3F, far = size * (i % 2 == 0 ? 2 : 1.35F);
                    Shapes.stroke(glow, pose.last(), v(0, 0, 0), v(Mth.cos(a) * far, Mth.sin(a) * far, 0), 0.14F * left, fade(0xD0FFFFE0, left));
                }
            }
        }
        pose.popPose();
        super.render(light_, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(PikaEntity light_) { return Shapes.PLAIN; }
}
