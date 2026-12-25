package net.lecailloue.onepiece;

import net.lecailloue.onepiece.GearForm.Pose;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * La Fulgurance elastique : l'autre visage de la troisieme forme du caoutchouc, tout en vitesse. Le joueur garde son skin et sa taille, ses
 * avant-bras et ses jambes deviennent de cristal (client/SurgeBody). C'est la forme la plus rapide : il dashe comme dans la seconde, file par
 * grands bonds d'un nuage de vapeur a l'autre, et a mains nues un simple clic envoie son poing a dix blocs. Trois techniques : la frappe qui file tout droit, celle qui change de direction jusqu'a trouver sa proie, et la
 * rafale. Un bras est un ShowEntity : sa place est celle du poing, sa valeur la longueur sortie ; le client retient son chemin (client/SnakeArm).
 */
public final class SnakeForm {
    /** Les effets de vitesse et de celerite (0 : le premier niveau), et l'attente entre deux dashs. */
    static final int SPEED = 6, HASTE = 4, DASH_WAIT = 10;
    /** Jusqu'ou part son poing quand il clique a mains nues, et de combien il frappe plus fort. */
    public static final int PUNCH = 10, FORCE = 6;
    /** Un grand bond : l'attente avant le suivant, la vitesse vers l'avant (le client la tient, AirHops) et vers le haut, en blocs par tick. */
    public static final int BOUND_WAIT = 13;
    public static final double BOUND_SPEED = 1.05, BOUND_UP = 1.05;
    /** Jusqu'ou vont la frappe, le chemin brise (en tout) et la rafale. */
    public static final double LUNGE = 26, BROKEN = 70, FLURRY = 26;
    /** Dans "aux" d'un bras : le gauche, il revient, c'est un poing de la rafale (sans bras jusqu'a l'epaule). */
    public static final int LEFT = 1, BACK = 2, FREE = 4;
    private static final ResourceLocation REACH = OnePieceMod.id("snake_reach"), FIST = OnePieceMod.id("snake_fist");

    static boolean is(Move move) { return move == Move.GUMLUNGE || move == Move.GUMBROKEN || move == Move.GUMFLURRY; }

    /** Une forme rapide et a taille humaine : elle dashe. */
    static boolean swift(Powers.Session s) { return s.gear == 1 || s.snake; }

    static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case GUMSNAKE -> toggle(player);
            case GUMLUNGE -> lunge(player, move);
            case GUMBROKEN -> broken(player, move, target);
            case GUMFLURRY -> flurry(player, move);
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
            tick(player, s);
            GearForm.ring(player, player.position(), 1.6);
            GearForm.sound(player, SoundEvents.FIRE_EXTINGUISH, 0.9F, 0.6F);
            GearForm.sound(player, SoundEvents.AMETHYST_BLOCK_RESONATE, 2F, 0.7F);
            GearForm.sound(player, SoundEvents.FIREWORK_ROCKET_BLAST, 1.2F, 0.7F);
            GearForm.tell(player, "onepiecemod.gum.snake.on");
        }
        Powers.sync(player);
    }

    /** Appele par GearForm.leave. */
    static void leave(ServerPlayer player, Powers.Session s) {
        s.snake = false;
        s.snakeArms = 0;
        Powers.remove(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), REACH);
        Powers.remove(player.getAttribute(Attributes.ATTACK_DAMAGE), FIST);
    }

    /** A mains nues son poing part au loin ; avec un objet en main, son bras est seulement un peu plus long. */
    static void tick(ServerPlayer player, Powers.Session s) {
        if (!s.snake) return;
        boolean bare = player.getMainHandItem().isEmpty();
        give(player, Attributes.ENTITY_INTERACTION_RANGE, REACH, bare ? PUNCH - 3 : 2);
        give(player, Attributes.ATTACK_DAMAGE, FIST, bare ? FORCE : 0);
    }

    private static void give(ServerPlayer player, Holder<Attribute> what, ResourceLocation id, double much) {
        AttributeInstance attribute = player.getAttribute(what);
        AttributeModifier old = attribute == null ? null : attribute.getModifier(id);
        if (attribute == null || old != null && old.amount() == much) return;
        Powers.modifier(attribute, new AttributeModifier(id, much, AttributeModifier.Operation.ADD_VALUE));
    }

    /** Son poing vient de toucher : un eclat rouge devant l'ennemi. */
    static void punch(AttackEntityEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !(event.getTarget() instanceof LivingEntity e) || Powers.fruit(player) != Fruit.GOMU || !Powers.session(player).snake
                || !player.getMainHandItem().isEmpty() || !Moves.canHit(player, e)) return;
        GearForm.blow(player, GearForm.near(e, player.getEyePosition()), player.getLookAngle(), 0.6);
        player.serverLevel().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.1F);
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
            show = ShowEntity.show(player, ShowEntity.Kind.ARM, from, way, 0, kind, 200);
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
            Vec3 end = next;
            return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(from, end).inflate(1.6), e -> Moves.canHit(player, e) && !hit.contains(e.getId())
                    && (e.getBoundingBox().inflate(0.55).contains(from) || e.getBoundingBox().inflate(0.55).clip(from, end).isPresent())).stream().peek(e -> hit.add(e.getId())).toList();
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

    /** Trajectoire brisee : le poing part de travers, change brusquement de direction, de plus en plus vite, et finit toujours sur sa proie ; puis il en cherche une autre. */
    private static void broken(ServerPlayer player, Move move, LivingEntity target) {
        int side = next(player);
        float damage = 12F * GumForm.power(player, move);
        Vec3 from = shoulder(player, side), aim = goal(player, 28);
        LivingEntity[] prey = {target != null ? target : ahead(player, 28)};
        Arm arm = new Arm(player, side, from, player.getLookAngle());
        // combien de virages, combien de ticks avant le prochain, combien de proies encore
        int[] turns = {0}, leg = {0}, more = {3};
        boolean[] wall = new boolean[1];
        GearForm.sound(player, SoundEvents.PISTON_EXTEND, 1.4F, 1.1F);
        GearForm.begin(player, move, (j, t) -> {
            if (arm.back) return arm.home(8);
            // sa proie est morte, ou il n'en avait pas encore : la plus proche de son poing
            if (prey[0] == null ? more[0] > 0 : !prey[0].isAlive()) prey[0] = closest(player, arm.at, prey[0] == null ? 7 : 14, arm.hit);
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
                prey[0] = --more[0] > 0 ? closest(player, arm.at, 14, arm.hit) : null;
                turns[0] = 2;
                leg[0] = 0;
                if (prey[0] == null) return arm.home(0.5);
            }
            if (arm.length > BROKEN || t > 60 || prey[0] == null && direct && far < 1.5) return arm.home(0.5);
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

    private SnakeForm() {}
}
