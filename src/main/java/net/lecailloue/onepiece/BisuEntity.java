package net.lecailloue.onepiece;

import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Les attaques du Bisu Bisu no Mi : disques de biscuit et epee bretzel. */
public class BisuEntity extends PowerEntity {
    public enum Kind { DISC, PRETZEL }

    public static final int PRETZEL_TIME = 12;
    public static final double PRETZEL_RANGE = 8;

    private int life;

    public BisuEntity(EntityType<? extends BisuEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static BisuEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        BisuEntity biscuit = new BisuEntity(OnePieceMod.BISU.get(), owner.level());
        biscuit.init(owner, kind.ordinal(), pos, direction);
        return biscuit;
    }

    /** Trois grands biscuits durs comme le fer, lances en eventail. */
    public static void discs(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        Vec3 from = owner.getEyePosition().add(look.scale(0.8)).add(0, -0.4, 0);
        for (int i = -1; i <= 1; i++) {
            BisuEntity disc = create(owner, Kind.DISC, from.add(side.scale(i * 0.6)), look.add(side.scale(i * 0.12)));
            disc.setAux(i);
            owner.level().addFreshEntity(disc);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.TRIDENT_THROW.value(), SoundSource.PLAYERS, 1F, 1.4F);
    }

    /** Roll Pretzel : une charge, l'epee torsadee en avant, qui tourne sur elle-meme. */
    public static void pretzel(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 from = owner.position();
        double reach = 0;
        for (double step = 0.5; step <= PRETZEL_RANGE; step += 0.5) {
            if (!owner.level().noCollision(owner, owner.getBoundingBox().move(flat.scale(step)).deflate(0.05))) break;
            reach = step;
        }
        Vec3 to = from.add(flat.scale(reach));
        BisuEntity sword = create(owner, Kind.PRETZEL, from.add(0, 1.1, 0), flat);
        sword.setValue((float) reach);
        owner.level().addFreshEntity(sword);
        for (LivingEntity target : owner.level().getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(3, 2, 3))) {
            if (!Moves.canHit(owner, target)) continue;
            // la pointe porte encore deux blocs devant l'arrivee
            double along = Math.max(0, Math.min(reach + 2.5, target.position().subtract(from).dot(flat)));
            Vec3 nearest = from.add(flat.scale(along));
            if (target.position().subtract(nearest).horizontalDistance() < 1.3 + target.getBbWidth() / 2
                    && Math.abs(target.getY() - from.y) < 2.5) sword.strike(target, 20, 1.8);
        }
        owner.teleportTo(to.x, to.y, to.z);
        sword.sound(SoundEvents.TRIDENT_RIPTIDE_2.value(), 1.2F, 0.9F);
    }

    private void sound(SoundEvent sound, float volume, float pitch) {
        level().playSound(null, getX(), getY(), getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private void crumbs() {
        if (level() instanceof ServerLevel server) {
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COOKIE)),
                    getX(), getY(), getZ(), 24, 0.25, 0.25, 0.25, 0.12);
        }
        sound(SoundEvents.ROOTED_DIRT_BREAK, 1F, 1.5F);
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case DISC -> fly();
            case PRETZEL -> {
                setPos(owner.getX(), owner.getY() + 1.1, owner.getZ());
                if (life > PRETZEL_TIME) discard();
            }
        }
    }

    private void fly() {
        if (life > 30) {
            crumbs();
            discard();
            return;
        }
        Vec3 next = position().add(direction.scale(1.1));
        setPos(next.x, next.y, next.z);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.45))) {
            if (!Moves.canHit(owner, target)) continue;
            strike(target, 8, 0.8);
            crumbs();
            discard();
            return;
        }
        if (!level().getBlockState(blockPosition()).getCollisionShape(level(), blockPosition()).isEmpty()) {
            crumbs();
            discard();
        }
    }
}
