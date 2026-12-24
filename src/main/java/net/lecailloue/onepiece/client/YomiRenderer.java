package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.YomiEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;

/** Les ames de Brook : feux follets, coup glace, berceuse, titan spectral, ame errante et son lien. Modeles soul_*, wandering_soul et spectral_* : voir tools/voxel/ames.py. */
public class YomiRenderer extends EntityRenderer<YomiEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    /** Le titan mesure 82 pixels : a cette echelle, plus de huit blocs de haut. */
    private static final float TITAN = 1.62F;
    private static final String[] CIRCLE = new String[31];

    static {
        CIRCLE[0] = "cercle";
        for (int i = 1; i <= 20; i++) CIRCLE[i] = "pilier_" + i;
        for (int i = 1; i <= 10; i++) CIRCLE[20 + i] = "braise_" + i;
    }

    private final HumanoidModel<LivingEntity> bones;
    private final PlayerModel<LivingEntity> wide, slim;

    public YomiRenderer(EntityRendererProvider.Context context) {
        super(context);
        bones = new HumanoidModel<>(context.bakeLayer(ModelLayers.SKELETON));
        wide = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER), false);
        slim = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 3.1F) * 43758.547F); }

    /** 0 avant a, 1 apres b, en douceur entre les deux. */
    private static float ease(float a, float b, float x) {
        float t = Mth.clamp((x - a) / (b - a), 0, 1);
        return t * t * (3 - 2 * t);
    }

    private static float yaw(double x, double z) { return (float) (Mth.atan2(-x, z) * Mth.RAD_TO_DEG); }

    /** Celui qui regarde est-il le maitre de cette ame, par ses propres yeux ? */
    private static boolean eyes(YomiEntity soul) {
        Minecraft mc = Minecraft.getInstance();
        return mc.player != null && soul.ownerId() == mc.player.getId() && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == mc.player;
    }

    @Override
    public void render(YomiEntity soul, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = soul.tickCount + partialTick;
        Vec3 here = soul.getPosition(partialTick);
        pose.pushPose();
        switch (soul.kind()) {
            case HITODAMA -> hitodama(soul, pose, buffers, age);
            case SLASH -> slash(soul, pose, buffers, age);
            case LULLABY -> lullaby(pose, buffers, age);
            case PARADE -> titan(soul, here, pose, buffers, age, light);
            case GHOST -> ghost(soul, here, partialTick, pose, buffers, age);
            case BODY -> {
                pose.pushPose();
                body(soul, pose, buffers, light);
                pose.popPose();
                // l'ame vient de partir : ses flammes tournent encore ; ensuite un feu follet veille
                if (age < 34) swirl(pose, buffers, age, Math.min(1, age / 5) * Mth.clamp((34 - age) / 9, 0, 1), eyes(soul));
                pose.translate(0, 1.15F + 0.12F * Mth.sin(age * 0.11F), 0);
                new ZoanShot("soul_wisp").play("brule", age, 1).draw(pose, 0.8F * ease(20, 34, age), buffers, BRIGHT);
            }
            case REVIVE -> revive(soul, pose, buffers, age);
            case BURST -> {
                if (!eyes(soul)) new ZoanShot("soul_fx").play("eclate", age, 1).draw(pose, 1.1F, buffers, BRIGHT, "eclat");
            }
        }
        pose.popPose();
        super.render(soul, yaw, partialTick, pose, buffers, light);
    }

    /** Un feu follet couche par la vitesse, et deux plus petits dans son sillage. */
    private static void hitodama(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        pose.translate(0, 0.35F, 0);
        ZoanShot.face(pose, soul.getYRot(), soul.getXRot());
        float grow = Mth.clamp(age / 4, 0.25F, 1), flat = 20 + 45 * ease(5, 12, age);
        for (int i = 0; i < 3; i++) {
            ZoanShot wisp = new ZoanShot("soul_wisp").play("brule", age + 3.1F * soul.aux() + 5 * i, 1);
            pose.pushPose();
            pose.translate(0.07F * i * Mth.sin(age * 0.8F + i * 2 + soul.aux()), 0.07F * i * Mth.cos(age * 0.7F + i), 0.6F * i * ease(4, 10, age));
            pose.mulPose(Axis.XP.rotationDegrees(flat));
            wisp.draw(pose, grow * (1.35F - 0.42F * i), buffers, BRIGHT);
            pose.popPose();
        }
    }

    /** La trainee de la charge, puis les coupures de glace qui eclatent d'un coup. */
    private static void slash(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        float reach = soul.value(), fade = Mth.clamp(1 - age / (YomiEntity.SLASH_DELAY + 10), 0, 1);
        ZoanShot.face(pose, soul.getYRot(), 0);
        if (reach > 0.5F && fade > 0.03F) {
            pose.pushPose();
            pose.scale(0.25F + 0.95F * fade, 0.25F + 0.95F * fade, reach * Math.min(1, (age + 1) / 3));
            new ZoanShot("soul_slash").draw(pose, 1, buffers, BRIGHT, "trait");
            pose.popPose();
        }
        for (int i = 0; i < 3; i++) {
            float cut = age - YomiEntity.SLASH_DELAY - i;
            if (cut < 0 || cut >= 10) continue;
            pose.pushPose();
            pose.translate(0, 0.1F, -Math.max(0.8F, reach * (0.35F + i * 0.32F)));
            pose.mulPose(Axis.ZP.rotationDegrees(24 * (i - 1)));
            new ZoanShot("soul_slash").play("coupe", cut, 1).draw(pose, 0.95F, buffers, BRIGHT, "croix");
            pose.popPose();
        }
    }

    /** Une portee de lumiere s'elargit autour du chanteur, et des notes s'en echappent en tournant. */
    private void lullaby(PoseStack pose, MultiBufferSource buffers, float age) {
        ZoanShot fx = new ZoanShot("soul_fx");
        float open = 0.25F + 0.85F * ease(0, 16, age), thin = Mth.clamp(age / 5, 0, 1) * Mth.clamp((78 - age) / 14, 0, 1);
        if (thin > 0.04F) {
            pose.pushPose();
            pose.translate(0, 0.45F, 0);
            pose.mulPose(Axis.XP.rotationDegrees(7 * Mth.sin(age * 0.09F)));
            pose.mulPose(Axis.ZP.rotationDegrees(7 * Mth.cos(age * 0.09F)));
            pose.scale(open, 0.75F * thin, open);
            for (int i = 0; i < 16; i++) {
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(22.5F * i + age * 2.2F));
                fx.draw(pose, 1, buffers, BRIGHT, "portee");
                pose.popPose();
            }
            pose.popPose();
        }
        float facing = entityRenderDispatcher.camera.getYRot() + 180;
        for (int i = 0; i < 18; i++) {
            float born = i * 3.2F, t = (age - born) / 45;
            if (t <= 0 || t >= 1) continue;
            float angle = i * 2.4F + age * 0.04F, r = 0.8F + t * 7.5F;
            pose.pushPose();
            pose.translate(Mth.cos(angle) * r, 1 + 0.5F * Mth.sin(age * 0.2F + i) + t * 1.2F, Mth.sin(angle) * r);
            ZoanShot.face(pose, facing + 16 * Mth.sin(age * 0.15F + i), 0);
            pose.mulPose(Axis.ZP.rotationDegrees(12 * Mth.sin(age * 0.18F + 2 * i)));
            fx.draw(pose, 0.95F * Math.min(1, t * 6) * Math.min(1, (1 - t) * 4), buffers, BRIGHT, "note_" + (i % 3 + 1));
            pose.popPose();
        }
    }

    /** Le titan spectral sort d'un cercle de lumiere, crie, griffe ce qui est pres de lui, puis abat ses deux mains. */
    private static void titan(YomiEntity soul, Vec3 here, PoseStack pose, MultiBufferSource buffers, float age, int light) {
        Vec3 way = Vec3.directionFromRotation(0, soul.getYRot());
        double x = way.x * YomiEntity.PARADE_AHEAD, z = way.z * YomiEntity.PARADE_AHEAD;
        pose.translate(x, soul.value(), z);
        // il regarde son maitre ; pour griffer, il se tourne vers l'ennemi et fond sur lui
        float home = soul.getYRot() + 180, facing = home;
        Vec3 lunge = Vec3.ZERO;
        float turn = ease(YomiEntity.CLAW - 20, YomiEntity.CLAW - 7, age) * (1 - ease(YomiEntity.CLAW + 3, YomiEntity.SLAM - 16, age));
        if (turn > 0) {
            Vec3 foe = soul.anchor().equals(Vec3.ZERO) ? here.add(way.scale(40)) : soul.anchor();
            Vec3 there = new Vec3(foe.x - here.x - x, 0, foe.z - here.z - z);
            facing = home + Mth.wrapDegrees(yaw(there.x, there.z) - home) * turn;
            lunge = there.normalize().scale(Mth.clamp(there.length() - 5.5, 0, 6) * turn);
        }
        pose.pushPose();
        pose.translate(lunge.x, 0, lunge.z);
        ZoanShot.face(pose, facing, 0);
        ZoanShot titan = new ZoanShot("spectral_titan").play("flotte", age, 1);
        float claw = age - (YomiEntity.CLAW - 18), slam = age - (YomiEntity.SLAM - 20), leave = age - (YomiEntity.PARADE_TIME - 12);
        if (age < 30) titan.play("invocation", age, 1);
        else if (claw >= 0 && claw < 30) titan.play("frappe", claw, 1);
        else if (slam >= 0 && slam < 34) titan.play("deferlante", slam, 1);
        else if (leave >= 0) titan.play("part", leave, 1);
        titan.draw(pose, TITAN, buffers, BRIGHT);
        float swipe = age - (YomiEntity.CLAW - 3);
        if (swipe >= 0 && swipe < 10) {
            // de haut a droite vers le bas a gauche, le devant pres du sol
            pose.translate(0, 18 * TITAN / 16, -6 * TITAN / 16);
            pose.mulPose(Axis.ZP.rotationDegrees(20));
            pose.mulPose(Axis.XP.rotationDegrees(-12));
            new ZoanShot("spectral_fx").play("balaie", swipe, 1).draw(pose, TITAN, buffers, BRIGHT, "balayage");
        }
        pose.popPose();
        if (age < 34) new ZoanShot("spectral_fx").play("invoque", age, 1).draw(pose, TITAN, buffers, BRIGHT, CIRCLE);
        float wave = age - YomiEntity.SLAM;
        if (wave >= 0 && wave < 26) surge(pose, buffers, wave, light);
    }

    /** La deferlante : un cercle de flammes s'elargit en soulevant des rochers. */
    private static void surge(PoseStack pose, MultiBufferSource buffers, float t, int light) {
        float left = 1 - Math.min(1, t / 14), spread = 1 - left * left, radius = 2 + 13.5F * spread;
        float high = Math.min(1, t / 2.5F) * (1 - ease(12, 26, t));
        ZoanShot fx = new ZoanShot("spectral_fx").play("flambe", t * 1.3F, 1);
        if (high > 0.04F) {
            // un pan de la vague fait un bloc et demi de large
            float broad = 1.1F + 0.5F * spread;
            int count = Mth.clamp(Math.round(Mth.TWO_PI * radius / (1.38F * broad)), 8, 44);
            for (int i = 0; i < count; i++) {
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(360F * i / count));
                pose.translate(0, -0.1F, -radius);
                pose.scale(broad, broad * high * (0.75F + 0.45F * chance(i)), broad);
                fx.draw(pose, 1, buffers, BRIGHT, "vague");
                pose.popPose();
            }
        }
        for (int i = 0; i < 12; i++) {
            float rise = (0.55F + 0.35F * chance(i)) * t - 0.045F * t * t, far = 3 + 9 * chance(i + 30) + 0.18F * t, a = i * Mth.TWO_PI / 12 + chance(i + 60);
            if (rise < -0.4F) continue;
            pose.pushPose();
            pose.translate(Mth.sin(a) * far, rise, Mth.cos(a) * far);
            pose.mulPose(Axis.YP.rotationDegrees(360 * chance(i + 9) + 14 * t));
            pose.mulPose(Axis.XP.rotationDegrees((chance(i + 19) - 0.5F) * 40 * t));
            fx.draw(pose, 0.9F + 0.6F * chance(i + 40), buffers, light, "roche_" + (i % 4 + 1));
            pose.popPose();
        }
    }

    /** L'ame sortie : le crane dans sa flamme, relie au corps par un long filet. */
    private static void ghost(YomiEntity soul, Vec3 here, float partialTick, PoseStack pose, MultiBufferSource buffers, float age) {
        Minecraft mc = Minecraft.getInstance();
        boolean inside = eyes(soul), mine = mc.player != null && soul.ownerId() == mc.player.getId();
        Vec3 at = mine ? mc.player.getPosition(partialTick) : here;
        float turn = mine ? mc.player.getViewYRot(partialTick) : Mth.rotLerp(partialTick, soul.yRotO, soul.getYRot());
        float tilt = mine ? mc.player.getViewXRot(partialTick) : soul.getXRot(), flow = Mth.lerp(partialTick, soul.flowO, soul.flow);
        pose.translate(at.x - here.x, at.y - here.y, at.z - here.z);
        // le filet part du corps et rejoint le bout de la queue, qui traine derriere quand l'ame file
        Vec3 back = Vec3.directionFromRotation(0, turn).scale(inside ? 0 : -(0.15 + 1.0 * flow));
        Vec3 from = soul.anchor().add(0, 0.3, 0).subtract(at), to = new Vec3(back.x, inside ? 0.6 : 0.1 + 0.75 * flow, back.z), along = to.subtract(from);
        double length = along.length();
        if (length > 0.6) {
            Vec3 side = along.cross(new Vec3(0, 1, 0));
            side = side.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : side.normalize();
            // vu de l'interieur, le filet s'arrete avant les yeux
            double end = inside ? Math.max(0, 1 - 1.6 / length) : 1;
            int links = Mth.clamp((int) Math.ceil(length * end * 2), 2, 48);
            ZoanShot link = new ZoanShot("soul_fx").play("coule", age * 1.4F, 1);
            Vec3 last = null;
            for (int i = 0; i <= links && end > 0; i++) {
                double t = end * i / links, sway = 0.35 * Math.sin(Math.PI * t) * Math.min(1, length / 3);
                Vec3 next = from.add(along.scale(t)).add(side.scale(Math.sin(t * length * 1.6 - age * 0.22) * sway)).add(0, Math.cos(t * length * 1.3 - age * 0.18) * sway * 0.5, 0);
                if (last != null) {
                    Vec3 step = next.subtract(last);
                    float thick = (float) (0.4 + 0.75 * t * t);
                    pose.pushPose();
                    pose.translate(last.x, last.y, last.z);
                    ZoanShot.face(pose, yaw(step.x, step.z), (float) (Mth.atan2(-step.y, step.horizontalDistance()) * Mth.RAD_TO_DEG));
                    pose.scale(thick, thick, (float) step.length() * 2);
                    link.draw(pose, 1, buffers, BRIGHT, "maillon");
                    pose.popPose();
                }
                last = next;
            }
        }
        if (inside) return;
        pose.translate(0, 1.8F, 0);
        ZoanShot.face(pose, turn, 0);
        ZoanShot shot = new ZoanShot("wandering_soul").play("flotte", age, 1).play("file", 0, flow);
        // seule la tete suit le regard de haut en bas
        shot.turns[shot.m.bone("crane")][0] -= 0.7F * tilt;
        shot.draw(pose, 1, buffers, BRIGHT);
    }

    /** Des flammes d'ame qui tournent autour d'un corps. */
    private static void swirl(PoseStack pose, MultiBufferSource buffers, float age, float size, boolean eyes) {
        if (size < 0.05F) return;
        pose.pushPose();
        // par ses propres yeux, elles restent sous le regard
        pose.scale(0.4F + 0.6F * size, size * (eyes ? 0.45F : 1), 0.4F + 0.6F * size);
        new ZoanShot("soul_fx").play("tourbillonne", age, 1).draw(pose, 1, buffers, BRIGHT, "tourbillon");
        pose.popPose();
    }

    /** Le corps reste allonge la ou l'ame l'a quitte. */
    private void body(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.mulPose(Axis.YP.rotationDegrees(180 - soul.getYRot()));
        pose.translate(0, 0.14F, -0.9F);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        pose.scale(-0.9375F, -0.9375F, 0.9375F);
        pose.translate(0, -1.501F, 0);
        HumanoidModel<LivingEntity> model;
        ResourceLocation texture;
        if (ClientState.has(soul.ownerId(), ClientState.SKELETON)) {
            model = bones;
            texture = SkeletonBody.TEXTURE;
        } else {
            UUID who = soul.who();
            var connection = Minecraft.getInstance().getConnection();
            PlayerInfo info = who == null || connection == null ? null : connection.getPlayerInfo(who);
            PlayerSkin skin = info != null ? info.getSkin() : DefaultPlayerSkin.get(who == null ? new UUID(0, 0) : who);
            model = skin.model() == PlayerSkin.Model.SLIM ? slim : wide;
            texture = skin.texture();
        }
        model.young = false;
        model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityTranslucent(texture)), light, OverlayTexture.NO_OVERLAY);
    }

    /** L'ame revient : elle redescend dans le corps au milieu d'un tourbillon, et tout s'illumine. */
    private static void revive(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        boolean eyes = eyes(soul);
        swirl(pose, buffers, age, Math.min(1, age / 6) * Mth.clamp((YomiEntity.REVIVE_TIME - age) / 10, 0, 1), eyes);
        if (eyes) return;
        Entity owner = soul.level().getEntity(soul.ownerId());
        float down = ease(0, 26, age);
        if (age < 27) {
            pose.pushPose();
            pose.translate(0, 3.9F - 2.6F * down, 0);
            ZoanShot.face(pose, (owner instanceof LivingEntity living ? living.yBodyRot : soul.getYRot()) + 360 * down, 0);
            new ZoanShot("wandering_soul").play("flotte", age, 1).draw(pose, Math.min(1, age / 5) * (1.1F - 0.75F * down * down), buffers, BRIGHT);
            pose.popPose();
        } else {
            pose.translate(0, 1.2F, 0);
            new ZoanShot("soul_fx").play("eclate", age - 27, 1).draw(pose, 1.1F, buffers, BRIGHT, "eclat");
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(YomiEntity soul) { return TextureAtlas.LOCATION_BLOCKS; }
}
