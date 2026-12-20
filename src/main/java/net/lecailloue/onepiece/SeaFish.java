package net.lecailloue.onepiece;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomSwimmingGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.control.MoveControl;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.animal.AbstractFish;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/**
 * Les poissons et animaux de mer : thon, pieuvre, dauphin, anguille, raie, poisson commun, homard, poisson clown,
 * requin, murene et poisson pelican. Ils nagent comme les poissons du jeu ; le requin, la murene et l'anguille
 * attaquent les nageurs.
 */
public class SeaFish extends AbstractFish {
    /** Nom, vie, morsure (0 : paisible), vitesse, largeur et hauteur de la boite, petit poisson (compte comme ambiant). */
    public enum Kind {
        TUNA("fish_tuna", 12, 0, 0.9, 1.2F, 0.6F, false),
        OCTOPUS("fish_octopus", 16, 0, 0.5, 0.9F, 0.9F, false),
        DOLPHIN("fish_dolphin", 24, 0, 1.0, 1.6F, 0.9F, false),
        EEL("fish_eel", 10, 3, 0.8, 1.0F, 0.4F, false),
        RAY("fish_ray", 18, 0, 0.5, 1.6F, 0.4F, false),
        COMMON("fish_common", 4, 0, 0.7, 0.5F, 0.4F, true),
        LOBSTER("fish_lobster", 8, 0, 0.4, 0.6F, 0.4F, false),
        CLOWN("fish_clown", 3, 0, 0.7, 0.35F, 0.3F, true),
        SHARK("fish_shark", 36, 6, 1.1, 2.0F, 1.0F, false),
        MORAY("fish_moray", 16, 4, 0.7, 1.0F, 0.5F, false),
        PELICAN("fish_pelican", 12, 0, 0.45, 0.9F, 0.7F, false),
        JELLY_MOON("fish_jelly_moon", 6, 0, 0.25, 0.9F, 0.6F, false),
        JELLY_BELL("fish_jelly_bell", 8, 0, 0.25, 0.8F, 1.4F, false),
        JELLY_LANTERN("fish_jelly_lantern", 8, 0, 0.25, 0.7F, 1.0F, false),
        CRAB_RED("fish_crab_red", 10, 0, 0.35, 0.8F, 0.4F, false),
        CRAB_SPIDER("fish_crab_spider", 14, 0, 0.35, 1.3F, 0.6F, false),
        PUFFER("fish_puffer", 8, 0, 0.5, 0.6F, 0.6F, true),
        MANTA("fish_manta", 32, 0, 0.6, 3.0F, 0.7F, false),
        ARAPAIMA("fish_arapaima", 24, 0, 0.8, 2.0F, 0.6F, false),
        SEAHORSE("fish_seahorse", 4, 0, 0.4, 0.35F, 0.8F, true),
        STARFISH("fish_starfish", 6, 0, 0.3, 0.6F, 0.2F, true),
        SUNFISH("fish_sunfish", 30, 0, 0.5, 1.6F, 1.6F, false),
        ANGLER("fish_angler", 18, 5, 0.6, 1.0F, 0.9F, false),
        ANGEL("fish_angel", 4, 0, 0.7, 0.5F, 0.6F, true),
        TANG("fish_tang", 4, 0, 0.7, 0.5F, 0.5F, true);

        public final String id;
        public final int health, bite;
        public final double speed;
        public final float width, height;
        public final boolean small;

        Kind(String id, int health, int bite, double speed, float width, float height, boolean small) {
            this.id = id;
            this.health = health;
            this.bite = bite;
            this.speed = speed;
            this.width = width;
            this.height = height;
            this.small = small;
        }
    }

    private final Kind kind;

    public SeaFish(EntityType<? extends SeaFish> type, Level level, Kind kind) {
        super(type, level);
        this.kind = kind;
        xpReward = kind.bite > 0 ? 5 : 1;
        // les buts sont poses ici : le constructeur de la classe mere appelle registerGoals avant que l'espece soit connue
        addGoals();
    }

    public Kind kind() { return kind; }

    /** Les crabes marchent aussi sur le sable : sur terre ils ont des pattes, dans l'eau ils nagent comme les autres. */
    public boolean crab() { return kind == Kind.CRAB_RED || kind == Kind.CRAB_SPIDER; }

