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
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.Set;

/** Un morceau de corps detache, qui agit tout seul puis revient. */
public class PartEntity extends Entity {
    public enum Kind { PUNCH, CRAWL, SENBEI, FESTIVAL, CIRCUS, DISARM }

    public enum Limb { RIGHT_ARM, LEFT_ARM, RIGHT_LEG, LEFT_LEG, TORSO }

    private static final EntityDataAccessor<Integer> OWNER = SynchedEntityData.defineId(PartEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(PartEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIMB = SynchedEntityData.defineId(PartEntity.class, EntityDataSerializers.INT);

    private Player owner;
    private Vec3 origin = Vec3.ZERO;
    private Vec3 direction = Vec3.ZERO;
    private boolean returning;
    private final Set<Integer> hit = new HashSet<>();
    private LivingEntity held;
    private int heldTicks;
    private int orbitIndex, orbitCount = 1;
    private double groundY;
    private boolean slamming;

    public PartEntity(EntityType<? extends PartEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    public static PartEntity spawn(Player owner, Kind kind, Limb limb) {
        PartEntity part = new PartEntity(OnePieceMod.PART.get(), owner.level());
        part.owner = owner;
        part.entityData.set(OWNER, owner.getId());
        part.entityData.set(KIND, kind.ordinal());
        part.entityData.set(LIMB, limb.ordinal());

        Vec3 look = owner.getLookAngle();
        double side = switch (limb) { case RIGHT_ARM, RIGHT_LEG -> 0.45; case LEFT_ARM, LEFT_LEG -> -0.45; default -> 0; };
        Vec3 right = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        double height = kind == Kind.SENBEI || kind == Kind.CRAWL ? 0.5 : 1.2;
        Vec3 start = owner.position().add(right.scale(side)).add(0, height, 0);
        part.setPos(start.x, start.y, start.z);
        part.origin = start;

        // on vise le point regarde, pour que le morceau parte bien vers le viseur
        Vec3 eye = owner.getEyePosition();
        LivingEntity target = Moves.aimedTarget(owner, 16);
        Vec3 aim = target != null ? target.getBoundingBox().getCenter() : eye.add(look.scale(12));
        part.direction = aim.subtract(start).normalize();
        if (kind == Kind.CRAWL) {
            part.direction = new Vec3(part.direction.x, 0, part.direction.z).normalize();
            part.groundY = owner.getY();
        }
        part.face(part.direction);
        owner.level().addFreshEntity(part);
        return part;
    }

    public void setOrbit(int index, int count) {
        this.orbitIndex = index;
        this.orbitCount = count;
    }

    public int ownerId() { return entityData.get(OWNER); }

    public Kind kind() { return Kind.values()[entityData.get(KIND)]; }

    public Limb limb() { return Limb.values()[entityData.get(LIMB)]; }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(OWNER, -1).define(KIND, 0).define(LIMB, 0);
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    private void face(Vec3 v) {
        setYRot((float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG));
        setXRot((float) (Mth.atan2(-v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG));
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) return;
        if (owner == null || !owner.isAlive() || owner.isRemoved() || owner.level() != level() || Powers.disabled(owner) || tickCount > 200) {
            discard();
            return;
        }
        switch (kind()) {
            case PUNCH -> fly(1.3, 16, 7.0F, true);
            case SENBEI -> fly(0.9, 12, 6.0F, false);
            case DISARM -> fly(1.1, 14, 2.0F, true);
            case CIRCUS -> circus();
            case CRAWL -> crawl();
            case FESTIVAL -> festival();
        }
    }

    /** Vol en ligne droite puis retour. */
    private void fly(double speed, double range, float damage, boolean stopOnHit) {
        if (returning) {
            goHome(speed * 1.2);
            if (!isRemoved() && kind() == Kind.SENBEI) strikeAround(damage, 0.5);
            return;
        }
        Vec3 next = position().add(direction.scale(speed));
        HitResult wall = level().clip(new ClipContext(position(), next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        if (wall.getType() != HitResult.Type.MISS) {
            returning = true;
            return;
        }
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().expandTowards(direction.scale(speed)).inflate(0.3))) {
            if (!Moves.canHit(owner, target) || !hit.add(target.getId())) continue;
            strike(target, damage, 0.6);
            if (kind() == Kind.DISARM) disarm(target);
            if (stopOnHit) returning = true;
        }
        setPos(next.x, next.y, next.z);
        if (next.distanceTo(origin) >= range) returning = true;
    }

    private void goHome(double speed) {
        Vec3 home = owner.position().add(0, 1.0, 0);
        Vec3 way = home.subtract(position());
        if (way.length() <= speed + 0.3) {
            discard();
            return;
        }
        Vec3 step = way.normalize().scale(speed);
        setPos(getX() + step.x, getY() + step.y, getZ() + step.z);
        face(step.scale(-1));
    }

    private void strike(LivingEntity target, float damage, double knockback) {
        if (target.hurt(level().damageSources().mobProjectile(this, owner), damage) && knockback > 0) {
            target.knockback(knockback, -direction.x, -direction.z);
        }
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() / 2, target.getZ(), 10, 0.3, 0.3, 0.3, 0.2);
        }
        level().playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1F, 0.9F);
    }

