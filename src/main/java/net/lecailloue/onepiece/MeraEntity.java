package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Le Mera Mera no Mi : balles de feu, poing de feu, lucioles, pilier et soleil. */
public class MeraEntity extends PowerEntity {
    public enum Kind { BULLET, FIST, FIREFLIES, PILLAR, SUN }

    public static final int FIREFLY_FUSE = 32, PILLAR_TIME = 45, SUN_CHARGE = 30, BURST = 12;

    private int life;
    private Vec3 goal = Vec3.ZERO;

    public MeraEntity(EntityType<? extends MeraEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** En train d'exploser : "value" garde le moment ou cela a commence. */
    public boolean bursting() { return value() > 0; }

    private static MeraEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        MeraEntity fire = new MeraEntity(OnePieceMod.MERA.get(), owner.level());
        fire.init(owner, kind.ordinal(), pos, direction);
        return fire;
    }

    private static Vec3 hand(Player owner) {
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        return owner.getEyePosition().add(owner.getLookAngle().scale(0.8)).add(side.scale(0.3)).add(0, -0.3, 0);
    }

    /** Higan : une rafale de balles de feu tirees du bout des doigts. */
    public static void higan(Player owner) {
        for (int i = 0; i < 8; i++) {
            MeraEntity bullet = create(owner, Kind.BULLET, hand(owner), owner.getLookAngle());
            // "aux" : le retard avant le depart
            bullet.setAux(i * 2);
            owner.level().addFreshEntity(bullet);
        }
    }

    /** Hiken : le poing de feu, qui traverse tout sur son passage. */
    public static void hiken(Player owner) {
        Vec3 look = owner.getLookAngle();
        MeraEntity fist = create(owner, Kind.FIST, owner.getEyePosition().add(look.scale(1.5)).add(0, -0.3, 0), look);
        owner.level().addFreshEntity(fist);
        fist.play(SoundEvents.BLAZE_SHOOT, 2F, 0.6F);
        fist.play(SoundEvents.FIRECHARGE_USE, 2F, 0.6F);
    }

    /** Hotarubi : des lucioles de feu entourent la cible puis eclatent ensemble. */
    public static void hotarubi(Player owner) {
        MeraEntity flies = create(owner, Kind.FIREFLIES, aimPoint(owner, 24).add(0, 1, 0), owner.getLookAngle());
        owner.level().addFreshEntity(flies);
        flies.play(SoundEvents.AMETHYST_BLOCK_CHIME, 2F, 1.4F);
    }

    /** Enkai Hibashira : une colonne de feu monte autour de lui. */
    public static void hibashira(Player owner) {
        MeraEntity pillar = create(owner, Kind.PILLAR, owner.position(), owner.getLookAngle());
        owner.level().addFreshEntity(pillar);
        pillar.play(SoundEvents.BLAZE_SHOOT, 3F, 0.5F);
    }

    /** Dai Enkai Entei : un soleil grossit au-dessus de sa tete, puis il le lance. */
    public static void entei(Player owner) {
        MeraEntity sun = create(owner, Kind.SUN, owner.position().add(0, 5, 0), owner.getLookAngle());
        owner.level().addFreshEntity(sun);
        sun.play(SoundEvents.FIRECHARGE_USE, 3F, 0.4F);
    }

    @Override
    protected void act() {
        life++;
        if (bursting()) {
            if (tickCount - value() >= BURST) discard();
            return;
        }
        switch (kind()) {
            case BULLET -> bullet();
            case FIST -> fist();
            case FIREFLIES -> {
                if (life % 6 == 0) play(SoundEvents.FIRE_AMBIENT, 1.5F, 1.8F);
                if (life >= FIREFLY_FUSE) explode(position(), 4.5, 14, 0.9, 4);
            }
            case PILLAR -> pillar();
            case SUN -> sun();
        }
    }

    private void explode(Vec3 at, double radius, float amount, double knockback, float fire) {
        setPos(at.x, at.y, at.z);
        blast(at, radius, amount, knockback, fire);
        spray(ParticleTypes.EXPLOSION, at, (int) radius, radius * 0.4, 0);
        spray(ParticleTypes.FLAME, at, (int) (radius * 20), radius * 0.35, 0.12);
        spray(ParticleTypes.LARGE_SMOKE, at, (int) (radius * 6), radius * 0.35, 0.04);
        play(SoundEvents.GENERIC_EXPLODE.value(), 1.5F, 1F);
        setValue(tickCount);
    }

    private void bullet() {
        if (life <= aux()) {
            Vec3 from = hand(owner);
            setPos(from.x, from.y, from.z);
            Vec3 spread = new Vec3(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).scale(0.015);
            direction = owner.getLookAngle().add(spread).normalize();
            face(direction);
            if (life == aux()) play(SoundEvents.FIRECHARGE_USE, 0.6F, 1.8F);
            return;
        }
        Vec3 next = position().add(direction.scale(1.5));
        setPos(next.x, next.y, next.z);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.6))) {
            if (!Moves.canHit(owner, target)) continue;
            strike(target, 4, 0.2);
            target.igniteForSeconds(3);
            discard();
            return;
        }
        if (inWall() || life - aux() > 22) {
            spray(ParticleTypes.FLAME, position(), 6, 0.1, 0.05);
            discard();
        }
    }

    private void fist() {
        Vec3 next = position().add(direction.scale(1.0));
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.FLAME, next, 2, 0.5, 0.03);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next).inflate(1.7))) {
            if (!Moves.canHit(owner, target) || !hit.add(target.getId())) continue;
            strike(target, 16, 1.2);
            target.igniteForSeconds(5);
        }
        if (inWall() || life >= 26) explode(next, 3, 6, 0.8, 4);
    }

    private void pillar() {
        if (life % 10 == 1) {
            AABB column = new AABB(getX() - 4, getY() - 1, getZ() - 4, getX() + 4, getY() + 9, getZ() + 4);
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, column)) {
                if (!Moves.canHit(owner, target) || target.position().subtract(position()).horizontalDistance() > 4.2) continue;
                strike(target, 6, 0);
                target.igniteForSeconds(4);
                target.setDeltaMovement(target.getDeltaMovement().add(0, 0.35, 0));
                target.hurtMarked = true;
            }
            play(SoundEvents.BLAZE_SHOOT, 1.2F, 0.5F);
        }
        spray(ParticleTypes.LAVA, position().add(0, 0.2, 0), 2, 1.5, 0);
        if (life >= PILLAR_TIME) discard();
    }

    private void sun() {
        if (life <= SUN_CHARGE) {
            setPos(owner.getX(), owner.getY() + 3.6 + 2.4 * life / SUN_CHARGE, owner.getZ());
            if (life % 5 == 0) play(SoundEvents.FIRECHARGE_USE, 1.5F, 0.4F + life * 0.02F);
            if (life == SUN_CHARGE) {
                goal = aimPoint(owner, 40);
                direction = goal.subtract(position()).normalize();
                face(direction);
                setAux(1);
                play(SoundEvents.BLAZE_SHOOT, 3F, 0.4F);
            }
            return;
        }
        Vec3 next = position().add(direction.scale(0.9));
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.FLAME, next, 20, 1.2, 0.05);
        boolean near = !level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next).inflate(1.5),
                target -> Moves.canHit(owner, target)).isEmpty();
        if (near || inWall() || next.distanceTo(goal) < 1 || life > SUN_CHARGE + 60) explode(next, 7, 28, 1.6, 6);
    }
}
