package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.Powers;
import net.lecailloue.onepiece.ZushiEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/** Champs de gravite violets, meteore et rocher volant. */
public class ZushiRenderer extends EntityRenderer<ZushiEntity> {
    public ZushiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static final int VIOLET = 0xF29B3FD0;
    private static final int HALO = 0x559B3FD0;
    private static final int NIGHT = 0xE6301048;

    private static float chance(int i, float salt) {
        return Mth.frac(Mth.sin(i * 12.9898F + salt) * 43758.547F);
    }

    /**
     * La gravite comme sur un dessin : des traits violets de toutes les tailles autour de la zone, quelques croix,
     * et un grand cercle au sol.
     *
     * @param speed vitesse de chute des traits (negative : ils montent)
     */
    private void field(PoseStack pose, MultiBufferSource buffers, float radius, float age, float speed, boolean ground) {
        VertexConsumer glow = Shapes.glow(buffers);
        PoseStack.Pose at = pose.last();
        float height = 4.2F;
        int count = 16 + (int) (radius * 5);
        for (int i = 0; i < count; i++) {
            float angle = i * 2.39996F;
            float r = 0.8F + (radius - 0.8F) * Mth.sqrt((i + 0.5F) / count);
            float x = Mth.cos(angle) * r, z = Mth.sin(angle) * r;
            float length = 0.3F + chance(i, 1) * chance(i, 2) * 1.5F + 0.2F * chance(i, 3);
            float y = Mth.positiveModulo(chance(i, 4) * height - age * speed * (0.8F + 0.4F * chance(i, 5)), height) + 0.1F;
            float lean = (chance(i, 6) - 0.5F) * 0.1F;
            float seen = Mth.clamp(Math.min(y - 0.1F, height - y) * 2F + 0.25F, 0, 1);
            int colour = (int) (242 * seen) << 24 | (VIOLET & 0xFFFFFF);
            Shapes.stroke(glow, at, new Vector3f(x, y, z), new Vector3f(x + lean, y + length, z - lean), 0.085F, colour);
        }
        // les croix, toujours tournees vers la camera
        float yaw = entityRenderDispatcher.camera.getYRot() * Mth.DEG_TO_RAD;
        Vector3f right = new Vector3f(Mth.cos(yaw), 0, Mth.sin(yaw));
        for (int i = 0; i < 4; i++) {
            float angle = i * Mth.HALF_PI + 0.6F;
            float r = Math.min(radius * 0.55F, 3.5F);
            Vector3f centre = new Vector3f(Mth.cos(angle) * r, 0.9F + 0.5F * chance(i, 7), Mth.sin(angle) * r);
            float size = 0.3F + 0.12F * Mth.sin(age * 0.35F + i * 1.9F);
            Vector3f arm = new Vector3f(right).mul(size * 1.2F);
            Shapes.stroke(glow, at, new Vector3f(centre).sub(arm), new Vector3f(centre).add(arm), 0.085F, VIOLET);
            Shapes.stroke(glow, at, new Vector3f(centre).sub(0, size * 1.5F, 0), new Vector3f(centre).add(0, size * 1.5F, 0), 0.085F, VIOLET);
        }
        if (ground) {
            Shapes.ring(glow, at, radius, 0.16F, 0.14F, 0.05F, VIOLET);
            Shapes.ring(glow, at, radius, 0.6F, 0, 0.04F, HALO);
        }
    }

    /** Le point violet au sol : c'est la que la meteorite va s'ecraser. */
    private static void marker(PoseStack pose, MultiBufferSource buffers, float age) {
        VertexConsumer glow = Shapes.glow(buffers);
        float beat = 0.5F + 0.5F * Mth.sin(age * 0.45F);
        Shapes.disc(glow, pose.last(), 0.9F + 0.12F * beat, 0.08F, 0xFFC060F0, 0xFF8A2BC0);
        Shapes.disc(glow, pose.last(), 2.2F + 0.3F * beat, 0.07F, 0xC09B3FD0, 0x009B3FD0);
        Shapes.ring(glow, pose.last(), 1.9F - 0.6F * Mth.frac(age * 0.05F), 0.16F, 0, 0.09F, VIOLET);
    }

    private static final Mesh RING_WIDE = Mesh.torus(1.55F, 0.035F, 56, 6);
    private static final Mesh RING_SMALL = Mesh.torus(1.2F, 0.025F, 48, 6);
    private static final Mesh ORB = Mesh.ball(1, 1, 1, 8, 0, 1, false);
    private static final Mesh[] SWIRL = swirl();

