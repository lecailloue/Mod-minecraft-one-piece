package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GoroEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** La foudre d'Ener. Modeles volt_* et leurs animations : voir tools/voxel/foudre.py ; les eclairs eux-memes : VoltBits. */
public class GoroRenderer extends EntityRenderer<GoroEntity> {
    public GoroRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(GoroEntity goro, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = goro.tickCount + partialTick;
        // la foudre change de forme tous les deux ticks
        int seed = goro.getId() * 31 + (int) (age / 2) * 101;
        pose.pushPose();
        switch (goro.kind()) {
            case BOLT -> bolt(goro, pose, buffers, age, seed, light);
            case VOLLEY -> drums(goro, age, partialTick, pose, buffers, light);
            case BALL -> {
                ZoanShot.face(pose, goro.getYRot(), 0);
                new ZoanShot("volt_ball").play("tourne", age, 1).draw(pose, 1, buffers, light);
                orb(pose, buffers, 0, 0, 0, 0.75F, 0x402C70FF);
            }
            case NOVA -> nova(pose, buffers, age, seed, light);
            case CLOUD -> smallCloud(pose, buffers, age, seed, light);
            case DRAGON -> dragon(goro, pose, buffers, age, seed, light);
            case RAIGO -> raigo(pose, buffers, age, seed, light);
            case STORM -> storm(pose, buffers, age, seed, light);
        }
        pose.popPose();
        super.render(goro, yaw, partialTick, pose, buffers, light);
    }

