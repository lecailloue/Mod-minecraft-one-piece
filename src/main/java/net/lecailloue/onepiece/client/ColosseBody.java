package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.GearForm;
import net.lecailloue.onepiece.GearForm.Pose;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/**
 * Le corps de la troisieme forme du caoutchouc : le Colosse elastique, au skin de chaque joueur (voir ColosseSkin). Le serveur dit quel geste
 * il fait (GearForm.Pose) ; le reste du temps il se tient, marche, court, se met en garde quand on s'accroupit, et garde la pose du bond en l'air.
 * On joue toujours une animation : ce sont elles qui rangent les effets et les bras de chair.
 */
final class ColosseBody {
    static final String MODEL = "colosse";
    private static final Map<Integer, ColosseBody> ALL = new HashMap<>();
    /** Une boucle de marche ou de course, en blocs et en ticks. */
    private static final float WALK = 2.9F, WALK_TIME = 20, RUN = 4, RUN_TIME = 14;
    /** On passe d'un geste a l'autre en trois ticks. */
    private static final float BLEND = 3;
    /** Dans "ground_slam", les poings restent leves jusque-la ; dans "compressed_punch", le bras est arme jusque-la. */
    private static final float RAISED = 9.8F, ARMED = 11;
    /** Le corps redevient chair : la transformation a l'envers, quatre fois plus vite. */
    private static final int REVERTS = 9;
    /** Un geste sans fin s'arrete quand meme : son arret a pu se perdre si le joueur etait trop loin. */
    private static final int LONGEST = 120;
    /** Un simple coup de poing : la frappe du modele, plus vite. */
    private static final float BLOW_FROM = 9.5F, BLOW_SPEED = 1.7F, BLOW_TIME = 9;

    private Pose pose = Pose.REST, before;
    private int clock, at, beforeAt, air, blow = 1000, cut = -1000000;
    private float go, goO, run, runO, stride, strideO, facing, facingO, swing, spin;
    /** Jusqu'ou part le coup de poing, en blocs depuis ses yeux. */
    private float far;

    /** Des la premiere image, il fait deja le bon geste. */
    private ColosseBody(AbstractClientPlayer player) { choose(player, ClientState.gear(player.getId()), 0); }

    // ------------------------------------------------------------------ a chaque tick

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            if (!ALL.isEmpty()) ALL.clear();
            ColosseSkin.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int gear = ClientState.gear(player.getId());
            ColosseBody b = ALL.get(player.getId());
            if (gear > 1 || gear == 0 && (b == null || b.pose == Pose.REVERT && b.clock - b.at >= REVERTS)) {
                if (b != null) {
                    ALL.remove(player.getId());
                    player.noCulling = false;
                }
                continue;
            }
            // ses poings vont a plus de quatre blocs de lui
            player.noCulling = true;
            ALL.computeIfAbsent(player.getId(), id -> new ColosseBody(player)).step(player, gear);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private void step(AbstractClientPlayer player, int gear) {
        clock++;
        blow++;
        air = player.onGround() || player.isInWater() || player.isPassenger() || player.onClimbable() ? 0 : air + 1;
        double x = player.getX() - player.xo, z = player.getZ() - player.zo;
        float flat = (float) Math.sqrt(x * x + z * z);
        choose(player, gear, flat);

        facingO = facing;
        facing = Mth.clamp(facing + (faces() || blow < BLOW_TIME ? 0.34F : -0.2F), 0, 1);
        // un coup donne : le bras va presque jusqu'au bout avant d'en donner un autre
        float hand = player.getAttackAnim(1);
        if (hand > 0 && (swing == 0 || hand < swing) && blow > BLOW_TIME * 0.6F && free()) {
            blow = 0;
            far = player.getMainHandItem().isEmpty() ? SurgeBody.aimed(player, 0) : 0;
        }
        swing = hand;

        goO = go;
        go = Mth.clamp(go + (flat > 0.02F && air < 3 ? 0.25F : -0.25F), 0, 1);
        runO = run;
        run = Mth.clamp(run + (player.isSprinting() || flat > 0.27F ? 0.2F : -0.2F), 0, 1);
        strideO = stride;
        // en reculant, les pas se font a l'envers
        Vec3 front = Vec3.directionFromRotation(0, player.yBodyRot);
        stride += (x * front.x + z * front.z < -0.01 ? -flat : flat) / Mth.lerp(run, WALK, RUN);
    }