    /** Les bras de la spirale qui tourne sous le rocher, rayon 1. */
    private static Mesh[] swirl() {
        Mesh[] arms = new Mesh[5];
        for (int arm = 0; arm < arms.length; arm++) {
            Vector3f[] path = new Vector3f[16];
            float[] width = new float[16];
            for (int i = 0; i < 16; i++) {
                float s = i / 15F;
                float angle = arm * Mth.TWO_PI / arms.length + s * 3F;
                path[i] = Mesh.v(Mth.cos(angle) * (0.1F + 0.9F * s), -0.25F * (1 - s), Mth.sin(angle) * (0.1F + 0.9F * s));
                width[i] = 0.1F * Mth.sin(Mth.PI * (0.05F + 0.95F * s));
            }
            width[15] = 0;
            arms[arm] = Mesh.blade(path, width, Mesh.v(0, 1, 0), 0.02F);
        }
        return arms;
    }

    /**
     * Le vol sur le rocher : anneaux de gravite qui basculent, tourbillon dessous, rubans qui montent, orbes,
     * trainee quand on avance et cercle qui suit sur le sol.
     */
    private void flight(ZushiEntity gravity, float age, float partialTick, Vec3 here, PoseStack pose,
                        MultiBufferSource buffers, int light) {
        Entity rider = gravity.level().getEntity(gravity.ownerId());
        Vec3 speed = Vec3.ZERO;
        double height = 0;
        if (rider != null) {
            // colle au joueur, meme quand il vole vite
            Vec3 to = rider.getPosition(partialTick).subtract(here);
            pose.translate(to.x, to.y, to.z);
            speed = new Vec3(rider.getX() - rider.xo, rider.getY() - rider.yo, rider.getZ() - rider.zo);
            if (rider instanceof Player player) height = Powers.heightAboveGround(player);
        }
        float bob = Mth.sin(age * 0.15F) * 0.04F;

        pose.pushPose();
        pose.translate(0, -0.45F + bob, 0);
        pose.pushPose();
        pose.scale(1, 0.42F, 1);
        MeteorModel.stone(pose, buffers, light, 1.05F);
        pose.popPose();
        for (int i = 0; i < 9; i++) {
            float angle = age * 0.07F + i * Mth.TWO_PI / 9;
            pose.pushPose();
            pose.translate(Mth.cos(angle) * 1.4F, Mth.sin(age * 0.2F + i) * 0.22F, Mth.sin(angle) * 1.4F);
            pose.mulPose(Axis.YP.rotationDegrees(age * 5 + i * 60));
            MeteorModel.pebble(pose, buffers, light, 0.12F + (i % 3) * 0.055F);
            pose.popPose();
        }

        // le tourbillon violet sous le rocher
        pose.pushPose();
        pose.translate(0, -0.42F, 0);
        Shapes.disc(Shapes.glow(buffers), pose.last(), 1.35F, 0, 0xB09B3FD0, 0x009B3FD0);
        for (int layer = 0; layer < 2; layer++) {
            pose.pushPose();
            pose.translate(0, -layer * 0.32F, 0);
            pose.mulPose(Axis.YP.rotationDegrees(age * (11 + layer * 6) * (layer == 0 ? 1 : -1)));
            pose.scale(1.5F - layer * 0.55F, 1, 1.5F - layer * 0.55F);
            for (Mesh arm : SWIRL) Shapes.shine(arm, pose, buffers, layer == 0 ? 0xE09B3FD0 : 0xC0C070F0);
            pose.popPose();
        }
        pose.popPose();

        // deux anneaux qui basculent en sens contraire, avec chacun une perle de lumiere
        for (int i = 0; i < 2; i++) {
            pose.pushPose();
            pose.translate(0, 0.25F + i * 0.1F, 0);
            pose.mulPose(Axis.YP.rotationDegrees(age * (i == 0 ? 3.5F : -5F)));
            pose.mulPose(Axis.XP.rotationDegrees(90 + (i == 0 ? 17 : -24)));
            Mesh ring = i == 0 ? RING_WIDE : RING_SMALL;
            Shapes.shine(ring, pose, buffers, i == 0 ? 0xE0A848E0 : 0xC0D890FF);
            float radius = i == 0 ? 1.55F : 1.2F;
            pose.mulPose(Axis.ZP.rotationDegrees(age * (i == 0 ? 11 : -14)));
            pose.translate(radius, 0, 0);
            pose.scale(0.09F, 0.09F, 0.09F);
            Shapes.shine(ORB, pose, buffers, 0xFFF0D0FF);
            pose.scale(2.1F, 2.1F, 2.1F);
            Shapes.shine(ORB, pose, buffers, 0x70B850F0);
            pose.popPose();
        }

        // trois rubans d'energie qui montent en helice
        for (int ribbon = 0; ribbon < 3; ribbon++) {
            Vector3f[] path = new Vector3f[18];
            float[] radius = new float[18];
            float rise = Mth.positiveModulo(age * 0.028F + ribbon / 3F, 1F);
            for (int i = 0; i < 18; i++) {
                float s = i / 17F;
                float angle = age * 0.16F + ribbon * Mth.TWO_PI / 3 + s * 2.6F;
                float r = 1.25F - 0.35F * s;
                path[i] = Mesh.v(Mth.cos(angle) * r, -0.3F + rise * 0.7F + s * 0.75F, Mth.sin(angle) * r);
                radius[i] = 0.05F * Mth.sin(Mth.PI * s) * Mth.sin(Mth.PI * rise);
            }
            Shapes.shine(Mesh.tube(path, radius, 6, false), pose, buffers, 0xD0B860F0);
        }

        // la trainee, a l'oppose du mouvement
        float fast = (float) Math.min(1.2, speed.length());
        if (fast > 0.08F) {
            Vector3f back = speed.toVector3f().normalize().negate();
            VertexConsumer glow = Shapes.glow(buffers);
            for (int i = 0; i < 18; i++) {
                float angle = i * 2.39996F;
                float r = 0.35F + chance(i, 1) * 1.1F;
                float along = Mth.positiveModulo(chance(i, 2) * 3F + age * 0.35F, 3F);
                Vector3f from = Mesh.v(Mth.cos(angle) * r, Mth.sin(angle) * r * 0.45F, Mth.sin(angle) * r)
                        .add(new Vector3f(back).mul(0.5F + along));
                Vector3f to = new Vector3f(from).add(new Vector3f(back).mul((0.5F + chance(i, 3)) * fast * 2));
                Shapes.stroke(glow, pose.last(), from, to, 0.08F, (int) (230 * (1 - along / 3F)) << 24 | 0x9B3FD0);
            }
        }
        pose.popPose();

        pose.pushPose();
        pose.translate(0, -1.6F, 0);
        field(pose, buffers, 1.7F, age, 0.25F, false);
        pose.popPose();

        // le cercle de gravite reste au sol, sous le rocher
        if (height > 1.2 && height < 16) {
            VertexConsumer glow = Shapes.glow(buffers);
            float beat = Mth.frac(age * 0.04F);
            float floor = (float) -height + 0.05F;
            Shapes.ring(glow, pose.last(), 1.7F, 0.14F, 0.12F, floor, VIOLET);
            Shapes.ring(glow, pose.last(), 0.4F + beat * 1.6F, 0.1F, 0, floor + 0.01F, (int) (230 * (1 - beat)) << 24 | 0x9B3FD0);
            Shapes.disc(glow, pose.last(), 1.7F, floor - 0.01F, 0x559B3FD0, 0x009B3FD0);
        }
    }

