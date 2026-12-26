package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.mojang.blaze3d.systems.RenderSystem;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import net.lecailloue.onepiece.ship.Capsule;
import net.lecailloue.onepiece.ship.ShipDeck;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipGear;
import net.lecailloue.onepiece.ship.ShipItem;
import net.lecailloue.onepiece.ship.ShipNet;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.lecailloue.onepiece.ship.ShipRefit;
import net.minecraft.Util;
import net.minecraft.client.CameraType;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.CalculateDetachedCameraDistanceEvent;
import net.neoforged.neoforge.client.event.CalculatePlayerTurnEvent;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ComputeFovModifierEvent;
import net.neoforged.neoforge.client.event.CustomizeGuiOverlayEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.MovementInputUpdateEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Les bateaux ou l'on marche, vus par celui qui joue : il l'emporte quand il bouge, lui donne la barre, les echelles, les portes et les coffres a cliquer. Chaque tick, le
 * jeu fait d'abord bouger tout le monde pendant que les bateaux ne bougent pas ; puis les bateaux glissent, et ceux qui sont a bord avec eux.
 */
public final class ShipClient {
    /** Le bateau ou je suis, et celui que je barre. */
    private static ShipEntity mine, helm;
    private static Vec3 spot = Vec3.ZERO;
    /** J'ai lache la barre, le serveur ne le sait pas encore. */
    private static boolean leaving;
    private static int sent = -1, since, held, clicked, down, hinted;
    private static float heading = Float.NaN;
    private static ShipEntity headed;
    private static double walked;
    private static ShipNet.Place pending;
    private static int patience;

    /** Ce que je regarde a bord. */
    private record Target(ShipEntity ship, int zone, boolean outside) {}

    private static Target target;

    /** Un autre a bord : la place que dit le serveur, et celle ou on le montre. */
    private static final class Mate {
        Vec3 now, to;
        int age;
    }

    private static final Map<ShipEntity, Map<Integer, Mate>> CREWS = new WeakHashMap<>();
    private static final Map<ShipEntity, ShipShow> SHOWS = new WeakHashMap<>();
    private static final Map<Entity, ShipWake> WAKES = new WeakHashMap<>();

