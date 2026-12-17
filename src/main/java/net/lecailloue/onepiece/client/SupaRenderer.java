package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SupaEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Lames, forets et fleur d'acier. Dans le repere dessine, +z est devant le lanceur. */
public class SupaRenderer extends EntityRenderer<SupaEntity> {
    public SupaRenderer(EntityRendererProvider.Context context) { super(context); }

    /** Les griffures : cinq lames en croissant, une par doigt. */
    private static final Mesh[] CLAWS = claws();
    /** Une grande lame d'air courbee, le long de x. */
    private static final Mesh CUT = crescent(1.5F, 0.3F, 0.7F, 0.1F);
    private static final Mesh CUT_EDGE = crescent(1.52F, 0.075F, 0.72F, 0.13F);
    private static final Mesh DRILL = drill();
    private static final Mesh DRILL_TIP = Mesh.cone(v(0, 0, 0.98F), v(0, 0, 1.3F), 0.06F, 0, 6, true);
    private static final Mesh SKATE = Mesh.blade(new Vector3f[]{v(0, 0.1F, -0.55F), v(0, 0.03F, -0.35F), v(0, 0.02F, 0.35F),
            v(0, 0.08F, 0.65F), v(0, 0.3F, 0.9F)}, new float[]{0.02F, 0.11F, 0.12F, 0.09F, 0}, v(1, 0, 0), 0.05F);
    private static final Mesh FINGER = Mesh.leaf(v(0, 0, 0), v(0, 0.06F, 0.4F), v(0, 0, 0.8F), 0.06F, v(0, 1, 0), 0.03F);
    private static final Mesh PETAL = Mesh.leaf(v(0.1F, 0, 0), v(0.65F, 0.16F, -0.05F), v(1.15F, 0, 0.3F), 0.2F, v(0, 0, 1), 0.06F);
    private static final Mesh HEART = Mesh.ball(0.2F, 0.2F, 0.14F, 6, 0.12F, 93, true);

    private static Mesh[] claws() {
        Mesh[] meshes = new Mesh[5];
        for (int finger = 0; finger < 5; finger++) {
            Vector3f[] path = new Vector3f[14];
            float[] width = new float[14];
            for (int i = 0; i < 14; i++) {
                float s = i / 13F;
                // l'arc part de la pointe et traine derriere elle
                float angle = -s * 1.25F;
                float radius = 1.5F + finger * 0.07F;
                path[i] = v(Mth.sin(angle) * radius, 1.75F - finger * 0.19F - s * 0.3F, Mth.cos(angle) * radius);
                width[i] = 0.075F * Mth.sin(Mth.PI * (0.06F + 0.94F * s * 0.9F)) * (1 - s * 0.5F);
            }
            width[0] = width[13] = 0;
            meshes[finger] = Mesh.blade(path, width, v(0, 0, 1), 0.04F);
        }
        return meshes;
    }

    private static Mesh crescent(float half, float width, float bend, float thickness) {
        Vector3f[] path = new Vector3f[17];
        float[] widths = new float[17];
        for (int i = 0; i < 17; i++) {
            float s = i / 8F - 1;
            path[i] = v(s * half, 0, -s * s * bend);
            widths[i] = width * (1 - s * s);
        }
        return Mesh.blade(path, widths, v(0, 1, 0), thickness);
    }

    /** Un foret : un cone cannele dont les rainures tournent en helice. */
    private static Mesh drill() {
        int slices = 22, around = 24;
        Vector3f[][] rings = new Vector3f[slices][around];
        for (int i = 0; i < slices; i++) {
            float s = i / (slices - 1F);
            float radius = 0.3F * (1 - s) + 0.03F;
            for (int k = 0; k < around; k++) {
                float a = k * Mth.TWO_PI / around + s * 4.2F;
                float r = radius * (k % 6 < 3 ? 1.15F : 0.55F);
                rings[i][k] = v(Mth.cos(a) * r, Mth.sin(a) * r, s);
            }
        }
        return Mesh.loft(rings, true, 4, 3);
    }

