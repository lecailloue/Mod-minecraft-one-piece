package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.PikaEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** La lumiere de Kizaru : laser, joyaux, miroir et impact du coup de pied. Modeles light_* : voir tools/voxel/lumieres.py. */
public class PikaRenderer extends EntityRenderer<PikaEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] IMPACT = ZoanShot.parts("prisme", 16, "impact", "cercle"), MIRROR = ZoanShot.parts("eclat", 14, "miroir", "cadre", "halo", "cercle"), SHARDS = ZoanShot.parts("eclat", 14);

    public PikaRenderer(EntityRendererProvider.Context context) { super(context); }

    private static boolean near(Vec3 at) { return net.minecraft.client.Minecraft.getInstance().player.position().add(0, 1, 0).distanceTo(at) < 2.5; }

    @Override
    public void render(PikaEntity light_, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = light_.tickCount + partialTick;
        pose.pushPose();
        ZoanShot.face(pose, light_.getYRot(), light_.getXRot());
        switch (light_.kind()) {
            case BEAM -> {
                float left = Mth.clamp((PikaEntity.BEAM_TIME + 1 - age) / 6, 0, 1), length = light_.value(), thick = (0.25F + 0.75F * left) * 1.35F;
                ZoanShot beam = new ZoanShot("light_beam").play("brille", age, 1);
                int count = Mth.clamp(Math.round(length), 1, 48);
                for (int n = 0; n < 2 * count && left > 0.02F; n++) {
                    beam.pass(1 + n / count);
                    pose.pushPose();
                    pose.translate(0, 0, -length * (n % count) / count);
                    pose.scale(thick, thick, length / count);
                    beam.draw(pose, 1, buffers, BRIGHT, "troncon");
                    pose.popPose();
                }
                if (left > 0.02F) beam.pass(0).draw(pose, (ZoanShot.eyes(light_) ? 0.28F : 0.8F) * left, buffers, BRIGHT, "depart", "bague", "bague_b");
                // il est arrive au bout du rayon : l'eclat ne lui bouche pas la vue
                if (ZoanShot.eyes(light_) && near(light_.position().add(Vec3.directionFromRotation(light_.getXRot(), light_.getYRot()).scale(length)))) break;
                pose.translate(0, 0, -length);
                new ZoanShot("light_beam").play("frappe", age, 1).draw(pose, 0.95F, buffers, BRIGHT, IMPACT);
            }
            case BULLET -> {
                ZoanShot jewel = new ZoanShot("light_jewel").play("luit", age + light_.getId() * 3, 1);
                // une petite etoile scintille, puis le joyau part
                if (age < light_.aux()) jewel.draw(pose, 0.75F * Mth.clamp(age / 4, 0.2F, 1), buffers, BRIGHT, "etoile");
                else jewel.draw(pose, 0.7F, buffers, BRIGHT, "joyau", "trainee");
            }
            case MIRROR -> {
                ZoanShot mirror = new ZoanShot("light_mirror").play("reflete", age, 1);
                // le miroir d'arrivee est pose sur lui : ses propres yeux n'en voient que les eclats
                boolean inside = ZoanShot.eyes(light_) && near(light_.position());
                if (light_.aux() == 0) mirror.draw(pose, inside ? 1.3F : 1.05F, buffers, BRIGHT, inside ? SHARDS : MIRROR);
                else {
                    // le coup de pied : un croissant de lumiere, puis l'eclat
                    pose.translate(0, 0, 0.4F);
                    mirror.draw(pose, inside ? 0.45F : 0.9F, buffers, BRIGHT, "croissant");
                    new ZoanShot("light_beam").play("frappe", age, 1).draw(pose, inside ? 0.4F : 1.05F, buffers, BRIGHT, IMPACT);
                }
            }
        }
        pose.popPose();
        super.render(light_, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(PikaEntity light_) { return TextureAtlas.LOCATION_BLOCKS; }
}
