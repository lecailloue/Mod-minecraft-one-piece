package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SupaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Les lames de Mr. 1 : griffes, grand X, forets, patins et fleur d'acier. Modeles blade_* : voir tools/voxel/acier.py. */
public class SupaRenderer extends EntityRenderer<SupaEntity> {
    public SupaRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(SupaEntity blades, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = blades.tickCount + partialTick;
        pose.pushPose();
        // seul le grand X part de son cote ; le reste tient au corps de Mr. 1
        boolean worn = blades.kind() != SupaEntity.Kind.SPAR, eyes = worn && ZoanShot.carry(blades, partialTick, pose);
        boolean aims = blades.kind() == SupaEntity.Kind.CLAW || blades.kind() == SupaEntity.Kind.SPIRAL;
        ZoanShot.face(pose, aims && blades.level().getEntity(blades.ownerId()) instanceof LivingEntity owner ? owner.getViewYRot(partialTick) : blades.getYRot(), 0);
        switch (blades.kind()) {
            case CLAW -> new ZoanShot("blade_claws").play("griffe", age, 1).sky().draw(pose, 1.08F, buffers, light);
            case SPAR -> new ZoanShot("blade_cross").play("file", age, 1).sky().draw(pose, 1.05F * Mth.clamp(age / 2.5F, 0.35F, 1), buffers, light);
            case SPIRAL -> {
                // les avant-bras deviennent des forets : ils poussent, percent, puis rentrent
                float grow = Mth.clamp(age / 4, 0.1F, 1) * Mth.clamp((32 - age) / 4, 0.1F, 1);
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    // par ses propres yeux, ils restent en bas de l'image
                    float size = eyes ? 0.5F : 0.66F;
                    pose.translate(side * (eyes ? 0.52F : 0.42F), eyes ? 1.02F : 1.14F, (eyes ? -0.75F : -0.42F) - 0.1F * Mth.sin(age * 1.3F + side));
                    pose.mulPose(Axis.YP.rotationDegrees(side * 4));
                    pose.scale(size, size, size * grow);
                    new ZoanShot("blade_drill").play("fore", age + side * 2, 1).sky().draw(pose, 1, buffers, light);
                    pose.popPose();
                }
            }
            case SPURT -> {
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.14F, 0, 0.12F * Mth.sin(age * 0.8F) * side);
                    new ZoanShot("blade_skates").play("glisse", age + side, 1).draw(pose, 0.92F, buffers, light);
                    pose.popPose();
                }
            }
            case DAISY -> {
                // un bouton de lames au bout des mains, puis la fleur s'ouvre d'un coup, deux blocs devant
                float open = Mth.clamp((age - 6) / 3, 0, 1);
                pose.translate(0, 1.15F, -0.75F - 1.2F * open);
                new ZoanShot("blade_daisy").play("eclot", age, 1).sky().draw(pose, 1.12F, buffers, light);
            }
            // Spider : c'est le corps entier qui change, dessine par BodyRender
            case SPIDER -> {}
        }
        pose.popPose();
        super.render(blades, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(SupaEntity blades) { return TextureAtlas.LOCATION_BLOCKS; }
}
