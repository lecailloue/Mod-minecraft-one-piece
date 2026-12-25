package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.PteroForm;
import net.lecailloue.onepiece.ShowEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Le corps d'un joueur change en pterosaure (modele fourni "pterosaure des braises") : ses animations se melangent selon qu'il est
 * pose, qu'il marche, plane ou file, et la tete suit le regard.
 */
final class PteroBody {
    private static final Map<Integer, PteroBody> ALL = new HashMap<>();
    /** Le geste en cours a le numero de la forme qui l'annonce ; l'impact, lui, suit le pique tout seul. */
    private static final int NONE = 0, BREATH = PteroForm.BREATH, DIVE = PteroForm.DIVE, IMPACT = 100;

    private int clock, last = PteroForm.PTERO, action, start;
    /** La part d'une grande attaque (PteroWild) dans la pose : elle vient et s'en va en douceur. */
    private float wild, wildO;
    private float air = 1, airO = 1, go, goO, fast, fastO, slope, slopeO, roll, rollO, stride, strideO;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int form = ClientState.ptero(player.getId());
            if (form == PteroForm.HUMAN) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            // les ailes et la rafale depassent de beaucoup la boite du joueur
            player.noCulling = true;
            ALL.computeIfAbsent(player.getId(), id -> new PteroBody()).step(player, form);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
        for (var entity : mc.level.entitiesForRendering()) if (entity instanceof ShowEntity show && show.kind() == ShowEntity.Kind.GRIP) grip(mc, show);
    }

    /** La proie emportee reste dans les serres : le serveur la voit toujours un peu en retard sur les ailes. */
    private static void grip(Minecraft mc, ShowEntity show) {
        if (!(mc.level.getEntity(show.ownerId()) instanceof LivingEntity owner) || !(mc.level.getEntity(show.aux()) instanceof LivingEntity prey) || prey == mc.player || ClientState.ptero(owner.getId()) != PteroForm.CARRY) return;
        double low = 0.3 - prey.getBbHeight();
        prey.setPos(owner.getX(), owner.getY() + low, owner.getZ());
        prey.xo = prey.xOld = owner.xo;
        prey.yo = prey.yOld = owner.yo + low;
        prey.zo = prey.zOld = owner.zo;
        prey.walkAnimation.setSpeed(0.9F);
    }

    private void step(AbstractClientPlayer player, int form) {
        clock++;
        if (form != last) {
            // au bout du pique, l'impact s'enchaine tout seul
            int now = form > PteroForm.PTERO ? form : last == PteroForm.DIVE ? IMPACT : NONE;
            if (now != NONE) {
                action = now;
                start = clock;
            } else if (action == DIVE) action = NONE;
        }
        last = form;
        if (action == BREATH && clock - start > PteroForm.BREATH_TIME || action == IMPACT && clock - start > PteroForm.IMPACT_TIME) action = NONE;
        wildO = wild;
        wild = Mth.clamp(wild + (wild(action) && form == action ? 0.34F : -0.2F), 0, 1);
        if (wild(action) && form != action && wild == 0) action = NONE;

        Vec3 step = player.position().subtract(player.xo, player.yo, player.zo);
        double flat = step.horizontalDistance();
        boolean ground = player.onGround();
        airO = air;
        air = Mth.clamp(air + (ground ? -0.2F : 0.2F), 0, 1);
        goO = go;
        // a l'arret en l'air il se redresse et bat des ailes sur place
        go = Mth.clamp(go + (flat > (ground ? 0.03 : 0.14) || !ground && step.y < -0.5 ? 0.12F : -0.1F), 0, 1);
        fastO = fast;
        fast = Mth.clamp(fast + (!ground && step.length() > 0.75 ? 0.1F : -0.07F), 0, 1);
        slopeO = slope;
        slope = Mth.approach(slope, !ground && flat > 0.14 ? (float) Mth.clamp(Mth.atan2(step.y, flat) * Mth.RAD_TO_DEG, -45, 40) : 0, 4);
        rollO = roll;
        roll = Mth.approach(roll, !ground && go > 0.3F ? Mth.clamp(-2.6F * Mth.wrapDegrees(player.yBodyRot - player.yBodyRotO), -32, 32) : 0, 3.5F);
        strideO = stride;
        // un pas toutes les demi-secondes a l'allure normale
        stride += (float) Mth.clamp(flat / 0.22, 0.4, 2);
    }

    private static boolean wild(int action) { return action > PteroForm.DIVE && action != IMPACT; }

    /** Les gestes des grandes attaques. */
    private static void gesture(ZoanShot s, int action, float since, float act) {
        switch (action) {
            case PteroForm.BLADES -> s.play("lames", since, act);
            case PteroForm.GRAB -> s.play("fond", since, act);
            case PteroForm.CARRY -> {
                float mix = VenomBits.smooth(since / 4);
                s.play("fond", since + 10, act * (1 - mix)).play("porte", since, act * mix);
            }
            case PteroForm.EMBERS -> s.play("hover", since * 1.8F, act);
            case PteroForm.CRY -> s.play("crie", since, act);
            default -> s.play("abat", since, act);
        }
    }

    /** Dessine la creature aux pieds du joueur ; avec "eyes", seulement ce que le joueur voit de ses propres yeux : le feu. */
    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, boolean eyes) {
        PteroBody b = ALL.get(player.getId());
        if (b == null) return;
        float now = b.clock + partialTick, age = ClientState.zoanAge(player.getId()) + partialTick, since = b.clock - b.start + partialTick;
        // la transformation, puis l'attaque, puis l'allure : le total fait toujours un, sinon les effets caches se verraient
        float birth = 1 - VenomBits.smooth((age - PteroForm.FORMED + 5) / 5);
        float act = b.action == BREATH ? VenomBits.smooth(since / 4) * VenomBits.smooth((PteroForm.BREATH_TIME - since) / 6) : b.action == DIVE ? VenomBits.smooth(since / 3)
                : b.action == IMPACT ? VenomBits.smooth((PteroForm.IMPACT_TIME - since) / 4) : wild(b.action) ? VenomBits.smooth(Mth.lerp(partialTick, b.wildO, b.wild)) : 0;
        act *= 1 - birth;
        float base = 1 - birth - act, air = Mth.lerp(partialTick, b.airO, b.air), go = VenomBits.smooth(Mth.lerp(partialTick, b.goO, b.go)), fast = VenomBits.smooth(Mth.lerp(partialTick, b.fastO, b.fast));
        ZoanShot s = new ZoanShot("pterosaur").play("stand", now, base * (1 - air) * (1 - go)).play("walk", Mth.lerp(partialTick, b.strideO, b.stride), base * (1 - air) * go)
                .play("hover", now, base * air * (1 - go)).play("fly", now, base * air * go * (1 - fast)).play("fly_fast", now, base * air * go * fast)
                .play("transform", age, birth);
        if (wild(b.action)) gesture(s, b.action, since, act);
        else s.play(b.action == BREATH ? "fire_breath" : b.action == DIVE ? "dive" : "dive_impact", since, act);

        boolean falling = b.action == DIVE || b.action == IMPACT;
        float head = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot), xRot = Mth.lerp(partialTick, player.xRotO, player.getXRot());
        // pour attaquer, tout le corps se tourne vers ce qu'il vise
        float yaw = Mth.rotLerp(act, Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), head);
        float tilt = Mth.lerp(partialTick, b.slopeO, b.slope) * base, bank = Mth.lerp(partialTick, b.rollO, b.roll) * (falling ? base : 1 - birth);
        // la rafale du modele part sept degres sous l'horizon
        float free = falling ? base : 1 - birth, turn = Mth.clamp(Mth.wrapDegrees(head - yaw), -65, 65) * free, aim = Mth.clamp(-xRot - tilt + (b.action == BREATH ? 7 * act : 0), -65, 65) * free;
        float peck = Mth.sin(player.getAttackAnim(partialTick) * Mth.PI) * base;
        String[] neck = {"cou_1", "cou_2", "tete"};
        float[] turned = {0.25F, 0.3F, 0.45F}, raised = {0.2F, 0.3F, 0.5F}, struck = {-24, 6, -20};
        for (int i = 0; i < 3; i++) {
            float[] bone = s.turns[s.m.bone(neck[i])];
            bone[0] += aim * raised[i] + struck[i] * peck;
            bone[1] -= turn * turned[i];
        }
        s.turns[s.m.bone("machoire")][0] -= 16 * peck;

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        if (player.deathTime > 0) pose.mulPose(Axis.ZP.rotationDegrees(85 * Math.min(1, (player.deathTime + partialTick) / 16F)));
        pose.translate(0, 1.9F, 0);
        pose.mulPose(Axis.ZP.rotationDegrees(bank));
        pose.mulPose(Axis.XP.rotationDegrees(tilt));
        pose.translate(0, -1.9F, 0);
        if (eyes) {
            s.draw(pose, 1, buffers, light, "tourbillon");
            // de ses propres yeux, la rafale serait vue dans l'axe : elle part du bas de l'ecran, et finit toujours la ou il regarde
            float far = 10, y = player.getEyeHeight() - far * Mth.sin(xRot * Mth.DEG_TO_RAD), z = -far * Mth.cos(xRot * Mth.DEG_TO_RAD);
            pose.translate(0, y, z);
            pose.mulPose(Axis.XP.rotationDegrees(8));
            pose.translate(0, -y, -z);
            s.draw(pose, 1, buffers, light, "gueule");
        } else s.draw(pose, 1, buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0));
        pose.popPose();
    }

    /** A la premiere personne, on voit quand meme le tourbillon et sa propre rafale. */
    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player
                || !mc.options.getCameraType().isFirstPerson() || ClientState.ptero(mc.player.getId()) == PteroForm.HUMAN) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        Vec3 at = mc.player.getPosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        draw(mc.player, partial, pose, buffers, Glow.light(), true);
        pose.popPose();
        buffers.endBatch(RenderType.entityCutoutNoCull(ZoanModel.of("pterosaur").texture));
    }

    /** Vu de derriere (ou de devant), on regarde la creature d'un peu plus haut : son dos ne cache plus la vue. */
    static void camera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.getCameraEntity() != mc.player || mc.options.getCameraType().isFirstPerson() || ClientState.ptero(mc.player.getId()) == PteroForm.HUMAN) return;
        float up = 9 * VenomBits.smooth((ClientState.zoanAge(mc.player.getId()) + (float) event.getPartialTick() - PteroForm.BORN) / 12F);
        event.setPitch(Mth.clamp(event.getPitch() + (mc.options.getCameraType().isMirrored() ? -up : up), -90, 90));
    }

    private PteroBody() {}
}
