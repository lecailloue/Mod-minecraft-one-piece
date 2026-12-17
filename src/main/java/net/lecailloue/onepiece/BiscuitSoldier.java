package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;
import java.util.UUID;

/** Un soldat de biscuit : il suit son maitre et se bat pour lui. La pluie le ramollit, l'eau le dissout. */
public class BiscuitSoldier extends PathfinderMob implements OwnableEntity {
    public static final int LIFE = 900;

    private Player master;
    private int age;

    public BiscuitSoldier(EntityType<? extends BiscuitSoldier> type, Level level) { super(type, level); }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.ATTACK_DAMAGE, 8)
                .add(Attributes.ATTACK_KNOCKBACK, 0.8)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.7)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .add(Attributes.FOLLOW_RANGE, 24);
    }

    public static BiscuitSoldier summon(Player owner, double x, double y, double z) {
        BiscuitSoldier soldier = new BiscuitSoldier(OnePieceMod.SOLDIER.get(), owner.level());
        soldier.master = owner;
        soldier.moveTo(x, y, z, owner.getYRot(), 0);
        soldier.yBodyRot = soldier.yHeadRot = owner.getYRot();
        owner.level().addFreshEntity(soldier);
        soldier.crumbs(30);
        return soldier;
    }

    public Player master() { return master; }

    @Override
    public UUID getOwnerUUID() { return master == null ? null : master.getUUID(); }

    @Override
    public LivingEntity getOwner() { return master; }

    /** Ce que le soldat a le droit d'attaquer pour son maitre. */
    private boolean foe(LivingEntity target) {
        return target != null && master != null && target != this && Moves.canHit(master, target);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.15, true));
        goalSelector.addGoal(2, new FollowMaster());
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 8));
        goalSelector.addGoal(4, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) return;
        if (master == null || !master.isAlive() || master.isRemoved() || master.level() != level()
                || Powers.fruit(master) != Fruit.BISU || ++age > LIFE) {
            crumble();
            return;
        }
        // l'eau dissout le biscuit, la pluie le ramollit
        if (isInWater()) hurt(damageSources().generic(), 3);
        else if (age % 20 == 0 && level().isRainingAt(blockPosition())) hurt(damageSources().generic(), 2);
        if (getTarget() != null && !foe(getTarget())) setTarget(null);
        if (age % 10 == 0) chooseTarget();
    }

    /** D'abord ce que le maitre combat, sinon le monstre le plus proche. */
    private void chooseTarget() {
        LivingEntity wanted = master.getLastHurtByMob();
        if (!foe(wanted) || wanted.distanceToSqr(this) > 576) wanted = master.getLastHurtMob();
        if (!foe(wanted) || wanted.distanceToSqr(this) > 576) {
            if (getTarget() != null) return;
            List<LivingEntity> monsters = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(14, 5, 14),
                    target -> target instanceof Enemy && foe(target));
            wanted = monsters.stream().min(Comparator.comparingDouble(this::distanceToSqr)).orElse(null);
        }
        if (wanted != null) setTarget(wanted);
    }

    /** Retourne aupres du maitre quand il n'y a personne a combattre. */
    private final class FollowMaster extends Goal {
        FollowMaster() { setFlags(EnumSet.of(Flag.MOVE)); }

        @Override
        public boolean canUse() { return master != null && getTarget() == null && distanceToSqr(master) > 16; }

        @Override
        public void tick() {
            if (distanceToSqr(master) > 576) moveTo(master.getX(), master.getY(), master.getZ(), getYRot(), getXRot());
            else if (tickCount % 5 == 0) getNavigation().moveTo(master, 1.15);
        }

        @Override
        public void stop() { getNavigation().stop(); }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        // son maitre ne peut pas le casser par megarde
        if (master != null && source.getEntity() == master) return false;
        boolean done = super.hurt(source, amount);
        if (done && !level().isClientSide) crumbs(6);
        return done;
    }

    private void crumbs(int amount) {
        if (level() instanceof ServerLevel server) {
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COOKIE)),
                    getX(), getY() + 1.2, getZ(), amount, 0.35, 0.6, 0.35, 0.08);
        }
    }

    /** Il retombe en miettes. */
    public void crumble() {
        crumbs(50);
        level().playSound(null, blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, getSoundSource(), 1.2F, 1.4F);
        discard();
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!level().isClientSide) crumble();
    }

    @Override public boolean shouldDropExperience() { return false; }

    @Override protected boolean shouldDropLoot() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ROOTED_DIRT_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.ROOTED_DIRT_BREAK; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) { playSound(SoundEvents.ROOTED_DIRT_STEP, 0.6F, 0.8F); }
}
