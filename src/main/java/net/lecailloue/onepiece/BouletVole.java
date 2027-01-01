package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.Set;

/** Le boulet du geolier, quand un joueur s'en sert : il part et revient en tirant sa prise, ou il fait le tour de son porteur. Dessin : client/BouletVoleRenderer. */
public class BouletVole extends Entity {
    private static final EntityDataAccessor<Integer> PORTEUR = SynchedEntityData.defineId(BouletVole.class, EntityDataSerializers.INT);
    private static final int TOURS = 18;
    private static final double LOIN = 13;
    private final Set<Integer> touches = new HashSet<>();
    private LivingEntity prise;
    private Vec3 sens = Vec3.ZERO;
    private boolean tourne, revient;
    private float cap;

    public BouletVole(EntityType<? extends BouletVole> type, Level level) {
        super(type, level);
        noPhysics = true;
    }

    static void lance(ServerLevel level, Player p, boolean tourne) {
        BouletVole b = OnePieceMod.BOULET_VOLE.get().create(level);
        b.entityData.set(PORTEUR, p.getId());
        b.tourne = tourne;
        b.sens = p.getLookAngle();
        b.cap = p.getYRot();
        Vec3 o = tourne ? b.place(p, 0) : p.getEyePosition().add(b.sens.scale(0.8)).add(0, -0.5, 0);
        b.moveTo(o.x, o.y, o.z, 0, 0);
        level.addFreshEntity(b);
    }

    /** Le porteur, s'il est encore la. */
    public Player porteur() { return level().getEntity(entityData.get(PORTEUR)) instanceof Player p ? p : null; }

    private Vec3 place(Player p, float t) {
        double a = Math.toRadians(cap - 100 + 460 * t / TOURS), r = 1.4 + 2.2 * Math.sin(Math.PI * Mth.clamp(t / TOURS, 0.08, 0.92));
        return p.position().add(-Math.sin(a) * r, 0.25, Math.cos(a) * r);
    }

    @Override
    public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel server)) return;
        Player p = porteur();
        if (p == null || !p.isAlive() || tickCount > 70 || !p.getMainHandItem().is(OnePieceMod.BOULET_GEOLIER.get())) {
            discard();
            return;
        }
        Vec3 avant = position(), la;
        if (tourne) {
            if (tickCount > TOURS) {
                discard();
                return;
            }
            la = place(p, tickCount);
            if (tickCount % 4 == 0) server.sendParticles(ParticleTypes.CLOUD, la.x, la.y + 0.3, la.z, 1, 0.1, 0.1, 0.1, 0.01);
        } else if (!revient) {
            la = avant.add(sens.scale(1.35));
            var mur = level().clip(new ClipContext(avant.add(0, 0.4, 0), la.add(0, 0.4, 0).add(sens.scale(0.4)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (mur.getType() != HitResult.Type.MISS) {
                la = mur.getLocation().subtract(sens.scale(0.5)).add(0, -0.4, 0);
                level().playSound(null, blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.8F, 0.7F);
                server.sendParticles(ParticleTypes.CRIT, la.x, la.y + 0.4, la.z, 14, 0.2, 0.2, 0.2, 0.4);
                revient = true;
            }
            if (la.distanceTo(p.getEyePosition()) > LOIN) revient = true;
        } else {
            Vec3 d = p.getEyePosition().add(0, -0.7, 0).subtract(avant);
            if (d.length() < 1.6) {
                discard();
                return;
            }
            la = avant.add(d.normalize().scale(1.25));
        }
        setPos(la.x, la.y, la.z);
        float mal = (float) p.getAttributeValue(Attributes.ATTACK_DAMAGE) * (tourne ? 0.8F : 0.9F);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(avant, la.add(0, 0.8, 0)).inflate(tourne ? 0.9 : 0.6), e -> e != p && e.isAlive() && !e.isAlliedTo(p) && !(e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() == p))) {
            if (!touches.add(e.getId())) continue;
            e.invulnerableTime = 0;
            if (!e.hurt(damageSources().playerAttack(p), mal)) continue;
            level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.PLAYERS, 1.2F, 0.6F);
            Vec3 loin = e.position().subtract(p.position()).multiply(1, 0, 1).normalize();
            if (tourne) pousse(e, new Vec3(loin.x * 1.1, 0.4, loin.z * 1.1));
            else if (!revient && e.getBbWidth() < 1.8 && e.isAlive()) {
                prise = e;
                revient = true;
                level().playSound(null, e.blockPosition(), SoundEvents.CHAIN_HIT, SoundSource.PLAYERS, 1.6F, 0.6F);
            }
        }
        if (prise != null && revient) {
            if (!prise.isAlive() || prise.distanceTo(this) > 4) prise = null;
            else if (prise.distanceTo(p) > 2.4) {
                Vec3 v = la.subtract(prise.position());
                double tient = 1 - prise.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
                prise.setDeltaMovement(v.scale(0.75 * tient));
                prise.hurtMarked = true;
                prise.fallDistance = 0;
            }
        }
    }

    private static void pousse(LivingEntity e, Vec3 v) {
        double tient = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(v.scale(tient)));
        e.hurtMarked = true;
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder builder) { builder.define(PORTEUR, 0); }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean shouldBeSaved() { return false; }

    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(16); }
}
