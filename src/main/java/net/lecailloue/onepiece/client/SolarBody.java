package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.SolarForm;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Le corps d'un joueur change en titan solaire (modele de tools/voxel/titan.py) : il marche ou court a grandes foulees, la tete suit
 * le regard, et le bras gauche vise ce que regarde le joueur quand il attaque.
 */
final class SolarBody {
    private static final Map<Integer, SolarBody> ALL = new HashMap<>();
    private static final String MODEL = "solar_titan";
    /** Les lumieres du modele : au repos, elles sont rangees, minuscules, a l'interieur du corps. */
    private static final String[] LIGHTS = {"paume_feu_right", "paume_feu_left", "halo", "onde", "poing_feu", "dome", "colonne", "spirale", "spirale_eclats"};
    /** Celles qui se voient a la premiere personne, autour de soi. */
    private static final String[] GROUND = {"onde", "dome", "colonne", "spirale", "spirale_eclats"};
    /** Une boucle de marche ou de course, en blocs et en ticks. */
    private static final float WALK = 2.7F, WALK_TIME = 40, RUN = 5.6F, RUN_TIME = 24;
    /** Un simple coup de poing : la frappe du modele, sans sa lumiere et plus vite. */
    private static final float BLOW_SPEED = 1.7F, BLOW_FROM = 6, BLOW_TIME = (SolarForm.PUNCH_TIME - BLOW_FROM) / BLOW_SPEED;
    /** L'onde de choc du jeu va plus loin que celle du modele. */
    private static final float WIDER = (float) SolarForm.RING / 6.75F;

    private int clock, last = SolarForm.TITAN, action, start, opened = -1000, blow = 1000;
    private float go, goO, run, runO, stride, strideO, swing;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int form = ClientState.solar(player.getId());
            if (form == SolarForm.HUMAN) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            // les cercles et le dome depassent de beaucoup la boite du joueur
            player.noCulling = true;
            ALL.computeIfAbsent(player.getId(), id -> new SolarBody()).step(player, form);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private static int length(int action) {
        return switch (action) {
            case SolarForm.PALM -> SolarForm.PALM_TIME;
            case SolarForm.WAVE -> SolarForm.WAVE_TIME;
            case SolarForm.PUNCH -> SolarForm.PUNCH_TIME;
            default -> SolarForm.CLOSED + SolarForm.HELD;
        };
    }

    private void step(AbstractClientPlayer player, int form) {
        clock++;
        blow++;
        if (form != last) {
            if (last == SolarForm.GUARD) opened = clock;
            if (form != SolarForm.TITAN) {
                action = form;
                start = clock;
            } else if (action == SolarForm.GUARD) action = 0;
        }
        last = form;
        if (action != 0 && action != SolarForm.GUARD && clock - start > length(action)) action = 0;
        // un coup donne : le bras va jusqu'au bout avant d'en donner un autre
        float hand = player.getAttackAnim(1);
        if (hand > 0 && (swing == 0 || hand < swing) && blow > BLOW_TIME * 0.55F && action == 0) blow = 0;
        swing = hand;

        double x = player.getX() - player.xo, z = player.getZ() - player.zo;
        float flat = (float) Math.sqrt(x * x + z * z);
        boolean ground = player.onGround();
        goO = go;
        go = Mth.clamp(go + (flat > 0.03F && ground ? 0.14F : -0.12F), 0, 1);
        runO = run;
        run = Mth.clamp(run + (flat > 0.14F ? 0.12F : -0.1F), 0, 1);
        strideO = stride;
        stride += flat / Mth.lerp(run, WALK, RUN);
        // ses pas font trembler le sol
        if (go > 0.4F && ground && Mth.floor(stride * 2) != Mth.floor(strideO * 2)) foot(player, Mth.floor(stride * 2) % 2 == 0 ? 1 : -1);
    }

