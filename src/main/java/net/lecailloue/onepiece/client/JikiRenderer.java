package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.JikiEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Ferraille, bras geant, taureau de metal et canon. */
public class JikiRenderer extends EntityRenderer<JikiEntity> {
    public JikiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(JikiEntity jiki, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = jiki.tickCount + partialTick;
        if (jiki.kind() == JikiEntity.Kind.SCRAP && jiki.tickCount <= jiki.aux()) return;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-jiki.getYRot()));
        switch (jiki.kind()) {
            case SCRAP -> {
                pose.mulPose(Axis.XP.rotationDegrees(age * 40));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 25));
                Boxes.draw(pose, buffers, light, Boxes.scrap(), 0, 0, 0, 0.35F, 0.12F, 0.5F);
                Boxes.draw(pose, buffers, light, Boxes.dark(), 0.1F, 0.1F, 0, 0.12F, 0.3F, 0.12F);
            }
            case GIBSON -> {
                // part de l'epaule droite, s'allonge, frappe, puis se rentre
                float extend = age < 10 ? Mth.sin(age / 10F * Mth.HALF_PI) : age < 16 ? 1 : Math.max(0, 1 - (age - 16) / 6F);
                float length = 1 + 5.5F * extend;
                pose.translate(-0.5F, 0, 0);
                int pieces = 7;
                for (int i = 0; i < pieces; i++) {
                    float z = length * (i + 0.5F) / pieces;
                    float size = 0.45F + 0.07F * i;
                    Boxes.draw(pose, buffers, light, i % 2 == 0 ? Boxes.scrap() : Boxes.dark(),
                            i % 2 * 0.1F, (i % 3 - 1) * 0.07F, z, size, size, length / pieces + 0.1F);
                }
                Boxes.draw(pose, buffers, light, Boxes.dark(), 0, 0, length + 0.6F, 1.6F, 1.4F, 1.2F);
                for (int i = 0; i < 4; i++) Boxes.draw(pose, buffers, light, Boxes.scrap(), -0.55F + i * 0.37F, 0.2F, length + 1.35F, 0.3F, 0.8F, 0.4F);
            }
            case BULL -> {
                float run = Mth.sin(age * 1.2F) * 0.25F;
                Boxes.draw(pose, buffers, light, Boxes.dark(), 0, 1.15F, -0.2F, 1.3F, 1.1F, 1.9F);
                Boxes.draw(pose, buffers, light, Boxes.scrap(), 0, 1.35F, 1.1F, 0.9F, 0.9F, 0.8F);
                Boxes.draw(pose, buffers, light, Boxes.scrap(), 0, 1.8F, -0.3F, 1.0F, 0.3F, 1.0F);
                for (int side = -1; side <= 1; side += 2) {
                    Boxes.draw(pose, buffers, light, Boxes.scrap(), side * 0.65F, 1.7F, 1.15F, 0.55F, 0.2F, 0.2F);
                    Boxes.draw(pose, buffers, light, Boxes.scrap(), side * 0.95F, 1.95F, 1.35F, 0.18F, 0.55F, 0.18F);
                    Boxes.draw(pose, buffers, light, Boxes.scrap(), side * 0.45F, 0.35F, 0.5F + side * run, 0.35F, 0.7F, 0.35F);
                    Boxes.draw(pose, buffers, light, Boxes.scrap(), side * 0.45F, 0.35F, -0.9F - side * run, 0.35F, 0.7F, 0.35F);
                }
            }
            case BEAM -> {
                pose.mulPose(Axis.XP.rotationDegrees(jiki.getXRot()));
                // les deux rails du canon
                for (int side = -1; side <= 1; side += 2) {
                    Boxes.draw(pose, buffers, light, Boxes.dark(), side * 0.45F, 0, 0, 0.25F, 0.35F, 2.4F);
                    Boxes.draw(pose, buffers, light, Boxes.scrap(), side * 0.45F, 0.25F, -0.6F, 0.35F, 0.2F, 0.8F);
                }
                float length = jiki.value();
                if (length <= 0) {
                    float size = 0.1F + 0.5F * Math.min(1, age / JikiEntity.CHARGE);
                    pose.mulPose(Axis.ZP.rotationDegrees(age * 30));
                    Boxes.draw(pose, buffers, LightTexture.FULL_BRIGHT, Boxes.beam(), 0, 0, 0.6F, size, size, size);
                } else {
                    float width = 0.55F * Math.max(0.2F, 1 - Math.max(0, age - JikiEntity.CHARGE) / 14F);
                    Boxes.draw(pose, buffers, LightTexture.FULL_BRIGHT, Boxes.beam(), 0, 0, length / 2, width, width, length);
                }
            }
        }
        pose.popPose();
        super.render(jiki, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(JikiEntity jiki) { return TextureAtlas.LOCATION_BLOCKS; }
}
