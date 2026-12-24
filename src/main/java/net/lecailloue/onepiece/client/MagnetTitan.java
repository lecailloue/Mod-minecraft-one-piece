package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.JikiEntity;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.TitanForm;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/**
 * Le fruit de Kidd en grand : le Titan magnetique, avec le joueur dans son poste de pilotage, et le canon magnetique qui prend la
 * place de son bras gauche (modeles magnet_titan et magnet_cannon, voir tools/dragonconvert.py).
 */
final class MagnetTitan {
    private static final Map<Integer, MagnetTitan> ALL = new HashMap<>();
    /** Vrai pendant qu'on dessine le pilote : son corps d'homme se dessine alors normalement. */
    static boolean piloting;
    /** De combien de pixels on baisse le Titan sous les yeux de son pilote. */
    private static final float SEAT = 6;

    private int clock, last = TitanForm.TITAN, action, begun, punched = -1000;
    private float pace, paceO;
    /** Le bras du coup de poing en cours, et si un autre doit suivre. */
    private boolean left = true, again;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int form = ClientState.titan(player.getId());
            if (form == TitanForm.NONE) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            player.noCulling = true;
            MagnetTitan t = ALL.computeIfAbsent(player.getId(), id -> new MagnetTitan());
            t.clock++;
            if (form != t.last && form != TitanForm.TITAN) {
                t.action = form;
                t.begun = t.clock;
            }
            t.last = form;
            t.swing(player, form);
            t.paceO = t.pace;
            double x = player.getX() - player.xo, z = player.getZ() - player.zo;
            t.pace = Mth.clamp(t.pace + (x * x + z * z > 0.0009 ? 0.15F : -0.12F), 0, 1);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    /** Le joueur d'ici frappe a la main (un clic gauche, ou le bouton tenu sur un bloc) : son Titan va donner un coup de poing. Un clic pendant un coup prepare le suivant. */
    static void click(InputEvent.InteractionKeyMappingTriggered event) {
        Minecraft mc = Minecraft.getInstance();
        MagnetTitan t = event.isAttack() && mc.player != null ? ALL.get(mc.player.getId()) : null;
        if (t != null && t.clock - t.punched >= TitanForm.PUNCH_HIT) t.again = true;
    }

    /** Un bras puis l'autre. Le Titan des autres joueurs suit ce que dit le serveur. */
    private void swing(AbstractClientPlayer player, int form) {
        if (player != Minecraft.getInstance().player) {
            int age = ClientState.gearPoseAge(player.getId());
            if (age < TitanForm.PUNCH_TIME && clock - age > punched) {
                punched = clock - age;
                left = ClientState.gesture(player.getId()) == 1;
            }
            return;
        }
        if (form != TitanForm.TITAN || clock < TitanForm.ASSEMBLY) again = false;
        if (!again || clock - punched < TitanForm.PUNCH) return;
        again = false;
        punched = clock;
        left = !left;
        PacketDistributor.sendToServer(new Net.TitanPunch(left));
    }

    /** Le bras s'arme, part tout droit vers ce que regarde le pilote, puis revient ; "sway" : de combien le corps accompagne (moins pour ses propres yeux). */
    private void punch(ZoanModel m, float b, float up, float sway, float[][] r, float[][] move) {
        float hit = VenomBits.smooth((b - 2) / 2), arm = VenomBits.smooth(b / 2) * (1 - hit), low = Math.min(0, up), more = 1 - sway;
        hit *= VenomBits.smooth((TitanForm.PUNCH_TIME - b) / 5);
        if (arm + hit <= 0) return;
        bend(m, "corps", arm, hit, r, move, 3 * sway, -16 * sway, 0, 0, 1, 3 * sway, (-12 + 0.3F * low) * sway, 24 * sway, 0, 0, -2, -8 * sway);
        bend(m, "masque", arm, hit, r, move, -2, 11 * sway, 0, 0, 0, 0, (7 - 0.15F * low) * sway, -17 * sway, 0, 0, 0, 0);
        bend(m, "machoire", 0, hit, r, move, 0, 0, 0, 0, 0, 0, -6, 0, 0, 0, 0, 0);
        bend(m, "ventre", 0, hit, r, move, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0);
        bend(m, "epaule_right", arm, hit, r, move, -10, 0, 6, 0, 0, 0, 12, 0, -3, 0, 0, 0);
        bend(m, "bras_right", arm, hit, r, move, -42, 20, 18, 0, 0, 0, 74 + 0.75F * up, 14 + 14 * more, 0, 0, 0, 0);
        // l'aimant pousse l'avant-bras et le poing un peu plus loin que le bras ne va
        bend(m, "avant_bras_right", arm, hit, r, move, 38, 0, 0, 0, 0, 0, 0, 0, 0, 0, -5 - 4 * more, 0);
        bend(m, "poing_right", arm, hit, r, move, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8 - 6 * more, 0);
        bend(m, "levier_right", arm, hit, r, move, 22, 0, 0, 0, 0, 0, -24, 0, 0, 0, 0, 0);
    }

