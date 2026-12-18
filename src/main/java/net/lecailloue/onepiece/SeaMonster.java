package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Un monstre marin geant (de 76 a 110 blocs de long). Il ne quitte jamais l'eau profonde : il nage doucement,
 * evite le fond, la surface et les iles. Certains chassent les nageurs.
 * <p>
 * Sa boite de collision est un bloc de 12 sur 10 au centre du corps ; le modele, lui, est dessine en grand
 * par le rendu (voir SeaMonsterRenderer).
 */
public class SeaMonster extends Mob {
    /** Les sept especes : nom, vie, degats de morsure (0 : paisible), vitesse de croisiere (blocs par tick). */
    public enum Kind {
        BONE_EEL("sea_bone_eel", 160, 9, 0.30),
        SWORDFISH("sea_swordfish", 120, 12, 0.42),
        RIBBONFISH("sea_ribbonfish", 90, 0, 0.26),
        CLOUD_DRAGON("sea_cloud_dragon", 200, 0, 0.30),
        MORAY("sea_moray", 140, 10, 0.34),
        HAMMER_SHARK("sea_hammer_shark", 150, 11, 0.38),
        ICE_SERPENT("sea_ice_serpent", 130, 8, 0.28),
        KRAKEN("sea_kraken", 320, 16, 0.22);

        public final String id;
        public final int health, bite;
        public final double speed;

        Kind(String id, int health, int bite, double speed) {
            this.id = id;
            this.health = health;
            this.bite = bite;
            this.speed = speed;
        }
    }

    public static final float WIDTH = 12, HEIGHT = 10;
    /** Eau minimum autour du centre pour pouvoir nager : on ne s'approche pas plus du fond ou de la surface. */
    private static final int PROBE = 8;

    private final Kind kind;
    private float wantYaw, wantPitch;
    private int wander, biteCooldown, outOfWater;
    /** Cote client, pour l'animation : duree restante de la morsure, virage en cours (-1 a 1) et vitesse de nage lissee. */
    public static final int LUNGE_TIME = 16;
    public int lunge;
    public float bend, pace;

    public SeaMonster(EntityType<? extends SeaMonster> type, Level level, Kind kind) {
        super(type, level);
        this.kind = kind;
        setNoGravity(true);
        setPersistenceRequired();
        xpReward = 0;
    }

