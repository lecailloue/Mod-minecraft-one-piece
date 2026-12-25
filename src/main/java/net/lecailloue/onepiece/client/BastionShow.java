package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.client.BastionBody.Pose;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/**
 * La forme ballon du fruit de caoutchouc, le "Bastion gonfle" (BastionBody), au skin de chaque joueur : il gonfle d'un coup, respire, rebondit
 * comme une balle, se met en garde dans une bulle quand on s'accroupit, frappe un poing apres l'autre, fume, et enfle avant d'eclater.
 */
final class BastionShow {
    private static final ResourceLocation SHEET = OnePieceMod.id("textures/entity/bastion.png");
    private static final float PIXEL = 1 / 16F, HEAD = 1.15F;
    private static final int GUARD = 0, AIR = 1, GO = 2, FACE = 3, COUNT = 4;
    /** Gonfler, donner un coup, et enfler avant d'eclater (le serveur attend GearForm.SWELL), en ticks. */
    private static final int GROWS = 18, STRIKE = 9, BURSTS = 10;
    private static final Map<Integer, BastionShow> ALL = new HashMap<>();

    private final float[] now = new float[COUNT], old = new float[COUNT];
    private int clock, air, struck = -100, struckBefore = -100, burst = -1;
    private boolean left, leftBefore = true;
    /** Le ressort de la boule : de combien elle est tassee, et a quelle vitesse ca change ; puis la gelee qui tremble. */
    private float squash, squashO, spring, shake, shakeO, stride, strideO, rise, riseO, fall, last, steam;

    // ------------------------------------------------------------------ a chaque tick

    static boolean on(AbstractClientPlayer player) { return ClientState.gear(player.getId()) > 1; }

    private static BastionShow of(AbstractClientPlayer player) { return ALL.computeIfAbsent(player.getId(), id -> new BastionShow()); }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            if (!ALL.isEmpty()) ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            if (!on(player)) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            // il est bien plus large que sa boite
            player.noCulling = true;
            of(player).step(player);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private void go(int what, boolean on, float up, float down) { now[what] = Mth.clamp(now[what] + (on ? up : -down), 0, 1); }

    private void step(AbstractClientPlayer player) {
        clock++;
        System.arraycopy(now, 0, old, 0, COUNT);
        if (ClientState.gear(player.getId()) == 3) burst = burst < 0 ? 0 : burst + 1;
        else burst = -1;
        float dx = (float) (player.getX() - player.xo), dy = (float) (player.getY() - player.yo), dz = (float) (player.getZ() - player.zo), flat = Math.min(2, Mth.sqrt(dx * dx + dz * dz));
        boolean ground = player.onGround(), held = ground || player.isInWater() || player.isPassenger() || player.onClimbable();

        squashO = squash;
        shakeO = shake;
        // il touche le sol : il s'ecrase, tremble, et repart s'il est a nous
        if (ground && air > 0 && fall < -0.3F) land(player);
        if (!held && air == 0 && dy > 0.2F) spring -= 0.1F;
        // un saut en l'air l'etire d'un coup
        if (air > 1 && dy - last > 0.35F) spring -= 0.12F;
        last = dy;
        air = held ? 0 : air + 1;
        fall = held ? 0 : Math.min(fall, dy);
        spring = (spring - squash * 0.34F) * 0.76F;
        squash = Mth.clamp(squash + spring, -0.28F, 0.3F);
        shake *= 0.87F;

        if (player.swinging && player.swingTime <= 0 && clock - struck > 2) {
            struckBefore = struck;
            leftBefore = left;
            struck = clock;
            left = clock - struckBefore > 40 ? player.getMainArm() == HumanoidArm.LEFT : !left;
        }
        go(GUARD, player.isCrouching() && held, 0.25F, 0.2F);
        go(AIR, air > 2, 0.3F, 0.45F);
        go(GO, flat > 0.02F && air < 3, 0.25F, 0.2F);
        go(FACE, clock - struck < 12 || player.isCrouching(), 0.4F, 0.12F);
        riseO = rise;
        rise += (Mth.clamp(dy / 0.7F, -1, 1) - rise) * 0.45F;
        Vec3 front = Vec3.directionFromRotation(0, player.yBodyRot);
        strideO = stride;
        stride += (dx * front.x + dz * front.z < -0.01 ? -flat : flat) / 2.2F;
        breathe(player);
    }

