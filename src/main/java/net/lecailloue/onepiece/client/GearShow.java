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
    private static final net.minecraft.resources.ResourceLocation RED = net.lecailloue.onepiece.OnePieceMod.id("textures/entity/zoan_gum_burst_red.png");
    private static final String[] BLOW = ZoanShot.join(ZoanShot.parts("miette", 12, "flash", "cercle", "cercle_b", "dome", "jets"), ZoanShot.parts("bouffee", 7)), RING = ZoanShot.parts("souffle", 8, "bond", "bond_b"),
            FOOT = ZoanShot.parts("vent", 5, "pied", "halo");
    private static final String[] CHARGE = ZoanShot.join(ZoanShot.parts("anneau", 4), ZoanShot.parts("vapeur", 8));
    /** Vu du milieu, par ses propres yeux : sans l'eclair ni la coque d'air, qui bouchent tout. */
    private static final String[] LAND = ZoanShot.join(ZoanShot.parts("fente", 9, "sceau"), ZoanShot.parts("mur", 3), ZoanShot.parts("gerbe", 16), ZoanShot.parts("vapeur", 14), ZoanShot.parts("eclat", 14)),
            BOOM = ZoanShot.join(ZoanShot.parts("mur", 3, "sceau"), ZoanShot.parts("langue", 24), ZoanShot.parts("lambeau", 18), ZoanShot.parts("vapeur", 14));

    static void draw(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (show.kind()) {
            case FIST -> {
                aim(show, partialTick, pose);
                ZoanShot fist = new ZoanShot("gum_fist").play("file", age, 1);
                // il part tout pres des yeux du lanceur : d'abord le poing seul, petit, puis son sillage
                if (age < 6 && ZoanShot.eyes(show)) fist.draw(pose, show.value() * Mth.clamp(0.25F + age / 7, 0.25F, 1) * left, buffers, light, "poing", "ressort");
                else fist.draw(pose, show.value() * ShowRenderer.in(age, 2) * left, buffers, light);
            }
            case CANNON -> {
                if (show.aux() == 0) {
                    charge(show, age, left, partialTick, pose, buffers, light);
                    return;
                }
                aim(show, partialTick, pose);
                ZoanShot sent = new ZoanShot("gum_cannon").play("lance", age, 1);
                // la encore, il part de tout pres des yeux : rien, puis le poing seul, puis son sillage
                boolean eyes = ZoanShot.eyes(show);
                if (eyes && age < 1.5F) return;
                if (eyes && age < 5) sent.draw(pose, show.value() * Mth.clamp(0.1F + age / 7, 0.1F, 0.8F) * left, buffers, light, "bras");
                else sent.draw(pose, show.value() * ShowRenderer.in(age, 2) * left, buffers, light);
            }
            case BLOW -> {
                // un coup donne tout contre ses propres yeux ne doit pas boucher la vue : plus petit, ou rien s'il est enorme
                net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
                float size = show.value(), near = ZoanShot.eyes(show) && mc.player != null ? (float) mc.player.getEyePosition().distanceTo(show.position()) / 2.6F : 1;
                if (near < 1 && size > 1.25F) return;
                size *= Mth.clamp(near, 0.4F, 1);
                ZoanShot.face(pose, show.getYRot(), show.getXRot());
                switch (show.aux()) {
                    case GearForm.STAR -> new ZoanShot("gum_pow").play("eclate", age, 1).draw(pose, size, buffers, BRIGHT);
                    case GearForm.JET -> new ZoanShot("gum_jet").play("eclate", age, 1).draw(pose, size, buffers, BRIGHT);
                    case GearForm.RED -> new ZoanShot("gum_shard").play("eclate", age, 1).draw(pose, size, buffers, BRIGHT);
                    case GearForm.WAVE -> new ZoanShot("gum_boing").play("eclate", age, 1).draw(pose, 0.8F * size, buffers, BRIGHT);
                    default -> new ZoanShot("gum_burst").play("eclate", age, 1).draw(pose, size, buffers, BRIGHT, BLOW);
                }
            }
            case RING -> burst(show).play("saute", age, 1).draw(pose, show.value(), buffers, BRIGHT, RING);
            // ces deux modeles ont sept blocs et demi de rayon
            case LAND, BOOM -> {
                boolean land = show.kind() == ShowEntity.Kind.LAND;
                ZoanShot shot = land ? new ZoanShot("gum_quake").play("ecrase", age, 1) : new ZoanShot("gum_blast").play("eclate", age, 1);
                if (ZoanShot.eyes(show)) shot.draw(pose, show.value() / 7.5F, buffers, light, land ? LAND : BOOM);
                else shot.draw(pose, show.value() / 7.5F, buffers, light);
            }
            case KICK -> kick(show, age, left, partialTick, pose, buffers, light);
            default -> {
                LivingEntity target = ShowRenderer.onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, target.getBbHeight() + 0.25F, 0);
                new ZoanShot("gum_burst").play("etourdi", age, 1).draw(pose, 0.8F * Math.max(0.8F, target.getBbWidth() * 1.3F) * ShowRenderer.in(age, 4) * left, buffers, light, "ronde");
            }
        }
    }

    /** L'anneau d'un bond : rose, ou rouge pour la Fulgurance (tools/fulgur.py). */
    private static ZoanShot burst(ShowEntity show) {
        ZoanShot burst = new ZoanShot("gum_burst");
        return show.aux() == GearForm.RED ? burst.recolor(RED) : burst;
    }

    /** Un projectile regarde la ou il va, sans a-coups quand il tourne. */
    private static void aim(ShowEntity show, float partialTick, PoseStack pose) {
        ZoanShot.face(pose, Mth.rotLerp(partialTick, show.yRotO, show.getYRot()), Mth.rotLerp(partialTick, show.xRotO, show.getXRot()));
    }

    /** Le poing qui se charge : par ses propres yeux, on le voit grandir en bas a droite ; pour les autres, l'air tourne autour du poing du Colosse. */
    private static void charge(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean eyes = ZoanShot.carry(show, partialTick, pose);
        LivingEntity owner = ShowRenderer.owner(show);
        if (owner == null) return;
        float yaw = owner.getViewYRot(partialTick), pitch = owner.getViewXRot(partialTick), tall = owner.getScale();
        ZoanShot fist = new ZoanShot("gum_cannon").play("charge", Math.min(age, GearForm.CHARGE - 0.1F), 1);
        if (!eyes && owner instanceof net.minecraft.client.player.AbstractClientPlayer player) {
            org.joml.Vector3f at = ColosseBody.fist(player, partialTick);
            if (at == null) return;
            pose.translate(at.x, at.y, at.z);
            ZoanShot.face(pose, yaw, pitch);
            fist.draw(pose, 0.55F * tall * ShowRenderer.in(age, 4) * left, buffers, light, CHARGE);
            return;
        }
        Vec3 look = Vec3.directionFromRotation(pitch, yaw), right = Vec3.directionFromRotation(0, yaw + 90);
        Vec3 at = new Vec3(0, owner.getEyeHeight() - 0.62 * tall, 0).add(right.scale(0.62 * tall)).add(look.scale(1.35 * tall));
        pose.translate(at.x, at.y, at.z);
        ZoanShot.face(pose, yaw, pitch);
        fist.draw(pose, 0.38F * tall * ShowRenderer.in(age, 4) * left, buffers, light);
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
