package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** La gravite de Fujitora (Zushi Zushi no Mi). Aucune technique ne casse de bloc. */
public class ZushiEntity extends PowerEntity {
    public enum Kind { CRUSH, TIGER, LIFT, METEOR, ROCK }

    public static final double CRUSH_RADIUS = 4.5;
    public static final double LIFT_RADIUS = 8;
    public static final int METEOR_FALL = 30;
    public static final int ROCK_DURATION = 300;

    private final List<LivingEntity> lifted = new ArrayList<>();
    private Vec3 goal = Vec3.ZERO;

    public ZushiEntity(EntityType<? extends ZushiEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** L'endroit vise : la cible sous le viseur, sinon le sol regarde. */
    private static Vec3 aimPoint(Player owner) {
        LivingEntity target = Moves.aimedTarget(owner, 32);
        if (target != null) return target.position();
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle();
        HitResult hit = owner.level().clip(new ClipContext(eye, eye.add(look.scale(32)),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        Vec3 point = hit.getLocation().subtract(look.scale(0.1));
        BlockPos pos = BlockPos.containing(point);
        for (int i = 0; i < 32 && owner.level().getBlockState(pos.below()).getCollisionShape(owner.level(), pos.below()).isEmpty(); i++) {
            pos = pos.below();
        }
        return new Vec3(point.x, pos.getY(), point.z);
    }

    public static void use(Player owner, Kind kind) {
        ZushiEntity gravity = new ZushiEntity(OnePieceMod.ZUSHI.get(), owner.level());
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 pos = switch (kind) {
            case CRUSH -> aimPoint(owner);
            case TIGER -> owner.position().add(flat).add(0, 1, 0);
            case METEOR -> {
                gravity.goal = aimPoint(owner);
                // il arrive de haut, par-dessus l'epaule
                yield gravity.goal.subtract(flat.scale(8)).add(0, 26, 0);
            }
            default -> owner.position();
        };
        gravity.init(owner, kind.ordinal(), pos, flat);
        owner.level().addFreshEntity(gravity);
        switch (kind) {
            case CRUSH -> gravity.sound(SoundEvents.BEACON_DEACTIVATE, 1.5F, 0.5F);
            case TIGER -> gravity.sound(SoundEvents.WARDEN_SONIC_BOOM, 0.8F, 1.3F);
            case LIFT -> gravity.sound(SoundEvents.BEACON_ACTIVATE, 1F, 0.6F);
            case METEOR -> gravity.sound(SoundEvents.LIGHTNING_BOLT_THUNDER, 1F, 0.6F);
            case ROCK -> gravity.sound(SoundEvents.STONE_BREAK, 1F, 0.6F);
        }
    }

    private void sound(net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        level().playSound(null, blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private List<LivingEntity> enemies(Vec3 centre, double radius, double height) {
        AABB box = new AABB(centre.x - radius, centre.y - 2, centre.z - radius, centre.x + radius, centre.y + height, centre.z + radius);
        return level().getEntitiesOfClass(LivingEntity.class, box,
                e -> Moves.canHit(owner, e) && e.position().subtract(centre).horizontalDistance() <= radius);
    }

    /** Deplace une cible sans la faire entrer dans un bloc ; les tres gros monstres restent en place. */
    private boolean move(LivingEntity target, double dy) {
        if (target.getMaxHealth() > 100 || !level().noCollision(target, target.getBoundingBox().move(0, dy, 0))) return false;
        target.teleportTo(target.getX(), target.getY() + dy, target.getZ());
        target.setDeltaMovement(Vec3.ZERO);
        target.fallDistance = 0;
        return true;
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case CRUSH -> crush();
            case TIGER -> tiger();
            case LIFT -> lift();
            case METEOR -> meteor();
            case ROCK -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                if (Powers.session(owner).rockTicks <= 0) discard();
                // le rocher dure plus longtemps que la limite commune
                else if (tickCount > 190) tickCount = 0;
            }
        }
    }

    /** Jigoku Tabi : tout ce qui est dans la zone est plaque au sol. */
    private void crush() {
        for (LivingEntity enemy : enemies(position(), CRUSH_RADIUS, 8)) {
            enemy.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 6, false, false), owner);
            enemy.setDeltaMovement(0, -1.2, 0);
            enemy.hurtMarked = true;
            if (age % 10 == 0) strike(enemy, 4, 0);
        }
        if (age % 4 == 0 && level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX(), getY() + 0.1, getZ(), 6, 2.5, 0, 2.5, 0.01);
        }
        if (age >= 60) discard();
    }

    /** Moko : une vague de gravite a l'horizontale qui balaie tout. */
    private void tiger() {
        Vec3 next = position().add(direction.scale(1.1));
        setPos(next.x, next.y, next.z);
        strikeBox(new AABB(next, next).inflate(2.4, 1.6, 2.4), 14, 3);
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, next.x, next.y, next.z, 2, 1.2, 0.3, 1.2, 0);
        }
        if (age > 14) discard();
    }

    /** Les ennemis s'envolent, puis retombent d'un coup. */
    private void lift() {
        if (age == 1) lifted.addAll(enemies(position(), LIFT_RADIUS, 4));
        lifted.removeIf(e -> !e.isAlive() || e.level() != level());
        for (LivingEntity enemy : lifted) {
            if (age <= 25) {
                move(enemy, 0.2);
            } else if (age <= 32) {
                for (int i = 0; i < 3; i++) if (!move(enemy, -0.5)) break;
            }
        }
        if (age == 33) {
            for (LivingEntity enemy : lifted) {
                strike(enemy, 12, 0);
                if (level() instanceof ServerLevel server) {
                    server.sendParticles(ParticleTypes.EXPLOSION, enemy.getX(), enemy.getY() + 0.3, enemy.getZ(), 2, 0.5, 0.1, 0.5, 0);
                }
            }
            sound(SoundEvents.ANVIL_LAND, 0.8F, 0.5F);
        }
        if (age > 36) discard();
    }

    /** Un meteore arrache au ciel. Il blesse, mais ne creuse pas. */
    private void meteor() {
        if (age <= METEOR_FALL) {
            Vec3 next = origin.lerp(goal, (double) age / METEOR_FALL);
            setPos(next.x, next.y, next.z);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.FLAME, next.x, next.y + 1, next.z, 8, 0.8, 0.8, 0.8, 0.02);
                server.sendParticles(ParticleTypes.LARGE_SMOKE, next.x, next.y + 1.5, next.z, 4, 0.8, 0.8, 0.8, 0.01);
            }
        }
        if (age == METEOR_FALL) {
            for (LivingEntity enemy : enemies(goal, 6, 5)) {
                double distance = enemy.position().distanceTo(goal);
                strike(enemy, distance < 3 ? 30 : 18, 1.6);
            }
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.EXPLOSION_EMITTER, goal.x, goal.y + 1, goal.z, 1, 0, 0, 0, 0);
                server.sendParticles(ParticleTypes.LAVA, goal.x, goal.y + 0.5, goal.z, 40, 2.5, 0.2, 2.5, 0);
            }
            sound(SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.5F);
        }
        if (age > METEOR_FALL + 8) discard();
    }
}
