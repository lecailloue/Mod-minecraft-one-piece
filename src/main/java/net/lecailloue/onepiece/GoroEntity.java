package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.List;

/** Le Goro Goro no Mi : eclairs, bete de foudre, colonne du ciel et orage. */
public class GoroEntity extends PowerEntity {
    public enum Kind { BOLT, THOR, RAIJU, STORM }

    public static final int BOLT_TIME = 8, THOR_WARNING = 12, THOR_TIME = 30, STORM_TIME = 60;
    public static final double THOR_RADIUS = 4, STORM_RADIUS = 13;

    private int life;
    private LivingEntity target;

    public GoroEntity(EntityType<? extends GoroEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static GoroEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        GoroEntity goro = new GoroEntity(OnePieceMod.GORO.get(), owner.level());
        goro.init(owner, kind.ordinal(), pos, direction);
        return goro;
    }

    /** Un eclair dessine d'un point a un autre ("value" : sa longueur). */
    private static void bolt(Player owner, Vec3 from, Vec3 to) {
        Vec3 way = to.subtract(from);
        if (way.lengthSqr() < 0.01) return;
        GoroEntity bolt = create(owner, Kind.BOLT, from, way);
        bolt.setValue((float) way.length());
        owner.level().addFreshEntity(bolt);
    }

