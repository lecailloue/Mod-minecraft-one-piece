package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SoruEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/** Un bloc avec un visage, et les attributs de son ame. Dans le repere dessine, +z est la face. */
public class SoruRenderer extends EntityRenderer<SoruEntity> {
    public SoruRenderer(EntityRendererProvider.Context context) { super(context); }

    private static void box(PoseStack pose, MultiBufferSource buffers, int light, Block block,
                            float x, float y, float z, float width, float height, float depth) {
        Boxes.draw(pose, buffers, light, block.defaultBlockState(), x, y, z, width, height, depth);
    }

    private static void face(PoseStack pose, MultiBufferSource buffers, int light) {
        for (int side = -1; side <= 1; side += 2) {
            box(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.WHITE_CONCRETE, side * 0.19F, 0.57F, 0.47F, 0.22F, 0.2F, 0.04F);
            box(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.16F, 0.55F, 0.495F, 0.09F, 0.11F, 0.02F);
        }
        box(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, 0.24F, 0.47F, 0.46F, 0.14F, 0.04F);
        box(pose, buffers, light, Blocks.WHITE_CONCRETE, -0.12F, 0.29F, 0.495F, 0.09F, 0.05F, 0.02F);
        box(pose, buffers, light, Blocks.WHITE_CONCRETE, 0.12F, 0.29F, 0.495F, 0.09F, 0.05F, 0.02F);
    }

    private static void soul(SoruEntity.Soul soul, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        int bright = LightTexture.FULL_BRIGHT;
        switch (soul) {
            case PROMETHEUS -> {
                // un petit soleil : des rayons et des flammes qui dansent
                for (int i = 0; i < 9; i++) {
                    float angle = age * 0.08F + i * Mth.TWO_PI / 9;
                    pose.pushPose();
                    pose.translate(0, 0.45, -0.1);
                    pose.mulPose(Axis.ZP.rotation(angle));
                    float length = 0.28F + 0.1F * Mth.sin(age * 0.4F + i * 2);
                    box(pose, buffers, bright, i % 2 == 0 ? Blocks.SHROOMLIGHT : Blocks.ORANGE_CONCRETE,
                            0.62F + length / 2, 0, 0, length, 0.14F, 0.14F);
                    pose.popPose();
                }
            }
            case ZEUS -> {
                // un nuage d'orage sous le bloc, avec des etincelles
                for (int i = 0; i < 7; i++) {
                    float angle = i * Mth.TWO_PI / 7 + age * 0.03F;
                    float size = 0.36F + (i % 3) * 0.08F;
                    box(pose, buffers, light, i % 2 == 0 ? Blocks.LIGHT_GRAY_WOOL : Blocks.GRAY_WOOL,
                            Mth.cos(angle) * 0.55F, -0.08F + Mth.sin(age * 0.15F + i) * 0.05F, Mth.sin(angle) * 0.45F, size, size * 0.7F, size);
                }
                for (int i = 0; i < 3; i++) {
                    float x = Mth.sin((int) (age / 3) * 5.1F + i * 2) * 0.7F;
                    box(pose, buffers, bright, Blocks.YELLOW_CONCRETE, x, -0.35F, 0.1F * i, 0.06F, 0.28F, 0.06F);
                    box(pose, buffers, bright, Blocks.YELLOW_CONCRETE, x + 0.08F, -0.55F, 0.1F * i, 0.06F, 0.2F, 0.06F);
                }
            }
            case NAPOLEON -> {
                // le bicorne et sa lame
                box(pose, buffers, light, Blocks.BLACK_WOOL, 0, 1.02F, 0, 1.3F, 0.16F, 0.55F);
                box(pose, buffers, light, Blocks.BLACK_WOOL, 0, 1.2F, 0, 0.75F, 0.24F, 0.5F);
                box(pose, buffers, light, Blocks.GOLD_BLOCK, 0, 1.14F, 0.27F, 0.18F, 0.18F, 0.04F);
                pose.pushPose();
                pose.translate(0.75, 0.45, 0.1);
                pose.mulPose(Axis.XP.rotationDegrees(55 + Mth.sin(age * 0.25F) * 25));
                box(pose, buffers, light, Blocks.GOLD_BLOCK, 0, 0.12F, 0, 0.3F, 0.08F, 0.12F);
                box(pose, buffers, light, Blocks.IRON_BLOCK, 0, 0.75F, 0, 0.14F, 1.2F, 0.05F);
                pose.popPose();
            }
            case GUARDIAN -> {
                // une aureole et deux petites ailes
                for (int i = 0; i < 12; i++) {
                    pose.pushPose();
                    pose.translate(0, 1.18, 0);
                    pose.mulPose(Axis.YP.rotationDegrees(i * 30 + age * 3));
                    box(pose, buffers, bright, Blocks.PEARLESCENT_FROGLIGHT, 0.42F, 0, 0, 0.1F, 0.08F, 0.2F);
                    pose.popPose();
                }
                float flap = Mth.sin(age * 0.3F) * 20;
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.45, 0.55, -0.2);
                    pose.mulPose(Axis.ZP.rotationDegrees(side * (20 + flap)));
                    box(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.3F, 0.1F, 0, 0.6F, 0.14F, 0.08F);
                    box(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.24F, -0.06F, 0, 0.45F, 0.14F, 0.08F);
                    pose.popPose();
                }
            }
        }
    }

    @Override
    public void render(SoruEntity homie, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = homie.tickCount + partialTick;
        float bob = Mth.sin(age * 0.12F + homie.getId()) * 0.08F;
        pose.pushPose();
        pose.translate(0, bob, 0);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-homie.getYRot()));
        Boxes.draw(pose, buffers, light, homie.block(), 0, 0.45F, 0, 0.9F, 0.9F, 0.9F);
        face(pose, buffers, light);
        soul(homie.soul(), age, pose, buffers, light);
        pose.popPose();

        // l'attaque a distance en cours
        Entity target = homie.aux() == 0 ? null : homie.level().getEntity(homie.aux());
        if (target != null && homie.value() > 0) {
            Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0)
                    .subtract(homie.getPosition(partialTick)).subtract(0, 0.45, 0);
            pose.translate(0, 0.45, 0);
            if (homie.soul() == SoruEntity.Soul.PROMETHEUS) {
                Vec3 ball = to.scale(Math.min(1, (homie.value() + partialTick) / 8));
                pose.translate(ball.x, ball.y, ball.z);
                pose.mulPose(Axis.YP.rotationDegrees(age * 25));
                pose.mulPose(Axis.XP.rotationDegrees(age * 31));
                box(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.SHROOMLIGHT, 0, 0, 0, 0.5F, 0.5F, 0.5F);
                box(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.MAGMA_BLOCK, 0, 0, 0, 0.66F, 0.3F, 0.3F);
                box(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.MAGMA_BLOCK, 0, 0, 0, 0.3F, 0.66F, 0.3F);
            } else {
                // un eclair en zigzag du nuage a la cible
                for (int i = 1; i <= 24; i++) {
                    Vec3 p = to.scale(i / 24.0);
                    float zig = Mth.sin(i * 2.6F + (int) age * 4) * 0.25F;
                    box(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.YELLOW_CONCRETE,
                            (float) p.x + zig, (float) p.y - zig * 0.5F, (float) p.z + zig, 0.11F, 0.11F, 0.11F);
                }
            }
        }
        pose.popPose();
        super.render(homie, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(SoruEntity homie) { return TextureAtlas.LOCATION_BLOCKS; }
}
