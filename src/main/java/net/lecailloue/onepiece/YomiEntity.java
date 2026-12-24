package net.lecailloue.onepiece;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** Le Yomi Yomi no Mi : les flammes, la musique et les apparitions de l'ame. */
public class YomiEntity extends PowerEntity {
    public enum Kind { HITODAMA, SLASH, LULLABY, PARADE, GHOST, BODY, REVIVE, BURST }

    public static final int SLASH_DELAY = 14, LULLABY_SLEEP = 140, REVIVE_TIME = 40, BURST_TIME = 14;
    /** Le titan spectral : combien de temps il reste, puis l'instant de son cri, de sa griffe et de sa deferlante. */
    public static final int PARADE_TIME = 120, ROAR = 22, CLAW = 56, SLAM = 88;
    /** Il se dresse a cette distance devant son maitre. */
    public static final double PARADE_AHEAD = 13;
    public static final double SLASH_RANGE = 9;

    private static final EntityDataAccessor<Vector3f> ANCHOR = SynchedEntityData.defineId(YomiEntity.class, EntityDataSerializers.VECTOR3);
    /** Le joueur auquel appartient le corps (un joueur sorti de son corps n'est plus envoye aux autres). */
    private static final EntityDataAccessor<Optional<UUID>> WHO = SynchedEntityData.defineId(YomiEntity.class, EntityDataSerializers.OPTIONAL_UUID);

    private int life;
    private LivingEntity quarry;
    private final List<LivingEntity> marked = new ArrayList<>();
    /** Cote client : la derniere position recue, et la vitesse de l'ame, lissee (0 : immobile, 1 : elle file). */
    private Vec3 goal;
    private float goalYaw, goalPitch;
    public float flow, flowO;

    public YomiEntity(EntityType<? extends YomiEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    public Vec3 anchor() { return new Vec3(entityData.get(ANCHOR)); }

    public UUID who() { return entityData.get(WHO).orElse(null); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ANCHOR, new Vector3f()).define(WHO, Optional.empty());
    }

    @Override
    protected int lifetime() { return 400; }

    /** L'ame sortie et son corps restent meme quand le joueur traverse l'eau ou les murs. */
    @Override
    protected boolean detached() { return kind() == Kind.GHOST || kind() == Kind.BODY || kind() == Kind.BURST; }

