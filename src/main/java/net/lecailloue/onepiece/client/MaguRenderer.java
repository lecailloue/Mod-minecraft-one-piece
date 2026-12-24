package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.MaguEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;

/** Le magma d'Akainu : poing geant, coup a bout portant, molosse, pluie de poings et flaques de lave. Modeles magma_* : voir tools/voxel/magmas.py. */
public class MaguRenderer extends EntityRenderer<MaguEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] BURST = ZoanShot.parts("roche", 14, "bulle", "eclair", "jets", "fumees"), POOL = pool();

    public MaguRenderer(EntityRendererProvider.Context context) { super(context); }

    private static String[] pool() {
        String[] names = new String[13];
        names[0] = "flaque";
        for (int i = 1; i <= 6; i++) {
            names[i] = "cloque_" + i;
            names[6 + i] = "fumerolle_" + i;
        }
        return names;
    }

    @Override
    public void render(MaguEntity magma, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = magma.tickCount + partialTick;
        // la croute reste rougie par la lave
        int lit = LightTexture.pack(Math.max(11, LightTexture.block(light)), LightTexture.sky(light));
        pose.pushPose();
        if (magma.bursting()) {
            float since = age - magma.value();
            float radius = switch (magma.kind()) {
                case FIST -> 4.5F;
                case METEOR -> 3;
                default -> 2.8F;
            };
            // l'eruption est faite avec deux blocs de rayon
            if (since < MaguEntity.BURST) new ZoanShot("magma_blast").play("creve", since, 1).draw(pose, radius / 2, buffers, lit, BURST);
            if (magma.kind() == MaguEntity.Kind.METEOR) {
                float size = 1.15F * Mth.clamp(since / 5, 0, 1) * Mth.clamp((MaguEntity.POOL_TIME - since) / 12, 0, 1);
                if (size > 0.05F) new ZoanShot("magma_blast").play("bout", since + 7 * magma.getId(), 1).draw(pose, size, buffers, lit, POOL);
            }
        } else {
            switch (magma.kind()) {
                case FIST -> {
                    ZoanShot.face(pose, magma.getYRot(), magma.getXRot());
                    new ZoanShot("magma_fist").play("file", age, 1).sky().draw(pose, 2.2F * Mth.clamp(age / 5, 0.3F, 1), buffers, lit);
                }
                case MEIGO -> {
                    boolean eyes = ZoanShot.carry(magma, partialTick, pose);
                    Entity owner = magma.level().getEntity(magma.ownerId());
                    boolean alive = owner instanceof LivingEntity;
                    pose.translate(0, alive ? ((LivingEntity) owner).getEyeHeight() - 0.35F : 1.3F, 0);
                    ZoanShot.face(pose, alive ? owner.getViewYRot(partialTick) : magma.getYRot(), alive ? owner.getViewXRot(partialTick) : magma.getXRot());
                    // le poing part en avant d'un coup sec
                    if (eyes) pose.translate(0.45F, -0.45F, -1.6F - 1.6F * Mth.clamp(age / 4, 0, 1));
                    else pose.translate(0.1F, 0, -0.9F - 1.35F * Mth.clamp(age / 4, 0, 1));
                    new ZoanShot("magma_fist").play("file", age, 1).sky().draw(pose, (eyes ? 0.65F : 1.35F) * Mth.clamp((12 - age) / 3, 0.1F, 1), buffers, lit);
                    if (age > 4) {
                        pose.translate(0, 0, -0.9F);
                        new ZoanShot("magma_blast").play("creve", (age - 4) * 1.4F, 1).draw(pose, eyes ? 0.42F : 0.8F, buffers, lit, BURST);
                    }
                }
                case HOUND -> {
                    ZoanShot.face(pose, magma.getYRot(), magma.getXRot());
                    new ZoanShot("magma_hound").play("court", age, 1).sky().draw(pose, 1.6F * Mth.clamp(age / 5, 0.3F, 1), buffers, lit);
                }
                case METEOR -> {
                    // pas encore parti
                    if (age >= magma.aux()) {
                        ZoanShot.face(pose, magma.getYRot(), magma.getXRot());
                        new ZoanShot("magma_fist").play("file", age, 1).sky().draw(pose, 1.35F, buffers, lit);
                    }
                }
            }
        }
        pose.popPose();
        super.render(magma, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(MaguEntity magma) { return TextureAtlas.LOCATION_BLOCKS; }
}