    /** A partir de quand un geste peut s'arreter si le joueur se remet a marcher. */
    private static int early(Pose pose) {
        return switch (pose) {
            case TRANSFORM -> GearForm.CHANGE;
            case IMPACT -> 12;
            case PUNCH -> 8;
            default -> LONGEST;
        };
    }

    private void choose(AbstractClientPlayer player, int gear, float flat) {
        Pose sent = ClientState.gearPose(player.getId()), want;
        int age = ClientState.gearPoseAge(player.getId());
        if (sent != Pose.REST && age >= early(sent) && flat > 0.08F) cut = clock - age;
        if (gear == 0) want = Pose.REVERT;
        else if (sent != Pose.REST && age < (sent.time > 0 ? sent.time : LONGEST) && Math.abs(clock - age - cut) > 1) want = sent;
        else want = air > 5 ? Pose.AIR : player.isCrouching() && player.onGround() ? Pose.GUARD : Pose.REST;
        boolean told = want == sent && want != Pose.REST;
        if (want == pose && !(told && clock - age > at + 1)) return;
        // il vient d'apparaitre : rien a fondre
        before = clock > 1 ? pose : null;
        beforeAt = at;
        pose = want;
        at = told ? clock - age : clock;
        if (pose == Pose.SPIN) spin = player.yHeadRot;
    }

    /** Il ne fait rien de special : un simple coup de poing peut partir. */
    private boolean free() { return pose == Pose.REST || pose == Pose.AIR || pose == Pose.GUARD; }

    /** Pour ces gestes, tout le corps se tourne vers ce qu'on regarde. */
    private boolean faces() { return pose == Pose.CHARGE || pose == Pose.PUNCH || pose == Pose.BARRAGE || pose == Pose.GUARD || pose == Pose.SLAM || pose == Pose.IMPACT; }

    // ------------------------------------------------------------------ les gestes

    static boolean shown(AbstractClientPlayer player) {
        return ClientState.gear(player.getId()) == 1 || ClientState.gear(player.getId()) == 0 && ALL.containsKey(player.getId());
    }

    /** Un poing arme qui se detend, des poings leves qui retombent : ce sont les memes animations qui continuent. */
    private float fade(float now) {
        if (before == null || pose == Pose.PUNCH && before == Pose.CHARGE || pose == Pose.IMPACT && before == Pose.SLAM) return 1;
        return VenomBits.smooth((now - at) / BLEND);
    }

    private float hit(float partialTick) {
        float t = blow + partialTick;
        return free() && t < BLOW_TIME ? 0.95F * VenomBits.smooth(t / 1.5F) * VenomBits.smooth((BLOW_TIME - t) / 4) : 0;
    }

    private ZoanShot shot(AbstractClientPlayer player, float partialTick) {
        float now = clock + partialTick, k = fade(now), hit = hit(partialTick);
        ZoanShot s = new ZoanShot(MODEL).dress(ColosseSkin.of(player));
        play(s, pose, now - at, k * (1 - hit), partialTick);
        if (k < 1) play(s, before, now - beforeAt, (1 - k) * (1 - hit), partialTick);
        if (hit > 0) {
            s.play("compressed_punch", BLOW_FROM + (blow + partialTick) * BLOW_SPEED, hit);
            // les ondes de choc sont pour les vraies attaques
            s.size[s.m.bone("fx")][0] = 0;
        }
        if (pose == Pose.SPIN) {
            // la jambe qui fait le tour est dessinee a part (GearShow.kick) ; il se penche en arriere, sur son autre pied
            s.size[s.m.bone("jambe_right")][0] = 0;
            turn(s, "corps", 24 * k, 0);
            turn(s, "jambe_left", -10 * k, 0);
        }
        return s;
    }

