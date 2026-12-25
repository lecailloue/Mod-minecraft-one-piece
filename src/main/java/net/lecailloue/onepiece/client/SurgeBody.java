package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.GumEntity;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.client.SuppleBody.Stance;
import net.lecailloue.onepiece.client.SuppleMoves.Hold;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Vector3f;
import org.lwjgl.glfw.GLFW;

import java.util.HashMap;
import java.util.Map;

/**
 * La seconde forme du caoutchouc, "Surpression" : le joueur garde son skin et sa taille, mais son corps devient souple (SuppleBody) et un peu
 * plus muscle. A l'arret il s'accroupit, un poing au sol et une main sur le genou ; il court couche vers l'avant, dashe, et frappe un poing
 * apres l'autre. Une teinte rosee, un lisere rose, de la vapeur blanche et des carres roses l'entourent tout le temps (SurgeFx).
 */
final class SurgeBody {
    /** Un pixel du skin, en blocs. */
    static final float PIXEL = 0.9375F / 16;
    private static final int REST = 0, GO = 1, FAST = 2, LOW = 3, AIR = 4, RISE = 5, DASH = 6, SLIDE = 7, SIT = 8, FACE = 9, USE = 10, COUNT = 11;
    /** En combien de ticks il redevient comme avant ; combien dure un coup ; au bout de combien de ticks sans bouger il s'accroupit. */
    private static final int FADE = 8, STRIKE = 7, STILL = 4;
    /** Au-dela de cette vitesse (blocs par tick), c'est un dash ; et bien au-dela, une teleportation. */
    private static final float RUSH = 0.95F, JUMP = 8;
    /** D'ou part la vapeur : morceau, rangee, et ou dans la section. */
    private static final float[][] VENTS = {{SuppleBody.RIGHT_ARM, 0.6F, 0.3F, 0.4F}, {SuppleBody.LEFT_ARM, 0.6F, -0.3F, 0.4F}, {SuppleBody.TORSO, 1.5F, 0.5F, 1}, {SuppleBody.TORSO, 2, -0.5F, 1},
            {SuppleBody.TORSO, 6, 0.1F, 1}, {SuppleBody.RIGHT_ARM, 6, 0.4F, 0.6F}, {SuppleBody.LEFT_ARM, 6, -0.4F, 0.6F}, {SuppleBody.RIGHT_LEG, 5.6F, 0.4F, -0.8F}, {SuppleBody.LEFT_LEG, 5.6F, -0.4F, -0.8F},
            {SuppleBody.RIGHT_LEG, 9, 1, 0}, {SuppleBody.LEFT_LEG, 9, -1, 0}, {SuppleBody.RIGHT_ARM, 1.5F, 1, 0}, {SuppleBody.LEFT_ARM, 1.5F, -1, 0}};
    private static final Map<Integer, SurgeBody> ALL = new HashMap<>();

    private final SurgeFx fx = new SurgeFx();
    private final float[] now = new float[COUNT], old = new float[COUNT];
    private int clock, gone, idle, air, struck = -100, struckBefore = -100;
    private boolean left = true, leftBefore;
    private float stride, strideO, way, wayO, windX, windY, windZ, steam, sparks;

    // ------------------------------------------------------------------ a chaque tick

    static boolean on(AbstractClientPlayer player) { return (ClientState.gum(player.getId()) & 32) != 0 && ClientState.gear(player.getId()) == 0; }

    /** Quand il plane, dort ou meurt, le jeu garde la main. */
    static boolean shown(AbstractClientPlayer player) {
        return (on(player) || ALL.containsKey(player.getId()) && ClientState.gear(player.getId()) == 0) && player.isAlive() && !player.isFallFlying() && !player.isSleeping() && !player.isAutoSpinAttack() && !player.isSpectator();
    }

    private static SurgeBody of(AbstractClientPlayer player) { return ALL.computeIfAbsent(player.getId(), id -> new SurgeBody()); }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            if (!ALL.isEmpty()) ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            boolean on = on(player);
            if (!on && !ALL.containsKey(player.getId())) continue;
            SurgeBody b = of(player);
            b.step(player, on);
            if (b.gone >= FADE) ALL.remove(player.getId());
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private void go(int what, boolean on, float up, float down) { now[what] = Mth.clamp(now[what] + (on ? up : -down), 0, 1); }

