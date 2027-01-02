package net.lecailloue.onepiece;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;

import java.util.UUID;

/**
 * Un pirate sans pavillon : un habitant qui a mal tourne. Le sabreur, la lame (vive et legere), la brute (lente et lourde). Ce sont les missions de Momijima (world/Quetes) qui les font debarquer ; ils
 * repartent quand la mission est finie, ou quand celui qui les cherchait s'en va.
 */
public class Pirate extends Habitant implements Enemy {
    public static final int SABREUR = 0, LAME = 1, BRUTE = 2;

    /** Qui les cherche, et pour quelle mission. */
    public UUID cherche;
    public String mission = "";
    private boolean crie;

    public Pirate(EntityType<? extends Pirate> type, Level level) {
        super(type, level);
        xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 34).add(Attributes.MOVEMENT_SPEED, 0.29).add(Attributes.FOLLOW_RANGE, 28).add(Attributes.ATTACK_DAMAGE, 5).add(Attributes.ATTACK_KNOCKBACK, 0.3);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new MeleeAttackGoal(this, 1, true));
        goalSelector.addGoal(4, new MoveTowardsRestrictionGoal(this, 0.8));
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7));
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 12));
        goalSelector.addGoal(7, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers());
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** 0 sabreur, 1 lame, 2 brute. */
    public void genre(int g) {
        devient(Habitant.GENS + g);
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(g == BRUTE ? 58 : g == LAME ? 26 : 34);
        getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(g == BRUTE ? 8 : g == LAME ? 4 : 5);
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(g == BRUTE ? 0.25 : g == LAME ? 0.34 : 0.29);
        getAttribute(Attributes.ATTACK_KNOCKBACK).setBaseValue(g == BRUTE ? 1.3 : 0.3);
        getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(g == BRUTE ? 0.7 : 0);
        setHealth(getMaxHealth());
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType type, SpawnGroupData data) {
        if (metier() < Habitant.GENS) genre(random.nextInt(3));
        return super.finalizeSpawn(level, difficulty, type, data);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) { return InteractionResult.PASS; }

    @Override
    public void aiStep() {
        updateSwingTime();
        super.aiStep();
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        LivingEntity foe = getTarget();
        if (!crie && foe instanceof Player p && distanceToSqr(p) < 14 * 14) {
            crie = true;
            if (random.nextInt(3) != 0) p.sendSystemMessage(Component.literal("<").append(getDisplayName()).append("> ").append(Component.translatable("onepiecemod.habitant." + nom() + "." + random.nextInt(3))));
        }
        if (cherche != null && tickCount % 40 == 0) {   // celui qui les cherchait est parti : eux aussi
            Player p = level().getPlayerByUUID(cherche);
            if (p == null || distanceToSqr(p) > 110 * 110) discard();
        }
    }

    @Override
    public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
        boolean fait = super.doHurtTarget(target);
        if (fait) playSound(metier() == Habitant.GENS + BRUTE ? SoundEvents.PLAYER_ATTACK_KNOCKBACK : SoundEvents.PLAYER_ATTACK_SWEEP, 0.8F, metier() == Habitant.GENS + LAME ? 1.4F : 0.9F);
        return fait;
    }

    @Override
    protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
        super.dropCustomDeathLoot(level, source, recentlyHit);
        spawnAtLocation(new ItemStack(OnePieceMod.BERRYS.get(0).get(), 1 + random.nextInt(3)));
        if (random.nextInt(metier() == Habitant.GENS + BRUTE ? 4 : 12) == 0) spawnAtLocation(new ItemStack(OnePieceMod.BERRYS.get(1).get()));
    }

    @Override
    public boolean shouldBeSaved() { return cherche == null && super.shouldBeSaved(); }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Genre", metier() - Habitant.GENS);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        float vie = getHealth();
        super.readAdditionalSaveData(tag);
        genre(Math.floorMod(tag.getInt("Genre"), 3));
        setHealth(tag.contains("Health") ? tag.getFloat("Health") : vie);
    }

    @Override
    public int getMaxFallDistance() { return 4; }

    /** Pour qui regarde : qui l'a envoye chercher. */
    public boolean pour(ServerPlayer p, String q) { return p.getUUID().equals(cherche) && mission.equals(q); }
}
