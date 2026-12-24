package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.FishingHook;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Les tenebres (fruit de Barbe Noire). */
public class YamiEntity extends PowerEntity {
    public enum Kind { VORTEX, HOLE, SHIELD, BURST, FIST }

    public static final double HOLE_RADIUS = 8;
    public static final int MAX_CHARGE = 20;
    /** De fines poussieres violettes : les gros nuages d'encre cachaient les modeles. */
    private static final net.minecraft.core.particles.DustParticleOptions DUST = new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(0.32F, 0.1F, 0.52F), 0.9F);

    private LivingEntity target;

    public YamiEntity(EntityType<? extends YamiEntity> type, Level level) { super(type, level); }

    private static YamiEntity create(Player owner, Kind kind, Vec3 pos) {
        YamiEntity yami = new YamiEntity(OnePieceMod.YAMI.get(), owner.level());
        yami.init(owner, kind.ordinal(), pos, Vec3.directionFromRotation(0, owner.getYRot()));
        return yami;
    }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** Kurouzu : aspire la cible jusqu'a la main et annule ses pouvoirs. */
    public static void vortex(Player owner, LivingEntity target) {
        YamiEntity yami = create(owner, Kind.VORTEX, owner.position().add(0, 1.2, 0));
        yami.target = target;
        yami.setAux(target.getId());
        owner.level().addFreshEntity(yami);
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.WARDEN_SONIC_CHARGE, SoundSource.PLAYERS, 1F, 1.4F);
    }

    /** Black Hole : les tenebres s'etalent au sol, engloutissent et ecrasent. */
    public static void hole(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.HOLE, owner.position()));
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.PORTAL_TRIGGER, SoundSource.PLAYERS, 0.6F, 0.6F);
    }

    /** Absorption : pendant 5 secondes, les projectiles sont avales. */
    public static void shield(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.SHIELD, owner.position()));
    }

    /** Liberation : tout ce qui a ete avale est recrache d'un coup. */
    public static void liberation(ServerPlayer owner) {
        Powers.Session session = Powers.session(owner);
        int charge = session.charge;
        session.charge = 0;
        YamiEntity burst = create(owner, Kind.BURST, owner.position().add(0, 1, 0));
        burst.setAux(14 + charge * 2);
        owner.level().addFreshEntity(burst);
        for (LivingEntity target : owner.level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(10))) {
            if (!Moves.canHit(owner, target) || target.distanceTo(owner) > 10) continue;
            burst.direction = target.position().subtract(owner.position()).normalize();
            burst.strike(target, 8 + charge, 1.8);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1F, 0.6F);
    }

    /** Poing des tenebres : un coup au corps a corps qui coupe les pouvoirs. */
    public static void fist(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.FIST, owner.position().add(0, 1.2, 0)));
    }

    private void particles(net.minecraft.core.particles.ParticleOptions type, Vec3 pos, int count, double spread) {
        if (level() instanceof ServerLevel server) server.sendParticles(type, pos.x, pos.y, pos.z, count, spread, spread * 0.3, spread, 0.02);
    }

    private void swallow() {
        Powers.Session session = Powers.session(owner);
        if (session.charge >= MAX_CHARGE) return;
        session.charge++;
        if (owner instanceof ServerPlayer player) {
            player.displayClientMessage(Component.translatable("onepiecemod.charge", session.charge, MAX_CHARGE), true);
        }
    }

    /** Avale les projectiles en vol (jamais les tridents, pour ne rien faire perdre). */
    private void absorbProjectiles(AABB box) {
        for (Projectile projectile : level().getEntitiesOfClass(Projectile.class, box)) {
            if (projectile.getOwner() == owner || projectile instanceof ThrownTrident || projectile instanceof FishingHook) continue;
            if (projectile.getDeltaMovement().lengthSqr() < 0.04) continue;
            particles(DUST, projectile.position(), 6, 0.2);
            projectile.discard();
            swallow();
        }
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case VORTEX -> pull();
            case HOLE -> crush();
            case SHIELD -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                absorbProjectiles(owner.getBoundingBox().inflate(4));
                if (age > 100) discard();
            }
            case BURST -> {
                if (age > 16) discard();
            }
            case FIST -> punch();
        }
    }

    private void pull() {
        if (target == null || !target.isAlive() || age > 40) {
            discard();
            return;
        }
        setPos(owner.getX(), owner.getY() + 1.2, owner.getZ());
        Vec3 goal = owner.position().add(Vec3.directionFromRotation(0, owner.getYRot()).scale(1.8));
        Vec3 way = goal.subtract(target.position());
        // les tres gros monstres ne bougent pas, mais perdent quand meme leurs forces
        if (way.length() > 1.0 && target.getMaxHealth() <= 100 && age < 25) {
            Vec3 step = way.length() > 1.4 ? way.normalize().scale(1.4) : way;
            if (level().noCollision(target, target.getBoundingBox().move(step))) {
                target.teleportTo(target.getX() + step.x, target.getY() + step.y, target.getZ() + step.z);
            } else {
                target.teleportTo(target.getX(), target.getY() + 1, target.getZ());
            }
            target.setDeltaMovement(Vec3.ZERO);
            target.fallDistance = 0;
            particles(DUST, target.position().add(0, 1, 0), 3, 0.3);
            return;
        }
        direction = Vec3.directionFromRotation(0, owner.getYRot());
        strike(target, 8, 0);
        Powers.seal(target, 160);
        level().playSound(null, target.blockPosition(), SoundEvents.WARDEN_ATTACK_IMPACT, SoundSource.PLAYERS, 1F, 0.8F);
        discard();
    }

    private void crush() {
        double radius = Math.min(HOLE_RADIUS, 1.5 + age * 0.35);
        AABB area = new AABB(getX() - radius, getY() - 2, getZ() - radius, getX() + radius, getY() + 3, getZ() + radius);
        absorbProjectiles(area);
        for (LivingEntity enemy : level().getEntitiesOfClass(LivingEntity.class, area)) {
            Vec3 to = position().subtract(enemy.position()).multiply(1, 0, 1);
            if (!Moves.canHit(owner, enemy) || to.length() > radius) continue;
            if (hit.add(enemy.getId())) swallow();
            enemy.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 4, false, false), owner);
            if (to.length() > 1.5 && enemy.getMaxHealth() <= 100) {
                enemy.setDeltaMovement(enemy.getDeltaMovement().add(to.normalize().scale(0.08)));
                enemy.hurtMarked = true;
            }
            direction = Vec3.ZERO;
            if (age % 20 == 0) strike(enemy, age >= 100 ? 8 : 3, 0);
        }
        if (age % 3 == 0) particles(DUST, position().add(0, 0.3, 0), 6, radius * 0.45);
        if (age >= 100) discard();
    }

    private void punch() {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 front = owner.position().add(flat.scale(2)).add(0, 1.2, 0);
        setPos(front.x, front.y, front.z);
        if (age == 5) {
            direction = flat;
            for (LivingEntity enemy : level().getEntitiesOfClass(LivingEntity.class, new AABB(front, front).inflate(1.6, 1.4, 1.6))) {
                if (!Moves.canHit(owner, enemy)) continue;
                strike(enemy, 12, 1.4);
                Powers.seal(enemy, 100);
            }
            particles(DUST, front, 12, 0.7);
            level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1F, 0.5F);
        }
        if (age > 9) discard();
    }
}
