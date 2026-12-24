package net.lecailloue.onepiece.client;

import static net.lecailloue.onepiece.client.ElementModels.hash;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.LunaEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Le fruit de la Lune : dechirure du ciel, croissants, grande lame, lune qui tombe et lune rouge. Modeles moon_* et blood_* : voir tools/voxel/lunes.py. */
public class LunaRenderer extends EntityRenderer<LunaEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] RED = ZoanShot.parts("goutte", 12, "halo", "couronne", "sceau_1", "sceau_2", "lune"), KILL = ZoanShot.parts("onde", 3, "eclair");

    public LunaRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float hash(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 8.3F) * 43758.547F); }

    private static float smooth(float t) {
        t = Mth.clamp(t, 0, 1);
        return t * t * (3 - 2 * t);
    }

    @Override
    public void render(LunaEntity luna, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = luna.tickCount + partialTick;
        pose.pushPose();
        switch (luna.kind()) {
            case RIFT -> {
                // elle s'ouvre en travers du regard, puis se referme ; le modele fait treize blocs, le ciel en demande cinquante
                float left = Mth.clamp((LunaEntity.RIFT_TIME - age) / 26, 0.02F, 1);
                ZoanShot.face(pose, luna.getYRot(), 0);
                pose.scale(0.3F + 0.7F * left, left, left);
                ZoanShot rift = new ZoanShot("moon_rift");
                (age < 18 ? rift.play("ouvre", age, 1) : rift.play("plane", age, 1)).draw(pose, 4, buffers, BRIGHT);
            }
            case SLASH -> {
                ZoanShot.face(pose, luna.getYRot(), luna.getXRot());
                pose.mulPose(Axis.ZP.rotationDegrees(-26));
                new ZoanShot("moon_slash").play("file", age, 1).draw(pose, 1.45F * Mth.clamp(age / 3, 0.2F, 1), buffers, BRIGHT);
            }
            case GIANT -> giant(luna, age, partialTick, pose, buffers);
            case TRAIL -> trail(luna, age, pose, buffers);
            case BLADES -> blades(luna, age, pose, buffers);
            case RAIN -> rain(luna, age, pose, buffers);
            case MOON -> moon(luna, age, pose, buffers);
            case BLOOD -> blood(luna, age, pose, buffers);
            case DASH -> { }
        }
        pose.popPose();
        super.render(luna, yaw, partialTick, pose, buffers, light);
    }

    /** L'epee geante suit ses mains image par image, et balaie quand il frappe. */
    private static void giant(LunaEntity luna, float age, float partialTick, PoseStack pose, MultiBufferSource buffers) {
        float size = Mth.clamp(age / 8, 0.05F, 1) * Mth.clamp((LunaEntity.GROW_TIME - age) / 10, 0.1F, 1), yaw = luna.getYRot(), pitch = luna.getXRot(), swing = 0;
        boolean eyes = false;
        if (luna.level().getEntity(luna.ownerId()) instanceof LivingEntity owner) {
            eyes = ZoanShot.carry(luna, partialTick, pose);
            yaw = owner.getViewYRot(partialTick);
            pitch = owner.getViewXRot(partialTick);
            swing = owner.getAttackAnim(partialTick);
            Vec3 look = owner.getViewVector(partialTick).scale(0.5);
            pose.translate(look.x, look.y + owner.getEyeHeight() - 0.55F, look.z);
        }
        ZoanShot.face(pose, yaw, pitch);
        if (eyes) pose.translate(0.55F, -0.3F, -0.6F);
        // de droite a gauche, puis elle revient
        float sweep = Mth.sin(Mth.sqrt(swing) * Mth.PI);
        pose.mulPose(Axis.YP.rotationDegrees(Mth.sin(swing * Mth.TWO_PI) * -34 + sweep * 22));
        pose.mulPose(Axis.ZP.rotationDegrees(-62 * sweep + (eyes ? 14 : 8) + 2 * Mth.sin(age * 0.12F)));
        pose.mulPose(Axis.XP.rotationDegrees(4 + 1.5F * Mth.sin(age * 0.1F)));
        new ZoanShot("moon_blade").play("luit", age, 1).draw(pose, 1.05F * size, buffers, BRIGHT);
    }

    /** Un petit croissant, le ventre dans le sens ou il va. */
    private static void mini(ZoanShot shot, PoseStack pose, MultiBufferSource buffers, float size, boolean red) { shot.draw(pose, size, buffers, BRIGHT, red ? "mini_r" : "mini"); }

    private static void trail(LunaEntity luna, float age, PoseStack pose, MultiBufferSource buffers) {
        float length = luna.value(), left = Mth.clamp(1 - age / LunaEntity.TRAIL_TIME, 0, 1);
        if (left < 0.03F) return;
        ZoanShot.face(pose, luna.getYRot(), luna.getXRot());
        ZoanShot shot = new ZoanShot("moon_mini").play("tourne", age, 1);
        line(shot, pose, buffers, length, 1.5F * left);
        shot.draw(pose, 0.9F * left, buffers, BRIGHT, "depart", "anneau");
        int n = Math.max(2, (int) (length / 1.7F));
        for (int i = 0; i < 2 * n; i++) {
            float t = (i % n + 0.5F) / n;
            shot.pass(1 + i / n);
            pose.pushPose();
            pose.translate(0, 0, -length * t);
            pose.mulPose(Axis.ZP.rotationDegrees(140 * t * n + age * 16));
            mini(shot, pose, buffers, (1.1F + 0.9F * Mth.sin(Mth.PI * t)) * left, false);
            pose.popPose();
        }
        shot.pass(0);
        pose.translate(0, 0, -length);
        shot.draw(pose, 1.2F * left, buffers, BRIGHT, "depart", "anneau");
    }

    /** Un trait de lune droit devant, d'un bout a l'autre. */
    private static void line(ZoanShot shot, PoseStack pose, MultiBufferSource buffers, float length, float thick) {
        int count = Mth.clamp(Math.round(length), 1, 48);
        for (int n = 0; n < 2 * count; n++) {
            shot.pass(1 + n / count);
            pose.pushPose();
            pose.translate(0, 0, -length * (n % count) / count);
            pose.scale(thick, thick, length / count);
            shot.draw(pose, 1, buffers, BRIGHT, "trait");
            pose.popPose();
        }
        shot.pass(0);
    }

    private static void blades(LunaEntity luna, float age, PoseStack pose, MultiBufferSource buffers) {
        float radius = age * 1.3F, left = Mth.clamp(((float) LunaEntity.BLADE_RANGE * Math.max(1, luna.value()) - radius) / 4, 0.1F, 1);
        ZoanShot shot = new ZoanShot("moon_mini").play("tourne", age, 1);
        int count = LunaEntity.RAYS.length;
        for (int n = 0; n < 2 * count; n++) {
            int i = n % count;
            Vec3 r = LunaEntity.RAYS[i];
            shot.pass(1 + n / count);
            pose.pushPose();
            pose.translate(r.x * radius, r.y * radius, r.z * radius);
            ZoanShot.face(pose, ZoanShot.yaw(r.x, r.z), (float) (Mth.atan2(-r.y, r.horizontalDistance()) * Mth.RAD_TO_DEG));
            pose.mulPose(Axis.ZP.rotationDegrees(age * 28 + i * 31));
            mini(shot, pose, buffers, (1.5F + 0.7F * hash(i)) * left, false);
            pose.popPose();
        }
        shot.pass(0).draw(pose, 1.6F * Mth.clamp(1.4F - age / 6, 0.02F, 1), buffers, BRIGHT, "depart");
        // l'onde au ras du sol
        pose.scale(radius / 4, 1, radius / 4);
        if (radius > 0.3F) new ZoanShot("moon_impact").play("eclate", 14 + age, 1).draw(pose, 1, buffers, BRIGHT, "onde");
    }

    private static void rain(LunaEntity luna, float age, PoseStack pose, MultiBufferSource buffers) {
        float length = luna.value(), left = Mth.clamp((LunaEntity.RAIN_TIME - age) / 16, 0, 1), in = Mth.clamp(age / 3, 0.05F, 1);
        if (left < 0.03F) return;
        ZoanShot.face(pose, luna.getYRot(), luna.getXRot());
        ZoanShot shot = new ZoanShot("moon_mini").play("tourne", age, 1);
        line(shot, pose, buffers, length, 1.3F * left * Mth.clamp(1.6F - age / 12, 0.25F, 1));
        for (int n = 0; n < 60; n++) {
            int i = n % 30;
            // ils tombent en tournoyant le long du chemin
            float fall = Mth.frac(hash(i + 9) + age * (0.05F + 0.04F * hash(i + 3))), born = Mth.clamp((age - hash(i + 77) * 14) / 3, 0, 1) * Mth.clamp(6 * fall, 0, 1) * Mth.clamp(5 * (1 - fall), 0, 1);
            if (born < 0.03F) continue;
            shot.pass(1 + n / 30);
            pose.pushPose();
            pose.translate((hash(i + 50) - 0.5F) * 5.5F, 5.4F - 6 * fall, -hash(i) * length);
            pose.mulPose(Axis.YP.rotationDegrees(age * 14 + i * 47));
            pose.mulPose(Axis.XP.rotationDegrees(-60));
            mini(shot, pose, buffers, (1.2F + 1.1F * hash(i + 21)) * in * left * born, false);
            pose.popPose();
        }
    }

    private static void moon(LunaEntity luna, float age, PoseStack pose, MultiBufferSource buffers) {
        if (age < LunaEntity.FALL_IMPACT) {
            float appear = Mth.clamp((age - LunaEntity.FALL_DROP_FROM + 6) / 8, 0, 1);
            if (appear < 0.03F) return;
            pose.translate(0, LunaEntity.moonHeight(age), 0);
            pose.mulPose(Axis.YP.rotationDegrees(age * 1.2F));
            // la lune du modele a vingt-huit unites de rayon
            new ZoanShot("moon_full").play("tombe", age, 1).draw(pose, LunaEntity.FALL_MOON_RADIUS / 1.75F * appear, buffers, BRIGHT);
        } else {
            pose.translate(0, 0.2F, 0);
            new ZoanShot("moon_impact").play("eclate", age - LunaEntity.FALL_IMPACT, 1).draw(pose, (float) LunaEntity.CRATER * Math.max(1, luna.value()) / 4, buffers, BRIGHT);
        }
    }

    private static void blood(LunaEntity luna, float age, PoseStack pose, MultiBufferSource buffers) {
        float grow = smooth(age / 60), left = Mth.clamp((LunaEntity.BLOOD_TIME - age) / 26, 0, 1), k = grow * left;
        if (k <= 0.01F) return;
        int depth = luna.aux();
        if (depth > 0) {
            // le sceau de sang au sol, quarante-huit blocs de rayon
            float ground = smooth((age - LunaEntity.BLOOD_RISE) / 30) * left;
            if (ground > 0.02F) {
                pose.pushPose();
                pose.translate(0, 0.15F - depth, 0);
                pose.scale(12 * ground, 9 * ground, 12 * ground);
                new ZoanShot("blood_seal").play("tourne", age, 1).draw(pose, 1, buffers, BRIGHT);
                pose.popPose();
            }
        }
        // des croissants rouges en spirale autour de lui
        ZoanShot shot = new ZoanShot("moon_mini").play("tourne", age, 1);
        for (int n = 0; n < 32; n++) {
            int i = n % 16;
            float a = age * 0.09F + i * Mth.TWO_PI / 16, r = 5 + 1.2F * Mth.sin(age * 0.1F + i), y = (age * 0.22F + i * 0.8F) % 12 - 4, edge = Mth.clamp(Math.min(y + 4, 8 - y) / 3, 0, 1);
            if (edge < 0.05F) continue;
            shot.pass(1 + n / 16);
            pose.pushPose();
            pose.translate(Mth.cos(a) * r, y, Mth.sin(a) * r);
            ZoanShot.face(pose, ZoanShot.yaw(-Mth.sin(a), Mth.cos(a)), 0);
            pose.mulPose(Axis.ZP.rotationDegrees(65));
            mini(shot, pose, buffers, 1.4F * k * edge, true);
            pose.popPose();
        }
        // la lune, loin devant lui, se leve en grandissant ; son visage est tourne vers lui
        ZoanShot.face(pose, luna.getYRot(), 0);
        pose.translate(0, Mth.lerp(grow, -4, 13), -62);
        ZoanShot red = new ZoanShot("blood_moon").play("bat", age, 1);
        red.draw(pose, (8 + 22 * grow) / 2.5F * left, buffers, BRIGHT, RED);
        float kill = age - LunaEntity.BLOOD_KILL + 1;
        if (kill > 0 && kill < 30) new ZoanShot("blood_moon").play("execute", kill, 1).draw(pose, 12 * left, buffers, BRIGHT, KILL);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(LunaEntity luna) { return TextureAtlas.LOCATION_BLOCKS; }
}