    @Override
    public void render(ZushiEntity gravity, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        int bright = LightTexture.FULL_BRIGHT;
        float age = gravity.tickCount + partialTick;
        Vec3 here = gravity.getPosition(partialTick);
        pose.pushPose();
        switch (gravity.kind()) {
            case CRUSH -> field(pose, buffers, (float) ZushiEntity.CRUSH_RADIUS * gravity.zone(), age, 0.4F, true);
            case TIGER -> {
                pose.mulPose(Axis.YP.rotationDegrees(-gravity.getYRot()));
                pose.scale(gravity.zone(), gravity.zone(), gravity.zone());
                VertexConsumer glow = Shapes.glow(buffers);
                // un large croissant au coeur noir, suivi de traits de vitesse
                Shapes.crescent(glow, pose.last(), 2.8F, 1.7F, 0.5F, 1.1F, VIOLET);
                Shapes.crescent(glow, pose.last(), 2.2F, 1.2F, 0.3F, 0.6F, NIGHT);
                for (int i = 0; i < 14; i++) {
                    float x = (chance(i, 1) - 0.5F) * 5F;
                    float y = (chance(i, 2) - 0.5F) * 1.8F;
                    float z = -0.6F - Mth.positiveModulo(chance(i, 3) * 3F + age * 0.4F, 3F);
                    Shapes.stroke(glow, pose.last(), new Vector3f(x, y, z), new Vector3f(x, y, z - 0.5F - chance(i, 4)), 0.08F, VIOLET);
                }
            }
            case LIFT -> {
                float radius = (float) ZushiEntity.LIFT_RADIUS;
                boolean falling = age > 25;
                field(pose, buffers, radius, age, falling ? 0.9F : -0.2F, true);
                float height = (falling ? Math.max(0, 25 - (age - 25) * 4) / 25F * 3F : age / 25F * 3F) * gravity.liftScale();
                for (int i = 0; i < 14; i++) {
                    float angle = i * 2.39996F;
                    float r = 2F + (i * 5 % 14) / 14F * (radius - 2.5F);
                    pose.pushPose();
                    pose.translate(Mth.cos(angle) * r, 0.15F + height * (0.5F + (i % 3) * 0.3F), Mth.sin(angle) * r);
                    pose.mulPose(Axis.YP.rotationDegrees(age * 6 + i * 50));
                    pose.mulPose(Axis.XP.rotationDegrees(age * 4 + i * 30));
                    MeteorModel.pebble(pose, buffers, light, 0.15F + (i % 4) * 0.07F);
                    pose.popPose();
                }
            }
            case METEOR -> {
                Vec3 end = gravity.target().subtract(here);
                pose.pushPose();
                pose.translate(end.x, end.y, end.z);
                marker(pose, buffers, age);
                pose.popPose();
                float progress = gravity.fallProgress(partialTick);
                if (progress >= 1) break;
                Vec3 shown = ZushiEntity.fallPoint(gravity.start(), gravity.target(), progress).subtract(here);
                pose.translate(shown.x, shown.y + 1.6, shown.z);
                MeteorModel.draw(pose, buffers, light, 1.55F, age, gravity.target().subtract(gravity.start()).normalize());
            }
            case GIANT -> {
                float size = ZushiEntity.size(gravity.value());
                Vec3 end = gravity.target().subtract(here);
                pose.pushPose();
                pose.translate(end.x, end.y, end.z);
                marker(pose, buffers, age);
                pose.popPose();
                Entity owner = gravity.level().getEntity(gravity.ownerId());
                if (!gravity.falling()) {
                    if (owner != null) {
                        Vec3 from = owner.getPosition(partialTick).subtract(here);
                        pose.pushPose();
                        pose.translate(from.x, from.y, from.z);
                        field(pose, buffers, 2.8F, age, -0.18F, true);
                        pose.popPose();
                        // les morceaux arraches au sol montent en tourbillon vers la meteorite
                        for (int i = 0; i < 24; i++) {
                            float t = Mth.positiveModulo(age * 0.025F + i / 24F, 1F);
                            float angle = i * 2.39996F;
                            float reach = 4F + (i % 5) * 1.4F;
                            float x = (float) Mth.lerp(t, from.x + Mth.cos(angle) * reach, 0);
                            float y = (float) Mth.lerp(t * t, from.y, size / 2);
                            float zz = (float) Mth.lerp(t, from.z + Mth.sin(angle) * reach, 0);
                            pose.pushPose();
                            pose.translate(x, y, zz);
                            pose.mulPose(Axis.YP.rotationDegrees(age * 12 + i * 40));
                            pose.mulPose(Axis.XP.rotationDegrees(age * 9 + i * 70));
                            MeteorModel.pebble(pose, buffers, light, 0.2F + (i % 4) * 0.09F);
                            pose.popPose();
                        }
                    }
                    pose.translate(0, size / 2, 0);
                    MeteorModel.draw(pose, buffers, light, size / 2, age, null);
                } else {
                    Vec3 shown = ZushiEntity.fallPoint(gravity.start(), gravity.target(), gravity.fallProgress(partialTick)).subtract(here);
                    pose.translate(shown.x, shown.y + size / 2, shown.z);
                    MeteorModel.draw(pose, buffers, bright, size / 2, age, gravity.target().subtract(gravity.start()).normalize());
                }
            }
            case ROCK -> flight(gravity, age, partialTick, here, pose, buffers, light);
        }
        pose.popPose();
        super.render(gravity, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(ZushiEntity gravity) { return TextureAtlas.LOCATION_BLOCKS; }
}
