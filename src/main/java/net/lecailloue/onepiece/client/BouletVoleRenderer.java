package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.BouletVole;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Le boulet lance par un joueur, et sa chaine jusqu'a sa main (GeolierRenderer le dessine). */
public class BouletVoleRenderer extends EntityRenderer<BouletVole> {
    private static final float ECHELLE = 0.030F;

    public BouletVoleRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.4F;
    }

    @Override
    public ResourceLocation getTextureLocation(BouletVole b) { return Sculpture.image("boulet"); }

    @Override
    public void render(BouletVole b, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Player p = b.porteur();
        Vector3f main = null;
        if (p != null) {
            Vec3 m;
            Minecraft mc = Minecraft.getInstance();
            if (p == mc.player && mc.options.getCameraType().isFirstPerson()) {
                float y = p.getViewYRot(partialTick) * Mth.DEG_TO_RAD;
                m = p.getEyePosition(partialTick).add(p.getViewVector(partialTick).scale(0.7)).add(-Mth.cos(y) * 0.42, -0.42, -Mth.sin(y) * 0.42);
            } else {
                float y = Mth.rotLerp(partialTick, p.yBodyRotO, p.yBodyRot) * Mth.DEG_TO_RAD;
                m = p.getPosition(partialTick).add(-Mth.cos(y) * 0.4 - Mth.sin(y) * 0.45, p.isCrouching() ? 0.85 : 1.1, -Mth.sin(y) * 0.4 + Mth.cos(y) * 0.45);
            }
            m = m.subtract(b.getPosition(partialTick));
            main = new Vector3f((float) m.x, (float) m.y, (float) m.z).div(ECHELLE);
        }
        pose.pushPose();
        pose.scale(ECHELLE, ECHELLE, ECHELLE);
        GeolierRenderer.boulet(new Matrix4f(pose.last().pose()), new Matrix3f(pose.last().normal()), buffers, new Vector3f(0, 13, 0), main, 1, 0, light, !Glow.shadow());
        pose.popPose();
        super.render(b, entityYaw, partialTick, pose, buffers, light);
    }
}
