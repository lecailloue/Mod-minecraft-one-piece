package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Le Hie Hie no Mi : lances et faisan de glace, gel d'une cible ou de tout ce qui l'entoure. */
public class HieEntity extends PowerEntity {
    public enum Kind { SPEAR, PHEASANT, FROZEN, AGE }

    public static final double AGE_RADIUS = 11;
    public static final int AGE_TIME = 80, AGE_SPREAD = 12;

    private int life, duration;
    private LivingEntity prisoner;
    private Vec3 anchor = Vec3.ZERO;

    public HieEntity(EntityType<? extends HieEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static HieEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        HieEntity ice = new HieEntity(OnePieceMod.HIE.get(), owner.level());
        ice.init(owner, kind.ordinal(), pos, direction);
        return ice;
    }

    /** Ice Block Partisan : trois lances de glace. */
    public static void partisan(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        Vec3 from = owner.getEyePosition().add(look.scale(1.2)).add(0, -0.3, 0);
        for (int i = -1; i <= 1; i++) {
            HieEntity spear = create(owner, Kind.SPEAR, from.add(side.scale(i * 0.8)).add(0, i == 0 ? 0.3 : 0, 0),
                    look.add(side.scale(i * 0.07)));
            owner.level().addFreshEntity(spear);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.TRIDENT_THROW.value(),
                net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.6F);
    }

    /** Ice Block Pheasant Beak : un grand faisan de glace fond sur les ennemis et les gele. */
    public static void pheasant(Player owner) {
        Vec3 look = owner.getLookAngle();
        HieEntity bird = create(owner, Kind.PHEASANT, owner.getEyePosition().add(look.scale(2.2)), look);
        owner.level().addFreshEntity(bird);
        bird.play(SoundEvents.PHANTOM_SWOOP, 2F, 0.7F);
        bird.play(SoundEvents.GLASS_BREAK, 1.5F, 0.6F);
    }

