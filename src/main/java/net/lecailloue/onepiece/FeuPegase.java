package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Ce que lance l'homme pegase : une boule de feu vert (un coup d'epee la lui renvoie), une plume tranchante qui se plante, une colonne de feu annoncee par un cercle au sol, une trainee de flammes.
 * La lame du pegase lance aussi ses plumes. Le dessin : client/FeuPegaseRenderer.
 */
public class FeuPegase extends Entity {
    public static final int BOULE = 0, PLUME = 1, PILIER = 2, TRAINEE = 3;
    /** Combien de temps vit chacun (la colonne : apres son annonce ; la plume plantee, un peu plus). */
    private static final int[] VIE = {90, 70, 24, 80};
    private static final int PLANTE = 40;

    /** genre + 8 * taille + 64 * attente. */
    private static final EntityDataAccessor<Integer> QUOI = SynchedEntityData.defineId(FeuPegase.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> PLANTEE = SynchedEntityData.defineId(FeuPegase.class, EntityDataSerializers.BOOLEAN);

    private LivingEntity maitre;
    private boolean renvoyee;
    private int plante;
    private final Set<Integer> touches = new HashSet<>();

    public FeuPegase(EntityType<? extends FeuPegase> type, Level level) {
        super(type, level);
        noPhysics = true;
    }

    /** taille : pour une colonne, 1 la grande qui ne blesse pas (il change de forme). attente : son annonce, en ticks. */
    public void prepare(LivingEntity maitre, int genre, int attente, int taille) {
        this.maitre = maitre;
        entityData.set(QUOI, genre + 8 * taille + 64 * attente);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(QUOI, 0);
        builder.define(PLANTEE, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (QUOI.equals(key)) refreshDimensions();
    }

    public int genre() { return entityData.get(QUOI) & 7; }

    public int taille() { return entityData.get(QUOI) >> 3 & 7; }

    public int attente() { return entityData.get(QUOI) >> 6; }

    public boolean plantee() { return entityData.get(PLANTEE); }

    /** De 0 a 1 : sa force a cet instant (elle nait et meurt en douceur). */
    public float force(float partialTick) {
        float t = tickCount + partialTick - (genre() == PILIER ? attente() : 0), fin = VIE[genre()];
        if (genre() == PLUME) return plantee() ? Mth.clamp((plante + 12) / 12F, 0, 1) : 1;
        return Mth.clamp(t / (genre() == TRAINEE ? 6 : 3), 0, 1) * Mth.clamp((fin - t) / (genre() == TRAINEE ? 20 : 8), 0, 1);
    }

    @Override
    public EntityDimensions getDimensions(Pose pose) {
        return switch (genre()) { case BOULE -> EntityDimensions.scalable(1.1F, 1.1F); case PLUME -> EntityDimensions.scalable(0.5F, 0.5F); case PILIER -> EntityDimensions.scalable(2.4F, 5); default -> EntityDimensions.scalable(1.2F, 0.8F); };
    }

    private DamageSource source() { return maitre instanceof Player p ? damageSources().playerAttack(p) : maitre == null ? damageSources().magic() : damageSources().mobAttack(maitre); }

    private boolean vise(LivingEntity e) {
        if (!e.isAlive()) return false;
        if (renvoyee) return e instanceof HommePegase;
        if (maitre instanceof HommePegase p) return p.ennemi(e);
        return maitre instanceof Player joueur && Moves.canHit(joueur, e);
    }

    private boolean blesse(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(source(), mal)) return false;
        double held = 1 - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        int g = genre();
        Vec3 v = getDeltaMovement();
        if (g <= PLUME && !plantee()) {
            if (level() instanceof ServerLevel server) {
                vole(server, g, v);
                if (isRemoved()) return;
                v = getDeltaMovement();
            }
            if (!plantee()) setPos(getX() + v.x, getY() + v.y, getZ() + v.z);
            if (v.horizontalDistanceSqr() > 1e-4) {
                setYRot((float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG));
                setXRot((float) (-Mth.atan2(v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG));
            }
        }
        if (plantee()) plante--;
        if (level().isClientSide) {
            etincelles(g);
            return;
        }
        if (g == PLUME && plantee() ? plante < -PLANTE : tickCount > VIE[g] + attente()) {
            discard();
            return;
        }
        if (g == PILIER) colonne((ServerLevel) level());
        if (g == TRAINEE && tickCount % 5 == 0 && tickCount < VIE[g] - 14) for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.1, 0.2, 0.1), this::vise)) if (e.invulnerableTime <= 10) {
            e.hurt(source(), 3);
            e.igniteForSeconds(2);
        }
    }

    /** La boule et la plume : tout droit, jusqu'a une proie ou un mur. */
    private void vole(ServerLevel server, int g, Vec3 v) {
        if (g == PLUME && tickCount > 14) setDeltaMovement(v = v.add(0, -0.02, 0));
        Vec3 ici = position().add(0, getBbHeight() / 2, 0), la = ici.add(v);
        BlockHitResult mur = level().clip(new ClipContext(ici, la, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().expandTowards(v).inflate(0.2), this::vise)) {
            if (g == BOULE) {
                eclate(server);
                return;
            }
            if (touches.add(e.getId())) {
                blesse(e, 6, v.normalize(), 0.3, 0.1);
                server.playSound(null, blockPosition(), SoundEvents.TRIDENT_HIT, getSoundSource(), 1, 1.4F);
                discard();
                return;
            }
        }
        if (mur.getType() == HitResult.Type.MISS) return;
        if (g == BOULE) {
            setPos(mur.getLocation().subtract(v.normalize().scale(0.4)).subtract(0, getBbHeight() / 2, 0));
            eclate(server);
            return;
        }
        setPos(mur.getLocation().subtract(v.normalize().scale(0.25)).subtract(0, getBbHeight() / 2, 0));
        setDeltaMovement(Vec3.ZERO);
        entityData.set(PLANTEE, true);
        server.playSound(null, blockPosition(), SoundEvents.TRIDENT_HIT_GROUND, getSoundSource(), 0.8F, 1.5F);
    }

    private void eclate(ServerLevel server) {
        Vec3 p = position().add(0, 0.5, 0);
        HommePegase.eclat(server, p, 34);
        server.sendParticles(ParticleTypes.EXPLOSION, p.x, p.y, p.z, 1, 0, 0, 0, 0);
        server.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), getSoundSource(), 1, 1.3F);
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(2.4), this::vise)) {
            if (blesse(e, renvoyee ? 22 : 9, e.position().subtract(p).multiply(1, 0, 1).normalize(), 0.6, 0.3)) e.igniteForSeconds(3);
        }
        if (!renvoyee) {
            FeuPegase f = OnePieceMod.FEU_PEGASE.get().create(server);
            BlockPos.MutableBlockPos q = blockPosition().mutable();
            int n = 0;
            while (n++ < 3 && server.getBlockState(q).getCollisionShape(server, q).isEmpty()) q.move(0, -1, 0);
            if (n <= 3) {
                f.prepare(maitre, TRAINEE, 0, 0);
                f.moveTo(p.x, q.getY() + 1, p.z);
                server.addFreshEntity(f);
            }
        }
        discard();
    }

    /** Un cercle vert prend au sol, puis la colonne jaillit : il faut en sortir. */
    private void colonne(ServerLevel server) {
        int t = tickCount - attente();
        if (t < 0 && tickCount % 6 == 1) server.playSound(null, blockPosition(), SoundEvents.FIRE_AMBIENT, getSoundSource(), 1.4F, 0.6F + tickCount * 0.04F);
        if (t < 0 || t > 14) return;
        if (t <= 1) {
            server.playSound(null, blockPosition(), SoundEvents.BLAZE_SHOOT, getSoundSource(), 1.6F, 0.5F);
            server.playSound(null, blockPosition(), SoundEvents.FIRECHARGE_USE, getSoundSource(), 1.6F, 0.5F);
            HommePegase.eclat(server, position().add(0, 1.5, 0), 30);
        }
        if (attente() == 0) return;   // celles de ses changements ne font que l'entourer
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, getBoundingBox(), this::vise)) if (touches.add(e.getId())) {
            blesse(e, 11, e.position().subtract(position()).multiply(1, 0, 1).normalize(), 0.3, 0.8);
            e.igniteForSeconds(4);
        }
    }

    private void etincelles(int g) {
        if (g == BOULE || g == TRAINEE && random.nextInt(4) == 0 || g == PILIER && tickCount > attente() && tickCount < attente() + VIE[PILIER] - 4)
            level().addParticle(ParticleTypes.GLOW, getX() + random.nextGaussian() * 0.35, getY() + random.nextDouble() * getBbHeight(), getZ() + random.nextGaussian() * 0.35, 0, 0.06, 0);
    }

    // ------------------------------------------------------------------ un coup d'epee la renvoie

    @Override
    public boolean isPickable() { return genre() == BOULE && !renvoyee; }

    @Override
    public float getPickRadius() { return 0.8F; }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || genre() != BOULE || renvoyee || !(source.getEntity() instanceof LivingEntity e) || e == maitre) return false;
        Vec3 but = maitre == null ? null : maitre.position().add(0, maitre.getBbHeight() * 0.6, 0);
        renvoyee = true;
        maitre = e;
        Vec3 way = e.getLookAngle();
        if (but != null && but.subtract(position()).normalize().dot(way) > 0.6) way = but.subtract(position()).normalize();   // a peu pres vers lui suffit
        setDeltaMovement(way.scale(1.5));
        hurtMarked = true;
        tickCount = 1;
        level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, getSoundSource(), 1.4F, 1.4F);
        level().playSound(null, blockPosition(), SoundEvents.FIRECHARGE_USE, getSoundSource(), 1.2F, 1.4F);
        return true;
    }

    /** Pour les essais. */
    public boolean renvoyee() { return renvoyee; }

    @Override public void move(MoverType type, Vec3 way) { setPos(position().add(way)); }

    @Override protected void readAdditionalSaveData(CompoundTag tag) { discard(); }

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean shouldBeSaved() { return false; }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 96 * 96; }

    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(genre() == PILIER ? 3 : 1.4); }

    /** Tous ceux de ce monde (pour les essais). */
    static List<FeuPegase> tous(Level level, Vec3 p, double r) { return level.getEntitiesOfClass(FeuPegase.class, new AABB(p, p).inflate(r)); }
}
