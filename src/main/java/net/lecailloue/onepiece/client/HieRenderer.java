package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.HieEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** La glace d'Aokiji : lances, grand faisan, prison et ere glaciaire. Modeles ice_* : voir tools/voxel/glaces.py. */
public class HieRenderer extends EntityRenderer<HieEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;

    public HieRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float hash(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 6.3F) * 43758.547F); }

    @Override
    public void render(HieEntity ice, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ice.tickCount + partialTick;
        // la glace prend la lumiere du lieu, sans jamais etre sombre
        int lit = LightTexture.pack(Math.max(9, LightTexture.block(light)), LightTexture.sky(light));
        pose.pushPose();
        switch (ice.kind()) {
            case SPEAR -> {
                ZoanShot.face(pose, ice.getYRot(), ice.getXRot());
                new ZoanShot("ice_lance").play("vrille", age, 1).sky().draw(pose, 0.95F, buffers, lit);
            }
            case PHEASANT -> {
                ZoanShot.face(pose, ice.getYRot(), ice.getXRot());
                new ZoanShot("ice_pheasant").play("vole", age, 1).sky().draw(pose, 1.4F * Mth.clamp(age / 5, 0.3F, 1), buffers, lit);
            }
            case FROZEN -> {
                Entity target = ice.level().getEntity(ice.aux());
                if (target == null) break;
                Vec3 at = target.getPosition(partialTick).subtract(ice.getPosition(partialTick));
                pose.translate(at.x, at.y, at.z);
                // la prison est faite pour un etre d'un bloc de large et deux de haut
                float wide = Math.max(0.5F, target.getBbWidth() * 1.35F), high = Math.max(0.35F, target.getBbHeight() / 2);
                pose.scale(wide, high, wide);
                ZoanShot shot = new ZoanShot("ice_prison");
                (age < 8 ? shot.play("prend", age, 1) : shot.play("scintille", age, 1)).draw(pose, 1, buffers, lit);
            }
            case AGE -> iceAge(age, pose, buffers, lit);
        }
        pose.popPose();
        super.render(ice, yaw, partialTick, pose, buffers, light);
    }

    /** Le givre gagne le sol derriere une onde de glace, et une foret de cristaux jaillit sur son passage. */
    private static void iceAge(float age, PoseStack pose, MultiBufferSource buffers, int light) {
        float full = (float) HieEntity.AGE_RADIUS, reach = full * Mth.clamp(age / HieEntity.AGE_SPREAD, 0, 1), left = Mth.clamp((HieEntity.AGE_TIME - age) / 14, 0, 1);
        ZoanShot shot = new ZoanShot("ice_age").play("avance", age, 1);
        if (reach > 0.2F && left > 0.02F) {
            pose.pushPose();
            pose.scale(reach / 4 * (0.6F + 0.4F * left), 1, reach / 4 * (0.6F + 0.4F * left));
            shot.draw(pose, 1, buffers, light, "sol");
            pose.popPose();
        }
        float crest = Mth.clamp((HieEntity.AGE_SPREAD + 5 - age) / 5, 0, 1);
        if (crest > 0.05F && reach > 0.8F) {
            int count = Mth.clamp(Math.round(Mth.TWO_PI * reach / 1.5F), 8, 48);
            for (int n = 0; n < 2 * count; n++) {
                // le solide de toute l'onde, puis son transparent
                int i = n % count;
                shot.pass(1 + n / count);
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(360F * i / count));
                pose.translate(0, 0, -reach);
                pose.scale(Mth.TWO_PI * reach / count, 1.5F * crest * (0.75F + 0.5F * hash(i)), 1.3F);
                shot.draw(pose, 1, buffers, light, "front");
                pose.popPose();
            }
        }
        int spikes = 96;
        for (int n = 0; n < 2 * spikes; n++) {
            int i = n % spikes;
            shot.pass(1 + n / spikes);
            float far = full * Mth.sqrt((i + 0.5F) / spikes), a = i * 2.39996F;
            // rien sous ses pieds
            if (far < 1.6F || far > reach) continue;
            float grown = Mth.clamp((age - far / full * HieEntity.AGE_SPREAD) / 3, 0, 1) * left, high = (0.45F + 1.0F * hash(i) * hash(i + 3)) * (0.6F + 0.9F * far / full);
            if (grown < 0.05F) continue;
            boolean flower = i % 17 == 5;
            pose.pushPose();
            pose.translate(Mth.cos(a) * far, 0, Mth.sin(a) * far);
            pose.mulPose(Axis.YP.rotationDegrees(360 * hash(i + 7)));
            // les pics penchent vers l'exterieur
            pose.mulPose(Axis.ZP.rotationDegrees(18 * (hash(i + 11) - 0.5F)));
            pose.scale(high * (0.4F + 0.6F * grown), high * grown, high * (0.4F + 0.6F * grown));
            shot.draw(pose, flower ? 1.2F : 1, buffers, light, flower ? "fleur" : "pic_" + (i % 6 + 1));
            pose.popPose();
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(HieEntity ice) { return TextureAtlas.LOCATION_BLOCKS; }
}
