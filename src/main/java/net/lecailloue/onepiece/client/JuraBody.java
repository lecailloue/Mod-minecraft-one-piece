package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.JuraForm;
import net.lecailloue.onepiece.JuraWild;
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

import java.util.HashMap;
import java.util.Map;

/**
 * Le corps d'un joueur change en predateur jurassique (modeles de tools/voxel/predateur*.py) : le tourbillon de pixels, l'hybride de
 * lumiere, puis la bete, qui marche, court, mord, fouette de la queue et charge. La tete suit le regard.
 */
final class JuraBody {
    private static final Map<Integer, JuraBody> ALL = new HashMap<>();
    private static final String MODEL = "jurassic_beast", EFFECTS = "jurassic_fx", HYBRID = "jurassic_hybrid", ROOT = "predateur";
    /** Une boucle de marche, de course ou de charge, en blocs parcourus et en ticks. */
    private static final float WALK = 2.4F, WALK_TIME = 24, RUN = 4.5F, RUN_TIME = 12.4F, RUSH = 6.4F, RUSH_TIME = 10;
    /** Un simple coup : la morsure du modele, sans se ramasser et plus vite. */
    private static final float NIP_FROM = 4.5F, NIP_SPEED = 1.7F, NIP_TIME = (JuraForm.BITE_TIME - NIP_FROM) / NIP_SPEED;
    /** L'animation de l'arc part un peu apres le debut du geste, celle des crocs deux ticks avant qu'ils claquent ; et leur duree. */
    private static final float ARC_AT = 4.4F, ARC_TIME = 10, SNAP_AT = JuraForm.BITE_AT - 2, SNAP_TIME = 7, SWIRL_TIME = 38;

    private int clock, last = JuraForm.BEAST, action, start, nip = 1000;
    private float go, goO, run, runO, stride, strideO, swing;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int form = ClientState.jura(player.getId());
            if (form == JuraForm.HUMAN) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            // la queue et l'arc depassent de beaucoup la boite du joueur
            player.noCulling = true;
            ALL.computeIfAbsent(player.getId(), id -> new JuraBody()).step(player, form);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private static int length(int action) {
        return switch (action) {
            case JuraForm.BITE -> JuraForm.BITE_TIME;
            case JuraForm.TAIL -> JuraForm.TAIL_TIME;
            case JuraForm.ROAR -> JuraWild.ROAR_TIME;
            case JuraForm.CLAW -> JuraWild.CLAW_TIME;
            case JuraForm.LEAP -> JuraWild.LEAP_MAX;
            case JuraForm.LAND -> JuraWild.LAND_TIME;
            case JuraForm.CALL -> JuraWild.STOMP_TIME;
            case JuraForm.SKY -> JuraWild.SKY_TIME;
            default -> JuraForm.CHARGE_TIME;
        };
    }

    private void step(AbstractClientPlayer player, int form) {
        clock++;
        nip++;
        if (form != last) {
            if (form != JuraForm.BEAST) {
                action = form;
                start = clock;
            } else if (action == JuraForm.CHARGE || action == JuraForm.LEAP) start = Math.min(start, clock - length(action) + 5);
        }
        last = form;
        if (action != 0 && clock - start > length(action)) action = 0;
        float hand = player.getAttackAnim(1);
        if (hand > 0 && (swing == 0 || hand < swing) && nip > NIP_TIME * 0.6F && action == 0) nip = 0;
        swing = hand;

        double x = player.getX() - player.xo, z = player.getZ() - player.zo;
        float flat = (float) Math.sqrt(x * x + z * z);
        boolean ground = player.onGround();
        goO = go;
        go = Mth.clamp(go + (flat > 0.03F && ground ? 0.2F : -0.16F), 0, 1);
        runO = run;
        run = Mth.clamp(run + (flat > 0.24F ? 0.16F : -0.14F), 0, 1);
        strideO = stride;
        stride += flat / (action == JuraForm.CHARGE ? RUSH : Mth.lerp(run, WALK, RUN));
        if (go > 0.4F && ground && Mth.floor(stride * 2) != Mth.floor(strideO * 2)) foot(player, Mth.floor(stride * 2) % 2 == 0 ? 1 : -1);
    }