    /** Mene un os de sa pose vers la pose armee (poids "arm") et la pose du coup (poids "hit") : trois angles et trois decalages chacune. A gauche, en miroir. */
    private void bend(ZoanModel m, String bone, float arm, float hit, float[][] r, float[][] move, float... v) {
        int i = m.bone(left ? bone.replace("_right", "_left") : bone);
        for (int k = 0; k < 3; k++) {
            float turn = left && k > 0 ? -1 : 1, slide = left && k == 0 ? -1 : 1;
            r[i][k] = r[i][k] * (1 - arm - hit) + (arm * v[k] + hit * v[k + 6]) * turn;
            move[i][k] = move[i][k] * (1 - arm - hit) + (arm * v[k + 3] + hit * v[k + 9]) * slide;
        }
    }

    /**
     * Dessine le Titan aux pieds du joueur, puis le joueur la ou est le poste de pilotage. Sans "renderer", c'est la vue du pilote :
     * "eye" est alors la hauteur de la camera au-dessus des pieds.
     */
    static void draw(AbstractClientPlayer player, PlayerRenderer renderer, float eye, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        MagnetTitan t = ALL.get(player.getId());
        if (t == null) return;
        ZoanModel m = ZoanModel.of("magnet_titan");
        int n = m.name.length;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        float now = t.clock + partialTick, built = now * TitanForm.ASSEMBLY_SPEED, b = now - t.begun;
        float raw = 1 - VenomBits.smooth((built - 62) / 6), w = 0;
        if (t.action != 0) w = VenomBits.smooth(b / 3) * VenomBits.smooth(((t.action == TitanForm.STRIKE ? TitanForm.STRIKE_TIME : TitanForm.WAVE_TIME) - b) / 4);
        float rest = (1 - raw) * (1 - w), go = Mth.lerp(partialTick, t.paceO, t.pace);
        m.anims.get("idle").apply(now / 20F, rest * (1 - go), r, move, size);
        m.anims.get("move").apply(now / 20F, rest * go, r, move, size);
        m.anims.get("assemble").apply(built / 20F, raw, r, move, size);
        if (w > 0) m.anims.get(t.action == TitanForm.STRIKE ? "strike" : "magnetic_wave").apply(b / 20F, w * (1 - raw), r, move, size);
        float since = now - t.punched;
        if (since < TitanForm.PUNCH_TIME && w < 0.01F) t.punch(m, since, Mth.clamp(-player.getViewXRot(partialTick), -60, 40), renderer == null ? 0.4F : 1, r, move);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);

        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        int seat = m.bone("pilote");
        float[] chair = m.pivot[seat];
        // pendant l'assemblage, le poste de pilotage n'est pas encore la : le joueur monte du sol jusqu'a sa place
        float up = VenomBits.smooth((built - 2) / 22), in = VenomBits.smooth((built - 24) / 10);
        PoseStack spot = new PoseStack();
        ZoanRender.to(m, seat, turn, move, size, spot);
        if (renderer == null) {
            // la camera est la tete du pilote : le Titan bouge autour d'elle, sinon il passe devant les yeux quand il se penche ou se leve
            Vector3f head = spot.last().pose().transformPosition(chair[0], chair[1] + 1.62F * 16, chair[2], new Vector3f());
            // un peu plus bas que nature : le poste de pilotage ne cache plus ce qu'on frappe, et on voit partir les poings
            pose.translate(-head.x * in, (eye * 16 - head.y - SEAT) * in, -head.z * in);
        }
        ZoanRender.lit(m, turn, move, size, pose, buffers, OverlayTexture.pack(0, OverlayTexture.v(player.hurtTime > 0)), light);
        if (renderer != null) {
            float grown = 16F / player.getScale();
            if (in < 1) {
                Vector3f place = spot.last().pose().transformPosition(chair[0], chair[1], chair[2], new Vector3f());
                pose.translate(Mth.lerp(in, chair[0], place.x) * up, Mth.lerp(in, chair[1], place.y) * up, Mth.lerp(in, chair[2], place.z) * up);
            } else {
                ZoanRender.to(m, seat, turn, move, size, pose);
                pose.translate(chair[0], chair[1], chair[2]);
            }
            pose.scale(grown, grown, grown);
            pose.mulPose(Axis.YP.rotationDegrees(yaw - 180F));
            piloting = true;
            try {
                renderer.render(player, yaw, partialTick, pose, buffers, light);
            } finally {
                piloting = false;
            }
        }
        pose.popPose();
    }

    /** A la premiere personne aussi, le pilote voit les bras et le masque de son Titan. */
    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player
                || !mc.options.getCameraType().isFirstPerson() || ClientState.titan(mc.player.getId()) == TitanForm.NONE) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        Vec3 at = mc.player.getPosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        draw(mc.player, null, (float) -at.y, partial, pose, buffers, LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition())));
        pose.popPose();
        ZoanModel m = ZoanModel.of("magnet_titan");
        buffers.endBatch(RenderType.entityCutoutNoCull(m.texture));
        buffers.endBatch(RenderType.entityCutoutNoCull(m.glowTexture));
    }

    // ------------------------------------------------------------------ canon

    /** Le rayon du modele : sept blocs, a partir d'un peu plus de trois blocs de l'epaule. */
    private static final float RAY = 7, MUZZLE = 3.14F;

    /** Le canon part de l'epaule gauche et vise ce que regarde le joueur ; assemblage, charge, puis decharge. */
    static void cannon(JikiEntity jiki, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Minecraft mc = Minecraft.getInstance();
        if (!(jiki.level().getEntity(jiki.ownerId()) instanceof LivingEntity owner)) return;
        float yaw = owner.getViewYRot(partialTick), pitch = owner.getViewXRot(partialTick), age = jiki.tickCount + partialTick;
        Vec3 eye = owner.getEyePosition(partialTick), look = Vec3.directionFromRotation(pitch, yaw), left = Vec3.directionFromRotation(0, yaw - 90), shoulder;
        if (owner == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson()) shoulder = eye.add(left.scale(1.35)).add(Vec3.directionFromRotation(pitch - 90, yaw).scale(-0.95));
        else shoulder = owner.getPosition(partialTick).add(left.scale(0.52)).add(0, (ClientState.titan(owner.getId()) != TitanForm.NONE ? 3.31 : 0) + (owner.isCrouching() ? 1.05 : 1.29), 0);
        Vec3 to = eye.add(look.scale(JikiEntity.RANGE));
        to = jiki.level().clip(new ClipContext(eye, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner)).getLocation();
        // de tres pres, on ne vise pas ses propres pieds
        if (to.distanceTo(eye) < 5) to = eye.add(look.scale(5));
        Vec3 way = to.subtract(shoulder);

        ZoanModel m = ZoanModel.of("magnet_cannon");
        int n = m.name.length;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        if (age < JikiEntity.ASSEMBLE) m.anims.get("assemble").apply(age / JikiEntity.ASSEMBLE * 2.4F, 1, r, move, size);
        else if (age < JikiEntity.CHARGE) m.anims.get("charge").apply((age - JikiEntity.ASSEMBLE) / (JikiEntity.CHARGE - JikiEntity.ASSEMBLE) * 2, 1, r, move, size);
        else m.anims.get("discharge").apply((age - JikiEntity.CHARGE) / 20F, 1, r, move, size);
        size[m.bone("rayon")][2] *= Math.max(0.2F, ((float) way.length() - MUZZLE) / RAY);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);

        Vec3 from = shoulder.subtract(jiki.getPosition(partialTick));
        float gone = VenomBits.smooth((JikiEntity.CHARGE + JikiEntity.FIRE + 1 - age) / 6) / 16F;
        pose.pushPose();
        pose.translate(from.x, from.y, from.z);
        pose.mulPose(Axis.YP.rotationDegrees(180F - (float) (Mth.atan2(-way.x, way.z) * Mth.RAD_TO_DEG)));
        pose.mulPose(Axis.XP.rotationDegrees((float) (Mth.atan2(way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG)));
        pose.scale(gone, gone, gone);
        if (gone > 0.001F) ZoanRender.lit(m, turn, move, size, pose, buffers, OverlayTexture.NO_OVERLAY, light);
        pose.popPose();
    }

    /** Ce joueur porte-t-il ce bras de metal (BEAM : le canon a gauche, GIBSON : le bras geant a droite) ? */
    static boolean armed(AbstractClientPlayer player, JikiEntity.Kind kind) {
        return ClientState.fruit(player.getId()) == net.lecailloue.onepiece.Fruit.JIKI
                && !player.level().getEntitiesOfClass(JikiEntity.class, player.getBoundingBox().inflate(6), j -> j.kind() == kind && j.ownerId() == player.getId()).isEmpty();
    }

    private MagnetTitan() {}
}
