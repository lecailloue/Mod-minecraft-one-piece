package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.DisplayRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.world.entity.Display;
import org.joml.Matrix3f;
import org.joml.Vector3f;

/**
 * Les blocs affiches agrandis (arbres, geants, gateau...) sortaient trop sombres : leur taille raccourcissait les
 * normales, donc la lumiere recue. On rend aux trois axes leur longueur avant de dessiner.
 */
final class EvenDisplay extends DisplayRenderer.BlockDisplayRenderer {
    EvenDisplay(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void renderInner(Display.BlockDisplay entity, Display.BlockDisplay.BlockRenderState state, PoseStack pose, MultiBufferSource buffers, int light, float partialTick) {
        Matrix3f normal = pose.last().normal();
        Vector3f axis = new Vector3f();
        for (int i = 0; i < 3; i++) {
            normal.getColumn(i, axis);
            if (axis.lengthSquared() > 1.0E-12F) normal.setColumn(i, axis.normalize());
        }
        super.renderInner(entity, state, pose, buffers, light, partialTick);
    }
}
