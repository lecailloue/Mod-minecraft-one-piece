package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MochiEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les formes de mochi, en vrais modeles 3D lisses. */
public class MochiRenderer extends EntityRenderer<MochiEntity> {
    public MochiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(MochiEntity mochi, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (mochi.waiting()) return;
        float yRot = Mth.rotLerp(partialTick, mochi.yRotO, mochi.getYRot());
        float xRot = Mth.rotLerp(partialTick, mochi.xRotO, mochi.getXRot());
        float age = mochi.tickCount + partialTick;
        ResourceLocation dough = mochi.haki() ? Shapes.HAKI : Shapes.MOCHI;
        float scale = mochi.scale();

        // le bras elastique relie le poing au corps, en ondulant un peu
        Entity owner = mochi.level().getEntity(mochi.ownerId());
        if (owner != null && (mochi.kind() == MochiEntity.Kind.TSUKI || mochi.kind() == MochiEntity.Kind.FIST && scale < 1.9F)) {
            Vec3 back = owner.getPosition(partialTick).add(0, 1.2, 0).subtract(mochi.getPosition(partialTick));
            float length = (float) back.length();
            if (length > 0.4F) {
                int points = 16;
                Vector3f[] path = new Vector3f[points];
                float[] radius = new float[points];
                for (int i = 0; i < points; i++) {
                    float t = i / (float) (points - 1);
                    float bend = Mth.sin(t * Mth.PI);
                    path[i] = back.scale(t).toVector3f().add(0, bend * (Mth.sin(age * 0.8F + t * 7) * 0.09F - 0.12F), 0);
                    radius[i] = scale * (0.13F - 0.045F * bend + 0.012F * Mth.sin(t * 19 - age));
                }
                Shapes.solid(Mesh.tube(path, radius, 10, false), pose, buffers, Shapes.MOCHI, light);
            }
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        switch (mochi.kind()) {
            case FIST -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.scale(scale, scale, scale);
                MochiModels.fist(pose, buffers, dough, light);
            }
            case TSUKI -> {
                // le trident de mochi, qui vrille
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 60));
                Shapes.solid(MochiModels.BODY, pose, buffers, Shapes.MOCHI, light);
                Shapes.solid(MochiModels.SMALL_RING, pose, buffers, Shapes.MOCHI, light);
                Shapes.solid(MochiModels.SHAFT, pose, buffers, Shapes.HAKI, light);
                Shapes.solid(MochiModels.GUARD, pose, buffers, Shapes.HAKI, light);
                Shapes.solid(MochiModels.PRONG, pose, buffers, Shapes.HAKI, light);
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.39F, 0, 0);
                    Shapes.solid(MochiModels.SIDE_PRONG, pose, buffers, Shapes.HAKI, light);
                    pose.popPose();
                }
            }
            case STOMP -> {
                // une jambe geante qui descend et s'ecrase avec le pied
                float sway = Mth.sin(age * 0.6F) * 0.14F;
                Vector3f[] leg = Mesh.curve(v(0, 0.45F, 0), v(sway * 4, 2.4F, -0.2F), v(sway, 4.6F, 0), 16);
                Shapes.solid(Mesh.tube(leg, Mesh.taper(17, 0.42F, 0.14F), 14, false), pose, buffers, dough, light);
                Shapes.solid(Mesh.ball(0.55F, 0.42F, 0.8F, 12, 0.03F, 8, false).moved(0, 0.4F, 0.2F), pose, buffers, dough, light);
                pose.pushPose();
                pose.translate(0, 0.14F, 0.2F);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                pose.scale(0.85F, 1.15F, 1);
                Shapes.solid(MochiModels.DONUT, pose, buffers, dough, light);
                pose.popPose();
            }
            case WAVE -> Shapes.solid(MochiModels.wave(age), pose, buffers, dough, light);
            case DONUT -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 12));
                float grow = Math.min(1, age / 8F);
                pose.scale(grow, grow, grow);
                Shapes.solid(MochiModels.DONUT, pose, buffers, dough, light);
            }
            case ZANGIRI -> {
                pose.translate(0, 0, 1.3);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 75));
                Shapes.solid(MochiModels.DRILL, pose, buffers, Shapes.HAKI, light);
                Shapes.solid(MochiModels.BIG_RING, pose, buffers, Shapes.MOCHI, light);
                for (int i = 0; i < 6; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 60));
                    Shapes.solid(MochiModels.SPIKE, pose, buffers, Shapes.HAKI, light);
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
