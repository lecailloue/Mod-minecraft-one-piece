package net.lecailloue.onepiece;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Un bras ou une jambe de caoutchouc : l'epaule est la position de l'entite, la direction sa rotation, et la
 * longueur et l'epaisseur sont synchronisees. Tout est pilote par GumForm ; l'entite ne fait que se montrer.
 */
public class GumEntity extends Entity {
    private static final EntityDataAccessor<Integer> OWNER = SynchedEntityData.defineId(GumEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIMB = SynchedEntityData.defineId(GumEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> LENGTH = SynchedEntityData.defineId(GumEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> THICK = SynchedEntityData.defineId(GumEntity.class, EntityDataSerializers.FLOAT);

    public Player owner;

    public GumEntity(EntityType<? extends GumEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    public static GumEntity create(Player owner, PartEntity.Limb limb) {
        GumEntity gum = new GumEntity(OnePieceMod.GUM.get(), owner.level());
        gum.owner = owner;
        gum.entityData.set(OWNER, owner.getId());
        gum.entityData.set(LIMB, limb.ordinal());
        gum.setPos(owner.position());
        owner.level().addFreshEntity(gum);
        return gum;
    }

    /** Place le membre : epaule, direction (vecteur), longueur en blocs, epaisseur (1 : normale). */
    public void aim(Vec3 shoulder, Vec3 dir, float length, float thick) {
        Vec3 n = dir.lengthSqr() < 1.0E-6 ? new Vec3(0, 0, 1) : dir.normalize();
        this.setPos(shoulder.x, shoulder.y, shoulder.z);
        this.setYRot((float) (net.minecraft.util.Mth.atan2(-n.x, n.z) * net.minecraft.util.Mth.RAD_TO_DEG));
        this.setXRot((float) (net.minecraft.util.Mth.atan2(-n.y, n.horizontalDistance()) * net.minecraft.util.Mth.RAD_TO_DEG));
        this.entityData.set(LENGTH, length);
        this.entityData.set(THICK, thick);
    }

    public int ownerId() { return entityData.get(OWNER); }

    public PartEntity.Limb limb() { return PartEntity.Limb.values()[entityData.get(LIMB)]; }

    public float length() { return entityData.get(LENGTH); }

    public float thick() { return entityData.get(THICK); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(OWNER, -1).define(LIMB, 0).define(LENGTH, 1F).define(THICK, 1F);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) return;
        if (owner == null || !owner.isAlive() || owner.isRemoved() || owner.level() != level()) discard();
    }

    /** Un bras de vingt blocs doit rester visible meme quand son epaule est hors de l'ecran. */
    @Override
    public AABB getBoundingBoxForCulling() {
        double reach = length() + 2;
        return new AABB(getX() - reach, getY() - reach, getZ() - reach, getX() + reach, getY() + reach, getZ() + reach);
    }

    @Override public boolean shouldRenderAtSqrDistance(double distance) { return distance < 160 * 160; }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
}
