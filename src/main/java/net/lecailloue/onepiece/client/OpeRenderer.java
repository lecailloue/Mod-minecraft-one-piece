package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OpeEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** La Room de Law et ses operations. Modeles ope_* : voir tools/voxel/chirurgie.py. */
public class OpeRenderer extends EntityRenderer<OpeEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;

    public OpeRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(OpeEntity ope, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ope.tickCount + partialTick;
        pose.pushPose();
        switch (ope.kind()) {
            case ROOM -> {
                // la salle est faite avec trois blocs et demi de rayon
                ZoanShot room = new ZoanShot("ope_room");
                float left = Mth.clamp((OpeEntity.ROOM_TIME - age) / 12, 0.02F, 1);
                (age < 10 ? room.play("ouvre", age, 1) : room.play("scan", age - 10, 1)).draw(pose, (float) OpeEntity.RADIUS / 3.5F * left, buffers, BRIGHT);
            }
            case TACT -> {
                // l'onde qui part de sa main et gagne toute la salle
                float left = Mth.clamp((OpeEntity.TACT_TIME - age) / 8, 0, 1), wide = Math.min((float) OpeEntity.RADIUS, 1 + age * 0.55F) / 1.25F;
                if (left > 0.02F) {
                    pose.scale(wide, left, wide);
                    new ZoanShot("ope_lift").play("leve", age, 1).draw(pose, 1, buffers, BRIGHT, "plateau");
                }
            }
            case LIFT -> {
                Entity target = ope.level().getEntity(ope.aux());
                if (target == null) break;
                Vec3 at = target.getPosition(partialTick).subtract(ope.getPosition(partialTick));
                pose.translate(at.x, at.y, at.z);
                float wide = Math.max(0.8F, target.getBbWidth() * 1.35F);
                ZoanShot lift = new ZoanShot("ope_lift");
                (age < 29 ? lift.play("leve", age, 1) : lift.play("ecrase", age - 29, 1)).draw(pose, wide * Mth.clamp(age / 4, 0.1F, 1), buffers, BRIGHT);
            }
            case SLASH -> {
                float done = Mth.clamp(age / OpeEntity.SLASH_TIME, 0, 1), far = (float) OpeEntity.RADIUS * Mth.sqrt(done);
                ZoanShot.face(pose, ope.getYRot(), 0);
                pose.mulPose(Axis.ZP.rotationDegrees(7));
                // l'arc est fait avec quatre blocs de rayon : il s'ouvre jusqu'au bord de la salle
                new ZoanShot("ope_slash").play("tranche", age, 1).draw(pose, Math.max(0.35F, far / 4), buffers, BRIGHT);
            }
            case HEART -> {
                Entity owner = ope.level().getEntity(ope.ownerId());
                ZoanShot.face(pose, owner == null ? ope.getYRot() : owner.getViewYRot(partialTick) + 180, 0);
                ZoanShot heart = new ZoanShot("ope_heart");
                float crush = age - (OpeEntity.HEART_TIME - 10);
                (crush < 0 ? heart.play("bat", age, 1) : heart.play("serre", crush, 1)).draw(pose, (ZoanShot.eyes(ope) ? 0.38F : 0.55F) * Mth.clamp(age / 5, 0.1F, 1), buffers, BRIGHT);
            }
            case KNIFE -> {
                ZoanShot.face(pose, ope.getYRot(), ope.getXRot());
                ZoanShot knife = new ZoanShot("ope_gamma").play("plante", age, 1);
                if (ZoanShot.eyes(ope)) {
                    // devant ses propres yeux, la lame est plus fine et l'eclat plus discret
                    pose.translate(0.25F, -0.15F, -0.5F);
                    knife.resize("impact", 0.4F).resize("jets", 0.5F).resize("garde", 0.6F).draw(pose, 0.75F, buffers, BRIGHT);
                } else knife.draw(pose, 1.15F, buffers, BRIGHT);
            }
            case SWAP -> {
                ZoanShot swap = new ZoanShot("ope_swap").play("echange", age, 1);
                boolean inside = ZoanShot.eyes(ope) && Minecraft.getInstance().player.position().add(0, 1, 0).distanceTo(ope.position()) < 2.5;
                if (inside) swap.draw(pose, 1.1F, buffers, BRIGHT, "anneau_1", "fleches");
                else swap.draw(pose, 1.1F, buffers, BRIGHT);
            }
        }
        pose.popPose();
        super.render(ope, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public boolean shouldRender(OpeEntity ope, net.minecraft.client.renderer.culling.Frustum frustum, double x, double y, double z) { return true; }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(OpeEntity ope) { return TextureAtlas.LOCATION_BLOCKS; }
}
