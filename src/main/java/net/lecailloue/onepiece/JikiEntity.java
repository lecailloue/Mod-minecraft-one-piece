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

/** Les constructions de ferraille (fruit de Kidd) : chacune s'assemble, agit, puis se disloque (dessin : JikiRenderer). */
public class JikiEntity extends PowerEntity {
    public enum Kind { SCRAP, GIBSON, BULL, BEAM, PISTOLS, ATTRACT, REPEL }

    /** Le taureau, en ticks : il s'assemble, puis il charge ; au bout, il se disloque. */
    public static final int RISE = 12, WRECK = 14;
    /** Le canon magnetique, en ticks : il s'assemble, se charge, puis tire pendant une seconde (l'animation de tir en dure presque deux). */
    public static final int ASSEMBLE = 30, CHARGE = 60, FIRE = 34;
    public static final double RANGE = 32;

    private double ground;

    public JikiEntity(EntityType<? extends JikiEntity> type, Level level) { super(type, level); }

    private static JikiEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        JikiEntity jiki = new JikiEntity(OnePieceMod.JIKI.get(), owner.level());
        jiki.init(owner, kind.ordinal(), pos, direction);
        return jiki;
    }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** Ce que la ferraille construit autour du lanceur, et qui le suit. */
    private static void hold(Player owner, Kind kind) {
        owner.level().addFreshEntity(create(owner, kind, owner.position(), Vec3.directionFromRotation(0, owner.getYRot())));
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.ANVIL_PLACE, SoundSource.PLAYERS, 0.6F, 1.5F);
    }

    /** Punk Pistols : deux canons aux epaules tirent boulons, ecrous et engrenages la ou le joueur regarde. */
    public static void pistols(Player owner) { hold(owner, Kind.PISTOLS); }

    /** Punk Gibson : un bras geant de ferraille. */
    public static void gibson(Player owner) { hold(owner, Kind.GIBSON); }

    /** Attract : un aimant geant. */
    public static void attract(Player owner) { hold(owner, Kind.ATTRACT); }

    /** Repel : une couronne de metal qui eclate. */
    public static void repel(Player owner) { hold(owner, Kind.REPEL); }

    /** Punk Corna Dio : un taureau de metal qui charge. */
    public static void bull(Player owner) { hold(owner, Kind.BULL); }

    /** Le canon magnetique : le bras gauche devient un canon, qui se charge puis tire la ou le joueur regarde. */
    public static void beam(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.BEAM, owner.getEyePosition(), owner.getLookAngle()));
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1.5F, 1.6F);
        // c'est lourd
        owner.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, CHARGE + 20, 1, true, false, false));
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case SCRAP -> scrap();
            case GIBSON -> gibson();
            case BULL -> charge();
            case BEAM -> fire();
            case PISTOLS -> salvo();
            case ATTRACT, REPEL -> field();
        }
    }

    /** Neuf tirs, un tous les deux ticks, a droite puis a gauche ; "aux" dit quelle piece part. */
    private void salvo() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (age > 30) discard();
        if (age < 4 || age > 20 || age % 2 != 0) return;
        int shot = (age - 4) / 2;
        float big = owner.getScale();
        Vec3 eye = owner.getEyePosition(), look = owner.getLookAngle(), side = Vec3.directionFromRotation(0, owner.getYRot() + (shot % 2 == 0 ? 90 : -90));
        Vec3 muzzle = owner.position().add(side.scale(0.94 * big)).add(0, 1.47 * big, 0).add(look.scale(1.2 * big));
        // pas de tir a travers le mur contre lequel on est colle
        Vec3 start = rayEnd(owner, eye, muzzle.subtract(eye).normalize(), muzzle.distanceTo(eye));
        LivingEntity target = Moves.aimedTarget(owner, 20);
        Vec3 aim = target != null ? target.getBoundingBox().getCenter() : eye.add(look.scale(14));
        JikiEntity scrap = create(owner, Kind.SCRAP, start, aim.subtract(start));
        scrap.setAux(shot);
        level().addFreshEntity(scrap);
        level().playSound(null, blockPosition(), SoundEvents.CROSSBOW_SHOOT, SoundSource.PLAYERS, 0.7F, 0.6F + shot * 0.03F);
        if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.ELECTRIC_SPARK, start.x, start.y, start.z, 3, 0.1, 0.1, 0.1, 0.1);
    }

    /** L'aimant et la couronne agissent une fois assembles. */
    private void field() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (age == 5 && owner instanceof net.minecraft.server.level.ServerPlayer player) {
            if (kind() == Kind.ATTRACT) Magnet.attract(player);
            else Magnet.repel(player);
        }
        if (age > (kind() == Kind.ATTRACT ? 28 : 24)) discard();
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
        if (age > 26) discard();
    }

    private void charge() {
        // au bout de sa course, il tombe en morceaux
        if (aux() > 0) {
            if (tickCount - aux() >= WRECK) discard();
            return;
        }
        if (age < RISE) {
            // il s'assemble devant le lanceur, qui le dirige encore
            direction = Vec3.directionFromRotation(0, owner.getYRot());
            double ahead = 3;
            while (ahead > 0.5 && !free(owner.getX() + direction.x * ahead, owner.getY(), owner.getZ() + direction.z * ahead)) ahead -= 0.5;
            setPos(owner.getX() + direction.x * ahead, owner.getY(), owner.getZ() + direction.z * ahead);
            face(direction);
            origin = position();
            ground = owner.getY();
            if (age % 3 == 1) level().playSound(null, blockPosition(), SoundEvents.ANVIL_PLACE, SoundSource.PLAYERS, 0.4F, 0.8F + age * 0.04F);
            if (age == RISE - 2) level().playSound(null, blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.PLAYERS, 1F, 0.8F);
            return;
        }
        double x = getX() + direction.x * 0.8, z = getZ() + direction.z * 0.8;
        double y = ground;
        if (!free(x, y, z)) y += 1;
        if (!free(x, y, z) || position().distanceTo(origin) > 20) {
            setAux(tickCount);
            level().playSound(null, blockPosition(), SoundEvents.ANVIL_DESTROY, SoundSource.PLAYERS, 1F, 0.7F);
            if (level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.EXPLOSION, getX() + direction.x * 2, getY() + 1.6, getZ() + direction.z * 2, 3, 0.6, 0.6, 0.6, 0);
            return;
        }
        for (int i = 0; i < 2 && free(x, y - 0.5, z); i++) y -= 0.5;
        ground = y;
        setPos(x, y, z);
        strikeBox(new AABB(x - 1.4, y, z - 1.4, x + 1.4, y + 2.6, z + 1.4), 14, 1.8);
        if (age % 4 == 0) level().playSound(null, blockPosition(), SoundEvents.IRON_GOLEM_STEP, SoundSource.PLAYERS, 1F, 0.8F);
    }

    private boolean free(double x, double y, double z) {
        return level().noCollision(new AABB(x - 0.4, y + 0.05, z - 0.4, x + 0.4, y + 0.9, z + 0.4));
    }

    private void fire() {
        direction = owner.getLookAngle().normalize();
        setPos(owner.getX(), owner.getY() + 1.3, owner.getZ());
        face(direction);
        Vec3 muzzle = owner.getEyePosition().add(direction.scale(3.6)).add(0, -0.5, 0);
        if (age < ASSEMBLE && age % 6 == 1) level().playSound(null, blockPosition(), SoundEvents.ANVIL_PLACE, SoundSource.PLAYERS, 0.3F, 1.2F + age * 0.02F);
        if (age == ASSEMBLE) level().playSound(null, blockPosition(), SoundEvents.BEACON_POWER_SELECT, SoundSource.PLAYERS, 1.6F, 0.7F);
        if (age > ASSEMBLE && age < CHARGE && level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.ELECTRIC_SPARK, muzzle.x, muzzle.y, muzzle.z, 4, 0.5, 0.5, 0.5, 0.1);
        int since = age - CHARGE;
        if (since == 0) {
            level().playSound(null, blockPosition(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.PLAYERS, 2F, 0.8F);
            // le recul
            owner.setDeltaMovement(owner.getDeltaMovement().add(direction.x * -0.5, 0.1, direction.z * -0.5));
            owner.hurtMarked = true;
        }
        if (since >= 0 && since <= 20 && since % 4 == 0) ray(since == 0);
        if (since > FIRE) discard();
    }

    /** Le rayon touche tout ce qui se trouve entre le tireur et le mur ; il suit son regard pendant une seconde. */
    private void ray(boolean first) {
        Vec3 start = owner.getEyePosition(), to = start.add(direction.scale(RANGE));
        HitResult wall = level().clip(new ClipContext(start, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        if (wall.getType() != HitResult.Type.MISS) to = wall.getLocation();
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(start, to).inflate(2))) {
            if (Moves.canHit(owner, target) && target.getBoundingBox().inflate(1).clip(start, to).isPresent()) strike(target, first ? 22 : 4, first ? 1.2 : 0);
        }
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.EXPLOSION, to.x, to.y, to.z, first ? 3 : 1, 0.6, 0.6, 0.6, 0);
            server.sendParticles(ParticleTypes.ELECTRIC_SPARK, to.x, to.y, to.z, 12, 0.6, 0.6, 0.6, 0.4);
        }
    }

    @Override
    public void tick() {
        super.tick();
        // le corps se tourne avec le canon
        if (level().isClientSide && kind() == Kind.BEAM && level().getEntity(ownerId()) instanceof LivingEntity shooter) shooter.yBodyRot = shooter.yHeadRot;
    }
}