    static void init(IEventBus modBus) {
        modBus.addListener(ShipWake::register);
        modBus.addListener(ShipMist::register);
        ShipHull.init(modBus);
        NeoForge.EVENT_BUS.addListener(ShipClient::before);
        NeoForge.EVENT_BUS.addListener(ShipClient::after);
        NeoForge.EVENT_BUS.addListener(ShipClient::frame);
        NeoForge.EVENT_BUS.addListener(ShipClient::missed);
        NeoForge.EVENT_BUS.addListener(ShipClient::steer);
        NeoForge.EVENT_BUS.addListener(ShipClient::click);
        NeoForge.EVENT_BUS.addListener(ShipClient::distance);
        NeoForge.EVENT_BUS.addListener(ShipClient::zoom);
        NeoForge.EVENT_BUS.addListener(ShipClient::bossBar);
        NeoForge.EVENT_BUS.addListener(ShipClient::aimSlowly);
        NeoForge.EVENT_BUS.addListener((RenderHandEvent event) -> { if (scope != null) event.setCanceled(true); });
        NeoForge.EVENT_BUS.addListener(ShipClient::pillow);
        NeoForge.EVENT_BUS.addListener(ShipRenderer::shade);
        NeoForge.EVENT_BUS.addListener(ShipClient::lie);
        NeoForge.EVENT_BUS.addListener(ShipClient::lain);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> {
            CREWS.clear();
            SHOWS.clear();
            WAKES.clear();
            mine = helm = null;
            scope = null;
            if (stepped) Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            stepped = false;
            hinted = -200;
            target = null;
            pending = null;
            ShipDeck.touched = null;
            ShipDeck.stood = ShipDeck.grip = false;
        });
        ShipNet.onPlace = place -> {
            pending = place;
            patience = 100;
        };
        ShipNet.onCrew = ShipClient::crew;
        ShipNet.onCue = cue -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null || !(mc.level.getEntity(cue.ship()) instanceof ShipEntity ship)) return;
            ShipShow show = show(ship);
            if (cue.what() == ShipNet.Cue.ROAR) show.roar = 0;
            else if (cue.what() >= 0 && cue.what() < show.shots.length) {
                show.shots[cue.what()] = 0;
                blast(mc, ship, ship.plan.muzzles[cue.what()]);
            }
        };
    }

    /** La fumee et l'eclair a la bouche d'un canon ; on les voit de loin, car celui qui barre recule sa vue de tout le bateau. */
    private static void blast(Minecraft mc, ShipEntity ship, double[] m) {
        Vec3 at = ship.toWorld(m[0], m[1], m[2]), way = ship.toWorld(m[3], m[4], m[5]).subtract(ship.position());
        var random = mc.level.random;
        mc.level.addAlwaysVisibleParticle(ParticleTypes.EXPLOSION, true, at.x + way.x * 0.6, at.y, at.z + way.z * 0.6, 0, 0, 0);
        for (int i = 0; i < 16; i++) {
            double go = 0.12 + random.nextDouble() * 0.5;
            mc.level.addAlwaysVisibleParticle(i < 5 ? ParticleTypes.FLAME : i < 13 ? ParticleTypes.CLOUD : ParticleTypes.CAMPFIRE_COSY_SMOKE, true, at.x + way.x * go * 2, at.y, at.z + way.z * go * 2,
                    way.x * go * 0.6 + random.nextGaussian() * 0.03, random.nextGaussian() * 0.03, way.z * go * 0.6 + random.nextGaussian() * 0.03);
        }
    }

    /** Pour l'essai en images : raconte ce qui arrive au joueur. */
    static java.util.function.Consumer<String> witness;

    private static void tell(String what) { if (witness != null) witness.accept(what); }

    static ShipShow show(ShipEntity ship) { return SHOWS.computeIfAbsent(ship, ShipShow::new); }

    /** Le bateau que je barre, ou "null" (pour l'essai en images). */
    static ShipEntity helm() { return helm; }

    static ShipEntity mine() { return mine; }

    /** Le bateau qu'on ameliore d'ici : celui ou je suis, sinon le plus proche ; "null" s'il n'y en a pas. */
    static ShipEntity closest() {
        LocalPlayer me = Minecraft.getInstance().player;
        if (me == null) return null;
        if (mine != null && !mine.isRemoved()) return mine;
        ShipEntity best = null;
        for (ShipEntity ship : ShipDeck.fleet(me.level())) if (ShipRefit.near(me, ship) && (best == null || me.distanceToSqr(ship) < me.distanceToSqr(best))) best = ship;
        return best;
    }

    static Vec3 spot() { return spot; }

    // ------------------------------------------------------------------ avant que tout le monde bouge

    private static void before(ClientTickEvent.Pre event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || mc.isPaused()) return;
        ShipDeck.touched = null;
        ShipDeck.stood = false;
        ShipDeck.forget(mc.level);
        if (clicked > 0) clicked--;
        if (mc.player.tickCount % 100 == 0) WAKES.values().removeIf(ShipWake::over);
        if (mc.player.tickCount % 20 == 0) for (ItemStack stack : mc.player.getInventory().items) if (stack.getItem() instanceof ShipItem) warm(mc, BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath());
        if (scope != null && (mc.player.position().distanceToSqr(scope) > 4 && mine == null || mine != null && spot.distanceToSqr(scope) > 0.1 || mc.player.isShiftKeyDown() || mc.screen != null || helm != null)) scope = null;
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            Map<Integer, Mate> crew = CREWS.get(ship);
            if (crew == null || ship.level() != mc.level) continue;
            // les autres font leur pas dans le repere du bateau, encore immobile : leurs jambes ne courent pas apres lui
            for (Iterator<Map.Entry<Integer, Mate>> it = crew.entrySet().iterator(); it.hasNext(); ) {
                Map.Entry<Integer, Mate> entry = it.next();
                Mate mate = entry.getValue();
                Entity e = mc.level.getEntity(entry.getKey());
                if (++mate.age > 8 || e == null || e.isPassenger()) {
                    it.remove();
                    continue;
                }
                mate.now = mate.now.lerp(mate.to, 0.5);
                Vec3 at = ship.toWorld(mate.now);
                if (e instanceof LivingEntity living) living.lerpTo(at.x, at.y, at.z, living.lerpTargetYRot(), living.lerpTargetXRot(), 1);
                else e.setPos(at);
            }
        }
        climb(mc.player);
    }

    private static final Set<String> WARM = new HashSet<>();

    /** Un grand bateau est lourd a lire : des qu'on l'a en poche, le jeu s'y prepare sans attendre qu'il soit a l'eau. */
    private static void warm(Minecraft mc, String name) {
        if (!WARM.add(name)) return;
        Util.backgroundExecutor().execute(() -> {
            ZoanModel model = ZoanModel.of(name);
            mc.execute(() -> mc.getTextureManager().preload(model.texture, Util.backgroundExecutor()));
        });
    }

    /** Les echelles : on y monte en avancant vers elles ou en sautant, on y descend doucement, on s'y tient accroupi. */
    private static void climb(LocalPlayer me) {
        boolean hung = ShipDeck.grip;
        ShipDeck.grip = false;
        if (helm != null || me.isPassenger() || me.isSpectator() || me.isSleeping() || me.getAbilities().flying) return;
        for (ShipEntity ship : ShipDeck.fleet(me.level())) {
            if (ship.level() != me.level() || !ship.close(me)) continue;
            Vec3 at = ship.toLocal(me.position());
            if (ship == mine && nest(me, ship, at)) return;
            int i = ship.plan.ladder(at.x, at.y, at.z, ship.open());
            if (i < 0) continue;
            boolean ropes = i >= 100;
            // une echelle droite : sa boite, l'axe qui lui fait face, et le cote ou l'on se tient
            double[] b = ropes ? ship.plan.shrouds[i - 100] : ship.plan.ladders[i], l = ropes ? ship.plan.shroud(i - 100, at.y + 0.3) : new double[]{(b[0] + b[3]) / 2, (b[2] + b[5]) / 2};
            boolean wide = !ropes && b[6] == 0;
            Vec3 look = ship.toLocal(ship.position().add(me.getViewVector(1)));
            double tx = l[0] - at.x, tz = l[1] - at.z, far = Math.hypot(tx, tz), flat = Math.hypot(look.x, look.z);
            // une echelle droite se monte face aux barreaux ; a bord, il faut vraiment la regarder, sinon on passe son chemin
            boolean facing = flat < 0.2 || (ropes ? far < 0.12 || (look.x * tx + look.z * tz) / (far * flat) > 0.3 : (wide ? look.x : look.z) * b[7] / flat < (ship.plan.sea[i] ? -0.2 : -0.6));
            boolean up = me.input.jumping && !me.onGround() || me.input.jumping && ropes || me.input.forwardImpulse > 0 && facing;
            if (!up && (me.onGround() || !hung && me.getDeltaMovement().y > -0.1)) continue;
            if (!ropes && up && b.length > 12 && at.y >= b[8] - 0.12) {
                // le plancher d'en haut est perce : il se glisse par le trou et prend pied a cote
                settle(me, ship, new Vec3(b[11], b[8], b[12]));
                return;
            }
            ShipDeck.grip = true;
            Vec3 v = me.getDeltaMovement();
            if (ropes) {
                // les haubans penchent : on les suit, a l'interieur, jusque sous le nid
                if (up && at.y > ship.plan.crest(i - 100)) {
                    settle(me, ship, new Vec3(b[7] * Math.signum(at.x), b[8], b[9]));
                    return;
                }
                double lx = Mth.clamp((l[0] - Math.signum(l[0]) * 0.34 - at.x) * 0.5, -0.12, 0.12), lz = Mth.clamp((l[1] - at.z) * 0.5, -0.12, 0.12);
                Vec3 to = ship.toWorld(lx, 0, lz).subtract(ship.position());
                v = new Vec3(to.x, v.y, to.z);
            } else if (up) {
                // il reste devant les barreaux, du bon cote, puis met le pied sur le plancher d'en haut
                double off, along;
                if (at.y < b[8] - 0.01) {
                    int face = (int) b[6], other = 2 - face;
                    double front = b[7] > 0 ? b[face + 3] + 0.34 : b[face] - 0.34, there = wide ? at.z : at.x;
                    off = Mth.clamp((front - (wide ? at.x : at.z)) * 0.5, -0.14, 0.14);
                    along = Mth.clamp(((b.length > 9 && b[9] > -900 ? b[9] : Mth.clamp(there, b[other] + 0.17, b[other + 3] - 0.17)) - there) * 0.5, -0.14, 0.14);
                } else {
                    off = -0.13 * b[7];
                    along = 0;
                }
                Vec3 to = ship.toWorld(wide ? off : along, 0, wide ? along : off).subtract(ship.position());
                v = new Vec3(to.x, v.y, to.z);
            }
            me.setDeltaMovement(v.x, up ? 0.2 : Math.max(v.y, -0.15), v.z);
            ShipDeck.touched = ship;
            return;
        }
    }

    /** Dans le nid de pie, s'accroupir un moment fait redescendre par les haubans. */
    private static boolean nest(LocalPlayer me, ShipEntity ship, Vec3 at) {
        int i = ship.plan.nest(at.x, at.y, at.z);
        down = i >= 0 && me.input.shiftKeyDown ? down + 1 : 0;
        if (i < 0 || down < 8) return false;
        if (i >= 1000) {
            // par le trou du plancher, sur les barreaux
            double[] l = ship.plan.ladders[i - 1000];
            settle(me, ship, new Vec3((l[0] + l[3]) / 2, l[8] - 1.3, l[7] > 0 ? l[5] + 0.34 : l[2] - 0.34));
        } else {
            double y = ship.plan.crest(i) - 0.05;
            double[] l = ship.plan.shroud(i, y + 0.15);
            settle(me, ship, new Vec3(l[0] - Math.signum(l[0]) * 0.34, y, l[1]));
        }
        ShipDeck.grip = true;
        down = 0;
        return true;
    }

    // ------------------------------------------------------------------ apres : les bateaux glissent, et nous avec

    private static void after(LevelTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (!event.getLevel().isClientSide() || event.getLevel() != mc.level || mc.player == null) return;
        // avant que le bateau glisse : le joueur glissera avec lui
        if (pending != null) {
            if (mc.level.getEntity(pending.ship()) instanceof ShipEntity ship) {
                settle(mc.player, ship, new Vec3(pending.x(), pending.y(), pending.z()));
                tell("range en " + spot);
                pending = null;
            } else if (--patience < 0) pending = null;
        }
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            if (ship.level() != mc.level) continue;
            ship.glide();
            show(ship).tick(ship);
            wake(ship, Math.abs(ship.pace()));
            splash(mc, ship);
            Map<Integer, Mate> crew = CREWS.get(ship);
            if (crew != null) crew.forEach((id, mate) -> {
                Entity e = mc.level.getEntity(id);
                if (e != null && e != mc.player && !e.isPassenger()) e.setPos(ship.toWorld(mate.now));
            });
        }
        for (Entity e : mc.level.entitiesForRendering()) if (e instanceof Boat boat && boat.distanceToSqr(mc.player) < 96 * 96) {
            double dx = boat.getX() - boat.xo, dz = boat.getZ() - boat.zo;
            wake(boat, Double.isNaN(ShipWake.surface(boat)) ? 0 : (float) Math.sqrt(dx * dx + dz * dz));
        }
        ride(mc.player);
        report();
    }

    private static void ride(LocalPlayer me) {
        ShipEntity ship = ShipDeck.touched != null ? ShipDeck.touched : mine;
        for (ShipEntity s : ShipDeck.fleet(me.level())) {
            int berth = me.isSleeping() ? s.berth(me) : -1;
            if (berth >= 0) {
                double[] at = s.plan.sleepers[berth];
                mine = s;
                helm = null;
                spot = new Vec3(at[0], at[1], at[2]);
                me.setPos(s.toWorld(spot));
                return;
            }
            if (s.pilot() != me.getId()) {
                if (helm == s && held > 20) drop(me);
            } else if (helm != s && !leaving) take(me, s);
        }
        if (helm != null) held++;
        if (leaving && ShipDeck.fleet(me.level()).stream().noneMatch(s -> s.pilot() == me.getId())) leaving = false;
        if (helm != null) ship = helm;
        if (ship != null && (ship.isRemoved() || ship.level() != me.level() || me.isPassenger() || me.isSpectator() || !me.isAlive() || me.isSleeping())) ship = null;
        if (ship != null) {
            Vec3 was = ShipEntity.toLocal(new Vec3(ship.xo, ship.yo, ship.zo), ship.yRotO, me.position());
            Vec3 post = post(ship);
            // emporte ailleurs (une commande, un pouvoir) : il ne tient plus la barre
            if (helm == ship && was.distanceToSqr(post) > 36) ship = null;
            else if (helm == ship) was = post;
            // passe par-dessus bord, tombe a la mer, ou descendu a quai
            else if (!ship.plan.aboard(was.x, was.y, was.z) && !ShipDeck.grip && (ship != mine || me.isInWater() || !ship.plan.around(was.x, was.y, was.z)) || me.onGround() && !ShipDeck.stood) {
                tell("perd le bateau : place " + was + ", a bord " + ship.plan.aboard(was.x, was.y, was.z) + ", dans l'eau " + me.isInWater() + ", au sol " + me.onGround() + " " + ShipDeck.stood);
                ship = null;
            }
            if (ship != null) {
                if (ship == mine && ShipDeck.stood && !me.isShiftKeyDown() && helm == null) steps(me, was);
                spot = was;
                Vec3 to = ship.toWorld(was);
                if (to.distanceToSqr(me.position()) > 1.0E-14) me.setPos(to);
            }
        }
        if (ship == null) {
            if (helm != null) drop(me);
            for (ShipEntity s : ShipDeck.fleet(me.level())) {
                if (me.isPassenger() || me.isSpectator() || me.noPhysics || s.level() != me.level() || !s.close(me)) continue;
                Vec3 pushed = s.shove(me, new Vec3(s.xo, s.yo, s.zo), s.yRotO);
                if (pushed != null) me.setPos(pushed);
            }
        }
        mine = ship;
    }

    /** La place de celui qui tient la barre de ce bateau. */
    private static Vec3 post(ShipEntity ship) {
        double[] h = ship.helm();
        return new Vec3(h[6], h[7], h[8]);
    }

    /** Le bois sonne sous les pas. */
    private static void steps(LocalPlayer me, Vec3 now) {
        walked += Math.hypot(now.x - spot.x, now.z - spot.z);
        if (walked < 1.7) return;
        walked = 0;
        me.level().playLocalSound(me.getX(), me.getY(), me.getZ(), SoundEvents.WOOD_STEP, SoundSource.PLAYERS, 0.15F, 1, false);
    }

    /** Met le joueur a cet endroit du bateau, tout de suite. */
    private static void settle(LocalPlayer me, ShipEntity ship, Vec3 at) {
        Vec3 to = ship.toWorld(at);
        me.setPos(to);
        me.xo = me.xOld = to.x;
        me.yo = me.yOld = to.y;
        me.zo = me.zOld = to.z;
        me.setDeltaMovement(Vec3.ZERO);
        me.fallDistance = 0;
        mine = ship;
        spot = at;
        ShipDeck.touched = ship;
        ShipDeck.stood = true;
    }

    /** Dit au serveur ou je suis sur le bateau. */
    private static void report() {
        since++;
        int feet = mine == null ? 0 : (ShipDeck.stood || helm != null ? 1 : 0) | (ShipDeck.grip ? 2 : 0), code = mine == null ? -1 : mine.getId() * 4 + feet;
        if (mine == null) {
            if (sent != -1) PacketDistributor.sendToServer(new ShipNet.Step(-1, 0, 0, 0, 0));
            sent = -1;
            return;
        }
        if (code == sent && spot.distanceToSqr(told) < 0.0004 && since < 10) return;
        sent = code;
        told = spot;
        since = 0;
        PacketDistributor.sendToServer(new ShipNet.Step(mine.getId(), (float) spot.x, (float) spot.y, (float) spot.z, feet));
    }

    private static Vec3 told = Vec3.ZERO;

    private static void crew(ShipNet.Crew crew) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || !(mc.level.getEntity(crew.ship()) instanceof ShipEntity ship)) return;
        Map<Integer, Mate> mates = CREWS.computeIfAbsent(ship, s -> new HashMap<>());
        for (int i = 0; i < crew.who().length; i++) {
            if (crew.who()[i] == mc.player.getId()) continue;
            Mate mate = mates.computeIfAbsent(crew.who()[i], id -> new Mate());
            mate.to = new Vec3(crew.at()[i * 3], crew.at()[i * 3 + 1], crew.at()[i * 3 + 2]);
            if (mate.now == null || mate.now.distanceToSqr(mate.to) > 9) mate.now = mate.to;
            mate.age = 0;
        }
    }

    /** Le sillage de tout ce qui navigue : il nait des que le bateau avance, et s'efface quand l'eau est redevenue lisse. */
    private static void wake(Entity ship, float pace) {
        ShipWake wake = WAKES.get(ship);
        if (pace > (ship instanceof ShipEntity ? 0.03F : 0.08F) && (wake == null || wake.over())) {
            wake = ShipWake.of(ship);
            if (wake != null) WAKES.put(ship, wake);
        } else if (wake != null && wake.over()) WAKES.remove(ship);
    }

    /** Les embruns et le bruit de l'eau contre l'etrave. */
    private static void splash(Minecraft mc, ShipEntity ship) {
        ShipWake.spray(ship, mc.level.random);
        if (ship.pace() > 0.12F && mc.level.random.nextInt(11) == 0) {
            Vec3 bow = ship.toWorld(0, ship.plan.draft, -0.42 * ship.plan.fore);
            mc.level.playLocalSound(bow.x, bow.y, bow.z, SoundEvents.BOAT_PADDLE_WATER, SoundSource.NEUTRAL, 0.25F + 0.5F * ship.pace(), 0.55F + 0.3F * mc.level.random.nextFloat(), false);
        }
    }

    // ------------------------------------------------------------------ la barre

    private static void take(LocalPlayer me, ShipEntity ship) {
        helm = ship;
        held = 0;
        sentKeys = -1;
        me.setYRot(ship.getYRot());
        me.yRotO = me.getYRot();
        me.setSprinting(false);
        if (me.getAbilities().flying) {
            me.getAbilities().flying = false;
            me.onUpdateAbilities();
        }
        settle(me, ship, post(ship));
        // la roue et la voile cachent la mer : on barre en voyant tout le bateau, sauf si le joueur change de vue
        Minecraft mc = Minecraft.getInstance();
        stepped = ship.plan.behind && mc.options.getCameraType().isFirstPerson();
        if (stepped) {
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            me.setXRot(20);
            me.xRotO = 20;
        }
    }

    /** Il voyait par ses yeux avant de prendre la barre. */
    private static boolean stepped;

    private static void drop(LocalPlayer me) {
        if (helm == null) return;
        PacketDistributor.sendToServer(new ShipNet.Helm(helm.getId(), -1));
        leaving = true;
        helm = null;
        Minecraft mc = Minecraft.getInstance();
        if (stepped && mc.options.getCameraType() == CameraType.THIRD_PERSON_BACK) mc.options.setCameraType(CameraType.FIRST_PERSON);
        stepped = false;
    }

    private static int sentKeys, beat;

    /** Les touches de marche tiennent la barre ; s'accroupir la lache. */
    private static void steer(MovementInputUpdateEvent event) {
        if (!(event.getEntity() instanceof LocalPlayer me)) return;
        Input in = event.getInput();
        if (me.getVehicle() instanceof Capsule pod && pod.getControllingPassenger() == me) {
            pod.ahead = in.forwardImpulse;
            pod.rise = in.jumping;
            pod.sink = Minecraft.getInstance().options.keySprint.isDown();
            return;
        }
        if (helm == null) return;
        if (in.shiftKeyDown && held > 5) {
            drop(me);
            return;
        }
        int keys = (in.up ? ShipEntity.AHEAD : 0) | (in.down ? ShipEntity.BACK : 0) | (in.left ? ShipEntity.LEFT : 0) | (in.right ? ShipEntity.RIGHT : 0);
        in.leftImpulse = in.forwardImpulse = 0;
        in.up = in.down = in.left = in.right = in.jumping = in.shiftKeyDown = false;
        if (keys == sentKeys && ++beat < 10) return;
        beat = 0;
        sentKeys = keys;
        PacketDistributor.sendToServer(new ShipNet.Helm(helm.getId(), keys));
    }

    /** L'image en cours : le jeu y a-t-il dessine ce bateau ? */
    static int image;

    /** Le jeu ne dessine pas une entite tant que le morceau de monde ou elle se trouve n'est pas pret ; a bord, on se retrouverait dans le vide. */
    private static void missed(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.level == null) return;
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            if (ship.level() != mc.level || show(ship).drawn == image || !event.getFrustum().isVisible(ship.getBoundingBoxForCulling())) continue;
            float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
            Vec3 at = ship.getPosition(partial).subtract(event.getCamera().getPosition());
            PoseStack pose = event.getPoseStack();
            MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
            pose.pushPose();
            pose.translate(at.x, at.y, at.z);
            mc.getEntityRenderDispatcher().getRenderer(ship).render(ship, 0, partial, pose, buffers, mc.getEntityRenderDispatcher().getPackedLightCoords(ship, partial));
            pose.popPose();
            buffers.endBatch(RenderType.entityCutoutNoCull(ShipRenderer.model(ship).texture));
        }
    }

    /** Entre deux ticks, le regard tourne avec le pont. */
    private static void frame(RenderFrameEvent.Pre event) {
        image++;
        LocalPlayer me = Minecraft.getInstance().player;
        if (mine == null || me == null || mine.isRemoved() || me.isSleeping()) {
            heading = Float.NaN;
            return;
        }
        float yaw = Mth.rotLerp(event.getPartialTick().getGameTimeDeltaPartialTick(true), mine.yRotO, mine.getYRot());
        float by = headed == mine && !Float.isNaN(heading) ? Mth.wrapDegrees(yaw - heading) : 0;
        heading = yaw;
        headed = mine;
        if (by != 0 && Math.abs(by) < 25) {
            me.setYRot(me.getYRot() + by);
            me.yRotO += by;
            me.yHeadRot += by;
            me.yHeadRotO += by;
            me.yBodyRot += by;
            me.yBodyRotO += by;
        }
        if (helm != null) me.yBodyRot = me.yBodyRotO = yaw;
    }

    /** Vu de derriere, on recule assez pour voir tout le bateau. */
    private static void distance(CalculateDetachedCameraDistanceEvent event) {
        if (helm != null) event.setDistance((float) Math.max(event.getDistance(), helm.plan.far));
        else if (Minecraft.getInstance().player != null && Minecraft.getInstance().player.getVehicle() instanceof Capsule) event.setDistance(Math.max(event.getDistance(), 7));
    }

    /** Appele par la greffe de HumanoidModel : les mains suivent la roue. */
    public static void hands(HumanoidModel<?> model, LivingEntity who) {
        if (!(who instanceof Player)) return;
        for (ShipEntity ship : ShipDeck.fleet(who.level())) {
            if (ship.pilot() != who.getId() || ship.level() != who.level()) continue;
            float turn = show(ship).wheel;
            model.rightArm.xRot = -1.2F + 0.4F * turn;
            model.leftArm.xRot = -1.2F - 0.4F * turn;
            model.rightArm.yRot = -0.12F;
            model.leftArm.yRot = 0.12F;
            model.rightArm.zRot = model.leftArm.zRot = 0;
        }
    }

    // ------------------------------------------------------------------ viser et cliquer

    /** Appele par la greffe de GameRenderer, juste apres que le jeu a cherche ce que je vise : le bateau passe devant ce qu'il cache. */
    public static void aim(float partial) {
        target = null;
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer me = mc.player;
        if (me == null || mc.level == null || mc.getCameraEntity() != me || helm != null || me.isSpectator() || me.isSleeping()) return;
        Vec3 eye = me.getEyePosition(partial), look = me.getViewVector(partial);
        double reach = me.blockInteractionRange();
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            if (ship.level() != mc.level || !ship.close(me)) continue;
            Vec3 at = new Vec3(Mth.lerp(partial, ship.xo, ship.getX()), Mth.lerp(partial, ship.yo, ship.getY()), Mth.lerp(partial, ship.zo, ship.getZ()));
            float yaw = Mth.rotLerp(partial, ship.yRotO, ship.getYRot());
            Vec3 from = ShipEntity.toLocal(at, yaw, eye), way = ShipEntity.toLocal(at, yaw, eye.add(look)).subtract(from), feet = ship.toLocal(me.position());
            ShipPlan.Sight sight = ship.plan.look(from.x, from.y, from.z, way.x, way.y, way.z, reach, ship.open());
            if (sight == null || mc.hitResult != null && mc.hitResult.getType() != HitResult.Type.MISS && mc.hitResult.getLocation().distanceTo(eye) <= sight.distance()) continue;
            Vec3 hit = eye.add(look.scale(sight.distance()));
            target = new Target(ship, sight.zone(), ship != mine && !ship.plan.aboard(feet.x, feet.y, feet.z));
            mc.hitResult = BlockHitResult.miss(hit, Direction.getNearest(look.x, look.y, look.z).getOpposite(), BlockPos.containing(hit));
            mc.crosshairPickEntity = null;
        }
    }

    private static void click(InputEvent.InteractionKeyMappingTriggered event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer me = mc.player;
        if (me == null || !event.isUseItem() && !event.isAttack()) return;
        if (scope != null) {
            // un clic, et il baisse la longue-vue
            scope = null;
            clicked = 7;
            event.setSwingHand(false);
            event.setCanceled(true);
            return;
        }
        if (helm != null) {
            if (event.isAttack() && armed(helm) && clicked == 0) {
                clicked = 7;
                PacketDistributor.sendToServer(new ShipNet.Use(helm.getId(), ShipPlan.SNAP));
            }
            // il a les mains prises
            event.setSwingHand(false);
            event.setCanceled(true);
            return;
        }
        if (target == null || target.ship.isRemoved()) return;
        if (event.isAttack()) {
            if (!me.isShiftKeyDown()) {
                // un conseil, pas a chaque coup donne sur le pont
                if ((target.outside || me.getMainHandItem().is(net.minecraft.tags.ItemTags.AXES)) && me.tickCount - hinted > 100) {
                    hinted = me.tickCount;
                    me.displayClientMessage(Component.translatable("onepiecemod.voilier.demonter", mc.options.keyShift.getTranslatedKeyMessage()), true);
                }
                return;
            }
            PacketDistributor.sendToServer(new ShipNet.Use(target.ship.getId(), ShipPlan.STRIKE));
            event.setSwingHand(true);
            event.setCanceled(true);
            return;
        }
        if (target.outside ? me.isShiftKeyDown() : target.zone == ShipPlan.HULL) return;
        event.setCanceled(true);
        event.setSwingHand(event.getHand() == InteractionHand.MAIN_HAND && clicked == 0);
        if (clicked > 0 || event.getHand() != InteractionHand.MAIN_HAND) return;
        clicked = 7;
        if (target.outside) {
            // il monte par la coupee la plus proche
            double[][] ways = target.ship.plan.gangways;
            Vec3 at = target.ship.toLocal(me.position());
            int best = 0;
            for (int i = 1; i < ways.length; i++) if (at.distanceToSqr(ways[i][0], ways[i][1], ways[i][2]) < at.distanceToSqr(ways[best][0], ways[best][1], ways[best][2])) best = i;
            PacketDistributor.sendToServer(new ShipNet.Use(target.ship.getId(), ShipPlan.BOARD + best));
        } else {
            String gear = target.zone >= ShipPlan.GEAR ? target.ship.plan.gearNames[target.zone - ShipPlan.GEAR] : "";
            // la carte et la longue-vue ne regardent que celui qui s'en sert
            if (gear.equals("carte")) mc.setScreen(new ChartScreen(target.ship));
            else if (gear.equals("longue_vue") || gear.equals("telescope")) {
                power = gear.equals("telescope") ? 0.045F : 0.1F;
                scope = mine == null ? me.position() : spot;
                me.playSound(SoundEvents.SPYGLASS_USE, 1, 1);
            } else {
                leaving = false;
                PacketDistributor.sendToServer(new ShipNet.Use(target.ship.getId(), target.zone));
            }
        }
    }

    /** A la barre, un clic gauche sert a quelque chose : les pinces du Crabe Rouge, la charge de l'Espadon, la bordee de l'Ecarlate. */
    private static boolean armed(ShipEntity ship) { return ship.plan.name.equals("crabe") || ship.plan.name.equals("espadon") || ship.plan.muzzles.length > 0; }

    /** Ou se tient celui qui regarde dans la longue-vue du bord ; "null" s'il n'y regarde pas. */
    private static Vec3 scope;
    /** Et combien elle grossit : la part du champ de vision qui reste. */
    private static float power = 0.1F;
    private static final ResourceLocation LENS = ResourceLocation.withDefaultNamespace("textures/misc/spyglass_scope.png");

    static boolean scoping() { return scope != null; }

    private static void zoom(ComputeFovModifierEvent event) { if (scope != null && event.getPlayer() == Minecraft.getInstance().player) event.setNewFovModifier(power); }

    private static void aimSlowly(CalculatePlayerTurnEvent event) {
        if (scope == null) return;
        event.setMouseSensitivity(event.getMouseSensitivity() * 0.4 - 0.12);
        event.setCinematicCameraEnabled(true);
    }

    /** Le rond de la longue-vue, avec du noir autour. */
    private static void lens(GuiGraphics graphics) {
        int w = graphics.guiWidth(), h = graphics.guiHeight(), side = Math.min(w, h), x = (w - side) / 2, y = (h - side) / 2;
        RenderSystem.enableBlend();
        graphics.blit(LENS, x, y, 0, 0, side, side, side, side);
        RenderSystem.disableBlend();
        graphics.fill(0, y + side, w, h, 0xFF000000);
        graphics.fill(0, 0, w, y, 0xFF000000);
        graphics.fill(0, y, x, y + side, 0xFF000000);
        graphics.fill(x + side, y, w, y + side, 0xFF000000);
    }

    /** Ce que dit l'engin qu'on vise, selon l'etat ou il est. */
    private static String gear(ShipEntity ship, String name) {
        return switch (name) {
            case "terrasse" -> ship.state(ShipGear.TERRACE) ? "deplier_terrasse" : "replier_terrasse";
            case "ancre", "cabestan" -> ship.state(ShipGear.ANCHOR) ? "lever_ancre" : "jeter_ancre";
            case "capsule" -> ship.state(ShipGear.POD) ? "remonter_capsule" : "mettre_capsule";
            case "baie" -> ship.state(ShipGear.BAY) ? "remonter_capsule" : "plonger";
            case "brume" -> ship.state(ShipGear.CLOAK) ? "dissiper_brume" : "lever_brume";
            case "canot" -> ship.state(ShipGear.CANOE) ? "remonter_canot" : "mettre_canot";
            case "canne" -> ship.state(ShipGear.BITE) ? "ferrer" : ship.state(ShipGear.LINE) ? "remonter_ligne" : "pecher";
            case "four" -> ship.plan.name.equals("radeau") ? "feu_de_camp" : name;
            case "nid" -> ship.state(ShipGear.LAID) ? "nid_vide" : "nid";
            case "etal_1", "etal_2", "comptoir" -> "echanger";
            case "telescope" -> "longue_vue";
            default -> name.startsWith("canon_") ? "tirer" : name.startsWith("vitrine_") ? ship.relic(Integer.parseInt(name.substring(8)) - 1).isEmpty() ? "exposer" : "reprendre" : name;
        };
    }

    // ------------------------------------------------------------------ dormir, s'abriter et s'eclairer

    /** Appele par la greffe de EntityRenderer : les lanternes du bord eclairent aussi ceux qui s'y trouvent, et la main de celui qui joue. */
    public static int lamp(Entity e, int light) {
        for (ShipEntity ship : ShipDeck.fleet(e.level())) {
            if (ship == e || ship.level() != e.level() || !ship.close(e)) continue;
            Vec3 at = ship.toLocal(e.position());
            if (ship.plan.aboard(at.x, at.y, at.z)) light = Math.max(light, ship.plan.lamp(at.x, at.y + e.getBbHeight() * 0.6, at.z));
        }
        return light;
    }

    /** Est-ce que je dors dans une couchette ? */
    public static boolean dreaming() {
        LocalPlayer me = Minecraft.getInstance().player;
        if (me == null || !me.isSleeping()) return false;
        for (ShipEntity ship : ShipDeck.fleet(me.level())) if (ship.berth(me) >= 0) return true;
        return false;
    }

    /** Ce point est-il dans une cale au sec, sous le niveau de la mer ? */
    public static boolean dry(Vec3 at) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return false;
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            if (ship.plan.draft < 1 || ship.level() != mc.level || ship.distanceToSqr(at) > Mth.square(ship.plan.reach + 8)) continue;
            // la camera se promene entre deux ticks, et le bateau avec elle
            float partial = mc.getTimer().getGameTimeDeltaPartialTick(true);
            Vec3 l = ShipEntity.toLocal(ship.getPosition(partial), Mth.rotLerp(partial, ship.yRotO, ship.getYRot()), at);
            if (ship.plan.dry(l.x, l.y, l.z)) return true;
        }
        return false;
    }

    /** Ce point est-il sous le pont ou dans une cabine ? */
    public static boolean sheltered(double x, double y, double z) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return false;
        for (ShipEntity ship : ShipDeck.fleet(mc.level)) {
            if (ship.level() != mc.level) continue;
            Vec3 at = ship.toLocal(new Vec3(x, y, z));
            if (ship.plan.inside(at.x, at.y, at.z)) return true;
        }
        return false;
    }

    /** Couche, il regarde vers l'etrave. */
    private static void pillow(ViewportEvent.ComputeCameraAngles event) {
        if (mine == null || !dreaming() || !Minecraft.getInstance().options.getCameraType().isFirstPerson()) return;
        event.setYaw(Mth.rotLerp((float) event.getPartialTick(), mine.yRotO, mine.getYRot()));
        event.setPitch(0);
    }

    private static boolean lying;

    /** Le jeu couche un dormeur vers l'ouest quand son lit n'est pas un bloc : on le tourne dans l'axe de sa couchette, la tete vers la poupe. */
    private static void lie(RenderPlayerEvent.Pre event) {
        lying = false;
        Player who = event.getEntity();
        if (!who.isSleeping()) return;
        for (ShipEntity ship : ShipDeck.fleet(who.level())) {
            if (ship.berth(who) < 0) continue;
            double a = Math.toRadians(Mth.rotLerp(event.getPartialTick(), ship.yRotO, ship.getYRot())), fx = -Math.sin(a), fz = Math.cos(a);
            PoseStack pose = event.getPoseStack();
            pose.pushPose();
            pose.translate(fx * 1.52, 0.02, fz * 1.52);
            pose.mulPose(Axis.YP.rotation((float) Math.atan2(-fz, fx)));
            lying = true;
            return;
        }
    }

    private static void lain(RenderPlayerEvent.Post event) {
        if (lying) event.getPoseStack().popPose();
        lying = false;
    }

    // ------------------------------------------------------------------ a l'ecran

    /** Jusqu'ou descendent les barres de vie des boss : le panneau de vitesse se met dessous. */
    private static int bosses;

    private static void bossBar(CustomizeGuiOverlayEvent.BossEventProgress event) { bosses = Math.max(bosses, event.getY() + event.getIncrement() - 8); }

    static void hud(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui) return;
        if (scope != null && mc.options.getCameraType().isFirstPerson()) lens(graphics);
        if (helm == null) bosses = 0;
        int middle = graphics.guiWidth() / 2;
        if (helm != null) {
            SpeedSign.draw(graphics, helm.pace() * 20, bosses + 2);
            bosses = 0;
            return;
        }
        String line = null;
        Object more = "";
        if (target != null && mc.screen == null) {
            int zone = target.zone;
            ShipPlan plan = target.ship.plan;
            if (target.outside) line = "monter";
            else if (zone >= ShipPlan.GEAR) {
                graphics.drawCenteredString(mc.font, Component.translatable("onepiecemod.bateau." + gear(target.ship, plan.gearNames[zone - ShipPlan.GEAR])), middle, graphics.guiHeight() / 2 + 14, 0xFFFFFF);
                return;
            } else if (zone >= ShipPlan.BERTH) line = "dormir";
            else if (zone >= ShipPlan.CHEST) {
                line = "coffre";
                more = zone - ShipPlan.CHEST + 1;
            } else if (zone >= ShipPlan.DOOR) line = ((target.ship.open() >> zone - ShipPlan.DOOR & 1) == 0 ? "ouvrir_" : "fermer_") + (plan.doorNames[zone - ShipPlan.DOOR].equals("hatch") ? "trappe" : "porte");
            else if (zone >= ShipPlan.HELM) line = "barrer";
        }
        if (line == null && mine != null && mine.plan.nest(spot.x, spot.y, spot.z) >= 0) {
            line = "redescendre";
            more = mc.options.keyShift.getTranslatedKeyMessage();
        }
        if (line != null) graphics.drawCenteredString(mc.font, Component.translatable("onepiecemod.voilier." + line, more), middle, graphics.guiHeight() / 2 + 14, 0xFFFFFF);
    }

    private ShipClient() {}
}