    /** Ses pas : lourds, et la terre vole quand il court. */
    private void foot(AbstractClientPlayer player, int side) {
        Vec3 right = Vec3.directionFromRotation(0, player.yBodyRot + 90).scale(0.8 * side);
        double x = player.getX() + right.x, z = player.getZ() + right.z;
        player.level().playLocalSound(x, player.getY(), z, SoundEvents.RAVAGER_STEP, SoundSource.PLAYERS, 0.35F + 0.4F * run, 0.85F + 0.06F * side, false);
        BlockState state = player.level().getBlockState(BlockPos.containing(x, player.getY() - 0.3, z));
        if (state.isAir()) return;
        for (int i = 0; i < 4 + 6 * run; i++) {
            double a = player.getRandom().nextDouble() * Math.PI * 2;
            player.level().addParticle(new BlockParticleOption(ParticleTypes.BLOCK, state), x + Math.cos(a) * 0.5, player.getY() + 0.1, z + Math.sin(a) * 0.6, Math.cos(a) * 0.1, 0.12, Math.sin(a) * 0.1);
        }
    }

    private static float smooth(float x) { return VenomBits.smooth(x); }

    /** Dessine la bete aux pieds du joueur ; avec "eyes", seulement ce que le joueur voit de ses propres yeux. */
    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, boolean eyes) {
        JuraBody b = ALL.get(player.getId());
        if (b == null) return;
        float now = b.clock + partialTick, age = ClientState.zoanAge(player.getId()) + partialTick, since = now - b.start, nip = b.nip + partialTick;
        // la transformation, l'attaque, le simple coup de dents, puis l'allure : le total fait toujours un
        float birth = 1 - smooth((age - JuraForm.FORMED + 5) / 5), left = 1 - birth;
        // le choc suit le bond sans repasser par le repos
        float act = b.action == 0 ? 0 : left * (b.action == JuraForm.LAND ? 1 : smooth(since / 2.5F)) * smooth((length(b.action) - since) / 4);
        left -= act;
        float bite = nip < NIP_TIME && b.action == 0 ? left * 0.95F * smooth(nip / 1.5F) * smooth((NIP_TIME - nip) / 4) : 0;
        left -= bite;
        float go = smooth(Mth.lerp(partialTick, b.goO, b.go)), run = smooth(Mth.lerp(partialTick, b.runO, b.run)), stride = Mth.lerp(partialTick, b.strideO, b.stride);
        float head = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot), xRot = Mth.lerp(partialTick, player.xRotO, player.getXRot());
        // pour mordre ou charger, tout le corps se tourne vers ce qu'il vise
        float yaw = Mth.rotLerp(Math.min(1, (b.action == JuraForm.TAIL ? 0 : act) + bite), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), head);

        pose.pushPose();
        // accroupi, le jeu enfonce le corps d'un homme ; pas celui d'une bete
        if (!eyes && player.isCrouching()) pose.translate(0, player.getScale() * 2 / 16F, 0);
        if (age < SWIRL_TIME) new ZoanShot(EFFECTS).play("tourbillon", age, 1).draw(pose, 1, buffers, light);
        if (age < JuraForm.GROW) {
            if (!eyes && age >= JuraForm.SHOWN) {
                pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
                new ZoanShot(HYBRID).play("brille", now, 1).draw(pose, 0.92F + 0.3F * smooth((age - JuraForm.SHOWN) / (JuraForm.GROW - JuraForm.SHOWN)), buffers, light);
            }
            pose.popPose();
            return;
        }
        effects(b, since, act, player, yaw, head, xRot, pose, buffers, light, eyes);
        if (!eyes) {
            ZoanShot s = new ZoanShot(MODEL).play("transforme", age - JuraForm.GROW, birth).play("repos", now, left * (1 - go)).play("marche", stride * WALK_TIME, left * go * (1 - run))
                    .play("course", stride * RUN_TIME, left * go * run).play("morsure", NIP_FROM + nip * NIP_SPEED, bite);
            switch (b.action) {
                case JuraForm.BITE -> s.play("morsure", since, act);
                case JuraForm.TAIL -> {
                    s.play("queue", since, act);
                    // il fait un tour complet : a la fin, il ne doit pas revenir en arriere
                    int root = s.m.bone(ROOT);
                    float spin = new ZoanShot(MODEL).play("queue", since, 1).turns[root][1];
                    s.turns[root][1] += act * (Mth.wrapDegrees(spin) - spin);
                }
                case JuraForm.CHARGE -> s.play("charge", stride * RUSH_TIME, act);
                case JuraForm.ROAR -> s.play("rugit", since, act);
                case JuraForm.CLAW -> s.play("griffe", since, act);
                case JuraForm.LEAP -> s.play("saute", since, act);
                case JuraForm.LAND -> s.play("retombe", since, act);
                case JuraForm.CALL -> s.play("tape", since, act);
                case JuraForm.SKY -> s.play("ciel", since, act);
                default -> { }
            }
            // il tourne sur lui-meme, crie vers le ciel ou encaisse le choc : la tete ne suit plus le regard
            float calm = (1 - birth) * (b.action == JuraForm.TAIL || b.action == JuraForm.SKY || b.action == JuraForm.LAND ? 1 - act : 1), turn = Mth.clamp(Mth.wrapDegrees(head - yaw), -70, 70) * calm, nod = Mth.clamp(-xRot, -50, 45) * calm;
            turn(s, "cou_1", nod * 0.22F, turn * 0.25F);
            turn(s, "cou_2", nod * 0.28F, turn * 0.3F);
            turn(s, "tete", nod * 0.4F, turn * 0.45F);
            pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
            if (player.deathTime > 0) pose.mulPose(Axis.ZP.rotationDegrees(82 * Math.min(1, (player.deathTime + partialTick) / 14F)));
            s.draw(pose, 1, buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0));
        }
        pose.popPose();
    }

    /** L'arc de la queue, les eclats de la morsure, la poussiere et les traits de la charge. */
    private static void effects(JuraBody b, float since, float act, AbstractClientPlayer player, float yaw, float head, float xRot, PoseStack pose, MultiBufferSource buffers, int light, boolean eyes) {
        ZoanShot s = new ZoanShot(EFFECTS);
        if (b.action == JuraForm.TAIL && since > ARC_AT && since < ARC_AT + ARC_TIME) s.play("balaie", since - ARC_AT, 1);
        else if (b.action == JuraForm.CHARGE && act > 0.35F) s.play("fonce", since, 1);
        else if (b.action == JuraForm.BITE && since > SNAP_AT && since < SNAP_AT + SNAP_TIME) {
            s.play("croque", since - SNAP_AT, 1);
            // les deux rangees de crocs geants ne se voient que de ses propres yeux
            if (!eyes) s.size[s.m.bone("crocs_haut")][0] = s.size[s.m.bone("crocs_bas")][0] = 0;
        } else return;
        pose.pushPose();
        if (eyes && b.action == JuraForm.BITE) {
            pose.translate(0, player.getEyeHeight(), 0);
            pose.mulPose(Axis.YP.rotationDegrees(180F - head));
            pose.mulPose(Axis.XP.rotationDegrees(-xRot));
            pose.translate(0, -40 / 16F, 0.4F);
        } else pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        s.draw(pose, 1, buffers, light);
        pose.popPose();
    }

    /** Leve (degres positifs) et tourne un os, en plus de son animation. */
    private static void turn(ZoanShot s, String bone, float up, float side) {
        float[] t = s.turns[s.m.bone(bone)];
        t[0] += up;
        t[1] -= side;
    }

    /** A la premiere personne, on voit le tourbillon, l'arc, les crocs qui claquent et les traits de la charge. */
    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player
                || !mc.options.getCameraType().isFirstPerson() || ClientState.jura(mc.player.getId()) == JuraForm.HUMAN) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        Vec3 at = mc.player.getPosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        draw(mc.player, partial, pose, buffers, LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition())), true);
        pose.popPose();
        buffers.endBatch(RenderType.entityCutoutNoCull(ZoanModel.of(EFFECTS).texture));
    }

    private JuraBody() {}
}