    /** Entre deux envois du serveur, l'ame glisse au lieu de sauter. */
    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int steps) {
        goal = new Vec3(x, y, z);
        goalYaw = yaw;
        goalPitch = pitch;
    }

    @Override
    public void tick() {
        if (level().isClientSide) {
            double run = goal == null ? 0 : goal.subtract(position()).horizontalDistance();
            flowO = flow;
            flow += ((float) Math.min(1, run / 0.4) - flow) * 0.25F;
            if (goal != null) {
                setPos(goal);
                setYRot(goalYaw);
                setXRot(goalPitch);
                goal = null;
            }
        }
        super.tick();
    }

    private static YomiEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        YomiEntity soul = new YomiEntity(OnePieceMod.YOMI.get(), owner.level());
        soul.init(owner, kind.ordinal(), pos, direction);
        soul.entityData.set(WHO, Optional.of(owner.getUUID()));
        return soul;
    }

    /** Hitodama : cinq feux follets partent en eventail puis foncent sur les ennemis. */
    public static void hitodama(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        for (int i = 0; i < 5; i++) {
            double across = i - 2;
            Vec3 from = owner.getEyePosition().add(side.scale(across * 0.55)).add(look.scale(0.6)).add(0, 0.25 - across * across * 0.12, 0);
            YomiEntity flame = create(owner, Kind.HITODAMA, from, look.add(side.scale(across * 0.28)).add(0, 0.12, 0));
            flame.setAux(i);
            owner.level().addFreshEntity(flame);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.PLAYERS, 2F, 1.3F);
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.FIRECHARGE_USE, SoundSource.PLAYERS, 0.7F, 1.4F);
    }

    /** Hanauta Sancho : il traverse ses ennemis, et le froid de l'au-dela les frappe un instant apres. */
    public static void slash(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 from = owner.position();
        double reach = 0;
        for (double step = 0.5; step <= SLASH_RANGE; step += 0.5) {
            if (!owner.level().noCollision(owner, owner.getBoundingBox().move(flat.scale(step)).deflate(0.05))) break;
            reach = step;
        }
        Vec3 to = from.add(flat.scale(reach));
        YomiEntity cut = create(owner, Kind.SLASH, from.add(0, 1.0, 0), flat);
        cut.setValue((float) reach);
        for (LivingEntity target : owner.level().getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(2.5, 2, 2.5))) {
            if (!Moves.canHit(owner, target)) continue;
            double along = Mth.clamp(target.position().subtract(from).dot(flat), 0, reach + 1.5);
            Vec3 nearest = from.add(flat.scale(along));
            if (target.position().subtract(nearest).horizontalDistance() < 1.6 + target.getBbWidth() / 2
                    && Math.abs(target.getY() - from.y) < 2.5) cut.marked.add(target);
        }
        owner.level().addFreshEntity(cut);
        owner.teleportTo(to.x, to.y, to.z);
        cut.sound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.5F, 1.6F);
        cut.sound(SoundEvents.TRIDENT_RIPTIDE_1.value(), 0.8F, 2F);
    }

    /** Nemuriuta : une berceuse endort tout ce qui l'entend. */
    public static void lullaby(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.LULLABY, owner.position(), owner.getLookAngle()));
    }

    /** Un titan spectral sort du sol : il crie, griffe, puis abat ses deux mains, et tout ce qui est autour est frappe de terreur. */
    public static void parade(Player owner) {
        Vec3 way = Vec3.directionFromRotation(0, owner.getYRot());
        YomiEntity spirit = create(owner, Kind.PARADE, owner.position(), way);
        if (owner.level() instanceof ServerLevel server) {
            Vec3 at = owner.position().add(way.scale(PARADE_AHEAD));
            int floor = EarthForm.ground(server, at.x, at.y, at.z, 6);
            if (floor != EarthForm.NONE) spirit.setValue((float) (floor + 1 - owner.getY()));
        }
        owner.level().addFreshEntity(spirit);
        spirit.sound(SoundEvents.SOUL_ESCAPE.value(), 4F, 0.5F);
        spirit.sound(SoundEvents.WARDEN_EMERGE, 1.2F, 1.6F);
    }

    /** L'eclat spectral : l'ame jaillit du corps, ou y rentre. */
    public static void burst(Player owner, Vec3 at) {
        owner.level().addFreshEntity(create(owner, Kind.BURST, at, Vec3.directionFromRotation(0, owner.getYRot())));
    }

    /** L'ame qui accompagne le joueur sorti de son corps, reliee a lui. */
    public static YomiEntity ghost(ServerPlayer owner, Vec3 body) {
        YomiEntity ghost = create(owner, Kind.GHOST, owner.position(), owner.getLookAngle());
        ghost.entityData.set(ANCHOR, body.toVector3f());
        owner.level().addFreshEntity(ghost);
        return ghost;
    }

    /** Le corps laisse sur place : s'il est touche, l'ame revient. */
    public static YomiEntity body(ServerPlayer owner) {
        YomiEntity body = create(owner, Kind.BODY, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()));
        owner.level().addFreshEntity(body);
        return body;
    }

    /** Le retour d'entre les morts. */
    public static void revival(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.REVIVE, owner.position(), Vec3.directionFromRotation(0, owner.getYRot())));
    }

    private List<LivingEntity> foes(AABB box) {
        return level().getEntitiesOfClass(LivingEntity.class, box, target -> Moves.canHit(owner, target));
    }

    private void sound(SoundEvent sound, float volume, float pitch) {
        level().playSound(null, getX(), getY(), getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case HITODAMA -> fly();
            case SLASH -> cold();
            case LULLABY -> sing();
            case PARADE -> haunt();
            case GHOST -> {
                if (Powers.session(owner).ghost != this) discard();
                else {
                    setPos(owner.getX(), owner.getY(), owner.getZ());
                    setYRot(owner.getYRot());
                    setXRot(owner.getXRot());
                }
            }
            case BODY -> {
                if (Powers.session(owner).body != this) discard();
            }
            case REVIVE -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                if (life > REVIVE_TIME) discard();
            }
            case BURST -> {
                if (life > BURST_TIME) discard();
            }
        }
    }

    private void fly() {
        if (life > 70) {
            discard();
            return;
        }
        // d'abord ils s'ecartent, puis ils cherchent leur proie
        if (life > 6 && (quarry == null || !quarry.isAlive()) && life % 3 == 0) {
            Vec3 ahead = owner.getEyePosition().add(owner.getLookAngle().scale(8));
            quarry = null;
            double best = Double.MAX_VALUE;
            for (LivingEntity target : foes(new AABB(ahead, ahead).inflate(14))) {
                double distance = target.position().distanceToSqr(ahead);
                if (distance < best && target.distanceTo(owner) < 28) {
                    best = distance;
                    quarry = target;
                }
            }
        }
        if (quarry != null && life > 6) {
            Vec3 want = quarry.position().add(0, quarry.getBbHeight() * 0.6, 0).subtract(position()).normalize();
            direction = direction.add(want.scale(0.55)).normalize();
        } else if (life > 6) {
            direction = direction.add(owner.getLookAngle().scale(0.25)).normalize();
        }
        double speed = life <= 6 ? 0.25 : 0.9;
        Vec3 next = position().add(direction.scale(speed));
        setPos(next.x, next.y, next.z);
        face(direction);
        for (LivingEntity target : foes(getBoundingBox().inflate(0.35))) {
            strike(target, 5, 0.4);
            chill(target, 80, 1);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, getX(), getY(), getZ(), 14, 0.25, 0.3, 0.25, 0.06);
            }
            sound(SoundEvents.SOUL_ESCAPE.value(), 1.5F, 1.7F);
            discard();
            return;
        }
        if (life > 6 && !level().getBlockState(blockPosition()).getCollisionShape(level(), blockPosition()).isEmpty()) discard();
    }

    private static void chill(LivingEntity target, int ticks, int strength) {
        target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + ticks));
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, strength));
    }

    /** Le coup glace : rien, puis tout a coup la coupure. */
    private void cold() {
        if (life == SLASH_DELAY) {
            for (LivingEntity target : marked) {
                if (!target.isAlive() || target.level() != level()) continue;
                strike(target, 18, 0.6);
                chill(target, 120, 3);
                if (level() instanceof ServerLevel server) {
                    double y = target.getY() + target.getBbHeight() / 2;
                    server.sendParticles(ParticleTypes.SNOWFLAKE, target.getX(), y, target.getZ(), 40, 0.4, 0.6, 0.4, 0.08);
                    server.sendParticles(ParticleTypes.SWEEP_ATTACK, target.getX(), y, target.getZ(), 1, 0, 0, 0, 0);
                }
            }
            if (!marked.isEmpty()) sound(SoundEvents.GLASS_BREAK, 1.5F, 0.7F);
        }
        if (life > SLASH_DELAY + 10) discard();
    }

    /** Des notes d'une gamme simple, tirees au hasard : une berceuse toujours nouvelle. */
    private static final float[] SCALE = {0.707F, 0.794F, 0.944F, 1.059F, 1.189F, 1.414F};

    private void sing() {
        if (life > LULLABY_SLEEP) {
            discard();
            return;
        }
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (life < 60 && life % 6 == 1) {
            float pitch = SCALE[owner.getRandom().nextInt(SCALE.length)];
            sound(SoundEvents.NOTE_BLOCK_FLUTE.value(), 1.6F, pitch);
            sound(SoundEvents.NOTE_BLOCK_HARP.value(), 0.8F, pitch / 2 + 0.1F);
        }
        if (life == 20) {
            for (LivingEntity target : foes(getBoundingBox().inflate(12, 5, 12))) {
                target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, LULLABY_SLEEP - 20, 9));
                target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, LULLABY_SLEEP - 20, 3));
                if (target instanceof Player) target.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 80, 0));
                marked.add(target);
            }
        }
        for (LivingEntity target : marked) {
            // un coup reveille
            if (!(target instanceof Mob mob) || !mob.isAlive() || mob.hurtTime > 0) {
                if (target.hurtTime > 0) {
                    target.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
                    target.removeEffect(MobEffects.WEAKNESS);
                }
                continue;
            }
            mob.setTarget(null);
            mob.getNavigation().stop();
            mob.setXRot(45);
            if (life % 16 == 0 && level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.NOTE, mob.getX(), mob.getY() + mob.getBbHeight() + 0.3, mob.getZ(), 1, 0.2, 0.1, 0.2, 0);
            }
        }
        marked.removeIf(target -> !target.isAlive() || target.hurtTime > 0);
    }

    /** Le titan : trois vagues d'effroi (le cri, la griffe, la deferlante), et les monstres s'enfuient. */
    private void haunt() {
        if (life > PARADE_TIME) {
            discard();
            return;
        }
        if (life == CLAW - 22) {
            // avant de griffer, il se tourne vers l'ennemi le plus proche de lui
            Vec3 titan = position().add(direction.scale(PARADE_AHEAD));
            LivingEntity near = null;
            for (LivingEntity target : foes(getBoundingBox().inflate(16, 8, 16))) {
                if (near == null || target.distanceToSqr(titan) < near.distanceToSqr(titan)) near = target;
            }
            if (near != null) entityData.set(ANCHOR, near.position().toVector3f());
        }
        if (life == ROAR || life == CLAW || life == SLAM) {
            boolean first = life == ROAR;
            for (LivingEntity target : foes(getBoundingBox().inflate(16, 8, 16))) {
                strike(target, first ? 18 : 8, first ? 1.6 : 0.7);
                chill(target, 100, 1);
                target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 160, 1));
                target.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 100, 0));
                if (!marked.contains(target)) marked.add(target);
            }
            if (level() instanceof ServerLevel server) {
                server.sendParticles(new DustParticleOptions(new Vector3f(0.78F, 1F, 0.8F), 1.1F), getX(), getY() + 1.4, getZ(), 60, 7, 1.2, 7, 0);
                Vec3 titan = position().add(direction.scale(PARADE_AHEAD)).add(0, value() + 1, 0);
                server.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, titan.x, titan.y, titan.z, 40, 3, 0.8, 3, 0.12);
            }
            if (first) sound(SoundEvents.WARDEN_ROAR, 1.6F, 1.3F);
            else sound(life == CLAW ? SoundEvents.PLAYER_ATTACK_SWEEP : SoundEvents.GENERIC_EXPLODE.value(), life == CLAW ? 3F : 1.2F, 0.6F);
            sound(SoundEvents.SOUL_ESCAPE.value(), 3F, 0.6F);
        }
        // la terreur : ils tournent le dos
        if (life % 5 == 0) {
            for (LivingEntity target : marked) {
                if (!(target instanceof Mob mob) || !mob.isAlive()) continue;
                Vec3 away = mob.position().subtract(position()).multiply(1, 0, 1);
                if (away.lengthSqr() < 0.01) away = new Vec3(1, 0, 0);
                Vec3 goal = mob.position().add(away.normalize().scale(8));
                mob.setTarget(null);
                mob.getNavigation().moveTo(goal.x, goal.y, goal.z, 1.4);
            }
        }
    }

    // ---------------------------------------------------------------- le corps laisse sur place

    @Override
    public boolean isPickable() { return kind() == Kind.BODY && !isRemoved(); }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || kind() != Kind.BODY || !(owner instanceof ServerPlayer player)
                || Powers.session(player).body != this) return false;
        // ce qui frappe le corps vide frappe son proprietaire, et l'ame revient
        if (source.getEntity() == player) return false;
        Powers.endSoul(player);
        player.hurt(source, amount);
        return true;
    }
}
