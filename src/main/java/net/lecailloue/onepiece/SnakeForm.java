package net.lecailloue.onepiece;

import net.lecailloue.onepiece.GearForm.Pose;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * La Fulgurance elastique : l'autre visage de la troisieme forme du caoutchouc, tout en vitesse. Le joueur garde son skin et sa taille, ses
 * avant-bras et ses jambes deviennent de cristal (client/SurgeBody). C'est la forme la plus rapide : il dashe comme dans la seconde, file par
 * grands bonds d'un nuage de vapeur a l'autre, et a mains nues un simple clic envoie son poing a dix blocs. Elle s'ouvre depuis le Boundman, a qui voit deja
 * dans le futur (Haki) ; alors, les coups directs de ceux qui voient moins loin ne le touchent plus. Ses techniques : la frappe qui file tout droit, celle
 * qui rebondit d'un ennemi a l'autre, la rafale, les poings de cote, les trois teleportations, le grand saut, et les deux bras qui rebondissent partout. Un bras est un ShowEntity : sa place est celle du poing, sa valeur la longueur sortie ; le client retient son chemin (client/SnakeArm).
 */
public final class SnakeForm {
    /** Les effets de vitesse et de celerite (0 : le premier niveau), et l'attente entre deux dashs. */
    static final int SPEED = 6, HASTE = 4, DASH_WAIT = 10;
    /** Jusqu'ou part son poing quand il clique a mains nues (sa force est dans GearForm.arms). */
    public static final int PUNCH = 10;
    /** Un grand bond : l'attente avant le suivant, la vitesse vers l'avant (le client la tient, AirHops) et vers le haut, en blocs par tick. */
    public static final int BOUND_WAIT = 13;
    public static final double BOUND_SPEED = 1.05, BOUND_UP = 1.05;
    /** Jusqu'ou vont la frappe, le chemin brise (en tout) et la rafale. */
    public static final double LUNGE = 26, BROKEN = 110, FLURRY = 26;
    /** Dans "aux" d'un bras : le gauche, il revient, c'est un poing de la rafale (sans bras jusqu'a l'epaule). */
    public static final int LEFT = 1, BACK = 2, FREE = 4, WEB = 8;
    /** Les poings de cote ; d'ou il voit les proies de ses teleportations, et combien. */
    public static final double SIDES = 10, BLINK = 24;
    public static final int PREYS = 3, BOUNCES = 5;
    /** Le grand saut : trois secondes de charge, de trente a cinquante blocs de haut. */
    public static final int LEAP_CHARGE = 60;
    public static final double LEAP_LOW = 30, LEAP_HIGH = 50;
    /** Les bras fous : quinze secondes, jamais a plus de trente blocs ; leur vitesse au depart, ce que chaque rebond y ajoute, et le maximum. */
    public static final int RICOCHET = 300;
    public static final double AWAY = 30, SPEED_FIRST = 1.5, SPEED_MORE = 1.12, SPEED_MOST = 4.6;

    static boolean is(Move move) { return move == Move.GUMLUNGE || move == Move.GUMBROKEN || move == Move.GUMFLURRY || move == Move.GUMSIDES || move == Move.GUMBLINK || move == Move.GUMLEAP || move == Move.GUMRICOCHET; }

    /** Une forme rapide et a taille humaine : elle dashe. */
    static boolean swift(Powers.Session s) { return s.gear == 1 || s.snake; }

