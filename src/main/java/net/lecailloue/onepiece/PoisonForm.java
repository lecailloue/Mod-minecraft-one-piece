package net.lecailloue.onepiece;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.List;

/**
 * Le fruit du poison. Passif : aucun poison ne prend, et qui frappe ce corps a mains nues ou a l'epee s'empoisonne.
 * Six techniques : crachat, nuage, maree, corps venimeux, hydre a trois tetes et geant de poison. Tout ce poison rouge et
 * gluant est fait de vrais modeles (VenomEntity, et VenomSkin pour le corps venimeux).
 */
public final class PoisonForm {
    /** La duree du corps venimeux, en ticks. */
    public static final int SKIN_TIME = 240;

    static boolean alive(ServerPlayer player) { return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.DOKU; }

    /** Empoisonne ; les morts-vivants, que le poison ne touche pas, se fanent. */
    public static void venom(LivingEntity target, int ticks, int level) {
        if (!target.addEffect(new MobEffectInstance(MobEffects.POISON, ticks, level))) target.addEffect(new MobEffectInstance(MobEffects.WITHER, ticks, level));
    }

    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off) {
            if (s.venomTicks > 0) {
                s.venomTicks = 0;
                Powers.sync(player);
            }
            return;
        }
        if (player.hasEffect(MobEffects.POISON)) player.removeEffect(MobEffects.POISON);
        if (s.venomTicks <= 0) return;
        // dix ticks avant la fin, les clients savent que le poison se retire
        if (--s.venomTicks == 10 || s.venomTicks == 0) Powers.sync(player);
        ServerLevel level = player.serverLevel();
        if (player.tickCount % 4 == 0) level.sendParticles(VenomEntity.DROP, player.getX(), player.getY() + 0.9, player.getZ(), 2, 0.35, 0.6, 0.35, 0);
        if (s.venomTicks % 10 == 0) {
            player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 30, 1, true, false, false));
            player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 30, 1, true, false, false));
            for (LivingEntity e : near(player, player.position(), 2.4)) venom(e, 80, 1);
        }
    }

    /** Qui touche ce corps s'empoisonne, et bien plus sous le corps venimeux. */
    public static void touched(ServerPlayer owner, LivingEntity striker) {
        boolean armor = Powers.session(owner).venomTicks > 0;
        venom(striker, armor ? 140 : 60, armor ? 1 : 0);
        owner.serverLevel().sendParticles(VenomEntity.DROP, striker.getX(), striker.getY() + striker.getBbHeight() * 0.6, striker.getZ(), 8, 0.3, 0.3, 0.3, 0);
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case POISONSHOT -> {
                VenomEntity.shots(player, Skills.scale(player, move));
                sound(player, SoundEvents.LLAMA_SPIT, 1.3F, 0.7F);
            }
            case POISONCLOUD -> {
                Vec3 at = aim(player, 20);
                VenomEntity.cloud(player, at, 4 * Skills.scale(player, move));
                player.serverLevel().playSound(null, at.x, at.y, at.z, SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 1.2F, 0.5F);
                player.serverLevel().playSound(null, at.x, at.y, at.z, SoundEvents.WARDEN_ROAR, SoundSource.PLAYERS, 0.5F, 1.4F);
            }
            case POISONPOOL -> {
                int g = EarthForm.ground(player.serverLevel(), player.getX(), player.getY(), player.getZ(), 1);
                VenomEntity.pool(player, new Vec3(player.getX(), g == EarthForm.NONE ? player.getY() : g + 1, player.getZ()), 7 * Skills.scale(player, move));
                sound(player, SoundEvents.SLIME_BLOCK_PLACE, 1.6F, 0.4F);
                sound(player, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 1.2F, 0.5F);
            }
            case POISONSKIN -> {
                Powers.session(player).venomTicks = Math.round(SKIN_TIME * Skills.lasting(player, move));
                Powers.sync(player);
                player.serverLevel().sendParticles(VenomEntity.DROP, player.getX(), player.getY() + 1, player.getZ(), 40, 0.5, 0.8, 0.5, 0);
                sound(player, SoundEvents.SLIME_SQUISH, 1.4F, 0.6F);
            }
            case POISONHYDRA -> { if (target == null) return false; VenomEntity.hydra(player, Skills.scale(player, move), target); }
            case POISONGIANT -> VenomEntity.summon(player, Skills.scale(player, move));
            default -> { return false; }
        }
        return true;
    }

    // ------------------------------------------------------------------ aides partagees avec la cire et la glisse

    static void sound(ServerPlayer player, net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    static List<LivingEntity> near(ServerPlayer owner, Vec3 at, double radius) {
        return owner.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius, Math.min(radius, 3), radius),
                e -> Moves.canHit(owner, e) && e.distanceToSqr(at.x, e.getY(), at.z) <= radius * radius);
    }

    static LivingEntity nearest(ServerPlayer owner, Vec3 at, double radius) {
        return near(owner, at, radius).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null);
    }

    /** Le point vise : l'ennemi dans le viseur, sinon le bloc regarde ; puis le sol dessous. */
    static Vec3 aim(ServerPlayer player, double range) {
        LivingEntity seen = Moves.aimedTarget(player, range);
        Vec3 at;
        if (seen != null) at = seen.position();
        else {
            Vec3 eye = player.getEyePosition();
            HitResult hit = player.level().clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(range)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
            at = hit.getLocation();
        }
        int g = EarthForm.ground(player.serverLevel(), at.x, at.y, at.z, 2);
        return g == EarthForm.NONE ? at : new Vec3(at.x, g + 1, at.z);
    }

    /** Un disque plat fait de trois carres tournes. */
    static void disc(EarthForm.Job job, Display.BlockDisplay[] parts, int from, BlockState state, Vec3 at, double radius, float height, float turn) {
        float side = (float) (radius * 1.55);
        for (int i = 0; i < 3; i++) parts[from + i] = job.block(parts[from + i], state, at.add(0, i * 0.012, 0), side, height, side, turn + i * (float) Math.PI / 6);
    }

    private PoisonForm() {}
}