    private void step(AbstractClientPlayer player, boolean on) {
        clock++;
        gone = on ? 0 : gone + 1;
        System.arraycopy(now, 0, old, 0, COUNT);
        float dx = (float) (player.getX() - player.xo), dy = (float) (player.getY() - player.yo), dz = (float) (player.getZ() - player.zo), flat = Mth.sqrt(dx * dx + dz * dz);
        if (flat > JUMP) dx = dz = flat = 0;
        boolean seat = player.isPassenger(), wet = player.isInWater(), using = player.isUsingItem(), stretched = (ClientState.gum(player.getId()) & 31) != 0;
        air = player.onGround() || wet || seat || player.onClimbable() ? 0 : air + 1;
        // un coup part : un poing puis l'autre, ou toujours la main qui tient quelque chose
        if (player.swinging && player.swingTime <= 0 && clock - struck > 1) {
            struckBefore = struck;
            leftBefore = left;
            struck = clock;
            boolean main = player.getMainArm() == HumanoidArm.LEFT;
            left = player.getMainHandItem().isEmpty() && player.getOffhandItem().isEmpty() ? clock - struckBefore > 30 ? main : !left : main == (player.swingingArm == InteractionHand.MAIN_HAND);
        }
        idle = flat < 0.012F && player.onGround() && !wet && !seat && !using && !stretched && clock - struck > 12 ? idle + 1 : 0;

        boolean rush = flat > RUSH;
        float to = (float) Math.toDegrees(Math.atan2(-dx, dz));
        // vers l'arriere, il ne se retourne pas : il glisse accroupi, le poing au sol
        boolean back = rush && Math.abs(Mth.wrapDegrees(to - player.yHeadRot)) > 110;
        wayO = way;
        if (rush && !back) {
            way = now[DASH] == 0 ? to : Mth.rotLerp(0.5F, way, to);
            if (now[DASH] == 0) wayO = way;
        }
        go(DASH, rush && !back, 0.5F, 0.2F);
        go(SLIDE, back, 0.5F, 0.14F);
        go(REST, idle > STILL, 0.2F, 0.34F);
        go(GO, flat > 0.02F && air < 3 && !seat, 0.34F, 0.3F);
        now[FAST] += Mth.clamp(Mth.clamp((flat - 0.28F) / 0.14F, 0, 1) - now[FAST], -0.2F, 0.25F);
        go(LOW, player.isCrouching(), 0.3F, 0.3F);
        go(AIR, air > 2, 0.34F, 0.5F);
        now[RISE] += (Mth.clamp(dy / 0.3F, -1, 1) - now[RISE]) * 0.4F;
        go(SIT, seat, 1, 1);
        go(FACE, clock - struck < 10 || using || stretched, 0.5F, 0.15F);
        go(USE, using, 0.34F, 0.34F);
        // en reculant, les pas se font a l'envers
        Vec3 front = Vec3.directionFromRotation(0, player.yBodyRot);
        strideO = stride;
        stride += (dx * front.x + dz * front.z < -0.01 ? -flat : flat) / Mth.lerp(now[FAST], 2.6F, 4.6F);

        windX += (dx - windX) * 0.6F;
        windY += (dy - windY) * 0.6F;
        windZ += (dz - windZ) * 0.6F;
        fx.step();
        if (on && shown(player) && player.getSwimAmount(1) < 0.5F && Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(player.position()) < 56 * 56) breathe(player, flat);
    }

    /** La vapeur sort du corps sans arret : une grosse bouffee en entrant dans la forme, plus quand il court et a chaque coup. */
    private void breathe(AbstractClientPlayer player, float flat) {
        steam += clock < 3 ? 7 : 0.5F + Math.min(1.2F, flat * 1.7F) + (clock - struck < 3 ? 0.7F : 0);
        sparks += clock < 3 ? 6 : 0.34F + Math.min(0.7F, flat);
        if (steam < 1 && sparks < 1) return;
        SuppleBody body = body(player, 1);
        float yaw = yaw(player, 1), tall = player.getScale();
        for (; steam >= 1; steam--) {
            Vector3f p = vent(body, yaw, tall, 0.4F);
            fx.steam(player.getX() + p.x, player.getY() + p.y + 0.12 * tall, player.getZ() + p.z, windX, windY, windZ, tall, flat > 0.3F ? 15 : 22);
        }
        for (; sparks >= 1; sparks--) {
            Vector3f p = vent(body, yaw, tall, 4);
            fx.spark(player.getX() + p.x + fx.jitter(0.3F), player.getY() + Math.max(0.05F, p.y + fx.jitter(0.35F)), player.getZ() + p.z + fx.jitter(0.3F), windX, windZ);
        }
    }