    /** Les crabes ne nagent pas : ils marchent, sur le sable comme sur le fond de la mer. */
    private void crabLegs() {
        moveControl = new MoveControl(this);
        navigation = new GroundPathNavigation(this, level());
        goalSelector.addGoal(4, new WaterAvoidingRandomStrollGoal(this, 0.6) {
            @Override
            public boolean canUse() { return !isInWater() && super.canUse(); }
        });
        // sous l'eau on ne cherche pas de chemin : le crabe avance tout droit sur le fond
        goalSelector.addGoal(4, new net.minecraft.world.entity.ai.goal.Goal() {
            { setFlags(java.util.EnumSet.of(Flag.MOVE)); }

            @Override
            public boolean canUse() {
                if (!isInWater()) return false;
                if (crabTarget == null && getRandom().nextInt(25) == 0) {
                    double angle = getRandom().nextDouble() * Math.PI * 2, distance = 3 + getRandom().nextDouble() * 7;
                    crabGoTo(getX() + Math.cos(angle) * distance, getY(), getZ() + Math.sin(angle) * distance);
                }
                return crabTarget != null;
            }

            @Override
            public boolean canContinueToUse() {
                return isInWater() && crabTarget != null && crabTime > 0 && crabTarget.subtract(position()).horizontalDistanceSqr() > 0.25;
            }

            @Override
            public void tick() {
                crabTime--;
                moveControl.setWantedPosition(crabTarget.x, crabTarget.y, crabTarget.z, 0.8);
            }

            @Override
            public void stop() { crabTarget = null; }
        });
    }

            @Override
            public boolean canContinueToUse() { return isInWater() && time-- > 0 && moveControl.hasWanted(); }

            @Override
            public void stop() { moveControl.setWantedPosition(getX(), getY(), getZ(), 0); }
        });
    }

    private Vec3 crabTarget;
    private int crabTime;

    /** Sous l'eau : marcher tout droit vers ce point. */
    public void crabGoTo(double x, double y, double z) {
        crabTarget = new Vec3(x, y, z);
        crabTime = 100;
    }

    /** Sous l'eau le crabe se laisse couler et marche sur le fond. */
    @Override
    public void travel(Vec3 travel) {
        if (crab() && isInWater() && isEffectiveAi()) {
            Vec3 flat = new Vec3(travel.x, 0, travel.z);
            moveRelative(getSpeed() * 0.12F, flat.lengthSqr() > 1.0E-6 ? flat.normalize() : Vec3.ZERO);
            move(MoverType.SELF, getDeltaMovement());
            setDeltaMovement(getDeltaMovement().multiply(0.8, 0.8, 0.8).add(0, jumping ? 0.04 : -0.03, 0));
            return;
        }
        super.travel(travel);
    }

    @Override
    protected void handleAirSupply(int airSupply) {
        if (crab()) {
            setAirSupply(getMaxAirSupply());
            return;
        }
        super.handleAirSupply(airSupply);
    }

    public static AttributeSupplier.Builder createAttributes(Kind kind) {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, kind.health)
                .add(Attributes.MOVEMENT_SPEED, kind.speed)
                .add(Attributes.ATTACK_DAMAGE, Math.max(1, kind.bite))
                .add(Attributes.FOLLOW_RANGE, 24);
    }

    @Override
    protected void registerGoals() { }

    private void addGoals() {
        if (kind.bite > 0) {
            goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.5, true));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,
                    target -> target.isInWaterOrBubble() && !target.isSpectator() && !((Player) target).isCreative()));
        } else {
            goalSelector.addGoal(0, new PanicGoal(this, 1.4));
            if (kind.small && kind != Kind.PUFFER && kind != Kind.STARFISH || kind == Kind.OCTOPUS || kind == Kind.LOBSTER
                    || kind == Kind.CRAB_RED || kind == Kind.CRAB_SPIDER) {
                goalSelector.addGoal(2, new AvoidEntityGoal<>(this, Player.class, 6, 1.3, 1.5, EntitySelector.NO_SPECTATORS::test));
            }
        }
        if (crab()) crabLegs();
        else goalSelector.addGoal(4, new RandomSwimmingGoal(this, 1.0, 10));
    }

    /** La meduse a cloche pique ceux qui la touchent. */
    @Override
    public void aiStep() {
        if (crab()) {
            // le poisson de base se debat des qu'il est a sec : pas un crabe
            verticalCollision = false;
        }
        super.aiStep();
        if (kind == Kind.JELLY_BELL && !level().isClientSide && isAlive() && tickCount % 20 == 0) {
            for (Player player : level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(0.4))) {
                if (player.isSpectator() || player.isCreative()) continue;
                player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 80));
                player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 60));
            }
        }
    }

    /** Le modele est plus grand que la boite : on le garde affiche un peu plus longtemps. */
    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2.5); }

    @Override
    public boolean removeWhenFarAway(double distance) { return !hasCustomName(); }

    /** Pas de seau : ce ne sont pas des poissons de seau. */
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) { return InteractionResult.PASS; }

    @Override
    public ItemStack getBucketItemStack() { return new ItemStack(Items.COD_BUCKET); }

    @Override
    protected SoundEvent getFlopSound() { return SoundEvents.COD_FLOP; }

    @Override
    protected SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) { return SoundEvents.COD_HURT; }

    @Override
    protected SoundEvent getDeathSound() { return SoundEvents.COD_DEATH; }
}
