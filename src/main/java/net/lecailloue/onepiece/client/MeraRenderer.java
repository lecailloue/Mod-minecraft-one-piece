package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MeraEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** Le feu d'Ace : balles, poing de feu, lucioles, colonne et soleil. Modeles fire_* : voir tools/voxel/flammes.py. */
public class MeraRenderer extends EntityRenderer<MeraEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    /** La colonne vue de l'interieur : ni coeur ni anneaux de feu, ils boucheraient tout. */
    private static final String[] AROUND = pillarParts();

    public MeraRenderer(EntityRendererProvider.Context context) { super(context); }

    private static String[] pillarParts() {
        java.util.List<String> names = new java.util.ArrayList<>(java.util.List.of("sol"));
        for (int i = 1; i <= 18; i++) {
            if (i <= 16) names.add("flamme_" + i);
            names.add("braise_" + i);
        }
        return names.toArray(new String[0]);
    }

    private static float hash(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 5.1F) * 43758.547F); }

    @Override
    public void render(MeraEntity fire, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = fire.tickCount + partialTick;
        pose.pushPose();
        if (fire.bursting()) {
            float radius = switch (fire.kind()) {
                case SUN -> 7;
                case FIREFLIES -> 4.5F;
                default -> 3;
            };
            // le souffle est fait avec deux blocs de rayon
            new ZoanShot("fire_blast").play("explose", age - fire.value(), 1).draw(pose, radius / 2, buffers, BRIGHT);
        } else {
            switch (fire.kind()) {
                case BULLET -> {
                    // pas encore tiree
                    if (age >= fire.aux()) {
                        ZoanShot.face(pose, fire.getYRot(), fire.getXRot());
                        new ZoanShot("fire_bullet").play("file", age, 1).draw(pose, 0.8F, buffers, BRIGHT);
                    }
                }
                case FIST -> {
                    ZoanShot.face(pose, fire.getYRot(), fire.getXRot());
                    new ZoanShot("fire_fist").play("file", age, 1).draw(pose, 1.9F * Mth.clamp(age / 4, 0.3F, 1), buffers, BRIGHT);
                }
                case FIREFLIES -> fireflies(fire, age, pose, buffers);
                case PILLAR -> {
                    boolean eyes = ZoanShot.carry(fire, partialTick, pose);
                    float rise = Mth.clamp(age / 7, 0.05F, 1), left = Mth.clamp((MeraEntity.PILLAR_TIME - age) / 8, 0.05F, 1);
                    pose.scale(0.4F + 0.6F * left, rise * (0.3F + 0.7F * left), 0.4F + 0.6F * left);
                    ZoanShot shot = new ZoanShot("fire_pillar").play("monte", age, 1);
                    if (eyes) {
                        // des flammes basses : on voit par-dessus
                        pose.scale(1, 0.42F, 1);
                        shot.draw(pose, 1, buffers, BRIGHT, AROUND);
                    }
                    else shot.draw(pose, 1, buffers, BRIGHT);
                }
                case SUN -> sun(fire, age, pose, buffers);
            }
        }
        pose.popPose();
        super.render(fire, yaw, partialTick, pose, buffers, light);
    }

    /** Elles sortent de ses mains et vont se placer autour de la cible. */
    private static void fireflies(MeraEntity fire, float age, PoseStack pose, MultiBufferSource buffers) {
        Entity owner = fire.level().getEntity(fire.ownerId());
        Vec3 from = owner == null ? Vec3.ZERO : owner.position().add(0, 1.3, 0).subtract(fire.position());
        ZoanShot[] swarm = new ZoanShot[4];
        for (int i = 0; i < 4; i++) swarm[i] = new ZoanShot("fire_fly").play("vole", age + i, 1);
        for (int n = 0; n < 44; n++) {
            int i = n % 22;
            float y0 = 1 - 2 * (i + 0.5F) / 22, a = i * 2.39996F, q = Mth.sqrt(1 - y0 * y0), far = 0.9F + 2.2F * hash(i);
            float t = Mth.clamp(age / 16 - 0.3F * hash(i + 40), 0, 1);
            t = t * t * (3 - 2 * t);
            float x = Mth.lerp(t, (float) from.x, Mth.cos(a) * q * far) + 0.22F * Mth.sin(age * 0.3F + i);
            float y = Mth.lerp(t, (float) from.y, y0 * far) + 0.22F * Mth.sin(age * 0.23F + i * 2);
            float z = Mth.lerp(t, (float) from.z, Mth.sin(a) * q * far) + 0.22F * Mth.cos(age * 0.27F + i);
            // elles gonflent juste avant d'eclater
            float swell = 1 + 1.4F * Mth.clamp((age - MeraEntity.FIREFLY_FUSE + 8) / 8, 0, 1);
            pose.pushPose();
            pose.translate(x, y, z);
            pose.mulPose(Axis.YP.rotationDegrees(age * 5 + i * 60));
            swarm[i % 4].pass(1 + n / 22).draw(pose, 0.95F * swell, buffers, BRIGHT, "luciole");
            pose.popPose();
        }
    }

    /** Le soleil grossit au-dessus de sa tete ; une fois lance, d'autres plus petits le suivent en queue de comete. */
    private static void sun(MeraEntity fire, float age, PoseStack pose, MultiBufferSource buffers) {
        float size = (0.3F + 1.9F * Mth.clamp(age / MeraEntity.SUN_CHARGE, 0, 1)) / 0.95F;
        ZoanShot shot = new ZoanShot("fire_sun").play("brule", age, 1);
        shot.draw(pose, size, buffers, BRIGHT);
        if (fire.aux() != 1) return;
        ZoanShot.face(pose, fire.getYRot(), fire.getXRot());
        float since = Mth.clamp((age - MeraEntity.SUN_CHARGE) / 6, 0, 1);
        for (int i = 1; i <= 3; i++) {
            pose.pushPose();
            pose.translate(0.25F * Mth.sin(age * 0.6F + 2 * i), 0.25F * Mth.cos(age * 0.5F + i), size * (0.55F + 0.75F * i) * since);
            shot.draw(pose, size * (0.92F - 0.24F * i), buffers, BRIGHT, "soleil", "couronne");
            pose.popPose();
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(MeraEntity fire) { return TextureAtlas.LOCATION_BLOCKS; }
}
