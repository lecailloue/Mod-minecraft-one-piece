package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.Nature;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.Vec3;

/**
 * Les oiseaux et les papillons de l'ile : la mouette plane au-dessus de la greve et se pose sur le sable, les pontons et les rochers ;
 * la grue marche au bord de l'eau et picore ; l'hirondelle file entre les toits ; le papillon va de fleur en fleur.
 * Ils sont paisibles, et apparaissent autour du joueur (world/Volieres). Le dessin est dans client/OiseauRenderer.
 */
public class Oiseau extends PathfinderMob {
    public enum Kind {
        MOUETTE("oiseau_mouette", 6, 0.55F, 0.6F, 0.30, 0.10), GRUE("oiseau_grue", 12, 0.6F, 1.6F, 0.20, 0), HIRONDELLE("oiseau_hirondelle", 3, 0.35F, 0.3F, 0.52, 0.16), PAPILLON("oiseau_papillon", 1, 0.3F, 0.3F, 0.11, 0.18);

        public final String id;
        public final int health;
        public final float width, height;
        final double speed, turn;

        Kind(String id, int health, float width, float height, double speed, double turn) {
            this.id = id;
            this.health = health;
            this.width = width;
            this.height = height;
            this.speed = speed;
            this.turn = turn;
        }
    }

    private static final EntityDataAccessor<Boolean> VOL = SynchedEntityData.defineId(Oiseau.class, EntityDataSerializers.BOOLEAN), PICORE = SynchedEntityData.defineId(Oiseau.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> ROBE = SynchedEntityData.defineId(Oiseau.class, EntityDataSerializers.INT);

    private final Kind kind;
    private Vec3 cible;
    private BlockPos nid;
    private boolean descend;
    private int temps;
    /** Pour le dessin : le battement des ailes et l'inclinaison dans les virages, lisses d'une image a l'autre. */
    public float vol, volO, penche, pencheO, bec, becO;

    public Oiseau(EntityType<? extends Oiseau> type, Level level, Kind kind) {
        super(type, level);
        this.kind = kind;
        xpReward = 0;
        setPathfindingMalus(PathType.WATER, 12);
        if (kind == Kind.GRUE) {
            goalSelector.addGoal(1, new PanicGoal(this, 1.6));
            goalSelector.addGoal(4, new WaterAvoidingRandomStrollGoal(this, 0.75, 0.02F) {
                @Override
                public boolean canUse() { return !entityData.get(PICORE) && super.canUse(); }
            });
            goalSelector.addGoal(5, new LookAtPlayerGoal(this, Player.class, 9));
            goalSelector.addGoal(6, new RandomLookAroundGoal(this));
        }
    }

    public static AttributeSupplier.Builder createAttributes(Kind kind) {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, kind.health).add(Attributes.MOVEMENT_SPEED, Math.max(0.1, kind.speed)).add(Attributes.FOLLOW_RANGE, 16);
    }

    public Kind kind() { return kind; }

    public boolean enVol() { return entityData.get(VOL); }

    public boolean picore() { return entityData.get(PICORE); }

    /** La couleur des ailes, pour les papillons. */
    public int robe() { return entityData.get(ROBE); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(VOL, false).define(PICORE, false).define(ROBE, 0);
    }

    /** Met l'oiseau en l'air, son coin de promenade ici. */
    public void lache() {
        nid = blockPosition();
        entityData.set(ROBE, random.nextInt(3));
        if (kind != Kind.GRUE) decolle();
    }

    private void decolle() {
        entityData.set(VOL, true);
        setNoGravity(true);
        descend = false;
        cible = null;
        temps = 0;
    }

    private void seposer(int duree) {
        entityData.set(VOL, false);
        setNoGravity(kind == Kind.PAPILLON);
        setDeltaMovement(Vec3.ZERO);
        descend = false;
        temps = duree;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (nid == null) nid = blockPosition();
        if (kind == Kind.GRUE) {
            if (--temps <= 0) {
                boolean mange = !picore() && getNavigation().isDone() && random.nextInt(3) > 0;
                entityData.set(PICORE, mange);
                temps = mange ? 50 + random.nextInt(60) : 80 + random.nextInt(200);
            }
            if (picore() && !getNavigation().isDone()) entityData.set(PICORE, false);
            return;
        }
        if (enVol()) vole();
        else if (--temps <= 0 || kind == Kind.MOUETTE && tickCount % 5 == 0 && derange() || isInWater()) decolle();
        else if (kind == Kind.MOUETTE && random.nextInt(50) == 0) {
            float t = getYRot() + (random.nextFloat() - 0.5F) * 120;
            setYRot(t);
            setYBodyRot(t);
        }
    }

    private boolean derange() {
        Player p = level().getNearestPlayer(this, 4.5);
        return p != null && !p.isSpectator() && !p.isCrouching();
    }

