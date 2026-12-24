package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/** Les fils de Doflamingo (Ito Ito no Mi). */
public class ItoEntity extends PowerEntity {
    public enum Kind { BULLET, CLAW, WHIP, PARASITE, SEW, CAGE, SWING }

    public static final float CLAW_REACH = 8;
    public static final int CLAW_SWEEP = 8;
    public static final float WHIP_RANGE = 22, WHIP_SPEED = 2.2F;
    public static final int PARASITE_TIME = 140, SEW_TIME = 60;
    /** La cage nait large et se resserre lentement. */
    public static final float CAGE_START = 20, CAGE_END = 9;
    public static final int CAGE_TIME = 500, CAGE_GROW = 25;
    /** Portee d'un fil pour se balancer. */
    public static final double SWING_RANGE = 48;

    private static final EntityDataAccessor<Vector3f> ANCHOR = SynchedEntityData.defineId(ItoEntity.class, EntityDataSerializers.VECTOR3);

    private int life;
    private LivingEntity puppet;
    private final List<LivingEntity> trapped = new ArrayList<>();
    /** Vu du client : tick auquel la lance a eclate. */
    private int clientBurst = -1;

    public ItoEntity(EntityType<? extends ItoEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && kind() == Kind.WHIP && aux() == 1 && clientBurst < 0) clientBurst = tickCount;
    }

    /** Depuis combien de ticks la lance a eclate, vu du client. */
    public float burstAge(float partialTick) { return clientBurst < 0 ? 0 : tickCount - clientBurst + partialTick; }

    /** Ces fils-la tranchent. */
    public boolean cuts() { return kind() == Kind.CLAW || kind() == Kind.CAGE || kind() == Kind.BULLET; }

    public Vec3 anchor() { return new Vec3(entityData.get(ANCHOR)); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ANCHOR, new Vector3f());
    }

    private static ItoEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        ItoEntity string = new ItoEntity(OnePieceMod.ITO.get(), owner.level());
        string.init(owner, kind.ordinal(), pos, direction);
        return string;
    }

    /** Tama Ito : cinq balles de fil tirees du bout des doigts. */
    public static void bullets(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        Vec3 from = owner.getEyePosition().add(look.scale(0.8)).add(side.scale(0.3)).add(0, -0.3, 0);
        for (int i = 0; i < 5; i++) {
            Vec3 way = look.add(side.scale((i - 2) * 0.035)).add(0, (i % 2) * 0.02 - 0.01, 0).normalize();
            ItoEntity bullet = create(owner, Kind.BULLET, from, way);
            bullet.life = -i * 2;
            owner.level().addFreshEntity(bullet);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.CROSSBOW_SHOOT, SoundSource.PLAYERS, 1F, 1.6F);
    }

    public static void claw(Player owner) {
        ItoEntity claw = create(owner, Kind.CLAW, owner.getEyePosition().add(0, -0.4, 0), owner.getLookAngle());
        owner.level().addFreshEntity(claw);
        claw.sound(SoundEvents.TRIDENT_RIPTIDE_1.value(), 1F, 1.7F);
    }

    public static void whip(Player owner) {
        Vec3 look = owner.getLookAngle();
        ItoEntity whip = create(owner, Kind.WHIP, owner.getEyePosition().add(look.scale(0.8)).add(0, -0.35, 0), look);
        owner.level().addFreshEntity(whip);
        whip.sound(SoundEvents.FIRECHARGE_USE, 1F, 0.8F);
    }

    public static void parasite(Player owner, LivingEntity target) {
        ItoEntity strings = create(owner, Kind.PARASITE, owner.position(), owner.getLookAngle());
        strings.puppet = target;
        strings.setAux(target.getId());
        owner.level().addFreshEntity(strings);
        strings.sound(SoundEvents.TRIPWIRE_ATTACH, 2F, 0.7F);
    }

    /** Il se recoud lui-meme : les effets nefastes partent et la vie revient. */
    public static void sew(Player owner) {
        ItoEntity needle = create(owner, Kind.SEW, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()));
        owner.level().addFreshEntity(needle);
        List<net.minecraft.core.Holder<MobEffect>> bad = owner.getActiveEffects().stream().map(MobEffectInstance::getEffect)
                .filter(e -> e.value().getCategory() == MobEffectCategory.HARMFUL).toList();
        bad.forEach(owner::removeEffect);
        owner.clearFire();
        owner.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, SEW_TIME, 1, false, false, true));
        needle.sound(SoundEvents.ARMOR_EQUIP_LEATHER.value(), 1F, 1.4F);
    }

    public static ItoEntity cage(Player owner) {
        ItoEntity cage = create(owner, Kind.CAGE, owner.position(), new Vec3(0, 0, 1));
        cage.setValue(CAGE_START * Skills.scale(owner, Move.BIRDCAGE));
        owner.level().addFreshEntity(cage);
        cage.sound(SoundEvents.BEACON_ACTIVATE, 3F, 1.4F);
        cage.sound(SoundEvents.TRIDENT_RIPTIDE_3.value(), 2F, 0.6F);
        return cage;
    }

    /** Accroche un fil a ce que l'on vise ; dans le vide, il s'accroche aux nuages. */
    public static ItoEntity swing(Player owner) {
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle();
        double reach = Skills.scale(owner, Move.SWING);
        HitResult hit = owner.level().clip(new ClipContext(eye, eye.add(look.scale(SWING_RANGE * reach)),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        Vec3 anchor = hit.getLocation();
        if (hit.getType() == HitResult.Type.MISS) {
            anchor = eye.add(look.scale(26 * reach));
            anchor = new Vec3(anchor.x, Math.max(anchor.y, eye.y + 15), anchor.z);
        }
        ItoEntity string = create(owner, Kind.SWING, owner.position(), look);
        string.entityData.set(ANCHOR, anchor.toVector3f());
        owner.level().addFreshEntity(string);
        string.sound(SoundEvents.FISHING_BOBBER_THROW, 1F, 0.6F);
        return string;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 128 * 128; }

    @Override
    protected void act() {
        life++;
        if (Powers.fruit(owner) != Fruit.ITO) {
            discard();
            return;
        }
        switch (kind()) {
            case BULLET -> bullet();
            case CLAW -> claw();
            case WHIP -> whip();
            case PARASITE -> parasite();
            case SEW -> sew();
            case CAGE -> cage();
            case SWING -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                // le fil dure tant qu'on le tient
                if (tickCount > 150) tickCount = 0;
            }
        }
    }

    private void sound(SoundEvent sound, float volume, float pitch) {
        level().playSound(null, blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private boolean solid(Vec3 point) {
        BlockPos pos = BlockPos.containing(point);
        return !level().getBlockState(pos).getCollisionShape(level(), pos).isEmpty();
    }

    private List<LivingEntity> foes(AABB box) {
        return level().getEntitiesOfClass(LivingEntity.class, box, e -> Moves.canHit(owner, e));
    }

    private void bullet() {
        if (life <= 0) {
            // la balle attend son tour
            return;
        }
        for (int i = 0; i < 4; i++) {
            Vec3 point = position().add(direction.scale(0.7));
            setPos(point.x, point.y, point.z);
            List<LivingEntity> touched = foes(new AABB(point, point).inflate(0.55));
            if (!touched.isEmpty()) {
                strike(touched.get(0), 7, 0.2);
                discard();
                return;
            }
            if (solid(point)) {
                discard();
                return;
            }
        }
        if (life > 14) discard();
    }

    /** Goshiki Ito : cinq fils balayent devant et tranchent. */
    private void claw() {
        if (life == 3) {
            Vec3 flat = direction;
            for (LivingEntity target : foes(new AABB(position(), position()).inflate(CLAW_REACH))) {
                Vec3 to = target.getBoundingBox().getCenter().subtract(position());
                if (to.length() <= CLAW_REACH + target.getBbWidth() / 2 && to.normalize().dot(flat) > 0.45) strike(target, 18, 0.8);
            }
            sound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.5F, 1.4F);
        }
        if (life > CLAW_SWEEP + 5) discard();
    }

    /** Overheat : une lance de fils chauffes a blanc qui explose au contact (sans casser de blocs). */
    private void whip() {
        if (aux() == 1) {
            if (life > 12) discard();
            return;
        }
        float length = value();
        for (float s = 0; s < WHIP_SPEED; s += 0.4F) {
            Vec3 tip = origin.add(direction.scale(length + s));
            if (solid(tip) || !foes(new AABB(tip, tip).inflate(0.7)).isEmpty()) {
                setValue(length + s);
                explode(tip);
                return;
            }
        }
        setValue(length + WHIP_SPEED);
        if (value() >= WHIP_RANGE) explode(origin.add(direction.scale(value())));
    }

    private void explode(Vec3 centre) {
        setAux(1);
        life = 0;
        for (LivingEntity target : foes(new AABB(centre, centre).inflate(3.5))) {
            strike(target, 26, 1.5);
            target.igniteForSeconds(5);
        }
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.EXPLOSION, centre.x, centre.y, centre.z, 4, 1, 0.6, 1, 0);
            server.sendParticles(new DustParticleOptions(new Vector3f(1F, 0.44F, 0.71F), 1.8F), centre.x, centre.y, centre.z, 45, 1, 0.8, 1, 0);
            server.sendParticles(new DustParticleOptions(new Vector3f(1F, 1F, 1F), 1.4F), centre.x, centre.y, centre.z, 25, 1, 0.8, 1, 0);
        }
        sound(SoundEvents.GENERIC_EXPLODE.value(), 2F, 1.1F);
    }

    /** Parasite : la cible devient une marionnette et frappe ses voisins. */
    private void parasite() {
        if (puppet == null || !puppet.isAlive() || puppet.level() != level() || puppet.distanceTo(owner) > 40 || life > PARASITE_TIME) {
            discard();
            return;
        }
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (puppet instanceof Player) {
            puppet.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 5, false, false, true));
            puppet.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 10, 1, false, false, true));
            return;
        }
        // les monstres les plus puissants ne se laissent pas manipuler
        if (puppet.getMaxHealth() > 100) return;
        if (puppet instanceof Mob mob) {
            mob.setTarget(null);
            mob.getNavigation().stop();
        }
        LivingEntity victim = null;
        double best = 8 * 8;
        for (LivingEntity other : foes(puppet.getBoundingBox().inflate(8))) {
            if (other != puppet && other.distanceToSqr(puppet) < best) {
                best = other.distanceToSqr(puppet);
                victim = other;
            }
        }
        if (victim == null) {
            puppet.setDeltaMovement(0, puppet.getDeltaMovement().y, 0);
            puppet.hurtMarked = true;
            return;
        }
        Vec3 to = victim.position().subtract(puppet.position());
        float yaw = (float) (Mth.atan2(-to.x, to.z) * Mth.RAD_TO_DEG);
        puppet.setYRot(yaw);
        puppet.setYBodyRot(yaw);
        puppet.setYHeadRot(yaw);
        if (to.horizontalDistance() > 1.6) puppet.move(MoverType.SELF, to.multiply(1, 0, 1).normalize().scale(0.22));
        if (life % 12 == 1 && to.length() < 2.8) {
            puppet.swing(InteractionHand.MAIN_HAND);
            strike(victim, 7, 0.4);
        }
    }

    private void sew() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (life % 4 == 0) {
            owner.heal(Skills.scale(owner, Move.SEW));
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.HAPPY_VILLAGER, owner.getX(), owner.getY() + 1, owner.getZ(), 3, 0.35, 0.5, 0.35, 0);
            }
            sound(SoundEvents.TRIPWIRE_CLICK_ON, 0.6F, 1.6F);
        }
        if (life >= SEW_TIME) {
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.HEART, owner.getX(), owner.getY() + 2.1, owner.getZ(), 6, 0.4, 0.2, 0.4, 0);
            }
            discard();
        }
    }

    /** La distance au centre de la cage (un dome). */
    private double fromCentre(LivingEntity e) {
        double dy = Math.max(0, e.getY() + e.getBbHeight() / 2 - origin.y);
        return Math.sqrt(e.position().subtract(origin).horizontalDistanceSqr() + dy * dy);
    }

    /** Torikago : on y entre pas, on n'en sort pas, et elle se resserre. */
    private void cage() {
        float zoom = Skills.scale(owner, Move.BIRDCAGE);
        float radius = Mth.lerp(Mth.clamp((life - 100F) / (CAGE_TIME - 140), 0, 1), CAGE_START * zoom, CAGE_END * zoom);
        setValue(radius);
        if (tickCount > 150) tickCount = 0;
        // ceux qui sont dedans au depart, et ceux qu'elle rattrape, sont pris
        for (LivingEntity e : foes(new AABB(origin, origin).inflate(radius, radius, radius))) {
            if (fromCentre(e) < radius - 0.6 && !trapped.contains(e)) trapped.add(e);
        }
        trapped.removeIf(e -> !e.isAlive() || e.level() != level() || e.position().distanceTo(origin) > CAGE_START * zoom * 3);
        for (LivingEntity e : trapped) {
            double distance = fromCentre(e);
            if (distance < radius - 0.6) continue;
            Vec3 inward = origin.subtract(e.position()).multiply(1, 0, 1).normalize();
            double back = distance - (radius - 1.2);
            e.teleportTo(e.getX() + inward.x * back, e.getY(), e.getZ() + inward.z * back);
            e.setDeltaMovement(inward.x * 0.4, Math.min(e.getDeltaMovement().y, 0), inward.z * 0.4);
            e.hurtMarked = true;
            if (life % 10 < 2 || distance > radius + 0.5) strike(e, 4, 0);
        }
        if (life >= CAGE_TIME) discard();
    }
}
