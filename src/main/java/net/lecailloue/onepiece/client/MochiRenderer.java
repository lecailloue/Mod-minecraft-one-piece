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

/** Les formes de mochi : de la pate epaisse, lente et collante. */
public class MochiRenderer extends EntityRenderer<MochiEntity> {
    public MochiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(MochiEntity mochi, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (mochi.waiting()) return;
        float yRot = Mth.rotLerp(partialTick, mochi.yRotO, mochi.getYRot());
        float xRot = Mth.rotLerp(partialTick, mochi.xRotO, mochi.getXRot());
        float age = mochi.tickCount + partialTick;
        // la pate est lourde : elle bouge au ralenti
        float slow = age * 0.5F;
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
                    path[i] = back.scale(t).toVector3f().add(0, bend * (Mth.sin(age * 0.25F + t * 4) * 0.06F - 0.14F), 0);
                    radius[i] = scale * (0.17F - 0.07F * bend + 0.02F * Mth.sin(t * 9 - age * 0.25F) * bend);
                }
                MochiModels.paint(Mesh.goo(path, radius, 12, 0.07F, age * 0.15F), pose, buffers, light, MochiModels.CREAM);
                // des fils collants pendent sous le bras
                for (int i = 0; i < 3; i++) {
                    int a = 1 + i * 6, b = a + 7;
                    MochiModels.strand(pose, buffers, light, MochiModels.CREAM, new Vector3f(path[a]).sub(0, radius[a] * 0.6F, 0),
                            new Vector3f(path[b]).sub(0, radius[b] * 0.6F, 0), 0.042F * scale, (0.2F + 0.07F * i) * scale, age, i);
                }
            }
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        switch (mochi.kind()) {
            case FIST -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.scale(scale, scale, scale);
                MochiModels.mochiFist(pose, buffers, light, haki, slow);
            }
            case TSUKI -> {
                // le trident de mochi, qui vrille
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 60));
                MochiModels.paint(Mesh.lump(0.26F, 0.26F, 0.38F, 0.09F, age * 0.2F), pose, buffers, light, MochiModels.CREAM);
                // la pate reste collee au manche du trident
                for (int i = 0; i < 4; i++) {
                    float a = i * Mth.HALF_PI;
                    MochiModels.strand(pose, buffers, light, MochiModels.CREAM, v(Mth.cos(a) * 0.2F, Mth.sin(a) * 0.2F, 0),
                            v(Mth.cos(a) * 0.06F, Mth.sin(a) * 0.06F, 0.65F + 0.1F * (i % 2)), 0.06F, 0.03F, age, i);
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
                float sway = Mth.sin(age * 0.25F) * 0.1F;
                Vector3f[] leg = Mesh.curve(v(0, 0.45F, 0), v(sway * 4, 2.4F, -0.2F), v(sway, 4.6F, 0), 22);
                MochiModels.paint(Mesh.goo(leg, Mesh.taper(23, 0.48F, 0.17F), 14, 0.07F, age * 0.15F), pose, buffers, light, dough);
                pose.pushPose();
                pose.translate(0, 0.4F, 0.2F);
                MochiModels.paint(Mesh.lump(0.62F, 0.42F, 0.86F, haki ? 0.03F : 0.08F, age * 0.15F), pose, buffers, light, dough);
                pose.popPose();
                MochiModels.stick(pose, buffers, light, MochiModels.CREAM, 0.9F, 0.55F, slow);
                // la pate s'etire entre la jambe et le pied
                MochiModels.strand(pose, buffers, light, MochiModels.CREAM, v(leg[9].x, leg[9].y, leg[9].z + 0.2F),
                        v(0, 0.7F, 0.75F), 0.11F, 0.15F, slow, 4);
                MochiModels.strand(pose, buffers, light, MochiModels.CREAM, v(leg[7].x - 0.25F, leg[7].y, leg[7].z),
                        v(-0.5F, 0.6F, 0.15F), 0.09F, 0.1F, slow, 6);
            }
            case WAVE -> MochiModels.wave(pose, buffers, light, dough, slow);
            case DONUT -> {
                pose.mulPose(Axis.XP.rotationDegrees(xRot));
                float grow = Math.min(1, age / 8F);
                pose.scale(grow, grow, grow);
                pose.pushPose();
                pose.mulPose(Axis.ZP.rotationDegrees(age * 12));
                MochiModels.ring(pose, buffers, light, dough, 0.75F, 0.25F, slow, mochi.getId());
                pose.popPose();
                // des fils pendent en travers du trou, la pate pese vers le bas
                MochiModels.strand(pose, buffers, light, dough, v(-0.66F, 0.12F, 0), v(0.66F, -0.05F, 0), 0.065F, 0.3F, slow, 1);
                MochiModels.strand(pose, buffers, light, dough, v(-0.45F, 0.54F, 0), v(0.6F, 0.4F, 0), 0.04F, 0.2F, slow, 2);
                for (int i = -1; i <= 1; i += 2) {
                    MochiModels.glob(pose, buffers, light, dough, i * 0.36F, -0.82F, 0, 0.11F, 0.3F, slow, i + mochi.getId());
                }
            }
            case ZANGIRI -> {
                pose.translate(0, 0, 1.3);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 75));
                MochiModels.paint(MochiModels.DRILL, pose, buffers, light, MochiModels.INK);
                MochiModels.ring(pose, buffers, light, MochiModels.CREAM, 0.92F, 0.19F, slow, 5);
                for (int i = 0; i < 6; i++) {
                    pose.pushPose();
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 60));
                    MochiModels.paint(MochiModels.SPIKE, pose, buffers, light, MochiModels.INK);
                    // la pate s'etire d'une pointe a l'autre
                    MochiModels.strand(pose, buffers, light, MochiModels.CREAM, v(0, 1.45F, 0), v(1.256F, 0.725F, 0),
                            0.05F, 0.12F, slow, i);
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
