package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ColosseMine;
import net.lecailloue.onepiece.EclatMine;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/** Les rochers et les gerbes d'or du colosse de la mine (tools/vege/minier.py). */
public class EclatMineRenderer extends EntityRenderer<EclatMine> {
    public EclatMineRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(EclatMine e) { return Sculpture.image("filon_mine"); }

    @Override
    public void render(EclatMine e, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float t = e.tickCount + partialTick - e.delai(), k = ColosseMine.ECHELLE * e.taille();
        boolean filon = e.genre() == EclatMine.FILON;
        if (filon && t < 0) return;
        String nom = filon ? "filon_mine" : "roc_mine";
        pose.pushPose();
        if (filon) {   // elle jaillit, depasse un peu, puis rentre dans le sol
            float f = Math.min(1, t / EclatMine.SORT), sortie = f < 1 ? f * f * (3 - 2 * f) : 1 + 0.08F * Mth.sin(Math.min(1, (t - EclatMine.SORT) / 4) * Mth.PI), rentre = Mth.clamp((t - EclatMine.RESTE) / EclatMine.RENTRE, 0, 1);
            pose.translate(0, -3.1F * e.taille() * (1 - sortie * (1 - rentre)), 0);
            pose.mulPose(Axis.YP.rotationDegrees(-e.getYRot()));
            pose.scale(k, k, k);
        } else {
            pose.translate(0, 0.75F * e.taille(), 0);
            if (e.genre() == EclatMine.ROCHER || t > 0) {
                pose.mulPose(Axis.YP.rotationDegrees(-e.getYRot()));
                pose.mulPose(Axis.XP.rotationDegrees(t * (e.genre() == EclatMine.ROCHER ? 14 : 5)));
            }
            pose.scale(k * 1.15F, k * 1.15F, k * 1.15F);
        }
        Matrix3f n = new Matrix3f(pose.last().normal());
        Sculpture.dessine(Sculpture.lis(nom).os[0], new Matrix4f(pose.last().pose()), new Matrix3f(n), n, buffers.getBuffer(Sculpture.matiere(nom)), LightTexture.pack(Math.max(LightTexture.block(light), 6), LightTexture.sky(light)), OverlayTexture.NO_OVERLAY, -1, !Glow.shadow());
        pose.popPose();
        super.render(e, entityYaw, partialTick, pose, buffers, light);
    }
}