    private Vector3f vent(SuppleBody body, float yaw, float tall, float out) {
        float[] v = VENTS[(int) (Math.abs(fx.jitter(1)) * VENTS.length) % VENTS.length], p = body.point((int) v[0], v[1], v[2], v[3], out);
        return new Vector3f(p[0], p[1], p[2]).mul(PIXEL * tall).rotateY((180 - yaw) * Mth.DEG_TO_RAD);
    }

    // ------------------------------------------------------------------ le dash : deux appuis sur la meme direction

    private static int tapped = -1;
    private static long tappedAt;
    /** Entre les deux appuis, en millisecondes. */
    private static final long TWICE = 260;

    static void key(InputEvent.Key event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getAction() != GLFW.GLFW_PRESS || mc.player == null || mc.screen != null || !on(mc.player)) return;
        KeyMapping[] ways = {mc.options.keyUp, mc.options.keyLeft, mc.options.keyDown, mc.options.keyRight};
        for (int i = 0; i < ways.length; i++) {
            if (!ways[i].matches(event.getKey(), event.getScanCode())) continue;
            long time = Util.getMillis();
            boolean twice = tapped == i && time - tappedAt < TWICE;
            tapped = twice ? -1 : i;
            tappedAt = time;
            if (twice) PacketDistributor.sendToServer(new Net.GumDash(i));
            return;
        }
    }

    // ------------------------------------------------------------------ sa pose

    private float w(int what, float partialTick) { return SuppleBody.smooth(Mth.lerp(partialTick, old[what], now[what])); }

    /** La force de la teinte : elle eclate quand il entre dans la forme, puis bat doucement. */
    private float glow(float partialTick) {
        float t = clock + partialTick, flash = SuppleBody.smooth(t / 3) * (1 + 1.3F * SuppleBody.smooth((14 - t) / 11));
        return flash * (0.92F + 0.08F * Mth.sin(t * 0.285F)) * (gone == 0 ? 1 : Math.max(0, 1 - (gone + partialTick) / FADE));
    }

    /** Un coup : il part tout de suite, tient, puis rend la main au reste. */
    private static float hit(float t) { return t < 0 || t >= STRIKE ? 0 : SuppleBody.smooth(t / 0.9F) * SuppleBody.smooth((STRIKE - t) / 3); }

    private float yaw(AbstractClientPlayer player, float partialTick) {
        float head = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot);
        float yaw = Mth.rotLerp(w(FACE, partialTick), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), head), dash = w(DASH, partialTick);
        return dash > 0 ? Mth.rotLerp(dash, yaw, head + Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, wayO, way) - head), -90, 90)) : yaw;
    }

    private Stance stance(AbstractClientPlayer player, float partialTick) {
        float t = clock + partialTick, go = w(GO, partialTick), low = w(LOW, partialTick), fly = w(AIR, partialTick), dash = w(DASH, partialTick), slide = w(SLIDE, partialTick), seat = w(SIT, partialTick);
        float step = Mth.lerp(partialTick, strideO, stride), swim = player.getSwimAmount(partialTick), rest = w(REST, partialTick), up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        Stance s = SuppleMoves.stand(t);
        if (rest > 0) s.toward(SuppleMoves.rest(t), rest);
        if (go > 0 && low < 1) s.toward(SuppleMoves.run(step, w(FAST, partialTick)), go * (1 - low));
        if (go > 0 && low > 0) s.toward(SuppleMoves.prowl(step), go * low);
        if (slide > 0) s.toward(SuppleMoves.rest(t), slide);
        if (fly > 0) s.toward(SuppleMoves.leap(Mth.lerp(partialTick, old[RISE], now[RISE]), t), fly * (1 - slide));
        if (seat > 0) s.toward(SuppleMoves.sit(t), seat);
        if (swim > 0) s.toward(SuppleMoves.swim(t / 19), swim);
        if (dash > 0) s.toward(SuppleMoves.dash(t), dash);
        // a l'arret, tout le corps se fend ; en mouvement, seul le haut frappe
        float whole = (1 - go) * (1 - fly) * (1 - seat) * (1 - swim) * (1 - dash);
        strike(s, clock - struckBefore + partialTick, leftBefore, whole, up);
        strike(s, clock - struck + partialTick, left, whole, up);
        float use = w(USE, partialTick);
        if (use > 0) {
            boolean lefty = (player.getUsedItemHand() == InteractionHand.MAIN_HAND) == (player.getMainArm() == HumanoidArm.LEFT);
            Stance held = lefty ? s.mirror() : new Stance().toward(s, 1);
            SuppleMoves.hold(held, switch (player.getUseItem().getUseAnimation()) {
                case BLOCK -> Hold.SHIELD;
                case BOW, CROSSBOW -> Hold.BOW;
                case SPEAR -> Hold.THROW;
                default -> Hold.MOUTH;
            }, Mth.clamp(up, -60, 60));
            s.upper(lefty ? held.mirror() : held, use);
        }
        // il entre dans la forme, ou il la quitte
        float plain = gone > 0 ? SuppleBody.smooth((gone + partialTick) / FADE) : 1 - SuppleBody.smooth(t / 5);
        if (plain > 0) s.toward(SuppleMoves.plain(), plain);
        return s;
    }

    private static void strike(Stance s, float t, boolean left, float whole, float up) {
        float k = hit(t);
        if (k <= 0) return;
        Stance to = SuppleMoves.aim(SuppleMoves.strike(t), Mth.clamp(up, -55, 60) * SuppleBody.smooth(t / 1.4F));
        if (left) to = to.mirror();
        s.toward(to, k * whole).upper(to, k);
    }

    private SuppleBody body(AbstractClientPlayer player, float partialTick) {
        float head = Mth.clamp(Mth.wrapDegrees(yaw(player, partialTick) - Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot)), -80, 80), up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        float swim = player.getSwimAmount(partialTick);
        return new SuppleBody(stance(player, partialTick), slim(player), head, Mth.lerp(swim, Mth.clamp(up, -60 + 34 * w(REST, partialTick), 70), 45));
    }

    /** Pour l'essai en images : un autre skin que celui du joueur. */
    static PlayerSkin forced;

    private static PlayerSkin skin(AbstractClientPlayer player) { return forced != null ? forced : player.getSkin(); }

    private static boolean slim(AbstractClientPlayer player) { return skin(player).model() == PlayerSkin.Model.SLIM; }

    /** Les membres etires par une technique sont dessines a part (voir limb). */
    private static int whole(AbstractClientPlayer player) {
        int gum = ClientState.gum(player.getId()), all = (1 << SuppleBody.PARTS) - 1;
        for (int i = 0; i < 4; i++) if ((gum >> i & 1) != 0) all &= ~(1 << SuppleBody.RIGHT_ARM + i);
        return all;
    }

    // ------------------------------------------------------------------ dessiner

    /** Donne les facettes au jeu, telles quelles, d'une seule couleur, ou seulement celles qui tournent le dos (le lisere). */
    private record Brush(VertexConsumer out, PoseStack.Pose at, int color, int light, int overlay, boolean flat, boolean edge, boolean menu) implements SuppleBody.Sink {
        @Override
        public void quad(float[] p, float[] uv, float nx, float ny, float nz) {
            if (edge && !away(p, nx, ny, nz)) return;
            for (int i = 0; i < 4; i++) {
                out.addVertex(at, p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).setColor(color).setUv(flat ? SurgeFx.WHITE_U : uv[i * 2], flat ? SurgeFx.WHITE_V : uv[i * 2 + 1]).setOverlay(overlay).setLight(light)
                        .setNormal(at, edge ? 0 : nx, edge ? 1 : ny, edge ? 0 : nz);
            }
        }

        private boolean away(float[] p, float nx, float ny, float nz) {
            Vector3f n = at.normal().transform(new Vector3f(nx, ny, nz));
            // dans l'inventaire, on le regarde tout droit
            if (menu) return n.z < 0;
            Vector3f c = at.pose().transformPosition(new Vector3f((p[0] + p[6]) / 2, (p[1] + p[7]) / 2, (p[2] + p[8]) / 2));
            return c.dot(n) > 0;
        }
    }

    /** Le corps : le skin, un voile rose par-dessus, un lisere rose autour. "parts" : les morceaux voulus ; "menu" : dessine dans un ecran, pas dans le monde. */
    private static void paint(SuppleBody body, int parts, PlayerSkin skin, float glow, PoseStack.Pose at, MultiBufferSource buffers, int light, int overlay, boolean menu) {
        SurgeSkin.Seen seen = SurgeSkin.of(skin);
        cover(body, parts, seen, new Brush(buffers.getBuffer(RenderType.entityTranslucent(skin.texture())), at, -1, light, overlay, false, false, menu));
        if (glow <= 0.01F || Glow.shadow()) return;
        cover(body, parts, seen, new Brush(buffers.getBuffer(RenderType.entityTranslucent(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) Math.min(170, 50 * glow), 255, 84, 168), light, OverlayTexture.NO_OVERLAY, true, false, menu));
        Brush edge = new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) Math.min(230, 165 * glow), 255, 122, 200), Glow.shaders() ? light : Glow.light(), OverlayTexture.NO_OVERLAY, true, true, menu);
        for (int part = 0; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            boolean worn = seen.worn()[part];
            body.skin(part, false, part == SuppleBody.HEAD ? worn ? 0.82F : 0.36F : worn ? 0.56F : 0.36F, null, edge);
            if (part == SuppleBody.RIGHT_ARM || part == SuppleBody.LEFT_ARM) body.mitt(part, 0.2F, edge);
        }
    }

    private static void cover(SuppleBody body, int parts, SurgeSkin.Seen seen, Brush brush) {
        for (int part = 0; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            body.skin(part, false, 0, null, brush);
            if (part == SuppleBody.RIGHT_ARM || part == SuppleBody.LEFT_ARM) body.fingers(part, 0, seen.pixels(), brush);
            // sans connaitre les pixels, un voile couvrirait aussi ceux qui sont transparents
            if (seen.pixels() != null || !brush.flat) body.skin(part, true, part == SuppleBody.HEAD ? 0.5F : 0.25F, seen.pixels(), brush);
        }
    }

    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        SurgeBody b = of(player);
        float yaw = b.yaw(player, partialTick), tall = player.getScale(), glow = b.glow(partialTick), swim = player.getSwimAmount(partialTick);
        SuppleBody body = b.body(player, partialTick);
        int parts = whole(player);
        boolean menu = Math.abs(pose.last().pose().determinant3x3()) > 4, world = !menu && !Glow.shadow();
        pose.pushPose();
        // le jeu enfonce un joueur accroupi de deux pixels ; ici sa pose a deja sa hauteur
        if (player.isCrouching()) pose.translate(0, tall / 8, 0);
        if (world && player.onGround() && glow > 0) SurgeFx.ground(pose, buffers, Math.min(1.6F, glow), light);
        pose.pushPose();
        if ((ClientState.gum(player.getId()) & 16) != 0) BodyRender.spin(player, partialTick, pose, 1);
        ZoanShot.face(pose, yaw, 0);
        if (swim > 0) {
            pose.mulPose(Axis.XP.rotationDegrees((-90 - (player.isInWater() ? player.getViewXRot(partialTick) : 0)) * swim));
            if (player.isVisuallySwimming()) pose.translate(0, -1, 0.3F);
        }
        pose.scale(PIXEL * tall, PIXEL * tall, PIXEL * tall);
        paint(body, parts, skin(player), glow, pose.last(), buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0), menu);
        SurgeGear.draw(player, body, parts, pose, buffers, light);
        if (world) {
            b.crescents(body, b.struckBefore, b.leftBefore, parts, partialTick, pose, buffers, light);
            b.crescents(body, b.struck, b.left, parts, partialTick, pose, buffers, light);
        }
        pose.popPose();
        if (world) {
            float dash = b.w(DASH, partialTick), a = Mth.rotLerp(partialTick, b.wayO, b.way) * Mth.DEG_TO_RAD;
            SurgeFx.streaks(pose, buffers, -Mth.sin(a), Mth.cos(a), dash, b.clock + partialTick, light);
            b.fx.draw(player, partialTick, pose, buffers, light);
        }
        pose.popPose();
        if (world) NamePlate.draw(player, pose, buffers, light);
    }

    private void crescents(SuppleBody body, int since, boolean left, int parts, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        int part = left ? SuppleBody.LEFT_ARM : SuppleBody.RIGHT_ARM;
        float t = clock - since + partialTick;
        if (t < 0.9F || t > STRIKE || (parts >> part & 1) == 0) return;
        float[] fist = body.point(part, 11, 0, 0, 0), elbow = body.point(part, 8, 0, 0, 0);
        SurgeFx.crescents(pose.last(), buffers, fist, new float[]{fist[0] - elbow[0], fist[1] - elbow[1], fist[2] - elbow[2]}, (t - 0.9F) / (STRIKE - 1.4F), light);
    }

    // ------------------------------------------------------------------ les membres etires

    private static float number(double from, double to, float t) { return (float) Mth.lerp(t, from, to); }

    /** Un membre etire par une technique : le meme corps souple, de son epaule jusqu'au bout. Le repere est au GumEntity, sans rotation. */
    static boolean limb(GumEntity gum, AbstractClientPlayer owner, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (!shown(owner)) return false;
        SurgeBody b = of(owner);
        int part = switch (gum.limb()) {
            case RIGHT_ARM -> SuppleBody.RIGHT_ARM;
            case LEFT_ARM -> SuppleBody.LEFT_ARM;
            case RIGHT_LEG -> SuppleBody.RIGHT_LEG;
            default -> SuppleBody.LEFT_LEG;
        };
        boolean arm = part < SuppleBody.RIGHT_LEG;
        float thick = Math.max(0.1F, gum.thick()), k = PIXEL * thick;
        Vec3 aim = Vec3.directionFromRotation(Mth.rotLerp(partialTick, gum.xRotO, gum.getXRot()), Mth.rotLerp(partialTick, gum.yRotO, gum.getYRot())).scale(Math.max(0.2F, gum.length()));
        Vector3f root = new Vector3f();
        // la scie fait tourner tout le corps : le bras part de la ou le serveur le dit
        if ((ClientState.gum(owner.getId()) & 16) == 0) {
            float[] j = b.body(owner, partialTick).at[part][arm ? 2 : 0];
            root.set(j[0], j[1], j[2]).mul(PIXEL * owner.getScale()).rotateY((180 - b.yaw(owner, partialTick)) * Mth.DEG_TO_RAD);
            root.add(number(owner.xOld, owner.getX(), partialTick) - number(gum.xOld, gum.getX(), partialTick), number(owner.yOld, owner.getY(), partialTick) - number(gum.yOld, gum.getY(), partialTick),
                    number(owner.zOld, owner.getZ(), partialTick) - number(gum.zOld, gum.getZ(), partialTick));
            if (root.length() > 2) root.set(0);
        }
        Vector3f reach = new Vector3f((float) aim.x, (float) aim.y, (float) aim.z).sub(root).div(k);
        pose.pushPose();
        pose.translate(root.x, root.y, root.z);
        pose.scale(k, k, k);
        paint(stretched(part, slim(owner), reach, Stance.BACK, 0), 1 << part, skin(owner), b.glow(partialTick), pose.last(), buffers, light, OverlayTexture.NO_OVERLAY, false);
        pose.popPose();
        return true;
    }

    /** Un bras ou une jambe, de l'origine jusqu'a ce point (en pixels), avec le poing ou le pied dans le prolongement ; "bend" : de combien il reste plie. */
    private static SuppleBody stretched(int part, boolean slim, Vector3f to, int grip, float bend) {
        boolean arm = part < SuppleBody.RIGHT_LEG;
        int side = part - (arm ? SuppleBody.RIGHT_ARM : SuppleBody.RIGHT_LEG);
        float far = Math.max(1, to.length()), pitch = -90 - (float) Math.toDegrees(Math.asin(Mth.clamp(to.y / far, -1, 1))), turn = (float) Math.toDegrees(Math.atan2(-to.x, -to.z)), x = side == 0 ? 1 : -1;
        Stance s = new Stance().grip(grip, grip);
        if (arm) s.hand(side, to.x, to.y, to.z, pitch, turn, 0, x * 0.4F, -1, 0.1F).longer(Math.max(-0.7F, (far - 2.4F) / 7.6F - 1 + bend), 0);
        else s.foot(side, to.x, to.y, to.z, pitch, turn, 0, 0, 1, 0).longer(0, Math.max(-0.7F, (far - 2.6F) / 9 - 1 + bend));
        return new SuppleBody(s, slim, part, 0, 0, 0);
    }

    // ------------------------------------------------------------------ par ses propres yeux

    /** Son avant-bras teinte de rose et fumant ; quand c'est l'autre poing qui frappe, on le voit partir aussi. */
    static void eyes(RenderHandEvent event, AbstractClientPlayer player) {
        SurgeBody b = of(player);
        float partial = event.getPartialTick(), t = b.clock + partial, glow = b.glow(partial), sway = Mth.sin(t * 0.143F);
        PoseStack pose = event.getPoseStack();
        MultiBufferSource buffers = event.getMultiBufferSource();
        int light = event.getPackedLight();
        for (int side = 0; side < 2; side++) {
            boolean left = side == 1, main = left == (player.getMainArm() == HumanoidArm.LEFT);
            float hit = Math.max(b.left == left ? hit(t - b.struck) * SuppleBody.smooth((t - b.struck) / 1.7F) : 0, b.leftBefore == left ? hit(t - b.struckBefore) : 0), x = left ? -1 : 1;
            if (!main && hit <= 0) continue;
            float drop = event.getEquipProgress() * 10 + (main ? 0 : 9 * (1 - hit));
            Vector3f root = new Vector3f(x * Mth.lerp(hit, 12, 9.5F), Mth.lerp(hit, -15.5F, -12.5F) - drop, Mth.lerp(hit, 3, -1));
            Vector3f tip = new Vector3f(x * Mth.lerp(hit, 7.8F, 1.7F), Mth.lerp(hit, -8.6F + 0.16F * sway, -3.6F) - drop, Mth.lerp(hit, -12.6F, -23));
            pose.pushPose();
            pose.scale(PIXEL, PIXEL, PIXEL);
            pose.translate(root.x, root.y, root.z);
            int part = left ? SuppleBody.LEFT_ARM : SuppleBody.RIGHT_ARM;
            SuppleBody arm = stretched(part, slim(player), new Vector3f(tip).sub(root), Stance.BACK, 0.03F * (1 - hit));
            paint(arm, 1 << part, skin(player), glow, pose.last(), buffers, light, OverlayTexture.NO_OVERLAY, false);
            float[] fist = arm.point(part, 11, 0, 0, 0), elbow = arm.point(part, 8, 0, 0, 0);
            float since = t - (b.left == left ? b.struck : b.struckBefore);
            if (since > 0.9F && since < STRIKE) SurgeFx.crescents(pose.last(), buffers, fist, new float[]{fist[0] - elbow[0], fist[1] - elbow[1], fist[2] - elbow[2]}, (since - 0.9F) / (STRIKE - 1.4F), light);
            pose.popPose();
            // un peu de vapeur monte de l'avant-bras
            VertexConsumer out = buffers.getBuffer(RenderType.entityTranslucent(SurgeFx.SHEET));
            for (int i = 0; i < 3 && glow > 0.4F; i++) {
                float life = (t / 26 + i / 3F) % 1, along = 0.25F + 0.27F * i, seed = (Mth.floor(t / 26 + i / 3F) * 0.37F + i * 0.31F) % 1;
                SurgeFx.wisp(pose.last(), out, new Vector3f(0, 0, 1), PIXEL * Mth.lerp(along, tip.x, root.x) + x * (seed - 0.5F) * 0.08F, PIXEL * (Mth.lerp(along, tip.y, root.y) + 2) + 0.19F * life, PIXEL * Mth.lerp(along, tip.z, root.z), 0, 0, life, 0.42F, seed, light);
            }
        }
    }
}
