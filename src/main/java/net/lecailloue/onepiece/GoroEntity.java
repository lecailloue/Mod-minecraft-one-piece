package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.List;

/** Le Goro Goro no Mi d'Ener : foudre, boules, nuages, dragon et sphere geante. */
public class GoroEntity extends PowerEntity {
    public enum Kind { BOLT, VOLLEY, BALL, NOVA, CLOUD, DRAGON, RAIGO, STORM }

    public static final int BOLT_TIME = 8;
    /** "aux" d'un eclair : gros, et touche le sol. */
    public static final int BIG = 1, GROUND = 2;
    public static final int BALLS = 14, BALL_LIFE = 30;
    public static final int NOVA_TIME = 16;
    public static final double NOVA_RADIUS = 5;
    /** Le petit nuage frappe 4 fois, toutes les 5 secondes. */
    public static final int CLOUD_FIRST = 10, CLOUD_EVERY = 100, CLOUD_STRIKES = 4;
    public static final int CLOUD_END = CLOUD_FIRST + CLOUD_EVERY * (CLOUD_STRIKES - 1) + 20;
    public static final float CLOUD_ABOVE = 2.2F;
    public static final int BITE_AT = 6, BITE_TIME = 18;
    public static final int RAIGO_FALL = 40, RAIGO_END = 62;
    public static final float RAIGO_DROP = 28, RAIGO_RADIUS = 5;
    public static final int STORM_GATHER = 14, STORM_TIME = 100;
    public static final float STORM_HALF = 5, STORM_HEIGHT = 12;

    private int life, shots;
    private double liftY;
    private LivingEntity target;

    public GoroEntity(EntityType<? extends GoroEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static GoroEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        GoroEntity goro = new GoroEntity(OnePieceMod.GORO.get(), owner.level());
        goro.init(owner, kind.ordinal(), pos, direction);
        return goro;
    }

    private static GoroEntity spawn(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        GoroEntity goro = create(owner, kind, pos, direction);
        owner.level().addFreshEntity(goro);
        return goro;
    }

    /** Un eclair dessine d'un point a un autre ("value" : sa longueur, "aux" : voir BIG et GROUND). */
    static void bolt(Player owner, Vec3 from, Vec3 to, boolean big) { bolt(owner, from, to, big ? BIG : 0); }

    private static void bolt(Player owner, Vec3 from, Vec3 to, int look) {
        // dessine depuis son bout le plus bas : le jeu n'affiche pas une entite placee dans un ciel jamais regarde
        if (from.y > to.y) {
            Vec3 high = from;
            from = to;
            to = high;
        }
        Vec3 way = to.subtract(from);
        if (way.lengthSqr() < 0.01) return;
        GoroEntity bolt = create(owner, Kind.BOLT, from, way);
        bolt.setValue((float) way.length());
        bolt.setAux(look);
        owner.level().addFreshEntity(bolt);
    }

