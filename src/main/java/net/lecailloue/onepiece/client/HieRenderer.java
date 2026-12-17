package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.HieEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La glace d'Aokiji. */
public class HieRenderer extends EntityRenderer<HieEntity> {
    private static final int WHITE = 0xFFFFFFFF;
    private static final Mesh BLOCK = Mesh.ball(1, 1, 1, 5, 0.1F, 11, true);
    private static final Mesh BODY = Mesh.ball(0.38F, 0.36F, 0.8F, 8, 0.05F, 5, true);
    private static final Mesh NECK = Mesh.tube(Mesh.curve(v(0, 0.08F, 0.55F), v(0, 0.12F, 1.05F), v(0, 0.55F, 1.22F), 8),
            Mesh.taper(9, 0.24F, 0.13F), 7, true);
    private static final Mesh HEAD = Mesh.ball(0.2F, 0.2F, 0.27F, 6, 0, 0, true).moved(0, 0.6F, 1.32F);
    private static final Mesh BEAK = Mesh.cone(v(0, 0.6F, 1.52F), v(0, 0.46F, 2.25F), 0.12F, 0, 6, true);
    private static final Mesh EYE = Mesh.ball(0.05F, 0.05F, 0.05F, 5, 0, 0, false);
    private static final Mesh CREST = Mesh.leaf(v(0, 0.75F, 1.3F), v(0, 1.15F, 1.0F), v(0, 1.05F, 0.4F), 0.12F, v(1, 0, 0), 0.04F);
    private static final List<Mesh> RIGHT_WING = wing(-1), LEFT_WING = wing(1), TAIL = tail();

    public HieRenderer(EntityRendererProvider.Context context) { super(context); }

    private static List<Mesh> wing(int side) {
        List<Mesh> feathers = new ArrayList<>();
        for (int k = 0; k < 7; k++) {
            float back = k * 0.17F;
            feathers.add(Mesh.leaf(v(0, 0, 0.35F - back * 0.7F), v(side * (1.2F - back * 0.3F), 0.16F, 0.35F - back),
                    v(side * (2.3F - back * 1.3F), 0, -0.15F - back * 1.5F), 0.17F, v(0, 1, 0), 0.05F));
        }
        return feathers;
    }

    private static List<Mesh> tail() {
        List<Mesh> feathers = new ArrayList<>();
        for (int i = -3; i <= 3; i++) {
            feathers.add(Mesh.leaf(v(0, 0.05F, -0.65F), v(i * 0.18F, 0.45F, -1.7F),
                    v(i * 0.36F, 0.1F, -3.1F + Math.abs(i) * 0.28F), 0.15F, v(0, 1, 0), 0.04F));
        }
        return feathers;
    }

    private static void ice(Mesh mesh, PoseStack pose, MultiBufferSource buffers) {
        Shapes.glass(mesh, pose, buffers, ICE, BRIGHT, WHITE);
    }

    /** Un cristal pose en "at", pointe vers "way". */
    private static void shard(PoseStack pose, MultiBufferSource buffers, Vector3f at, Vector3f way, float length, float width) {
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        pose.mulPose(new org.joml.Quaternionf().rotationTo(0, 1, 0, way.x, way.y, way.z));
        pose.scale(width, length, width);
        ice(SHARD, pose, buffers);
        pose.popPose();
    }

    @Override
    public void render(HieEntity ice, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ice.tickCount + partialTick;
        pose.pushPose();
        switch (ice.kind()) {
            case SPEAR -> {
                orient(ice, pose);
                pose.mulPose(Axis.ZP.rotationDegrees(age * 30));
                shard(pose, buffers, v(0, 0, -0.6F), v(0, 0, 1), 2.1F, 0.9F);
                shard(pose, buffers, v(0, 0, -0.55F), v(0, 0, -1), 0.45F, 0.8F);
                for (int i = 0; i < 4; i++) {
                    float a = i * Mth.HALF_PI;
                    shard(pose, buffers, v(0, 0, -0.35F), v(Mth.cos(a) * 0.5F, Mth.sin(a) * 0.5F, -1), 0.55F, 0.45F);
                }
                sparkle(pose, buffers, age, 0.2F, 1.8F);
            }
            case PHEASANT -> {
                orient(ice, pose);
                float grow = Mth.clamp(age / 5, 0.3F, 1) * 1.25F;
                pose.scale(grow, grow, grow);
                pheasant(pose, buffers, age);
                sparkle(pose, buffers, age, 0.7F, 4);
            }
            case FROZEN -> frozen(ice, age, pose, buffers);
            case AGE -> iceAge(age, pose, buffers);
        }
        pose.popPose();
        super.render(ice, yaw, partialTick, pose, buffers, light);
    }

