package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Des bras qui eclosent (fruit de Robin). */
public class HanaEntity extends PowerEntity {
    /** GRAB, CLUTCH et SLAP poussent sur une cible ; FIELD sort du sol ; GIANT est le bras geant. */
    public enum Kind { GRAB, CLUTCH, SLAP, FIELD, GIANT }

    private LivingEntity target;
    private boolean leader;

    public HanaEntity(EntityType<? extends HanaEntity> type, Level level) { super(type, level); }

    private static HanaEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        HanaEntity hana = new HanaEntity(OnePieceMod.HANA.get(), owner.level());
        hana.init(owner, kind.ordinal(), pos, direction);
        petals(owner.level(), pos.add(0, 1, 0), 15);
        return hana;
    }

    private static void petals(Level level, Vec3 pos, int count) {
        if (level instanceof ServerLevel server) server.sendParticles(ParticleTypes.CHERRY_LEAVES, pos.x, pos.y, pos.z, count, 0.5, 0.6, 0.5, 0.02);
    }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** Des bras poussent sur la cible visee. */
    public static void onTarget(Player owner, Kind kind, LivingEntity target) {
        HanaEntity hana = create(owner, kind, target.position(), Vec3.directionFromRotation(0, owner.getYRot()));
        hana.target = target;
        hana.setAux(target.getId());
        owner.level().addFreshEntity(hana);
    }

    /** Cien Fleur : un champ de bras tout autour. */
    public static void field(Player owner) {
        for (int i = 0; i < 16; i++) {
            double angle = i * 2.39996;            // angle d'or : bras bien repartis
            double radius = 2 + 5.0 * i / 16.0;
            Vec3 pos = owner.position().add(Math.cos(angle) * radius, 0, Math.sin(angle) * radius);
            Vec3 outward = new Vec3(Math.cos(angle), 0, Math.sin(angle));
            HanaEntity arm = create(owner, Kind.FIELD, pos, outward);
            arm.leader = i == 0;
            owner.level().addFreshEntity(arm);
        }
    }

    /** Gigantesco Mano : un bras geant s'abat sur la cible. */
    public static void giant(Player owner, LivingEntity target) {
        Vec3 flat = target.position().subtract(owner.position()).multiply(1, 0, 1).normalize();
        HanaEntity hana = create(owner, Kind.GIANT, target.position().subtract(flat.scale(3)), flat);
        hana.target = target;
        owner.level().addFreshEntity(hana);
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case GRAB -> {
                if (!follow(80)) return;
                hold();
                if (age == 5) strike(target, 3, 0);
            }
            case CLUTCH -> {
                if (!follow(34)) return;
                hold();
                if (age == 24) {
                    strike(target, 16, 0);
                    level().playSound(null, blockPosition(), SoundEvents.SKELETON_HURT, SoundSource.PLAYERS, 1F, 0.6F);
                    petals(level(), target.position().add(0, 1, 0), 40);
                }
            }
            case SLAP -> {
                if (!follow(32)) return;
                if (age % 5 == 1 && age > 5) {
                    strike(target, 3, 0);
                    level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_WEAK, SoundSource.PLAYERS, 1F, 1.4F);
                }
            }
            case FIELD -> {
                if (leader && age == 10) {
                    for (LivingEntity enemy : level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(8))) {
                        if (!Moves.canHit(owner, enemy) || enemy.distanceTo(owner) > 8) continue;
                        strike(enemy, 7, 0);
                        enemy.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 6), owner);
                    }
                }
                if (age > 40) discard();
            }
            case GIANT -> {
                if (age == 18) {
                    Vec3 spot = target.position();
                    strikeBox(new AABB(spot, spot).inflate(3, 2, 3), 20, 1.0);
                    if (level() instanceof ServerLevel server) {
                        server.sendParticles(ParticleTypes.EXPLOSION, spot.x, spot.y + 0.3, spot.z, 3, 1, 0.2, 1, 0);
                    }
                    level().playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.7F, 1.2F);
                }
                if (age > 30) discard();
            }
        }
    }

    /** Reste sur la cible ; faux quand la technique est terminee. */
    private boolean follow(int duration) {
        if (target == null || !target.isAlive() || age > duration) {
            discard();
            return false;
        }
        setPos(target.getX(), target.getY(), target.getZ());
        return true;
    }

    private void hold() {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 6, false, false), owner);
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 5, 1, false, false), owner);
        target.setDeltaMovement(0, Math.min(0, target.getDeltaMovement().y), 0);
        target.hurtMarked = true;
    }
}