    private void strikeAround(float damage, double knockback) {
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.4))) {
            if (Moves.canHit(owner, target) && hit.add(target.getId())) strike(target, damage, knockback);
        }
    }

    private void disarm(LivingEntity target) {
        ItemStack weapon = target.getMainHandItem();
        if (weapon.isEmpty()) {
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 1), owner);
            return;
        }
        ItemStack dropped = weapon.copy();
        target.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        var item = target.spawnAtLocation(dropped, 0.8F);
        if (item != null) item.setPickUpDelay(40);
    }

    /** La main rampe au sol, attrape la cible et la retient 3 secondes. */
    private void crawl() {
        if (held != null) {
            if (!held.isAlive() || ++heldTicks > 60) {
                held = null;
                returning = true;
                return;
            }
            held.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 6, false, false), owner);
            held.setDeltaMovement(0, Math.min(0, held.getDeltaMovement().y), 0);
            held.hurtMarked = true;
            setPos(held.getX(), held.getY() + 0.25, held.getZ());
            return;
        }
        if (returning) {
            goHome(1.0);
            return;
        }
        LivingEntity nearest = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3), t -> Moves.canHit(owner, t)).stream()
                .min((a, b) -> Double.compare(a.distanceToSqr(this), b.distanceToSqr(this))).orElse(null);
        Vec3 way = direction;
        if (nearest != null) {
            Vec3 to = nearest.position().subtract(position());
            way = new Vec3(to.x, 0, to.z).normalize();
            if (to.horizontalDistance() < 0.8 && Math.abs(to.y) < 1.5) {
                held = nearest;
                strike(nearest, 3.0F, 0);
                return;
            }
        }
        double x = getX() + way.x * 0.55, z = getZ() + way.z * 0.55;
        // suit le relief : monte ou descend d'un bloc
        double y = groundY;
        if (!free(x, y, z)) y += 1;
        if (!free(x, y, z)) {
            returning = true;
            return;
        }
        for (int i = 0; i < 2 && free(x, y - 0.5, z); i++) y -= 0.5;
        groundY = y;
        setPos(x, y + 0.2, z);
        face(way);
        if (position().distanceTo(origin) > 14) returning = true;
    }

    private boolean free(double x, double y, double z) {
        return level().noCollision(new net.minecraft.world.phys.AABB(x - 0.2, y + 0.05, z - 0.2, x + 0.2, y + 0.45, z + 0.2));
    }

    /** Les morceaux tournent autour du joueur et frappent tous les ennemis proches. */
    private void festival() {
        if (tickCount > 70) {
            goHome(1.0);
            return;
        }
        double radius = 1.5 + 3.5 * Math.sin(Math.PI * tickCount / 70.0);
        double angle = tickCount * 0.35 + orbitIndex * Math.PI * 2 / orbitCount;
        Vec3 center = owner.position().add(0, 1.0 + 0.6 * Math.sin(tickCount * 0.25 + orbitIndex), 0);
        setPos(center.x + Math.cos(angle) * radius, center.y, center.z + Math.sin(angle) * radius);
        setYRot(tickCount * 40F);
        setXRot(tickCount * 25F);
        // le premier morceau gere les degats : tous les ennemis a moins de 6 blocs, 3 fois
        if (orbitIndex == 0 && tickCount % 20 == 10) {
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(6))) {
                if (!Moves.canHit(owner, target) || target.distanceTo(owner) > 6 || !owner.hasLineOfSight(target)) continue;
                direction = target.position().subtract(owner.position()).normalize();
                strike(target, 4.0F, 0.4);
            }
        }
    }

    /** Kuchu Kirimomi Dai Circus : saisir, soulever en vrille, ecraser au sol. */
    private void circus() {
        if (held == null) {
            if (returning) {
                goHome(1.4);
                return;
            }
            Vec3 next = position().add(direction.scale(1.1));
            if (level().clip(new ClipContext(position(), next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS
                    || next.distanceTo(origin) > 12) {
                returning = true;
                return;
            }
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().expandTowards(direction.scale(1.1)).inflate(0.3))) {
                if (!Moves.canHit(owner, target)) continue;
                // les tres gros monstres ne peuvent pas etre souleves
                if (target.getMaxHealth() > 100) {
                    strike(target, 10.0F, 0);
                    returning = true;
                    return;
                }
                held = target;
                held.stopRiding();
                return;
            }
            setPos(next.x, next.y, next.z);
            return;
        }
        if (!held.isAlive()) {
            held = null;
            returning = true;
            return;
        }
        heldTicks++;
        held.fallDistance = 0;
        if (!slamming) {
            moveHeld(0.3);
            held.setYRot(held.getYRot() + 45);
            held.setYBodyRot(held.getYRot());
            if (heldTicks >= 22) slamming = true;
        } else if (!moveHeld(-1.2) || heldTicks > 60) {
            LivingEntity target = held;
            held = null;
            returning = true;
            direction = Vec3.ZERO;
            strike(target, 14.0F, 0);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.EXPLOSION, target.getX(), target.getY() + 0.2, target.getZ(), 1, 0, 0, 0, 0);
                server.sendParticles(ParticleTypes.POOF, target.getX(), target.getY() + 0.2, target.getZ(), 30, 1.0, 0.1, 1.0, 0.05);
            }
            level().playSound(null, target.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.6F, 1.4F);
            return;
        }
        Vec3 toOwner = owner.position().subtract(held.position()).multiply(1, 0, 1).normalize().scale(0.6);
        setPos(held.getX() + toOwner.x, held.getY() + held.getBbHeight() * 0.6, held.getZ() + toOwner.z);
        face(toOwner.scale(-1));
    }

    /** Deplace la cible verticalement ; faux si un bloc l'arrete. */
    private boolean moveHeld(double dy) {
        double step = dy;
        while (Math.abs(step) > 0.05 && !level().noCollision(held, held.getBoundingBox().move(0, step, 0))) step /= 2;
        boolean moved = Math.abs(step) > 0.05;
        held.setDeltaMovement(Vec3.ZERO);
        held.teleportTo(held.getX(), held.getY() + (moved ? step : 0), held.getZ());
        return moved;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 64 * 64; }
}
