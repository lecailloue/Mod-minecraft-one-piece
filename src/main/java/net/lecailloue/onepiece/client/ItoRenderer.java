package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ItoEntity;
import net.minecraft.client.Minecraft;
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

/** Les fils de Doflamingo : balles, griffes, lance chauffee a blanc, croix de marionnettiste, aiguille et cage. Modeles string_* : voir tools/voxel/fils.py. */
public class ItoRenderer extends EntityRenderer<ItoEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT, RIBS = 36, PARTS = 14;
    /** Une cote de la cage, du sommet vers le sol, puis son ancre. */
    private static final String[] RIB = new String[PARTS + 1];
    private static final String[] BURST = new String[25];

    static {
        for (int i = 0; i < PARTS; i++) RIB[i] = "cote_" + (i + 1);
        RIB[PARTS] = "ancre";
        BURST[0] = "eclat_coeur";
        for (int i = 1; i <= 24; i++) BURST[i] = "rayon_" + i;
    }

    public ItoRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 7.3F) * 43758.547F); }

    /** La main qui tient les fils. */
    static Vec3 hand(Entity owner, float partialTick) {
        Minecraft mc = Minecraft.getInstance();
        float yaw = owner instanceof LivingEntity living ? Mth.rotLerp(partialTick, living.yBodyRotO, living.yBodyRot) : owner.getYRot();
        Vec3 forward = Vec3.directionFromRotation(0, yaw);
        Vec3 right = Vec3.directionFromRotation(0, yaw + 90);
        if (owner == mc.player && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == owner) {
            Vec3 look = owner.getViewVector(partialTick);
            return owner.getEyePosition(partialTick).add(look.scale(0.7)).add(right.scale(0.34)).add(0, -0.28, 0);
        }
        return owner.getPosition(partialTick).add(right.scale(0.36)).add(forward.scale(0.55)).add(0, 1.3, 0);
    }

    @Override
    public void render(ItoEntity string, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = string.tickCount + partialTick;
        Vec3 here = string.getPosition(partialTick);
        Entity owner = string.level().getEntity(string.ownerId());
        pose.pushPose();
        switch (string.kind()) {
            case BULLET -> {
                // cachee tant qu'elle n'est pas partie
                if (string.position().distanceToSqr(string.xo, string.yo, string.zo) < 0.01) break;
                ZoanShot.face(pose, string.getYRot(), string.getXRot());
                new ZoanShot("string_bullet").play("vrille", age, 1).draw(pose, 0.62F, buffers, BRIGHT);
            }
            case CLAW -> {
                if (age > 12) break;
                ZoanShot.face(pose, string.getYRot(), string.getXRot());
                new ZoanShot("string_claw").play("balaie", age, 1).draw(pose, ItoEntity.CLAW_REACH / 7.9F, buffers, BRIGHT);
            }
            case WHIP -> {
                ZoanShot.face(pose, string.getYRot(), string.getXRot());
                whip(string, pose, buffers, age, partialTick);
            }
            case PARASITE -> {
                Entity puppet = string.level().getEntity(string.aux());
                if (owner != null && puppet != null) parasite(pose, buffers, here, hand(owner, partialTick), puppet, partialTick, age);
            }
            case SEW -> sew(string, pose, buffers, age);
            case CAGE -> cage(string, pose, buffers, age);
            case SWING -> {
                if (owner == null) break;
                Vec3 hand = hand(owner, partialTick).subtract(here), anchor = string.anchor().subtract(here);
                // le fil part de la main et file vers son attache
                float shot = Mth.clamp(age / 3F, 0, 1);
                ZoanShot bits = new ZoanShot("string_bits");
                bits.span(pose, hand, hand.lerp(anchor, shot), 0.7F, buffers, BRIGHT, "fil");
                if (shot < 1) break;
                Vec3 back = hand.subtract(anchor);
                pose.translate(anchor.x, anchor.y, anchor.z);
                ZoanShot.face(pose, ZoanShot.yaw(back.x, back.z), (float) (Mth.atan2(-back.y, back.horizontalDistance()) * Mth.RAD_TO_DEG));
                bits.draw(pose, 1.1F * Mth.clamp((age - 2) / 3, 0.2F, 1), buffers, BRIGHT, "toile");
            }
        }
        pose.popPose();
        super.render(string, yaw, partialTick, pose, buffers, light);
    }

    /** La lance : une tresse de trois fils qui brule, la pointe en feu ; puis elle eclate en fils de tous les cotes. */
    private static void whip(ItoEntity string, PoseStack pose, MultiBufferSource buffers, float age, float partialTick) {
        ZoanShot lance = new ZoanShot("string_lance");
        if (string.aux() == 1) {
            pose.translate(0, 0, -string.value());
            lance.play("eclate", string.burstAge(partialTick), 1).draw(pose, 0.95F, buffers, BRIGHT, BURST);
            return;
        }
        float length = Math.min(ItoEntity.WHIP_RANGE, string.value() + partialTick * ItoEntity.WHIP_SPEED);
        if (length < 0.5F) return;
        lance.play("brule", age, 1);
        for (int i = 0; i < length; i++) {
            float part = Math.min(1, length - i), thick = 0.55F + 0.35F * Math.min(1, i / 4F);
            pose.pushPose();
            pose.translate(0, 0, -i);
            pose.scale(thick, thick, part);
            lance.draw(pose, 1, buffers, BRIGHT, "troncon");
            pose.popPose();
        }
        pose.translate(0, 0, -length);
        lance.draw(pose, 0.95F, buffers, BRIGHT, "tete");
    }

    /** La marionnette : une croix danse au-dessus de sa tete, un fil par membre, et deux fils vont a la main de son maitre. */
    private static void parasite(PoseStack pose, MultiBufferSource buffers, Vec3 here, Vec3 hand, Entity puppet, float partialTick, float age) {
        Vec3 base = puppet.getPosition(partialTick).subtract(here);
        float h = puppet.getBbHeight(), w = puppet.getBbWidth() * 0.6F;
        float yaw = puppet instanceof LivingEntity living ? living.yBodyRot : puppet.getYRot();
        Vec3 right = Vec3.directionFromRotation(0, yaw + 90), front = Vec3.directionFromRotation(0, yaw);
        ZoanShot toy = new ZoanShot("string_puppet").play("danse", age, 1), bits = new ZoanShot("string_bits");
        Vec3 cross = base.add(0, h + 1.7 + 0.12 * Math.sin(age * 0.2), 0);
        pose.pushPose();
        pose.translate(cross.x, cross.y, cross.z);
        ZoanShot.face(pose, yaw, 0);
        toy.draw(pose, 0.85F, buffers, BRIGHT, "croix");
        pose.popPose();
        Vec3[] ends = {base.add(0, h + 0.02, 0), base.add(right.scale(w)).add(0, h * 0.55, 0), base.add(right.scale(-w)).add(0, h * 0.55, 0),
                base.add(right.scale(w * 0.4)).add(0, 0.25, 0), base.add(right.scale(-w * 0.4)).add(0, 0.25, 0)};
        Vec3[] tops = {cross, cross.add(right.scale(0.62)), cross.add(right.scale(-0.62)), cross.add(front.scale(0.4)), cross.add(front.scale(-0.4))};
        for (int i = 0; i < 5; i++) {
            bits.span(pose, tops[i], ends[i], 0.42F, buffers, BRIGHT, "fil");
            pose.pushPose();
            pose.translate(ends[i].x, ends[i].y, ends[i].z);
            ZoanShot.face(pose, yaw, 0);
            toy.draw(pose, i == 0 ? 0.6F : 0.75F, buffers, BRIGHT, "noeud");
            pose.popPose();
        }
        // les fils du maitre pendent un peu
        Vec3 start = hand.subtract(here);
        for (int side = -1; side <= 1; side += 2) {
            Vec3 end = cross.add(right.scale(0.5 * side)), last = start;
            for (int i = 1; i <= 8; i++) {
                double t = i / 8.0;
                Vec3 next = start.lerp(end, t).add(0, -0.5 * Math.sin(Math.PI * t) * (1 + 0.15 * Math.sin(age * 0.4 + side)), 0);
                bits.span(pose, last, next, 0.45F, buffers, BRIGHT, "fil");
                last = next;
            }
        }
    }

    /** L'aiguille tourne autour du corps en tirant son fil, et les points apparaissent sur la poitrine. */
    private static void sew(ItoEntity string, PoseStack pose, MultiBufferSource buffers, float age) {
        ZoanShot bits = new ZoanShot("string_bits");
        Vec3 last = null, way = Vec3.ZERO;
        int tail = 18;
        for (int i = 0; i <= tail; i++) {
            float t = age - (tail - i) * 0.8F, a = t * 0.55F, r = 0.62F + 0.1F * Mth.sin(t * 0.9F);
            Vec3 next = new Vec3(Mth.cos(a) * r, 1.05F + 0.5F * Mth.sin(t * 0.17F) + 0.12F * Mth.sin(t * 1.3F), Mth.sin(a) * r);
            if (last != null) {
                way = next.subtract(last);
                bits.span(pose, last, next, 0.25F + 0.3F * i / tail, buffers, BRIGHT, "fil");
            }
            last = next;
        }
        pose.pushPose();
        pose.translate(last.x, last.y, last.z);
        ZoanShot.face(pose, ZoanShot.yaw(way.x, way.z), (float) (Mth.atan2(-way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG));
        pose.translate(0, 0, -0.3F);
        bits.draw(pose, 0.8F, buffers, BRIGHT, "aiguille");
        pose.popPose();
        // les points de couture, devant et derriere le torse
        for (int face = 0; face < 2; face++) {
            for (int i = 0; i < Math.min(5, (int) (age / 8) + 1); i++) {
                float grow = Mth.clamp((age - 8 * i) / 3, 0.1F, 1);
                pose.pushPose();
                ZoanShot.face(pose, string.getYRot() + 180 * face, 0);
                pose.translate(i % 2 == 0 ? -0.07F : 0.07F, 1.32F - i * 0.13F, -0.19F);
                bits.draw(pose, 0.42F * grow, buffers, BRIGHT, "point");
                pose.popPose();
            }
        }
    }

    /** La cage a oiseaux : des fils partent du sommet, retombent tout autour et s'ancrent dans le sol. */
    private static void cage(ItoEntity string, PoseStack pose, MultiBufferSource buffers, float age) {
        float radius = string.value(), grow = Mth.clamp(age / ItoEntity.CAGE_GROW, 0, 1);
        if (radius < 0.5F) return;
        // le modele a quatre blocs de rayon
        float size = radius / 4;
        ZoanShot shot = new ZoanShot("string_cage").play("luit", age, 1);
        shot.draw(pose, size, buffers, BRIGHT, "sommet");
        int shown = Mth.clamp((int) Math.ceil(grow * PARTS), 1, PARTS);
        String[] parts = java.util.Arrays.copyOf(RIB, grow < 1 ? shown : PARTS + 1);
        for (int m = 0; m < RIBS; m++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(360F * m / RIBS));
            float shiver = 1 + 0.004F * Mth.sin(age * 0.4F + m * 2.1F);
            pose.scale(shiver, 1, shiver);
            shot.draw(pose, size, buffers, BRIGHT, parts);
            pose.popPose();
        }
        if (grow < 1) return;
        ZoanShot bits = new ZoanShot("string_bits");
        for (float phi : new float[]{0.32F, 0.75F, 1.12F}) {
            Vec3 last = null;
            for (int m = 0; m <= RIBS; m++) {
                float a = m * Mth.TWO_PI / RIBS, low = phi - (m % 2 == 0 ? 0 : 0.03F);
                Vec3 next = new Vec3(Mth.cos(a) * Mth.cos(low) * radius, Mth.sin(low) * radius, Mth.sin(a) * Mth.cos(low) * radius);
                if (last != null) bits.span(pose, last, next, 1.1F, buffers, BRIGHT, "fil");
                last = next;
            }
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(ItoEntity string) { return TextureAtlas.LOCATION_BLOCKS; }
}
