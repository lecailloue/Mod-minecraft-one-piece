package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Les lames de Mr. 1 (Supa Supa no Mi). */
public class SupaEntity extends PowerEntity {
    public enum Kind { CLAW, SPAR, SPIRAL, SPURT, DAISY, SPIDER }

    public static final int SPIDER_DURATION = 100;

    public SupaEntity(EntityType<? extends SupaEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    public static void use(Player owner, Kind kind) {
        SupaEntity blades = new SupaEntity(OnePieceMod.SUPA.get(), owner.level());
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 pos = kind == Kind.SPAR ? owner.position().add(flat).add(0, 1.1, 0) : owner.position();
        blades.init(owner, kind.ordinal(), pos, flat);
        owner.level().addFreshEntity(blades);
        SoundEvent sound = kind == Kind.SPIDER ? SoundEvents.ANVIL_PLACE : SoundEvents.PLAYER_ATTACK_SWEEP;
        owner.level().playSound(null, owner.blockPosition(), sound, SoundSource.PLAYERS, kind == Kind.SPIDER ? 0.5F : 1F, 1.5F);
    }

    /** Point situe devant le lanceur. */
    private Vec3 front(double distance) { return owner.position().add(direction.scale(distance)).add(0, 1.1, 0); }

    private void slash(Vec3 pos) {
        if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.SWEEP_ATTACK, pos.x, pos.y, pos.z, 2, 0.4, 0.3, 0.4, 0);
        level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.8F, 1.6F);
    }

    private void follow() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        face(direction);
    }

    private void push(double speed) {
        owner.setDeltaMovement(direction.x * speed, owner.getDeltaMovement().y, direction.z * speed);
        owner.hurtMarked = true;
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case CLAW -> {
                direction = Vec3.directionFromRotation(0, owner.getYRot());
                follow();
                if (age == 2) {
                    strikeBox(new AABB(front(1.8), front(1.8)).inflate(1.6, 1.2, 1.6), 9, 0.5);
                    slash(front(1.8));
                }
                if (age > 9) discard();
            }
            case SPAR -> {
                Vec3 next = position().add(direction.scale(0.65));
                setPos(next.x, next.y, next.z);
                strikeBox(new AABB(next, next).inflate(1.3, 1.4, 1.3), 14, 0.6);
                if (age % 3 == 0) slash(next);
                if (age > 11) discard();
            }
            case SPIRAL -> {
                direction = Vec3.directionFromRotation(0, owner.getYRot());
                follow();
                if (age % 5 == 0) {
                    hit.clear();
                    strikeBox(new AABB(front(1.7), front(1.7)).inflate(1.1, 1.1, 1.1), 3, 0.15);
                    level().playSound(null, blockPosition(), SoundEvents.GRINDSTONE_USE, SoundSource.PLAYERS, 0.5F, 1.8F);
                }
                if (age > 30) discard();
            }
            case SPURT -> {
                follow();
                push(0.95);
                strikeBox(owner.getBoundingBox().expandTowards(direction.scale(2.2)).inflate(0.9, 0.4, 0.9), 10, 0.8);
                if (level() instanceof ServerLevel server) {
                    server.sendParticles(ParticleTypes.CRIT, owner.getX(), owner.getY() + 0.1, owner.getZ(), 6, 0.2, 0.05, 0.2, 0.1);
                }
                if (age > 12) discard();
            }
            case DAISY -> {
                follow();
                if (age < 8) push(0.6);
                if (age == 8) {
                    Vec3 centre = front(2);
                    strikeBox(new AABB(centre, centre).inflate(2.2, 1.6, 2.2), 18, 1.5);
                    slash(centre);
                    if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.CRIT, centre.x, centre.y, centre.z, 60, 1, 1, 1, 0.5);
                    level().playSound(null, blockPosition(), SoundEvents.TRIDENT_HIT, SoundSource.PLAYERS, 1F, 0.8F);
                }
                if (age > 18) discard();
            }
            case SPIDER -> {
                direction = Vec3.directionFromRotation(0, owner.getYRot());
                follow();
                if (Powers.session(owner).spiderTicks <= 0 || age > SPIDER_DURATION) discard();
            }
        }
    }
}
