package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Base des creations de Robin et de Kidd : un lanceur, une forme, quelques valeurs envoyees au client. */
public abstract class PowerEntity extends Entity {
    private static final EntityDataAccessor<Integer> OWNER = SynchedEntityData.defineId(PowerEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(PowerEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> AUX = SynchedEntityData.defineId(PowerEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> VALUE = SynchedEntityData.defineId(PowerEntity.class, EntityDataSerializers.FLOAT);

    protected Player owner;
    protected Vec3 direction = new Vec3(0, 0, 1);
    protected Vec3 origin = Vec3.ZERO;
    protected int age;
    protected final Set<Integer> hit = new HashSet<>();
    /** Vu du client : la derniere place envoyee par le serveur. */
    private Vec3 goal;
    private float goalYaw, goalPitch;

    protected PowerEntity(EntityType<?> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.noCulling = true;
        this.setNoGravity(true);
    }

    protected void init(Player owner, int kind, Vec3 pos, Vec3 direction) {
        this.owner = owner;
        entityData.set(OWNER, owner.getId());
        entityData.set(KIND, kind);
        setPos(pos.x, pos.y, pos.z);
        this.origin = pos;
        this.direction = direction.normalize();
        face(this.direction);
    }

    public int ownerId() { return entityData.get(OWNER); }

    public int kindId() { return entityData.get(KIND); }

    public int aux() { return entityData.get(AUX); }

    public float value() { return entityData.get(VALUE); }

    protected void setAux(int aux) { entityData.set(AUX, aux); }

    protected void setValue(float value) { entityData.set(VALUE, value); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(OWNER, -1).define(KIND, 0).define(AUX, 0).define(VALUE, 0F);
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    protected void face(Vec3 v) {
        setYRot((float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG));
        setXRot((float) (Mth.atan2(-v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG));
    }

    /** Entre deux envois du serveur, la creation glisse au lieu de sauter. */
    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int steps) {
        goal = new Vec3(x, y, z);
        goalYaw = yaw;
        goalPitch = pitch;
    }

    @Override
    public void tick() {
        if (goal != null) {
            boolean jump = goal.distanceToSqr(position()) > 64;
            setPos(goal);
            setYRot(goalYaw);
            setXRot(goalPitch);
            // trop loin : ce n'est pas un vol, elle y est deja
            if (jump) setOldPosAndRot();
            goal = null;
        }
        super.tick();
        if (level().isClientSide) return;
        if (owner == null || !owner.isAlive() || owner.isRemoved() || owner.level() != level() || (!detached() && Powers.disabled(owner)) || (!detached() && tickCount > lifetime())) {
            discard();
            return;
        }
        act();
    }

    /** Duree de vie maximale en ticks. */
    protected int lifetime() { return 200; }

    /** Une creation detachee survit a la perte des pouvoirs : son proprietaire s'en occupe. */
    protected boolean detached() { return false; }

    /** Comportement, cote serveur. */
    protected abstract void act();

    protected void strike(LivingEntity target, float amount, double knockback) {
        target.invulnerableTime = 0;
        if (target.hurt(level().damageSources().mobProjectile(this, owner), amount) && knockback > 0) {
            Vec3 away = target.position().subtract(owner.position()).normalize();
            target.knockback(knockback, -away.x, -away.z);
        }
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() / 2, target.getZ(), 10, 0.3, 0.3, 0.3, 0.2);
        }
    }

    protected void strikeBox(AABB box, float amount, double knockback) {
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, box)) {
            if (Moves.canHit(owner, target) && hit.add(target.getId())) strike(target, amount, knockback);
        }
    }

    /** Ce que vise le lanceur : l'etre vise, sinon le bloc regarde. */
    public static Vec3 aimPoint(Player owner, double range) {
        LivingEntity target = Moves.aimedTarget(owner, range);
        return target != null ? target.position() : owner.pick(range, 1, false).getLocation();
    }

    /** La ou s'arrete un rayon : au premier bloc, ou au bout de sa portee. */
    public static Vec3 rayEnd(Player owner, Vec3 from, Vec3 way, double range) {
        return owner.level().clip(new ClipContext(from, from.add(way.scale(range)), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, owner)).getLocation();
    }

    /** Le plus loin ou le lanceur peut apparaitre dans cette direction sans entrer dans un mur. */
    public static Vec3 reach(Player owner, Vec3 way, double range) {
        Vec3 to = owner.position();
        for (double step = 0.5; step <= range; step += 0.5) {
            if (!owner.level().noCollision(owner, owner.getBoundingBox().move(way.scale(step)).deflate(0.05))) break;
            to = owner.position().add(way.scale(step));
        }
        return to;
    }

    /** Le sol sous ce point, ou le dessus du bloc dans lequel il est entre ; le point lui-meme s'il n'y a rien dessous. */
    protected Vec3 ground(Vec3 at, double below) {
        net.minecraft.core.BlockPos pos = net.minecraft.core.BlockPos.containing(at);
        var shape = level().getBlockState(pos).getCollisionShape(level(), pos);
        if (shape.isEmpty()) {
            var floor = level().clip(new ClipContext(at, at.add(0, -below, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            return floor.getType() == net.minecraft.world.phys.HitResult.Type.MISS ? at : floor.getLocation().add(0, 0.02, 0);
        }
        for (int i = 0; i < 3; i++) {
            var above = level().getBlockState(pos.above()).getCollisionShape(level(), pos.above());
            if (above.isEmpty()) break;
            pos = pos.above();
            shape = above;
        }
        return new Vec3(at.x, pos.getY() + shape.max(net.minecraft.core.Direction.Axis.Y) + 0.02, at.z);
    }

    /** Les ennemis traverses par un trait de cette epaisseur. */
    protected List<LivingEntity> crossed(Vec3 from, Vec3 to, double width) {
        return level().getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(width + 1),
                target -> Moves.canHit(owner, target) && (target.getBoundingBox().inflate(width).contains(from)
                        || target.getBoundingBox().inflate(width).clip(from, to).isPresent()));
    }

    /** Une explosion qui ne touche que les ennemis et ne casse aucun bloc. */
    protected void blast(Vec3 at, double radius, float amount, double knockback, float fire) {
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius))) {
            if (!Moves.canHit(owner, target)
                    || target.getBoundingBox().getCenter().distanceTo(at) > radius + target.getBbWidth()) continue;
            strike(target, amount, knockback);
            if (fire > 0) target.igniteForSeconds(fire);
        }
    }

    protected boolean inWall() {
        return !level().getBlockState(blockPosition()).getCollisionShape(level(), blockPosition()).isEmpty();
    }

    protected void spray(net.minecraft.core.particles.ParticleOptions type, Vec3 at, int count, double spread, double speed) {
        if (level() instanceof ServerLevel server) server.sendParticles(type, at.x, at.y, at.z, count, spread, spread, spread, speed);
    }

    protected void play(net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        level().playSound(null, getX(), getY(), getZ(), sound, net.minecraft.sounds.SoundSource.PLAYERS, volume, pitch);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 64 * 64; }
}
