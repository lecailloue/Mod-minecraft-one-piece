package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SupaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;

/** Lames, forets et fleur d'acier. Dans le repere dessine, +z est devant le lanceur. */
public class SupaRenderer extends EntityRenderer<SupaEntity> {
    public SupaRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(SupaEntity blades, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        BlockState steel = OnePieceMod.BLADE_BLOCK.get().defaultBlockState();
        BlockState edge = OnePieceMod.BLADE_EDGE_BLOCK.get().defaultBlockState();
        float age = blades.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-blades.getYRot()));
        switch (blades.kind()) {
            case CLAW -> {
                // cinq griffures en arc, une par doigt
                float sweep = -75 + Math.min(1, age / 6F) * 150;
                for (int finger = 0; finger < 5; finger++) {
                    for (int i = 0; i < 7; i++) {
                        pose.pushPose();
                        pose.mulPose(Axis.YP.rotationDegrees(sweep - i * 9));
                        float thin = 0.09F * (1 - i / 8F);
                        Boxes.draw(pose, buffers, light, i < 2 ? edge : steel,
                                0, 1.75F - finger * 0.19F - i * 0.04F, 1.5F + finger * 0.07F, 0.28F, thin, 0.07F);
                        pose.popPose();
                    }
                }
            }
            case SPAR -> {
                // le grand X
                for (int wave = 0; wave < 2; wave++) {
                    for (int side = -1; side <= 1; side += 2) {
                        pose.pushPose();
                        pose.translate(0, 0, -wave * 0.7);
                        pose.mulPose(Axis.ZP.rotationDegrees(side * 45));
                        float length = wave == 0 ? 3F : 2F;
                        Boxes.draw(pose, buffers, light, steel, 0, 0, 0, length, 0.16F, 0.1F);
                        Boxes.draw(pose, buffers, light, edge, 0, 0.09F, 0.02F, length * 0.8F, 0.06F, 0.1F);
                        pose.popPose();
                    }
                }
            }
            case SPIRAL -> {
                // les avant-bras deviennent des forets
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.42, 1.15, 0.55);
                    pose.mulPose(Axis.ZP.rotationDegrees(side * age * 55));
                    Boxes.draw(pose, buffers, light, edge, 0, 0, 0.45F, 0.1F, 0.1F, 1F);
                    for (int ring = 0; ring < 5; ring++) {
                        for (int blade = 0; blade < 4; blade++) {
                            pose.pushPose();
                            pose.mulPose(Axis.ZP.rotationDegrees(blade * 90 + ring * 30));
                            float reach = 0.34F - ring * 0.055F;
                            Boxes.draw(pose, buffers, light, steel, reach / 2 + 0.04F, 0, 0.08F + ring * 0.2F, reach, 0.05F, 0.14F);
                            pose.popPose();
                        }
                    }
                    pose.popPose();
                }
            }
            case SPURT -> {
                // des lames sous les pieds, comme des patins
                for (int side = -1; side <= 1; side += 2) {
                    Boxes.draw(pose, buffers, light, steel, side * 0.13F, 0.05F, 0.15F, 0.07F, 0.12F, 1.2F);
                    Boxes.draw(pose, buffers, light, edge, side * 0.13F, 0.14F, 0.75F, 0.07F, 0.16F, 0.2F);
                }
                for (int i = 0; i < 8; i++) {
                    float x = Mth.sin(i * 2.4F) * 0.7F;
                    float y = 0.3F + (i % 4) * 0.45F;
                    float z = -0.8F - ((age * 0.6F + i * 0.37F) % 2F);
                    Boxes.draw(pose, buffers, light, edge, x, y, z, 0.03F, 0.03F, 0.8F);
                }
            }
            case DAISY -> {
                pose.translate(0, 1.15, 0);
                if (age < 8) {
                    // les deux mains jointes aux poignets, doigts en lames
                    for (int side = -1; side <= 1; side += 2) {
                        for (int finger = 0; finger < 4; finger++) {
                            pose.pushPose();
                            pose.translate(0, 0, 0.7);
                            pose.mulPose(Axis.XP.rotationDegrees(side * (15 + finger * 12)));
                            Boxes.draw(pose, buffers, light, steel, -0.12F + finger * 0.08F, 0, 0.35F, 0.05F, 0.05F, 0.7F);
                            pose.popPose();
                        }
                    }
                } else {
                    // la fleur de lames s'ouvre
                    float radius = Math.min(2.4F, (age - 7) * 0.55F);
                    pose.translate(0, 0, 2);
                    for (int ring = 0; ring < 2; ring++) {
                        float size = ring == 0 ? radius : radius * 0.6F;
                        for (int petal = 0; petal < 12; petal++) {
                            pose.pushPose();
                            pose.mulPose(Axis.ZP.rotationDegrees(petal * 30 + ring * 15 + age * 6));
                            Boxes.draw(pose, buffers, light, ring == 0 ? steel : edge, size * 0.6F, 0, ring * 0.15F, size * 0.75F, 0.2F - ring * 0.05F, 0.05F);
                            Boxes.draw(pose, buffers, light, edge, size * 1.05F, 0, ring * 0.15F, size * 0.2F, 0.08F, 0.05F);
                            pose.popPose();
                        }
                    }
                }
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
