package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;
import java.util.UUID;

/** Un soldat de neige de Monet : il suit sa maitresse et se bat pour elle. Trois au plus ; le feu le fait fondre. */
public class SnowSoldier extends PathfinderMob implements OwnableEntity {
    public static final int LIFE = 3600, MAX = 3;
    /** L'equipement, en bits. */
    public static final int SWORD = 1, SHIELD = 2, ARMOR = 4;
    private static final EntityDataAccessor<Integer> GEAR = SynchedEntityData.defineId(SnowSoldier.class, EntityDataSerializers.INT);
    private static final net.minecraft.resources.ResourceLocation EDGE = OnePieceMod.id("soldier_edge");
    private static final net.minecraft.resources.ResourceLocation PLATE = OnePieceMod.id("soldier_plate");
    private static final net.minecraft.resources.ResourceLocation PLATE_LIFE = OnePieceMod.id("soldier_plate_life");

    private Player master;
    private int age;

    public SnowSoldier(EntityType<? extends SnowSoldier> type, Level level) { super(type, level); }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 30)
                .add(Attributes.ARMOR, 2)
                .add(Attributes.ATTACK_DAMAGE, 5)
                .add(Attributes.ATTACK_KNOCKBACK, 0.5)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .add(Attributes.FOLLOW_RANGE, 24);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GEAR, 0);
    }

    public int gear() { return entityData.get(GEAR); }

    /** Lui donne de l'equipement de neige : arme (plus de degats), bouclier (moins de coups), armure (plus solide). */
    public void give(int mask) {
        int added = mask & ~gear();
        if (added == 0) return;
        entityData.set(GEAR, gear() | mask);
        if ((added & SWORD) != 0) put(getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(EDGE, 6, AttributeModifier.Operation.ADD_VALUE));
        if ((added & ARMOR) != 0) {
            put(getAttribute(Attributes.ARMOR), new AttributeModifier(PLATE, 10, AttributeModifier.Operation.ADD_VALUE));
            put(getAttribute(Attributes.MAX_HEALTH), new AttributeModifier(PLATE_LIFE, 20, AttributeModifier.Operation.ADD_VALUE));
            heal(20);
        }
        flakes(30);
        playSound(SoundEvents.SNOW_PLACE, 1.2F, 0.8F);
    }

    private static void put(AttributeInstance attribute, AttributeModifier modifier) {
        if (attribute != null) attribute.addOrUpdateTransientModifier(modifier);
    }

    /** Appelle les soldats : un seul, ou tous ceux qui manquent. Ils sortent de la neige devant elle. */
    public static boolean summon(ServerPlayer player, boolean all) {
        Powers.Session s = Powers.session(player);
        s.snowmen.removeIf(man -> man.isRemoved() || !man.isAlive());
        if (!YukiEntity.hasSnow(player, 12)) {
            player.displayClientMessage(Component.translatable("onepiecemod.snow.need"), true);
            return false;
        }
        int room = MAX - s.snowmen.size();
        if (room <= 0) {
            player.displayClientMessage(Component.translatable("onepiecemod.snow.max"), true);
            return false;
        }
        int count = all ? room : 1;
        for (int i = 0; i < count; i++) {
            float yaw = player.getYRot() + (count == 1 ? 0 : (i - (count - 1) / 2F) * 50);
            Vec3 way = Vec3.directionFromRotation(0, yaw);
            Vec3 at = player.position().add(way.scale(2.6));
            AABB space = new AABB(at.x - 0.5, at.y, at.z - 0.5, at.x + 0.5, at.y + 2.4, at.z + 0.5);
            // pas de place devant : il nait aux cotes de sa maitresse
            if (!player.level().noCollision(space)) at = player.position();
            SnowSoldier man = new SnowSoldier(OnePieceMod.SNOWMAN.get(), player.level());
            man.master = player;
            man.moveTo(at.x, at.y, at.z, player.getYRot(), 0);
            man.yBodyRot = man.yHeadRot = player.getYRot();
            player.level().addFreshEntity(man);
            man.flakes(40);
            s.snowmen.add(man);
        }
        player.level().playSound(null, player.blockPosition(), SoundEvents.SNOW_PLACE, SoundSource.PLAYERS, 1.6F, 0.6F);
        player.level().playSound(null, player.blockPosition(), SoundEvents.SNOW_GOLEM_AMBIENT, SoundSource.PLAYERS, 1.2F, 0.6F);
        return true;
    }

    public Player master() { return master; }

    @Override
    public UUID getOwnerUUID() { return master == null ? null : master.getUUID(); }

    @Override
    public LivingEntity getOwner() { return master; }

    /** Ce que le soldat a le droit d'attaquer pour sa maitresse. */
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
                || Powers.fruit(master) != Fruit.YUKI || ++age > LIFE) {
            melt();
            return;
        }
        // la chaleur le ronge
        if (age % 20 == 0 && (isOnFire() || isInLava())) hurt(damageSources().onFire(), 2);
        if (getTarget() != null && !foe(getTarget())) setTarget(null);
        if (age % 10 == 0) chooseTarget();
    }

    /** Sans cela, le geste du coup ne se joue pas (seuls les monstres du jeu le font d'eux-memes). */
    @Override
    public void aiStep() {
        super.aiStep();
        updateSwingTime();
    }

    /** D'abord ce que la maitresse combat, sinon le monstre le plus proche. */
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

    /** Retourne aupres de sa maitresse quand il n'y a personne a combattre. */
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
        // sa maitresse ne peut pas le casser par megarde
        if (master != null && source.getEntity() == master) return false;
        if ((gear() & SHIELD) != 0) {
            // le bouclier arrete les projectiles et adoucit les coups
            if (source.getDirectEntity() instanceof Projectile) return false;
            amount *= 0.55F;
        }
        // la neige fond
        if (source.is(DamageTypeTags.IS_FIRE)) amount *= 3;
        boolean done = super.hurt(source, amount);
        if (done && !level().isClientSide) flakes(6);
        return done;
    }

    private void flakes(int amount) {
        if (level() instanceof ServerLevel server) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()),
                    getX(), getY() + 1.1, getZ(), amount, 0.35, 0.6, 0.35, 0.08);
            server.sendParticles(ParticleTypes.SNOWFLAKE, getX(), getY() + 1.1, getZ(), amount / 2, 0.35, 0.6, 0.35, 0.03);
        }
    }

    /** Il retombe en neige. */
    public void melt() {
        flakes(50);
        level().playSound(null, blockPosition(), SoundEvents.SNOW_BREAK, getSoundSource(), 1.2F, 0.8F);
        discard();
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!level().isClientSide) melt();
    }

    @Override public boolean shouldDropExperience() { return false; }

    @Override protected boolean shouldDropLoot() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.SNOW_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.SNOW_BREAK; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) { playSound(SoundEvents.SNOW_STEP, 0.6F, 0.8F); }
}
