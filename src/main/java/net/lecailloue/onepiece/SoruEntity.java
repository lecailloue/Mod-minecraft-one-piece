package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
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
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.FishingHook;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Un homie : un bloc qui a recu une ame (Soru Soru no Mi). */
public class SoruEntity extends PowerEntity {
    public enum Soul {
        PROMETHEUS("prometheus"), ZEUS("zeus"), NAPOLEON("napoleon"), GUARDIAN("guardian");

        public final String key;

        Soul(String key) { this.key = key; }
    }

    /** Nombre d'ames que Big Mom peut donner en meme temps. */
    public static final int MAX_SOULS = 2;

    private static final EntityDataAccessor<BlockState> BLOCK =
            SynchedEntityData.defineId(SoruEntity.class, EntityDataSerializers.BLOCK_STATE);

    private int slot;
    /** Vrai si le bloc a ete retire du monde : il faudra le rendre. */
    private boolean taken;
    private BlockPos home = BlockPos.ZERO;
    private int recharge, attackAge;
    private LivingEntity victim;
    /** Vu du client : quand et ou son dernier coup a porte, et la taille de sa cible. */
    public int struck = -100;
    public Vec3 where = Vec3.ZERO;
    public float tall;
    private float seen;

    public SoruEntity(EntityType<? extends SoruEntity> type, Level level) { super(type, level); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(BLOCK, Blocks.STONE.defaultBlockState());
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        net.minecraft.world.entity.Entity target = aux() == 0 ? null : level().getEntity(aux());
        if (target != null) {
            where = target.position();
            tall = target.getBbHeight();
        }
        if (value() == seen) return;
        // de loin, la valeur retombe a zero quand le coup part ; de pres, elle change a chaque coup
        if (value() == 0 || soul() == Soul.NAPOLEON || soul() == Soul.GUARDIAN) struck = tickCount;
        seen = value();
    }

    public Soul soul() { return Soul.values()[kindId()]; }

    public BlockState block() { return entityData.get(BLOCK); }

    public BlockTrait trait() { return BlockTrait.of(block()); }

    // ------------------------------------------------------------ donner et reprendre une ame

    /** Le bloc regarde, a 16 blocs au plus, ou null. */
    public static BlockHitResult aimedBlock(Player owner) {
        Vec3 eye = owner.getEyePosition();
        BlockHitResult hit = owner.level().clip(new ClipContext(eye, eye.add(owner.getLookAngle().scale(16)),
                ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, owner));
        return hit.getType() == HitResult.Type.MISS ? null : hit;
    }

    public static void infuse(ServerPlayer owner, Soul soul, BlockHitResult hit) {
        ServerLevel level = owner.serverLevel();
        BlockPos pos = hit.getBlockPos();
        BlockState state = level.getBlockState(pos);
        List<SoruEntity> homies = Powers.session(owner).homies;
        homies.removeIf(SoruEntity::isRemoved);
        // la plus ancienne ame revient si les deux sont deja donnees
        while (homies.size() >= MAX_SOULS) homies.remove(0).discard();

        SoruEntity homie = new SoruEntity(OnePieceMod.SORU.get(), level);
        homie.slot = homies.isEmpty() || homies.get(0).slot == 1 ? 0 : 1;
        homie.home = pos.immutable();
        // un bloc plein ordinaire s'anime et quitte sa place ; les coffres, portes, blocs incassables ou proteges
        // restent ou ils sont et c'est leur double qui prend vie
        homie.taken = state.isCollisionShapeFullBlock(level, pos) && !state.hasBlockEntity() && state.getDestroySpeed(level, pos) >= 0
                && owner.mayBuild() && level.mayInteract(owner, pos)
                && !NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(level, pos, state, owner)).isCanceled();
        homie.init(owner, soul.ordinal(), Vec3.atBottomCenterOf(pos), Vec3.directionFromRotation(0, owner.getYRot()));
        homie.entityData.set(BLOCK, state);
        level.addFreshEntity(homie);
        if (homie.taken) level.setBlockAndUpdate(pos, Blocks.AIR.defaultBlockState());
        homies.add(homie);

