package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OpeEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La Room de Law et ses operations. */
public class OpeRenderer extends EntityRenderer<OpeEntity> {
    private static final Mesh DOME = Mesh.ball(1, 1, 1, 24, 0, 0, false);
    private static final Mesh HOOP = Mesh.torus(1, 0.0035F, 96, 4);
    private static final Mesh RING = Mesh.torus(1, 0.06F, 32, 6);
    private static final Mesh CUBE_EDGE = Mesh.cone(v(-1, -1, -1), v(1, -1, -1), 0.06F, 0.06F, 4, true);
    /** Un vrai coeur bombe, de face vers z. */
    private static final Mesh HEART = heartShape();
    private static final Mesh VESSEL = Mesh.tube(Mesh.curve(v(0.12F, 0.32F, 0), v(0.08F, 0.95F, 0), v(0.5F, 0.9F, 0), 8),
            Mesh.taper(9, 0.17F, 0.13F), 8, false);
    private static final Mesh KNIFE = Mesh.blade(new org.joml.Vector3f[]{v(0, 0, 0), v(0, 0, 0.4F), v(0, 0, 1.9F), v(0, 0, 2.5F)},
            new float[]{0.08F, 0.14F, 0.1F, 0}, v(0, 1, 0), 0.06F);

    public OpeRenderer(EntityRendererProvider.Context context) { super(context); }

    private static Mesh heartShape() {
        float[] depth = {-1, -0.85F, -0.55F, 0, 0.55F, 0.85F, 1};
        int points = 28;
        org.joml.Vector3f[][] rings = new org.joml.Vector3f[depth.length][points];
        for (int i = 0; i < depth.length; i++) {
            float wide = Math.max(0.05F, Mth.sqrt(Math.max(0, 1 - depth[i] * depth[i])));
            for (int j = 0; j < points; j++) {
                float t = j * Mth.TWO_PI / points, sin = Mth.sin(t);
                float x = 16 * sin * sin * sin / 15;
                float y = (13 * Mth.cos(t) - 5 * Mth.cos(2 * t) - 2 * Mth.cos(3 * t) - Mth.cos(4 * t)) / 15;
                rings[i][j] = v(x * wide, y * wide, depth[i] * 0.45F);
            }
        }
        return Mesh.loft(rings, false, 4, 1);
    }

    @Override
    public void render(OpeEntity ope, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ope.tickCount + partialTick;
        pose.pushPose();
        switch (ope.kind()) {
            case ROOM -> room(pose, buffers, age);
            case TACT -> {
                float left = Mth.clamp((OpeEntity.TACT_TIME - age) / 8, 0, 1);
                var glow = Shapes.glow(buffers);
                Shapes.ring(glow, pose.last(), 1 + age * 0.45F, 0.3F, 0.4F, 0.05F, fade(0xC050D8FF, left));
            }
            case SLASH -> {
                pose.mulPose(Axis.YP.rotationDegrees(-ope.getYRot()));
                float done = age / OpeEntity.SLASH_TIME, left = Mth.clamp((1 - done) * 1.8F, 0, 1);
                float far = (float) OpeEntity.RADIUS * Mth.sqrt(Mth.clamp(done, 0, 1));
                pose.mulPose(Axis.ZP.rotationDegrees(-6));
                pose.translate(0, 0, far);
                var glow = Shapes.glow(buffers);
                Shapes.crescent(glow, pose.last(), 3 + far * 0.8F, 2 + far * 0.3F, 0.22F, 1.1F, fade(0xF0E8FFFF, left));
                Shapes.crescent(glow, pose.last(), 3.3F + far * 0.85F, 2.1F + far * 0.32F, 0.6F, 2.2F, fade(0x7040B8FF, left));
            }
            case HEART -> heart(pose, buffers, age);
            case KNIFE -> {
                pose.mulPose(Axis.YP.rotationDegrees(-ope.getYRot()));
                pose.mulPose(Axis.XP.rotationDegrees(ope.getXRot()));
                pose.translate(0, 0, Mth.clamp(age / 4, 0, 1) * 0.6F);
                float left = Mth.clamp((OpeEntity.KNIFE_TIME - age) / 4, 0, 1);
                Shapes.shine(KNIFE, pose, buffers, fade(0xFFFFFFFF, left));
                pose.scale(2.1F, 2.6F, 1.05F);
                Shapes.shine(KNIFE, pose, buffers, fade(0x9040FFB0, left));
                pose.scale(1.5F, 1.5F, 1.04F);
                Shapes.shine(KNIFE, pose, buffers, fade(0x4020E0FF, left));
            }
            case SWAP -> {
                float done = age / OpeEntity.SWAP_TIME, left = 1 - Mth.clamp(done, 0, 1);
                orb(pose, buffers, 0, 0, 0, 0.3F + done * 0.9F, fade(0x9060D0FF, left));
                for (int i = 0; i < 3; i++) {
                    pose.pushPose();
                    pose.translate(0, -0.7F + i * 0.7F, 0);
                    pose.mulPose(Axis.XP.rotationDegrees(90));
                    pose.scale(1.2F - done, 1.2F - done, 1);
                    Shapes.shine(RING, pose, buffers, fade(0xE0A0F0FF, left));
                    pose.popPose();
                }
            }
        }
        pose.popPose();
        super.render(ope, yaw, partialTick, pose, buffers, light);
    }

