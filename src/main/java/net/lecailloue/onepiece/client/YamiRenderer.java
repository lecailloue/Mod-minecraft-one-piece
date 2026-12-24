package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.YamiEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Les tenebres de Barbe Noire : tourbillon, trou noir et ses griffes, cometes, eruption, poing. Modeles dark_* : voir tools/voxel/tenebres.py. */
public class YamiRenderer extends EntityRenderer<YamiEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] PALM = join(ZoanShot.parts("anneau", 3, "disque", "disque_b", "noyau"), ZoanShot.parts("eclat", 12));
    private static final String[] PIT = join(ZoanShot.parts("volute", 10, "sol", "sol_b", "oeil"), ZoanShot.parts("pierre", 12));

    public YamiRenderer(EntityRendererProvider.Context context) { super(context); }

    private static String[] join(String[] a, String[] b) {
        String[] all = java.util.Arrays.copyOf(a, a.length + b.length);
        System.arraycopy(b, 0, all, a.length, b.length);
        return all;
    }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 2.7F) * 43758.547F); }

    @Override
    public void render(YamiEntity yami, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = yami.tickCount + partialTick;
        Entity owner = yami.level().getEntity(yami.ownerId());
        float facing = owner instanceof LivingEntity living ? living.getViewYRot(partialTick) : yami.getYRot();
        pose.pushPose();
        switch (yami.kind()) {
            case VORTEX -> {
                vortex(yami, owner, facing, age, partialTick, ZoanShot.carry(yami, partialTick, pose), pose, buffers);
            }
            case HOLE -> hole(yami, age, pose, buffers);
            case SHIELD -> {
                ZoanShot.carry(yami, partialTick, pose);
                float size = Mth.clamp(age / 6, 0.1F, 1) * Mth.clamp((101 - age) / 8, 0.1F, 1);
                new ZoanShot("dark_comets").play("gravite", age, 1).draw(pose, size, buffers, BRIGHT);
            }
            case BURST -> {
                ZoanShot burst = new ZoanShot("dark_burst").play("recrache", age, 1);
                burst.draw(pose, 1.7F, buffers, BRIGHT, "noyau", "jets", "onde");
                // plus il a avale, plus il recrache de gravats
                for (int i = 0; i < yami.aux(); i++) {
                    float a = i * 2.39996F, far = age * (0.45F + (i % 5) * 0.08F), rise = (i % 4) * 0.45F + age * 0.09F * (i % 3) - age * age * 0.007F;
                    pose.pushPose();
                    pose.translate(Mth.cos(a) * far, rise, Mth.sin(a) * far);
                    pose.mulPose(Axis.XP.rotationDegrees(age * 30 + i * 40));
                    pose.mulPose(Axis.ZP.rotationDegrees(age * 17 * (i % 2 == 0 ? 1 : -1)));
                    burst.draw(pose, (0.9F + 0.35F * (i % 3)) * Mth.clamp((17 - age) / 4, 0, 1), buffers, BRIGHT, "gravat_" + (i % 4 + 1));
                    pose.popPose();
                }
            }
            case FIST -> {
                boolean eyes = ZoanShot.carry(yami, partialTick, pose);
                ZoanShot.face(pose, facing, 0);
                // le poing part de l'epaule et s'ecrase deux blocs devant
                float reach = Mth.clamp(age / 5, 0, 1);
                if (eyes) pose.translate(0.4F, 1.15F, -1.1F - 1.0F * reach * reach);
                else pose.translate(0.15F, 1.25F, -0.9F - 1.25F * reach * reach);
                new ZoanShot("dark_fist").play("frappe", age, 1).draw(pose, (eyes ? 0.5F : 1.1F) * Mth.clamp(age / 3, 0.3F, 1) * Mth.clamp((11 - age) / 3, 0.1F, 1), buffers, BRIGHT);
            }
        }
        pose.popPose();
        super.render(yami, yaw, partialTick, pose, buffers, light);
    }

    /** Un trou noir au bout de la main, et le flux de tenebres qui en tire la cible. */
    private static void vortex(YamiEntity yami, Entity owner, float facing, float age, float partialTick, boolean eyes, PoseStack pose, MultiBufferSource buffers) {
        ZoanShot shot = new ZoanShot("dark_vortex").play("aspire", age, 1);
        Vec3 front = Vec3.directionFromRotation(0, facing), side = Vec3.directionFromRotation(0, facing + 90);
        // vu par ses propres yeux, il est plus petit et plus bas : la cible reste visible
        Vec3 palm = front.scale(eyes ? 1.3 : 1.05).add(side.scale(eyes ? 0.55 : 0.3)).add(0, eyes ? 0.95 : 1.15, 0);
        pose.pushPose();
        pose.translate(palm.x, palm.y, palm.z);
        ZoanShot.face(pose, facing, 0);
        shot.draw(pose, (eyes ? 0.45F : 0.85F) * Mth.clamp(age / 3, 0.2F, 1), buffers, BRIGHT, PALM);
        pose.popPose();
        Entity target = yami.level().getEntity(yami.aux());
        if (target == null || owner == null) return;
        Vec3 end = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0).subtract(owner.getPosition(partialTick)), way = end.subtract(palm);
        int links = Mth.clamp((int) Math.ceil(way.length()), 1, 24);
        Vec3 last = palm;
        for (int n = 0; n < 2 * links; n++) {
            int i = n % links + 1;
            if (i == 1) last = palm;
            shot.pass(1 + n / links);
            double t = i / (double) links, sway = 0.3 * Math.sin(Math.PI * t);
            Vec3 next = palm.add(way.scale(t)).add(side.scale(Math.sin(t * 7 - age * 0.5) * sway)).add(0, Math.cos(t * 6 - age * 0.4) * sway, 0);
            shot.span(pose, last, next, (float) (eyes ? 0.4 + 1.3 * t : 1.0 + 0.7 * t), buffers, BRIGHT, "flux");
            last = next;
        }
        for (int i = 0; i < 5; i++) {
            double t = Mth.positiveModulo(1 - age * 0.07F - i * 0.2F, 1F);
            Vec3 at = palm.add(way.scale(t));
            pose.pushPose();
            pose.translate(at.x, at.y, at.z);
            shot.pass(0).draw(pose, (float) (0.45 + 0.75 * t), buffers, BRIGHT, "bouffee");
            pose.popPose();
        }
    }

    /** Les tenebres s'etalent au sol ; des bras griffus en sortent et tout ce qui traine y tombe en tournant. */
    private static void hole(YamiEntity yami, float age, PoseStack pose, MultiBufferSource buffers) {
        float radius = (float) Math.min(YamiEntity.HOLE_RADIUS, 1.5 + age * 0.35) * Mth.clamp((101 - age) / 8, 0, 1);
        if (radius < 0.1F) return;
        ZoanShot shot = new ZoanShot("dark_hole").play("engloutit", age, 1);
        pose.pushPose();
        // le modele a quatre blocs de rayon
        pose.scale(radius / 4, Math.min(1.4F, radius / 4), radius / 4);
        shot.draw(pose, 1, buffers, BRIGHT, PIT);
        pose.popPose();
        for (int i = 0; i < 12; i++) {
            float a = i * 2.39996F + age * 0.02F, far = radius * (0.32F + 0.5F * chance(i)), up = Mth.clamp((age - 6 - 3 * i) / 8, 0, 1) * Mth.clamp((100 - age) / 10, 0, 1);
            if (up < 0.05F) continue;
            pose.pushPose();
            pose.translate(Mth.sin(a) * far, 0, Mth.cos(a) * far);
            // les mains se tournent vers le centre
            pose.mulPose(Axis.YP.rotation(a));
            float size = 1.0F + 0.5F * chance(i + 20);
            pose.scale(size, size * up, size);
            shot.draw(pose, 1, buffers, BRIGHT, "bras_" + (i % 7 + 1));
            pose.popPose();
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(YamiEntity yami) { return TextureAtlas.LOCATION_BLOCKS; }
}
