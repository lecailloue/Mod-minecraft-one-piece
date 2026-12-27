package net.lecailloue.onepiece;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * La troisieme forme du caoutchouc. On y entre depuis la seconde, si le haki suffit. Elle saute dix fois en l'air, un saut par seconde, avant
 * de devoir retoucher le sol, et elle a six techniques : la salve, le poing charge, la chute, les poings traqueurs, le tour de jambe et le ballon qui
 * eclate. Le corps du joueur devient le Colosse elastique (client/ColosseBody), avec son skin : chaque technique a son geste, et les coups
 * partent au moment ou l'animation frappe. Le reste est fait de ShowEntity : modeles gum_*, sculptes dans tools/voxel/ressorts.py.
 */
public final class GearForm {
    /** Le niveau de haki qu'il faut avoir atteint. Il n'est pas encore choisi : 0 laisse passer tout le monde. */
    public static final int HAKI_NEEDED = 0;
    private static final String HAKI = "onepiecemod_haki";
    /** Les sauts en l'air : dix avant de retoucher le sol, un par seconde ; et de combien de ticks on peut appuyer trop tot. */
    public static final int HOPS = 10, HOP_WAIT = 20, HOP_EARLY = 6;
    /** Leur force (neuf blocs de haut : au bout d'une seconde, il n'est pas encore redescendu) et la poussee des touches. */
    public static final double HOP = 1.3, HOP_PUSH = 0.6;
    /** Le ballon : vingt secondes avant de pouvoir eclater ; ensuite, la defense divisee par deux pendant dix secondes. */
    public static final int BIG_WAIT = 400, WEAK = 200, SWELL = 10;
    /** Ce qui reste des coups recus et des coups donnes quand il est gonfle. */
    public static final float BIG_GUARD = 0.25F, BIG_FORCE = 0.5F;
    /** Combien de fois plus mal que sans forme font ses coups a mains nues : Gear 2, Boundman, Tankman et Snakeman. */
    public static final float FISTS_TWO = 3, FISTS_BOUND = 6, FISTS_TANK = 5, FISTS_SNAKE = 7.5F;
    /** Avec ce fruit, dans toutes les formes, on frappe une fois et demie plus loin. */
    public static final double STRETCH = 1.5;
    public static final double STOMP = 15, SWEEP = 20, PUSH = 10, BOOM = 30;
    /** Gonfle, il est un peu plus de deux fois plus grand ; et une chute de cette hauteur fait deja une onde quand il rebondit. */
    public static final double BIG_SIZE = 1.05, BOUNCE = 1.6;
    /** En combien de ticks la jambe se tend, puis fait le tour. */
    public static final int REACH = 2, TURN = 12;
    /** Le poing se charge en une seconde et demie. */
    public static final int CHARGE = 30;
    /** Se transformer : deux secondes sans attaquer, le temps que le cristal prenne. */
    public static final int CHANGE = 40;
    /** Le bond : il se ramasse, s'envole, leve les poings, et l'impact de l'animation tombe quand il touche le sol. */
    private static final int CROUCH = 7, RISE = CROUCH + 8, RAISE = RISE + 7;
    /** En garde (accroupi), une lame fait deux fois moins mal. */
    public static final float GUARD = 0.5F;

    /**
     * Les gestes du Colosse, et leur duree quand ils finissent seuls (0 : tant qu'on n'en envoie pas un autre). Les trois derniers ne sont
     * jamais envoyes : le client les trouve lui-meme.
     */
    public enum Pose {
        REST(0), TRANSFORM(56), LEAP(0), SLAM(0), IMPACT(25), CHARGE(0), PUNCH(19), BARRAGE(0), DODGE(18), SPIN(0), HOP(12), AIR(0), GUARD(0), REVERT(0), BOUND(22), SQUAT(0);

        public final int time;

        Pose(int time) { this.time = time; }
    }

    private static final ResourceLocation BIG = OnePieceMod.id("gear_big"), FISTS = OnePieceMod.id("gear_fists"), LONGER = OnePieceMod.id("gear_reach"), ELASTIC = OnePieceMod.id("gum_reach");

    // ------------------------------------------------------------------ regles

    public static boolean is(Move move) {
        return move == Move.GUMVOLLEY || move == Move.GUMCANNON || move == Move.GUMSTOMP || move == Move.GUMHUNT || move == Move.GUMSWEEP || move == Move.GUMBALLOON;
    }

    public static int haki(ServerPlayer player) { return player.getPersistentData().getInt(HAKI); }