    private void shock(LivingEntity victim, float amount, int stun) {
        strike(victim, amount, 0.4);
        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, stun, 4, false, false), owner);
        spray(ParticleTypes.ELECTRIC_SPARK, victim.position().add(0, victim.getBbHeight() / 2, 0), 20, 0.4, 0.4);
    }

    /** Sango : une decharge qui saute d'un ennemi a l'autre. */
    public static void sango(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        Vec3 from = owner.getEyePosition().add(look.scale(0.6)).add(side.scale(0.35)).add(0, -0.35, 0);
        LivingEntity first = Moves.aimedTarget(owner, 26);
        Vec3 to = first != null ? first.getBoundingBox().getCenter() : rayEnd(owner, owner.getEyePosition(), look, 26);
        GoroEntity source = create(owner, Kind.BOLT, from, to.subtract(from));
        source.setValue((float) to.distanceTo(from));
        owner.level().addFreshEntity(source);
        source.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.2F, 1.8F);
        List<LivingEntity> struck = source.crossed(from, to, 0.6);
        if (first != null && !struck.contains(first)) struck.add(first);
        for (LivingEntity victim : struck) {
            source.shock(victim, 12, 30);
            source.hit.add(victim.getId());
        }
        // puis l'eclair rebondit sur les voisins
        Vec3 at = to;
        for (int jump = 0; jump < 3 && !struck.isEmpty(); jump++) {
            Vec3 centre = at;
            LivingEntity next = owner.level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate(7),
                            victim -> Moves.canHit(owner, victim) && !source.hit.contains(victim.getId())).stream()
                    .min(Comparator.comparingDouble(victim -> victim.getBoundingBox().getCenter().distanceToSqr(centre))).orElse(null);
            if (next == null) break;
            Vec3 point = next.getBoundingBox().getCenter();
            bolt(owner, at, point);
            source.shock(next, 8, 30);
            source.hit.add(next.getId());
            at = point;
        }
    }

    /** Il devient eclair et reapparait plus loin, en foudroyant ce qu'il traverse. */
    public static void raiden(Player owner) {
        Vec3 from = owner.position();
        Vec3 to = reach(owner, owner.getLookAngle(), 18);
        Vec3 up = new Vec3(0, 1, 0);
        GoroEntity trail = create(owner, Kind.BOLT, from.add(up), to.subtract(from));
        trail.setValue((float) to.distanceTo(from));
        // "aux" : un gros eclair
        trail.setAux(1);
        owner.level().addFreshEntity(trail);
        for (LivingEntity victim : trail.crossed(from.add(up), to.add(up), 1.2)) trail.shock(victim, 12, 40);
        owner.teleportTo(to.x, to.y, to.z);
        owner.fallDistance = 0;
        trail.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.5F, 1.4F);
    }

    /** Raiju : un loup de foudre qui fond sur sa proie. */
    public static void raiju(Player owner) {
        Vec3 look = owner.getLookAngle();
        GoroEntity beast = create(owner, Kind.RAIJU, owner.getEyePosition().add(look.scale(2)).add(0, -0.5, 0), look);
        beast.target = Moves.aimedTarget(owner, 28);
        owner.level().addFreshEntity(beast);
        beast.play(SoundEvents.WOLF_GROWL, 2F, 1.3F);
        beast.play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.2F, 1.6F);
    }

    /** El Thor : la colonne de foudre qui tombe du ciel. */
    public static void elThor(Player owner) {
        GoroEntity thor = create(owner, Kind.THOR, aimPoint(owner, 40), owner.getLookAngle());
        owner.level().addFreshEntity(thor);
        thor.play(SoundEvents.TRIDENT_THUNDER.value(), 2F, 1.6F);
    }

    /** Mamaragan : la foudre frappe partout autour de lui. */
    public static void mamaragan(Player owner) {
        GoroEntity storm = create(owner, Kind.STORM, owner.position(), owner.getLookAngle());
        owner.level().addFreshEntity(storm);
        storm.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 3F, 0.8F);
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case BOLT -> {
                if (life > BOLT_TIME) discard();
            }
            case RAIJU -> hunt();
            case THOR -> thor();
            case STORM -> storm();
        }
    }

    private void hunt() {
        if (target != null && target.isAlive()) {
            Vec3 to = target.getBoundingBox().getCenter().subtract(position()).normalize();
            direction = direction.scale(0.7).add(to.scale(0.3)).normalize();
            face(direction);
        }
        Vec3 next = position().add(direction.scale(1.1));
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.ELECTRIC_SPARK, next, 4, 0.7, 0.2);
        boolean touched = !level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next).inflate(1.1),
                victim -> Moves.canHit(owner, victim)).isEmpty();
        if (touched || inWall() || life > 40) {
            for (LivingEntity victim : level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next).inflate(3))) {
                if (Moves.canHit(owner, victim)) shock(victim, 18, 60);
            }
            spray(ParticleTypes.ELECTRIC_SPARK, next, 80, 1.2, 0.8);
            spray(ParticleTypes.FLASH, next, 1, 0, 0);
            play(SoundEvents.LIGHTNING_BOLT_IMPACT, 1.5F, 1.1F);
            discard();
        }
    }

    private void thor() {
        if (life == THOR_WARNING) {
            AABB column = new AABB(getX() - THOR_RADIUS, getY() - 2, getZ() - THOR_RADIUS,
                    getX() + THOR_RADIUS, getY() + 20, getZ() + THOR_RADIUS);
            for (LivingEntity victim : level().getEntitiesOfClass(LivingEntity.class, column)) {
                if (!Moves.canHit(owner, victim) || victim.position().subtract(position()).horizontalDistance() > THOR_RADIUS + 0.5) continue;
                shock(victim, 30, 60);
                victim.igniteForSeconds(4);
            }
            spray(ParticleTypes.FLASH, position().add(0, 1, 0), 3, 1, 0);
            spray(ParticleTypes.ELECTRIC_SPARK, position().add(0, 0.3, 0), 150, THOR_RADIUS * 0.5, 0.8);
            spray(ParticleTypes.CAMPFIRE_COSY_SMOKE, position().add(0, 0.3, 0), 20, THOR_RADIUS * 0.4, 0.03);
            play(SoundEvents.LIGHTNING_BOLT_THUNDER, 4F, 1F);
            play(SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.6F);
        }
        if (life >= THOR_TIME) discard();
    }

    private void storm() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (life % 4 == 1 && life < STORM_TIME - 6) {
            // d'abord sur les ennemis, sinon au hasard
            List<LivingEntity> around = level().getEntitiesOfClass(LivingEntity.class,
                    getBoundingBox().inflate(STORM_RADIUS, 4, STORM_RADIUS),
                    victim -> Moves.canHit(owner, victim) && victim.position().subtract(position()).horizontalDistance() <= STORM_RADIUS);
            for (int i = 0; i < 2; i++) {
                Vec3 ground;
                if (i == 0 && !around.isEmpty()) {
                    ground = around.get((life / 4) % around.size()).position();
                } else {
                    double angle = random.nextDouble() * Math.PI * 2, far = 3 + random.nextDouble() * (STORM_RADIUS - 3);
                    ground = position().add(Math.cos(angle) * far, 0, Math.sin(angle) * far);
                }
                Vec3 sky = ground.add(random.nextDouble() * 4 - 2, 16, random.nextDouble() * 4 - 2);
                bolt(owner, sky, ground);
                for (LivingEntity victim : level().getEntitiesOfClass(LivingEntity.class, new AABB(ground, ground).inflate(1.8))) {
                    if (Moves.canHit(owner, victim)) shock(victim, 9, 30);
                }
                spray(ParticleTypes.ELECTRIC_SPARK, ground, 20, 0.5, 0.5);
            }
            level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.2F);
        }
        if (life >= STORM_TIME) discard();
    }
}
