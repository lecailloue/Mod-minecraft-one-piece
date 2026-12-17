package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.YamiEntity;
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

/** Tourbillons, trou noir et fumees noires : de vraies formes courbes, noires bordees de violet. */
public class YamiRenderer extends EntityRenderer<YamiEntity> {
    public YamiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static final int BLACK = 0xF40A0112;
    private static final int VIOLET = 0xD07A28C8;
    private static final int MIST = 0x70481070;

    private static final Mesh ORB = Mesh.ball(1, 1, 1, 10, 0, 1, false);
    private static final Mesh[] SMOKE = {Mesh.ball(1, 1, 1, 9, 0.22F, 81, false), Mesh.ball(1, 0.85F, 1, 9, 0.28F, 83, false),
            Mesh.ball(0.9F, 1.15F, 0.9F, 9, 0.25F, 89, false)};
    private static final Mesh[] ARMS = arms(0);
    private static final Mesh[] EDGES = arms(1);
    private static final Mesh DEBRIS = Mesh.ball(0.55F, 0.4F, 0.5F, 4, 0.5F, 91, true);

    /** Les quatre bras d'une spirale de rayon 1, a plat ; version 1 : le lisere violet. */
    private static Mesh[] arms(int edge) {
        Mesh[] meshes = new Mesh[4];
        for (int arm = 0; arm < 4; arm++) {
            Vector3f[] path = new Vector3f[18];
            float[] width = new float[18];
            for (int i = 0; i < 18; i++) {
                float s = i / 17F;
                float angle = arm * Mth.HALF_PI + s * 3.6F + edge * 0.2F;
                float radius = 0.08F + s * (edge == 0 ? 0.92F : 1.02F);
                path[i] = v(Mth.cos(angle) * radius, edge * 0.01F, Mth.sin(angle) * radius);
                width[i] = (edge == 0 ? 0.17F : 0.055F) * Mth.sin(Mth.PI * (0.08F + 0.92F * s));
            }
            width[17] = 0;
            meshes[arm] = Mesh.blade(path, width, v(0, 1, 0), 0.03F);
        }
        return meshes;
    }

    private static void spiral(PoseStack pose, MultiBufferSource buffers, float radius, float spin, float y) {
        pose.pushPose();
        pose.translate(0, y, 0);
        pose.mulPose(Axis.YP.rotationDegrees(spin));
        pose.scale(radius, 1, radius);
        for (Mesh arm : ARMS) Shapes.shine(arm, pose, buffers, BLACK);
        for (Mesh edge : EDGES) Shapes.shine(edge, pose, buffers, VIOLET);
        pose.popPose();
    }

