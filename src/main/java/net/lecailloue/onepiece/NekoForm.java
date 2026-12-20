package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Le fruit du leopard : trois formes (hybride, bete, eveil) qui changent le corps du joueur, et quelques
 * techniques de corps a corps. Le dessin du corps est cote client (voir NekoRender).
 */
public final class NekoForm {
    public static final int HUMAN = 0, HYBRID = 1, BEAST = 2, AWAKE = 3;

    /** Le fruit mange et la forme prise : la forme dessinee et utilisee. */
    public static int form(net.minecraft.world.entity.player.Player player) {
        return Powers.fruit(player) == Fruit.NEKO ? Powers.session(player).form : HUMAN;
    }

    /** Prendre une forme, ou reprendre celle d'homme si on l'a deja. */
    public static void toggle(ServerPlayer player, int wanted) {
        Powers.Session s = Powers.session(player);
        s.form = s.form == wanted ? HUMAN : wanted;
        ServerLevel level = player.serverLevel();
        level.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 30, 0.5, 0.8, 0.5, 0.05);
        if (s.form == AWAKE) {
            level.sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1, player.getZ(), 40, 0.7, 1.0, 0.7, 0.04);
        }
        level.playSound(null, player.blockPosition(), s.form == HUMAN ? SoundEvents.FOX_SNIFF : SoundEvents.OCELOT_HURT,
                SoundSource.PLAYERS, 1.2F, s.form == AWAKE ? 0.5F : s.form == BEAST ? 0.8F : 0.7F);
        Powers.sync(player);
    }

    /** Chaque tick : les bonus de la forme, et la fin du grand saut. */
    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (s.leapTicks > 0) {
            s.leapTicks--;
            if (player.onGround() && s.leapTicks < 52) {
                s.leapTicks = 0;
                crash(player);
            }
        }
        if (off || s.form == HUMAN || player.tickCount % 10 != 0) return;
        switch (s.form) {
            case HYBRID -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 1);
                effect(player, MobEffects.DAMAGE_BOOST, 1);
                effect(player, MobEffects.JUMP, 0);
            }
            case BEAST -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 3);
                effect(player, MobEffects.JUMP, 1);
                effect(player, MobEffects.DAMAGE_BOOST, 0);
            }
            case AWAKE -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 2);
                effect(player, MobEffects.DAMAGE_BOOST, 3);
                effect(player, MobEffects.DAMAGE_RESISTANCE, 1);
                effect(player, MobEffects.JUMP, 1);
                effect(player, MobEffects.SLOW_FALLING, 0);
            }
            default -> { }
        }
    }

    private static void effect(ServerPlayer player, net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> effect, int level) {
        player.addEffect(new MobEffectInstance(effect, 30, level, true, false, false));
    }

    public static void cleanup(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        s.form = HUMAN;
        s.leapTicks = 0;
    }

    /** Les techniques de corps a corps demandent une forme de bete. */
    public static String refusal(ServerPlayer player, Move move) {
        int form = Powers.session(player).form;
        if (move == Move.NEKOHYBRID || move == Move.NEKOBEAST || move == Move.NEKOAWAKE) return null;
        if (form == HUMAN) return "onepiecemod.neko.needform";
        return move == Move.NEKOROAR && form != AWAKE ? "onepiecemod.neko.needawake" : null;
    }

    private static float power(ServerPlayer player) { return Powers.session(player).form == AWAKE ? 1.6F : 1F; }

    private static void hurt(ServerPlayer player, LivingEntity target, float damage, double push, Vec3 way) {
        if (!Moves.canHit(player, target)) return;
        target.hurt(player.damageSources().playerAttack(player), damage);
        target.setDeltaMovement(target.getDeltaMovement().add(way.x * push, 0.25 + push * 0.1, way.z * push));
        target.hurtMarked = true;
    }

    private static Vec3 flat(ServerPlayer player) {
        Vec3 look = player.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0, look.z);
        return flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize();
    }

    /** Griffes tranchantes : un grand coup de griffes devant soi. */
    public static void claw(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player), eye = player.getEyePosition();
        float damage = 7F * Skills.scale(player, Move.NEKOCLAW) * power(player);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.5, 1.5, 4.5))) {
            Vec3 to = target.position().subtract(player.position());
            if (to.lengthSqr() < 0.01 || to.normalize().dot(way) < 0.35) continue;
            hurt(player, target, damage, 0.7, way);
        }
        for (int i = 1; i <= 3; i++) {
            Vec3 at = eye.add(way.scale(1.2 * i)).add(0, -0.4, 0);
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.2F, 0.7F);
    }

    /** Dash rapide : un bond a ras du sol qui bouscule tout sur le chemin. */
    public static void dash(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player);
        player.setDeltaMovement(way.x * 2.2, 0.12, way.z * 2.2);
        player.hurtMarked = true;
        Powers.session(player).invulnerableTicks = 8;
        float damage = 5F * Skills.scale(player, Move.NEKODASH) * power(player);
        AABB path = player.getBoundingBox().expandTowards(way.scale(7)).inflate(0.6);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, path)) hurt(player, target, damage, 1.1, way);
        level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 0.3, player.getZ(), 25, 0.4, 0.2, 0.4, 0.05);
        level.playSound(null, player.blockPosition(), SoundEvents.PHANTOM_SWOOP, SoundSource.PLAYERS, 1.2F, 1.4F);
    }

    /** Saut devastateur : un grand bond, et le choc a l'atterrissage. */
    public static void leap(ServerPlayer player) {
        Vec3 way = flat(player);
        player.setDeltaMovement(way.x * 0.9, 1.15, way.z * 0.9);
        player.hurtMarked = true;
        Powers.session(player).leapTicks = 60;
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.PLAYERS, 0.8F, 1.5F);
    }

    private static void crash(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        float damage = 9F * Skills.scale(player, Move.NEKOLEAP) * power(player);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(5, 2, 5))) {
            Vec3 away = target.position().subtract(player.position());
            hurt(player, target, damage, 1.0, away.lengthSqr() < 0.01 ? new Vec3(0, 0, 0) : new Vec3(away.x, 0, away.z).normalize());
        }
        level.sendParticles(ParticleTypes.EXPLOSION, player.getX(), player.getY() + 0.2, player.getZ(), 6, 1.5, 0.1, 1.5, 0);
        level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 0.2, player.getZ(), 40, 2.0, 0.1, 2.0, 0.08);
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.0F, 1.2F);
    }

    /** Rugissement de l'eveil : repousse tout le monde et ralentit. */
    public static void roar(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        float damage = 4F * Skills.scale(player, Move.NEKOROAR);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(9, 3, 9))) {
            Vec3 away = target.position().subtract(player.position());
            Vec3 way = away.lengthSqr() < 0.01 ? new Vec3(0, 0, 1) : new Vec3(away.x, 0, away.z).normalize();
            if (!Moves.canHit(player, target)) continue;
            hurt(player, target, damage, 1.6, way);
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2));
        }
        level.sendParticles(ParticleTypes.SONIC_BOOM, player.getX(), player.getY() + 1.2, player.getZ(), 1, 0, 0, 0, 0);
        level.sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1, player.getZ(), 60, 3, 1, 3, 0.05);
        level.playSound(null, player.blockPosition(), SoundEvents.ENDER_DRAGON_GROWL, SoundSource.PLAYERS, 1.0F, 0.6F);
    }

    public static Component name(int form) { return Component.translatable("onepiecemod.neko.form." + form); }

    private NekoForm() {}
}
