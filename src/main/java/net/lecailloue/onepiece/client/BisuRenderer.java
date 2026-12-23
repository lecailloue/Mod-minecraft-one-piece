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

/** Les cookies qui roulent en volant, et la charge a la lance de biscuit (modeles biscuit_cookie et biscuit_lance). */
public class BisuRenderer extends EntityRenderer<BisuEntity> {
    public BisuRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(BisuEntity biscuit, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = biscuit.tickCount + partialTick;
        pose.pushPose();
        switch (biscuit.kind()) {
            case DISC -> {
                // le cookie roule en volant, chacun a son rythme
                toward(biscuit, pose);
                ZoanRender.whole(ZoanModel.of("biscuit_cookie"), "vol", age / 20F + biscuit.aux() * 0.13F + 1, pose, buffers, light);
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
                // la lance de trois blocs, pointe en avant, tourne comme une foreuse
                toward(biscuit, pose);
                pose.translate(0, 0, -1.3);
                ZoanRender.whole(ZoanModel.of("biscuit_lance"), "vol", age / 20F * 1.6F, pose, buffers, light);
            }
        }
        pose.popPose();
        super.render(biscuit, yaw, partialTick, pose, buffers, light);
    }

    /** Du monde au repere des modeles (avant = -Z), dans le sens du tir. */
    private static void toward(BisuEntity biscuit, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(180F - biscuit.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(-biscuit.getXRot()));
    }

    @Override
    public ResourceLocation getTextureLocation(BisuEntity biscuit) { return ZoanModel.of("biscuit_cookie").texture; }
}