    static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case GUMSNAKE -> toggle(player);
            case GUMLUNGE -> lunge(player, move);
            case GUMBROKEN -> broken(player, move, target);
            case GUMFLURRY -> flurry(player, move);
            case GUMSIDES -> sides(player, move);
            case GUMBLINK -> { return blink(player, move); }
            case GUMLEAP -> leap(player, move);
            case GUMRICOCHET -> ricochet(player, move);
            default -> { return false; }
        }
        return true;
    }

    // ------------------------------------------------------------------ la forme

    private static void toggle(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.snake) {
            GearForm.leave(player, 1);
            GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_BLAST, 1F, 1.3F);
        } else {
            // depuis le Colosse ou le ballon, il retrouve d'abord sa taille
            GearForm.leave(player, 2);
            s.snake = true;
            GearForm.arms(player, s, false);
            GearForm.ring(player, player.position(), 1.6);
            GearForm.sound(player, SoundEvents.FIRE_EXTINGUISH, 0.9F, 0.6F);
            GearForm.sound(player, SoundEvents.AMETHYST_BLOCK_RESONATE, 2F, 0.7F);
            GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_BLAST, 1.2F, 0.7F);
            GearForm.tell(player, "onepiecemod.gum.snake.on");
        }
        Powers.sync(player);
    }

    /** Appele par GearForm.leave. */
    static void leave(Powers.Session s) {
        s.snake = false;
        s.snakeArms = 0;
    }

    /** Un grand bond en arc vers l'avant (ou la ou poussent les touches) : il prend appui sur un nuage de vapeur, au sol comme en l'air. */
    static void bound(ServerPlayer player, Powers.Session s) {
        s.hopWait = BOUND_WAIT;
        Vec3 front = EarthForm.flat(player), way = front.scale(s.hopAhead).add(new Vec3(front.z, 0, -front.x).scale(s.hopLeft));
        way = way.lengthSqr() < 0.01 ? front : way.normalize();
        GumForm.boost(player, way.scale(BOUND_SPEED).add(0, BOUND_UP, 0));
        GearForm.pose(player, Pose.BOUND);
        GearForm.sound(player, SoundEvents.SLIME_JUMP, 1.1F, 1.1F + 0.04F * s.hops);
        GearForm.sound(player, SoundEvents.FIRE_EXTINGUISH, 0.45F, 1.5F);
        GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 0.8F, 1.1F + 0.04F * s.hops);
        GearForm.tell(player, s.hops < GearForm.HOPS ? "onepiecemod.gum.hop.left" : "onepiecemod.gum.hop.last", String.valueOf(GearForm.HOPS - s.hops));
    }

    // ------------------------------------------------------------------ un bras

    private static Vec3 shoulder(ServerPlayer player, int side) {
        return player.position().add(Vec3.directionFromRotation(0, player.getYRot() + 90).scale((side == 0 ? 0.36 : -0.36) * player.getScale())).add(0, 1.2 * player.getScale(), 0);
    }

    /** Ce qu'il regarde : un ennemi, un mur, ou le bout de sa portee. */
    private static Vec3 goal(ServerPlayer player, double range) {
        Vec3 eye = player.getEyePosition(), far = GearForm.stop(player, eye, eye.add(player.getLookAngle().scale(range)));
        LivingEntity seen = GearForm.touched(player, eye, far, 0.6);
        return seen != null ? seen.getBoundingBox().getCenter() : far;
    }

    private static Vec3 toward(Vec3 from, Vec3 to, Vec3 otherwise) {
        Vec3 way = to.subtract(from);
        return way.lengthSqr() < 0.01 ? otherwise : way.normalize();
    }

    /** Un poing qui avance avec son bras, jusqu'a l'epaule ou non. */
    private static final class Arm {
        final ServerPlayer player;
        final ShowEntity show;
        final int kind;
        final Set<Integer> hit = new HashSet<>();
        Vec3 at, way;
        double length;
        boolean back;

        Arm(ServerPlayer player, int kind, Vec3 from, Vec3 way) {
            this.player = player;
            this.kind = kind;
            at = from;
            this.way = way;
            show = ShowEntity.show(player, ShowEntity.Kind.ARM, from, way, 0, kind, (kind & WEB) != 0 ? RICOCHET + 60 : 200);
            if ((kind & FREE) == 0) Powers.session(player).snakeArms |= 1 << (kind & LEFT);
        }

        /** Avance de "step" blocs, et rend tout ce qu'il traverse pour la premiere fois ; "wall" si un mur l'arrete. */
        List<LivingEntity> go(double step, boolean[] wall) {
            Vec3 next = GearForm.stop(player, at, at.add(way.scale(step))), from = at;
            double done = next.distanceTo(from);
            wall[0] = done < step - 0.05;
            // il reste un peu devant le mur, pour pouvoir repartir
            if (wall[0]) next = from.add(way.scale(Math.max(0, done - 0.35)));
            length += next.distanceTo(from);
            at = next;
            show.at(at, way);
            show.size(length);
            return sweep(from, next);
        }

        private List<LivingEntity> sweep(Vec3 from, Vec3 end) {
            return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(from, end).inflate(1.6), e -> Moves.canHit(player, e) && !hit.contains(e.getId())
                    && (e.getBoundingBox().inflate(0.55).contains(from) || e.getBoundingBox().inflate(0.55).clip(from, end).isPresent())).stream().peek(e -> hit.add(e.getId())).toList();
        }

        /** Avance de "step" blocs ; un mur le renvoie, en "wall". Il repart un peu de travers, jamais dans le mur. */
        List<LivingEntity> bounce(double step, boolean[] wall) {
            Vec3 from = at, to = at.add(way.scale(step));
            BlockHitResult block = player.serverLevel().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
            wall[0] = block.getType() != HitResult.Type.MISS;
            if (wall[0]) {
                Vec3 n = Vec3.atLowerCornerOf(block.getDirection().getNormal());
                to = block.getLocation().add(n.scale(0.3));
                var random = player.getRandom();
                Vec3 back = way.subtract(n.scale(2 * way.dot(n))).add(random.nextGaussian() * 0.22, random.nextGaussian() * 0.22, random.nextGaussian() * 0.22);
                double off = back.dot(n);
                way = (off < 0.15 ? back.add(n.scale(0.15 - off)) : back).normalize();
            }
            length += to.distanceTo(from);
            at = to;
            show.at(at, way);
            show.size(length);
            return sweep(from, to);
        }

        /** Un coup : l'eclat se voit devant l'ennemi, pas dedans. */
        void strike(LivingEntity e, float damage, double push, double size) {
            GumForm.hurt(player, e, damage, push, way, true);
            GearForm.blow(player, GearForm.near(e, at.subtract(way.scale(1.5))), way, size);
        }

        /** Il revient par le meme chemin. Vrai quand il est rentre. */
        boolean home(double step) {
            if (!back) {
                back = true;
                show.setAux(kind | BACK);
            }
            length -= step;
            show.size(Math.max(0, length));
            return length <= 0;
        }

        void end() {
            show.discard();
            if ((kind & FREE) == 0) Powers.session(player).snakeArms &= ~(1 << (kind & LEFT));
        }
    }

    /** Un bras apres l'autre. */
    private static int next(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        s.snakeLeft = !s.snakeLeft;
        return s.snakeLeft ? LEFT : 0;
    }

    // ------------------------------------------------------------------ les techniques

    /** Frappe extensible : le bras file tout droit sur vingt-six blocs et traverse tout ce qu'il touche. */
    private static void lunge(ServerPlayer player, Move move) {
        int side = next(player);
        float damage = 11F * GumForm.power(player, move);
        Vec3 from = shoulder(player, side);
        Arm arm = new Arm(player, side, from, toward(from, goal(player, LUNGE), player.getLookAngle()));
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 1.3F);
        GearForm.sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 1.4F, 0.7F);
        GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1F, 1.2F);
        boolean[] wall = new boolean[1];
        GearForm.begin(player, move, (j, t) -> {
            if (arm.back) return arm.home(6.5);
            for (LivingEntity e : arm.go(3.6, wall)) {
                arm.strike(e, damage, 1.5, 0.95);
                e.level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, net.minecraft.sounds.SoundSource.PLAYERS, 1.3F, 0.7F);
            }
            if (!wall[0] && arm.length < LUNGE) return false;
            GearForm.blow(player, arm.at, arm.way, 0.8);
            GearForm.sound(player, SoundEvents.PISTON_CONTRACT, 1F, 1.4F);
            return arm.home(0.5);
        }, arm::end);
    }

    /** Trajectoire brisee : le poing part de travers, change brusquement de direction, de plus en plus vite, et finit toujours sur sa proie ; puis il rebondit sur la suivante, cinq en tout. */
    private static void broken(ServerPlayer player, Move move, LivingEntity target) {
        int side = next(player);
        float damage = 12F * GumForm.power(player, move);
        Vec3 from = shoulder(player, side), aim = goal(player, 28);
        LivingEntity[] prey = {target != null ? target : ahead(player, 28)};
        Arm arm = new Arm(player, side, from, player.getLookAngle());
        // combien de virages, combien de ticks avant le prochain, combien de proies encore
        int[] turns = {0}, leg = {0}, more = {BOUNCES};
        boolean[] wall = new boolean[1];
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 1.1F);
        GearForm.begin(player, move, (j, t) -> {
            if (arm.back) return arm.home(8);
            // sa proie est morte, ou il n'en avait pas encore : la plus proche de son poing
            if (prey[0] == null ? more[0] > 0 : !prey[0].isAlive()) prey[0] = closest(player, arm.at, prey[0] == null ? 7 : 16, arm.hit);
            Vec3 end = prey[0] != null ? prey[0].getBoundingBox().getCenter() : aim, straight = toward(arm.at, end, arm.way);
            double far = end.distanceTo(arm.at), speed = Math.min(4.2, 2.3 + 0.3 * turns[0]);
            boolean direct = turns[0] > 3 || far < 5;
            if (wall[0]) {
                // un mur : il passe par-dessus
                arm.way = straight.scale(0.5).add(0, 1, 0).normalize();
                leg[0] = 2;
                turns[0]++;
            } else if (direct) arm.way = straight;
            else if (--leg[0] <= 0) {
                turns[0]++;
                leg[0] = far > 12 ? 3 : 2;
                double turn = Math.toRadians((turns[0] % 2 == 0 ? 1 : -1) * (side == 0 ? 1 : -1) * (46 + player.getRandom().nextInt(16)));
                arm.way = straight.yRot((float) turn).add(0, turns[0] % 3 == 1 ? 0.45 : turns[0] % 3 == 2 ? -0.1 : 0.2, 0).normalize();
                player.serverLevel().playSound(null, arm.at.x, arm.at.y, arm.at.z, SoundEvents.PLAYER_ATTACK_SWEEP, net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.1F + 0.12F * turns[0]);
            }
            for (LivingEntity e : arm.go(direct ? Math.min(speed, far + 0.4) : speed, wall)) {
                boolean found = e == prey[0];
                arm.strike(e, found ? damage : damage * 0.5F, found ? 0.9 : 0.4, found ? 0.95 : 0.6);
                if (!found) continue;
                GearForm.daze(player, e, 20, 6);
                player.serverLevel().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, net.minecraft.sounds.SoundSource.PLAYERS, 1.4F, 0.7F);
                prey[0] = --more[0] > 0 ? closest(player, arm.at, 16, arm.hit) : null;
                turns[0] = 2;
                leg[0] = 0;
                if (prey[0] == null) return arm.home(0.5);
            }
            if (arm.length > BROKEN || t > 90 || prey[0] == null && direct && far < 1.5) return arm.home(0.5);
            return false;
        }, arm::end);
    }

    /** Celui qu'il a le plus devant lui, meme s'il ne le vise pas vraiment. */
    private static LivingEntity ahead(ServerPlayer player, double range) {
        LivingEntity best = null;
        double most = 0.62;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range), e -> Moves.canHit(player, e) && player.hasLineOfSight(e))) {
            Vec3 way = e.getBoundingBox().getCenter().subtract(player.getEyePosition());
            double score = way.normalize().dot(player.getLookAngle()) - 0.006 * way.length();
            if (score <= most) continue;
            most = score;
            best = e;
        }
        return best;
    }

    private static LivingEntity closest(ServerPlayer player, Vec3 at, double range, Set<Integer> but) {
        LivingEntity best = null;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(range), e -> Moves.canHit(player, e) && !but.contains(e.getId())))
            if (best == null || e.distanceToSqr(at) < best.distanceToSqr(at)) best = e;
        return best;
    }

    /** Rafale fulgurante : trois secondes de poings, un tous les deux ticks, qui partent de partout et se redressent vers ce qu'il regarde. */
    private static void flurry(ServerPlayer player, Move move) {
        GearForm.pose(player, Pose.BARRAGE);
        GearForm.begin(player, move, (j, t) -> {
            if (t >= 60) return true;
            if (t % 2 == 0) {
                shot(player, move, t / 2);
                GearForm.sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 0.7F, 1.1F + 0.1F * (t / 2 % 4));
            }
            if (t % 6 == 0) GearForm.sound(player, SoundEvents.PISTON_EXTEND, 0.7F, 1.6F);
            return false;
        }, () -> GearForm.pose(player, Pose.REST));
    }

    private static void shot(ServerPlayer player, Move move, int n) {
        var random = player.getRandom();
        float damage = 1.9F * GumForm.power(player, move);
        Vec3 look = player.getLookAngle(), right = Vec3.directionFromRotation(0, player.getYRot() + 90), spread = new Vec3(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).scale(0.5);
        double across = (n % 2 == 0 ? 1 : -1) * (0.5 + 0.5 * random.nextDouble()), high = random.nextDouble() * 1.3 - 0.5;
        Vec3 from = shoulder(player, n % 2).add(right.scale(across * 0.5)).add(0, high * 0.4, 0).add(look.scale(0.6)), goal = goal(player, FLURRY).add(spread);
        // il s'ecarte d'abord, puis se casse vers le but
        Arm arm = new Arm(player, n % 2 | FREE, from, look.add(right.scale(across * 0.55)).add(0, high * 0.45, 0).normalize());
        boolean[] wall = new boolean[1];
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            if (t == 2) arm.way = toward(arm.at, goal, look);
            for (LivingEntity e : arm.go(2.7, wall)) {
                arm.strike(e, damage, 0.1, 0.42);
                return true;
            }
            if (wall[0]) GearForm.blow(player, arm.at, arm.way, 0.4);
            return wall[0] || arm.length > FLURRY;
        }).onEnd = () -> arm.show.leave(3);
    }

    /** Poings de cote : a droite et a gauche, ils partent en eventail et touchent tout ce qui est a dix blocs a la ronde, quatre fois. */
    private static void sides(ServerPlayer player, Move move) {
        float damage = 3.6F * GumForm.power(player, move);
        GearForm.pose(player, Pose.BARRAGE);
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 1.2F);
        GearForm.begin(player, move, (j, t) -> {
            if (t >= 28) return true;
            // un poing de chaque cote a la fois ; l'eventail va de l'avant vers l'arriere, puis revient
            double fan = -65 + 130 * Math.abs(1 - t % 14 / 7.0);
            for (int side = 0; side < 2; side++) {
                Vec3 way = Vec3.directionFromRotation((float) (player.getRandom().nextGaussian() * 5), player.getYRot() + (side == 0 ? 1 : -1) * (float) (90 + fan));
                jab(player, side, way);
            }
            if (t % 2 == 0) GearForm.sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 0.9F, 0.9F + 0.1F * (t / 2 % 4));
            if (t % 7 != 3) return false;
            for (LivingEntity e : GearForm.around(player, player.position(), SIDES, 5)) {
                Vec3 way = toward(player.position(), e.position(), player.getLookAngle());
                GumForm.hurt(player, e, damage, t > 20 ? 1.1 : 0.15, way, true);
                GearForm.blow(player, GearForm.near(e, player.getEyePosition()), way, 0.7);
                e.level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 0.9F, 0.9F);
            }
            return false;
        }, () -> GearForm.pose(player, Pose.REST));
    }

    /** Un de ces poings : il ne fait que se voir, l'eventail frappe pour tous. */
    private static void jab(ServerPlayer player, int side, Vec3 way) {
        Arm arm = new Arm(player, side | FREE, shoulder(player, side).add(way.scale(0.5)), way);
        boolean[] wall = new boolean[1];
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            arm.go(3.3, wall);
            return wall[0] || arm.length >= SIDES - 0.5;
        }).onEnd = () -> arm.show.leave(3);
    }

    /** Il disparait et frappe, l'un apres l'autre, les trois ennemis les plus proches. */
    private static boolean blink(ServerPlayer player, Move move) {
        List<LivingEntity> preys = player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(BLINK), e -> Moves.canHit(player, e) && e.distanceTo(player) <= BLINK && player.hasLineOfSight(e))
                .stream().sorted(Comparator.comparingDouble(e -> e.distanceToSqr(player))).limit(PREYS).toList();
        if (preys.isEmpty()) {
            GearForm.tell(player, "onepiecemod.no_target");
            return false;
        }
        float damage = 10F * GumForm.power(player, move);
        GearForm.begin(player, move, (j, t) -> {
            int n = t / 9;
            if (n >= preys.size()) return true;
            LivingEntity e = preys.get(n);
            player.fallDistance = 0;
            if (t % 9 == 0) {
                if (e.isAlive() && e.level() == player.level()) appear(player, e);
            } else if (t % 9 == 3 && e.isAlive() && e.distanceTo(player) < 6 + e.getBbWidth()) {
                Vec3 way = toward(player.getEyePosition(), e.getBoundingBox().getCenter(), player.getLookAngle());
                player.swing(InteractionHand.MAIN_HAND, true);
                GumForm.hurt(player, e, damage, 1.2, way, true);
                GearForm.blow(player, GearForm.near(e, player.getEyePosition()), way, 1.25);
                e.level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1.5F, 0.7F);
            }
            // le temps du coup, il ne retombe pas
            if (t % 9 < 5) GumForm.boost(player, Vec3.ZERO);
            return false;
        }, () -> { });
        return true;
    }

    /** Derriere sa proie si la place est libre, sinon tout autour ; tourne vers elle. */
    private static void appear(ServerPlayer player, LivingEntity e) {
        double far = e.getBbWidth() / 2 + 1.1, first = Math.toRadians(e.getYRot() - 90);
        Vec3 to = null;
        for (int i = 0; i < 32 && to == null; i++) {
            double turn = first + (i % 8 + 1) / 2 * (i % 2 == 0 ? 1 : -1) * Math.PI / 4, up = new double[]{0, 1, -1, 2}[i / 8];
            Vec3 p = e.position().add(Math.cos(turn) * far, up, Math.sin(turn) * far);
            if (player.serverLevel().noCollision(player, player.getDimensions(net.minecraft.world.entity.Pose.STANDING).makeBoundingBox(p))) to = p;
        }
        if (to == null) return;
        puff(player);
        GearForm.ring(player, player.position().add(0, 0.6, 0), 1.1);
        Vec3 look = e.getBoundingBox().getCenter().subtract(to.add(0, player.getEyeHeight(), 0));
        if (player instanceof net.neoforged.neoforge.common.util.FakePlayer) player.setPos(to);
        player.teleportTo(player.serverLevel(), to.x, to.y, to.z, (float) Math.toDegrees(Math.atan2(-look.x, look.z)), (float) -Math.toDegrees(Math.atan2(look.y, look.horizontalDistance())));
        puff(player);
        GearForm.sound(player, SoundEvents.ENDER_DRAGON_FLAP, 0.8F, 1.9F);
        GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1F, 1.7F);
    }

    private static void puff(ServerPlayer player) { player.serverLevel().sendParticles(OnePieceMod.STEAM.get(), player.getX(), player.getY() + 0.9, player.getZ(), 10, 0.3, 0.5, 0.3, 0.04); }

    /** Le grand saut : il se ramasse, trois secondes au plus, puis s'envole de trente a cinquante blocs ; le sol se creuse sous lui et frappe tout pres. Rappuyer le lache plus tot. */
    private static void leap(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        s.gumFire = false;
        GearForm.pose(player, Pose.SQUAT);
        GearForm.begin(player, move, (j, t) -> {
            float charge = Math.min(1F, t / (float) LEAP_CHARGE);
            if (t < LEAP_CHARGE && !(s.gumFire && t >= 5)) {
                GearForm.still(player);
                if (t % 5 == 0) {
                    GearForm.sound(player, SoundEvents.PISTON_CONTRACT, 0.9F, 0.5F + charge);
                    player.serverLevel().sendParticles(OnePieceMod.STEAM.get(), player.getX(), player.getY() + 0.2, player.getZ(), 3 + (int) (7 * charge), 0.5 + charge, 0.1, 0.5 + charge, 0.03);
                }
                if (t % 20 == 0) GearForm.ring(player, player.position().add(0, 0.05, 0), 1.2 + 1.6 * charge);
                return false;
            }
            launch(player, move, charge);
            return true;
        }, () -> GearForm.pose(player, Pose.REST));
    }

    /** La vitesse qu'il faut pour monter de cette hauteur (la pesanteur et l'air freinent un joueur a chaque tick). */
    static double rise(double height) {
        double low = 0, high = 3.9;
        for (int i = 0; i < 30; i++) {
            double mid = (low + high) / 2, up = 0;
            for (double v = mid; v > 0; v = (v - 0.08) * 0.98) up += v;
            if (up < height) low = mid;
            else high = mid;
        }
        return high;
    }

    private static void launch(ServerPlayer player, Move move, float charge) {
        ServerLevel level = player.serverLevel();
        Vec3 at = player.position();
        double wide = 4 + 6 * charge;
        float damage = (7F + 13F * charge) * GumForm.power(player, move);
        boolean ground = player.onGround();
        ShowEntity.show(player, ShowEntity.Kind.LAND, at.add(0, 0.05, 0), EarthForm.flat(player), wide, 0, 22);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 2F + 2 * charge, 0.9F - 0.3F * charge);
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.6F, 0.5F);
        GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1.6F, 0.6F);
        for (LivingEntity e : GearForm.around(player, at, wide, 5)) {
            double d = Math.hypot(e.getX() - at.x, e.getZ() - at.z);
            GumForm.hurt(player, e, (float) (damage * (1 - 0.5 * d / wide)), 0.7 + 0.7 * charge, toward(at, e.position(), player.getLookAngle()), true);
        }
        GumForm.boost(player, new Vec3(0, rise(LEAP_LOW + (LEAP_HIGH - LEAP_LOW) * charge), 0));
        if (ground) GumForm.crater(level, BlockPos.containing(at.x, at.y - 0.2, at.z), 2 + Math.round(5 * charge), 1 + Math.round(3 * charge));
        // il ne se fait pas mal en retombant de la
        EarthForm.start(level, player, (j, t) -> {
            player.fallDistance = 0;
            if (t % 2 == 0 && t < 30) level.sendParticles(OnePieceMod.STEAM.get(), player.getX(), player.getY(), player.getZ(), 3, 0.2, 0.2, 0.2, 0.02);
            return t > 5 && (player.onGround() || player.isInWater()) || t > 400;
        });
    }

    /** Les bras fous : les deux partent devant lui et rebondissent partout pendant quinze secondes, plus vite a chaque obstacle. Rappuyer les rappelle. */
    private static void ricochet(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        s.gumFire = false;
        float damage = 4.2F * GumForm.power(player, move);
        Vec3 look = player.getLookAngle(), right = Vec3.directionFromRotation(0, player.getYRot() + 90);
        Arm[] arms = new Arm[2];
        double[] speed = {SPEED_FIRST, SPEED_FIRST};
        List<Map<Integer, Integer>> last = List.of(new HashMap<>(), new HashMap<>());
        for (int i = 0; i < 2; i++) arms[i] = new Arm(player, i | WEB, shoulder(player, i), look.add(right.scale(i == 0 ? 0.12 : -0.12)).normalize());
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.6F, 1F);
        GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1.3F, 0.9F);
        boolean[] wall = new boolean[1], home = new boolean[2];
        GearForm.begin(player, move, (j, t) -> {
            boolean over = t >= RICOCHET || s.gumFire && t > 10;
            for (int i = 0; i < 2; i++) {
                Arm arm = arms[i];
                if (over || arm.back) {
                    if (!home[i]) home[i] = arm.home(Math.max(9, arm.length / 7));
                    continue;
                }
                arm.hit.clear();
                List<LivingEntity> met = arm.bounce(speed[i], wall);
                for (LivingEntity e : met) {
                    // le meme ennemi, pas plus d'une fois toutes les huit ticks par bras
                    if (t - last.get(i).getOrDefault(e.getId(), -99) < 8) continue;
                    last.get(i).put(e.getId(), t);
                    arm.strike(e, (float) (damage * (0.7 + 0.3 * speed[i] / SPEED_FIRST)), 0.5, 0.8);
                    e.level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1F, 0.8F);
                }
                if (wall[0]) {
                    speed[i] = Math.min(SPEED_MOST, speed[i] * SPEED_MORE);
                    GearForm.blow(player, arm.at, arm.way, 0.55);
                    player.serverLevel().playSound(null, arm.at.x, arm.at.y, arm.at.z, SoundEvents.SLIME_ATTACK, SoundSource.PLAYERS, 0.8F, (float) (0.7 + 0.18 * speed[i]));
                    // une fois sur deux, il repart vers un ennemi en vue
                    LivingEntity e = player.getRandom().nextBoolean() ? closest(player, arm.at, 16, Set.of()) : null;
                    if (e != null && GearForm.stop(player, arm.at, e.getBoundingBox().getCenter()).distanceToSqr(e.getBoundingBox().getCenter()) < 0.01) arm.way = toward(arm.at, e.getBoundingBox().getCenter(), arm.way);
                }
                // jamais a plus de trente blocs : il se retourne, vers un point du sol autour du lanceur
                Vec3 out = arm.at.subtract(player.position());
                if (out.length() > AWAY - speed[i] && out.dot(arm.way) > 0) {
                    var random = player.getRandom();
                    Vec3 goal = player.position().add(random.nextGaussian() * 9, -1, random.nextGaussian() * 9);
                    arm.way = toward(arm.at, goal, arm.way);
                }
            }
            return home[0] && home[1];
        }, () -> {
            for (Arm arm : arms) arm.end();
        });
    }

    // ------------------------------------------------------------------ voir dans le futur

    /** Dans cette forme, il esquive tous les coups directs de ceux qui voient moins loin que lui dans le futur. Ni les projectiles, ni les explosions. */
    static void foresee(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || Powers.fruit(player) != Fruit.GOMU) return;
        Powers.Session s = Powers.session(player);
        DamageSource source = event.getSource();
        if (!s.snake || Powers.disabled(player) || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) || source.is(DamageTypeTags.IS_EXPLOSION) || source.is(DamageTypeTags.IS_PROJECTILE)) return;
        if (!(source.getEntity() instanceof LivingEntity foe) || foe == player || source.getDirectEntity() != foe || Haki.future(player) <= Haki.future(foe)) return;
        event.setCanceled(true);
        long now = player.serverLevel().getGameTime();
        if (now - s.dodgedAt < 6) return;
        s.dodgedAt = now;
        puff(player);
        GearForm.sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 0.8F, 1.8F);
        GearForm.sound(player, SoundEvents.AMETHYST_BLOCK_CHIME, 1F, 1.6F);
    }

    private SnakeForm() {}
}