    /** Pourquoi cette technique est refusee (cle de texte), ou null. */
    static String refusal(ServerPlayer player, Powers.Session s, Move move) {
        // le Snakeman : depuis la troisieme forme, et il faut deja voir dans le futur ; on peut toujours en sortir
        if (move == Move.GUMSNAKE) return FreeRule.on(player) || s.snake ? null : s.gear < 2 ? "onepiecemod.gum.needgear3" : Haki.future(player) < 1 ? "onepiecemod.gum.needfuture" : null;
        if (move == Move.GUMGEAR3) return FreeRule.on(player) ? null : s.gear == 0 ? "onepiecemod.gum.needgear" : s.gear == 1 && haki(player) < HAKI_NEEDED ? "onepiecemod.gum.needhaki" : null;
        if (SnakeForm.is(move)) return s.snake ? null : "onepiecemod.gum.needsnake";
        return is(move) && (s.gear < 2 || s.snake) ? "onepiecemod.gum.needgear3" : null;
    }

    /** Ce que le client doit dessiner : 0 rien, 1 la troisieme forme, 2 gonfle, 3 sur le point d'eclater. */
    static int look(Powers.Session s) { return s.gear < 2 || s.snake ? 0 : s.bursting ? 3 : s.big > 0 ? 2 : 1; }

    /** Gonfle, la technique n'attend que le moment de pouvoir eclater. */
    static int wait(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        return move == Move.GUMBALLOON && s.big > 0 && !s.bursting ? BIG_WAIT : Skills.cooldown(player, move);
    }

    /** Rappuyer pendant que le poing se charge l'envoie. */
    static boolean release(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (move != Move.GUMCANNON && move != Move.GUMLEAP && move != Move.GUMRICOCHET || s.gearMove != move) return false;
        s.gumFire = true;
        return true;
    }