    /** Une balle de caoutchouc : la touche de saut enfoncee, il repart de plus en plus haut ; sinon, un petit rebond qui s'amortit. */
    private void land(AbstractClientPlayer player) {
        spring += Math.min(0.2F, -fall * 0.17F);
        shake = Math.min(0.075F, -fall * 0.06F);
        player.level().playLocalSound(player.getX(), player.getY(), player.getZ(), SoundEvents.SLIME_BLOCK_FALL, SoundSource.PLAYERS, Math.min(1.6F, 0.5F - fall), 0.6F, false);
        Minecraft mc = Minecraft.getInstance();
        if (player != mc.player || player.isShiftKeyDown() || player.getAbilities().flying || burst >= 0) return;
        double up = mc.options.keyJump.isDown() ? Math.min(1.15, 0.6 - fall * 0.5) : -fall * 0.42;
        if (up < 0.24) return;
        Vec3 v = player.getDeltaMovement();
        player.setDeltaMovement(v.x, up, v.z);
    }

    /** La vapeur sort de ses epaules et de ses flancs ; une grosse bouffee quand il gonfle, et de plus en plus avant d'eclater. */
    private void breathe(AbstractClientPlayer player) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.gameRenderer.getMainCamera().getPosition().distanceToSqr(player.position()) > 64 * 64 || SteamPuff.blinds(player)) return;
        steam += clock < 5 ? 4 : burst >= 0 ? 2.5F : 0.55F + 0.4F * now[GO];
        if (steam < 1) return;
        BastionBody body = new BastionBody(pose(player, 1));
        float yaw = yaw(player, 1);
        for (; steam >= 1; steam--) {
            float side = player.getRandom().nextBoolean() ? 1 : -1, pick = player.getRandom().nextFloat(), back = player.getRandom().nextFloat() * 1.1F - 0.3F;
            // une fois sur deux des epaules, sinon des flancs
            Vector3f n = pick < 0.55F ? new Vector3f(side * 0.62F, 0.9F, back * 0.7F) : new Vector3f(side, 0.5F - pick * 0.9F, back);
            n.normalize();
            float[] p = body.at(n.x, n.y, n.z, 1);
            Vector3f at = new Vector3f(p[0], p[1], p[2]).mul(PIXEL).rotateY((180 - yaw) * Mth.DEG_TO_RAD);
            SteamPuff.add(player.getX() + at.x, player.getY() + at.y + 0.3, player.getZ() + at.z, at.x * 0.012, 0.022, at.z * 0.012, 2.1F, 28);
        }
    }

    // ------------------------------------------------------------------ sa pose

    private float w(int what, float partialTick) { return SuppleBody.smooth(Mth.lerp(partialTick, old[what], now[what])); }

    /** Il gonfle d'un coup, trop, puis se pose a sa taille. */
    private static float grow(float t) {
        float u = Mth.clamp(t / GROWS, 0, 1);
        return u >= 1 ? 1 : 1 - (float) Math.exp(-5.2F * u) * Mth.cos(8.6F * u);
    }

    private static float hit(float t) { return t < 0 || t >= STRIKE ? 0 : SuppleBody.smooth(t / 1.6F) * SuppleBody.smooth((STRIKE - t) / 4.5F); }

    private float yaw(AbstractClientPlayer player, float partialTick) {
        return Mth.rotLerp(w(FACE, partialTick), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot));
    }

    private Pose pose(AbstractClientPlayer player, float partialTick) {
        float t = clock + partialTick, go = w(GO, partialTick), step = Mth.lerp(partialTick, strideO, stride), up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        Pose p = BastionBody.idle(t).toward(BastionBody.guard(t), w(GUARD, partialTick)).toward(BastionBody.air(t, Mth.lerp(partialTick, riseO, rise)), w(AIR, partialTick));
        for (int k = 0; k < 2; k++) {
            boolean side = k == 0 ? leftBefore : left;
            float hit = hit(clock - (k == 0 ? struckBefore : struck) + partialTick);
            if (hit > 0) p.toward(BastionBody.punch(new Pose().toward(p, 1), side ? 1 : 0, Mth.clamp(up, -50, 60)), hit);
        }
        // il se dandine d'une jambe sur l'autre
        p.v[Pose.ROLL] += 5 * go * Mth.sin(step * Mth.TWO_PI);
        p.v[Pose.LEAN] += 5 * go;
        p.v[Pose.LIFT] += 1.5F * go * Math.abs(Mth.sin(step * Mth.TWO_PI));
        p.v[Pose.STEP] = step;
        p.v[Pose.PACE] = go;
        p.v[Pose.SQUASH] += Mth.lerp(partialTick, squashO, squash);
        p.v[Pose.SHAKE] = Mth.lerp(partialTick, shakeO, shake);
        p.v[Pose.WAVE] = t * 0.13F;
        if (t < GROWS) {
            float grow = grow(t);
            p = BastionBody.small().toward(p, Mth.clamp(grow, 0, 1));
            p.v[Pose.GROW] = grow;
            p.v[Pose.SHAKE] += 0.03F * (1 - t / GROWS);
        }
        if (burst >= 0) {
            float u = Math.min(1, (burst + partialTick) / BURSTS);
            p.toward(BastionBody.guard(t), u);
            p.v[Pose.GROW] = 1 + 0.34F * SuppleBody.smooth(u) + 0.02F * Mth.sin(t * 2.7F);
            p.v[Pose.SQUASH] *= 1 - u;
            p.v[Pose.SHAKE] += 0.03F * u;
        }
        return p;
    }

    // ------------------------------------------------------------------ dessiner

    /** Donne les facettes au jeu. edge : seulement celles qui tournent le dos (le lisere) ; thin : de plus en plus opaque vers le bord (la bulle). */
    private record Brush(VertexConsumer out, PoseStack.Pose at, int color, int light, int overlay, boolean edge, boolean thin, boolean menu) implements SuppleBody.Sink {
        @Override
        public void quad(float[] p, float[] uv, float nx, float ny, float nz) {
            int paint = color;
            if (edge || thin) {
                Vector3f n = at.normal().transform(new Vector3f(nx, ny, nz)).normalize(), c = at.pose().transformPosition(new Vector3f((p[0] + p[6]) / 2, (p[1] + p[7]) / 2, (p[2] + p[8]) / 2)).normalize();
                float facing = menu ? -n.z : c.dot(n);
                if (edge && facing <= 0) return;
                if (thin) paint = FastColor.ARGB32.color((int) (FastColor.ARGB32.alpha(color) * (0.16F + 0.84F * (float) Math.pow(1 - Math.abs(facing), 2.4))), color);
            }
            for (int i = 0; i < 4; i++) out.addVertex(at, p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).setColor(paint).setUv(uv[i * 2], uv[i * 2 + 1]).setOverlay(overlay).setLight(light).setNormal(at, edge || thin ? 0 : nx, edge || thin ? 1 : ny, edge || thin ? 0 : nz);
        }
    }

    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        BastionShow b = of(player);
        BastionBody body = new BastionBody(b.pose(player, partialTick));
        float yaw = b.yaw(player, partialTick);
        PlayerSkin skin = SurgeBody.skin(player);
        boolean[] seen = SurgeSkin.of(skin).pixels();
        boolean slim = skin.model() == PlayerSkin.Model.SLIM, menu = Math.abs(pose.last().pose().determinant3x3()) > 4, shadow = Glow.shadow();
        int overlay = LivingEntityRenderer.getOverlayCoords(player, 0);
        pose.pushPose();
        // le jeu enfonce un joueur accroupi de deux pixels
        if (player.isCrouching()) pose.translate(0, player.getScale() / 8, 0);
        ZoanShot.face(pose, yaw, 0);
        pose.scale(PIXEL, PIXEL, PIXEL);
        Brush crystal = new Brush(buffers.getBuffer(RenderType.entityCutoutNoCull(SHEET)), pose.last(), -1, light, overlay, false, false, menu);
        body.ball(0, 1, false, crystal);
        for (int side = 0; side < 2; side++) {
            body.hand(side, 0, false, crystal);
            body.arm(side, 0, false, null, crystal);
        }
        Brush cloth = new Brush(buffers.getBuffer(RenderType.entityTranslucent(skin.texture())), pose.last(), -1, light, overlay, false, false, menu);
        body.yoke(slim, seen, cloth);
        body.legs(seen, 0, cloth);
        head(player, body, yaw, partialTick, skin, seen, pose, buffers, light, overlay, menu);
        if (!shadow) {
            // le lisere cramoisi ; avant d'eclater, toute la boule blanchit
            float hot = b.burst < 0 ? 0 : Math.min(1, (b.burst + partialTick) / BURSTS);
            Brush edge = new Brush(buffers.getBuffer(Glow.veil(SHEET)), pose.last(), FastColor.ARGB32.color(160, 255, (int) (56 + 120 * hot), (int) (108 + 90 * hot)), Glow.light(), OverlayTexture.NO_OVERLAY, true, false, menu);
            body.ball(0.8F, 2, true, edge);
            for (int side = 0; side < 2; side++) {
                body.hand(side, 0.3F, true, edge);
                body.arm(side, 0.4F, true, null, edge);
            }
            if (hot > 0) {
                Brush white = new Brush(buffers.getBuffer(Glow.veil(SHEET)), pose.last(), FastColor.ARGB32.color((int) (170 * hot * (0.75F + 0.25F * Mth.sin((b.clock + partialTick) * 2.7F))), 255, 176, 200), Glow.light(), OverlayTexture.NO_OVERLAY, false, false, menu);
                body.ball(0.1F, 1, true, white);
                for (int side = 0; side < 2; side++) {
                    body.hand(side, 0.08F, true, white);
                    body.arm(side, 0.1F, true, null, white);
                }
            }
            float guard = b.w(GUARD, partialTick);
            if (guard > 0) body.dome(58 * (0.82F + 0.18F * guard), new Brush(buffers.getBuffer(RenderType.entityTranslucent(SHEET)), pose.last(), FastColor.ARGB32.color((int) (205 * guard), 176, 170, 255), SurgeFx.white(light), OverlayTexture.NO_OVERLAY, false, true, menu));
        }
        pose.popPose();
        if (!menu && !shadow) NamePlate.draw(player, pose, buffers, light);
    }

    /** Sa tete, telle quelle, posee sur le col : elle suit son regard. */
    private static void head(AbstractClientPlayer player, BastionBody body, float yaw, float partialTick, PlayerSkin skin, boolean[] seen, PoseStack pose, MultiBufferSource buffers, int light, int overlay, boolean menu) {
        float[] neck = body.neck();
        SuppleBody man = new SuppleBody(SuppleMoves.plain(), false, Mth.clamp(Mth.wrapDegrees(yaw - Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot)), -80, 80), Mth.clamp(-Mth.lerp(partialTick, player.xRotO, player.getXRot()), -40, 60));
        float[] from = man.at[SuppleBody.HEAD][0];
        pose.pushPose();
        pose.translate(neck[0], neck[1], neck[2]);
        pose.scale(HEAD, HEAD, HEAD);
        pose.translate(-from[0], -from[1], -from[2]);
        Brush brush = new Brush(buffers.getBuffer(RenderType.entityTranslucent(skin.texture())), pose.last(), -1, light, overlay, false, false, menu);
        man.skin(SuppleBody.HEAD, false, 0, null, brush);
        man.skin(SuppleBody.HEAD, true, 0.5F, seen, brush);
        pose.popPose();
    }

    // ------------------------------------------------------------------ par ses propres yeux

    /** Ses poings de cristal devant lui : celui qui frappe part tout droit ; en garde, les deux mains s'ouvrent. */
    static void eyes(RenderHandEvent event, AbstractClientPlayer player) {
        BastionShow b = of(player);
        float partial = event.getPartialTick(), t = b.clock + partial, guard = b.w(GUARD, partial), sway = Mth.sin(t * 0.11F);
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        float k = 0.4F * PIXEL;
        pose.scale(k, k, k);
        Brush brush = new Brush(event.getMultiBufferSource().getBuffer(RenderType.entityCutoutNoCull(SHEET)), pose.last(), -1, event.getPackedLight(), OverlayTexture.NO_OVERLAY, false, false, false);
        for (int side = 0; side < 2; side++) {
            boolean main = (side == 1) == (player.getMainArm() == HumanoidArm.LEFT);
            float hit = Math.max(b.left == (side == 1) ? hit(t - b.struck) : 0, b.leftBefore == (side == 1) ? hit(t - b.struckBefore) : 0), shown = Math.max(main ? 1 : 0, Math.max(hit, guard));
            if (shown <= 0) continue;
            float drop = (1 - shown) * 30 + event.getEquipProgress() * 30, x = side == 0 ? 1 : -1;
            Pose p = new Pose().hand(side, 22, -25 + sway - drop, -33, -14, 14, 6, 1, 0).toward(new Pose().hand(side, 21, -30 + sway - drop, -36, 6, 4, 8, 0, 1), guard)
                    .toward(new Pose().hand(side, 5, -17 - drop, -46, -84, 0, 0, 1, 0), hit);
            BastionBody hands = new BastionBody(p);
            hands.hand(side, 0, false, brush);
            hands.arm(side, 0, false, new float[]{x * 36, -52 - drop, 6}, brush);
        }
        pose.popPose();
    }
}
