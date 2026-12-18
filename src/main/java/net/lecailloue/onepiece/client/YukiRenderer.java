package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.YukiEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.hash;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La neige de Monet : boules, seisme, terre de neige et blizzards. */
public class YukiRenderer extends EntityRenderer<YukiEntity> {
    private static final ResourceLocation TEXTURE = ResourceLocation.withDefaultNamespace("textures/block/snow.png");
    private static final BlockState SNOW = Blocks.SNOW_BLOCK.defaultBlockState();
    private static final BlockState ICE = Blocks.PACKED_ICE.defaultBlockState();
    /** Un ruban qui s'enroule trois fois autour d'un cylindre de rayon 1 et de hauteur 1. */
    private static final Mesh WALL = wall(3, 0.022F);
    private static final Mesh WALL_THIN = wall(2, 0.035F);

    public YukiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static Mesh wall(int turns, float thick) {
        int steps = 96;
        Vector3f[] path = new Vector3f[steps + 1];
        float[] radius = new float[steps + 1];
        for (int i = 0; i <= steps; i++) {
            float t = i / (float) steps, a = t * Mth.TWO_PI * turns;
            path[i] = v(Mth.cos(a), t, Mth.sin(a));
            radius[i] = thick * Mth.sin(Mth.PI * t);
        }
        return Mesh.tube(path, radius, 6, false);
    }

    @Override
    public void render(YukiEntity snow, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = snow.tickCount + partialTick;
        pose.pushPose();
        switch (snow.kind()) {
            case BALL -> ball(snow, pose, buffers, light, age);
            case QUAKE -> quake(snow, pose, buffers, light, age);
            case FIELD -> field(snow, pose, buffers, age);
            case MINI -> storm(pose, buffers, age, snow.radius(YukiEntity.MINI_RADIUS), 4.4F, 4, 80, YukiEntity.MINI_TIME, 0.5F);
            case BIG -> storm(pose, buffers, age, snow.radius(YukiEntity.BIG_RADIUS), 16, 8, 260, YukiEntity.BIG_TIME, 2F);
        }
        pose.popPose();
        super.render(snow, yaw, partialTick, pose, buffers, light);
    }

    private static void ball(YukiEntity snow, PoseStack pose, MultiBufferSource buffers, int light, float age) {
        if (snow.aux() == 0) return;
        pose.mulPose(Axis.YP.rotationDegrees(-snow.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(snow.getXRot()));
        pose.translate(0, 0.3F, 0);
        // la traine
        for (int i = 1; i <= 3; i++) {
            float s = 0.22F / i;
            Boxes.draw(pose, buffers, light, SNOW, (hash(i) - 0.5F) * 0.12F, (hash(i + 5) - 0.5F) * 0.12F, -0.42F * i, s, s, s);
        }
        pose.mulPose(Axis.ZP.rotationDegrees(age * 37));
        pose.mulPose(Axis.XP.rotationDegrees(age * 23));
        Boxes.draw(pose, buffers, light, SNOW, 0, 0, 0, 0.34F, 0.34F, 0.34F);
    }

    /** Des blocs de neige se soulevent le long du passage de la vague. */
    private static void quake(YukiEntity snow, PoseStack pose, MultiBufferSource buffers, int light, float age) {
        float length = (float) YukiEntity.QUAKE_LENGTH * Math.max(1F, snow.value());
        pose.mulPose(Axis.YP.rotationDegrees(-snow.getYRot()));
        for (int i = 0; i < 80; i++) {
            float along = hash(i) * length;
            float width = 1.6F + along * 0.12F;
            float lateral = (hash(i + 100) - 0.5F) * 2 * width;
            // la vague passe a "along" au tick along - 2
            float t = age - along - 2;
            if (t < 0 || t > 18) continue;
            float rise = Mth.sin(Mth.PI * Mth.clamp(t / 18F, 0, 1));
            float high = (0.9F + 2F * hash(i + 200)) * rise;
            if (high < 0.05F) continue;
            float size = 0.55F + 0.7F * hash(i + 300);
            pose.pushPose();
            pose.translate(lateral, 0, along);
            pose.mulPose(Axis.ZP.rotationDegrees((hash(i + 400) - 0.5F) * 40 * rise));
            pose.mulPose(Axis.XP.rotationDegrees((hash(i + 500) - 0.5F) * 40 * rise));
            Boxes.draw(pose, buffers, light, i % 4 == 0 ? ICE : SNOW, 0, high / 2, 0, size, high, size);
            pose.popPose();
        }
    }

    /** Un anneau de givre qui s'etend jusqu'au bord de la terre de neige. */
    private static void field(YukiEntity snow, PoseStack pose, MultiBufferSource buffers, float age) {
        if (age > 64) return;
        float radius = snow.radius(YukiEntity.FIELD_RADIUS) * Mth.clamp(age / YukiEntity.FIELD_SPREAD, 0.02F, 1);
        float fade = Mth.clamp((64 - age) / 14F, 0, 1);
        VertexConsumer glow = Shapes.glow(buffers);
        Shapes.ring(glow, pose.last(), radius, 3F, 2F, 0.1F, ((int) (0xB0 * fade) << 24) | 0xF4FAFF);
        Shapes.disc(glow, pose.last(), radius, 0.07F, ((int) (0x30 * fade) << 24) | 0xFFFFFF, ((int) (0x0C * fade) << 24) | 0xFFFFFF);
    }

    /** Un blizzard : des rubans de vent, de la neige qui tourne et un mur de givre. */
    private static void storm(PoseStack pose, MultiBufferSource buffers, float age, float radius, float height, int bands, int grains, int time, float flake) {
        float grow = Mth.clamp(age / 12, 0.05F, 1) * Mth.clamp((time - age) / 12, 0, 1);
        int full = LightTexture.FULL_BRIGHT;
        for (int i = 0; i < bands; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(-age * (16 + i * 3) + i * 360F / bands));
            float wide = radius * grow * (0.9F + 0.05F * (i % 3));
            pose.scale(wide, height * grow, wide);
            Shapes.shine(i % 2 == 0 ? WALL : WALL_THIN, pose, buffers, 0x60F2F8FF);
            pose.popPose();
        }
        for (int i = 0; i < grains; i++) {
            float up = (hash(i) + age * 0.02F * (0.5F + hash(i + 9))) % 1F;
            float a = i * 2.39996F + age * (0.3F + 0.25F * hash(i + 4));
            float r = radius * grow * (0.3F + 0.75F * hash(i + 7));
            float size = (0.1F + 0.16F * hash(i + 11)) * flake;
            Boxes.draw(pose, buffers, full, SNOW, Mth.cos(a) * r, up * height * grow, Mth.sin(a) * r, size, size, size);
        }
        VertexConsumer glow = Shapes.glow(buffers);
        Shapes.ring(glow, pose.last(), radius * grow, 1.4F, height * grow, 0.05F, 0x58E8F4FF);
        Shapes.disc(glow, pose.last(), radius * grow, 0.06F, 0x38FFFFFF, 0x10D8ECFF);
    }

    @Override
    public ResourceLocation getTextureLocation(YukiEntity snow) { return TEXTURE; }
}
