package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.GearForm;
import net.lecailloue.onepiece.GumEntity;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.client.SuppleBody.Stance;
import net.lecailloue.onepiece.client.SuppleMoves.Hold;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.core.BlockPos;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Vector3f;
import org.lwjgl.glfw.GLFW;

import java.util.HashMap;
import java.util.Map;

/**
 * La seconde forme du caoutchouc, "Surpression" : le joueur garde son skin et sa taille, mais son corps devient souple (SuppleBody) et un peu
 * plus muscle. A l'arret il s'accroupit, un poing au sol et une main sur le genou ; il court couche vers l'avant, dashe, et frappe un poing
 * apres l'autre. Une teinte rosee, un lisere rose, de la vapeur blanche et des carres roses l'entourent tout le temps (SurgeFx).
 *
 * La Fulgurance elastique est le meme corps, encore plus muscle et sans teinte : des gants et des bottes de cristal (SuppleBody.crystal), des
 * rubans de vapeur (SteamRibbon), et des bras qui s'etirent (SnakeArm). Partout ici, "snake".
 */
final class SurgeBody {
    /** Un pixel du skin, en blocs. */
    static final float PIXEL = 0.9375F / 16;
    private static final int REST = 0, GO = 1, FAST = 2, LOW = 3, AIR = 4, RISE = 5, DASH = 6, SLIDE = 7, SIT = 8, FACE = 9, USE = 10, RIGHT = 11, LEFT = 12, BOUND = 13, COUNT = 14;
    /** En combien de ticks il redevient comme avant ; combien dure un coup ; au bout de combien de ticks sans bouger il s'accroupit. */
    private static final int FADE = 8, STRIKE = 7, STILL = 4;
    /** La Fulgurance : la montee de l'energie, quand le cristal commence a sortir, et combien de ticks separent deux coups de la rafale. */
    private static final int RISING = 16, HARDEN = 7, FLURRY = 3;
    /** Sous cette part du chemin, un poing envoye au loin n'est encore qu'un coup ordinaire. */
    private static final float NEAR = 0.05F;
    /** Au-dela de cette vitesse (blocs par tick), c'est un dash ; et bien au-dela, une teleportation. */
    private static final float RUSH = 0.95F, JUMP = 8;
    /** D'ou part la vapeur : morceau, rangee, et ou dans la section. */
    private static final float[][] VENTS = {{SuppleBody.RIGHT_ARM, 0.6F, 0.6F, 0.6F}, {SuppleBody.LEFT_ARM, 0.6F, -0.6F, 0.6F}, {SuppleBody.TORSO, 1.5F, 0.6F, 1}, {SuppleBody.TORSO, 2, -0.6F, 1},
            {SuppleBody.TORSO, 6, 0.1F, 1}, {SuppleBody.TORSO, 9, -0.3F, 1}, {SuppleBody.RIGHT_ARM, 6, 0.7F, 0.7F}, {SuppleBody.LEFT_ARM, 6, -0.7F, 0.7F}, {SuppleBody.RIGHT_LEG, 5.6F, 1, 0.2F},
            {SuppleBody.LEFT_LEG, 5.6F, -1, 0.2F}, {SuppleBody.RIGHT_LEG, 9, 1, 0.3F}, {SuppleBody.LEFT_LEG, 9, -1, 0.3F}, {SuppleBody.RIGHT_ARM, 2.5F, 1, 0.3F}, {SuppleBody.LEFT_ARM, 2.5F, -1, 0.3F}};
    private static final Map<Integer, SurgeBody> ALL = new HashMap<>();