    private void vole() {
        if (cible == null || --temps <= 0 || position().distanceToSqr(cible) < (descend ? 0.35 : kind == Kind.PAPILLON ? 0.5 : 9)) {
            if (descend && cible != null && position().distanceToSqr(cible) < 0.6) {
                setPos(cible.x, cible.y, cible.z);
                seposer(kind == Kind.PAPILLON ? 40 + random.nextInt(100) : 160 + random.nextInt(600));
                return;
            }
            choisit();
        }
        double vite = kind.speed * (descend ? Mth.clamp(position().distanceTo(cible) / 6, 0.35, 1) : 1);
        Vec3 veut = cible.subtract(position());
        veut = veut.lengthSqr() < 1.0E-4 ? Vec3.ZERO : veut.normalize().scale(vite);
        if (kind == Kind.PAPILLON) veut = veut.add(Mth.sin(tickCount * 0.9F + getId()) * 0.05, Mth.sin(tickCount * 0.55F + getId() * 2) * 0.09, Mth.cos(tickCount * 0.8F + getId()) * 0.05);
        setDeltaMovement(getDeltaMovement().lerp(veut, descend ? 0.22 : kind.turn));
        Vec3 d = getDeltaMovement();
        if (d.horizontalDistanceSqr() > 1.0E-5) {
            float t = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90;
            setYRot(Mth.rotLerp(0.35F, getYRot(), t));
            setYBodyRot(getYRot());
            setYHeadRot(getYRot());
        }
        setXRot((float) -(Mth.atan2(d.y, d.horizontalDistance()) * Mth.RAD_TO_DEG));
        if (horizontalCollision || verticalCollision && !descend) cible = null;
    }

    /** Le prochain point : un tour dans le ciel, ou un endroit ou se poser. */
    private void choisit() {
        descend = false;
        double a = random.nextDouble() * Math.PI * 2;
        int r = kind == Kind.PAPILLON ? 2 + random.nextInt(6) : 9 + random.nextInt(18);
        int x = nid.getX() + (int) (Math.cos(a) * r), z = nid.getZ() + (int) (Math.sin(a) * r);
        BlockPos col = new BlockPos(x, 64, z);
        if (!level().hasChunkAt(col)) {
            cible = Vec3.atCenterOf(nid.above(8));
            temps = 60;
            return;
        }
        int sol = level().getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        temps = 40 + random.nextInt(60);
        switch (kind) {
            case MOUETTE -> {
                BlockPos sous = new BlockPos(x, sol - 1, z);
                if (random.nextInt(4) == 0 && sol < nid.getY() + 14 && level().getFluidState(sous).isEmpty() && level().getBlockState(sous).isFaceSturdy(level(), sous, net.minecraft.core.Direction.UP)
                        && level().getNearestPlayer(x, sol, z, 7, false) == null) {
                    cible = new Vec3(x + 0.5, sol, z + 0.5);
                    descend = true;
                    temps = 200;
                } else cible = new Vec3(x + 0.5, Math.max(sol, level().getSeaLevel()) + 6 + random.nextInt(11), z + 0.5);
            }
            case HIRONDELLE -> cible = new Vec3(x + 0.5, sol + 2 + random.nextInt(9), z + 0.5);
            default -> {
                BlockPos fleur = new BlockPos(x, sol, z);
                cible = new Vec3(x + 0.2 + random.nextDouble() * 0.6, sol + 0.6 + random.nextDouble() * 1.7, z + 0.2 + random.nextDouble() * 0.6);
                if (Nature.fleurie(level().getBlockState(fleur)) && random.nextInt(2) == 0) {
                    cible = new Vec3(x + 0.5, sol + 0.75, z + 0.5);
                    descend = true;
                }
            }
        }
    }

    /** En l'air il n'y a ni frottement ni chute : la vitesse est celle que vole() a choisie. */
    @Override
    public void travel(Vec3 travel) {
        if (!enVol()) {
            if (kind == Kind.PAPILLON) return;
            super.travel(travel);
        } else if (isEffectiveAi()) {
            move(MoverType.SELF, getDeltaMovement());
            calculateEntityAnimation(true);
        }
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!level().isClientSide) return;
        volO = vol;
        pencheO = penche;
        becO = bec;
        double dy = getY() - yo;
        // la mouette plane en descendant, bat des ailes en montant ; l'hirondelle bat vite puis file
        float effort = switch (kind) {
            case MOUETTE -> (float) Mth.clamp(0.10 + dy * 5 + 0.35 * Math.max(0, Mth.sin((tickCount + getId() * 31) * 0.045F)), 0.05, 0.75);
            case HIRONDELLE -> Mth.sin((tickCount + getId() * 17) * 0.13F) > -0.2F ? 1.5F : 0.15F;
            default -> enVol() ? 1.15F : 0.16F;
        };
        vol += effort;
        penche = Mth.lerp(0.2F, penche, Mth.clamp(Mth.wrapDegrees(getYRot() - yRotO) * 5, -48, 48));
        bec = Mth.lerp(0.16F, bec, picore() ? 1 : 0);
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override
    protected void checkFallDamage(double y, boolean onGround, net.minecraft.world.level.block.state.BlockState state, BlockPos pos) {}

    @Override
    public boolean isPushable() { return kind == Kind.GRUE; }

    @Override
    protected void doPush(net.minecraft.world.entity.Entity entity) { if (kind == Kind.GRUE) super.doPush(entity); }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean touche = super.hurt(source, amount);
        if (touche && !level().isClientSide && isAlive() && kind != Kind.GRUE) decolle();
        return touche;
    }

    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(1.2); }

    @Override
    public boolean removeWhenFarAway(double distance) { return !hasCustomName(); }
}
