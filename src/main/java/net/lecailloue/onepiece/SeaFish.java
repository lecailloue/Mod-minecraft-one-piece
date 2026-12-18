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
        PELICAN("fish_pelican", 12, 0, 0.45, 0.9F, 0.7F, false);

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
            if (kind.small || kind == Kind.OCTOPUS || kind == Kind.LOBSTER) {
                goalSelector.addGoal(2, new AvoidEntityGoal<>(this, Player.class, 6, 1.3, 1.5, EntitySelector.NO_SPECTATORS::test));
            }
        }
        goalSelector.addGoal(4, new RandomSwimmingGoal(this, 1.0, 10));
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