    private final SurgeFx fx = new SurgeFx();
    private final float[] now = new float[COUNT], old = new float[COUNT];
    private int clock, gone, idle, air, struck = -100, struckBefore = -100;
    private boolean left = true, leftBefore;
    private float stride, strideO, way, wayO, windX, windY, windZ, steam, sparks;
    private boolean snake, squat;
    private int snakeAt;
    private float crystal, crystalO;
    /** Jusqu'ou partent les poings de ses deux derniers coups, en blocs depuis ses yeux (0 : des coups ordinaires). */
    private float far, farBefore;
    /** Ses deux derniers grands bonds, et la jambe qui a pousse ; la fin de la rafale ; l'heure du dernier geste annonce par le serveur. */
    private int boundAt = -100, boundBefore = -100, flurryTo, told = -1;
    private boolean boundLeft;
    private final SteamRibbon[] ribbons = new SteamRibbon[SuppleMoves.RIBBONS];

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
        int gum = ClientState.gum(player.getId());
        boolean seat = player.isPassenger(), wet = player.isInWater(), using = player.isUsingItem(), stretched = (gum & 31) != 0;
        if (snake != (on && ClientState.snake(player.getId()))) {
            snake = !snake;
            snakeAt = clock;
        }
        crystalO = crystal;
        crystal = Mth.clamp(crystal + (snake && clock - snakeAt >= HARDEN ? 0.13F : snake ? 0 : -0.2F), 0, 1);
        air = player.onGround() || wet || seat || player.onClimbable() ? 0 : air + 1;
        // ce que le serveur annonce : la rafale, sa fin, ou un grand bond
        int at = ClientState.gearPoseAt(player.getId());
        if (at != told) {
            told = at;
            GearForm.Pose what = ClientState.gearPoseAge(player.getId()) < 3 ? ClientState.gearPose(player.getId()) : GearForm.Pose.REST;
            squat = what == GearForm.Pose.SQUAT;
            if (what == GearForm.Pose.BARRAGE) flurryTo = clock + 62;
            else if (what != GearForm.Pose.BOUND) flurryTo = 0;
            else if (snake) {
                boundBefore = boundAt;
                boundAt = clock;
                boundLeft = !boundLeft;
                SteamCloud.add(player);
            }
        }
        boolean flurry = snake && clock < flurryTo;
        // un coup part : un poing puis l'autre, ou toujours la main qui tient quelque chose
        if (player.swinging && player.swingTime <= 0 && clock - struck > 1) {
            struckBefore = struck;
            leftBefore = left;
            farBefore = far;
            struck = clock;
            // a mains nues : le bras s'etire jusqu'a ce qu'il vise, bien plus loin dans la Fulgurance
            far = !flurry && player.getMainHandItem().isEmpty() && player.swingingArm == InteractionHand.MAIN_HAND ? aimed(player, snake ? 7 : 2.6F) : 0;
            boolean main = player.getMainArm() == HumanoidArm.LEFT;
            left = player.getMainHandItem().isEmpty() && player.getOffhandItem().isEmpty() ? clock - struckBefore > 30 ? main : !left : main == (player.swingingArm == InteractionHand.MAIN_HAND);
        }
        // la rafale : ses deux poings a tour de role, sans arret
        if (flurry && clock - struck >= FLURRY) {
            struckBefore = struck;
            leftBefore = left;
            farBefore = far;
            struck = clock;
            left = !left;
            far = 0;
        }
        go(RIGHT, snake && (gum & 1) != 0, 0.6F, 0.25F);
        go(LEFT, snake && (gum & 2) != 0, 0.6F, 0.25F);
        idle = flat < 0.012F && player.onGround() && !wet && !seat && !using && !stretched && clock - struck > 12 ? idle + 1 : 0;

