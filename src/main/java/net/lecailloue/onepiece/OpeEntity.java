package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Le Ope Ope no Mi : la Room, et ce qu'on peut y faire. */
public class OpeEntity extends PowerEntity {
    public enum Kind { ROOM, TACT, SLASH, HEART, KNIFE, SWAP, LIFT }

    public static final double RADIUS = 14;
    public static final int ROOM_TIME = 600, TACT_TIME = 34, SLASH_TIME = 14, HEART_TIME = 70, KNIFE_TIME = 14, SWAP_TIME = 12;

    private int life;
    private LivingEntity patient;
    private final List<LivingEntity> lifted = new ArrayList<>();

    public OpeEntity(EntityType<? extends OpeEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static OpeEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction) {
        OpeEntity ope = new OpeEntity(OnePieceMod.OPE.get(), owner.level());
        ope.init(owner, kind.ordinal(), pos, direction);
        return ope;
    }

    /** Est-ce dans la Room ouverte par ce joueur ? */
    public static boolean inRoom(Player owner, Vec3 at) {
        OpeEntity room = Powers.session(owner).room;
        return room != null && !room.isRemoved() && room.level() == owner.level() && room.position().distanceTo(at) <= RADIUS;
    }

    /** Ouvre la Room autour de lui ; la relancer la referme. */
    public static void room(Player owner) {
        Powers.Session session = Powers.session(owner);
        if (session.room != null && !session.room.isRemoved()) {
            session.room.discard();
            session.room = null;
            return;
        }
        session.room = create(owner, Kind.ROOM, owner.position(), owner.getLookAngle());
        owner.level().addFreshEntity(session.room);
        session.room.play(SoundEvents.BEACON_ACTIVATE, 2F, 1.6F);
    }

    /** La cible doit etre visee et se trouver dans la Room. */
    private static LivingEntity patient(Player owner, double range) {
        LivingEntity target = Moves.aimedTarget(owner, range);
        if (target != null && inRoom(owner, target.position())) return target;
        if (owner instanceof ServerPlayer player) {
            player.displayClientMessage(Component.translatable("onepiecemod.no_target"), true);
        }
        return null;
    }

    private static boolean roomOpen(Player owner) {
        if (inRoom(owner, owner.position())) return true;
        if (owner instanceof ServerPlayer player) {
            player.displayClientMessage(Component.translatable("onepiecemod.no_room"), true);
        }
        return false;
    }