    private static void bolt(GoroEntity goro, PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        boolean big = (goro.aux() & GoroEntity.BIG) != 0;
        float left = Mth.clamp((GoroEntity.BOLT_TIME + 1 - age) / 5, 0, 1);
        // la ou il touche le sol : des fissures, des pics de foudre, une onde
        if ((goro.aux() & GoroEntity.GROUND) != 0) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(goro.getId() * 47));
            new ZoanShot("volt_impact").play("frappe", age, 1).draw(pose, big ? 2 : 0.8F, buffers, light);
            pose.popPose();
        }
        pose.mulPose(Axis.YP.rotationDegrees(-goro.getYRot()));
        pose.mulPose(Axis.XP.rotationDegrees(goro.getXRot()));
        for (int i = 0; i < (big ? 3 : 1); i++) VoltBits.bolt(pose, buffers, v(0, 0, 0), v(0, 0, goro.value()), (big ? 0.42F : 0.24F) * (i == 0 ? 1 : 0.5F), seed + i * 977, big ? 1.3F : 0.6F, left);
        orb(pose, buffers, 0, 0, goro.value(), (big ? 1F : 0.4F) * left, 0x7080C8FF);
    }

    /** Raikyu : six tambours d'or dans le dos, frappes l'un apres l'autre. */
    private static void drums(GoroEntity goro, float age, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Minecraft mc = Minecraft.getInstance();
        if (!(goro.level().getEntity(goro.ownerId()) instanceof LivingEntity owner) || owner == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson()) return;
        Vec3 at = owner.getPosition(partialTick).subtract(goro.getPosition(partialTick));
        pose.translate(at.x, at.y - (owner.isCrouching() ? 0.2 : 0), at.z);
        ZoanShot.face(pose, Mth.rotLerp(partialTick, owner.yBodyRotO, owner.yBodyRot), 0);
        ZoanShot shot = new ZoanShot("volt_drums");
        if (goro.aux() > 0) shot.play("part", age - goro.aux(), 1);
        else {
            float ready = VenomBits.smooth((age - 4) / 2);
            shot.play("arrive", age, 1 - ready).play("joue", age - 1, ready);
        }
        shot.draw(pose, owner.getScale(), buffers, light);
    }

    private static void nova(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float radius = (float) GoroEntity.NOVA_RADIUS;
        float open = Mth.clamp(age / 4, 0.1F, 1), left = Mth.clamp((GoroEntity.NOVA_TIME - age) / 6, 0, 1);
        Shapes.disc(Shapes.glow(buffers), pose.last(), radius * open, 0.05F, fade(0x90C8F4FF, left), fade(0x20304890, left));
        new ZoanShot("volt_nova").play("jaillit", age, 1).draw(pose, 2, buffers, light);
        for (int i = 0; i < 7; i++) {
            float a = i * Mth.TWO_PI / 7 + hash(seed + i) * 0.8F;
            VoltBits.bolt(pose, buffers, v(0, 1.1F, 0), v(Mth.cos(a) * radius * open, 0.15F + hash(seed + i * 5) * 2.2F, Mth.sin(a) * radius * open), 0.13F, seed + i * 131, 0.8F, left);
        }
    }

    private static void smallCloud(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float grow = Mth.clamp(age / 8, 0.1F, 1) * Mth.clamp((GoroEntity.CLOUD_END - age) / 12, 0, 1);
        // la boule de foudre qu'il porte grossit avant de frapper
        float wait = (age - GoroEntity.CLOUD_FIRST) % GoroEntity.CLOUD_EVERY;
        float soon = age < GoroEntity.CLOUD_FIRST ? Mth.clamp(age / GoroEntity.CLOUD_FIRST, 0, 1) : wait > GoroEntity.CLOUD_EVERY - 25 ? (wait - (GoroEntity.CLOUD_EVERY - 25)) / 25 : 0;
        ZoanShot shot = new ZoanShot("volt_cloud").play("flotte", age, 1);
        float[] orb = shot.size[shot.m.bone("orbe")];
        for (int i = 0; i < 3; i++) orb[i] *= 0.45F + 0.95F * soon;
        pose.translate(0, 0.35F, 0);
        pose.pushPose();
        pose.scale(grow, grow, grow);
        shot.draw(pose, 1, buffers, light);
        pose.popPose();
        if (hash(seed) < 0.3F + soon * 0.6F) {
            Vector3f from = v((hash(seed + 1) - 0.5F) * 1.8F, 0.1F, (hash(seed + 2) - 0.5F) * 1.8F), to = v((hash(seed + 3) - 0.5F) * 2.4F, -0.8F, (hash(seed + 4) - 0.5F) * 2.4F);
            VoltBits.bolt(pose, buffers, from.mul(grow), to.mul(grow), 0.07F, seed, 0.25F, 1);
        }
        if (soon > 0) orb(pose, buffers, 0, -0.45F, 0, 0.9F * soon, 0x7070C0FF);
    }

    /** Rairyu : la tete vole devant, le corps ondule derriere elle, troncon apres troncon. */
    private static void dragon(GoroEntity goro, PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        boolean biting = goro.aux() == 1;
        float bite = biting ? age - goro.value() : 0, open, left = 1;
        if (!biting) open = 30 + 8 * Mth.sin(age * 0.8F);
        else if (bite < GoroEntity.BITE_AT) open = Mth.lerp(Mth.clamp(bite / 3, 0, 1), 34, 62);
        else {
            open = Mth.clamp(62 - (bite - GoroEntity.BITE_AT) * 50, 0, 62);
            left = Mth.clamp((GoroEntity.BITE_TIME - bite) / 6, 0, 1);
        }
        if (left <= 0.02F) return;
        ZoanShot.face(pose, goro.getYRot(), goro.getXRot());
        ZoanShot head = new ZoanShot("volt_dragon").play("nage", age, 1).only("tete");
        head.turns[head.m.bone("crane")][0] += open * 0.3F;
        head.turns[head.m.bone("machoire")][0] -= open * 0.7F;
        head.draw(pose, 2 * left, buffers, light);
        float travelled = biting ? 12 : Math.min(12, age * 0.9F);
        int pieces = Math.max(1, (int) (travelled / 0.8F));
        Vector3f[] path = new Vector3f[pieces + 1];
        for (int i = 0; i <= pieces; i++) {
            float t = i / 15F, back = 0.9F + i * 0.8F;
            path[i] = v(Mth.sin(back * 0.9F - age * 0.5F) * 0.95F * t, 0.5F + Mth.cos(back * 0.8F - age * 0.45F) * 0.75F * t, back);
        }
        for (int i = 0; i < pieces; i++) {
            Vector3f way = new Vector3f(path[i + 1]).sub(path[i]).normalize();
            pose.pushPose();
            pose.translate((path[i].x + path[i + 1].x) / 2, (path[i].y + path[i + 1].y) / 2, (path[i].z + path[i + 1].z) / 2);
            pose.mulPose(Axis.YP.rotation((float) Mth.atan2(way.x, way.z)));
            pose.mulPose(Axis.XP.rotation(-(float) Math.asin(Mth.clamp(way.y, -1, 1))));
            // de plus en plus fin, mais toujours aussi long : les troncons se touchent
            float thin = 1.06F * (1 - 0.6F * i / 15F) * left;
            pose.pushPose();
            pose.scale(thin, thin, 1);
            new ZoanShot("volt_dragon").play("nage", age + i * 3, 1).only(i == pieces - 1 ? "queue" : "corps").draw(pose, 1.65F, buffers, light);
            pose.popPose();
            if (i == 2 || i == 8) for (int side = 0; side < 2; side++) {
                pose.pushPose();
                // la patte gauche : la droite, vue de l'autre cote
                pose.translate(side == 0 ? 0.35F : -0.35F, -0.3F, 0);
                pose.scale(side == 0 ? 1 : -1, 1, 1);
                new ZoanShot("volt_dragon").play("nage", age + i * 3 + side * 10, 1).only("patte").draw(pose, 1.6F * left, buffers, light);
                pose.popPose();
            }
            pose.popPose();
        }
        for (int i = 1; i < pieces; i += 3) VoltBits.bolt(pose, buffers, path[i], new Vector3f(path[i]).add(around(i, 16).mul(1.6F)), 0.08F, seed + i * 71, 0.45F, left);
        orb(pose, buffers, 0, 0.1F, -0.8F, 0.7F, fade(0x80A0E0FF, left));
    }

    private static void raigo(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float radius = GoroEntity.RAIGO_RADIUS, fall = age / GoroEntity.RAIGO_FALL;
        if (fall < 1) {
            // la zone visee
            Shapes.ring(Shapes.glow(buffers), pose.last(), (radius + 2) * (1.3F - 0.3F * fall), 0.35F, 0.8F, 0.06F, 0xD0A0ECFF);
            Shapes.disc(Shapes.glow(buffers), pose.last(), (radius + 2) * fall, 0.04F, 0x70A0D8FF, 0x20203870);
            float grow = Mth.clamp(age / 16, 0.1F, 1), size = radius * grow, height = radius + GoroEntity.RAIGO_DROP * (1 - fall * fall * fall);
            pose.pushPose();
            pose.translate(0, height, 0);
            new ZoanShot("volt_raigo").play("tombe", age, 1).draw(pose, 4 * grow, buffers, light);
            orb(pose, buffers, 0, 0, 0, size * 1.35F, 0x302C60FF);
            pose.popPose();
            for (int i = 0; i < 5; i++) {
                Vector3f at = v((hash(seed + i) - 0.5F) * size * 1.6F, height - size * 0.8F, (hash(seed + i + 9) - 0.5F) * size * 1.6F);
                VoltBits.bolt(pose, buffers, at, v((hash(seed + i + 3) - 0.5F) * 12, 0.1F, (hash(seed + i + 6) - 0.5F) * 12), 0.2F, seed + i * 331, 1.4F, fall);
            }
            return;
        }
        // l'impact : l'ecorce vole en eclats, une colonne de lumiere monte
        float hit = age - GoroEntity.RAIGO_FALL, done = Mth.clamp(hit / (GoroEntity.RAIGO_END - GoroEntity.RAIGO_FALL), 0, 1), left = 1 - done;
        pose.pushPose();
        pose.translate(0, radius, 0);
        new ZoanShot("volt_raigo").play("eclate", hit, 1).draw(pose, 4, buffers, light);
        orb(pose, buffers, 0, 0, 0, radius * (1.3F + done), fade(0x5060B0FF, left));
        pose.popPose();
        for (int i = 0; i < 12; i++) {
            float a = i * Mth.TWO_PI / 12 + hash(i) * 0.4F, far = radius + 3 + done * 7 * hash(i + 20);
            VoltBits.bolt(pose, buffers, v(0, 1.5F, 0), v(Mth.cos(a) * far, 0.15F, Mth.sin(a) * far), 0.28F, seed + i * 89, 1.2F, left);
        }
    }

    private static void storm(PoseStack pose, MultiBufferSource buffers, float age, int seed, int light) {
        float end = GoroEntity.STORM_GATHER + GoroEntity.STORM_TIME, half = GoroEntity.STORM_HALF;
        float grow = Mth.clamp(age / GoroEntity.STORM_GATHER, 0.1F, 1) * Mth.clamp((end - age) / 8, 0, 1);
        // le carre de 10 blocs qui va etre foudroye
        for (int i = 0; i < 4; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 90));
            Shapes.stroke(Shapes.glow(buffers), pose.last(), v(-half, 0.1F, half), v(half, 0.1F, half), 0.3F, fade(0xC0A0ECFF, grow));
            pose.popPose();
        }
        pose.translate(0, GoroEntity.STORM_HEIGHT, 0);
        ZoanShot shot = new ZoanShot("volt_storm");
        if (age < GoroEntity.STORM_GATHER) shot.play("arrive", age, 1);
        else if (age > end - 8) shot.play("part", age - (end - 8), 1);
        else shot.play("gronde", age - GoroEntity.STORM_GATHER, 1);
        pose.pushPose();
        pose.translate(0, 1, 0);
        shot.draw(pose, 4, buffers, light);
        pose.popPose();
        for (int i = 0; i < 4; i++) {
            Vector3f from = v((hash(seed + i * 4) - 0.5F) * 2 * half, -0.3F, (hash(seed + i * 4 + 1) - 0.5F) * 2 * half), to = v((hash(seed + i * 4 + 2) - 0.5F) * 2 * half, -1F, (hash(seed + i * 4 + 3) - 0.5F) * 2 * half);
            VoltBits.bolt(pose, buffers, from.mul(grow), to.mul(grow), 0.15F, seed + i * 173, 0.6F, grow);
        }
        if (hash(seed + 99) < 0.4F) orb(pose, buffers, (hash(seed + 5) - 0.5F) * half, 0, (hash(seed + 6) - 0.5F) * half, 2.6F * grow, 0x40A0D8FF);
    }

    @Override
    public ResourceLocation getTextureLocation(GoroEntity goro) { return Shapes.PLAIN; }
}
