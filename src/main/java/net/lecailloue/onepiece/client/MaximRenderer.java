package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MaximEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** L'arche d'or volante, 100 blocs de long. Le pont est a la hauteur 0, la proue vers l'avant. Modele maxim_ark : voir tools/voxel/arche.py. */
public class MaximRenderer extends EntityRenderer<MaximEntity> {
    public MaximRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(MaximEntity ark, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ark.tickCount + partialTick;
        float energy = ark.energy() / (float) MaximEntity.FULL;
        float fired = ark.firing() > 0 ? age - ark.firing() : -1;
        float appear = Mth.clamp(age / 20, 0.05F, 1);
        if (fired > MaximEntity.BEAM) appear *= Mth.clamp(1 - (fired - MaximEntity.BEAM) / MaximEntity.LEAVE, 0.02F, 1);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-ark.getYRot()));
        pose.scale(appear, appear, appear);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180));
        // l'or luit un peu, meme la nuit
        int gold = LightTexture.pack(Math.max(9, LightTexture.block(light)), LightTexture.sky(light));
        new ZoanShot("maxim_ark").play("vogue", age, 1).draw(pose, 4, buffers, gold);
        pose.popPose();
        core(pose, buffers, age, energy, ark.getId());
        if (fired >= 0) beams(pose, buffers, age, fired, ark.getId());
        pose.popPose();
        super.render(ark, yaw, partialTick, pose, buffers, light);
    }

    /** Le coeur d'energie : un petit Raigo, qui grossit et crepite a mesure qu'on le charge. */
    private static void core(PoseStack pose, MultiBufferSource buffers, float age, float energy, int id) {
        int seed = id * 31 + (int) (age / 2) * 101;
        float size = 1.8F + 2.2F * energy + 0.15F * Mth.sin(age * 0.3F);
        pose.pushPose();
        pose.translate(0, MaximEntity.CORE_HEIGHT, 4);
        new ZoanShot("volt_raigo").play("tombe", age, 1).draw(pose, size * 0.8F, buffers, LightTexture.FULL_BRIGHT);
        orb(pose, buffers, 0, 0, 0, size * 1.4F, 0x20B8E4FF);
        int arcs = 2 + (int) (energy * 12);
        for (int i = 0; i < arcs; i++) VoltBits.bolt(pose, buffers, v(0, 0, 0), around(i, arcs).rotateY(age * 0.09F).mul(size + 2 + 5 * energy), 0.14F + 0.18F * energy, seed + i * 97, 1.1F, 0.6F + 0.4F * energy);
        pose.popPose();
    }

    /** La decharge : des colonnes de foudre sous toute la coque et sur le pont. */
    private static void beams(PoseStack pose, MultiBufferSource buffers, float age, float fired, int id) {
        if (fired > MaximEntity.BEAM) return;
        float power = Mth.clamp(fired / 4, 0, 1) * Mth.clamp((MaximEntity.BEAM - fired) / 12, 0, 1);
        int seed = id * 31 + (int) (age / 2) * 101;
        for (int i = 0; i < 9; i++) {
            float z = -40 + i * 10;
            for (int side = -1; side <= 1; side++) {
                float x = side * (float) MaximEntity.halfWidth(z) * 0.65F;
                pose.pushPose();
                pose.translate(x, -62, z);
                float wide = (1.6F + 0.5F * Mth.sin(age * 1.7F + i + side)) * power;
                pose.scale(wide, 58, wide);
                Shapes.bright(COLUMN, pose, buffers, fade(0x702070FF, power));
                pose.scale(0.45F, 1, 0.45F);
                Shapes.bright(COLUMN, pose, buffers, fade(0xE0E0F8FF, power));
                pose.popPose();
                if ((i + side + (seed & 3)) % 3 == 0) {
                    VoltBits.bolt(pose, buffers, v(x, -3, z), v(x + (hash(seed + i) - 0.5F) * 10, -40, z + (hash(seed + i + side) - 0.5F) * 10), 0.55F, seed + i * 13 + side, 2.5F, power);
                    VoltBits.bolt(pose, buffers, v(0, MaximEntity.CORE_HEIGHT, 4), v(x, 0.3F, z), 0.4F, seed + i * 29 + side, 1.8F, power);
                }
            }
        }
        orb(pose, buffers, 0, MaximEntity.CORE_HEIGHT, 4, 7 + 14 * Mth.clamp(fired / 20, 0, 1), fade(0x60D0F4FF, power));
    }

    @Override
    public ResourceLocation getTextureLocation(MaximEntity ark) { return Shapes.PLAIN; }
}