    private void play(ZoanShot s, Pose what, float t, float weight, float partialTick) {
        switch (what) {
            case TRANSFORM -> s.play("transform", t, weight);
            case REVERT -> s.play("transform", 36 - 4 * t, weight);
            case LEAP -> s.play("leap", t, weight);
            case AIR, SPIN -> s.play("leap", 28, weight);
            case SLAM -> s.play("ground_slam", Math.min(t, RAISED), weight);
            case IMPACT -> s.play("ground_slam", t < 2 ? RAISED + 1.3F * t : RAISED + 0.6F + t, weight);
            // arme, il tremble de tout son ressort
            case CHARGE -> s.play("compressed_punch", t < ARMED ? t : ARMED - 2 + Math.abs((t - ARMED) % 4 - 2), weight);
            case PUNCH -> s.play("compressed_punch", ARMED + t, weight);
            case BARRAGE -> s.play("barrage", t, weight);
            case DODGE -> s.play("air_dodge", t, weight);
            // en l'air : il se ramasse a peine, puis se detend
            case HOP -> s.play("leap", t < 3 ? 4 + t : Math.min(28, 7 + (t - 3) * 2.4F), weight);
            case GUARD -> s.play("guard", t, weight);
            default -> {
                float walks = VenomBits.smooth(Mth.lerp(partialTick, goO, go)), runs = VenomBits.smooth(Mth.lerp(partialTick, runO, run)), step = Mth.lerp(partialTick, strideO, stride);
                s.play("idle", clock + partialTick, weight * (1 - walks)).play("walk", Mth.positiveModulo(step, 1) * WALK_TIME, weight * walks * (1 - runs))
                        .play("run", Mth.positiveModulo(step, 1) * RUN_TIME, weight * walks * runs);
            }
        }
    }

