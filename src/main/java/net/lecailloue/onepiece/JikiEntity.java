package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Les constructions de ferraille (fruit de Kidd). */
public class JikiEntity extends PowerEntity {
    public enum Kind { SCRAP, GIBSON, BULL, BEAM }

    /** Temps de charge du Damned Punk, en ticks. */
    public static final int CHARGE = 30;

    private double ground;

    public JikiEntity(EntityType<? extends JikiEntity> type, Level level) { super(type, level); }

    private static JikiEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        JikiEntity jiki = new JikiEntity(OnePieceMod.JIKI.get(), owner.level());
        jiki.init(owner, kind.ordinal(), pos, direction);
        return jiki;
    }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** Punk Pistols : une salve de ferraille. */
    public static void pistols(Player owner) {
        LivingEntity target = Moves.aimedTarget(owner, 20);
        for (int i = 0; i < 9; i++) {
            Vec3 right = Vec3.directionFromRotation(0, owner.getYRot() + 90);
            Vec3 start = owner.position().add(right.scale((i % 3 - 1) * 0.6)).add(0, 1.3 + (i / 3) * 0.25, 0);
            Vec3 aim = target != null ? target.getBoundingBox().getCenter() : owner.getEyePosition().add(owner.getLookAngle().scale(14));
            JikiEntity scrap = create(owner, Kind.SCRAP, start, aim.subtract(start));
            scrap.setAux(i * 2);
            owner.level().addFreshEntity(scrap);
        }
    }

    /** Punk Gibson : un bras geant de ferraille. */
    public static void gibson(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        owner.level().addFreshEntity(create(owner, Kind.GIBSON, owner.position().add(0, 1.2, 0), flat));
    }

    /** Punk Corna Dio : un taureau de metal qui charge. */
    public static void bull(Player owner) {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        JikiEntity bull = create(owner, Kind.BULL, owner.position().add(flat.scale(1.5)), flat);
        bull.ground = owner.getY();
        owner.level().addFreshEntity(bull);
    }

    /** Damned Punk : canon electromagnetique, charge puis tire tout droit. */
    public static void beam(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.BEAM, owner.getEyePosition(), owner.getLookAngle()));
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1.5F, 1.6F);
    }

    @Override
    protected void act() {
        if (kind() == Kind.SCRAP && tickCount <= aux()) return;
        age++;
        switch (kind()) {
            case SCRAP -> scrap();
            case GIBSON -> gibson();
            case BULL -> charge();
            case BEAM -> fire();
        }
    }

    private void scrap() {
        Vec3 next = position().add(direction.scale(1.5));
        if (level().clip(new ClipContext(position(), next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS
                || next.distanceTo(origin) > 18) {
            discard();
            return;
        }
        int before = hit.size();
        strikeBox(getBoundingBox().expandTowards(direction.scale(1.5)).inflate(0.2), 4, 0.2);
        setPos(next.x, next.y, next.z);
        if (hit.size() > before) {
            level().playSound(null, blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.3F, 1.8F);
            discard();
        }
    }

    private void gibson() {
        setPos(owner.getX(), owner.getY() + 1.2, owner.getZ());
        if (age == 10) {
            for (double d = 1.5; d <= 7; d += 1.0) {
                Vec3 at = position().add(direction.scale(d));
                strikeBox(new AABB(at, at).inflate(1.3, 1.6, 1.3), 16, 1.5);
            }
            Vec3 end = position().add(direction.scale(6.5));
            if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.EXPLOSION, end.x, end.y, end.z, 2, 0.5, 0.5, 0.5, 0);
            level().playSound(null, blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 1F, 0.6F);
        }
        if (age > 22) discard();
    }

    private void charge() {
        double x = getX() + direction.x * 0.8, z = getZ() + direction.z * 0.8;
        double y = ground;
        if (!free(x, y, z)) y += 1;
        if (!free(x, y, z) || position().distanceTo(origin) > 20) {
            discard();
            return;
        }
        for (int i = 0; i < 2 && free(x, y - 0.5, z); i++) y -= 0.5;
        ground = y;
        setPos(x, y, z);
        strikeBox(new AABB(x - 1.4, y, z - 1.4, x + 1.4, y + 2.2, z + 1.4), 14, 1.8);
        if (age % 4 == 0) level().playSound(null, blockPosition(), SoundEvents.IRON_GOLEM_STEP, SoundSource.PLAYERS, 1F, 0.8F);
    }

    private boolean free(double x, double y, double z) {
        return level().noCollision(new AABB(x - 0.4, y + 0.05, z - 0.4, x + 0.4, y + 0.9, z + 0.4));
    }

    private void fire() {
        if (age < CHARGE) {
            // le canon suit le regard pendant la charge
            direction = owner.getLookAngle().normalize();
            Vec3 muzzle = owner.getEyePosition().add(direction.scale(1.8)).add(0, -0.4, 0);
            setPos(muzzle.x, muzzle.y, muzzle.z);
            face(direction);
            if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.ELECTRIC_SPARK, muzzle.x, muzzle.y, muzzle.z, 4, 0.3, 0.3, 0.3, 0.1);
            return;
        }
        if (age == CHARGE) {
            // le tir va la ou pointe le viseur, meme si le canon est un peu plus bas
            Vec3 start = owner.getEyePosition();
            Vec3 to = start.add(owner.getLookAngle().scale(32));
            HitResult wall = level().clip(new ClipContext(start, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (wall.getType() != HitResult.Type.MISS) to = wall.getLocation();
            direction = to.subtract(position()).normalize();
            face(direction);
            setValue((float) position().distanceTo(to));
            // tout ce qui se trouve entre le lanceur et le bout du tir est touche
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(start, to).inflate(2))) {
                if (Moves.canHit(owner, target) && target.getBoundingBox().inflate(1.0).clip(start, to).isPresent() && hit.add(target.getId())) {
                    strike(target, 32, 1.5);
                }
            }
            if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.EXPLOSION, to.x, to.y, to.z, 3, 0.6, 0.6, 0.6, 0);
            level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 2F, 0.8F);
        }
        if (age > CHARGE + 12) discard();
    }
}
