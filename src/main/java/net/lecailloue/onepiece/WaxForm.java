package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Le fruit de la cire : elle coule puis devient dure comme l'acier, mais le feu la fait fondre. Six techniques :
 * harpon, entrave, mur, doubles, armure et grand gateau de bougies qui change les ennemis en statues.
 */
public final class WaxForm {
    static final BlockState WAX = Blocks.SMOOTH_QUARTZ.defaultBlockState();
    /** A quelle distance devant soi se dresse le mur. */
    static final double WALL_AHEAD = 3.2;
    private static final BlockParticleOption CRUMB = new BlockParticleOption(ParticleTypes.BLOCK, WAX);

    static boolean alive(ServerPlayer player) { return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.DORU; }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case WAXSHOT -> harpoon(player, move);
            case WAXLOCK -> { if (target == null) return false; lock(player, move, target); }
            case WAXWALL -> wall(player, move);
            case WAXTWINS -> twins(player, move);
            case WAXARMOR -> Powers.startArmor(player);
            case WAXCAKE -> cake(player, move);
            default -> { return false; }
        }
        return true;
    }

    /** Cloue sur place. */
    private static void hold(LivingEntity target) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 8, 6, true, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, 8, 200, true, false, false));
        Vec3 v = target.getDeltaMovement();
        if (Math.abs(v.x) > 0.01 || Math.abs(v.z) > 0.01) {
            target.setDeltaMovement(0, Math.min(v.y, 0), 0);
            target.hurtMarked = true;
        }
    }

    // ------------------------------------------------------------------ harpon

    private static void harpoon(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 look = player.getLookAngle();
        Vec3[] at = {player.getEyePosition().add(look.scale(0.6)).add(0, -0.3, 0)};
        PoisonForm.sound(player, SoundEvents.TRIDENT_THROW.value(), 1.0F, 1.3F);
        WaxEntity show = WaxEntity.show(player, WaxEntity.Kind.HARPOON, at[0], look, 1, 0, 40);
        EarthForm.start(level, player, (j, t) -> {
            if (t == 0) j.tracked.add(show);
            if (!alive(player) || t > 28) return true;
            Vec3 next = at[0].add(look.scale(1.7));
            boolean wall = level.clip(new ClipContext(at[0], next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS;
            LivingEntity hit = level.getEntitiesOfClass(LivingEntity.class, new AABB(at[0], next).inflate(0.5), e -> Moves.canHit(player, e)).stream().findFirst().orElse(null);
            at[0] = next;
            if (hit != null) {
                EarthForm.hurt(player, hit, 7F * power, look, 0.5);
                hit.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 1));
            }
            if (wall || hit != null) {
                level.sendParticles(CRUMB, next.x, next.y, next.z, 25, 0.3, 0.3, 0.3, 0.1);
                level.playSound(null, next.x, next.y, next.z, SoundEvents.CALCITE_BREAK, SoundSource.PLAYERS, 1.2F, 1.2F);
                Vec3 from = next.subtract(look.scale(0.9));
                WaxEntity.splash(player, hit != null ? hit.position().add(0, hit.getBbHeight() * 0.3, 0) : new Vec3(from.x, from.y - 0.5, from.z), 0.7F);
                return true;
            }
            show.at(next);
            return false;
        });
    }

    // ------------------------------------------------------------------ entrave

    /** Une coulee de cire durcit autour des jambes de la cible : quatre secondes sans bouger. */
    private static void lock(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 from = player.getEyePosition().add(player.getLookAngle().scale(0.7)).add(0, -0.3, 0);
        PoisonForm.sound(player, SoundEvents.HONEY_BLOCK_SLIDE, 1.6F, 1.2F);
        WaxEntity show = WaxEntity.show(player, WaxEntity.Kind.LOCK, from, EarthForm.flat(player), 1, target.getId(), WaxEntity.LOCK_TIME + 4);
        EarthForm.start(level, player, (j, t) -> {
            if (t == 0) j.tracked.add(show);
            if (!alive(player) || !target.isAlive() || t >= WaxEntity.LOCK_TIME) return true;
            Vec3 feet = target.position();
            if (t < WaxEntity.FLY) {
                show.at(from.lerp(feet.add(0, 0.5, 0), (t + 1.0) / WaxEntity.FLY));
                return false;
            }
            show.at(feet);
            if (t == WaxEntity.FLY) {
                EarthForm.hurt(player, target, 3F * power, Vec3.ZERO, 0);
                level.sendParticles(CRUMB, feet.x, feet.y + 0.4, feet.z, 25, 0.4, 0.3, 0.4, 0.05);
                level.playSound(null, target.blockPosition(), SoundEvents.CALCITE_PLACE, SoundSource.PLAYERS, 1.4F, 0.7F);
            }
            hold(target);
            if (t % 20 == 0) {
                target.invulnerableTime = 0;
                EarthForm.hurt(player, target, 1.5F * power, Vec3.ZERO, 0);
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ mur

    /** Un mur de cire dure, quatre blocs de haut, surgit devant soi et tient quinze secondes. */
    private static void wall(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        Vec3 dir = EarthForm.flat(player), side = new Vec3(-dir.z, 0, dir.x);
        int half = Math.round(3 * Skills.scale(player, move));
        Set<Long> columns = new HashSet<>();
        for (double u = -half; u <= half; u += 0.5) {
            Vec3 p = player.position().add(dir.scale(WALL_AHEAD)).add(side.scale(u));
            columns.add(new BlockPos(Mth.floor(p.x), 0, Mth.floor(p.z)).asLong());
        }
        PoisonForm.sound(player, SoundEvents.HONEY_BLOCK_PLACE, 1.6F, 0.7F);
        // les blocs arretent les coups, le modele les habille : voir WaxEntity.watch
        WaxEntity.show(player, WaxEntity.Kind.WALL, player.position(), dir, half, Math.round(Mth.wrapDegrees(player.getYRot()) * 1000), WaxEntity.WALL_TIME + 12);
        EarthForm.start(level, player, (j, t) -> {
            if (t % 2 == 0) {
                int up = t / 2 + 1;
                for (long c : columns) {
                    BlockPos column = BlockPos.of(c);
                    int g = EarthForm.ground(level, column.getX() + 0.5, player.getY(), column.getZ() + 0.5, 6 + up);
                    if (g == EarthForm.NONE) continue;
                    BlockPos pos = new BlockPos(column.getX(), up == 1 ? g + 1 : g + 1, column.getZ());
                    if (up > 1 && !level.getBlockState(pos.below()).is(WAX.getBlock())) continue;
                    if (!level.getBlockState(pos).canBeReplaced() || !level.getEntitiesOfClass(LivingEntity.class, new AABB(pos)).isEmpty()) continue;
                    EarthForm.place(level, pos, WAX, WaxEntity.WALL_TIME - t);
                    level.sendParticles(CRUMB, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 3, 0.4, 0.4, 0.4, 0.02);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.CALCITE_PLACE, SoundSource.PLAYERS, 1.2F, 0.8F);
            }
            return t >= 6;
        });
    }

    // ------------------------------------------------------------------ doubles

    /** Trois doubles de cire apparaissent, on disparait cinq secondes ; un double eclate sur l'ennemi qui l'approche. */
    private static void twins(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 dir = EarthForm.flat(player), side = new Vec3(-dir.z, 0, dir.x);
        Vec3[] at = {player.position().add(dir.scale(1.6)), player.position().add(side.scale(2.2)), player.position().add(side.scale(-2.2))};
        for (int i = 0; i < 3; i++) {
            int g = EarthForm.ground(level, at[i].x, at[i].y, at[i].z, 2);
            if (g != EarthForm.NONE) at[i] = new Vec3(at[i].x, g + 1, at[i].z);
        }
        boolean[] gone = new boolean[3];
        WaxEntity[] twin = new WaxEntity[3];
        for (int i = 0; i < 3; i++) twin[i] = WaxEntity.show(player, WaxEntity.Kind.TWIN, at[i], dir, 1, 0, WaxEntity.TWIN_TIME + 20);
        player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 100, 0, false, false, true));
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 100, 1, false, false, true));
        for (Mob mob : level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(24))) if (mob.getTarget() == player) mob.setTarget(null);
        level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1, player.getZ(), 40, 0.6, 0.7, 0.6, 0.04);
        PoisonForm.sound(player, SoundEvents.CANDLE_EXTINGUISH, 1.6F, 0.8F);
        EarthForm.Job job = EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= WaxEntity.TWIN_TIME) return true;
            int left = 0;
            for (int i = 0; i < 3; i++) {
                if (gone[i]) continue;
                LivingEntity near = t > 10 ? PoisonForm.nearest(player, at[i], 1.8) : null;
                if (near != null) {
                    gone[i] = true;
                    for (LivingEntity e : PoisonForm.near(player, at[i], 2.8)) {
                        Vec3 way = e.position().subtract(at[i]).multiply(1, 0, 1);
                        e.invulnerableTime = 0;
                        EarthForm.hurt(player, e, 6F * power, way.lengthSqr() < 1e-4 ? dir : way.normalize(), 0.4);
                        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 4));
                    }
                    level.sendParticles(CRUMB, at[i].x, at[i].y + 1, at[i].z, 70, 0.6, 0.8, 0.6, 0.15);
                    level.playSound(null, at[i].x, at[i].y, at[i].z, SoundEvents.CALCITE_BREAK, SoundSource.PLAYERS, 1.6F, 0.6F);
                    twin[i].burst();
                    WaxEntity.splash(player, at[i], 1.5F);
                    continue;
                }
                left++;
            }
            return left == 0;
        });
        // ceux qui restent fondent a la fin
        job.onEnd = () -> { for (int i = 0; i < 3; i++) if (!gone[i]) twin[i].burst(); };
    }

    // ------------------------------------------------------------------ gateau

    /** Un grand gateau de bougies se dresse ; sa vapeur de cire ralentit, puis change en statue ceux qui restent autour. */
    private static void cake(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        double radius = 8 * Skills.scale(player, move);
        LivingEntity seen = Moves.aimedTarget(player, 18);
        Vec3 aimed = PoisonForm.aim(player, 18), away = aimed.subtract(player.position()).multiply(1, 0, 1);
        if (seen != null) {
            // derriere celui qu'on vise : il reste devant, a portee de la vapeur
            aimed = aimed.add((away.lengthSqr() < 1e-4 ? EarthForm.flat(player) : away.normalize()).scale(3.6));
            int g = EarthForm.ground(level, aimed.x, aimed.y, aimed.z, 3);
            if (g != EarthForm.NONE) aimed = new Vec3(aimed.x, g + 1, aimed.z);
        }
        Vec3 at = aimed;
        Map<LivingEntity, Integer> soaked = new HashMap<>();
        Map<LivingEntity, WaxEntity> statues = new HashMap<>();
        WaxEntity show = WaxEntity.show(player, WaxEntity.Kind.CAKE, at, EarthForm.flat(player), (float) radius, 0, WaxEntity.CAKE_TIME + 4);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.CALCITE_PLACE, SoundSource.PLAYERS, 2F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (t == 0) j.tracked.add(show);
            if (!alive(player) || t >= WaxEntity.CAKE_TIME) {
                // les statues eclatent
                for (LivingEntity e : statues.keySet()) if (e.isAlive()) {
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, 8F, Vec3.ZERO, 0);
                    level.sendParticles(CRUMB, e.getX(), e.getY() + e.getBbHeight() / 2, e.getZ(), 50, 0.5, 0.7, 0.5, 0.12);
                    level.playSound(null, e.blockPosition(), SoundEvents.CALCITE_BREAK, SoundSource.PLAYERS, 1.4F, 0.7F);
                    WaxEntity.splash(player, e.position(), 0.8F + 0.5F * e.getBbWidth());
                }
                return true;
            }
            for (int i = 0; i < 6; i++) {
                double a = level.random.nextDouble() * Math.PI * 2, d = radius * Math.sqrt(level.random.nextDouble());
                level.sendParticles(ParticleTypes.WHITE_ASH, at.x + Math.cos(a) * d, at.y + 1 + level.random.nextDouble() * 3, at.z + Math.sin(a) * d, 2, 0.3, 0.3, 0.3, 0);
                level.sendParticles(ParticleTypes.SNOWFLAKE, at.x + Math.cos(a) * d, at.y + 3, at.z + Math.sin(a) * d, 1, 0.2, 0.2, 0.2, 0.01);
            }
            for (LivingEntity e : PoisonForm.near(player, at, radius)) {
                int time = soaked.merge(e, 1, Integer::sum);
                if (time < 60) {
                    if (time % 10 == 0) e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 20, time / 15));
                    continue;
                }
                if (time == 60) level.playSound(null, e.blockPosition(), SoundEvents.CALCITE_PLACE, SoundSource.PLAYERS, 1.4F, 0.9F);
                hold(e);
WaxEntity statue = statues.get(e);
                if (statue == null) {
                    statues.put(e, statue = WaxEntity.show(player, WaxEntity.Kind.STATUE, e.position(), new Vec3(0, 0, 1), 1, e.getId(), WaxEntity.CAKE_TIME));
                    j.tracked.add(statue);
                }
                statue.at(e.position());
                if (time % 20 == 0) {
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, 2F, Vec3.ZERO, 0);
                }
            }
            return false;
        });
    }

    private WaxForm() {}
}
