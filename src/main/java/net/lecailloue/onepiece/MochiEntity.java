package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.HashSet;
import java.util.Set;

/** Une forme de mochi : poing, trident, jambe geante, vague, donut, toupie, ou le corps qui se fait mou. */
public class MochiEntity extends Entity {
    public enum Kind { TSUKI, FIST, STOMP, WAVE, DONUT, ZANGIRI, BODY }

    /** En ticks : la chute d'une jambe, le moment ou un donut tire, la charge en toupie, et le corps en mochi. */
    public static final int FALL = 6, SHOT = 12, SPIN = 16, BODY_TIME = 80;
    public static final double WAVE_SPEED = 0.7, WAVE_RANGE = 14;

    private static final EntityDataAccessor<Integer> OWNER = SynchedEntityData.defineId(MochiEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(MochiEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DELAY = SynchedEntityData.defineId(MochiEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> SCALE = SynchedEntityData.defineId(MochiEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> HAKI = SynchedEntityData.defineId(MochiEntity.class, EntityDataSerializers.BOOLEAN);

    private Player owner;
    private Vec3 origin = Vec3.ZERO;
    private Vec3 direction = new Vec3(0, 0, 1);
    private double speed, range, ground;
    private float damage;
    private int age, landed;
    private final Set<Integer> hit = new HashSet<>();
    /** Cote client : la ou il est apparu (un poing geant sort de son donut). */
    public Vec3 born;

    public MochiEntity(EntityType<? extends MochiEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.noCulling = true;
        this.setNoGravity(true);
    }

    private static MochiEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction, float damage) {
        MochiEntity mochi = new MochiEntity(OnePieceMod.MOCHI.get(), owner.level());
        mochi.owner = owner;
        mochi.entityData.set(OWNER, owner.getId());
        mochi.entityData.set(KIND, kind.ordinal());
        mochi.setPos(pos.x, pos.y, pos.z);
        mochi.origin = pos;
        mochi.direction = direction.normalize();
        mochi.damage = damage;
        mochi.face(mochi.direction);
        return mochi;
    }

    private MochiEntity flight(double speed, double range) {
        this.speed = speed;
        this.range = range;
        return this;
    }

    private MochiEntity look(float scale, boolean haki, int delay) {
        entityData.set(SCALE, scale);
        entityData.set(HAKI, haki);
        entityData.set(DELAY, delay);
        return this;
    }

    private void add() { owner.level().addFreshEntity(this); }

    private static Vec3 shoulder(Player owner, double side, double up) {
        return owner.position().add(Vec3.directionFromRotation(0, owner.getYRot() + 90).scale(side)).add(0, up, 0);
    }

    private static Vec3 aimFrom(Player owner, Vec3 start) {
        LivingEntity target = Moves.aimedTarget(owner, 20);
        Vec3 aim = target != null ? target.getBoundingBox().getCenter() : owner.getEyePosition().add(owner.getLookAngle().scale(14));
        return aim.subtract(start).normalize();
    }

    // ---------------------------------------------------------------- lancement

    /** Coup de trident en vrille qui traverse les ennemis. */
    public static void tsuki(Player owner) {
        Vec3 start = shoulder(owner, 0.45, 1.2);
        create(owner, Kind.TSUKI, start, aimFrom(owner, start), 9).flight(1.4, 18).look(1.0F, false, 0).add();
    }

    /** Gros poing noirci et enflamme. */
    public static void yaki(Player owner) {
        Vec3 start = shoulder(owner, 0.45, 1.2);
        create(owner, Kind.FIST, start, aimFrom(owner, start), 10).flight(1.2, 18).look(1.4F, true, 0).add();
    }

    /** Rafale de poings carres. */
    public static void kaku(Player owner) {
        for (int i = 0; i < 6; i++) {
            Vec3 start = shoulder(owner, i % 2 == 0 ? 0.5 : -0.5, 1.0 + (i % 3) * 0.2);
            create(owner, Kind.FIST, start, aimFrom(owner, start), 3).flight(1.3, 12).look(0.7F, false, i * 3).add();
        }
    }

    /** Des tentacules pietinent la zone visee. */
    public static void yanagi(Player owner) {
        LivingEntity target = Moves.aimedTarget(owner, 20);
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 center = target != null ? target.position() : owner.position().add(flat.scale(8));
        for (int i = 0; i < 6; i++) {
            double angle = i * Math.PI * 2 / 5;
            Vec3 foot = i == 0 ? center : center.add(Math.cos(angle) * 2.2, 0, Math.sin(angle) * 2.2);
            MochiEntity tendril = create(owner, Kind.STOMP, foot.add(0, 7, 0), new Vec3(0, -1, 0), 8).look(1.0F, false, i * 2);
            tendril.ground = center.y;
            tendril.add();
        }
    }

    /** Vague de mochi au sol qui englue tout ce qu'elle touche. */
    public static void nagare(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        MochiEntity wave = create(owner, Kind.WAVE, owner.position().add(flat), flat, 4).flight(WAVE_SPEED, WAVE_RANGE).look(1.0F, false, 0);
        wave.ground = owner.getY();
        wave.add();
    }

    /** Trois donuts apparaissent et tirent chacun un poing geant (Chikara Mochi). */
    public static void donuts(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        double[][] places = {{-2.2, 2.4}, {0, 3.6}, {2.2, 2.4}};
        for (int i = 0; i < places.length; i++) {
            Vec3 pos = shoulder(owner, places[i][0], places[i][1]).add(flat.scale(-0.5));
            create(owner, Kind.DONUT, pos, flat, 10).look(1.0F, false, i * 8).add();
        }
    }

    /** Charge en toupie, avant-bras herisse de pointes. */
    public static void zangiri(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        create(owner, Kind.ZANGIRI, owner.position().add(0, 1, 0), flat, 16).look(1.0F, true, 0).add();
    }

    /** Le corps en mochi : il ne blesse personne, il montre que les coups traversent. */
    public static void body(Player owner) {
        create(owner, Kind.BODY, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()), 0).look(1.0F, false, 0).add();
    }

    // ---------------------------------------------------------------- etat

    public int ownerId() { return entityData.get(OWNER); }

    public Kind kind() { return Kind.values()[entityData.get(KIND)]; }

    public float scale() { return entityData.get(SCALE); }

    public boolean haki() { return entityData.get(HAKI); }

    public int delay() { return entityData.get(DELAY); }

    /** Vrai tant que la forme attend son tour (invisible). */
    public boolean waiting() { return tickCount <= entityData.get(DELAY); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(OWNER, -1).define(KIND, 0).define(DELAY, 0).define(SCALE, 1.0F).define(HAKI, false);
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    private void face(Vec3 v) {
        setYRot((float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG));
        setXRot((float) (Mth.atan2(-v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG));
    }

    // ---------------------------------------------------------------- tick

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            if (born == null) born = position();
            return;
        }
        if (owner == null || !owner.isAlive() || owner.isRemoved() || owner.level() != level() || Powers.disabled(owner) || tickCount > 160) {
            discard();
            return;
        }
        if (waiting()) return;
        age++;
        switch (kind()) {
            case TSUKI, FIST -> fly();
            case STOMP -> stomp();
            case WAVE -> wave();
            case DONUT -> donut();
            case ZANGIRI -> spin();
            case BODY -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                if (age >= BODY_TIME) discard();
            }
        }
    }

    private void strike(LivingEntity target, float amount, double knockback) {
        target.invulnerableTime = 0;
        if (target.hurt(level().damageSources().mobProjectile(this, owner), amount) && knockback > 0) {
            Vec3 away = target.position().subtract(owner.position()).normalize();
            target.knockback(knockback, -away.x, -away.z);
        }
        if (haki() && kind() == Kind.FIST) target.igniteForSeconds(5);
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() / 2, target.getZ(), 10, 0.3, 0.3, 0.3, 0.2);
        }
        level().playSound(null, target.blockPosition(), SoundEvents.SLIME_SQUISH, SoundSource.PLAYERS, 1F, 0.8F);
    }

    private void strikeBox(AABB box, float amount, double knockback) {
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, box)) {
            if (Moves.canHit(owner, target) && hit.add(target.getId())) strike(target, amount, knockback);
        }
    }

    private void fly() {
        Vec3 next = position().add(direction.scale(speed));
        if (level().clip(new ClipContext(position(), next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) {
            discard();
            return;
        }
        int before = hit.size();
        strikeBox(getBoundingBox().expandTowards(direction.scale(speed)).inflate(0.2 + 0.2 * scale()), damage, 0.5);
        setPos(next.x, next.y, next.z);
        if (haki() && level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.FLAME, next.x, next.y, next.z, 6, 0.2, 0.2, 0.2, 0.01);
        // le trident traverse, les poings s'arretent sur la premiere cible
        if ((kind() == Kind.FIST && hit.size() > before) || next.distanceTo(origin) >= range) discard();
    }

    private void stomp() {
        if (landed == 0) {
            double y = Math.max(ground, getY() - 1.2);
            setPos(getX(), y, getZ());
            strikeBox(new AABB(getX() - 1.1, y, getZ() - 1.1, getX() + 1.1, y + 2, getZ() + 1.1), damage, 0.3);
            if (y <= ground) {
                landed = age;
                if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.POOF, getX(), y + 0.1, getZ(), 12, 0.7, 0.1, 0.7, 0.02);
            }
        } else if (age - landed > 10) {
            discard();
        }
    }

    private void wave() {
        double x = getX() + direction.x * speed, z = getZ() + direction.z * speed;
        double y = ground;
        if (!free(x, y, z)) y += 1;
        if (!free(x, y, z) || position().distanceTo(origin) > range) {
            discard();
            return;
        }
        for (int i = 0; i < 2 && free(x, y - 0.5, z); i++) y -= 0.5;
        ground = y;
        setPos(x, y, z);
        Vec3 side = new Vec3(-direction.z, 0, direction.x);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(x - 3.5, y - 1, z - 3.5, x + 3.5, y + 2, z + 3.5))) {
            Vec3 to = target.position().subtract(position());
            if (Math.abs(to.dot(side)) > 2.8 || Math.abs(to.dot(direction)) > 1.0) continue;
            if (!Moves.canHit(owner, target) || !hit.add(target.getId())) continue;
            strike(target, damage, 0);
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 6), owner);
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0), owner);
        }
    }

    private boolean free(double x, double y, double z) {
        return level().noCollision(new AABB(x - 0.2, y + 0.05, z - 0.2, x + 0.2, y + 0.45, z + 0.2));
    }

    private void donut() {
        if (age == SHOT) {
            LivingEntity target = level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(16),
                            t -> Moves.canHit(owner, t) && owner.hasLineOfSight(t)).stream()
                    .min(Comparator.comparingDouble(t -> t.distanceToSqr(this))).orElse(null);
            Vec3 aim = target != null ? target.getBoundingBox().getCenter() : position().add(direction.scale(10)).add(0, -2, 0);
            Vec3 way = aim.subtract(position()).normalize();
            face(way);
            create(owner, Kind.FIST, position(), way, damage).flight(1.3, 20).look(2.0F, true, 0).add();
            level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1F, 0.6F);
        }
        if (age > 30) discard();
    }

    private void spin() {
        setPos(owner.getX(), owner.getY() + 1, owner.getZ());
        if (age <= 8) {
            owner.setDeltaMovement(direction.x * 0.9, owner.getDeltaMovement().y, direction.z * 0.9);
            owner.hurtMarked = true;
        }
        Vec3 front = position().add(direction.scale(1.2));
        strikeBox(new AABB(front, front).inflate(1.8, 1.4, 1.8), damage, 1.6);
        if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.SWEEP_ATTACK, front.x, front.y, front.z, 1, 0.3, 0.3, 0.3, 0);
        if (age > SPIN) discard();
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 64 * 64; }
}
