package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.DragonForm;
import net.lecailloue.onepiece.StormDragon;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Le corps d'un joueur change en dragon : ce qui se poursuit d'un tick a l'autre. Il s'etire quand le joueur avance, son dos
 * passe la ou sa tete est passee ; il s'enroule quand le joueur s'arrete. La tete suit le regard.
 */
final class DragonBody {
    private static final Map<Integer, DragonBody> ALL = new HashMap<>();

    private final StormDragon.Trail trail = new StormDragon.Trail();
    private float course, courseO, slope, slopeO, fly, flyO, near, nearO, stride, strideO;
    private int clock, still, action, last, start, drawn = -100;
    private boolean turning;
    /** La gueule et le sens du jet, releves la derniere fois que le corps a ete dessine. */
    private Vec3 mouth = Vec3.ZERO, jet = Vec3.ZERO;

    private DragonBody(AbstractClientPlayer player) {
        course = courseO = player.getYRot();
        near = nearO = StormDragon.nearGround(player.level(), player);
    }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            int form = ClientState.dragon(player.getId());
            if (form == DragonForm.HUMAN) {
                if (ALL.remove(player.getId()) != null) player.noCulling = false;
                continue;
            }
            // le corps depasse de beaucoup la boite du joueur : il se dessine meme quand elle sort de l'ecran
            player.noCulling = true;
            ALL.computeIfAbsent(player.getId(), id -> new DragonBody(player)).step(player, form);
        }
        ALL.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private float age() { return (clock - start) * DragonForm.SPEED; }

    private void step(AbstractClientPlayer player, int form) {
        clock++;
        int now = form == DragonForm.BREATH ? StormDragon.BREATH : form == DragonForm.STORM ? StormDragon.STORM : StormDragon.NONE;
        if (now != last && now != StormDragon.NONE) {
            action = now;
            start = clock;
        }
        last = now;
        if (age() > StormDragon.ACTION_TIME) action = StormDragon.NONE;

        Vec3 step = player.position().subtract(player.xo, player.yo, player.zo);
        double flat = step.horizontalDistance();
        // monter ou descendre tout droit ne le deroule pas, sauf en pique
        still = flat > 0.07 || Math.abs(step.y) > 0.9 ? 0 : still + 1;
        // le corps va dans le sens de la marche ; en reculant, il garde la tete devant
        float gaze = player.getYRot(), want = gaze;
        if (flat > 0.07) {
            float way = (float) (Mth.atan2(-step.x, step.z) * Mth.RAD_TO_DEG);
            if (Math.abs(Mth.wrapDegrees(way - gaze)) < 115) want = way;
        }
        float gap = Mth.wrapDegrees(want - course);
        // sur place, il ne se tourne que si le regard s'eloigne vraiment
        turning = still < 8 || Math.abs(gap) > 35 || turning && Math.abs(gap) > 4;
        courseO = course;
        if (turning) course += Mth.clamp(gap * 0.35F, -11, 11);
        slopeO = slope;
        slope = Mth.approach(slope, still < 3 ? (float) Mth.clamp(-Mth.atan2(step.y, Math.max(flat, 0.08)) * Mth.RAD_TO_DEG, -55, 55) : 0, 4);
        flyO = fly;
        boolean coil = still > 8 || action == StormDragon.STORM;
        fly = Mth.clamp(fly + (coil ? action == StormDragon.STORM ? -0.12F : -0.06F : 0.07F), 0, 1);
        nearO = near;
        near += (StormDragon.nearGround(player.level(), player) - near) * 0.2F;
        strideO = stride;
        stride += (0.55F + 0.9F * (float) Math.min(step.length(), 1.6)) / 20F;
        trail.add(player.position(), course, slope);

        float age = age();
        if (action == StormDragon.BREATH && age >= StormDragon.FIRE_FROM && age <= StormDragon.FIRE_TO) {
            // vu de l'interieur (premiere personne), le feu part de sous les yeux
            Vec3 look = player.getLookAngle();
            boolean seen = clock - drawn < 3;
            StormDragon.flames(player.level(), seen ? mouth : player.getEyePosition().add(look.scale(2.4)).add(0, -1.3, 0), seen ? jet : look, step, 1.25F, clock);
        }
        if (action == StormDragon.STORM && age > 8 && age < 74) StormDragon.sparks(player.level(), player.position());
        if (fly > 0.6F && !trail.empty()) StormDragon.wisp(player.level(), trail);
    }

    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        DragonBody b = ALL.get(player.getId());
        // le tout premier instant : le corps nait au prochain tick
        if (b == null) return;
        Minecraft mc = Minecraft.getInstance();
        StormDragonRenderer.Shot s = new StormDragonRenderer.Shot();
        s.partialTick = partialTick;
        s.time = b.clock + partialTick;
        s.stride = Mth.lerp(partialTick, b.strideO, b.stride);
        float fly = Mth.lerp(partialTick, b.flyO, b.fly);
        s.fly = fly * fly * (3 - 2 * fly);
        s.near = Mth.lerp(partialTick, b.nearO, b.near);
        s.action = b.action;
        s.since = (b.clock - b.start + partialTick) * DragonForm.SPEED;
        s.act = StormDragonRenderer.strength(s.action, s.since);
        s.yaw = Mth.lerp(partialTick, b.courseO, b.course);
        s.pitch = Mth.lerp(partialTick, b.slopeO, b.slope) * s.fly;
        // la tete vise ce que le joueur regarde ; le jet part vingt-quatre degres plus bas que le museau
        float fire = s.action == StormDragon.BREATH ? s.act : 0, roar = s.action == StormDragon.STORM ? s.act : 0;
        float aim = Mth.lerp(partialTick, player.xRotO, player.getXRot()) - s.pitch;
        s.look = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot) - s.yaw), -75, 75) * (1 - roar);
        s.nod = Mth.clamp(aim - Mth.lerp(fire, 4 + 8 * (1 - s.fly), StormDragonRenderer.JET_SLOPE), -70, 60) * (1 - roar);
        s.bite = Mth.sin(player.getAttackAnim(partialTick) * Mth.PI) * (1 - s.act);
        s.dying = player.deathTime > 0 ? Math.min(1, (player.deathTime + partialTick) / 20F) : 0;
        s.hurt = player.hurtTime > 0;
        s.trail = b.trail;
        // la naissance : il grandit d'un coup hors du corps d'homme
        s.size = 0.15F + 0.85F * VenomBits.smooth((ClientState.zoanAge(player.getId()) + partialTick) / 12F);
        if (player == mc.getCameraEntity()) s.clear = 3.2F;
        StormDragonRenderer.draw(s, pose, buffers, light);
        // dans l'inventaire aussi le corps est dessine, mais pas a sa place dans le monde
        Vec3 at = mc.gameRenderer.getMainCamera().getPosition().add(s.mouth.x, s.mouth.y, s.mouth.z);
        if (s.dying > 0 || at.distanceToSqr(player.position()) > 14 * 14) return;
        b.mouth = at;
        b.jet = new Vec3(s.jet.x, s.jet.y, s.jet.z);
        b.drawn = b.clock;
    }

    /** Vu de derriere (ou de devant), on regarde le dragon d'un peu plus haut : son dos ne cache plus la vue. */
    static void camera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.getCameraEntity() != mc.player || mc.options.getCameraType().isFirstPerson() || ClientState.dragon(mc.player.getId()) == DragonForm.HUMAN) return;
        float up = 14 * VenomBits.smooth((ClientState.zoanAge(mc.player.getId()) + (float) event.getPartialTick()) / 12F);
        event.setPitch(Mth.clamp(event.getPitch() + (mc.options.getCameraType().isMirrored() ? -up : up), -90, 90));
    }
}
