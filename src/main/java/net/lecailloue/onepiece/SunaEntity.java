package net.lecailloue.onepiece;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Le Suna Suna no Mi : lames de sable, tornade, sables mouvants et main qui desseche. */
public class SunaEntity extends PowerEntity {
    public enum Kind { SPADA, TORNADO, PIT, GRANDE, DRAIN }

    public static final int SPADA_TIME = 18, TORNADO_TIME = 110, PIT_TIME = 120, GRANDE_TIME = 22, DRAIN_TIME = 26;
    /** Ground Death : la main attrape au 4e tick, a 5 blocs au plus. */
    private static final int GRAB_AT = 4;
    private static final double GRAB = 5;
    public static final double PIT_RADIUS = 6.5, GRANDE_LENGTH = 16;

    private int life;
    private LivingEntity held;

    public SunaEntity(EntityType<? extends SunaEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static SunaEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        SunaEntity sand = new SunaEntity(OnePieceMod.SUNA.get(), owner.level());
        sand.init(owner, kind.ordinal(), pos, direction);
        return sand;
    }

    private static Vec3 flat(Player owner) { return Vec3.directionFromRotation(0, owner.getYRot()); }

    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
        return kind() == Kind.TORNADO ? getBoundingBox().inflate(12, 0, 12).expandTowards(0, TORNADO_HEIGHT + 4, 0) : super.getBoundingBoxForCulling();
    }

    private void dust(Vec3 at, int count, double spread) {
        spray(new BlockParticleOption(ParticleTypes.FALLING_DUST, Blocks.SAND.defaultBlockState()), at, count, spread, 0);
    }

    /** Desert Spada : une lame de sable file au ras du sol. */
    public static void spada(Player owner) {
        Vec3 way = flat(owner);
        SunaEntity blade = create(owner, Kind.SPADA, owner.position().add(way.scale(1.5)), way);
        owner.level().addFreshEntity(blade);
        blade.play(SoundEvents.SAND_BREAK, 3F, 0.6F);
        blade.play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.6F);
    }

    /** Sables : une tempete de sable qui avance en emportant tout. */
    public static void sables(Player owner) {
        Vec3 way = flat(owner);
        SunaEntity tornado = create(owner, Kind.TORNADO, owner.position().add(way.scale(3)), way);
        owner.level().addFreshEntity(tornado);
        tornado.play(SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 3F, 0.5F);
    }

    /** Desert Girasole : le sol devient un gouffre de sable. */
    public static void girasole(Player owner) {
        SunaEntity pit = create(owner, Kind.PIT, aimPoint(owner, 28), flat(owner));
        owner.level().addFreshEntity(pit);
        pit.play(SoundEvents.SAND_BREAK, 3F, 0.4F);
    }

    /** Desert Grande Espada : une immense lame de sable s'abat devant lui. */
    public static void grandeEspada(Player owner) {
        SunaEntity blade = create(owner, Kind.GRANDE, owner.position(), flat(owner));
        owner.level().addFreshEntity(blade);
        blade.play(SoundEvents.SAND_PLACE, 3F, 0.4F);
    }

    /** Ground Death : sa main droite boit toute l'eau de la cible et la lui rend en sante. "value" : a quelle distance elle s'arrete. */
    public static void drain(Player owner) {
        SunaEntity hand = create(owner, Kind.DRAIN, owner.position(), owner.getLookAngle());
        hand.setValue((float) hand.reach());
        owner.level().addFreshEntity(hand);
        hand.play(SoundEvents.SAND_BREAK, 2F, 1.5F);
    }

    private java.util.List<LivingEntity> within() {
        Vec3 eye = owner.getEyePosition();
        return crossed(eye, eye.add(owner.getLookAngle().scale(GRAB)), 0.6);
    }

    private double reach() {
        return within().stream().mapToDouble(target -> target.getBoundingBox().getCenter().distanceTo(owner.getEyePosition())).min().orElse(GRAB);
    }

    private void drain() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        Vec3 eye = owner.getEyePosition();
        // elle tient sa victime, ou elle suit le regard
        boolean holding = held != null && held.isAlive() && held.distanceTo(owner) < GRAB + 2;
        face(holding ? held.getBoundingBox().getCenter().subtract(eye).normalize() : owner.getLookAngle());
        if (holding) setValue((float) held.getBoundingBox().getCenter().distanceTo(eye));
        if (life == GRAB_AT) {
            setValue((float) reach());
            for (LivingEntity target : within()) {
                if (held == null || target.distanceTo(owner) < held.distanceTo(owner)) held = target;
                strike(target, 16, 0);
                target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 160, 1, false, false), owner);
                target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 2, false, false), owner);
                target.addEffect(new MobEffectInstance(MobEffects.HUNGER, 200, 2, false, false), owner);
                owner.heal(8);
                dust(target.getBoundingBox().getCenter(), 40, 0.4);
            }
            play(SoundEvents.SAND_BREAK, 2F, 1.1F);
        }
        if (life > DRAIN_TIME) discard();
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case SPADA -> spada();
            case TORNADO -> tornado();
            case PIT -> pit();
            case GRANDE -> grande();
            case DRAIN -> drain();
        }
    }

    private void spada() {
        Vec3 next = position().add(direction.scale(1.1));
        setPos(next.x, next.y, next.z);
        dust(next.add(0, 0.3, 0), 6, 0.4);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next.add(0, 2.5, 0)).inflate(1.3, 0.5, 1.3))) {
            if (!Moves.canHit(owner, target) || !hit.add(target.getId())) continue;
            strike(target, 15, 1.0);
        }
        if (life >= SPADA_TIME) discard();
    }

    /** La hauteur de la tornade et son rayon a une hauteur donnee (partages avec le dessin). */
    public static final double TORNADO_HEIGHT = 24;

    public static double tornadoRadius(double height) {
        return 1.6 + 6.4 * Math.pow(Math.max(0, Math.min(1, height / TORNADO_HEIGHT)), 1.5);
    }

    private void tornado() {
        Vec3 next = position().add(direction.scale(0.25));
        setPos(next.x, next.y, next.z);
        dust(next.add(0, 1, 0), 14, 5);
        dust(next.add(0, 10, 0), 8, 4);
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(next, next.add(0, TORNADO_HEIGHT, 0)).inflate(8, 1, 8))) {
            if (!Moves.canHit(owner, target)) continue;
            double high = target.getY() - next.y;
            Vec3 out = target.position().subtract(next).multiply(1, 0, 1);
            if (high > TORNADO_HEIGHT || out.length() > tornadoRadius(high) + 1.2) continue;
            if (target.getMaxHealth() <= 100) {
                // emporte en tournant, de plus en plus haut
                Vec3 round = new Vec3(-out.z, 0, out.x).normalize();
                Vec3 in = out.normalize().scale(-0.2);
                target.setDeltaMovement(round.x * 0.5 + in.x, high < TORNADO_HEIGHT - 5 ? 0.3 : 0.04, round.z * 0.5 + in.z);
                target.hurtMarked = true;
                target.fallDistance = 0;
            }
            if (life % 10 == 1) strike(target, 5, 0);
        }
        if (life % 15 == 1) play(SoundEvents.SAND_BREAK, 3F, 0.5F);
        if (life % 30 == 1) play(SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 2F, 0.4F);
        if (life >= TORNADO_TIME) discard();
    }

    private void pit() {
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class,
                new AABB(position(), position()).inflate(PIT_RADIUS, 2, PIT_RADIUS))) {
            Vec3 to = position().subtract(target.position()).multiply(1, 0, 1);
            if (!Moves.canHit(owner, target) || to.length() > PIT_RADIUS) continue;
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 5, false, false), owner);
            if (target.getMaxHealth() <= 100 && to.length() > 0.8) {
                target.setDeltaMovement(to.normalize().scale(0.09).add(0, Math.min(0, target.getDeltaMovement().y), 0));
                target.hurtMarked = true;
            }
            if (life % 20 == 2) strike(target, 4, 0);
        }
        if (life % 4 == 0) dust(position().add(0, 0.4, 0), 6, PIT_RADIUS * 0.4);
        if (life >= PIT_TIME) discard();
    }

    private void grande() {
        // la lame monte puis s'abat
        if (life == 10) {
            Vec3 end = position().add(direction.scale(GRANDE_LENGTH));
            for (LivingEntity target : crossed(position().add(0, 1, 0), end.add(0, 1, 0), 1.4)) strike(target, 26, 1.4);
            for (double d = 2; d < GRANDE_LENGTH; d += 2) dust(position().add(direction.scale(d)).add(0, 0.6, 0), 25, 0.8);
            play(SoundEvents.GENERIC_EXPLODE.value(), 1.5F, 0.8F);
            play(SoundEvents.SAND_BREAK, 3F, 0.5F);
        }
        if (life >= GRANDE_TIME) discard();
    }
}
