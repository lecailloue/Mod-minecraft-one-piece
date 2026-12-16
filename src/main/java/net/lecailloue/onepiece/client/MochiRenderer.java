package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MochiEntity;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Les formes de mochi sont construites avec des paves. */
public class MochiRenderer extends EntityRenderer<MochiEntity> {
    public MochiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static BlockState white() { return OnePieceMod.MOCHI_BLOCK.get().defaultBlockState(); }

    private static BlockState black() { return OnePieceMod.MOCHI_HAKI_BLOCK.get().defaultBlockState(); }

    /** Pave centre en (x, y, z). */
    private static void box(PoseStack pose, MultiBufferSource buffers, int light, BlockState state,
                            float x, float y, float z, float width, float height, float depth) {
        pose.pushPose();
        pose.translate(x - width / 2, y - height / 2, z - depth / 2);
        pose.scale(width, height, depth);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers, light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    /** Poing ferme tourne vers +z. */
    private static void fist(PoseStack pose, MultiBufferSource buffers, int light, BlockState state) {
        box(pose, buffers, light, state, 0, 0, 0, 0.55F, 0.5F, 0.4F);
        for (int i = 0; i < 4; i++) box(pose, buffers, light, state, -0.2F + i * 0.133F, 0.06F, 0.27F, 0.12F, 0.34F, 0.18F);
        box(pose, buffers, light, state, 0.3F, -0.12F, 0.1F, 0.14F, 0.18F, 0.36F);
    }

    /** Anneau dans le plan vertical face a +z. */
    private static void ring(PoseStack pose, MultiBufferSource buffers, int light, BlockState state, float radius, float thickness) {
        for (int i = 0; i < 12; i++) {
            pose.pushPose();
            pose.mulPose(Axis.ZP.rotationDegrees(i * 30));
            box(pose, buffers, light, state, 0, radius, 0, radius * 0.6F, thickness, thickness);
            pose.popPose();
        }
    }

    @Override
    public void render(MochiEntity mochi, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (mochi.waiting()) return;
        float yRot = Mth.rotLerp(partialTick, mochi.yRotO, mochi.getYRot());
        float xRot = Mth.rotLerp(partialTick, mochi.xRotO, mochi.getXRot());
        float age = mochi.tickCount + partialTick;
        BlockState state = mochi.haki() ? black() : white();
        float scale = mochi.scale();

        // le bras elastique relie le poing au corps
        Entity owner = mochi.level().getEntity(mochi.ownerId());
        if (owner != null && (mochi.kind() == MochiEntity.Kind.TSUKI || mochi.kind() == MochiEntity.Kind.FIST && scale < 1.9F)) {
            Vec3 back = owner.getPosition(partialTick).add(0, 1.2, 0).subtract(mochi.getPosition(partialTick));
            float length = (float) back.length();
            if (length > 0.4F) {
                pose.pushPose();
                pose.mulPose(Axis.YP.rotation((float) Mth.atan2(back.x, back.z)));
                pose.mulPose(Axis.XP.rotation((float) -Math.asin(back.y / length)));
                box(pose, buffers, light, white(), 0, 0, length / 2, 0.22F * scale, 0.22F * scale, length);
                pose.popPose();
            }
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        switch (mochi.kind()) {
            case FIST -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.scale(scale, scale, scale);
                fist(pose, buffers, light, state);
            }
            case TSUKI -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 60));
                box(pose, buffers, light, white(), 0, 0, -0.1F, 0.4F, 0.4F, 0.6F);
                box(pose, buffers, light, black(), 0, 0, 0.55F, 0.12F, 0.12F, 1.0F);
                box(pose, buffers, light, black(), 0, 0, 0.55F, 0.8F, 0.1F, 0.1F);
                box(pose, buffers, light, black(), -0.35F, 0, 0.85F, 0.1F, 0.1F, 0.6F);
                box(pose, buffers, light, black(), 0.35F, 0, 0.85F, 0.1F, 0.1F, 0.6F);
            }
            case STOMP -> {
                float sway = Mth.sin(age * 0.6F) * 0.12F;
                for (int i = 0; i < 5; i++) {
                    box(pose, buffers, light, white(), sway * i, 1.1F + i * 0.8F, 0, 0.6F - i * 0.07F, 0.85F, 0.6F - i * 0.07F);
                }
                box(pose, buffers, light, white(), 0, 0.4F, 0.15F, 1.1F, 0.8F, 1.4F);
            }
            case WAVE -> {
                for (int i = -5; i <= 5; i++) {
                    float height = 0.55F + 0.3F * Mth.sin(age * 0.7F + i * 1.3F);
                    box(pose, buffers, light, white(), i * 0.5F, height / 2, 0, 0.55F, height, 0.9F);
                    box(pose, buffers, light, white(), i * 0.5F, 0.06F, -0.9F, 0.52F, 0.12F, 1.1F);
                }
            }
            case DONUT -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 12));
                float grow = Math.min(1, age / 8F);
                pose.scale(grow, grow, grow);
                ring(pose, buffers, light, white(), 0.75F, 0.4F);
            }
            case ZANGIRI -> {
                pose.translate(0, 0, 1.3);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 75));
                box(pose, buffers, light, black(), 0, 0, 0, 0.5F, 0.5F, 0.9F);
                ring(pose, buffers, light, white(), 0.9F, 0.3F);
                for (int i = 0; i < 6; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 60));
                    box(pose, buffers, light, black(), 0, 1.3F, 0, 0.16F, 0.6F, 0.16F);
                    pose.popPose();
                }
            }
        }
        pose.popPose();
        super.render(mochi, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(MochiEntity mochi) { return TextureAtlas.LOCATION_BLOCKS; }
}