    private void foot(AbstractClientPlayer player, int side) {
        Vec3 right = Vec3.directionFromRotation(0, player.yBodyRot + 90).scale(1.35 * side), front = Vec3.directionFromRotation(0, player.yBodyRot).scale(0.9);
        double x = player.getX() + right.x + front.x, z = player.getZ() + right.z + front.z;
        player.level().playLocalSound(x, player.getY(), z, SoundEvents.IRON_GOLEM_STEP, SoundSource.PLAYERS, 0.9F + 0.5F * run, 0.45F + 0.05F * side, false);
        BlockState state = player.level().getBlockState(BlockPos.containing(x, player.getY() - 0.3, z));
        if (state.isAir()) return;
        for (int i = 0; i < 14; i++) {
            double a = player.getRandom().nextDouble() * Math.PI * 2;
            player.level().addParticle(new BlockParticleOption(ParticleTypes.BLOCK, state), x + Math.cos(a) * 1.1, player.getY() + 0.1, z + Math.sin(a) * 1.4, Math.cos(a) * 0.12, 0.12, Math.sin(a) * 0.12);
        }
    }

    private static float smooth(float x) { return VenomBits.smooth(x); }

    /** Dessine le titan aux pieds du joueur ; avec "eyes", seulement ce que le joueur voit de ses propres yeux. */
    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, boolean eyes) {
        SolarBody b = ALL.get(player.getId());
        if (b == null) return;
        float now = b.clock + partialTick, age = ClientState.zoanAge(player.getId()) + partialTick, since = now - b.start, freed = now - b.opened, blow = b.blow + partialTick;
        // la transformation, l'attaque, le dome qui s'ouvre, le simple coup de poing, puis l'allure : le total fait toujours un
        float left = 1 - smooth((age - SolarForm.FORMED + 5) / 5), birth = left;
        left = 1 - left;
        float act = b.action == 0 ? 0 : left * smooth(since / 3) * (b.action == SolarForm.GUARD ? 1 : smooth((length(b.action) - since) / 5));
        left -= act;
        float open = freed < SolarForm.OPENING ? left * smooth((SolarForm.OPENING - freed) / 4) : 0;
        left -= open;
        float fist = blow < BLOW_TIME && b.action == 0 ? left * 0.95F * smooth(blow / 2) * smooth((BLOW_TIME - blow) / 6) : 0;
        left -= fist;
        float go = smooth(Mth.lerp(partialTick, b.goO, b.go)), run = smooth(Mth.lerp(partialTick, b.runO, b.run)), stride = Mth.lerp(partialTick, b.strideO, b.stride);

        ZoanShot s = new ZoanShot(MODEL).play("transform", age, birth).play("idle", now, left * (1 - go)).play("walk", stride * WALK_TIME, left * go * (1 - run)).play("run", stride * RUN_TIME, left * go * run)
                .play("golden_guard", 55 + freed, open).play("solar_punch", BLOW_FROM + blow * BLOW_SPEED, fist);
        switch (b.action) {
            case SolarForm.PALM -> s.play("sun_palm", since, act);
            case SolarForm.WAVE -> s.play("shockwave", since, act);
            case SolarForm.PUNCH -> s.play("solar_punch", since, act);
            case SolarForm.GUARD -> {
                float held = smooth((since - SolarForm.CLOSED + 4) / 4);
                s.play("golden_guard", since, act * (1 - held)).play("guard_loop", since, act * held);
            }
            default -> { }
        }
        if (b.action != SolarForm.PUNCH) {
            s.size[s.m.bone("poing_feu")][0] = 0;
            float[] arm = s.size[s.m.bone("avant_bras_left")];
            arm[0] = arm[1] = arm[2] = 1;
        }
        for (String name : LIGHTS) {
            float[] size = s.size[s.m.bone(name)];
            if (size[0] < 1.5F) size[0] = 0;
        }
        float[] ring = s.size[s.m.bone("onde")];
        ring[0] *= WIDER;
        ring[2] *= WIDER;

        float head = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot), xRot = Mth.lerp(partialTick, player.xRotO, player.getXRot());
        // pour frapper, tout le corps se tourne vers ce qu'il vise
        float yaw = Mth.rotLerp(Math.min(1, act + fist), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), head);
        float turn = Mth.clamp(Mth.wrapDegrees(head - yaw), -60, 60) * (1 - birth), nod = Mth.clamp(-xRot, -55, 45) * (1 - birth);
        float aim = eyes ? 0 : Mth.clamp(-xRot, -62, 40) * (b.action == SolarForm.PALM || b.action == SolarForm.PUNCH ? act : fist);
        turn(s, "cou", nod * 0.3F, turn * 0.4F);
        turn(s, "tete", nod * 0.45F, turn * 0.6F);
        turn(s, "poitrine", aim * 0.14F, 0);
        turn(s, "epaule_left", aim * 0.86F, 0);

        pose.pushPose();
        if (eyes) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
            s.draw(pose, 1, buffers, light, GROUND);
            pose.popPose();
            // son bras gauche est accroche au regard : la paume et le poing restent bien en vue
            if (act > 0 && (b.action == SolarForm.PALM || b.action == SolarForm.PUNCH)) {
                boolean palm = b.action == SolarForm.PALM;
                float high = player.getEyeHeight();
                pose.translate(0, high, 0);
                pose.mulPose(Axis.YP.rotationDegrees(180F - head));
                pose.mulPose(Axis.XP.rotationDegrees(-xRot));
                // il vient du bas de l'ecran, et la main reste a sa place
                float x = palm ? -2.6F : 0, y = -0.6F, z = palm ? -5.2F : -8;
                pose.translate(x, y, z);
                pose.mulPose(Axis.XP.rotationDegrees(palm ? 18 : 20));
                pose.mulPose(Axis.YP.rotationDegrees(palm ? -8 : -16));
                pose.translate(-x, -y, -z);
                pose.translate(palm ? 1.2F : 0.8F, (palm ? 0.3F : 0.5F) - high, palm ? -2.6F : -1.6F);
                s.draw(pose, 1, buffers, light, "bras_left");
            }
        } else {
            // accroupi, le jeu enfonce le corps d'un homme ; pas celui d'un titan
            if (player.isCrouching()) pose.translate(0, player.getScale() * 2 / 16F, 0);
            pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
            if (player.deathTime > 0) pose.mulPose(Axis.XP.rotationDegrees(88 * Math.min(1, (player.deathTime + partialTick) / 18F)));
            s.draw(pose, 1, buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0));
        }
        pose.popPose();
    }

    /** Leve (degres positifs) et tourne un os, en plus de son animation. */
    private static void turn(ZoanShot s, String bone, float up, float side) {
        float[] t = s.turns[s.m.bone(bone)];
        t[0] += up;
        t[1] -= side;
    }

    /** A la premiere personne, on voit les cercles, le dome, et son propre bras qui frappe. */
    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player
                || !mc.options.getCameraType().isFirstPerson() || ClientState.solar(mc.player.getId()) == SolarForm.HUMAN) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        Vec3 at = mc.player.getPosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        draw(mc.player, partial, pose, buffers, LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition())), true);
        pose.popPose();
        buffers.endBatch(RenderType.entityCutoutNoCull(ZoanModel.of(MODEL).texture));
    }

    /** Vu de derriere (ou de devant), on regarde le titan d'un peu plus haut : son dos ne cache plus la vue. */
    static void camera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.getCameraEntity() != mc.player || mc.options.getCameraType().isFirstPerson() || ClientState.solar(mc.player.getId()) == SolarForm.HUMAN) return;
        float up = 8 * smooth((ClientState.zoanAge(mc.player.getId()) + (float) event.getPartialTick() - SolarForm.GROW) / 14F);
        event.setPitch(Mth.clamp(event.getPitch() + (mc.options.getCameraType().isMirrored() ? -up : up), -90, 90));
    }

    private SolarBody() {}
}