    /** Une bouffee de tenebres : coeur noir et brume violette autour. */
    private static void puff(PoseStack pose, MultiBufferSource buffers, int which, float x, float y, float z, float size, float spin) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.mulPose(Axis.YP.rotationDegrees(spin));
        pose.mulPose(Axis.XP.rotationDegrees(spin * 0.7F));
        pose.scale(size, size, size);
        Shapes.shine(SMOKE[which % 3], pose, buffers, BLACK);
        pose.scale(1.4F, 1.4F, 1.4F);
        Shapes.shine(SMOKE[(which + 1) % 3], pose, buffers, MIST);
        pose.popPose();
    }

    @Override
    public void render(YamiEntity yami, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = yami.tickCount + partialTick;
        Entity owner = yami.level().getEntity(yami.ownerId());
        pose.pushPose();
        switch (yami.kind()) {
            case VORTEX -> {
                Entity target = yami.level().getEntity(yami.aux());
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(-yami.getYRot()));
                pose.translate(0, 0, 0.9);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                spiral(pose, buffers, 0.95F, age * 30, 0);
                puff(pose, buffers, 0, 0, 0, 0, 0.17F, age * 20);
                pose.popPose();
                if (target != null && owner != null) {
                    // le flux de tenebres entre la main et la cible : deux filaments qui se tordent
                    Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0).subtract(yami.getPosition(partialTick));
                    Vector3f end = to.toVector3f();
                    for (int strand = 0; strand < 3; strand++) {
                        Vector3f[] path = new Vector3f[20];
                        float[] radius = new float[20];
                        for (int i = 0; i < 20; i++) {
                            float s = i / 19F;
                            float twist = s * 11 - age * 0.7F + strand * 2.1F;
                            float spread = 0.32F * Mth.sin(s * Mth.PI);
                            path[i] = new Vector3f(end).mul(s).add(Mth.cos(twist) * spread, Mth.sin(twist) * spread, Mth.sin(twist * 0.6F) * spread);
                            radius[i] = (strand == 2 ? 0.035F : 0.11F) * (0.6F + 0.4F * Mth.sin(s * 9 + age));
                        }
                        Shapes.shine(Mesh.tube(path, radius, 8, false), pose, buffers, strand == 2 ? VIOLET : BLACK);
                    }
                    for (int i = 0; i < 5; i++) {
                        float s = Mth.positiveModulo(1 - age * 0.06F - i * 0.2F, 1F);
                        puff(pose, buffers, i, end.x * s, end.y * s, end.z * s, 0.1F + 0.08F * s, age * 15 + i * 70);
                    }
                }
            }
            case HOLE -> {
                float radius = (float) Math.min(YamiEntity.HOLE_RADIUS, 1.5 + age * 0.35);
                Shapes.disc(Shapes.glow(buffers), pose.last(), radius, 0.03F, 0xFF05000A, BLACK);
                Shapes.disc(Shapes.glow(buffers), pose.last(), radius * 1.18F, 0.025F, 0xC0300858, 0x00481070);
                spiral(pose, buffers, radius, age * 8, 0.07F);
                // des tentacules de tenebres qui sortent du sol
                for (int i = 0; i < 12; i++) {
                    float angle = i * 2.39996F + age * 0.03F;
                    float r = radius * (((i * 7) % 12) + 2) / 14F;
                    float height = 0.6F + 1.1F * Mth.abs(Mth.sin(age * 0.11F + i));
                    float x = Mth.cos(angle) * r, z = Mth.sin(angle) * r;
                    float lean = Mth.sin(age * 0.2F + i * 2) * 0.6F;
                    Shapes.shine(Mesh.horn(v(x, 0, z), v(x + lean, height * 0.8F, z - lean * 0.5F),
                            v(x * 0.6F - lean * 0.3F, height, z * 0.6F + lean), 0.16F, 7), pose, buffers, BLACK);
                }
                for (int i = 0; i < 10; i++) {
                    float angle = i * 2.4F + age * 0.08F;
                    float r = radius * ((i * 7) % 10 + 1) / 11F;
                    float rise = Mth.positiveModulo(age * 0.04F + i * 0.29F, 1F);
                    puff(pose, buffers, i, Mth.cos(angle) * r, 0.1F + rise * 1.5F, Mth.sin(angle) * r, 0.2F * (1 - rise), age * 8 + i * 50);
                }
            }
            case SHIELD -> {
                for (int i = 0; i < 9; i++) {
                    float angle = age * 0.25F + i * Mth.TWO_PI / 9;
                    float y = 0.4F + (i % 3) * 0.6F + Mth.sin(age * 0.3F + i) * 0.15F;
                    puff(pose, buffers, i, Mth.cos(angle) * 1.3F, y, Mth.sin(angle) * 1.3F, 0.2F, age * 12 + i * 40);
                    // la queue de fumee derriere chaque boule
                    Shapes.shine(Mesh.horn(v(Mth.cos(angle) * 1.3F, y, Mth.sin(angle) * 1.3F),
                            v(Mth.cos(angle - 0.4F) * 1.36F, y, Mth.sin(angle - 0.4F) * 1.36F),
                            v(Mth.cos(angle - 0.85F) * 1.3F, y - 0.1F, Mth.sin(angle - 0.85F) * 1.3F), 0.13F, 6), pose, buffers, MIST);
                }
            }
            case BURST -> {
                int pieces = yami.aux();
                for (int i = 0; i < pieces; i++) {
                    float angle = i * 2.39996F;
                    float distance = age * (0.45F + (i % 5) * 0.08F);
                    float y = (i % 4) * 0.45F + age * 0.06F * (i % 3) - age * age * 0.006F;
                    float size = 0.3F + (i % 3) * 0.14F;
                    pose.pushPose();
                    pose.translate(Mth.cos(angle) * distance, y, Mth.sin(angle) * distance);
                    pose.mulPose(Axis.XP.rotationDegrees(age * 30 + i * 40));
                    pose.scale(size, size, size);
                    if (i % 3 == 0) Shapes.solid(DEBRIS, pose, buffers, Shapes.IRON, light);
                    else Shapes.shine(DEBRIS, pose, buffers, BLACK);
                    pose.popPose();
                }
                pose.pushPose();
                pose.translate(0, 0.8F, 0);
                float wave = 0.5F + age * 0.45F;
                pose.scale(wave, wave * 0.7F, wave);
                Shapes.shine(ORB, pose, buffers, (int) Math.max(0, 110 - age * 9) << 24 | 0x481070);
                pose.popPose();
            }
            case FIST -> {
                pose.mulPose(Axis.YP.rotationDegrees(-yami.getYRot()));
                float grow = Math.min(1, age / 5F);
                pose.scale(grow, grow, grow);
                pose.pushPose();
                pose.scale(1.6F, 1.6F, 1.6F);
                MochiModels.fist(pose, buffers, Shapes.DARK, light);
                pose.popPose();
                pose.mulPose(Axis.XP.rotationDegrees(90));
                spiral(pose, buffers, 1.3F, age * 40, -0.1F);
                for (int i = 0; i < 6; i++) {
                    float angle = age * 0.5F + i * Mth.TWO_PI / 6;
                    puff(pose, buffers, i, Mth.cos(angle) * 0.7F, -0.4F, Mth.sin(angle) * 0.7F, 0.16F, age * 20);
                }
            }
        }
        pose.popPose();
        super.render(yami, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(YamiEntity yami) { return TextureAtlas.LOCATION_BLOCKS; }
}
