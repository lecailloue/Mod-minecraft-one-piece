package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.YamiEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Tourbillons, trou noir et debris, dessines avec des paves sombres. */
public class YamiRenderer extends EntityRenderer<YamiEntity> {
    public YamiRenderer(EntityRendererProvider.Context context) { super(context); }

    /** Spirale a plat : quatre bras qui tournent. */
    private static void spiral(PoseStack pose, MultiBufferSource buffers, int light, float radius, float spin, float y,
                               BlockState state, float thickness) {
        for (int arm = 0; arm < 4; arm++) {
            for (int i = 1; i <= 8; i++) {
                float r = radius * i / 8F;
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(spin + arm * 90 + i * 28));
                Boxes.draw(pose, buffers, light, state, r, y, 0, radius / 7F, thickness, 0.12F + r * 0.18F);
                pose.popPose();
            }
        }
    }

    @Override
    public void render(YamiEntity yami, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        BlockState dark = OnePieceMod.DARK_BLOCK.get().defaultBlockState();
        BlockState glow = OnePieceMod.DARK_GLOW_BLOCK.get().defaultBlockState();
        float age = yami.tickCount + partialTick;
        Entity owner = yami.level().getEntity(yami.ownerId());
        pose.pushPose();
        switch (yami.kind()) {
            case VORTEX -> {
                Entity target = yami.level().getEntity(yami.aux());
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(-yami.getYRot()));
                pose.translate(0, 0, 0.9);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                spiral(pose, buffers, light, 0.9F, age * 30, 0, dark, 0.1F);
                Boxes.draw(pose, buffers, light, glow, 0, 0, 0, 0.3F, 0.15F, 0.3F);
                pose.popPose();
                if (target != null && owner != null) {
                    // le flux de tenebres entre la main et la cible
                    Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0).subtract(yami.getPosition(partialTick));
                    for (int i = 1; i < 14; i++) {
                        Vec3 p = to.scale(i / 14.0);
                        float wobble = Mth.sin(age * 0.9F + i) * 0.25F;
                        float size = 0.18F + 0.16F * Mth.sin(age * 0.6F + i * 1.7F);
                        Boxes.draw(pose, buffers, light, i % 4 == 0 ? glow : dark,
                                (float) p.x + wobble, (float) p.y + wobble * 0.5F, (float) p.z - wobble, size, size, size);
                    }
                }
            }
            case HOLE -> {
                float radius = (float) Math.min(YamiEntity.HOLE_RADIUS, 1.5 + age * 0.35);
                // le disque noir, en tranches
                int slices = 16;
                for (int i = 0; i < slices; i++) {
                    float x = -radius + (i + 0.5F) * 2 * radius / slices;
                    float half = Mth.sqrt(Math.max(0, radius * radius - x * x));
                    Boxes.draw(pose, buffers, light, dark, x, 0.03F + (i % 2) * 0.004F, 0, 2 * radius / slices, 0.05F, 2 * half);
                }
                spiral(pose, buffers, light, radius, age * 8, 0.1F, glow, 0.04F);
                for (int i = 0; i < 18; i++) {
                    float angle = i * 2.4F + age * 0.08F;
                    float r = radius * ((i * 7) % 18 + 1) / 19F;
                    float height = 0.3F + 0.6F * Mth.abs(Mth.sin(age * 0.2F + i));
                    Boxes.draw(pose, buffers, light, dark, Mth.cos(angle) * r, height / 2, Mth.sin(angle) * r, 0.18F, height, 0.18F);
                }
            }
            case SHIELD -> {
                for (int i = 0; i < 10; i++) {
                    float angle = age * 0.25F + i * Mth.TWO_PI / 10;
                    float y = 0.4F + (i % 3) * 0.6F + Mth.sin(age * 0.3F + i) * 0.15F;
                    Boxes.draw(pose, buffers, light, i % 3 == 0 ? glow : dark, Mth.cos(angle) * 1.3F, y, Mth.sin(angle) * 1.3F, 0.22F, 0.34F, 0.22F);
                }
            }
            case BURST -> {
                int pieces = yami.aux();
                for (int i = 0; i < pieces; i++) {
                    float angle = i * 2.39996F;
                    float distance = age * (0.45F + (i % 5) * 0.08F);
                    float y = (i % 4) * 0.45F + age * 0.06F * (i % 3) - age * age * 0.006F;
                    float size = 0.25F + (i % 3) * 0.12F;
                    pose.pushPose();
                    pose.translate(Mth.cos(angle) * distance, y, Mth.sin(angle) * distance);
                    pose.mulPose(Axis.XP.rotationDegrees(age * 30 + i * 40));
                    Boxes.draw(pose, buffers, light, i % 3 == 0 ? Boxes.dark() : dark, 0, 0, 0, size, size, size);
                    pose.popPose();
                }
            }
            case FIST -> {
                pose.mulPose(Axis.YP.rotationDegrees(-yami.getYRot()));
                float grow = Math.min(1, age / 5F);
                pose.scale(grow, grow, grow);
                Boxes.draw(pose, buffers, light, dark, 0, 0, 0, 0.9F, 0.8F, 0.8F);
                for (int i = 0; i < 4; i++) Boxes.draw(pose, buffers, light, dark, -0.33F + i * 0.22F, 0.1F, 0.55F, 0.2F, 0.55F, 0.3F);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                spiral(pose, buffers, light, 1.3F, age * 40, 0, glow, 0.06F);
            }
        }
        pose.popPose();
        super.render(yami, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(YamiEntity yami) { return TextureAtlas.LOCATION_BLOCKS; }
}
