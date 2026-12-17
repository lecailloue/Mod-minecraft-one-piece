package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.BisuEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les disques de biscuit qui tournoient et la charge a l'epee bretzel. */
public class BisuRenderer extends EntityRenderer<BisuEntity> {
    public BisuRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(BisuEntity biscuit, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = biscuit.tickCount + partialTick;
        pose.pushPose();
        switch (biscuit.kind()) {
            case DISC -> {
                pose.mulPose(Axis.YP.rotationDegrees(age * 47 + biscuit.aux() * 40));
                pose.mulPose(Axis.XP.rotationDegrees(-90));
                BisuModels.biscuit(pose, buffers, light, 0, 0, 0, 0.45F, 0.16F);
            }
            case PRETZEL -> {
                Vec3 way = Vec3.directionFromRotation(0, biscuit.getYRot());
                // la trainee doree de la charge
                Vector3f back = v((float) -way.x, 0, (float) -way.z);
                float fade = Mth.clamp(1 - age / BisuEntity.PRETZEL_TIME, 0, 1);
                var glow = Shapes.glow(buffers);
                for (int i = 0; i < 5; i++) {
                    float a = i * Mth.TWO_PI / 5 + age * 0.6F;
                    Vector3f off = v(Mth.cos(a) * 0.45F * back.z, Mth.sin(a) * 0.45F, -Mth.cos(a) * 0.45F * back.x);
                    Shapes.stroke(glow, pose.last(), new Vector3f(off), new Vector3f(back).mul(3.5F).add(off), 0.11F * fade, 0xB0FFD58A);
                }
                pose.mulPose(Axis.YP.rotationDegrees(-biscuit.getYRot()));
                pose.translate(0, 0, 0.7F);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 75));
                pose.scale(1.7F, 1.7F, 1.7F);
                BisuModels.pretzel(pose, buffers, light);
            }
        }
        pose.popPose();
        super.render(biscuit, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(BisuEntity biscuit) { return BisuModels.BISCUIT; }
}
