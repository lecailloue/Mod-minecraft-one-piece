package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Le Pika Pika no Mi : laser, pluie de joyaux, coup de pied et deplacement a la vitesse de la lumiere. */
public class PikaEntity extends PowerEntity {
    public enum Kind { BEAM, BULLET, MIRROR }

    public static final int BEAM_TIME = 9, MIRROR_TIME = 12, BULLETS = 30;

    private int life;
    private Vec3 goal = Vec3.ZERO;

    public PikaEntity(EntityType<? extends PikaEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static PikaEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        PikaEntity light = new PikaEntity(OnePieceMod.PIKA.get(), owner.level());
        light.init(owner, kind.ordinal(), pos, direction);
        return light;
    }

    /** Un rayon de lumiere d'un point a un autre ("value" : sa longueur). */
    private static PikaEntity beam(Player owner, Vec3 from, Vec3 to) {
        PikaEntity light = create(owner, Kind.BEAM, from, to.subtract(from));
        light.setValue((float) to.distanceTo(from));
        owner.level().addFreshEntity(light);
        return light;
    }

    private static void mirror(Player owner, Vec3 at, Vec3 facing) {
        owner.level().addFreshEntity(create(owner, Kind.MIRROR, at, facing));
    }

    private static Vec3 finger(Player owner) {
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        return owner.getEyePosition().add(owner.getLookAngle().scale(0.8)).add(side.scale(0.35)).add(0, -0.3, 0);
    }

    /** Un laser tire du bout du doigt, qui explose a l'arrivee. */
    public static void laser(Player owner) {
        Vec3 from = finger(owner);
        Vec3 to = rayEnd(owner, owner.getEyePosition(), owner.getLookAngle(), 48);
        PikaEntity light = beam(owner, from, to);
        light.play(SoundEvents.BEACON_POWER_SELECT, 1.5F, 2F);
        light.play(SoundEvents.FIREWORK_ROCKET_BLAST, 1.5F, 1.4F);
        for (LivingEntity target : light.crossed(from, to, 0.5)) {
            light.strike(target, 14, 0.5);
            light.hit.add(target.getId());
        }
        light.blast(to, 3, 8, 0.8, 0);
        light.spray(ParticleTypes.EXPLOSION, to, 2, 0.5, 0);
        light.spray(ParticleTypes.END_ROD, to, 30, 0.3, 0.25);
    }

    /** Yata no Kagami : il rebondit sur un miroir et reapparait tres loin. */
    public static void yata(Player owner) {
        Vec3 from = owner.position();
        Vec3 look = owner.getLookAngle();
        Vec3 to = reach(owner, look, 36);
        Vec3 up = new Vec3(0, 1, 0);
        mirror(owner, from.add(up), look);
        beam(owner, from.add(up), to.add(up)).play(SoundEvents.AMETHYST_BLOCK_CHIME, 2F, 2F);
        mirror(owner, to.add(up), look);
        owner.teleportTo(to.x, to.y, to.z);
        owner.fallDistance = 0;
    }

    /** Un coup de pied a la vitesse de la lumiere : il est deja devant sa cible. */
    public static void kick(Player owner, LivingEntity target) {
        Vec3 from = owner.position();
        Vec3 flat = target.position().subtract(from).multiply(1, 0, 1).normalize();
        Vec3 to = target.position().subtract(flat.scale(1.5));
        Vec3 up = new Vec3(0, 1, 0);
        PikaEntity light = beam(owner, from.add(up), to.add(up));
        if (owner.level().noCollision(owner, owner.getBoundingBox().move(to.subtract(from)).deflate(0.05))) {
            owner.teleportTo(to.x, to.y, to.z);
            owner.fallDistance = 0;
        }
        // "aux" : ce n'est pas un miroir, c'est l'eclat du coup
        PikaEntity hit = create(owner, Kind.MIRROR, target.getBoundingBox().getCenter(), flat);
        hit.setAux(1);
        owner.level().addFreshEntity(hit);
        light.strike(target, 18, 0);
        target.knockback(2.5, -flat.x, -flat.z);
        light.spray(ParticleTypes.FLASH, target.getBoundingBox().getCenter(), 1, 0, 0);
        light.play(SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, 2F, 1.2F);
    }

    /** Yasakani no Magatama : une pluie de balles de lumiere. */
    public static void yasakani(Player owner) {
        Vec3 aim = aimPoint(owner, 36).add(0, 0.8, 0);
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() + 90);
        for (int i = 0; i < BULLETS; i++) {
            // autour de lui, en eventail au-dessus des epaules
            double a = Math.PI * (i % 10) / 9;
            Vec3 start = owner.getEyePosition().add(side.scale(Math.cos(a) * 2.2)).add(0, Math.sin(a) * 1.6 - 0.2, 0);
            PikaEntity bullet = create(owner, Kind.BULLET, start, aim.subtract(start));
            bullet.goal = aim;
            // "aux" : le retard avant le depart
            bullet.setAux(4 + i);
            owner.level().addFreshEntity(bullet);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.BEACON_ACTIVATE,
                net.minecraft.sounds.SoundSource.PLAYERS, 2F, 2F);
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case BEAM -> {
                if (life > BEAM_TIME) discard();
            }
            case MIRROR -> {
                if (life > MIRROR_TIME) discard();
            }
            case BULLET -> bullet();
        }
    }

    private void bullet() {
        if (life <= aux()) {
            if (life == aux()) {
                Vec3 spread = new Vec3(random.nextGaussian(), random.nextGaussian() * 0.4, random.nextGaussian()).scale(1.3);
                direction = goal.add(spread).subtract(position()).normalize();
                face(direction);
                play(SoundEvents.FIREWORK_ROCKET_BLAST, 0.5F, 2F);
            }
            return;
        }
        Vec3 next = position().add(direction.scale(2));
        setPos(next.x, next.y, next.z);
        boolean touched = !crossed(position().subtract(direction.scale(2)), position(), 0.5).isEmpty();
        if (touched || inWall() || life - aux() > 24) {
            blast(position(), 1.6, 5, 0.2, 0);
            spray(ParticleTypes.END_ROD, position(), 5, 0.1, 0.15);
            spray(ParticleTypes.FIREWORK, position(), 4, 0.2, 0.1);
            discard();
        }
    }
}
