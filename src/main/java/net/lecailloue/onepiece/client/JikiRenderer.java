package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.JikiEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Ferraille, bras geant, taureau de metal et canon, en vrais modeles 3D. */
public class JikiRenderer extends EntityRenderer<JikiEntity> {
    public JikiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static final Mesh NAIL = Mesh.cone(v(0, 0, -0.25F), v(0, 0, 0.32F), 0.05F, 0, 6, true);
    private static final Mesh FIST = Mesh.ball(0.72F, 0.62F, 0.55F, 7, 0.14F, 41, true);
    private static final Mesh[] KNUCKLES = knuckles();
    private static final Mesh BODY = Mesh.ball(0.68F, 0.58F, 1.05F, 9, 0.09F, 51, true);
    private static final Mesh HUMP = Mesh.ball(0.55F, 0.45F, 0.6F, 7, 0.14F, 57, true);
    private static final Mesh HEAD = Mesh.ball(0.42F, 0.45F, 0.55F, 8, 0.07F, 61, true);
    private static final Mesh MUZZLE = Mesh.ball(0.27F, 0.22F, 0.3F, 7, 0.05F, 67, true);
    private static final Mesh NOSE_RING = Mesh.torus(0.15F, 0.035F, 16, 6);
    private static final Mesh EYE = Mesh.ball(0.075F, 0.055F, 0.05F, 6, 0, 1, false);
    private static final Mesh TAIL = Mesh.tube(Mesh.curve(v(0, 1.35F, -1.05F), v(0, 1.7F, -1.7F), v(0, 0.9F, -1.75F), 10),
            Mesh.taper(11, 0.09F, 0.03F), 7, true);
    private static final Mesh RAIL = Mesh.tube(new Vector3f[]{v(0, 0, -1.2F), v(0, 0, -0.9F), v(0, 0, 0.9F), v(0, 0, 1.5F)},
            new float[]{0.17F, 0.21F, 0.13F, 0.04F}, 8, true);
    private static final Mesh COIL = Mesh.torus(0.3F, 0.07F, 18, 6);
    private static final Mesh MUZZLE_RING = Mesh.torus(0.55F, 0.05F, 28, 6);
    private static final Mesh ORB = Mesh.ball(1, 1, 1, 10, 0, 1, false);
    private static final Mesh BEAM = Mesh.tube(new Vector3f[]{v(0, 0, 0), v(0, 0, 0.04F), v(0, 0, 0.97F), v(0, 0, 1)},
            new float[]{0.4F, 1, 1, 0.3F}, 14, false);

    private static Mesh[] knuckles() {
        Mesh[] meshes = new Mesh[4];
        for (int i = 0; i < 4; i++) {
            float x = -0.48F + i * 0.32F;
            meshes[i] = Mesh.tube(Mesh.curve(v(x, 0.42F, 0.2F), v(x, 0.45F, 0.95F), v(x, -0.3F, 0.55F), 8),
                    Mesh.taper(9, 0.17F, 0.13F), 7, true);
        }
        return meshes;
    }

