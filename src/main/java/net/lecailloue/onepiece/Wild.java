package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Ce que les grandes attaques du predateur jurassique (JuraWild) et du pterosaure (PteroWild) ont en commun. */
final class Wild {
    static final Vec3 UP = new Vec3(0, 1, 0);

    static void sound(ServerPlayer player, Vec3 at, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, at.x, at.y, at.z, sound, SoundSource.PLAYERS, volume, pitch);
    }

    /** Le sol sous ce point, jusqu'a trente-six blocs plus bas ; null s'il n'y en a pas. */
    static Vec3 floor(ServerLevel level, Vec3 at) {
        for (int down = 0; down <= 24; down += 12) {
            int y = EarthForm.ground(level, at.x, at.y - down, at.z, down == 0 ? 2 : 0);
            if (y != EarthForm.NONE) return new Vec3(at.x, y + 1, at.z);
        }
        return null;
    }

    /** Le sol a l'endroit que regarde le joueur, ou sous l'ennemi qu'il vise ; null au-dessus du vide. */
    static Vec3 aimed(ServerPlayer player, double range) {
        LivingEntity target = Moves.aimedTarget(player, range);
        Vec3 at = target != null ? target.position() : player.pick(range, 1, false).getLocation().subtract(player.getLookAngle().scale(0.2));
        return floor(player.serverLevel(), at);
    }

    /** Le bloc du sol, pour que les morceaux qui sautent soient de la bonne matiere. */
    static int soil(ServerLevel level, Vec3 at) { return Block.getId(level.getBlockState(BlockPos.containing(at.x, at.y - 0.5, at.z))); }

    static boolean strike(ServerPlayer player, LivingEntity e, float damage, Vec3 way, double push, int fire) {
        if (!Moves.canHit(player, e)) return false;
        e.invulnerableTime = 0;
        if (!e.hurt(player.damageSources().playerAttack(player), damage)) return false;
        if (fire > 0) e.igniteForSeconds(fire);
        if (push > 0) toss(e, new Vec3(way.x * push, Math.max(way.y * push, 0.2 + push * 0.16), way.z * push));
        return true;
    }

    static void toss(LivingEntity e, Vec3 speed) {
        e.setDeltaMovement(speed);
        e.hurtMarked = true;
        e.fallDistance = 0;
    }

    /** Ce que choisissent d'eux-memes la meute, la nuee, les braises et le volcan : les monstres, les joueurs, et ce qu'on a deja commence a frapper ; jamais une vache qui passait par la. */
    static boolean foe(ServerPlayer player, LivingEntity e) {
        return Moves.canHit(player, e) && (e instanceof net.minecraft.world.entity.monster.Enemy || e instanceof net.minecraft.world.entity.player.Player || e == player.getLastHurtMob() || e.getHealth() < e.getMaxHealth());
    }

    /** Une explosion qui ne casse rien : moitie moins forte au bord. */
    static void blast(ServerPlayer player, Vec3 at, double radius, double high, float damage, double push, int fire) {
        for (LivingEntity e : GearForm.around(player, at, radius, high)) {
            Vec3 away = e.position().subtract(at).multiply(1, 0, 1);
            double far = Math.min(1, away.length() / radius);
            strike(player, e, (float) (damage * (1 - 0.5 * far)), away.lengthSqr() < 1e-4 ? EarthForm.flat(player) : away.normalize(), push, fire);
        }
    }

    /** Aucun mur entre ce point et lui ? */
    static boolean open(ServerPlayer player, Vec3 from, LivingEntity e) {
        return player.serverLevel().clip(new ClipContext(from, e.getBoundingBox().getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS;
    }

    /** Une roche de lave vole vers ce point (en cloche si "arc" n'est pas nul), traverse le vide jusqu'au sol, et eclate en flammes sur ce qu'elle touche. */
    static void lob(ServerPlayer player, Vec3 from, Vec3 to, double arc, int ticks, double size, float damage, double radius) {
        ServerLevel level = player.serverLevel();
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.EMBER, from, to.subtract(from), size, 0, ticks * 2 + 20);
        Vec3[] at = {from};
        EarthForm.start(level, player, (j, t) -> {
            double u = (t + 1) / (double) ticks;
            Vec3 next = from.lerp(to, u).add(0, arc * 4 * u * (1 - u), 0), way = next.subtract(at[0]), stop = GearForm.stop(player, at[0], next);
            boolean wall = stop.distanceToSqr(next) > 1e-4;
            LivingEntity hit = t < 2 ? null : GearForm.touched(player, at[0], stop, 0.35);
            at[0] = stop;
            show.at(stop, way);
            if (t % 2 == 0) level.sendParticles(ParticleTypes.FLAME, stop.x, stop.y, stop.z, 2, 0.2, 0.2, 0.2, 0.02);
            if (!wall && hit == null) return u > 2;
            scorch(player, stop, radius, damage, 4);
            show.discard();
            return true;
        }).onEnd = () -> show.leave(2);
    }

    /** Une gerbe de feu : ce qui est autour brule. */
    static void scorch(ServerPlayer player, Vec3 at, double radius, float damage, int fire) {
        ServerLevel level = player.serverLevel();
        ShowEntity.show(player, ShowEntity.Kind.SCORCH, at, EarthForm.flat(player), radius, 0, 18);
        blast(player, at, radius, 2.4, damage, 0.45, fire);
        level.sendParticles(ParticleTypes.LAVA, at.x, at.y + 0.3, at.z, 5, radius * 0.25, 0.1, radius * 0.25, 0);
        sound(player, at, SoundEvents.GENERIC_EXPLODE.value(), 0.7F, 1.4F);
        sound(player, at, SoundEvents.FIRECHARGE_USE, 0.6F, 0.8F);
    }

    private Wild() {}
}