        // un grand bond va presque aussi vite qu'un dash
        boolean bounding = clock - boundAt < 22 && air > 0, rush = flat > (bounding ? 1.5F * RUSH : RUSH);
        float to = (float) Math.toDegrees(Math.atan2(-dx, dz));
        // vers l'arriere, il ne se retourne pas : il glisse accroupi, le poing au sol
        boolean back = rush && Math.abs(Mth.wrapDegrees(to - player.yHeadRot)) > 110;
        wayO = way;
        if (rush && !back || bounding && flat > 0.2F) {
            boolean first = now[DASH] == 0 && now[BOUND] == 0;
            way = first ? to : Mth.rotLerp(0.5F, way, to);
            if (first) wayO = way;
        }
        go(BOUND, bounding, 0.6F, 0.2F);
        go(DASH, rush && !back, 0.5F, 0.2F);
        go(SLIDE, back, 0.5F, 0.14F);
        go(REST, idle > STILL, 0.2F, 0.34F);
        go(GO, flat > 0.02F && air < 3 && !seat, 0.34F, 0.3F);
        now[FAST] += Mth.clamp(Mth.clamp((flat - 0.28F) / 0.14F, 0, 1) - now[FAST], -0.2F, 0.25F);
        go(LOW, player.isCrouching() || squat && snake, 0.3F, 0.3F);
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
        if (snake) scarf(player);
        if (on && shown(player) && !player.isUnderWater() && player.getSwimAmount(1) < 0.5F && Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(player.position()) < 56 * 56) breathe(player, flat);
    }

    /** La vapeur sort du corps sans arret : une grosse bouffee en entrant dans la forme, plus quand il court et a chaque coup. */
    private void breathe(AbstractClientPlayer player, float flat) {
        if (SteamPuff.blinds(player)) return;
        // la Fulgurance a ses rubans : moins de volutes, sauf pendant que l'energie monte
        boolean rising = snake && clock - snakeAt < RISING;
        steam += clock < 4 ? 6 : rising ? 1.8F : (0.5F + Math.min(1.2F, flat * 1.7F) + (clock - struck < 3 ? 0.7F : 0)) * (snake ? 0.4F : 1);
        sparks += clock < 4 ? 5 : rising ? 1.5F : 0.34F + Math.min(0.7F, flat);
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

    /** Ses rubans de vapeur : on les fait naitre s'ils manquent, et on les retient. */
    private void scarf(AbstractClientPlayer player) {
        if (SteamPuff.sprites == null || player.isUnderWater()) return;
        for (int i = 0; i < ribbons.length; i++) {
            if (ribbons[i] == null || !ribbons[i].isAlive()) Minecraft.getInstance().particleEngine.add(ribbons[i] = new SteamRibbon(player, i));
            ribbons[i].keep(windX, windZ);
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
        return flash * (0.92F + 0.08F * Mth.sin(t * 0.285F)) * (gone == 0 ? 1 : Math.max(0, 1 - (gone + partialTick) / FADE)) * (1 - serpent(partialTick));
    }

    /** De 0 (la seconde forme) a 1 (la Fulgurance). */
    private float serpent(float partialTick) {
        if (snakeAt == 0 && !snake) return 0;
        float t = SuppleBody.smooth((clock - snakeAt + partialTick) / 6);
        return snake ? t : 1 - t;
    }

    /** Son aspect : la teinte rose, le cristal qui sort (de 0 a 1), et l'eclat rouge quand il durcit. */
    record Look(float glow, float crystal, float flash) {}

    private Look look(float partialTick) {
        float t = clock - snakeAt + partialTick - HARDEN;
        return new Look(glow(partialTick), SuppleBody.smooth(Mth.lerp(partialTick, crystalO, crystal)), snake && t > 0 && t < 12 ? SuppleBody.smooth(t / 3) * SuppleBody.smooth((12 - t) / 8) : 0);
    }

    /** Un coup : il part tout de suite, tient, puis rend la main au reste. */
    private static float hit(float t) { return t < 0 || t >= STRIKE ? 0 : SuppleBody.smooth(t / 0.9F) * SuppleBody.smooth((STRIKE - t) / 3); }

    private float yaw(AbstractClientPlayer player, float partialTick) {
        float head = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot);
        float yaw = Mth.rotLerp(w(FACE, partialTick), Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), head), dash = Math.max(w(DASH, partialTick), w(BOUND, partialTick));
        return dash > 0 ? Mth.rotLerp(dash, yaw, head + Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, wayO, way) - head), -90, 90)) : yaw;
    }

    private Stance stance(AbstractClientPlayer player, float partialTick) {
        float t = clock + partialTick, go = w(GO, partialTick), low = w(LOW, partialTick), fly = w(AIR, partialTick), dash = w(DASH, partialTick), slide = w(SLIDE, partialTick), seat = w(SIT, partialTick);
        float step = Mth.lerp(partialTick, strideO, stride), swim = player.getSwimAmount(partialTick), rest = w(REST, partialTick), up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        Stance s = SuppleMoves.stand(t);
        if (rest > 0) s.toward(SuppleMoves.rest(t), rest);
        float serpent = serpent(partialTick), since = snake ? clock - snakeAt + partialTick : RISING;
        if (serpent > 0) s.toward(SuppleMoves.hero(t), serpent);
        // l'energie monte : il se ramasse, les poings serres, puis se redresse d'un coup
        if (since < RISING) s.toward(SuppleMoves.gather(t), SuppleBody.smooth(since / 4) * SuppleBody.smooth((RISING - since) / 4));
        if (go > 0 && low < 1) s.toward(SuppleMoves.run(step, w(FAST, partialTick)), go * (1 - low));
        if (go > 0 && low > 0) s.toward(SuppleMoves.prowl(step), go * low);
        if (slide > 0) s.toward(SuppleMoves.rest(t), slide);
        if (fly > 0) s.toward(SuppleMoves.leap(Mth.lerp(partialTick, old[RISE], now[RISE]), t), fly * (1 - slide));
        float bound = w(BOUND, partialTick);
        if (bound > 0) {
            // d'une jambe sur l'autre : la fin d'un bond se fond dans l'appui du suivant
            float after = clock - boundAt + partialTick, chained = boundAt - boundBefore < 30 ? SuppleBody.smooth(after / 2.4F) : 1;
            if (chained < 1) s.toward(bounding(clock - boundBefore + partialTick, !boundLeft), bound);
            s.toward(bounding(after, boundLeft), bound * chained);
        }
        if (seat > 0) s.toward(SuppleMoves.sit(t), seat);
        if (swim > 0) s.toward(SuppleMoves.swim(t / 19), swim);
        if (dash > 0) s.toward(SuppleMoves.dash(t), dash);
        // a l'arret, tout le corps se fend ; en mouvement, seul le haut frappe
        float whole = (1 - go) * (1 - fly) * (1 - seat) * (1 - swim) * (1 - dash);
        // ses poings de cristal vont bien plus loin
        float reach = 1 + 0.6F * serpent;
        strike(s, clock - struckBefore + partialTick, leftBefore, whole, up, reach);
        strike(s, clock - struck + partialTick, left, whole, up, reach);
        for (int side = 0; side < 2; side++) {
            // un bras etire loin devant lui : il reste fendu tant que le poing n'est pas revenu
            float out = w(RIGHT + side, partialTick);
            if (out <= 0) continue;
            Stance to = SuppleMoves.aim(SuppleMoves.strike(3), Mth.clamp(up, -55, 60));
            if (side == 1) to = to.mirror();
            s.toward(to, out * whole).upper(to, out);
        }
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

    private static Stance bounding(float t, boolean left) { return left ? SuppleMoves.bound(t).mirror() : SuppleMoves.bound(t); }

    private static void strike(Stance s, float t, boolean left, float whole, float up, float reach) {
        float k = hit(t);
        if (k <= 0) return;
        Stance to = SuppleMoves.aim(SuppleMoves.further(SuppleMoves.strike(t), reach), Mth.clamp(up, -55, 60) * SuppleBody.smooth(t / 1.4F));
        if (left) to = to.mirror();
        s.toward(to, k * whole).upper(to, k);
    }

    private SuppleBody body(AbstractClientPlayer player, float partialTick) {
        float head = Mth.clamp(Mth.wrapDegrees(yaw(player, partialTick) - Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot)), -80, 80), up = -Mth.lerp(partialTick, player.xRotO, player.getXRot());
        float swim = player.getSwimAmount(partialTick);
        SuppleBody body = new SuppleBody(stance(player, partialTick), slim(player), head, Mth.lerp(swim, Mth.clamp(up, -60 + 34 * w(REST, partialTick) * (1 - serpent(partialTick)), 70), 45));
        body.bulk = 1 + BULK * serpent(partialTick);
        return body;
    }

    /** De combien ses muscles ressortent en plus dans la Fulgurance. */
    private static final float BULK = 0.7F;

    /** Pour l'essai en images : un autre skin que celui du joueur. */
    static PlayerSkin forced;

    static PlayerSkin skin(AbstractClientPlayer player) { return forced != null ? forced : player.getSkin(); }

    private static boolean slim(AbstractClientPlayer player) { return skin(player).model() == PlayerSkin.Model.SLIM; }

    /** Les membres etires par une technique sont dessines a part (voir limb). */
    private static int whole(AbstractClientPlayer player) {
        int gum = ClientState.gum(player.getId()), all = (1 << SuppleBody.PARTS) - 1;
        for (int i = 0; i < 4; i++) if ((gum >> i & 1) != 0) all &= ~(1 << SuppleBody.RIGHT_ARM + i);
        return all;
    }

    // ------------------------------------------------------------------ dessiner

    /** D'ou on le regarde : dans le monde, par ses propres yeux, ou dans un ecran comme l'inventaire. */
    private enum View {WORLD, EYES, MENU}

    /** Donne les facettes au jeu, telles quelles, d'une seule couleur, ou seulement celles qui tournent le dos (le lisere). */
    private record Brush(VertexConsumer out, PoseStack.Pose at, int color, int light, int overlay, boolean flat, boolean edge, View view) implements SuppleBody.Sink {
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
            if (view == View.MENU) return n.z < 0;
            Vector3f c = at.pose().transformPosition(new Vector3f((p[0] + p[6]) / 2, (p[1] + p[7]) / 2, (p[2] + p[8]) / 2));
            return c.dot(n) > 0;
        }
    }

    /** Le corps : le skin, un voile rose par-dessus, un lisere rose autour. "parts" : les morceaux voulus. */
    private static void paint(SuppleBody body, int parts, PlayerSkin skin, Look look, PoseStack.Pose at, MultiBufferSource buffers, int light, int overlay, View view) {
        SurgeSkin.Seen seen = SurgeSkin.of(skin);
        float glow = look.glow;
        // le cristal bien sorti cache les avant-bras et le bas des jambes
        int to = look.crystal > 0.98F ? SuppleBody.COVERED : 12;
        cover(body, parts, to, seen, new Brush(buffers.getBuffer(RenderType.entityTranslucent(skin.texture())), at, -1, light, overlay, false, false, view));
        crystal(body, parts, look, at, buffers, light, overlay, view);
        if (Glow.shadow()) return;
        if (look.flash > 0.01F) cover(body, parts, to, seen, new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) (150 * look.flash), 255, 150, 150), Glow.light(), OverlayTexture.NO_OVERLAY, true, false, view));
        if (glow <= 0.01F) return;
        cover(body, parts, to, seen, new Brush(buffers.getBuffer(RenderType.entityTranslucent(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) Math.min(170, 60 * glow), 255, 84, 168), light, OverlayTexture.NO_OVERLAY, true, false, view));
        Brush edge = new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) Math.min(230, 165 * glow), 255, 122, 200), Glow.light(), OverlayTexture.NO_OVERLAY, true, true, view);
        for (int part = 0; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            // de pres, il est bien plus fin
            float wide = view == View.EYES ? 0.1F : part == SuppleBody.HEAD ? 0.32F : 0.36F, cloth = !seen.worn()[part] ? 0 : part == SuppleBody.HEAD ? 0.5F : 0.22F;
            body.skin(part, false, wide + cloth, null, edge);
            if (part == SuppleBody.RIGHT_ARM || part == SuppleBody.LEFT_ARM) body.mitt(part, view == View.EYES ? 0.05F : 0.2F, edge);
        }
    }

    /** Les gants et les bottes de cristal : les facettes, leurs aretes qui brillent, et un lisere rouge. */
    private static void crystal(SuppleBody body, int parts, Look look, PoseStack.Pose at, MultiBufferSource buffers, int light, int overlay, View view) {
        if (look.crystal <= 0.02F) return;
        for (int pass = 0; pass < (Glow.shadow() ? 1 : 3); pass++) {
            Brush brush = switch (pass) {
                case 0 -> new Brush(buffers.getBuffer(RenderType.entityCutoutNoCull(SnakeArm.SHEET)), at, -1, light, overlay, false, false, view);
                case 1 -> new Brush(buffers.getBuffer(Glow.veil(SnakeArm.SHEET)), at, FastColor.ARGB32.color((int) (160 * look.crystal + 90 * look.flash), 255, 255, 255), Glow.light(), OverlayTexture.NO_OVERLAY, false, false, view);
                default -> new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color((int) (130 * look.crystal), 255, 52, 72), Glow.light(), OverlayTexture.NO_OVERLAY, true, true, view);
            };
            for (int part = SuppleBody.RIGHT_ARM; part < SuppleBody.PARTS; part++) if ((parts >> part & 1) != 0) body.crystal(part, look.crystal, pass < 2 ? 0 : view == View.EYES ? 0.08F : 0.26F, pass == 1, pass == 2, brush);
        }
    }

    /** "to" : jusqu'a quelle rangee dessiner les bras et les jambes. */
    private static void cover(SuppleBody body, int parts, int to, SurgeSkin.Seen seen, Brush brush) {
        for (int part = 0; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            boolean arm = part == SuppleBody.RIGHT_ARM || part == SuppleBody.LEFT_ARM;
            int end = part == SuppleBody.HEAD || part == SuppleBody.TORSO ? 12 : to;
            body.skin(part, false, 0, end, null, brush);
            if (arm && end == 12) body.fingers(part, 0, seen.pixels(), brush);
            // sans connaitre les pixels, un voile couvrirait aussi ceux qui sont transparents
            if (seen.pixels() != null || !brush.flat) body.skin(part, true, part == SuppleBody.HEAD ? 0.5F : 0.25F, end, seen.pixels(), brush);
        }
    }

    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        SurgeBody b = of(player);
        Look look = b.look(partialTick);
        float yaw = b.yaw(player, partialTick), tall = player.getScale(), glow = look.glow, swim = player.getSwimAmount(partialTick);
        SuppleBody body = b.body(player, partialTick);
        int parts = whole(player);
        for (int k = 0; k < 2; k++) if (b.sent(k, partialTick) > NEAR) parts &= ~(1 << SuppleBody.RIGHT_ARM + b.arm(k));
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
        paint(body, parts, skin(player), look, pose.last(), buffers, light, LivingEntityRenderer.getOverlayCoords(player, 0), menu ? View.MENU : View.WORLD);
        SurgeGear.draw(player, body, parts, look.crystal > 0.5F, pose, buffers, light);
        if (world) {
            b.crescents(body, b.struckBefore, b.leftBefore, parts, partialTick, pose, buffers);
            b.crescents(body, b.struck, b.left, parts, partialTick, pose, buffers);
        }
        pose.popPose();
        if (world) {
            float dash = Math.max(b.w(DASH, partialTick), 0.75F * b.w(BOUND, partialTick) * SuppleBody.smooth((16 - (b.clock - b.boundAt + partialTick)) / 8)), a = Mth.rotLerp(partialTick, b.wayO, b.way) * Mth.DEG_TO_RAD;
            SurgeFx.streaks(pose, buffers, -Mth.sin(a), Mth.cos(a), dash, b.clock + partialTick, b.snake);
            b.fx.draw(player, partialTick, pose, buffers, b.snake);
        }
        pose.popPose();
        if (!menu) for (int k = 0; k < 2; k++) b.send(player, k, body, yaw, partialTick, false, pose, buffers, light);
        if (world) NamePlate.draw(player, pose, buffers, light);
    }

    // ------------------------------------------------------------------ le poing envoye au loin d'un simple clic

    /** Jusqu'ou il part, depuis ses yeux : l'ennemi ou le mur qu'il vise a cette portee, ou "none" blocs. */
    static float aimed(AbstractClientPlayer player, float none) {
        Vec3 eye = player.getEyePosition(), far = player.getViewVector(1).scale(player.entityInteractionRange()), end = eye.add(far);
        HitResult wall = player.level().clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (wall.getType() != HitResult.Type.MISS) end = wall.getLocation();
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(player, eye, end, player.getBoundingBox().expandTowards(far).inflate(1), e -> !e.isSpectator() && e.isPickable() && !player.isPassengerOfSameVehicle(e), eye.distanceToSqr(end));
        return (float) Math.max(1, hit != null ? eye.distanceTo(hit.getLocation()) : wall.getType() != HitResult.Type.MISS ? eye.distanceTo(end) - 0.3 : none);
    }

    /** Le bras du dernier coup (0) ou de celui d'avant (1). */
    private int arm(int k) { return (k == 0 ? left : leftBefore) ? 1 : 0; }

    /** Ou en est ce poing : 0, pres de lui ; 1, au bout. */
    private float sent(int k, float partialTick) {
        float t = clock - (k == 0 ? struck : struckBefore) + partialTick;
        if ((k == 0 ? far : farBefore) <= 0 || t <= 0 || t >= STRIKE || k == 1 && left == leftBefore) return 0;
        return SuppleBody.smooth(t / 1.7F) * SuppleBody.smooth((STRIKE - t) / 4);
    }

    /** Le bras s'etire de son epaule jusqu'a ce qu'il visait : de cristal, ou de caoutchouc avec son skin. Le repere est a ses pieds, sans rotation ; "eyes" : par ses propres yeux. */
    private void send(AbstractClientPlayer player, int k, SuppleBody body, float yaw, float partialTick, boolean eyes, PoseStack pose, MultiBufferSource buffers, int light) {
        float go = sent(k, partialTick), t = clock - (k == 0 ? struck : struckBefore) + partialTick, tall = player.getScale();
        if (go <= NEAR) return;
        int side = arm(k);
        Vec3 feet = player.getPosition(partialTick), look = player.getViewVector(partialTick);
        Vector3f root, near, tip = player.getEyePosition(partialTick).subtract(feet).add(look.scale(k == 0 ? far : farBefore)).toVector3f();
        if (eyes) {
            root = SnakeArm.corner(player, side, partialTick).subtract(feet).toVector3f();
            near = look.scale(0.6).toVector3f().add(root);
        } else {
            float[] fist = body.point(SuppleBody.RIGHT_ARM + side, 11, 0, 0, 0);
            root = joint(player, side, partialTick);
            near = new Vector3f(fist[0], fist[1], fist[2]).mul(PIXEL * tall).rotateY((180 - yaw) * Mth.DEG_TO_RAD);
        }
        near.lerp(tip, go);
        if (snake) SnakeArm.punch(player, side, root, near, Mth.lerp(go, 0.3F, 0.7F) * tall, eyes, clock + partialTick, pose, buffers, light);
        else rubber(player, side, root, near, Mth.lerp(go, 1, 1.75F), look(partialTick), pose, buffers, light);
        if (Glow.shadow() || t < 0.9F) return;
        // les croissants, autour du gros poing
        float wide = PIXEL * 1.7F * tall;
        Vector3f way = new Vector3f(near).sub(root);
        pose.pushPose();
        pose.scale(wide, wide, wide);
        SurgeFx.crescents(pose.last(), buffers, new float[]{near.x / wide, near.y / wide, near.z / wide}, new float[]{way.x, way.y, way.z}, (t - 0.9F) / (STRIKE - 1.4F), snake);
        pose.popPose();
    }

    /** Un bras de caoutchouc avec son skin, de "root" a "tip" en blocs dans le repere courant, le poing "fist" fois plus gros. Sans "look", c'est la premiere forme : une fine couche transparente qui luit. */
    static void rubber(AbstractClientPlayer player, int side, Vector3f root, Vector3f tip, float fist, Look look, PoseStack pose, MultiBufferSource buffers, int light) {
        int part = SuppleBody.RIGHT_ARM + side;
        float k = PIXEL * player.getScale();
        Vector3f reach = new Vector3f(tip).sub(root).div(k);
        pose.pushPose();
        pose.translate(root.x, root.y, root.z);
        pose.scale(k, k, k);
        SuppleBody arm = SuppleBody.stretched(part, slim(player), reach.x, reach.y, reach.z, fist, 0);
        paint(arm, 1 << part, skin(player), look == null ? PLAIN : look, pose.last(), buffers, light, OverlayTexture.NO_OVERLAY, View.WORLD);
        if (look == null) gloss(arm, 1 << part, skin(player), pose.last(), buffers);
        pose.popPose();
    }

    private static final Look PLAIN = new Look(0, 0, 0);

    /** Le caoutchouc au naturel : une fine couche transparente qui luit, et un lisere clair. */
    private static void gloss(SuppleBody body, int parts, PlayerSkin skin, PoseStack.Pose at, MultiBufferSource buffers) {
        if (Glow.shadow()) return;
        cover(body, parts, 12, SurgeSkin.of(skin), new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color(30, 255, 240, 224), Glow.light(), OverlayTexture.NO_OVERLAY, true, false, View.WORLD));
        Brush edge = new Brush(buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), at, FastColor.ARGB32.color(110, 255, 232, 210), Glow.light(), OverlayTexture.NO_OVERLAY, true, true, View.WORLD);
        for (int part = SuppleBody.RIGHT_ARM; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            body.skin(part, false, 0.5F, null, edge);
            if (part < SuppleBody.RIGHT_LEG) body.mitt(part, 0.3F, edge);
        }
    }

    /** Par ses propres yeux, ces poings sont dessines dans le monde, pas avec la main. */
    static void far(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player || !mc.options.getCameraType().isFirstPerson()
                || mc.options.hideGui || mc.player.isInvisible() || !ALL.containsKey(mc.player.getId()) || !shown(mc.player)) return;
        SurgeBody b = of(mc.player);
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        if (b.sent(0, partial) <= NEAR && b.sent(1, partial) <= NEAR) return;
        Vec3 feet = mc.player.getPosition(partial).subtract(event.getCamera().getPosition());
        PoseStack pose = event.getPoseStack();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        int light = LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition()));
        pose.pushPose();
        pose.translate(feet.x, feet.y, feet.z);
        for (int k = 0; k < 2; k++) b.send(mc.player, k, null, 0, partial, true, pose, buffers, light);
        pose.popPose();
        buffers.endLastBatch();
    }

    private void crescents(SuppleBody body, int since, boolean left, int parts, float partialTick, PoseStack pose, MultiBufferSource buffers) {
        int part = left ? SuppleBody.LEFT_ARM : SuppleBody.RIGHT_ARM;
        float t = clock - since + partialTick;
        if (t < 0.9F || t > STRIKE || (parts >> part & 1) == 0) return;
        float[] fist = body.point(part, 11, 0, 0, 0), elbow = body.point(part, 8, 0, 0, 0);
        SurgeFx.crescents(pose.last(), buffers, fist, new float[]{fist[0] - elbow[0], fist[1] - elbow[1], fist[2] - elbow[2]}, (t - 0.9F) / (STRIKE - 1.4F), snake);
    }

    // ------------------------------------------------------------------ les membres etires

    private static float number(double from, double to, float t) { return (float) Mth.lerp(t, from, to); }

    /** L'attache d'un membre (0 : le bras droit, puis le gauche, la jambe droite, la gauche), par rapport a ses pieds, en blocs. */
    static Vector3f joint(AbstractClientPlayer owner, int limb, float partialTick) {
        SurgeBody b = of(owner);
        float[] j = b.body(owner, partialTick).at[SuppleBody.RIGHT_ARM + limb][limb < 2 ? 2 : 0];
        return new Vector3f(j[0], j[1], j[2]).mul(PIXEL * owner.getScale()).rotateY((180 - b.yaw(owner, partialTick)) * Mth.DEG_TO_RAD);
    }

    /** Le haut d'un bras dont tout le reste est etire (SnakeArm) : de cette epaule, vers la. */
    static void sleeve(AbstractClientPlayer owner, int side, Vector3f root, Vector3f way, PoseStack pose, MultiBufferSource buffers, int light) {
        int part = SuppleBody.RIGHT_ARM + side;
        float k = PIXEL * owner.getScale();
        pose.pushPose();
        pose.translate(root.x, root.y, root.z);
        pose.scale(k, k, k);
        SuppleBody arm = SuppleBody.stretched(part, slim(owner), way.x * 10, way.y * 10, way.z * 10, 1, 0);
        arm.bulk = 1 + BULK;
        cover(arm, 1 << part, SuppleBody.COVERED, SurgeSkin.of(skin(owner)), new Brush(buffers.getBuffer(RenderType.entityTranslucent(skin(owner).texture())), pose.last(), -1, light, OverlayTexture.NO_OVERLAY, false, false, View.WORLD));
        pose.popPose();
    }

    /** Un membre etire par une technique : le meme corps souple, de son epaule jusqu'au bout. Le repere est au GumEntity, sans rotation. */
    static boolean limb(GumEntity gum, AbstractClientPlayer owner, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        // la premiere forme aussi, mais sans ce corps-la : le membre part de la ou le serveur le dit
        boolean surge = shown(owner);
        if (!surge && ClientState.gear(owner.getId()) > 0) return false;
        int part = switch (gum.limb()) {
            case RIGHT_ARM -> SuppleBody.RIGHT_ARM;
            case LEFT_ARM -> SuppleBody.LEFT_ARM;
            case RIGHT_LEG -> SuppleBody.RIGHT_LEG;
            default -> SuppleBody.LEFT_LEG;
        };
        float k = PIXEL * owner.getScale();
        Vec3 aim = Vec3.directionFromRotation(Mth.rotLerp(partialTick, gum.xRotO, gum.getXRot()), Mth.rotLerp(partialTick, gum.yRotO, gum.getYRot())).scale(Math.max(0.2F, gum.length()));
        Vector3f root = new Vector3f();
        // la scie fait tourner tout le corps : le bras part de la ou le serveur le dit
        if (surge && (ClientState.gum(owner.getId()) & 16) == 0) {
            root.set(joint(owner, part - SuppleBody.RIGHT_ARM, partialTick));
            root.add(number(owner.xOld, owner.getX(), partialTick) - number(gum.xOld, gum.getX(), partialTick), number(owner.yOld, owner.getY(), partialTick) - number(gum.yOld, gum.getY(), partialTick),
                    number(owner.zOld, owner.getZ(), partialTick) - number(gum.zOld, gum.getZ(), partialTick));
            if (root.length() > 2) root.set(0);
        }
        Vector3f tip = aim.toVector3f();
        Minecraft mc = Minecraft.getInstance();
        if (mc.getCameraEntity() == owner && mc.options.getCameraType().isFirstPerson() && part < SuppleBody.RIGHT_LEG && gum.thick() < 1.4F * owner.getScale() && (ClientState.gum(owner.getId()) & 16) == 0) {
            // par ses propres yeux, un bras entre par le bas de l'image, au lieu de partir tout contre l'oeil ; court, il descend tout entier
            root.set(SnakeArm.corner(owner, part - SuppleBody.RIGHT_ARM, partialTick).subtract(Mth.lerp(partialTick, gum.xOld, gum.getX()), Mth.lerp(partialTick, gum.yOld, gum.getY()), Mth.lerp(partialTick, gum.zOld, gum.getZ())).toVector3f());
            tip.add(new Vector3f(root).mul(1 - Mth.clamp(gum.length() / 4, 0, 1)));
        }
        Vector3f reach = tip.sub(root).div(k);
        pose.pushPose();
        pose.translate(root.x, root.y, root.z);
        pose.scale(k, k, k);
        // un poing bien visible au bout du bras, sauf s'il est deja enorme
        float thick = Math.max(1, gum.thick() / owner.getScale());
        SuppleBody limb = SuppleBody.stretched(part, slim(owner), reach.x, reach.y, reach.z, part < SuppleBody.RIGHT_LEG && thick < 1.4F ? 1.4F : thick, 0);
        paint(limb, 1 << part, skin(owner), surge ? of(owner).look(partialTick) : PLAIN, pose.last(), buffers, light, OverlayTexture.NO_OVERLAY, View.WORLD);
        if (!surge) gloss(limb, 1 << part, skin(owner), pose.last(), buffers);
        pose.popPose();
        return true;
    }

    // ------------------------------------------------------------------ par ses propres yeux

    /** Son avant-bras teinte de rose et fumant ; quand c'est l'autre poing qui frappe, on le voit partir aussi. */
    static void eyes(RenderHandEvent event, AbstractClientPlayer player) {
        SurgeBody b = of(player);
        Look look = b.look(event.getPartialTick());
        float partial = event.getPartialTick(), t = b.clock + partial, glow = Math.max(look.glow, look.crystal), sway = Mth.sin(t * 0.143F);
        PoseStack pose = event.getPoseStack();
        MultiBufferSource buffers = event.getMultiBufferSource();
        int light = event.getPackedLight();
        for (int side = 0; side < 2; side++) {
            boolean left = side == 1, main = left == (player.getMainArm() == HumanoidArm.LEFT);
            float hit = Math.max(b.left == left ? hit(t - b.struck) * SuppleBody.smooth((t - b.struck) / 1.7F) : 0, b.leftBefore == left ? hit(t - b.struckBefore) : 0), x = left ? -1 : 1;
            // ce bras-la est etire loin devant lui (SnakeArm)
            if (!main && hit <= 0 || b.snake && (ClientState.gum(player.getId()) >> side & 1) != 0 || b.arm(0) == side && b.sent(0, partial) > NEAR || b.arm(1) == side && b.sent(1, partial) > NEAR) continue;
            float drop = event.getEquipProgress() * 10 + (main ? 0 : 9 * (1 - hit));
            float[] at = SuppleMoves.eyes(hit, drop - 0.16F * sway, x);
            int part = left ? SuppleBody.LEFT_ARM : SuppleBody.RIGHT_ARM;
            pose.pushPose();
            pose.scale(PIXEL, PIXEL, PIXEL);
            pose.translate(at[0], at[1], at[2]);
            SuppleBody arm = SuppleBody.stretched(part, slim(player), at[3] - at[0], at[4] - at[1], at[5] - at[2], 1, 0.03F * (1 - hit));
            arm.bulk = 1 + 0.4F * BULK * b.serpent(partial);
            paint(arm, 1 << part, skin(player), look, pose.last(), buffers, light, OverlayTexture.NO_OVERLAY, View.EYES);
            float[] fist = arm.point(part, 11, 0, 0, 0), elbow = arm.point(part, 8, 0, 0, 0);
            float since = t - (b.left == left ? b.struck : b.struckBefore);
            if (since > 0.9F && since < STRIKE) SurgeFx.crescents(pose.last(), buffers, fist, new float[]{fist[0] - elbow[0], fist[1] - elbow[1], fist[2] - elbow[2]}, (since - 0.9F) / (STRIKE - 1.4F), b.snake);
            pose.popPose();
            // un peu de vapeur monte de l'avant-bras
            VertexConsumer out = buffers.getBuffer(RenderType.entityTranslucent(SurgeFx.SHEET));
            for (int i = 0; i < 3 && glow > 0.4F; i++) {
                float life = (t / 26 + i / 3F) % 1, along = 0.25F + 0.27F * i, seed = (Mth.floor(t / 26 + i / 3F) * 0.37F + i * 0.31F) % 1;
                SurgeFx.wisp(pose.last(), out, new Vector3f(0, 0, 1), PIXEL * Mth.lerp(along, at[3], at[0]) + x * (seed - 0.5F) * 0.08F, PIXEL * (Mth.lerp(along, at[4], at[1]) + 2) + 0.19F * life, PIXEL * Mth.lerp(along, at[5], at[2]), life, 0.42F, seed, SurgeFx.white(light));
            }
        }
    }
}