    private void shock(LivingEntity victim, float amount, int stun) {
        strike(victim, amount, 0.4);
        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, stun, 4, false, false), owner);
        spray(ParticleTypes.ELECTRIC_SPARK, victim.position().add(0, victim.getBbHeight() / 2, 0), 20, 0.4, 0.4);
    }

    private List<LivingEntity> enemies(Vec3 centre, double radius) {
        return level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate(radius),
                victim -> Moves.canHit(owner, victim) && victim.getBoundingBox().getCenter().distanceTo(centre) <= radius + victim.getBbWidth());
    }

    // ------------------------------------------------------------------ les techniques

    /** Un eclair tombe du ciel sur l'etre le plus proche. */
    public static boolean kari(Player owner) {
        LivingEntity victim = owner.level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(32),
                        target -> Moves.canHit(owner, target) && target.distanceToSqr(owner) <= 32 * 32).stream()
                .min(Comparator.comparingDouble(target -> target.distanceToSqr(owner))).orElse(null);
        if (victim == null) {
            owner.displayClientMessage(Component.translatable("onepiecemod.no_target"), true);
            return false;
        }
        Vec3 ground = victim.position();
        bolt(owner, ground.add(1.5, 24, -1), ground.add(0, 0.05, 0), BIG | GROUND);
        GoroEntity source = create(owner, Kind.BOLT, ground, new Vec3(0, -1, 0));
        source.shock(victim, 16, 40);
        source.spray(ParticleTypes.FLASH, ground.add(0, 1, 0), 2, 0.2, 0);
        source.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 3F, 1.2F);
        source.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.5F, 1.4F);
        return true;
    }

    /** Une rafale de petites boules de foudre. */
    public static void raikyu(Player owner) {
        GoroEntity volley = spawn(owner, Kind.VOLLEY, owner.position(), owner.getLookAngle());
        volley.play(SoundEvents.TRIDENT_RIPTIDE_1.value(), 1F, 1.8F);
    }

    /** La foudre jaillit de son corps dans un rayon de 5 blocs. */
    public static void hoden(Player owner) {
        GoroEntity nova = spawn(owner, Kind.NOVA, owner.position(), owner.getLookAngle());
        nova.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 2F, 0.9F);
        nova.play(SoundEvents.TRIDENT_THUNDER.value(), 1.5F, 1.6F);
    }

    /** Un petit nuage qui suit sa victime et la frappe 4 fois. */
    public static void raiun(Player owner, LivingEntity victim) {
        GoroEntity cloud = spawn(owner, Kind.CLOUD, above(victim), owner.getLookAngle());
        cloud.target = victim;
        cloud.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 0.6F, 1.8F);
    }

    private static Vec3 above(LivingEntity victim) { return victim.position().add(0, victim.getBbHeight() + CLOUD_ABOVE, 0); }

    /** Une tete de dragon de foudre qui fond sur sa proie et la mord. */
    public static void rairyu(Player owner, LivingEntity victim) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        // chaque niveau de force envoie un dragon de plus
        int count = 1 + Skills.level(owner, Move.RAIRYU, Skills.FORCE);
        for (int i = 0; i < count; i++) {
            Vec3 from = owner.getEyePosition().add(look.scale(2.5)).add(0, 0.6 + (i % 2) * 0.5, 0).add(side.scale((i - (count - 1) / 2.0) * 1.6));
            GoroEntity dragon = spawn(owner, Kind.DRAGON, from, look);
            dragon.target = victim;
            if (i == 0) {
                dragon.play(SoundEvents.ENDER_DRAGON_GROWL, 2F, 1.5F);
                dragon.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.2F, 1.2F);
            }
        }
    }

    /** La ou il vise, ramene au sol : viser le ciel ne fait pas tomber la foudre en l'air. */
    private static Vec3 groundAim(Player owner) {
        Vec3 at = aimPoint(owner, 48);
        return owner.level().clip(new ClipContext(at.add(0, 0.5, 0), at.add(0, -64, 0), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.ANY, owner)).getLocation();
    }

    /** Raigo : une sphere d'energie de 10 blocs qui tombe du ciel. Il s'eleve de 3 blocs pour la lancer. */
    public static void raigo(Player owner) {
        GoroEntity ball = spawn(owner, Kind.RAIGO, groundAim(owner), owner.getLookAngle());
        ball.liftY = owner.getY() + 3;
        ball.play(SoundEvents.BEACON_ACTIVATE, 3F, 0.6F);
        ball.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 2F, 0.6F);
    }

    /** Mamaragan : un nuage de 10 blocs sur 10 qui deverse sa foudre pendant 5 secondes. */
    public static void mamaragan(Player owner) {
        GoroEntity storm = spawn(owner, Kind.STORM, groundAim(owner), owner.getLookAngle());
        storm.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 4F, 0.7F);
    }

    // ------------------------------------------------------------------ comportement

    @Override
    protected int lifetime() { return CLOUD_END + 40; }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case BOLT -> {
                if (life > BOLT_TIME) discard();
            }
            case VOLLEY -> volley();
            case BALL -> ball();
            case NOVA -> nova();
            case CLOUD -> cloud();
            case DRAGON -> dragon();
            case RAIGO -> raigo();
            case STORM -> storm();
        }
    }

    private void volley() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        // la rafale est finie : les tambours s'en vont
        if (aux() > 0) {
            if (tickCount - aux() >= 6) discard();
            return;
        }
        if (life % 2 == 1) {
            Vec3 look = owner.getLookAngle();
            Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
            Vec3 from = owner.getEyePosition().add(look.scale(0.8)).add(side.scale(shots % 2 == 0 ? 0.6 : -0.6))
                    .add(0, -0.3 + random.nextDouble() * 0.4, 0);
            LivingEntity aimed = Moves.aimedTarget(owner, 32);
            Vec3 way = aimed != null ? aimed.getBoundingBox().getCenter().subtract(from).normalize() : look;
            way = way.add((random.nextDouble() - 0.5) * 0.12, (random.nextDouble() - 0.5) * 0.08, (random.nextDouble() - 0.5) * 0.12);
            GoroEntity ball = spawn(owner, Kind.BALL, from, way);
            ball.target = aimed;
            level().playSound(null, ball.blockPosition(), SoundEvents.TRIDENT_HIT, SoundSource.PLAYERS, 0.5F, 2F);
            shots++;
        }
        if (shots >= BALLS + Math.round(Skills.step(Skills.Boost.BALLS) * Skills.level(owner, Move.RAIKYU, Skills.FORCE))) setAux(tickCount);
    }

    private void ball() {
        if (target != null && target.isAlive()) {
            Vec3 to = target.getBoundingBox().getCenter().subtract(position()).normalize();
            direction = direction.scale(0.8).add(to.scale(0.2)).normalize();
            face(direction);
        }
        Vec3 from = position(), next = from.add(direction.scale(1.1));
        boolean touched = !crossed(from, next, 0.5).isEmpty();
        setPos(next.x, next.y, next.z);
        if (touched || inWall() || life > BALL_LIFE) {
            for (LivingEntity victim : enemies(next, 1.4)) shock(victim, 4, 15);
            spray(ParticleTypes.ELECTRIC_SPARK, next, 24, 0.3, 0.6);
            level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 0.35F, 2F);
            discard();
        }
    }

    private void nova() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (life == 2) {
            for (LivingEntity victim : enemies(position().add(0, 1, 0), NOVA_RADIUS)) {
                shock(victim, 16, 60);
                Vec3 away = victim.position().subtract(position());
                victim.knockback(1.1, -away.x, -away.z);
            }
            spray(ParticleTypes.ELECTRIC_SPARK, position().add(0, 1, 0), 160, NOVA_RADIUS * 0.45, 0.9);
            spray(ParticleTypes.FLASH, position().add(0, 1, 0), 1, 0, 0);
        }
        if (life >= NOVA_TIME) discard();
    }

    private void cloud() {
        if (target == null || !target.isAlive() || target.isRemoved()) {
            discard();
            return;
        }
        Vec3 at = above(target);
        setPos(at.x, at.y, at.z);
        if (life >= CLOUD_FIRST && (life - CLOUD_FIRST) % CLOUD_EVERY == 0 && (life - CLOUD_FIRST) / CLOUD_EVERY < CLOUD_STRIKES) {
            bolt(owner, at, target.position().add(0, 0.05, 0), GROUND);
            shock(target, 8, 30);
            level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.PLAYERS, 1F, 1.8F);
        }
        if (life >= CLOUD_END) discard();
    }

    private void dragon() {
        if (aux() == 0) {
            if (target != null && target.isAlive()) {
                Vec3 centre = target.getBoundingBox().getCenter();
                Vec3 to = centre.subtract(position());
                direction = direction.scale(0.6).add(to.normalize().scale(0.4)).normalize();
                face(direction);
                if (to.length() < 2.6) {
                    // il ouvre la gueule : la morsure commence
                    setAux(1);
                    setValue(tickCount);
                    life = 0;
                    face(to);
                    play(SoundEvents.ENDER_DRAGON_GROWL, 2F, 1.8F);
                    return;
                }
            }
            Vec3 next = position().add(direction.scale(0.9));
            setPos(next.x, next.y, next.z);
            spray(ParticleTypes.ELECTRIC_SPARK, next, 4, 0.8, 0.2);
            if (life > 60 || target == null || !target.isAlive()) discard();
            return;
        }
        if (life == BITE_AT) {
            Vec3 mouth = target != null ? target.getBoundingBox().getCenter() : position();
            for (LivingEntity victim : enemies(mouth, 2.2)) shock(victim, 28, 60);
            spray(ParticleTypes.FLASH, mouth, 2, 0.3, 0);
            spray(ParticleTypes.ELECTRIC_SPARK, mouth, 90, 0.9, 0.9);
            play(SoundEvents.PLAYER_ATTACK_CRIT, 3F, 0.5F);
            play(SoundEvents.LIGHTNING_BOLT_IMPACT, 2F, 1F);
        }
        if (life >= BITE_TIME) discard();
    }

    private void raigo() {
        // il s'eleve et reste en l'air le temps que la sphere tombe
        if (life <= RAIGO_FALL) {
            double rise = Math.max(-0.2, Math.min(0.3, liftY - owner.getY()));
            owner.setDeltaMovement(0, rise, 0);
            owner.hurtMarked = true;
            spray(ParticleTypes.ELECTRIC_SPARK, owner.position().add(0, 1, 0), 3, 0.4, 0.2);
        }
        owner.fallDistance = 0;
        if (life == RAIGO_FALL) {
            double reach = RAIGO_RADIUS + 2;
            for (LivingEntity victim : level().getEntitiesOfClass(LivingEntity.class,
                    new AABB(position(), position()).inflate(reach, 6, reach))) {
                if (!Moves.canHit(owner, victim) || victim.position().subtract(position()).horizontalDistance() > reach) continue;
                shock(victim, 36, 80);
                Vec3 away = victim.position().subtract(position());
                victim.knockback(1.4, -away.x, -away.z);
            }
            spray(ParticleTypes.FLASH, position().add(0, 2, 0), 4, 2, 0);
            spray(ParticleTypes.ELECTRIC_SPARK, position().add(0, 2, 0), 250, 3, 1.2);
            spray(ParticleTypes.EXPLOSION, position().add(0, 1, 0), 12, 3, 0);
            play(SoundEvents.LIGHTNING_BOLT_THUNDER, 5F, 0.7F);
            play(SoundEvents.GENERIC_EXPLODE.value(), 4F, 0.5F);
        }
        if (life >= RAIGO_END) discard();
    }

    private void storm() {
        if (life > STORM_GATHER) {
            int t = life - STORM_GATHER;
            double half = STORM_HALF;
            List<LivingEntity> under = level().getEntitiesOfClass(LivingEntity.class,
                    new AABB(getX() - half - 0.5, getY() - 3, getZ() - half - 0.5, getX() + half + 0.5, getY() + STORM_HEIGHT,
                            getZ() + half + 0.5), victim -> Moves.canHit(owner, victim));
            if (t % 2 == 0) {
                for (int i = 0; i < 3; i++) {
                    Vec3 ground = i == 0 && !under.isEmpty() ? under.get((t / 2) % under.size()).position()
                            : position().add((random.nextDouble() * 2 - 1) * half, 0, (random.nextDouble() * 2 - 1) * half);
                    Vec3 sky = new Vec3(ground.x + random.nextDouble() * 3 - 1.5, getY() + STORM_HEIGHT, ground.z + random.nextDouble() * 3 - 1.5);
                    bolt(owner, sky, ground.add(0, 0.05, 0), (i == 0 && t % 10 == 0 ? BIG : 0) | GROUND);
                    spray(ParticleTypes.ELECTRIC_SPARK, ground, 12, 0.4, 0.5);
                }
                level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 0.9F, 1.3F);
            }
            if (t % 10 == 1) {
                for (LivingEntity victim : under) shock(victim, 5, 20);
                level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.PLAYERS, 1.5F, 1F);
            }
        }
        if (life >= STORM_GATHER + STORM_TIME) discard();
    }
}