    /** Une sphere bleue transparente, quadrillee de fins cercles. */
    private static void room(PoseStack pose, MultiBufferSource buffers, float age) {
        float open = Mth.clamp(age / 10, 0.05F, 1) * (float) OpeEntity.RADIUS;
        float left = Mth.clamp((OpeEntity.ROOM_TIME - age) / 20, 0, 1);
        pose.pushPose();
        pose.scale(open, open, open);
        Shapes.shine(DOME, pose, buffers, fade(0x1C48C8FF, left));
        for (int i = 0; i < 6; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 30 + age * 0.25F));
            Shapes.shine(HOOP, pose, buffers, fade(0x8080E0FF, left));
            pose.popPose();
        }
        for (float height : new float[]{-0.02F, 0.35F, 0.68F, 0.9F}) {
            float ring = Mth.sqrt(1 - height * height);
            pose.pushPose();
            pose.translate(0, Math.max(height, 0.004F), 0);
            pose.mulPose(Axis.XP.rotationDegrees(90));
            pose.scale(ring, ring, 1);
            Shapes.shine(HOOP, pose, buffers, fade(0xA090E8FF, left));
            pose.popPose();
        }
        pose.popPose();
    }

    /** Le coeur dans son cube, qui bat. */
    private static void heart(PoseStack pose, MultiBufferSource buffers, float age) {
        float beat = 1 + 0.18F * Math.max(0, Mth.sin(age * 0.45F));
        // serre juste avant la fin
        float squeeze = 1 - 0.45F * Mth.clamp((age - OpeEntity.HEART_TIME + 14) / 6, 0, 1);
        pose.pushPose();
        // le coeur reste face au joueur, pour garder sa forme
        pose.mulPose(Minecraft.getInstance().getEntityRenderDispatcher().cameraOrientation());
        float size = 0.19F * beat * squeeze;
        pose.scale(size, size, size);
        Shapes.shine(HEART, pose, buffers, 0xFFD8182C);
        Shapes.shine(VESSEL, pose, buffers, 0xFF8A0820);
        pose.popPose();
        // seul le cube tourne
        pose.mulPose(Axis.YP.rotationDegrees(age * 3));
        pose.scale(0.28F, 0.28F, 0.28F);
        // les douze aretes du cube
        for (int axis = 0; axis < 3; axis++) {
            for (int turn = 0; turn < 4; turn++) {
                pose.pushPose();
                if (axis == 1) pose.mulPose(Axis.ZP.rotationDegrees(90));
                if (axis == 2) pose.mulPose(Axis.YP.rotationDegrees(90));
                pose.mulPose(Axis.XP.rotationDegrees(turn * 90));
                Shapes.shine(CUBE_EDGE, pose, buffers, 0xF0A0F0FF);
                pose.popPose();
            }
        }
    }

    @Override
    public boolean shouldRender(OpeEntity ope, net.minecraft.client.renderer.culling.Frustum frustum, double x, double y, double z) {
        return true;
    }

    @Override
    public ResourceLocation getTextureLocation(OpeEntity ope) { return Shapes.PLAIN; }
}
