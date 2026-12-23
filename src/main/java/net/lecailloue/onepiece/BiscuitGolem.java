package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Le golem croustillant : cinq blocs de haut, 300 points de vie, six lames (modele biscuit_golem, voir tools/dragonconvert.py).
 * C'est un boss de l'ile des bonbons, et le soldat du fruit du biscuit : un seul, ou une armee un peu moins forte. Il a trois attaques, sur les
 * animations de Blockbench : la frappe multiple (trois coups puis un tournoiement), la parade et la charge.
 */
public class BiscuitGolem extends PathfinderMob implements OwnableEntity {
    public static final int NONE = 0, STRIKE = 1, PARRY = 2, CHARGE = 3;
    /** Duree des animations, en ticks ; la charge dure tant qu'il court. */
    public static final int STRIKE_TIME = 68, PARRY_TIME = 52, LIFE = 1200, ARMY = 4, ARMY_LIFE = 900;
    private static final int CHARGE_TIME = 48;

    /** Numero d'ordre * 4 + action : tout changement lance l'animation. */
    private static final EntityDataAccessor<Integer> ACTION = SynchedEntityData.defineId(BiscuitGolem.class, EntityDataSerializers.INT);

    private final ServerBossEvent bar = new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_6);
    private final Set<Integer> struck = new HashSet<>();
    private Player master;
    private float power = 1;
    private int age, timer, wait = 20, guard, rush = 40, sequence;
    private float line;
    /** Un soldat de l'armee : plus petit, un peu moins fort. */
    private boolean small;
    /** Apparu tout seul sur son ile : il ne reste pas dans la sauvegarde (voir StormLair). */
    public boolean wild;

    /** Cote client : l'action en cours et son debut, le chemin marche, et ce qui se fond d'une animation a l'autre. */
    public int action, actionStart = -999;
    public float walked, walkedO, pace, paceO, dash, dashO;

    public BiscuitGolem(EntityType<? extends BiscuitGolem> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        xpReward = 200;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 300)
                .add(Attributes.ARMOR, 8)
                .add(Attributes.ATTACK_DAMAGE, 6)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.STEP_HEIGHT, 1.5)
                .add(Attributes.FOLLOW_RANGE, 40);
    }

    /** Le fruit du biscuit : un soldat, le golem lui-meme ; ou une armee, quatre golems plus petits et un peu moins forts. */
    public static boolean summon(ServerPlayer owner, boolean army) {
        List<Vec3> spots = room(owner, army ? ARMY : 1, army);
        if (spots.isEmpty()) {
            owner.displayClientMessage(Component.translatable("onepiecemod.golem.noroom"), true);
            return false;
        }
        List<BiscuitGolem> soldiers = Powers.session(owner).soldiers;
        // ceux de la fois d'avant laissent la place
        for (BiscuitGolem old : soldiers) if (old.small == army && !old.isRemoved()) old.crumble();
        soldiers.removeIf(old -> old.isRemoved() || !old.isAlive());
        for (Vec3 at : spots) soldiers.add(raise(owner, at, army));
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.IRON_GOLEM_REPAIR, SoundSource.PLAYERS, 2, 0.6F);
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.ROOTED_DIRT_PLACE, SoundSource.PLAYERS, 1.5F, 0.6F);
        return true;
    }

    private static BiscuitGolem raise(ServerPlayer owner, Vec3 at, boolean small) {
        BiscuitGolem golem = new BiscuitGolem(OnePieceMod.BISCUIT_GOLEM.get(), owner.level());
        golem.master = owner;
        golem.small = small;
        golem.power = Skills.scale(owner, small ? Move.ARMY : Move.SOLDIER) * (small ? 0.6F : 1);
        golem.wait = 0;
        if (small) {
            golem.getAttribute(Attributes.SCALE).setBaseValue(0.8);
            golem.getAttribute(Attributes.MAX_HEALTH).setBaseValue(180);
            golem.setHealth(180);
        }
        golem.moveTo(at.x, at.y, at.z, owner.getYRot(), 0);
        golem.yBodyRot = golem.yHeadRot = owner.getYRot();
        owner.level().addFreshEntity(golem);
        golem.crumbs(small ? 50 : 120);
        return golem;
    }

    /** Les places libres autour du maitre, d'abord devant lui : assez de hauteur, et du sol juste dessous. */
    private static List<Vec3> room(ServerPlayer owner, int count, boolean small) {
        double half = small ? 1.05 : 1.3, high = small ? 4 : 5;
        List<Vec3> spots = new ArrayList<>();
        for (double far : new double[]{small ? 5.5 : 4, 7.5}) for (int i = 0; i < 12 && spots.size() < count; i++) {
            float turn = (i % 2 == 0 ? 1 : -1) * (small ? 19 + 38 * (i / 2) : 30 * ((i + 1) / 2));
            Vec3 at = owner.position().add(Vec3.directionFromRotation(0, owner.getYRot() + turn).scale(far));
            for (int up : new int[]{0, 1, -1, 2, -2}) {
                AABB box = new AABB(at.x - half, at.y + up + 0.05, at.z - half, at.x + half, at.y + up + high, at.z + half);
                if (!owner.level().noCollision(box) || owner.level().noCollision(box.move(0, -1.2, 0))) continue;
                Vec3 spot = at.add(0, up, 0);
                if (spots.stream().noneMatch(other -> other.distanceToSqr(spot) < 4.4)) spots.add(spot);
                break;
            }
        }
        return spots;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ACTION, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!ACTION.equals(key) || !level().isClientSide) return;
        action = entityData.get(ACTION) & 3;
        actionStart = tickCount;
    }

    @Override public UUID getOwnerUUID() { return master == null ? null : master.getUUID(); }

    @Override public LivingEntity getOwner() { return master; }

    @Override
    protected void registerGoals() {
        // sans maitre ni proie, il fait sa ronde
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7) {
            @Override public boolean canUse() { return master == null && getTarget() == null && kind() == NONE && super.canUse(); }

            @Override public boolean canContinueToUse() { return getTarget() == null && super.canContinueToUse(); }
        });
    }

    // ------------------------------------------------------------------ cerveau

    public int kind() { return entityData.get(ACTION) & 3; }

    /** Lance une action (aussi appele par les tests). */
    public void start(int kind) {
        entityData.set(ACTION, ++sequence * 4 + kind);
        timer = 0;
        struck.clear();
        getNavigation().stop();
        if (kind == CHARGE) {
            line = getTarget() == null ? yBodyRot : yawTo(getTarget().position());
            playSound(SoundEvents.RAVAGER_ROAR, 2, 0.8F);
        }
        if (kind == STRIKE) playSound(SoundEvents.RAVAGER_ATTACK, 1.5F, 0.6F);
    }

    private void rest(int ticks) {
        entityData.set(ACTION, ++sequence * 4);
        timer = 0;
        wait = ticks;
    }

    private float yawTo(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean prey(LivingEntity e) {
        if (e == null || e == this || !e.isAlive() || e.level() != level() || e.distanceToSqr(this) > 48 * 48) return false;
        if (master != null) return Moves.canHit(master, e);
        return !(e instanceof BiscuitGolem) && !(e instanceof Player player && (player.isCreative() || player.isSpectator()));
    }

    /** Ses lames ne touchent que ses ennemis : ni le betail, ni les amis de son maitre. */
    private boolean foe(LivingEntity e) {
        return prey(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || master != null && e instanceof Enemy);
    }

    private void choose() {
        if (!prey(getTarget())) setTarget(null);
        LivingEntity best = null;
        if (master != null) {
            for (LivingEntity e : new LivingEntity[]{master.getLastHurtByMob(), master.getLastHurtMob()}) if (best == null && prey(e) && e.distanceToSqr(this) < 28 * 28) best = e;
            if (best == null && getTarget() == null) best = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(18, 6, 18), e -> e instanceof Enemy && prey(e))
                    .stream().min(Comparator.comparingDouble(this::distanceToSqr)).orElse(null);
        } else if (getTarget() == null || !(getTarget() instanceof Player)) {
            best = level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(28, 12, 28), e -> prey(e) && hasLineOfSight(e))
                    .stream().min(Comparator.comparingDouble(this::distanceToSqr)).orElse(null);
        }
        if (best != null) setTarget(best);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (master != null && (!master.isAlive() || master.isRemoved() || master.level() != level() || Powers.fruit(master) != Fruit.BISU || ++age > (small ? ARMY_LIFE : LIFE))) {
            crumble();
            return;
        }
        if (wild && tickCount % 40 == 0 && level().getNearestPlayer(this, 140) == null) {
            discard();
            return;
        }
        bar.setProgress(getHealth() / getMaxHealth());
        // l'eau ramollit le biscuit
        if (isInWater() && tickCount % 20 == 0) hurt(damageSources().generic(), 6);
        if (tickCount % 10 == 0) choose();
        if (wait > 0) wait--;
        if (guard > 0) guard--;
        if (rush > 0) rush--;
        timer++;
        LivingEntity foe = getTarget();
        switch (kind()) {
            case STRIKE -> strike(foe);
            case PARRY -> {
                if (foe != null) face(yawTo(foe.position()), 6);
                if (timer >= PARRY_TIME) rest(6);
            }
            case CHARGE -> charge(foe);
            default -> hunt(foe);
        }
    }

    private void hunt(LivingEntity foe) {
        if (foe == null) {
            if (master == null) return;
            double far = distanceToSqr(master);
            if (far > 32 * 32) moveTo(master.getX(), master.getY(), master.getZ(), getYRot(), 0);
            else if (far > 49 && tickCount % 5 == 0) getNavigation().moveTo(master, 1.1);
            else if (far < 36) getNavigation().stop();
            return;
        }
        getLookControl().setLookAt(foe, 30, 30);
        double far = foe.position().subtract(position()).horizontalDistance() - foe.getBbWidth() / 2;
        if (far < 4 && wait == 0 && Math.abs(foe.getY() - getY()) < 5) start(STRIKE);
        else if (far > 7 && far < 24 && rush == 0 && wait == 0 && onGround() && hasLineOfSight(foe)) start(CHARGE);
        else if (far < 2.6) getNavigation().stop();
        else if (tickCount % 5 == 0) getNavigation().moveTo(foe, 1);
    }

    private void face(float yaw, float speed) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, speed));
        yBodyRot = yHeadRot = getYRot();
    }

    /** Trois coups devant, puis un tour complet, lames tendues. */
    private void strike(LivingEntity foe) {
        if (foe != null && timer < 30) face(yawTo(foe.position()), 9);
        Vec3 way = Vec3.directionFromRotation(0, getYRot());
        if (timer == 9 || timer == 17 || timer == 24) {
            setDeltaMovement(getDeltaMovement().add(way.scale(0.32)));
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.6F, 0.6F);
        }
        float hit = (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * power;
        if (timer == 13) slash(4.8, 45, hit, way, 0.35, 0.1);
        if (timer == 20) slash(5, 75, hit, way, 0.45, 0.1);
        if (timer == 27) slash(4.6, 50, hit * 1.35F, way, 0.4, 0.65);
        if (timer >= 34 && timer <= 50) {
            if (timer % 4 == 2) playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.8F, 0.75F);
            if (timer % 6 == 0) slash(4.6, 180, hit * 0.8F, null, 0.7, 0.2);
        }
        if (timer >= STRIKE_TIME) rest(16);
    }

    /** Un arc de cercle devant lui (ou tout autour : 180). */
    private void slash(double reach, float half, float damage, Vec3 way, double push, double up) {
        reach *= getScale();
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(reach, 1, reach), this::foe)) {
            Vec3 to = e.position().subtract(position()).multiply(1, 0, 1);
            double far = to.length() - e.getBbWidth() / 2;
            if (far > reach || far > 1 && half < 180 && Math.abs(Mth.wrapDegrees(yawTo(e.position()) - yBodyRot)) > half) continue;
            strikeOne(e, damage, way != null ? way : to.normalize(), push, up);
        }
        if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.SWEEP_ATTACK, getX(), getY() + 2.2, getZ(), 4, 2.4, 0.8, 2.4, 0);
    }

    private void strikeOne(LivingEntity e, float damage, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().mobAttack(this), damage)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    /** Il court droit devant, lames pointees, et ne tourne presque plus une fois lance. */
    private void charge(LivingEntity foe) {
        if (foe != null && timer < 12) line = Mth.approachDegrees(line, yawTo(foe.position()), 5);
        face(line, 14);
        if (timer < 5) return;
        Vec3 way = Vec3.directionFromRotation(0, line);
        setDeltaMovement(way.x * 0.46, getDeltaMovement().y, way.z * 0.46);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.5, 0, 0.5).expandTowards(way.scale(2.2)), this::foe)) {
            if (struck.add(e.getId())) strikeOne(e, (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * 1.6F * power, way, 1.3, 0.45);
        }
        if (timer % 4 == 0 && level() instanceof ServerLevel server) {
            playSound(SoundEvents.RAVAGER_STEP, 1.5F, 0.7F);
            BlockState under = getBlockStateOn();
            if (!under.isAir()) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, under), getX(), getY() + 0.2, getZ(), 20, 1.2, 0.1, 1.2, 0.1);
        }
        boolean missed = foe != null && timer > 14 && foe.position().subtract(position()).multiply(1, 0, 1).dot(way) < -4;
        if (timer > CHARGE_TIME || horizontalCollision && timer > 8 || missed || !struck.isEmpty() && timer > 20) {
            rush = 110;
            rest(14);
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        Entity from = source.getEntity();
        if (master != null && from == master) return false;
        if (!level().isClientSide && from != null && from != this && !source.is(DamageTypeTags.BYPASSES_ARMOR) && Math.abs(Mth.wrapDegrees(yawTo(from.position()) - yBodyRot)) < 80) {
            // de face, il leve parfois ses lames : le coup glisse et repousse celui qui l'a donne
            if (kind() == NONE && guard == 0 && random.nextFloat() < 0.35F) {
                start(PARRY);
                guard = 170;
            }
            if (kind() == PARRY && timer < 38) {
                amount *= 0.15F;
                playSound(SoundEvents.SHIELD_BLOCK, 1.5F, 0.7F);
                if (source.getDirectEntity() instanceof LivingEntity striker) striker.knockback(0.9, getX() - striker.getX(), getZ() - striker.getZ());
            }
        }
        boolean done = super.hurt(source, amount);
        if (done && !level().isClientSide) {
            crumbs(8);
            if (from instanceof LivingEntity striker && prey(striker) && getTarget() == null) setTarget(striker);
        }
        return done;
    }

    // ------------------------------------------------------------------ le reste

    private void crumbs(int amount) {
        if (level() instanceof ServerLevel server) server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(BiscuitGear.FRAGMENT.get())), getX(), getY() + 2.5, getZ(), amount, 1, 1.4, 1, 0.1);
    }

    /** L'invocation prend fin : il retombe en miettes. */
    public void crumble() {
        crumbs(140);
        level().playSound(null, blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, getSoundSource(), 2, 0.7F);
        discard();
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        crumbs(140);
        bar.setProgress(0);
        if (wild) net.lecailloue.onepiece.world.StormLair.fallen(server);
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        double step = Math.sqrt((getX() - xo) * (getX() - xo) + (getZ() - zo) * (getZ() - zo));
        walkedO = walked;
        walked += (float) step;
        paceO = pace;
        pace = Mth.clamp(pace + (step > 0.015 ? 0.2F : -0.2F), 0, 1);
        dashO = dash;
        dash = Mth.clamp(dash + (action == CHARGE ? 0.25F : -0.2F), 0, 1);
    }

    @Override public int getMaxHeadYRot() { return 50; }

    /** Les golems d'une armee s'ecartent les uns des autres ; le boss, lui, ne se pousse pas. */
    @Override public boolean isPushable() { return master != null; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override public boolean canBeLeashed() { return false; }

    @Override protected boolean shouldDropLoot() { return master == null; }

    @Override public boolean shouldDropExperience() { return master == null; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override public boolean shouldBeSaved() { return master == null && !wild && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (master == null && level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** Les lames et la cape depassent de la boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(5); }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ROOTED_DIRT_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }

    @Override public float getVoicePitch() { return 0.6F + random.nextFloat() * 0.1F; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) { playSound(SoundEvents.IRON_GOLEM_STEP, 1, 0.7F); }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        if (master == null) bar.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bar.removePlayer(player);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        bar.setName(getDisplayName());
    }
}