    private float yaw(AbstractClientPlayer player, float partialTick) {
        if (pose == Pose.SPIN) return spin + GearForm.swept(clock + partialTick - at);
        return Mth.rotLerp(Mth.lerp(partialTick, facingO, facing), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot));
    }

    /** Leve (degres positifs) et tourne un os, en plus de son animation. */
    private static void turn(ZoanShot s, String bone, float up, float side) {
        float[] t = s.turns[s.m.bone(bone)];
        t[0] += up;
        t[1] -= side;
    }

    private static boolean punches(Pose pose) { return pose == Pose.CHARGE || pose == Pose.PUNCH || pose == Pose.BARRAGE; }

    /** Le buste et ses ondes de choc visent ce qu'il regarde, la tete suit le regard. */
    private void aim(ZoanShot s, AbstractClientPlayer player, float yaw, float partialTick) {
        float up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        float k = fade(clock + partialTick), aim = Mth.clamp(up, -45, 45) * 0.8F * Math.max((punches(pose) ? k : 0) + (punches(before) ? 1 - k : 0), hit(partialTick));
        turn(s, "torse", aim, 0);
        turn(s, "fx", aim, 0);
        float still = pose == Pose.TRANSFORM || pose == Pose.REVERT ? 0.4F : 1;
        turn(s, "tete", (Mth.clamp(up, -55, 50) * 0.85F - aim) * still, Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot) - yaw), -65, 65) * (pose == Pose.SPIN ? 0 : still));
    }

    /** En pixels : de son epaule droite au bout du poing ferme, du bord de l'epaule au coude (et de ce bord a l'articulation), puis du coude au poignet. */
    private static final float ARM = 29, UPPER = 13.3F, BACK = 5.2F, LOWER = 10;

    /** Ce qu'il frappe est plus loin que son bras : le cristal s'allonge tout droit jusque-la, le poing au bout. */
    private void stretch(ZoanShot s, AbstractClientPlayer player, float yaw, float partialTick) {
        float weight = VenomBits.smooth((hit(partialTick) - 0.25F) / 0.6F), scale = player.getScale();
        if (far <= 0 || weight <= 0) return;
        // de l'epaule a ce qu'il vise, dans le repere du modele
        Vector3f way = player.getEyePosition(partialTick).subtract(player.getPosition(partialTick)).add(player.getViewVector(partialTick).scale(far)).toVector3f();
        new Quaternionf().rotationY((yaw - 180F) * Mth.DEG_TO_RAD).transform(way).sub(s.where("torse", 10.5F, 24.9F, 0, scale)).mul(16 / scale);
        float by = (way.length() - ARM) * weight / (UPPER + LOWER);
        if (by <= 0) return;
        // la meme direction, dans le repere du torse, le dessus du poing vers le haut
        Vector3f o = s.where("torse", 0, 0, 0, 16);
        Vector3f x = new Vector3f(s.where("torse", 1, 0, 0, 16).sub(o).dot(way), s.where("torse", 0, 1, 0, 16).sub(o).dot(way), s.where("torse", 0, 0, 1, 16).sub(o).dot(way)).normalize();
        Vector3f up = Math.abs(x.y) > 0.98F ? new Vector3f(0, 0, 1) : new Vector3f(0, 1, 0), y = new Vector3f(x).mul(-x.dot(up)).add(up).normalize(), z = new Vector3f(x).cross(y);
        s.hold("bras_right", new Quaternionf().setFromNormalized(new Matrix3f(x, y, z)), weight).hold("avant_bras_right", new Quaternionf(), weight).hold("main_right", new Quaternionf(), weight);
        // les deux morceaux restent emboites au coude, et le bord de l'epaule ne bouge pas
        s.move[s.m.bone("cristal_bras_right")][0] += BACK * by;
        lengthen(s, "cristal_bras_right", "avant_bras_right", UPPER * by, by);
        lengthen(s, "cristal_avant_bras_right", "main_right", LOWER * by, by);
    }

    /** Allonge un morceau du bras (le long de X) depuis son articulation, et pousse ce qui le suit. */
    private static void lengthen(ZoanShot s, String part, String next, float push, float by) {
        s.size[s.m.bone(part)][0] *= 1 + by;
        s.move[s.m.bone(next)][0] += push;
    }

    // ------------------------------------------------------------------ vu par les autres

    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ColosseBody b = ALL.computeIfAbsent(player.getId(), id -> new ColosseBody(player));
        float yaw = b.yaw(player, partialTick);
        ZoanShot s = b.shot(player, partialTick);
        b.aim(s, player, yaw, partialTick);
        b.stretch(s, player, yaw, partialTick);
        pose.pushPose();
        // le jeu enfonce un joueur accroupi de deux pixels ; ici la garde a deja sa hauteur
        if (player.isCrouching()) pose.translate(0, player.getScale() / 8, 0);
        ZoanShot.face(pose, yaw, 0);
        // a plat ventre dans l'eau, il nage tete en avant
        float swim = player.getSwimAmount(partialTick);
        if (swim > 0) {
            pose.translate(0, 0.35F * swim, 1.1F * swim);
            pose.mulPose(Axis.XP.rotationDegrees((-90 - (player.isInWater() ? player.getViewXRot(partialTick) : 0)) * swim));
        }
        s.draw(pose, player.getScale(), buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0));
        pose.popPose();
        NamePlate.draw(player, pose, buffers, light);
    }

    /** Ou est son poing droit, par rapport a ses pieds ; null s'il n'a pas ce corps. */
    static Vector3f fist(AbstractClientPlayer player, float partialTick) {
        ColosseBody b = ALL.get(player.getId());
        if (b == null) return null;
        float yaw = b.yaw(player, partialTick);
        ZoanShot s = b.shot(player, partialTick);
        b.aim(s, player, yaw, partialTick);
        return new Quaternionf().rotationY((180F - yaw) * Mth.DEG_TO_RAD).transform(s.where("main_right", 33, 24.9F, 0, player.getScale()));
    }

    // ------------------------------------------------------------------ par ses propres yeux

    /** L'avant-bras de cristal, dans le repere d'un bras du joueur qui pend. */
    static void arm(PoseStack pose, MultiBufferSource buffers, int light, boolean right, AbstractClientPlayer player) {
        String side = right ? "_right" : "_left";
        ZoanShot s = new ZoanShot(MODEL).play("idle", 0, 1).dress(ColosseSkin.of(player));
        // les doigts restent fermes, mais le bras est tout droit
        for (String bone : new String[]{"corps", "torse", "bras" + side, "avant_bras" + side, "main" + side})
            for (float[][] channel : new float[][][]{s.turns, s.move}) java.util.Arrays.fill(channel[s.m.bone(bone)], 0);
        pose.pushPose();
        pose.mulPose(Axis.ZP.rotationDegrees(right ? 90 : -90));
        pose.scale(0.58F, 0.58F, 0.58F);
        pose.translate((right ? -20 : 20) / 16F, -24.9F / 16, 0);
        s.draw(pose, 1, buffers, light, "avant_bras" + side);
        pose.popPose();
    }

    /** De combien ses epaules sont plus bas que ses yeux pendant ce geste ; 0 : on ne voit que l'avant-bras, comme une main ordinaire. */
    private static float drop(Pose pose) {
        return switch (pose) {
            case TRANSFORM -> 0.34F;
            case CHARGE, PUNCH -> 0.55F;
            case BARRAGE -> 0.7F;
            case LEAP, SLAM, IMPACT -> 0.2F;
            case GUARD -> 0.3F;
            default -> 0;
        };
    }

    /** Vrai quand ses deux bras sont dessines devant ses yeux (voir eyes) : la main ordinaire s'efface. */
    static boolean busy(AbstractClientPlayer player) {
        ColosseBody b = ALL.get(player.getId());
        return b != null && ClientState.gear(player.getId()) == 1 && drop(b.pose) > 0;
    }

    /** Pendant qu'il se transforme, il tient ses bras croises devant lui : on les voit gonfler, puis devenir de cristal. */
    private static void watch(ZoanShot s) {
        ZoanShot held = new ZoanShot(MODEL).play("guard", 30, 1);
        for (int i = 0; i < s.m.name.length; i++) {
            String n = s.m.name[i];
            if (n.startsWith("peau") || n.startsWith("cristal") || !n.contains("bras") && !n.contains("main") && !n.contains("doigt") && !n.contains("phalange") && !n.contains("pouce") && !n.equals("corps") && !n.equals("torse")) continue;
            s.turns[i] = held.turns[i];
            s.move[i] = held.move[i];
        }
    }

    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player
                || !mc.options.getCameraType().isFirstPerson() || mc.options.hideGui || mc.player.isInvisible() || !busy(mc.player)) return;
        ColosseBody b = ALL.get(mc.player.getId());
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true), tall = mc.player.getScale();
        ZoanShot s = b.shot(mc.player, partial);
        if (b.pose == Pose.TRANSFORM) watch(s);
        Vec3 eye = mc.player.getEyePosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        pose.pushPose();
        pose.translate(eye.x, eye.y, eye.z);
        ZoanShot.face(pose, mc.player.getViewYRot(partial), mc.player.getViewXRot(partial));
        pose.translate(0, (-drop(b.pose) - 24.9F / 16) * tall, 0.08F * tall);
        s.draw(pose, tall, buffers, LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition())), "bras_right", "bras_left", "fx");
        pose.popPose();
        buffers.endLastBatch();
    }

}
