package net.lecailloue.onepiece.ship;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ItemSupplier;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Un boulet de l'Ecarlate : il eclate la ou il tombe, ou juste sous la surface de la mer. Il blesse, mais n'abime ni les iles ni les bateaux. */
public final class Cannonball extends ThrowableProjectile implements ItemSupplier {
    /** D'ou il vient : il ne touche pas ceux de son bord. */
    private ShipEntity from;
    private int fuse = -1;

    public Cannonball(EntityType<? extends Cannonball> type, Level level) { super(type, level); }

    Cannonball(ShipEntity from, LivingEntity gunner, Vec3 at, Vec3 speed) {
        this(OnePieceMod.CANNONBALL.get(), from.level());
        this.from = from;
        setOwner(gunner);
        setPos(at);
        setDeltaMovement(speed);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) { }

    @Override
    protected double getDefaultGravity() { return 0.03; }

    @Override
    public void tick() {
        super.tick();
        if (isRemoved()) return;
        if (level().isClientSide) {
            if (!isInWater()) level().addParticle(ParticleTypes.SMOKE, getX(), getY() + 0.1, getZ(), 0, 0.01, 0);
            return;
        }
        if (isInWater() && fuse < 0) {
            fuse = 5;
            ((ServerLevel) level()).sendParticles(ParticleTypes.SPLASH, getX(), getY() + 0.6, getZ(), 40, 0.4, 0.2, 0.4, 0.4);
            playSound(SoundEvents.GENERIC_SPLASH, 1.4F, 0.7F);
        }
        if (fuse > 0 && --fuse == 0 || tickCount > 200) burst();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof ShipEntity) && !(target instanceof ServerPlayer player && from != null && ShipDeck.of(player) == from);
    }

    @Override
    protected void onHitEntity(EntityHitResult hit) {
        super.onHitEntity(hit);
        if (!level().isClientSide) hit.getEntity().hurt(damageSources().thrown(this, getOwner()), 14);
    }

    @Override
    protected void onHit(HitResult hit) {
        super.onHit(hit);
        if (!level().isClientSide) burst();
    }

    private void burst() {
        if (isRemoved()) return;
        discard();
        level().explode(this, getX(), getY() + 0.1, getZ(), 2.6F, Level.ExplosionInteraction.NONE);
    }

    /** On le suit des yeux depuis la barre, loin derriere le bateau. */
    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 180 * 180; }

    @Override
    public ItemStack getItem() { return new ItemStack(Items.HEAVY_CORE); }
}