    @Override
    public void render(JikiEntity jiki, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = jiki.tickCount + partialTick;
        if (jiki.kind() == JikiEntity.Kind.SCRAP && jiki.tickCount <= jiki.aux()) return;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-jiki.getYRot()));
        switch (jiki.kind()) {
            case SCRAP -> {
                pose.mulPose(Axis.XP.rotationDegrees(age * 40));
                pose.mulPose(Axis.ZP.rotationDegrees(age * 25));
                JikiModels.shard(pose, buffers, light, jiki.getId(), 0, 0, 0, 0.55F);
                Shapes.solid(NAIL, pose, buffers, Shapes.IRON, light);
            }
            case GIBSON -> {
                // part de l'epaule droite, s'allonge, frappe, puis se rentre
                float extend = age < 10 ? Mth.sin(age / 10F * Mth.HALF_PI) : age < 16 ? 1 : Math.max(0, 1 - (age - 16) / 6F);
                float length = 1 + 5.5F * extend;
                pose.translate(-0.5F, 0, 0);
                Vector3f[] arm = Mesh.curve(v(0, 0, 0), v(0.25F, 0.2F, length / 2), v(0, 0, length), 12);
                Shapes.solid(Mesh.tube(arm, Mesh.taper(13, 0.17F, 0.34F), 9, true), pose, buffers, Shapes.IRON, light);
                for (int i = 0; i < 26; i++) {
                    int at = i % 12 + 1;
                    float angle = i * 2.39996F;
                    float r = 0.2F + 0.16F * at / 12F;
                    JikiModels.shard(pose, buffers, light, i, arm[at].x + Mth.cos(angle) * r, arm[at].y + Mth.sin(angle) * r,
                            arm[at].z, 0.34F + 0.028F * at);
                }
                pose.translate(0, 0, length + 0.55F);
                Shapes.solid(FIST, pose, buffers, Shapes.IRON, light);
                for (Mesh knuckle : KNUCKLES) Shapes.solid(knuckle, pose, buffers, Shapes.SCRAP, light);
                JikiModels.heap(pose, buffers, light, 3, 18, 0, 0, -0.2F, 0.75F, 0.65F, 0.45F, 0.5F);
            }
            case BULL -> {
                float run = Mth.sin(age * 1.2F);
                pose.pushPose();
                pose.translate(0, 1.15F, -0.2F);
                Shapes.solid(BODY, pose, buffers, Shapes.IRON, light);
                JikiModels.heap(pose, buffers, light, 5, 24, 0, 0, 0, 0.68F, 0.58F, 1.0F, 0.42F);
                pose.translate(0, 0.3F, 0.45F);
                Shapes.solid(HUMP, pose, buffers, Shapes.SCRAP, light);
                pose.popPose();
                pose.pushPose();
                pose.translate(0, 1.3F + run * 0.04F, 1.15F);
                pose.mulPose(Axis.XP.rotationDegrees(14));
                Shapes.solid(HEAD, pose, buffers, Shapes.SCRAP, light);
                pose.translate(0, -0.2F, 0.42F);
                Shapes.solid(MUZZLE, pose, buffers, Shapes.IRON, light);
                pose.translate(0, -0.12F, 0.29F);
                Shapes.solid(NOSE_RING, pose, buffers, Shapes.EDGE, light);
                pose.popPose();
                for (int side = -1; side <= 1; side += 2) {
                    Shapes.solid(Mesh.horn(v(side * 0.28F, 1.55F, 1.15F), v(side * 1.25F, 1.55F, 1.2F), v(side * 1.05F, 2.2F, 1.75F), 0.17F, 9),
                            pose, buffers, Shapes.EDGE, light);
                    pose.pushPose();
                    pose.translate(side * 0.2F, 1.42F + run * 0.04F, 1.66F);
                    Shapes.shine(EYE, pose, buffers, 0xFFFF3A78);
                    pose.popPose();
                    for (int end = -1; end <= 1; end += 2) {
                        float swing = run * 0.35F * side * end;
                        float z = end > 0 ? 0.45F : -0.95F;
                        Vector3f[] leg = Mesh.curve(v(side * 0.45F, 1.0F, z), v(side * 0.55F, 0.45F, z - 0.18F * end),
                                v(side * 0.45F, 0.05F + Math.max(0, swing) * 0.6F, z + swing), 8);
                        Shapes.solid(Mesh.tube(leg, Mesh.taper(9, 0.25F, 0.13F), 8, true), pose, buffers, Shapes.SCRAP, light);
                        JikiModels.shard(pose, buffers, light, 9, leg[8].x, leg[8].y + 0.04F, leg[8].z + 0.05F, 0.34F);
                    }
                }
                Shapes.solid(TAIL, pose, buffers, Shapes.IRON, light);
            }
            case BEAM -> {
                pose.mulPose(Axis.XP.rotationDegrees(jiki.getXRot()));
                // les deux rails du canon, entoures de bobines
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.45F, 0, 0);
                    Shapes.solid(RAIL, pose, buffers, Shapes.IRON, light);
                    for (int i = 0; i < 4; i++) {
                        pose.pushPose();
                        pose.translate(0, 0, -0.8F + i * 0.5F);
                        Shapes.solid(COIL, pose, buffers, Shapes.SCRAP, light);
                        pose.popPose();
                    }
                    pose.popPose();
                }
                JikiModels.heap(pose, buffers, light, 7, 14, 0, -0.05F, -1.1F, 0.6F, 0.3F, 0.4F, 0.4F);
                float length = jiki.value();
                pose.translate(0, 0, 0.6F);
                if (length <= 0) {
                    float charge = Math.min(1, age / JikiEntity.CHARGE);
                    orb(pose, buffers, 0.08F + 0.3F * charge);
                    pose.pushPose();
                    pose.translate(0, 0, 0.4F);
                    pose.mulPose(Axis.ZP.rotationDegrees(age * 20));
                    pose.scale(1.3F - charge, 1.3F - charge, 1);
                    Shapes.shine(MUZZLE_RING, pose, buffers, 0xD0E060FF);
                    pose.popPose();
                } else {
                    float width = 0.34F * Math.max(0.2F, 1 - Math.max(0, age - JikiEntity.CHARGE) / 14F)
                            * (1 + 0.08F * Mth.sin(age * 3));
                    beam(pose, buffers, width * 0.45F, length, 0xFFFFF0FF);
                    beam(pose, buffers, width, length, 0xC0D040F0);
                    beam(pose, buffers, width * 1.7F, length, 0x507818B0);
                    orb(pose, buffers, width * 1.6F);
                    for (int i = 0; i < length; i += 2) {
                        pose.pushPose();
                        pose.translate(0, 0, (i + age * 1.7F) % length);
                        pose.scale(width * 3.4F, width * 3.4F, 1);
                        Shapes.shine(MUZZLE_RING, pose, buffers, 0x90E880FF);
                        pose.popPose();
                    }
                }
            }
        }
        pose.popPose();
        super.render(jiki, yaw, partialTick, pose, buffers, light);
    }

    private static void beam(PoseStack pose, MultiBufferSource buffers, float width, float length, int colour) {
        pose.pushPose();
        pose.scale(width, width, length);
        Shapes.shine(BEAM, pose, buffers, colour);
        pose.popPose();
    }

    private static void orb(PoseStack pose, MultiBufferSource buffers, float size) {
        pose.pushPose();
        pose.scale(size * 0.6F, size * 0.6F, size * 0.6F);
        Shapes.shine(ORB, pose, buffers, 0xFFFFF0FF);
        pose.scale(1.7F, 1.7F, 1.7F);
        Shapes.shine(ORB, pose, buffers, 0x80D040F0);
        pose.popPose();
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(JikiEntity jiki) { return TextureAtlas.LOCATION_BLOCKS; }
}
