package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ZushiEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Champs de gravite violets, meteore et rocher volant. */
public class ZushiRenderer extends EntityRenderer<ZushiEntity> {
    public ZushiRenderer(EntityRendererProvider.Context context) { super(context); }

    /** Cercle de tirets au sol. */
    private static void ring(PoseStack pose, MultiBufferSource buffers, int light, BlockState state, float radius, float spin, float y) {
        int pieces = 28;
        for (int i = 0; i < pieces; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(spin + i * 360F / pieces));
            Boxes.draw(pose, buffers, light, state, radius, y, 0, 0.16F, 0.07F, radius * 0.16F);
            pose.popPose();
        }
    }

    /** Traits verticaux qui tombent (speed > 0) ou montent (speed < 0). */
    private static void streaks(PoseStack pose, MultiBufferSource buffers, int light, BlockState state, float radius, float age, float speed) {
        for (int i = 0; i < 26; i++) {
            float angle = i * 2.39996F;
            float r = radius * Mth.sqrt((i + 0.5F) / 26F);
            float phase = Mth.positiveModulo(i * 0.73F - age * speed, 3.4F);
            Boxes.draw(pose, buffers, light, state, Mth.cos(angle) * r, 0.3F + phase, Mth.sin(angle) * r, 0.06F, 0.8F, 0.06F);
        }
    }

    /** Une boule de roche et de magma d'environ 3 blocs de cote. */
    private static void ball(PoseStack pose, MultiBufferSource buffers, int light) {
        BlockState rock = Blocks.BLACKSTONE.defaultBlockState();
        BlockState magma = Blocks.MAGMA_BLOCK.defaultBlockState();
        int bright = LightTexture.FULL_BRIGHT;
        Boxes.draw(pose, buffers, light, rock, 0, 0, 0, 2.6F, 2.6F, 2.6F);
        for (int i = 0; i < 3; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(30 + i * 30));
            pose.mulPose(Axis.XP.rotationDegrees(25 + i * 30));
            Boxes.draw(pose, buffers, i == 1 ? bright : light, i == 1 ? magma : rock, 0, 0, 0, 2.95F - i * 0.1F, 2F, 2F);
            pose.popPose();
        }
        for (int i = 0; i < 6; i++) {
            float side = i % 2 == 0 ? 1.4F : -1.4F;
            Boxes.draw(pose, buffers, bright, magma, i < 2 ? side : 0, i >= 2 && i < 4 ? side : 0, i >= 4 ? side : 0, 1.1F, 1.1F, 1.1F);
        }
    }

    @Override
    public void render(ZushiEntity gravity, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        BlockState dark = OnePieceMod.DARK_BLOCK.get().defaultBlockState();
        BlockState violet = OnePieceMod.DARK_GLOW_BLOCK.get().defaultBlockState();
        int bright = LightTexture.FULL_BRIGHT;
        float age = gravity.tickCount + partialTick;
        pose.pushPose();
        switch (gravity.kind()) {
            case CRUSH -> {
                float radius = (float) ZushiEntity.CRUSH_RADIUS;
                ring(pose, buffers, bright, violet, radius, age * 4, 0.05F);
                ring(pose, buffers, bright, violet, radius * 0.66F, -age * 6, 0.06F);
                ring(pose, buffers, light, dark, radius * 0.33F, age * 9, 0.07F);
                streaks(pose, buffers, bright, violet, radius, age, 0.45F);
            }
            case TIGER -> {
                pose.mulPose(Axis.YP.rotationDegrees(-gravity.getYRot()));
                // un large croissant couche, avec des eclairs noirs
                for (int layer = 0; layer < 3; layer++) {
                    float width = 5F - layer * 1.1F;
                    for (int i = -7; i <= 7; i++) {
                        float t = i / 7F;
                        float x = t * width / 2;
                        float z = -t * t * 1.6F - layer * 0.55F;
                        Boxes.draw(pose, buffers, bright, layer == 1 ? dark : violet, x, (layer - 1) * 0.18F, z,
                                width / 14F, 0.3F * (1 - Math.abs(t) * 0.7F), 0.25F);
                    }
                }
                for (int i = 0; i < 10; i++) {
                    float x = Mth.sin(i * 12.9F + (int) age * 4.1F) * 2.6F;
                    float y = Mth.sin(i * 7.3F + (int) age * 2.7F) * 0.9F;
                    Boxes.draw(pose, buffers, light, dark, x, y, -0.6F, 0.08F, 0.7F, 0.08F);
                }
            }
            case LIFT -> {
                float radius = (float) ZushiEntity.LIFT_RADIUS;
                boolean falling = age > 25;
                ring(pose, buffers, bright, violet, radius, age * 5, 0.05F);
                streaks(pose, buffers, bright, violet, radius * 0.85F, age, falling ? 0.9F : -0.25F);
                BlockState stone = Blocks.STONE.defaultBlockState();
                float height = falling ? Math.max(0, 25 - (age - 25) * 4) / 25F * 3F : age / 25F * 3F;
                for (int i = 0; i < 14; i++) {
                    float angle = i * 2.39996F;
                    float r = 2F + (i * 5 % 14) / 14F * (radius - 2.5F);
                    pose.pushPose();
                    pose.translate(Mth.cos(angle) * r, 0.15F + height * (0.5F + (i % 3) * 0.3F), Mth.sin(angle) * r);
                    pose.mulPose(Axis.YP.rotationDegrees(age * 6 + i * 50));
                    float size = 0.25F + (i % 4) * 0.1F;
                    Boxes.draw(pose, buffers, light, stone, 0, 0, 0, size, size, size);
                    pose.popPose();
                }
            }
            case METEOR -> {
                if (age > ZushiEntity.METEOR_FALL) break;
                pose.translate(0, 1.8, 0);
                pose.mulPose(Axis.XP.rotationDegrees(age * 11));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 7));
                ball(pose, buffers, light);
            }
            case GIANT -> {
                float blocks = gravity.value();
                float size = ZushiEntity.size(blocks);
                boolean falling = gravity.aux() == 1;
                Entity owner = gravity.level().getEntity(gravity.ownerId());
                if (!falling && owner != null) {
                    // les blocs arraches montent en tourbillon vers la meteorite
                    Vec3 from = owner.getPosition(partialTick).subtract(gravity.getPosition(partialTick));
                    for (int i = 0; i < 16; i++) {
                        float t = Mth.positiveModulo(age * 0.035F + i / 16F, 1F);
                        float angle = i * 2.39996F;
                        float reach = 4F + (i % 5) * 1.4F;
                        float x = (float) Mth.lerp(t, from.x + Mth.cos(angle) * reach, 0);
                        float y = (float) Mth.lerp(t * t, from.y, size / 2);
                        float zz = (float) Mth.lerp(t, from.z + Mth.sin(angle) * reach, 0);
                        BlockState state = (i % 3 == 0 ? Blocks.DIRT : i % 3 == 1 ? Blocks.STONE : Blocks.COBBLESTONE).defaultBlockState();
                        pose.pushPose();
                        pose.translate(x, y, zz);
                        pose.mulPose(Axis.YP.rotationDegrees(age * 12 + i * 40));
                        Boxes.draw(pose, buffers, light, state, 0, 0, 0, 0.45F, 0.45F, 0.45F);
                        pose.popPose();
                    }
                }
                pose.translate(0, size / 2, 0);
                pose.mulPose(Axis.YP.rotationDegrees(age * (falling ? 9 : 3)));
                if (falling) pose.mulPose(Axis.XP.rotationDegrees(age * 7));
                pose.scale(size / 2.95F, size / 2.95F, size / 2.95F);
                ball(pose, buffers, light);
            }
            case ROCK -> {
                BlockState stone = Blocks.STONE.defaultBlockState();
                BlockState cobble = Blocks.COBBLESTONE.defaultBlockState();
                float bob = Mth.sin(age * 0.15F) * 0.04F;
                Boxes.draw(pose, buffers, light, stone, 0, -0.22F + bob, 0, 1.5F, 0.35F, 1.5F);
                Boxes.draw(pose, buffers, light, cobble, 0.1F, -0.55F + bob, -0.05F, 1F, 0.35F, 0.95F);
                Boxes.draw(pose, buffers, light, stone, -0.05F, -0.85F + bob, 0.05F, 0.5F, 0.3F, 0.55F);
                for (int i = 0; i < 6; i++) {
                    float angle = age * 0.07F + i * Mth.TWO_PI / 6;
                    Boxes.draw(pose, buffers, light, cobble, Mth.cos(angle) * 1.15F, -0.35F + Mth.sin(age * 0.2F + i) * 0.2F,
                            Mth.sin(angle) * 1.15F, 0.2F, 0.2F, 0.2F);
                }
            }
        }
        pose.popPose();
        super.render(gravity, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(ZushiEntity gravity) { return TextureAtlas.LOCATION_BLOCKS; }
}