    private static void orient(HieEntity ice, PoseStack pose) {
        pose.mulPose(Axis.YP.rotationDegrees(-ice.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(ice.getXRot()));
    }

    private static void sparkle(PoseStack pose, MultiBufferSource buffers, float age, float spread, float length) {
        var glow = Shapes.glow(buffers);
        for (int i = 0; i < 8; i++) {
            float a = i * 2.39996F + age * 0.2F, r = spread * (0.6F + hash(i));
            float z = -0.5F - ((age * 0.3F + hash(i + 9)) % 1) * length;
            Shapes.stroke(glow, pose.last(), v(Mth.cos(a) * r, Mth.sin(a) * r, z), v(Mth.cos(a) * r, Mth.sin(a) * r, z - 0.5F),
                    0.06F, 0xD0E8FBFF);
        }
    }

    private static void pheasant(PoseStack pose, MultiBufferSource buffers, float age) {
        ice(BODY, pose, buffers);
        ice(NECK, pose, buffers);
        ice(HEAD, pose, buffers);
        ice(BEAK, pose, buffers);
        ice(CREST, pose, buffers);
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.15F, 0.66F, 1.42F);
            Shapes.shine(EYE, pose, buffers, 0xFF2060D0);
            pose.popPose();
        }
        for (Mesh feather : TAIL) ice(feather, pose, buffers);
        float flap = Mth.sin(age * 0.6F) * 30 + 6;
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.28F, 0.12F, 0.15F);
            pose.mulPose(Axis.ZP.rotationDegrees(side * flap));
            for (Mesh feather : side < 0 ? RIGHT_WING : LEFT_WING) ice(feather, pose, buffers);
            pose.popPose();
        }
    }

    private static void frozen(HieEntity ice, float age, PoseStack pose, MultiBufferSource buffers) {
        Entity target = ice.level().getEntity(ice.aux());
        if (target == null) return;
        float wide = target.getBbWidth(), high = target.getBbHeight(), grow = Mth.clamp(age / 4, 0.2F, 1);
        for (int i = 0; i < 9; i++) {
            float a = i * Mth.TWO_PI / 9 + 0.4F;
            shard(pose, buffers, v(Mth.cos(a) * wide * 0.75F, 0, Mth.sin(a) * wide * 0.75F),
                    v(Mth.cos(a) * 0.45F, 1, Mth.sin(a) * 0.45F), high * (0.3F + 0.45F * hash(i)) * grow, 0.5F + wide * 0.6F);
        }
        pose.pushPose();
        pose.translate(0, high * 0.52F, 0);
        pose.scale(wide * 0.98F * grow, high * 0.64F * grow, wide * 0.98F * grow);
        Shapes.glass(BLOCK, pose, buffers, ICE, BRIGHT, 0xD0FFFFFF);
        pose.popPose();
    }

    private static void iceAge(float age, PoseStack pose, MultiBufferSource buffers) {
        float reach = (float) HieEntity.AGE_RADIUS * Mth.clamp(age / HieEntity.AGE_SPREAD, 0, 1);
        float left = Mth.clamp((HieEntity.AGE_TIME - age) / 14, 0, 1);
        var glow = Shapes.glow(buffers);
        Shapes.disc(glow, pose.last(), reach, 0.03F, fade(0xB0F0FCFF, left), fade(0x60A8E0FF, left));
        Shapes.ring(glow, pose.last(), reach, 0.35F, 0.7F, 0.05F, fade(0xD0E8FBFF, left));
        int spikes = 130;
        for (int i = 0; i < spikes; i++) {
            float r = (float) HieEntity.AGE_RADIUS * Mth.sqrt((i + 0.5F) / spikes), a = i * 2.39996F;
            // rien sous ses pieds
            if (r < 1.4F || r > reach) continue;
            float grown = Mth.clamp((age - r / (float) HieEntity.AGE_RADIUS * HieEntity.AGE_SPREAD) / 3, 0, 1);
            float high = (0.4F + 1.5F * hash(i) * hash(i)) * (0.55F + r / (float) HieEntity.AGE_RADIUS) * grown * left;
            if (high < 0.05F) continue;
            float lean = 0.25F + 0.4F * hash(i + 5);
            shard(pose, buffers, v(Mth.cos(a) * r, 0, Mth.sin(a) * r), v(Mth.cos(a) * lean, 1, Mth.sin(a) * lean),
                    high, 0.7F + high * 0.6F);
        }
    }

    @Override
    public ResourceLocation getTextureLocation(HieEntity ice) { return ICE; }
}