    public Kind kind() { return kind; }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == 4) lunge = LUNGE_TIME;
        else super.handleEntityEvent(id);
    }

    public static AttributeSupplier.Builder createAttributes(Kind kind) {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, kind.health)
                .add(Attributes.MOVEMENT_SPEED, kind.speed)
                .add(Attributes.ATTACK_DAMAGE, Math.max(1, kind.bite))
                .add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.FOLLOW_RANGE, 64);
    }

    /** Distance a laquelle on voit le modele : il est enorme. */
    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 320 * 320; }

    @Override
    public boolean isPushable() { return false; }

    @Override
    public boolean isPushedByFluid() { return false; }

    @Override
    public boolean removeWhenFarAway(double distance) { return false; }

    /** Le modele est enorme : on le garde affiche tant qu'un morceau du corps est a l'ecran. */
    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(58, 24, 58); }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.DROWN) || source.is(DamageTypes.FALL)) return false;
        return super.hurt(source, amount);
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.GUARDIAN_HURT; }

    @Override
    protected SoundEvent getDeathSound() { return SoundEvents.GUARDIAN_DEATH; }

    @Override
    protected SoundEvent getAmbientSound() { return null; }

    /** Nage : la vitesse est fixee a chaque tick, sans trainee ni gravite. */
    @Override
    public void travel(Vec3 input) {
        if (isAlive()) move(MoverType.SELF, getDeltaMovement());
    }

    /** Le bout du museau, a l'avant du corps. */
    public Vec3 head() {
        return position().add(look(1).scale(kind == Kind.KRAKEN ? 14 : kind == Kind.HAMMER_SHARK ? 41 : 38)).add(0, 2, 0);
    }

    private Vec3 look(float scale) {
        float yaw = getYRot() * Mth.DEG_TO_RAD, pitch = getXRot() * Mth.DEG_TO_RAD;
        double c = Mth.cos(pitch);
        return new Vec3(-Mth.sin(yaw) * c, -Mth.sin(pitch), Mth.cos(yaw) * c).scale(scale);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        setAirSupply(getMaxAirSupply());
        if (level().isClientSide) {
            if (lunge > 0) lunge--;
            float turn = Mth.wrapDegrees(getYRot() - yRotO);
            bend += (Mth.clamp(turn / 1.4F, -1, 1) - bend) * 0.06F;
            pace += ((float) Math.sqrt(distanceToSqr(xo, yo, zo)) - pace) * 0.1F;
        }
        if (level().isClientSide || !isAlive() || isNoAi()) return;
        if (!isInWaterOrBubble()) {
            // hors de l'eau (apparition ratee, bloc retire) : il disparait au bout de quelques secondes
            if (++outOfWater > 80) discard();
        } else outOfWater = 0;
        steer();
        if (biteCooldown > 0) biteCooldown--;
    }

    private boolean water(double x, double y, double z) {
        BlockPos pos = BlockPos.containing(x, y, z);
        return level().hasChunkAt(pos) && level().getFluidState(pos).is(FluidTags.WATER)
                && level().getBlockState(pos).getCollisionShape(level(), pos).isEmpty();
    }

    /** Il y a assez d'eau dans cette direction (pointee a 14, 26 et 40 blocs, avec de la marge). */
    private boolean clear(float yaw, float pitch) {
        float ry = yaw * Mth.DEG_TO_RAD, rp = pitch * Mth.DEG_TO_RAD;
        double c = Mth.cos(rp);
        double dx = -Mth.sin(ry) * c, dy = -Mth.sin(rp), dz = Mth.cos(ry) * c;
        double cy = getY() + HEIGHT / 2;
        for (int dist : new int[]{14, 26, 40}) {
            double x = getX() + dx * dist, y = cy + dy * dist, z = getZ() + dz * dist;
            for (int side = -1; side <= 1; side++) {
                double px = x + dz * side * 5, pz = z - dx * side * 5;
                if (!water(px, y, pz) || !water(px, y + PROBE, pz) || !water(px, y - PROBE, pz)) return false;
            }
        }
        return true;
    }

    private void steer() {
        Player prey = null;
        if (kind.bite > 0) {
            double best = 70 * 70;
            for (Player player : level().players()) {
                if (player.isSpectator() || player.isCreative() || !player.isAlive()) continue;
                double d = player.distanceToSqr(this);
                if (d < best && (player.isInWater() || player.getY() < level().getSeaLevel() + 1)) {
                    best = d;
                    prey = player;
                }
            }
        }
        if (prey != null) {
            Vec3 to = prey.position().add(0, prey.getBbHeight() / 2, 0).subtract(head());
            wantYaw = (float) (Mth.atan2(-to.x, to.z) * Mth.RAD_TO_DEG);
            wantPitch = (float) (-Mth.atan2(to.y, Math.hypot(to.x, to.z)) * Mth.RAD_TO_DEG);
            wantPitch = Mth.clamp(wantPitch, -35, 35);
            if (to.length() < 7 && biteCooldown == 0) {
                biteCooldown = 30;
                level().broadcastEntityEvent(this, (byte) 4);
                if (prey.hurt(damageSources().mobAttack(this), kind.bite)) {
                    prey.setDeltaMovement(prey.getDeltaMovement().add(look(1).scale(0.8)));
                    playSound(SoundEvents.GUARDIAN_ATTACK, 3, 0.6F);
                }
            }
        } else if (--wander <= 0) {
            wander = 120 + random.nextInt(260);
            wantYaw = getYRot() + (random.nextFloat() - 0.5F) * 140;
            // il prefere les profondeurs moyennes : ni le fond ni la surface
            double ideal = level().getSeaLevel() - 20 - random.nextInt(24);
            wantPitch = (float) Mth.clamp((getY() - ideal) * 0.8, -20, 20);
        }
        // l'eau manque devant : on cherche la direction la plus degagee
        if (!clear(wantYaw, wantPitch)) {
            float bestYaw = wantYaw, bestPitch = wantPitch;
            boolean found = false;
            for (int turn : new int[]{25, -25, 50, -50, 80, -80, 120, -120, 170}) {
                for (int tilt : new int[]{0, -18, 18}) {
                    if (clear(getYRot() + turn, tilt)) {
                        bestYaw = getYRot() + turn;
                        bestPitch = tilt;
                        found = true;
                        break;
                    }
                }
                if (found) break;
            }
            wantYaw = bestYaw;
            wantPitch = found ? bestPitch : 0;
            wander = Math.max(wander, 40);
        }
        float yaw = Mth.approachDegrees(getYRot(), wantYaw, 1.4F);
        float pitch = Mth.approachDegrees(getXRot(), wantPitch, 0.9F);
        setYRot(yaw);
        setXRot(pitch);
        yBodyRot = yHeadRot = yaw;
        double speed = kind.speed * (prey != null ? 1.9 : 1);
        boolean ahead = clear(yaw, pitch);
        setDeltaMovement(ahead ? look(1).scale(speed) : Vec3.ZERO);
    }
}