        level.sendParticles(ParticleTypes.SOUL, pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, 25, 0.4, 0.4, 0.4, 0.03);
        level.playSound(null, pos, SoundEvents.SOUL_ESCAPE.value(), SoundSource.PLAYERS, 2F, 0.8F);
        owner.displayClientMessage(Component.translatable("onepiecemod.homie",
                Component.translatable("onepiecemod.move." + soul.key), Component.translatable("onepiecemod.trait." + homie.trait().key)), true);
    }

    /** Toutes les ames reviennent, et les blocs reprennent leur place. */
    public static void dismissAll(Player owner) {
        List<SoruEntity> homies = Powers.session(owner).homies;
        new ArrayList<>(homies).forEach(SoruEntity::discard);
        homies.clear();
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && reason.shouldDestroy()) giveBack();
        super.remove(reason);
    }

    /** Le bloc retourne a sa place ; si elle est prise, il tombe en objet pres de son maitre. */
    private void giveBack() {
        if (!taken) return;
        taken = false;
        if (level().getBlockState(home).canBeReplaced()) {
            level().setBlockAndUpdate(home, block());
        } else {
            BlockPos drop = owner != null && !owner.isRemoved() && owner.level() == level() ? owner.blockPosition() : home.above();
            Block.popResource(level(), drop, new ItemStack(block().getBlock()));
        }
    }

    // ------------------------------------------------------------ comportement

    private boolean foe(LivingEntity target) {
        return Moves.canHit(owner, target)
                && (target instanceof Enemy || target == owner.getLastHurtMob() || target == owner.getLastHurtByMob());
    }

    private double reach(double base) { return trait() == BlockTrait.GLASS ? base * 1.5 : base; }

    private LivingEntity findFoe(double range) {
        double reach = reach(range);
        return level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(reach),
                        t -> foe(t) && t.distanceTo(owner) <= reach && owner.hasLineOfSight(t)).stream()
                .min(Comparator.comparingDouble(this::distanceToSqr)).orElse(null);
    }

    /** La place du homie : a gauche ou a droite de son maitre. */
    private Vec3 post() {
        return owner.position().add(Vec3.directionFromRotation(0, owner.getYRot() + (slot == 0 ? -90 : 90)).scale(1.7)).add(0, 1.2, 0);
    }

    private void glide(Vec3 to, double speed) {
        Vec3 way = to.subtract(position());
        Vec3 step = way.length() > 12 || way.length() <= speed ? way : way.normalize().scale(speed);
        setPos(getX() + step.x, getY() + step.y, getZ() + step.z);
    }

    private void sound(SoundEvent sound, float volume, float pitch) {
        level().playSound(null, blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private void particles(ParticleOptions type, Vec3 pos, int count, double spread) {
        if (level() instanceof ServerLevel server) server.sendParticles(type, pos.x, pos.y, pos.z, count, spread, spread, spread, 0.02);
    }

    private static void effect(LivingEntity target, net.minecraft.core.Holder<MobEffect> effect, int ticks, int level) {
        target.addEffect(new MobEffectInstance(effect, ticks, level));
    }

    /** Un coup du homie, avec la capacite de son bloc. */
    private void hit(LivingEntity target, float amount, double knockback) {
        BlockTrait trait = trait();
        strike(target, amount * trait.damage, trait == BlockTrait.OTHER ? knockback + 1.5 : knockback);
        switch (trait) {
            case WOOD -> effect(target, MobEffects.MOVEMENT_SLOWDOWN, 60, 2);
            case PLANT -> owner.heal(1.5F);
            case SAND -> {
                effect(target, MobEffects.BLINDNESS, 60, 0);
                effect(target, MobEffects.MOVEMENT_SLOWDOWN, 60, 0);
            }
            case ICE -> {
                effect(target, MobEffects.MOVEMENT_SLOWDOWN, 40, 3);
                target.setTicksFrozen(target.getTicksRequiredToFreeze() + 60);
            }
            case FIRE -> target.igniteForSeconds(5);
            case GLASS -> effect(target, MobEffects.GLOWING, 200, 0);
            case TNT -> {
                Vec3 centre = target.position();
                particles(ParticleTypes.EXPLOSION, centre.add(0, 1, 0), 3, 0.8);
                sound(SoundEvents.GENERIC_EXPLODE.value(), 0.7F, 1.3F);
                for (LivingEntity near : level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate(3))) {
                    if (near != target && foe(near)) strike(near, 6, 0.6);
                }
            }
            default -> {}
        }
    }

    @Override
    protected void act() {
        // un homie vit jusqu'a ce qu'on reprenne son ame
        if (tickCount > 150) tickCount = 0;
        if (Powers.fruit(owner) != Fruit.SORU) {
            discard();
            return;
        }
        age++;
        if (recharge > 0) recharge--;
        if (trait() == BlockTrait.METAL && age % 20 == 1) {
            owner.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 40, 0, false, false, true));
        }
        face(Vec3.directionFromRotation(0, owner.getYRot()));
        switch (soul()) {
            case PROMETHEUS -> ranged(16, 8, 30);
            case ZEUS -> ranged(14, 10, 60);
            case NAPOLEON -> blade();
            case GUARDIAN -> guard();
        }
    }

    /** Promethee lance des boules de feu, Zeus fait tomber la foudre. */
    private void ranged(double range, int delay, int cooldown) {
        glide(post(), 0.45);
        if (victim == null) {
            if (recharge > 0) return;
            victim = findFoe(range);
            if (victim == null) return;
            recharge = cooldown;
            attackAge = 0;
            setAux(victim.getId());
            sound(soul() == Soul.ZEUS ? SoundEvents.BEACON_POWER_SELECT : SoundEvents.BLAZE_SHOOT, 0.8F, soul() == Soul.ZEUS ? 2F : 1F);
        }
        face(victim.position().subtract(position()));
        setValue(++attackAge);
        if (attackAge < delay) return;
        if (victim.isAlive()) {
            if (soul() == Soul.ZEUS) {
                // l'eclair est dessine par SoruRenderer
                level().playSound(null, victim.blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 2F, 1F);
                level().playSound(null, victim.blockPosition(), SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.PLAYERS, 1.2F, 1.2F);
                particles(ParticleTypes.ELECTRIC_SPARK, victim.position().add(0, victim.getBbHeight() / 2, 0), 25, 0.5);
                hit(victim, 10, 0);
            } else {
                particles(ParticleTypes.FLAME, victim.position().add(0, victim.getBbHeight() / 2, 0), 20, 0.3);
                hit(victim, 5, 0.3);
                victim.igniteForSeconds(3);
            }
        }
        victim = null;
        setAux(0);
        setValue(0);
    }

    /** Napoleon fonce sur l'ennemi et le tranche. */
    private void blade() {
        LivingEntity target = recharge == 0 ? findFoe(12) : null;
        if (target == null) {
            glide(post(), 0.5);
            return;
        }
        Vec3 goal = target.position().add(0, target.getBbHeight() / 2 - 0.45, 0);
        face(goal.subtract(position()));
        glide(goal, 0.9);
        if (position().distanceTo(goal) < 1.6) {
            particles(ParticleTypes.SWEEP_ATTACK, goal.add(0, 0.5, 0), 1, 0);
            sound(SoundEvents.PLAYER_ATTACK_SWEEP, 1F, 1.1F);
            hit(target, 7, 0.5);
            setValue(age);
            recharge = 16;
        }
    }

    /** Le gardien veille : il soigne, avale les projectiles et repousse les ennemis. */
    private void guard() {
        glide(post(), 0.45);
        for (Projectile projectile : level().getEntitiesOfClass(Projectile.class, owner.getBoundingBox().inflate(3.5))) {
            if (projectile.getOwner() == owner || projectile instanceof ThrownTrident || projectile instanceof FishingHook) continue;
            if (projectile.getDeltaMovement().lengthSqr() < 0.04) continue;
            particles(ParticleTypes.SOUL, projectile.position(), 5, 0.1);
            projectile.discard();
        }
        if (age % 40 != 0) return;
        setValue(age);
        if (owner.getHealth() < owner.getMaxHealth()) {
            owner.heal(2);
            particles(ParticleTypes.HEART, owner.position().add(0, 2.1, 0), 3, 0.3);
        }
        for (LivingEntity near : level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(4))) {
            if (foe(near)) hit(near, 2, 1.2);
        }
    }
}
