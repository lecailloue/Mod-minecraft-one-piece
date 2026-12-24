package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.GearForm;
import net.lecailloue.onepiece.ShowEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Les attaques de la troisieme forme du caoutchouc : modeles gum_* (voir tools/voxel/ressorts.py). */
final class GearShow {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] BLOW = ZoanShot.join(ZoanShot.parts("miette", 12, "flash", "cercle", "cercle_b", "dome", "jets"), ZoanShot.parts("bouffee", 7)), RING = ZoanShot.parts("souffle", 8, "bond", "bond_b"),
            FOOT = ZoanShot.parts("vent", 5, "pied", "halo");

    static void draw(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (show.kind()) {
            case FIST -> {
                aim(show, partialTick, pose);
                new ZoanShot("gum_fist").play("file", age, 1).draw(pose, show.value() * ShowRenderer.in(age, 2) * left, buffers, light);
            }
            case CANNON -> {
                if (show.aux() == 0) {
                    charge(show, age, left, partialTick, pose, buffers, light);
                    return;
                }
                aim(show, partialTick, pose);
                new ZoanShot("gum_cannon").play("lance", age, 1).draw(pose, show.value() * ShowRenderer.in(age, 2) * left, buffers, light);
            }
            case BLOW -> {
                ZoanShot.face(pose, show.getYRot(), show.getXRot());
                new ZoanShot("gum_burst").play("eclate", age, 1).draw(pose, show.value(), buffers, BRIGHT, BLOW);
            }
            case RING -> new ZoanShot("gum_burst").play("saute", age, 1).draw(pose, show.value(), buffers, BRIGHT, RING);
            // ces deux modeles ont sept blocs et demi de rayon
            case LAND -> new ZoanShot("gum_quake").play("ecrase", age, 1).draw(pose, show.value() / 7.5F, buffers, light);
            case BOOM -> new ZoanShot("gum_blast").play("eclate", age, 1).draw(pose, show.value() / 7.5F, buffers, light);
            case KICK -> kick(show, age, left, partialTick, pose, buffers, light);
            default -> {
                LivingEntity target = ShowRenderer.onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, target.getBbHeight() + 0.25F, 0);
                new ZoanShot("gum_burst").play("etourdi", age, 1).draw(pose, 0.8F * Math.max(0.8F, target.getBbWidth() * 1.3F) * ShowRenderer.in(age, 4) * left, buffers, light, "ronde");
            }
        }
    }

    /** Un projectile regarde la ou il va, sans a-coups quand il tourne. */
    private static void aim(ShowEntity show, float partialTick, PoseStack pose) {
        ZoanShot.face(pose, Mth.rotLerp(partialTick, show.yRotO, show.getYRot()), Mth.rotLerp(partialTick, show.xRotO, show.getXRot()));
    }

    /** Le poing se charge contre l'epaule droite et suit le regard ; par ses propres yeux, il est plus bas et sur le cote. */
    private static void charge(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean eyes = ZoanShot.carry(show, partialTick, pose);
        LivingEntity owner = ShowRenderer.owner(show);
        if (owner == null) return;
        float yaw = owner.getViewYRot(partialTick), pitch = owner.getViewXRot(partialTick), tall = owner.getScale();
        Vec3 look = Vec3.directionFromRotation(pitch, yaw), right = Vec3.directionFromRotation(0, yaw + 90);
        Vec3 at = new Vec3(0, owner.getEyeHeight() - (eyes ? 0.62 : 0.34) * tall, 0).add(right.scale((eyes ? 0.62 : 0.56) * tall)).add(look.scale((eyes ? 1.35 : 0.75) * tall));
        pose.translate(at.x, at.y, at.z);
        ZoanShot.face(pose, yaw, pitch);
        new ZoanShot("gum_cannon").play("charge", Math.min(age, GearForm.CHARGE - 0.1F), 1).draw(pose, (eyes ? 0.38F : 0.5F) * tall * ShowRenderer.in(age, 4) * left, buffers, light);
    }

    /** La jambe : des maillons a ressort de la hanche jusqu'au bout, une botte, et l'arc de vent qu'elle laisse derriere elle. */
    private static void kick(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanShot.carry(show, partialTick, pose);
        LivingEntity owner = ShowRenderer.owner(show);
        float tall = owner == null ? 1 : owner.getScale(), reach = show.value() * Mth.clamp((age + 1) / (GearForm.REACH + 1), 0.08F, 1) * left, turned = GearForm.swept(age);
        pose.translate(0, 0.8F * tall, 0);
        ZoanShot.face(pose, show.getYRot() + turned, 0);
        ZoanShot leg = new ZoanShot("gum_leg").play("tourne", age, 1);
        // un maillon par bloc : tout le solide, puis tout le transparent
        int links = Math.max(1, Mth.ceil(reach - 2.4F));
        float step = Math.max(0.05F, (reach - 1.9F) / links);
        for (int i = 0; i < links; i++) {
            pose.pushPose();
            pose.translate(0, 0, -0.3F - i * step);
            pose.scale(1 + 0.02F * i, 1 + 0.02F * i, step);
            leg.draw(pose, 1, buffers, light, "maillon");
            pose.popPose();
        }
        pose.pushPose();
        pose.translate(0, 0, -reach + 2.4F);
        leg.draw(pose, 1.25F * Math.min(1, reach / 6), buffers, light, FOOT);
        pose.popPose();
        // l'arc ne s'ouvre que derriere ce qui est deja balaye
        float open = Mth.clamp(turned / 90, 0, 1) * left;
        if (open > 0.03F) {
            pose.scale(1, 0.3F + 0.7F * open, 1);
            leg.draw(pose, reach / 4.75F, buffers, BRIGHT, "arc");
        }
    }

    private GearShow() {}
}