    /** La lame de glace de sa main nue : ce qu'elle touche gele et s'engourdit trois secondes. */
    static void slash(net.minecraft.server.level.ServerPlayer owner, LivingEntity target) {
        if (!Moves.canHit(owner, target)) return;
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2, false, false), owner);
        target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + 60));
        double y = target.getY() + target.getBbHeight() * 0.6, wide = target.getBbWidth() * 0.3;
        owner.serverLevel().sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.PACKED_ICE.defaultBlockState()), target.getX(), y, target.getZ(), 16, wide, 0.3, wide, 0.1);
        owner.serverLevel().sendParticles(ParticleTypes.SNOWFLAKE, target.getX(), y, target.getZ(), 10, wide, 0.3, wide, 0.08);
        owner.serverLevel().playSound(null, target.getX(), y, target.getZ(), SoundEvents.GLASS_BREAK, net.minecraft.sounds.SoundSource.PLAYERS, 0.8F, 1.5F);
    }

    /** Ice Time : la cible est prise dans la glace. */
    public static void iceTime(Player owner, LivingEntity target) {
        HieEntity ice = freeze(owner, target, 120);
        ice.strike(target, 8, 0);
    }

    /** Ice Age : le sol et tout ce qui s'y trouve gele d'un coup. */
    public static void iceAge(Player owner) {
        HieEntity age = create(owner, Kind.AGE, owner.position(), owner.getLookAngle());
        owner.level().addFreshEntity(age);
        age.freezeWater();
        age.play(SoundEvents.GLASS_BREAK, 3F, 0.4F);
        age.play(SoundEvents.PLAYER_HURT_FREEZE, 3F, 0.5F);
    }

    /** Emprisonne un etre dans la glace (prolonge la prison s'il y est deja). */
    public static HieEntity freeze(Player owner, LivingEntity target, int ticks) {
        // les tres gros monstres se liberent vite
        int time = target.getMaxHealth() > 100 ? Math.min(ticks, 30) : ticks;
        for (HieEntity other : owner.level().getEntitiesOfClass(HieEntity.class, target.getBoundingBox().inflate(2))) {
            if (other.kind() == Kind.FROZEN && other.prisoner == target) {
                other.duration = Math.max(other.duration, other.life + time);
                return other;
            }
        }
        HieEntity ice = create(owner, Kind.FROZEN, target.position(), owner.getLookAngle());
        ice.prisoner = target;
        ice.anchor = target.position();
        ice.duration = time;
        ice.setAux(target.getId());
        owner.level().addFreshEntity(ice);
        ice.play(SoundEvents.GLASS_PLACE, 1.5F, 0.6F);
        return ice;
    }

    public boolean holds(Entity entity) { return kind() == Kind.FROZEN && prisoner == entity; }

    @Override
    protected int lifetime() { return 400; }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case SPEAR -> spear();
            case PHEASANT -> pheasant();
            case FROZEN -> hold();
            case AGE -> spread();
        }
    }

    private void shatter(Vec3 at, int amount) {
        spray(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ICE.defaultBlockState()), at, amount, 0.3, 0.1);
        spray(ParticleTypes.SNOWFLAKE, at, amount / 2, 0.3, 0.08);
        play(SoundEvents.GLASS_BREAK, 1F, 1.2F);
    }

    private void spear() {
        Vec3 next = position().add(direction.scale(1.5));
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.SNOWFLAKE, next, 2, 0.1, 0.01);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.7))) {
            if (!Moves.canHit(owner, target)) continue;
            strike(target, 8, 0.6);
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 3, false, false), owner);
            target.setTicksFrozen(target.getTicksRequiredToFreeze() + 80);
            shatter(position(), 16);
            discard();
            return;
        }
        if (inWall() || life > 24) {
            shatter(position(), 16);
            discard();
        }
    }

    private void pheasant() {
        Vec3 next = position().add(direction.scale(0.85));
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.SNOWFLAKE, next, 4, 1.2, 0.03);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next).inflate(2, 1.8, 2))) {
            if (!Moves.canHit(owner, target) || !hit.add(target.getId())) continue;
            strike(target, 14, 0);
            if (target.isAlive()) freeze(owner, target, 70);
        }
        if (inWall() || life > 32) {
            shatter(position(), 80);
            discard();
        }
    }

    private void hold() {
        if (prisoner == null || !prisoner.isAlive() || prisoner.level() != level() || life > duration) {
            if (prisoner != null) shatter(prisoner.position().add(0, prisoner.getBbHeight() / 2, 0), 40);
            discard();
            return;
        }
        // il ne peut ni avancer ni frapper
        prisoner.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 9, false, false), owner);
        prisoner.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 5, 4, false, false), owner);
        prisoner.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 5, 4, false, false), owner);
        prisoner.setTicksFrozen(prisoner.getTicksRequiredToFreeze() + 4);
        if (prisoner.position().subtract(anchor).horizontalDistance() > 0.15) {
            prisoner.teleportTo(anchor.x, Math.min(prisoner.getY(), anchor.y), anchor.z);
        }
        prisoner.setDeltaMovement(0, Math.min(0, prisoner.getDeltaMovement().y), 0);
        setPos(prisoner.getX(), prisoner.getY(), prisoner.getZ());
    }

    private void spread() {
        double radius = AGE_RADIUS * Math.min(1, life / (double) AGE_SPREAD);
        if (life <= AGE_SPREAD + 2) {
            AABB area = new AABB(getX() - radius, getY() - 3, getZ() - radius, getX() + radius, getY() + 4, getZ() + radius);
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, area)) {
                if (!Moves.canHit(owner, target) || target.position().subtract(position()).horizontalDistance() > radius
                        || !hit.add(target.getId())) continue;
                strike(target, 10, 0);
                if (target.isAlive()) freeze(owner, target, 100);
            }
        }
        if (life % 8 == 0) spray(ParticleTypes.SNOWFLAKE, position().add(0, 0.6, 0), 40, radius * 0.45, 0.02);
        if (life >= AGE_TIME) discard();
    }

    /** La mer gele en surface autour de lui ; la glace fondra toute seule. */
    private void freezeWater() {
        int r = (int) AGE_RADIUS;
        BlockPos feet = blockPosition();
        for (BlockPos pos : BlockPos.betweenClosed(feet.offset(-r, -3, -r), feet.offset(r, 0, r))) {
            if (pos.distSqr(feet) <= r * r) frost(level(), pos);
        }
    }

    /** Change en glace fondante une eau calme a l'air libre. */
    static boolean frost(Level level, BlockPos pos) {
        if (!level.getBlockState(pos).is(Blocks.WATER) || level.getFluidState(pos).getType() != Fluids.WATER
                || !level.getBlockState(pos.above()).isAir()) return false;
        BlockPos at = pos.immutable();
        level.setBlockAndUpdate(at, Blocks.FROSTED_ICE.defaultBlockState());
        level.scheduleTick(at, Blocks.FROSTED_ICE, 60 + level.getRandom().nextInt(60));
        return true;
    }
}
