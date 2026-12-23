package net.lecailloue.onepiece;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.Comparator;
import java.util.List;

/**
 * Le fruit du poison. Passif : aucun poison ne prend, et qui frappe ce corps a mains nues ou a l'epee s'empoisonne.
 * Six techniques : crachat, nuage, maree, corps venimeux, hydre a trois tetes et geant de poison. Les formes sont des
 * blocs affiches, pilotes par les memes taches que la terre et la foret (EarthForm) ; l'hydre et le geant sont de vrais
 * modeles (VenomEntity).
 */
public final class PoisonForm {
    private static final BlockState FLESH = Blocks.PURPLE_CONCRETE.defaultBlockState(), VEIN = Blocks.MAGENTA_CONCRETE.defaultBlockState(),
            GOO = Blocks.PURPLE_STAINED_GLASS.defaultBlockState();
    private static final DustParticleOptions MIST = new DustParticleOptions(new Vector3f(0.55F, 0.16F, 0.72F), 2.6F),
            DROP = new DustParticleOptions(new Vector3f(0.72F, 0.25F, 0.86F), 1.3F);

    static boolean alive(ServerPlayer player) { return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.DOKU; }

    /** Empoisonne ; les morts-vivants, que le poison ne touche pas, se fanent. */
    public static void venom(LivingEntity target, int ticks, int level) {
        if (!target.addEffect(new MobEffectInstance(MobEffects.POISON, ticks, level))) target.addEffect(new MobEffectInstance(MobEffects.WITHER, ticks, level));
    }

    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off) {
            s.venomTicks = 0;
            return;
        }
        if (player.hasEffect(MobEffects.POISON)) player.removeEffect(MobEffects.POISON);
        if (s.venomTicks <= 0) return;
        s.venomTicks--;
        ServerLevel level = player.serverLevel();
        if (player.tickCount % 2 == 0) level.sendParticles(DROP, player.getX(), player.getY() + 0.9, player.getZ(), 4, 0.35, 0.6, 0.35, 0);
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
        owner.serverLevel().sendParticles(DROP, striker.getX(), striker.getY() + striker.getBbHeight() * 0.6, striker.getZ(), 8, 0.3, 0.3, 0.3, 0);
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case POISONSHOT -> shot(player, move);
            case POISONCLOUD -> cloud(player, move);
            case POISONPOOL -> pool(player, move);
            case POISONSKIN -> {
                Powers.session(player).venomTicks = 240;
                player.serverLevel().sendParticles(DROP, player.getX(), player.getY() + 1, player.getZ(), 60, 0.5, 0.8, 0.5, 0);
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

    static Vec3 curve(Vec3 a, Vec3 b, Vec3 c, double t) {
        return a.scale((1 - t) * (1 - t)).add(b.scale(2 * t * (1 - t))).add(c.scale(t * t));
    }

    // ------------------------------------------------------------------ crachat

    /** Trois boules de poison en eventail. */
    private static void shot(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 look = player.getLookAngle(), side = Vec3.directionFromRotation(0, player.getYRot() + 90);
        Vec3[] at = new Vec3[3], speed = new Vec3[3];
        boolean[] done = new boolean[3];
        Display.BlockDisplay[] parts = new Display.BlockDisplay[6];
        for (int i = 0; i < 3; i++) {
            at[i] = player.getEyePosition().add(look.scale(0.9)).add(side.scale((i - 1) * 0.3)).add(0, -0.25, 0);
            speed[i] = look.add(side.scale((i - 1) * 0.10)).normalize().scale(1.25).add(0, 0.06, 0);
        }
        sound(player, SoundEvents.LLAMA_SPIT, 1.3F, 0.7F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t > 45) return true;
            int left = 0;
            for (int i = 0; i < 3; i++) {
                if (done[i]) continue;
                Vec3 next = at[i].add(speed[i]);
                speed[i] = speed[i].add(0, -0.035, 0);
                boolean wall = level.clip(new ClipContext(at[i], next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS;
                LivingEntity hit = level.getEntitiesOfClass(LivingEntity.class, new AABB(at[i], next).inflate(0.55), e -> Moves.canHit(player, e)).stream().findFirst().orElse(null);
                at[i] = next;
                if (wall || hit != null) {
                    done[i] = true;
                    for (LivingEntity e : near(player, next, 1.8)) venom(e, 100, 0);
                    if (hit != null) {
                        hit.invulnerableTime = 0;
                        EarthForm.hurt(player, hit, 4F * power, speed[i].normalize(), 0.15);
                        venom(hit, 120, 1);
                    }
                    level.sendParticles(DROP, next.x, next.y, next.z, 30, 0.5, 0.4, 0.5, 0);
                    level.playSound(null, next.x, next.y, next.z, SoundEvents.SLIME_BLOCK_BREAK, SoundSource.PLAYERS, 1F, 0.8F);
                    j.drop(parts[i * 2]);
                    j.drop(parts[i * 2 + 1]);
                    continue;
                }
                left++;
                parts[i * 2] = j.block(parts[i * 2], GOO, next.add(0, -0.25, 0), 0.5F, 0.5F, 0.5F, t * 0.4F);
                parts[i * 2 + 1] = j.block(parts[i * 2 + 1], VEIN, next.add(0, -0.15, 0), 0.3F, 0.3F, 0.3F, -t * 0.4F);
                level.sendParticles(DROP, next.x, next.y, next.z, 1, 0.1, 0.1, 0.1, 0);
            }
            return left == 0;
        });
    }

    // ------------------------------------------------------------------ nuage et maree

    /** Un nuage toxique reste huit secondes la ou on regarde. */
    private static void cloud(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        double radius = 4 * Skills.scale(player, move);
        Vec3 at = aim(player, 20);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 1.2F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 160) return true;
            double r = radius * Math.min(1, (t + 4) / 16.0);
            for (int i = 0; i < 16; i++) {
                double a = level.random.nextDouble() * Math.PI * 2, d = r * Math.sqrt(level.random.nextDouble());
                level.sendParticles(MIST, at.x + Math.cos(a) * d, at.y + 0.2 + level.random.nextDouble() * 2.2, at.z + Math.sin(a) * d, 1, 0.1, 0.1, 0.1, 0);
            }
            if (t % 20 == 10) for (LivingEntity e : near(player, at, r)) {
                venom(e, 80, 1);
                e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 100, 0));
                e.invulnerableTime = 0;
                EarthForm.hurt(player, e, 2F, Vec3.ZERO, 0);
            }
            return false;
        });
    }

    /** Une nappe de poison s'etale autour de soi, ralentit et empoisonne six secondes. */
    private static void pool(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        double radius = 7 * Skills.scale(player, move);
        int g = EarthForm.ground(level, player.getX(), player.getY(), player.getZ(), 1);
        Vec3 at = new Vec3(player.getX(), g == EarthForm.NONE ? player.getY() : g + 1, player.getZ());
        Display.BlockDisplay[] parts = new Display.BlockDisplay[6];
        sound(player, SoundEvents.SLIME_BLOCK_PLACE, 1.6F, 0.4F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 130) return true;
            double r = radius * Math.min(1, (t + 1) / 14.0) * Math.min(1, (130 - t) / 10.0);
            disc(j, parts, 0, GOO, at.add(0, 0.01, 0), r, 0.10F, 0.2F);
            disc(j, parts, 3, FLESH, at.add(0, 0.005, 0), r * 0.82, 0.05F, 0.7F);
            for (int i = 0; i < 5; i++) {
                double a = level.random.nextDouble() * Math.PI * 2, d = r * Math.sqrt(level.random.nextDouble());
                level.sendParticles(DROP, at.x + Math.cos(a) * d, at.y + 0.25, at.z + Math.sin(a) * d, 1, 0.1, 0.15, 0.1, 0);
            }
            if (t % 10 == 5) for (LivingEntity e : near(player, at, r)) {
                venom(e, 100, 1);
                e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 2));
                if (t % 20 == 5) {
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, 2F, Vec3.ZERO, 0);
                }
            }
            return false;
        });
    }

    private PoisonForm() {}
}
