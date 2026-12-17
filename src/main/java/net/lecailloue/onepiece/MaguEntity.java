package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Le Magu Magu no Mi : poings de magma, gueule de chien et pluie de poings. */
public class MaguEntity extends PowerEntity {
    public enum Kind { FIST, HOUND, MEIGO, METEOR }

    public static final int BURST = 12, POOL_TIME = 50, METEORS = 14;

    private int life;
    private LivingEntity target;

    public MaguEntity(EntityType<? extends MaguEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** En train d'exploser (ou flaque au sol) : "value" garde le moment ou cela a commence. */
    public boolean bursting() { return value() > 0; }

    private static MaguEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        MaguEntity magma = new MaguEntity(OnePieceMod.MAGU.get(), owner.level());
        magma.init(owner, kind.ordinal(), pos, direction);
        return magma;
    }

    /** Daifunka : un enorme poing de magma qui explose au contact. */
    public static void daifunka(Player owner) {
        Vec3 look = owner.getLookAngle();
        MaguEntity fist = create(owner, Kind.FIST, owner.getEyePosition().add(look.scale(2)).add(0, -0.4, 0), look);
        owner.level().addFreshEntity(fist);
        fist.play(SoundEvents.LAVA_EXTINGUISH, 2F, 0.5F);
        fist.play(SoundEvents.BLAZE_SHOOT, 2F, 0.4F);
    }

    /** Inugami Guren : une gueule de chien en magma qui poursuit sa proie. */
    public static void inugami(Player owner) {
        Vec3 look = owner.getLookAngle();
        MaguEntity hound = create(owner, Kind.HOUND, owner.getEyePosition().add(look.scale(1.8)).add(0, -0.3, 0), look);
        hound.target = Moves.aimedTarget(owner, 28);
        owner.level().addFreshEntity(hound);
        hound.play(SoundEvents.WOLF_GROWL, 2.5F, 0.5F);
        hound.play(SoundEvents.BLAZE_SHOOT, 2F, 0.5F);
    }

    /** Meigo : un coup de magma a bout portant, le plus violent. */
    public static void meigo(Player owner) {
        MaguEntity punch = create(owner, Kind.MEIGO, owner.position().add(0, 1.2, 0), owner.getLookAngle());
        owner.level().addFreshEntity(punch);
    }

    /** Ryusei Kazan : des poings de magma tombent du ciel. */
    public static void ryusei(Player owner) {
        Vec3 goal = aimPoint(owner, 32);
        Vec3 fall = new Vec3(0.12, -1, 0.08).normalize();
        for (int i = 0; i < METEORS; i++) {
            // en spirale autour du point vise, le premier en plein dessus
            double angle = i * 2.4, spread = 6.5 * Math.sqrt(i / (double) METEORS);
            Vec3 impact = goal.add(Math.cos(angle) * spread, 0, Math.sin(angle) * spread);
            MaguEntity meteor = create(owner, Kind.METEOR, impact.subtract(fall.scale(18)), fall);
            meteor.setAux(i * 3);
            owner.level().addFreshEntity(meteor);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.LAVA_AMBIENT,
                net.minecraft.sounds.SoundSource.PLAYERS, 3F, 0.4F);
    }

    @Override
    protected void act() {
        life++;
        if (bursting()) {
            if (kind() == Kind.METEOR) pool();
            else if (tickCount - value() >= BURST) discard();
            return;
        }
        switch (kind()) {
            case FIST -> fist();
            case HOUND -> hound();
            case MEIGO -> punch();
            case METEOR -> meteor();
        }
    }

    private void explode(Vec3 at, double radius, float amount, double knockback) {
        setPos(at.x, at.y, at.z);
        blast(at, radius, amount, knockback, 5);
        spray(ParticleTypes.EXPLOSION, at, (int) radius, radius * 0.4, 0);
        spray(ParticleTypes.LAVA, at, (int) (radius * 12), radius * 0.35, 0);
        spray(ParticleTypes.LARGE_SMOKE, at, (int) (radius * 8), radius * 0.35, 0.05);
        play(SoundEvents.GENERIC_EXPLODE.value(), 1.5F, 0.7F);
        play(SoundEvents.LAVA_EXTINGUISH, 1F, 0.6F);
        setValue(tickCount);
    }

    private boolean touches(Vec3 at, double range) {
        return !level().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(range),
                enemy -> Moves.canHit(owner, enemy)).isEmpty();
    }

    private void fist() {
        Vec3 next = position().add(direction.scale(0.85));
        setPos(next.x, next.y, next.z);
        if (life % 3 == 0) {
            spray(ParticleTypes.LAVA, next, 1, 0.6, 0);
            spray(ParticleTypes.SMOKE, next.subtract(direction.scale(2.5)), 3, 0.4, 0.01);
        }
        if (touches(next, 1.6) || inWall() || life >= 28) explode(next, 4.5, 24, 1.4);
    }

    private void hound() {
        if (target != null && target.isAlive()) {
            Vec3 to = target.getBoundingBox().getCenter().subtract(position()).normalize();
            direction = direction.scale(0.75).add(to.scale(0.25)).normalize();
            face(direction);
        }
        Vec3 next = position().add(direction.scale(0.9));
        setPos(next.x, next.y, next.z);
        if (life % 3 == 0) spray(ParticleTypes.FLAME, next.subtract(direction.scale(3)), 2, 0.4, 0.02);
        if (touches(next, 1.0) || inWall() || life >= 50) {
            play(SoundEvents.WOLF_GROWL, 2F, 0.8F);
            explode(next, 2.8, 20, 1.0);
        }
    }

    private void punch() {
        Vec3 look = owner.getLookAngle();
        Vec3 at = owner.getEyePosition().add(look.scale(2)).add(0, -0.35, 0);
        setPos(at.x, at.y, at.z);
        face(look);
        if (life == 4) {
            direction = look.normalize();
            blast(at, 2.4, 28, 1.6, 6);
            spray(ParticleTypes.LAVA, at, 30, 0.5, 0);
            spray(ParticleTypes.LARGE_SMOKE, at, 15, 0.5, 0.08);
            play(SoundEvents.GENERIC_EXPLODE.value(), 1F, 1.3F);
            play(SoundEvents.LAVA_EXTINGUISH, 1.5F, 0.8F);
        }
        if (life > 10) discard();
    }

    private void meteor() {
        if (life <= aux()) return;
        Vec3 next = position().add(direction.scale(1.2));
        setPos(next.x, next.y, next.z);
        if (life % 3 == 0) spray(ParticleTypes.SMOKE, next.subtract(direction.scale(2)), 2, 0.3, 0.01);
        if (inWall() || touches(next, 0.8) || life - aux() > 30) {
            // la flaque reste au niveau du sol
            Vec3 ground = inWall() ? new Vec3(next.x, blockPosition().getY() + 1.02, next.z) : next;
            explode(ground, 3, 12, 0.6);
        }
    }

    /** La lave reste un moment et brule ce qui marche dessus. */
    private void pool() {
        int since = (int) (tickCount - value());
        if (since % 10 == 5) blast(position(), 1.6, 2, 0, 3);
        if (since % 7 == 0) spray(ParticleTypes.LAVA, position(), 1, 0.6, 0);
        if (since >= POOL_TIME) discard();
    }
}