    static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case GUMGEAR3 -> toggle(player);
            case GUMVOLLEY -> volley(player, move);
            case GUMCANNON -> cannon(player, move);
            case GUMSTOMP -> stomp(player, move);
            case GUMHUNT -> hunt(player, move, target);
            case GUMSWEEP -> sweep(player, move);
            case GUMBALLOON -> { return balloon(player, move); }
            default -> { return false; }
        }
        return true;
    }

    private static boolean ready(ServerPlayer player) {
        return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.GOMU && Powers.session(player).gear == 2 && !Powers.disabled(player);
    }

    // ------------------------------------------------------------------ la forme

    private static void toggle(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.gear == 2 && !s.snake) {
            leave(player, 1);
            sound(player, SoundEvents.FIREWORK_ROCKET_BLAST, 1F, 1.3F);
        } else {
            leave(player, 2);
            ring(player, player.position(), 1.7);
            sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 0.6F);
            pose(player, Pose.TRANSFORM);
            // le corps gonfle, puis le cristal prend les bras
            begin(player, Move.GUMGEAR3, (j, t) -> {
                still(player);
                if (t == 9) sound(player, SoundEvents.PUFFER_FISH_BLOW_UP, 1.6F, 0.6F);
                if (t == 30) {
                    ring(player, player.position(), 2);
                    sound(player, SoundEvents.AMETHYST_BLOCK_RESONATE, 2F, 0.5F);
                    sound(player, SoundEvents.FIREWORK_ROCKET_BLAST, 1.4F, 0.5F);
                }
                return t >= CHANGE || s.gearMove != Move.GUMGEAR3;
            });
        }
        Powers.sync(player);
    }

    /** Il reste sur place, sans quitter le sol des yeux. */
    static void still(ServerPlayer player) {
        if (player.getAbilities().flying) return;
        player.setDeltaMovement(0, Math.min(0, player.getDeltaMovement().y), 0);
        player.hurtMarked = true;
    }

    static void pose(ServerPlayer player, Pose pose) {
        if (!(player instanceof FakePlayer)) PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new Net.GearPose(player.getId(), pose.ordinal()));
    }

    /** Accroupi au sol, sans rien lancer : les bras de cristal croises devant lui. */
    static boolean guarding(net.minecraft.world.entity.player.Player player, Powers.Session s) {
        return s.gear == 2 && !s.snake && s.gearMove == null && player.isShiftKeyDown() && player.onGround();
    }

    /** Quitte la troisieme forme pour celle-ci : plus de ballon. */
    static void leave(ServerPlayer player, int gear) {
        Powers.Session s = Powers.session(player);
        s.gear = gear;
        s.gearMove = null;
        deflate(player);
        SnakeForm.leave(s);
        arms(player, s, false);
    }

    /**
     * Ce que valent ses bras. Leur portee, avec ou sans objet en main : une fois et demie celle des autres, encore un peu plus pour les grands bras du
     * Boundman et du Tankman, et dix blocs pour le poing nu du Snakeman. Et la force de ses coups a mains nues, plusieurs fois plus grande dans
     * chaque forme (ses techniques, elles, ont leurs propres degats). Sans ses pouvoirs (off), rien de tout cela.
     */
    static void arms(ServerPlayer player, Powers.Session s, boolean off) {
        boolean bare = player.getMainHandItem().isEmpty();
        double more = off ? 0 : s.snake ? bare ? SnakeForm.PUNCH / STRETCH - 3 : 2 : s.big > 0 ? 2.5 : s.gear == 2 ? 1.2 : 0;
        give(player, Attributes.ENTITY_INTERACTION_RANGE, LONGER, more, AttributeModifier.Operation.ADD_VALUE);
        give(player, Attributes.ENTITY_INTERACTION_RANGE, ELASTIC, off ? 0 : STRETCH - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        // tout ce que donne le Tankman est ensuite reduit (GumForm.register) : ses poings, eux, gardent leur compte
        float times = off || !bare ? 1 : s.snake ? FISTS_SNAKE : s.big > 0 ? FISTS_TANK / BIG_FORCE : s.gear == 2 ? FISTS_BOUND : s.gear == 1 ? FISTS_TWO : 1;
        give(player, Attributes.ATTACK_DAMAGE, FISTS, times - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }

    /** Un bonus, remis seulement quand il change ; zero l'enleve. */
    private static void give(ServerPlayer player, Holder<Attribute> what, ResourceLocation id, double much, AttributeModifier.Operation how) {
        AttributeInstance attribute = player.getAttribute(what);
        AttributeModifier old = attribute == null ? null : attribute.getModifier(id);
        if (attribute == null || (old == null ? 0 : old.amount()) == much) return;
        if (much == 0) attribute.removeModifier(id);
        else Powers.modifier(attribute, new AttributeModifier(id, much, how));
    }

    static void cleanup(ServerPlayer player) {
        leave(player, 0);
        arms(player, Powers.session(player), true);
        Powers.session(player).gumWeak = 0;
    }

    static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (s.gumWeak > 0 && --s.gumWeak == 0) tell(player, "onepiecemod.gum.weak.over");
        // meme s'il a quitte la forme : la reprendre en l'air ne rend pas les sauts
        hops(player, s);
        if (s.gear != 2) return;
        if (s.big > 0) {
            s.big++;
            bounce(player, s);
        }
    }

    // ------------------------------------------------------------------ les sauts en l'air

    /** Pose quelque part : le sol, l'eau, une echelle ou une monture lui rendent ses dix sauts. */
    private static boolean rests(ServerPlayer player) { return player.onGround() || player.isInWater() || player.onClimbable() || player.isPassenger(); }

    /**
     * Un saut en l'air : il se detend sur l'air comme sur un sol, et monte de neuf blocs. "ahead" et "left" : ou poussent les touches (-1, 0
     * ou 1). Faux s'il ne part pas ; presse un peu trop tot, il partira des que la seconde sera passee.
     */
    public static boolean hop(ServerPlayer player, int ahead, int left) {
        Powers.Session s = Powers.session(player);
        // la Fulgurance bondit aussi depuis le sol
        boolean held = s.snake ? player.isInWater() || player.onClimbable() || player.isPassenger() : rests(player);
        if (!ready(player) || held || s.bursting || s.gearMove == Move.GUMSTOMP || s.gearMove == Move.GUMGEAR3
                || player.isSpectator() || player.isFallFlying() || player.getAbilities().flying) return false;
        if (s.hops >= HOPS) {
            tell(player, "onepiecemod.gum.hop.none");
            return false;
        }
        s.hopAhead = Integer.signum(ahead);
        s.hopLeft = Integer.signum(left);
        s.hopSoon = s.hopWait > 0 && s.hopWait <= HOP_EARLY;
        if (s.hopWait > 0) return false;
        s.hops++;
        s.bigFall = 0;
        if (s.snake) {
            SnakeForm.bound(player, s);
            return true;
        }
        s.hopWait = HOP_WAIT;
        // il garde son elan, et part surtout ou poussent les touches
        Vec3 front = EarthForm.flat(player), way = front.scale(s.hopAhead).add(new Vec3(front.z, 0, -front.x).scale(s.hopLeft)), run = player.getKnownMovement().multiply(1, 0, 1);
        if (run.length() > 0.6) run = run.normalize().scale(0.6);
        run = way.lengthSqr() < 0.01 ? run.scale(0.9) : run.scale(0.5).add(way.normalize().scale(HOP_PUSH));
        GumForm.boost(player, new Vec3(run.x, HOP, run.z));
        ring(player, player.position().add(0, -0.1, 0), 1.3 * player.getScale());
        sound(player, SoundEvents.SLIME_JUMP, 1.3F, 0.7F + 0.05F * s.hops);
        sound(player, SoundEvents.PISTON_EXTEND, 0.9F, 0.8F + 0.05F * s.hops);
        sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 0.8F, 0.9F);
        if (s.gearMove == null) pose(player, s.hopLeft != 0 || s.hopAhead < 0 ? Pose.DODGE : Pose.HOP);
        tell(player, s.hops < HOPS ? "onepiecemod.gum.hop.left" : "onepiecemod.gum.hop.last", String.valueOf(HOPS - s.hops));
        return true;
    }

    /** Compte la seconde d'attente, et rend les sauts des qu'il est pose. */
    private static void hops(ServerPlayer player, Powers.Session s) {
        if (rests(player)) {
            s.hops = 0;
            s.hopSoon = false;
        }
        if (s.hopWait == 0) return;
        s.hopWait--;
        // l'elan est parti chez le joueur : le serveur ne doit pas le lui rendre au prochain coup recu
        if (s.hopWait == (s.snake ? SnakeForm.BOUND_WAIT : HOP_WAIT) - 3 && s.gearMove == null) player.setDeltaMovement(Vec3.ZERO);
        if (s.hopWait == 0 && s.hopSoon) hop(player, s.hopAhead, s.hopLeft);
    }

    // ------------------------------------------------------------------ les poings

    /** Salve : quatre poings a la fois, toutes les cinq ticks, pendant trois secondes. */
    private static void volley(ServerPlayer player, Move move) {
        pose(player, Pose.BARRAGE);
        begin(player, move, (j, t) -> {
            if (t >= 60) return true;
            if (t % 5 != 0) return false;
            Vec3 look = player.getLookAngle(), right = side(player), up = right.cross(look);
            Vec3 from = player.getEyePosition().add(0, -0.3 * player.getScale(), 0).add(look.scale(0.8));
            for (int i = 0; i < 4; i++) {
                double x = (i % 2 == 0 ? 0.8 : -0.8) * player.getScale(), y = (i < 2 ? 0.36 : -0.36) * player.getScale();
                Vec3 way = look.add(right.scale(player.getRandom().nextGaussian() * 0.018)).add(up.scale(player.getRandom().nextGaussian() * 0.018)).normalize();
                fist(player, move, from.add(right.scale(x)).add(up.scale(y)), way);
            }
            sound(player, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 0.9F, 0.8F + 0.1F * (t / 5 % 3));
            sound(player, SoundEvents.PISTON_EXTEND, 0.5F, 1.6F);
            return false;
        }, () -> pose(player, Pose.REST));
    }

    /** Un poing de la salve : tout droit, vingt-six blocs. */
    private static void fist(ServerPlayer player, Move move, Vec3 from, Vec3 way) {
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.FIST, from, way, 0.5, 0, 60);
        float damage = 1.2F * GumForm.power(player, move);
        Vec3[] at = {from};
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            Vec3 next = stop(player, at[0], at[0].add(way.scale(1.9)));
            boolean wall = next.distanceToSqr(at[0]) < 1.8 * 1.8;
            LivingEntity hit = touched(player, at[0], next, 0.45);
            at[0] = next;
            show.at(next, way);
            if (hit != null) GumForm.hurt(player, hit, damage, 0.12, way, true);
            if (hit != null || wall) {
                blow(player, hit != null ? near(hit, next) : next, way, 0.42);
                show.discard();
                return true;
            }
            return t >= 13;
        }).onEnd = () -> show.leave(3);
    }

    /** Le poing charge : il se tasse sur son ressort, puis part si vite qu'il etourdit deux secondes. */
    private static void cannon(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        s.gumFire = false;
        ShowEntity.wear(player, ShowEntity.Kind.CANNON, 1, 0, 400);
        pose(player, Pose.CHARGE);
        int[] sent = {-1};
        begin(player, move, (j, t) -> {
            Vec3 v = player.getDeltaMovement();
            if (!player.getAbilities().flying) {
                player.setDeltaMovement(v.x * 0.4, v.y, v.z * 0.4);
                player.hurtMarked = true;
            }
            if (t % 6 == 0) sound(player, SoundEvents.PISTON_CONTRACT, 0.8F, 0.6F + 0.9F * t / CHARGE);
            if (sent[0] < 0) {
                if (t < CHARGE && !(s.gumFire && t >= 6)) return false;
                sent[0] = t;
                pose(player, Pose.PUNCH);
                ShowEntity.drop(player, ShowEntity.Kind.CANNON, 1);
            }
            // le bras met deux ticks a se detendre
            if (t < sent[0] + 2) return false;
            shoot(player, move, Math.min(1F, sent[0] / (float) CHARGE));
            return true;
        }, () -> {
            ShowEntity.drop(player, ShowEntity.Kind.CANNON, 1);
            if (sent[0] < 0) pose(player, Pose.REST);
        });
    }

    private static void shoot(ServerPlayer player, Move move, float charge) {
        Vec3 way = player.getLookAngle();
        Vec3 from = player.getEyePosition().add(0, -0.35 * player.getScale(), 0).add(side(player).scale(0.45)).add(way.scale(0.9));
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.CANNON, from, way, 0.7 + 0.35 * charge, 1, 60);
        float damage = (12F + 12F * charge) * GumForm.power(player, move);
        blow(player, from, way, 0.8);
        sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1F, 1.5F);
        sound(player, SoundEvents.PISTON_EXTEND, 1.6F, 0.5F);
        Vec3[] at = {from};
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            Vec3 next = stop(player, at[0], at[0].add(way.scale(3.4)));
            boolean wall = next.distanceToSqr(at[0]) < 3.3 * 3.3;
            LivingEntity hit = touched(player, at[0], next, 0.9);
            at[0] = next;
            show.at(next, way);
            if (hit != null) {
                GumForm.hurt(player, hit, damage, 1.6, way, false);
                daze(player, hit, 40, 4);
            }
            if (hit != null || wall) {
                Vec3 there = hit != null ? near(hit, next) : next;
                blow(player, there, way, 1.7 + 0.8 * charge);
                player.serverLevel().playSound(null, there.x, there.y, there.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.6F, 0.8F);
                show.discard();
                return true;
            }
            return t >= 13;
        }).onEnd = () -> show.leave(3);
    }

    /** Cinq poings partent en eventail, puis se retournent tous vers l'adversaire vise et ne le lachent plus. */
    private static void hunt(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float damage = 4.5F * GumForm.power(player, move);
        Vec3 look = player.getLookAngle(), right = side(player), from = player.position().add(0, 1.2 * player.getScale(), 0);
        for (int i = 0; i < 5; i++) {
            int late = 2 * i;
            double turn = Math.toRadians(-70 + 35 * i);
            Vec3[] at = {from.add(right.scale(Math.sin(turn) * 0.7))}, way = {right.scale(Math.sin(turn)).add(0, 0.35 + 0.65 * Math.cos(turn), 0).add(look.scale(0.35)).normalize()};
            ShowEntity[] show = new ShowEntity[1];
            LivingEntity[] prey = {target};
            EarthForm.start(level, player, (j, t) -> {
                if (t < late) return false;
                if (show[0] == null) {
                    show[0] = ShowEntity.show(player, ShowEntity.Kind.FIST, at[0], way[0], 0.72, 1, 200);
                    level.playSound(null, at[0].x, at[0].y, at[0].z, SoundEvents.FIREWORK_ROCKET_LAUNCH, SoundSource.PLAYERS, 0.7F, 1.4F);
                }
                int age = t - late;
                // la proie est tombee : le poing en cherche une autre tout pres
                if (!prey[0].isAlive()) prey[0] = nearest(player, at[0], 16);
                if (prey[0] == null || age > 110) return true;
                Vec3 goal = prey[0].getBoundingBox().getCenter(), want = goal.subtract(at[0]);
                double speed = Math.min(1.6, 0.6 + 0.045 * age), left = want.length();
                if (left < speed + 0.6 + prey[0].getBbWidth() / 2) {
                    GumForm.hurt(player, prey[0], damage, 0.3, way[0], true);
                    blow(player, near(prey[0], at[0]), way[0], 0.75);
                    level.playSound(null, goal.x, goal.y, goal.z, SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1.2F, 0.7F);
                    show[0].discard();
                    return true;
                }
                double grip = Math.min(1, 0.05 + 0.022 * age);
                way[0] = way[0].scale(1 - grip).add(want.scale(grip / left)).normalize();
                at[0] = at[0].add(way[0].scale(speed));
                show[0].at(at[0], way[0]);
                return false;
            }).onEnd = () -> { if (show[0] != null) show[0].leave(4); };
        }
        sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 0.8F);
        pose(player, Pose.BARRAGE);
        begin(player, move, (j, t) -> t >= 12, () -> pose(player, Pose.REST));
    }

    // ------------------------------------------------------------------ la chute

    /** Il se ramasse, bondit de quinze blocs, leve les poings et tombe droit vers le bas : l'onde frappe a quinze blocs a la ronde. */
    private static void stomp(ServerPlayer player, Move move) {
        boolean[] down = new boolean[1];
        pose(player, Pose.LEAP);
        begin(player, move, (j, t) -> {
            player.fallDistance = 0;
            if (t == 0) {
                sound(player, SoundEvents.PISTON_CONTRACT, 1.5F, 0.5F);
            }
            if (t == CROUCH) {
                ring(player, player.position(), 1.8);
                sound(player, SoundEvents.PISTON_EXTEND, 1.5F, 0.5F);
                sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1.4F, 0.6F);
            }
            if (t == RISE) pose(player, Pose.SLAM);
            if (t < CROUCH) still(player);
            else if (t < RISE) GumForm.boost(player, new Vec3(0, 1.9, 0));
            else if (t < RAISE) GumForm.boost(player, new Vec3(0, 0.04, 0));
            else {
                boolean there = player.onGround() || player.isInWater() || player instanceof FakePlayer;
                if (!there && t < 100) {
                    GumForm.boost(player, new Vec3(0, -3.4, 0));
                    if (t == RAISE) ring(player, player.position().add(0, 1, 0), 1.3);
                    return false;
                }
                down[0] = true;
                pose(player, Pose.IMPACT);
                land(player, move);
                return true;
            }
            return false;
        }, () -> {
            if (!down[0]) pose(player, Pose.REST);
        });
    }

    private static void land(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        Vec3 at = player.position();
        float damage = 14F * GumForm.power(player, move);
        ShowEntity.show(player, ShowEntity.Kind.LAND, at.add(0, 0.05, 0), EarthForm.flat(player), STOMP, 0, 22);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 3F, 0.6F);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.MACE_SMASH_GROUND_HEAVY, SoundSource.PLAYERS, 3F, 0.7F);
        for (LivingEntity e : around(player, at, STOMP, 6)) {
            Vec3 way = outward(at, e);
            double d = Math.hypot(e.getX() - at.x, e.getZ() - at.z);
            GumForm.hurt(player, e, (float) (damage * (1 - 0.5 * d / STOMP)), 1.1, way, false);
        }
    }

    // ------------------------------------------------------------------ le tour de jambe

    /** L'angle deja balaye par la jambe a ce moment (partage avec le dessin). */
    public static float swept(float age) { return 360F * Mth.clamp((age - REACH) / TURN, 0, 1); }

    /** La jambe s'etire sur vingt blocs et fait le tour : ceux qu'elle touche partent a dix blocs, etourdis une seconde. */
    private static void sweep(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float start = player.getYRot(), damage = 8F * GumForm.power(player, move);
        ShowEntity.wear(player, ShowEntity.Kind.KICK, SWEEP, 0, 40);
        pose(player, Pose.SPIN);
        Set<Integer> hit = new HashSet<>();
        begin(player, move, (j, t) -> {
            float a = swept(t), b = swept(t + 1);
            if (t == REACH) sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
            if (t == REACH + 5) sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.6F);
            Vec3 at = player.position();
            if (b > a) for (LivingEntity e : around(player, at, SWEEP + 0.5, 4)) {
                float where = Mth.positiveModulo((float) (Mth.atan2(-(e.getX() - at.x), e.getZ() - at.z) * Mth.RAD_TO_DEG) - start, 360F);
                if (where < a || where >= b || !hit.add(e.getId())) continue;
                Vec3 way = outward(at, e);
                GumForm.hurt(player, e, damage, 0, way, false);
                blow(player, e.getBoundingBox().getCenter(), way, 0.9);
                level.playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1.4F, 0.6F);
                shove(player, e, way, PUSH);
                daze(player, e, 20, 8);
            }
            return t > REACH + TURN + 3;
        }, () -> {
            ShowEntity.drop(player, ShowEntity.Kind.KICK, 3);
            pose(player, Pose.REST);
        });
    }

    /** Projete a plat, de tant de blocs en huit ticks ; un mur l'arrete. */
    private static void shove(ServerPlayer owner, LivingEntity target, Vec3 way, double blocks) {
        double step = blocks / 8;
        EarthForm.start(owner.serverLevel(), owner, (j, t) -> {
            if (!target.isAlive() || t >= 8) return true;
            double y = t < 2 ? 0.16 : 0;
            if (target instanceof ServerPlayer) {
                target.setDeltaMovement(way.x * step, y, way.z * step);
                target.hurtMarked = true;
            } else {
                target.move(MoverType.SELF, new Vec3(way.x * step, y, way.z * step));
                target.setDeltaMovement(0, Math.min(0, target.getDeltaMovement().y), 0);
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ le ballon

    /** Il se gonfle : bien mieux protege, mais il frappe moins fort. Vingt secondes plus tard, la meme technique le fait eclater. */
    private static boolean balloon(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (s.big > 0) {
            explode(player, move);
            return true;
        }
        Vec3 p = player.position();
        if (!player.serverLevel().noCollision(player, new AABB(p.x - 0.62, p.y + 0.01, p.z - 0.62, p.x + 0.62, p.y + 3.7, p.z + 0.62))) {
            tell(player, "onepiecemod.gum.noroom");
            return false;
        }
        s.big = 1;
        s.bigFall = 0;
        Powers.modifier(player.getAttribute(Attributes.SCALE), new AttributeModifier(BIG, BIG_SIZE, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        Powers.modifier(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), new AttributeModifier(BIG, 1, AttributeModifier.Operation.ADD_VALUE));
        ring(player, p, 2);
        sound(player, SoundEvents.PUFFER_FISH_BLOW_UP, 2F, 0.6F);
        sound(player, SoundEvents.SLIME_BLOCK_PLACE, 2F, 0.5F);
        tell(player, "onepiecemod.gum.big");
        return true;
    }

    /** Le Bastion rebondit (voir client/BastionShow) : chaque chute souleve ce qui l'entoure, d'autant plus fort qu'il tombe de haut. */
    private static void bounce(ServerPlayer player, Powers.Session s) {
        float fell = s.bigFall;
        s.bigFall = player.fallDistance;
        // il tombe encore, ou il ne tombait pas d'assez haut, ou il s'est arrete en l'air
        if (player.fallDistance >= fell - 0.01F || fell < BOUNCE || player.isInWater() || player.getAbilities().flying || !landed(player)) return;
        double force = Math.min(1, fell / 9), radius = 3.2 + 3 * force;
        float damage = (float) (7 + 13 * force) * GumForm.power(player, Move.GUMBALLOON);
        for (LivingEntity e : around(player, player.position(), radius, 3)) GumForm.hurt(player, e, damage, 0.7 + 0.7 * force, outward(player.position(), e), false);
        ring(player, player.position(), 1.4 + 1.4 * force);
        sound(player, SoundEvents.SLIME_BLOCK_FALL, 2F, 0.5F);
        sound(player, SoundEvents.GENERIC_EXPLODE.value(), (float) (0.3 + 0.5 * force), 1.4F);
    }

    /** Le sol est juste sous lui, meme s'il vient deja de repartir. */
    private static boolean landed(ServerPlayer player) {
        return player.onGround() || !player.serverLevel().noCollision(player, player.getBoundingBox().move(0, -1.6, 0));
    }

    /** En garde dans sa bulle, tout ce qu'on lui lance repart d'ou ca vient. */
    static void deflect(net.neoforged.neoforge.event.entity.ProjectileImpactEvent event) {
        if (!(event.getRayTraceResult() instanceof net.minecraft.world.phys.EntityHitResult hit) || !(hit.getEntity() instanceof ServerPlayer player) || Powers.fruit(player) != Fruit.GOMU) return;
        Powers.Session s = Powers.session(player);
        if (s.big == 0 || !guarding(player, s) || event.getProjectile().getOwner() == player) return;
        event.setCanceled(true);
        event.getProjectile().deflect(net.minecraft.world.entity.projectile.ProjectileDeflection.REVERSE, player, player, true);
        sound(player, SoundEvents.SLIME_BLOCK_HIT, 1.4F, 0.7F);
    }

    private static void deflate(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        s.big = 0;
        s.bursting = false;
        Powers.remove(player.getAttribute(Attributes.SCALE), BIG);
        Powers.remove(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), BIG);
    }

    private static void explode(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        s.bursting = true;
        sound(player, SoundEvents.PUFFER_FISH_BLOW_UP, 2.5F, 0.4F);
        begin(player, move, (j, t) -> {
            if (t < SWELL) return false;
            ServerLevel level = player.serverLevel();
            Vec3 at = player.position();
            deflate(player);
            s.gumWeak = WEAK;
            float damage = 26F * GumForm.power(player, move);
            ShowEntity.show(player, ShowEntity.Kind.BOOM, at.add(0, 0.05, 0), EarthForm.flat(player), BOOM, 0, 32);
            level.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 6F, 0.5F);
            level.playSound(null, at.x, at.y, at.z, SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, SoundSource.PLAYERS, 6F, 0.5F);
            for (LivingEntity e : around(player, at, BOOM, 14)) {
                double d = Math.hypot(e.getX() - at.x, e.getZ() - at.z);
                GumForm.hurt(player, e, (float) (damage * (1 - 0.6 * d / BOOM)), 2.2 - d / BOOM, outward(at, e), false);
            }
            tell(player, "onepiecemod.gum.weak", String.valueOf(WEAK / 20));
            return true;
        }, () -> s.bursting = false);
    }

    // ------------------------------------------------------------------ aides

    /** Une technique qui prend du temps : une seule a la fois, et elle s'arrete si on quitte la forme. */
    private static void begin(ServerPlayer player, Move move, EarthForm.Step step) { begin(player, move, step, () -> { }); }

    static void begin(ServerPlayer player, Move move, EarthForm.Step step, Runnable end) {
        Powers.Session s = Powers.session(player);
        s.gearMove = move;
        EarthForm.start(player.serverLevel(), player, (j, t) -> !ready(player) || step.run(j, t)).onEnd = () -> {
            if (s.gearMove == move) s.gearMove = null;
            end.run();
        };
    }

    private static Vec3 side(ServerPlayer player) { return Vec3.directionFromRotation(0, player.getYRot() + 90); }

    /** Ou s'arrete ce trajet : a son bout, ou au premier mur. */
    static Vec3 stop(ServerPlayer player, Vec3 from, Vec3 to) {
        HitResult wall = player.serverLevel().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        return wall.getType() == HitResult.Type.MISS ? to : wall.getLocation();
    }

    /** Le premier ennemi touche entre ces deux points par quelque chose de cette largeur. */
    static LivingEntity touched(ServerPlayer player, Vec3 from, Vec3 to, double width) {
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(width + 1), e -> Moves.canHit(player, e))) {
            AABB box = e.getBoundingBox().inflate(width);
            double d = box.contains(from) ? 0 : box.clip(from, to).map(p -> p.distanceToSqr(from)).orElse(-1.0);
            if (d >= 0 && d < least) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    private static LivingEntity nearest(ServerPlayer player, Vec3 at, double range) {
        LivingEntity best = null;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(range), e -> Moves.canHit(player, e)))
            if (best == null || e.distanceToSqr(at) < best.distanceToSqr(at)) best = e;
        return best;
    }

    static List<LivingEntity> around(ServerPlayer player, Vec3 at, double radius, double high) {
        return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius + 1, high, radius + 1),
                e -> Moves.canHit(player, e) && Math.hypot(e.getX() - at.x, e.getZ() - at.z) <= radius);
    }

    private static Vec3 outward(Vec3 at, LivingEntity e) {
        Vec3 way = new Vec3(e.getX() - at.x, 0, e.getZ() - at.z);
        return way.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : way.normalize();
    }

    /** Le point du corps le plus proche d'ici : l'eclat se voit devant lui, pas dedans. */
    static Vec3 near(LivingEntity e, Vec3 at) {
        AABB box = e.getBoundingBox();
        return new Vec3(Mth.clamp(at.x, box.minX, box.maxX), Mth.clamp(at.y, box.minY, box.maxY), Mth.clamp(at.z, box.minZ, box.maxZ));
    }

    /** Etourdi : ni bouger, ni sauter, ni frapper. "after" : le temps qu'il finisse d'etre projete. */
    static void daze(ServerPlayer owner, LivingEntity target, int ticks, int after) {
        int all = ticks + after;
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, all, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, all, 200, true, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, all, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, all, 9, true, false, false));
        ShowEntity.on(owner, ShowEntity.Kind.DAZE, target, 1, all);
        EarthForm.start(owner.serverLevel(), owner, (j, t) -> {
            if (!target.isAlive() || t >= all) return true;
            if (t < after) return false;
            target.setDeltaMovement(0, Math.min(target.getDeltaMovement().y, 0), 0);
            target.hurtMarked = true;
            return false;
        });
    }

    /** Dans "aux" d'un impact, celui de chaque forme (client/GearShow, tools/voxel/coups.py) : la troisieme, la Fulgurance, la premiere, la seconde, le ballon. Un anneau peut aussi etre rouge. */
    public static final int PINK = 0, RED = 1, STAR = 2, JET = 3, WAVE = 4;

    static int style(Powers.Session s) { return s.snake ? RED : s.big > 0 ? WAVE : s.gear > 1 ? PINK : s.gear == 1 ? JET : STAR; }

    static void blow(ServerPlayer player, Vec3 at, Vec3 way, double size) { ShowEntity.show(player, ShowEntity.Kind.BLOW, at, way, size, style(Powers.session(player)), 10); }

    static void ring(ServerPlayer player, Vec3 at, double size) {
        boolean snake = Powers.session(player).snake;
        ShowEntity.show(player, ShowEntity.Kind.RING, at, EarthForm.flat(player), size, snake ? RED : 0, 10);
        if (!snake) player.serverLevel().sendParticles(ParticleTypes.CLOUD, at.x, at.y + 0.2, at.z, 6, 0.5, 0.1, 0.5, 0.05);
    }

    static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.getX(), player.getY(), player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    static void tell(ServerPlayer player, String key, Object... with) { player.displayClientMessage(Component.translatable(key, with), true); }

    private GearForm() {}
}