    @Override
    public void render(SupaEntity blades, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = blades.tickCount + partialTick;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-blades.getYRot()));
        switch (blades.kind()) {
            case CLAW -> {
                float sweep = -60 + Math.min(1, age / 6F) * 130;
                pose.mulPose(Axis.YP.rotationDegrees(sweep));
                for (int finger = 0; finger < 5; finger++) {
                    Shapes.solid(CLAWS[finger], pose, buffers, finger % 2 == 0 ? Shapes.EDGE : Shapes.STEEL, light);
                }
            }
            case SPAR -> {
                // le grand X : deux croissants croises, doubles
                for (int wave = 0; wave < 2; wave++) {
                    for (int side = -1; side <= 1; side += 2) {
                        pose.pushPose();
                        pose.translate(0, 0, -wave * 0.8);
                        pose.mulPose(Axis.ZP.rotationDegrees(side * 45));
                        float size = wave == 0 ? 1 : 0.68F;
                        pose.scale(size, size, size);
                        Shapes.solid(CUT, pose, buffers, Shapes.STEEL, light);
                        pose.translate(0, 0, 0.1F);
                        Shapes.shine(CUT_EDGE, pose, buffers, 0xE0EAF6FF);
                        pose.popPose();
                    }
                }
            }
            case SPIRAL -> {
                // les avant-bras deviennent des forets
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.42, 1.15, 0.45);
                    pose.mulPose(Axis.ZP.rotationDegrees(side * age * 55));
                    Shapes.solid(DRILL, pose, buffers, Shapes.STEEL, light);
                    Shapes.solid(DRILL_TIP, pose, buffers, Shapes.EDGE, light);
                    pose.popPose();
                }
            }
            case SPURT -> {
                // des lames sous les pieds, comme des patins
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.13F, 0, 0.1F);
                    Shapes.solid(SKATE, pose, buffers, Shapes.EDGE, light);
                    pose.popPose();
                }
                VertexConsumer glow = Shapes.glow(buffers);
                for (int i = 0; i < 10; i++) {
                    float x = Mth.sin(i * 2.4F) * 0.7F;
                    float y = 0.2F + (i % 5) * 0.38F;
                    float z = -0.8F - ((age * 0.6F + i * 0.37F) % 2F);
                    Shapes.stroke(glow, pose.last(), v(x, y, z), v(x, y, z - 0.9F), 0.05F, 0xD0FFFFFF);
                }
            }
            case DAISY -> {
                pose.translate(0, 1.15, 0);
                if (age < 8) {
                    // les deux mains jointes aux poignets, doigts en lames
                    for (int side = -1; side <= 1; side += 2) {
                        for (int finger = 0; finger < 4; finger++) {
                            pose.pushPose();
                            pose.translate(-0.12F + finger * 0.08F, 0, 0.7F);
                            pose.mulPose(Axis.XP.rotationDegrees(side * (15 + finger * 12)));
                            Shapes.solid(FINGER, pose, buffers, Shapes.EDGE, light);
                            pose.popPose();
                        }
                    }
                } else {
                    // la fleur de lames s'ouvre
                    float radius = Math.min(2.4F, (age - 7) * 0.55F);
                    pose.translate(0, 0, 2);
                    for (int ring = 0; ring < 2; ring++) {
                        float size = ring == 0 ? radius : radius * 0.62F;
                        for (int petal = 0; petal < 9 + ring * -2; petal++) {
                            pose.pushPose();
                            pose.mulPose(Axis.ZP.rotationDegrees(petal * 360F / (9 - ring * 2) + ring * 25 + age * 6));
                            pose.translate(0, 0, ring * 0.22F);
                            pose.scale(size, size, size);
                            Shapes.solid(PETAL, pose, buffers, ring == 0 ? Shapes.STEEL : Shapes.EDGE, light);
                            pose.popPose();
                        }
                    }
                    pose.translate(0, 0, 0.35F);
                    float heart = Math.min(1.6F, radius * 0.8F);
                    pose.scale(heart, heart, heart);
                    Shapes.solid(HEART, pose, buffers, Shapes.IRON, light);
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