    private static List<LivingEntity> everyone(Player owner) {
        Vec3 centre = Powers.session(owner).room.position();
        return owner.level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate(RADIUS),
                target -> Moves.canHit(owner, target) && target.position().distanceTo(centre) <= RADIUS);
    }

    /** Shambles : il echange sa place avec celle de la cible. */
    public static boolean shambles(Player owner) {
        if (!roomOpen(owner)) return false;
        LivingEntity target = patient(owner, 30);
        if (target == null) return false;
        Vec3 mine = owner.position(), theirs = target.position();
        for (Vec3 at : new Vec3[]{mine, theirs}) {
            OpeEntity swap = create(owner, Kind.SWAP, at.add(0, 1, 0), owner.getLookAngle());
            owner.level().addFreshEntity(swap);
        }
        owner.teleportTo(theirs.x, theirs.y, theirs.z);
        target.teleportTo(mine.x, mine.y, mine.z);
        owner.fallDistance = 0;
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 3, false, false), owner);
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.5F);
        return true;
    }

    /** Takt : tout ce qui est dans la Room s'eleve, puis s'ecrase. */
    public static boolean takt(Player owner) {
        if (!roomOpen(owner)) return false;
        List<LivingEntity> targets = everyone(owner);
        if (targets.isEmpty()) return false;
        OpeEntity tact = create(owner, Kind.TACT, owner.position(), owner.getLookAngle());
        // les tres gros monstres sont trop lourds
        for (LivingEntity target : targets) if (target.getMaxHealth() <= 100) tact.lifted.add(target);
        owner.level().addFreshEntity(tact);
        // sous chacun, le plateau qui le souleve
        for (LivingEntity target : tact.lifted) {
            OpeEntity lift = create(owner, Kind.LIFT, target.position(), owner.getLookAngle());
            lift.setAux(target.getId());
            lift.patient = target;
            owner.level().addFreshEntity(lift);
        }
        tact.play(SoundEvents.ILLUSIONER_CAST_SPELL, 2F, 1.2F);
        return true;
    }

    /** Amputate : un seul coup d'epee tranche tout ce qui est dans la Room, sans tuer proprement. */
    public static boolean amputate(Player owner) {
        if (!roomOpen(owner)) return false;
        OpeEntity slash = create(owner, Kind.SLASH, owner.position().add(0, 1.2, 0), Vec3.directionFromRotation(0, owner.getYRot()));
        owner.level().addFreshEntity(slash);
        for (LivingEntity target : everyone(owner)) {
            slash.strike(target, 14, 0.3);
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 3, false, false), owner);
            if (target instanceof ServerPlayer player) Powers.split(player, ClientState.CUT_WAIST);
        }
        slash.play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
        slash.play(SoundEvents.TRIDENT_RIPTIDE_1.value(), 1F, 1.8F);
        return true;
    }

    /** Mes : il retire le coeur de la cible, puis le serre. */
    public static boolean mes(Player owner) {
        if (!roomOpen(owner)) return false;
        LivingEntity target = patient(owner, 20);
        if (target == null) return false;
        OpeEntity heart = create(owner, Kind.HEART, target.getBoundingBox().getCenter(), owner.getLookAngle());
        heart.patient = target;
        owner.level().addFreshEntity(heart);
        heart.strike(target, 8, 0);
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 200, 1, false, false), owner);
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, HEART_TIME, 2, false, false), owner);
        heart.play(SoundEvents.WARDEN_HEARTBEAT, 2F, 1.4F);
        return true;
    }

    /** Gamma Knife : une lame de rayons plantee a bout portant. */
    public static boolean gammaKnife(Player owner) {
        if (!roomOpen(owner)) return false;
        Vec3 look = owner.getLookAngle();
        OpeEntity knife = create(owner, Kind.KNIFE, owner.getEyePosition().add(look.scale(0.7)).add(0, -0.4, 0), look);
        owner.level().addFreshEntity(knife);
        for (LivingEntity target : knife.crossed(owner.getEyePosition(), owner.getEyePosition().add(look.scale(4.5)), 0.6)) {
            knife.strike(target, 28, 0.5);
            knife.spray(ParticleTypes.GLOW, target.getBoundingBox().getCenter(), 8, 0.3, 0.1);
        }
        knife.play(SoundEvents.BEACON_POWER_SELECT, 1.5F, 1.8F);
        return true;
    }

    @Override
    protected int lifetime() { return ROOM_TIME + 20; }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case ROOM -> {
                if (life > ROOM_TIME || owner.position().distanceTo(position()) > RADIUS * 2) {
                    play(SoundEvents.BEACON_DEACTIVATE, 2F, 1.6F);
                    discard();
                }
            }
            case TACT -> tact();
            case SLASH -> {
                if (life > SLASH_TIME) discard();
            }
            case HEART -> heart();
            case KNIFE -> {
                if (life > KNIFE_TIME) discard();
            }
            case SWAP -> {
                if (life > SWAP_TIME) discard();
            }
            case LIFT -> {
                if (patient != null && !patient.isRemoved()) setPos(patient.getX(), patient.getY(), patient.getZ());
                if (life > TACT_TIME + 4) discard();
            }
        }
    }

    private void tact() {
        for (LivingEntity target : lifted) {
            if (!target.isAlive()) continue;
            if (life < 24) {
                target.setDeltaMovement(0, life < 16 ? 0.28 : 0.01, 0);
                target.hurtMarked = true;
                target.fallDistance = 0;
            } else if (life == 24) {
                target.setDeltaMovement(0, -1.8, 0);
                target.hurtMarked = true;
            } else if (life == 29) {
                strike(target, 14, 0);
            }
        }
        if (life == 29) play(SoundEvents.GENERIC_EXPLODE.value(), 1F, 1.4F);
        if (life >= TACT_TIME) discard();
    }

    private void heart() {
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 side = Vec3.directionFromRotation(0, owner.getYRot() - 90);
        Vec3 hand = owner.position().add(flat.scale(1.1)).add(side.scale(0.5)).add(0, 1.15, 0);
        // le coeur vient dans sa main
        Vec3 at = position().lerp(hand, 0.3);
        setPos(at.x, at.y, at.z);
        if (life % 14 == 0) play(SoundEvents.WARDEN_HEARTBEAT, 1.2F, 1.4F);
        if (life == HEART_TIME - 10 && patient != null && patient.isAlive()) {
            strike(patient, 18, 0);
            spray(ParticleTypes.DAMAGE_INDICATOR, patient.getBoundingBox().getCenter(), 12, 0.3, 0.1);
        }
        if (life >= HEART_TIME) discard();
    }
}
