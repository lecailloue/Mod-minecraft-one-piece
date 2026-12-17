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

/** Les formes de mochi : de la pate molle, irreguliere et coulante. */
public class MochiRenderer extends EntityRenderer<MochiEntity> {
    public MochiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(MochiEntity mochi, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (mochi.waiting()) return;
        float yRot = Mth.rotLerp(partialTick, mochi.yRotO, mochi.getYRot());
        float xRot = Mth.rotLerp(partialTick, mochi.xRotO, mochi.getXRot());
        float age = mochi.tickCount + partialTick;
        boolean haki = mochi.haki();
        int dough = haki ? MochiModels.INK : MochiModels.CREAM;
        float scale = mochi.scale();

        // le bras elastique relie le poing au corps : il ondule et goutte
        Entity owner = mochi.level().getEntity(mochi.ownerId());
        if (owner != null && (mochi.kind() == MochiEntity.Kind.TSUKI || mochi.kind() == MochiEntity.Kind.FIST && scale < 1.9F)) {
            Vec3 back = owner.getPosition(partialTick).add(0, 1.2, 0).subtract(mochi.getPosition(partialTick));
            float length = (float) back.length();
            if (length > 0.4F) {
                int points = 22;
                Vector3f[] path = new Vector3f[points];
                float[] radius = new float[points];
                for (int i = 0; i < points; i++) {
                    float t = i / (float) (points - 1);
                    float bend = Mth.sin(t * Mth.PI);
                    path[i] = back.scale(t).toVector3f().add(0, bend * (Mth.sin(age * 0.8F + t * 7) * 0.11F - 0.12F), 0);
                    radius[i] = scale * (0.15F - 0.055F * bend + 0.04F * Mth.sin(t * 17 - age * 0.9F) * bend);
                }
                MochiModels.paint(Mesh.goo(path, radius, 10, 0.22F, age * 0.5F), pose, buffers, light, MochiModels.CREAM);
                for (int i = 1; i <= 3; i++) {
                    Vector3f under = path[i * 5];
                    MochiModels.drip(pose, buffers, light, MochiModels.CREAM, under.x, under.y - radius[i * 5] * 0.6F, under.z,
                            0.055F * scale, 0.22F * scale, age, i);
                }
            }
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        switch (mochi.kind()) {
            case FIST -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.scale(scale, scale, scale);
                MochiModels.mochiFist(pose, buffers, light, haki, age);
            }
            case TSUKI -> {
                // le trident de mochi, qui vrille
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 60));
                MochiModels.paint(Mesh.lump(0.25F, 0.25F, 0.38F, 0.22F, age * 0.6F), pose, buffers, light, MochiModels.CREAM);
                for (int i = 0; i < 4; i++) {
                    float a = i * Mth.HALF_PI;
                    MochiModels.tongue(pose, buffers, light, MochiModels.CREAM, v(0, 0, -0.1F),
                            v(Mth.cos(a) * 0.42F, Mth.sin(a) * 0.42F, -0.3F), v(Mth.cos(a) * 0.3F, Mth.sin(a) * 0.3F, -0.85F), 0.085F);
                }
                for (Mesh part : new Mesh[]{MochiModels.SHAFT, MochiModels.GUARD, MochiModels.PRONG}) {
                    MochiModels.paint(part, pose, buffers, light, MochiModels.INK);
                }
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.39F, 0, 0);
                    MochiModels.paint(MochiModels.SIDE_PRONG, pose, buffers, light, MochiModels.INK);
                    pose.popPose();
                }
            }
            case STOMP -> {
                // une jambe geante et molle qui s'ecrase en eclaboussant
                float sway = Mth.sin(age * 0.6F) * 0.14F;
                Vector3f[] leg = Mesh.curve(v(0, 0.45F, 0), v(sway * 4, 2.4F, -0.2F), v(sway, 4.6F, 0), 22);
                MochiModels.paint(Mesh.goo(leg, Mesh.taper(23, 0.45F, 0.15F), 14, 0.2F, age * 0.45F), pose, buffers, light, dough);
                pose.pushPose();
                pose.translate(0, 0.4F, 0.2F);
                MochiModels.paint(Mesh.lump(0.58F, 0.42F, 0.82F, haki ? 0.04F : 0.16F, age * 0.4F), pose, buffers, light, dough);
                pose.popPose();
                MochiModels.splash(pose, buffers, light, MochiModels.CREAM, 0.95F, 0.6F, age);
                for (int i = 1; i <= 2; i++) {
                    Vector3f at = leg[i * 8];
                    MochiModels.drip(pose, buffers, light, dough, at.x + 0.2F, at.y, at.z + 0.15F, 0.1F, 0.45F, age, i + 3);
                }
            }
            case WAVE -> MochiModels.wave(pose, buffers, light, dough, age);
            case DONUT -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                float grow = Math.min(1, age / 8F);
                pose.scale(grow, grow, grow);
                pose.pushPose();
                pose.mulPose(Axis.ZP.rotationDegrees(age * 12));
                MochiModels.ring(pose, buffers, light, dough, 0.75F, 0.25F, age, mochi.getId());
                pose.popPose();
                // les coulures pendent toujours vers le bas
                for (int i = -1; i <= 1; i++) {
                    MochiModels.drip(pose, buffers, light, dough, i * 0.42F, -0.86F + Math.abs(i) * 0.14F, 0, 0.1F,
                            0.42F - Math.abs(i) * 0.12F, age, i + mochi.getId());
                }
            }
            case ZANGIRI -> {
                pose.translate(0, 0, 1.3);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 75));
                MochiModels.paint(MochiModels.DRILL, pose, buffers, light, MochiModels.INK);
                MochiModels.ring(pose, buffers, light, MochiModels.CREAM, 0.92F, 0.19F, age * 2, 5);
                for (int i = 0; i < 6; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 60));
                    MochiModels.paint(MochiModels.SPIKE, pose, buffers, light, MochiModels.INK);
                    // la pate projetee par la rotation
                    MochiModels.tongue(pose, buffers, light, MochiModels.CREAM, v(0.45F, 0.78F, 0), v(0.3F, 1.3F, 0),
                            v(-0.25F, 1.36F, 0), 0.08F);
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
