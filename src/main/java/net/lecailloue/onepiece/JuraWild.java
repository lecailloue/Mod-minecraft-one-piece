package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Les grandes attaques du predateur jurassique : le rugissement qui fait fuir, les trois griffes d'energie, le seisme, la cage fossile, la
 * meute d'energie et la meteorite. Les gestes sont dans JuraBody (animations de tools/voxel/predateur_gestes.py), les effets dans DinoShow.
 */
public final class JuraWild {
    /** Les gestes, en ticks : leur duree, et le moment ou l'attaque part. */
    public static final int ROAR_TIME = 36, ROAR_AT = 8, ROAR_END = 29, CLAW_TIME = 18, CLAW_AT = 7, CROUCH = 6, LEAP_MAX = 70, LAND_TIME = 16, STOMP_TIME = 22, STOMP_AT = 9, SKY_TIME = 34, SKY_AT = 9;
    /** La cage : elle sort, elle tient, elle se brise. La meteorite : sa chute. */
    public static final int RISE = 11, HELD = 110, BREAK = 10, FALL = 30;
    /** En blocs : jusqu'ou porte le cri, le rayon du seisme et de l'impact, et le cratere. */
    public static final double SCREAM = 14, QUAKE = 7, CRASH = 8, CRATER = 4.4;
    private static final int FEAR = 110, HUNT = 170, PACK = 5;
    private static final DustParticleOptions GREEN = new DustParticleOptions(new Vector3f(0.42F, 0.95F, 0.2F), 1.4F);

    static boolean use(ServerPlayer player, Move move) {
        switch (move) {
            case JURAROAR -> roar(player, move);
            case JURACLAW -> claw(player, move);
            case JURAQUAKE -> quake(player, move);
            case JURACAGE -> { return cage(player, move); }
            case JURAPACK -> pack(player, move);
            default -> { return meteor(player, move); }
        }
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, net.minecraft.sounds.SoundEvent sound, float volume, float pitch) { Wild.sound(player, player.position().add(0, 2.4, 0), sound, volume, pitch); }

    // ------------------------------------------------------------------ rugissement

    /** Son cri souffle tout ce qui est devant lui, et ceux qui l'entendent n'ont plus qu'une idee : partir. */
    private static void roar(ServerPlayer player, Move move) {
        float damage = 9 * Skills.scale(player, move);
        ServerLevel level = player.serverLevel();
        Set<Integer> heard = new HashSet<>();
        sound(player, SoundEvents.RAVAGER_AMBIENT, 1.4F, 0.5F);
        JuraForm.act(player, JuraForm.ROAR, ROAR_TIME, t -> {
            if (t == ROAR_AT) {
                sound(player, SoundEvents.WARDEN_ROAR, 3F, 1.2F);
                sound(player, SoundEvents.RAVAGER_ROAR, 3F, 0.55F);
                sound(player, SoundEvents.ENDER_DRAGON_GROWL, 2F, 0.8F);
                ShowEntity.wear(player, ShowEntity.Kind.ROAR, 1, 0, 27);
            }
            if (t < ROAR_AT || t > ROAR_END) return false;
            double far = SCREAM * Math.min(1, (t - ROAR_AT + 3) / 11.0);
            Vec3 look = player.getLookAngle(), mouth = player.getEyePosition().add(0, -0.5, 0).add(look.scale(1.4));
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(mouth, mouth.add(look.scale(far))).inflate(6), e -> Moves.canHit(player, e))) {
                Vec3 to = e.getBoundingBox().getCenter().subtract(mouth);
                double along = to.dot(look);
                // un cone : le souffle s'elargit en s'eloignant
                if (along < -1.5 || along > far || to.subtract(look.scale(along)).length() > 1.8 + 0.4 * Math.max(0, along) + e.getBbWidth() / 2 || !Wild.open(player, mouth, e)) continue;
                double hold = 1 - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE) * 0.8;
                if (heard.add(e.getId())) {
                    Wild.strike(player, e, damage, look, 0, 0);
                    scare(player, e);
                    Wild.toss(e, new Vec3(look.x * 1.15 * hold, 0.34 * hold, look.z * 1.15 * hold));
                } else if (t % 3 == 0) Wild.toss(e, new Vec3(look.x * 0.5 * hold, e.getDeltaMovement().y, look.z * 0.5 * hold));
            }
            return false;
        });
    }

    /** Il lache sa cible et s'enfuit ; pendant ce temps, il ne peut plus blesser le predateur. */
    private static void scare(ServerPlayer player, LivingEntity e) {
        ServerLevel level = player.serverLevel();
        Powers.session(player).afraid.put(e.getUUID(), level.getGameTime() + FEAR);
        e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, FEAR, 1, true, false, true));
        if (!(e instanceof Mob mob)) {
            // un joueur n'est pas une bete : il a surtout les oreilles qui sifflent
            e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, FEAR, 0, true, false, true));
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, FEAR / 2, 1, true, false, true));
            return;
        }
        EarthForm.start(level, player, (j, t) -> {
            if (!mob.isAlive() || mob.isRemoved() || t >= FEAR) return true;
            mob.setTarget(null);
            mob.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
            if (t % 8 == 6 && mob instanceof PathfinderMob runner) {
                Vec3 to = DefaultRandomPos.getPosAway(runner, 14, 6, player.position());
                if (to != null) runner.getNavigation().moveTo(to.x, to.y, to.z, 1.45);
            }
            if (t % 12 == 4) level.sendParticles(ParticleTypes.SPLASH, mob.getX(), mob.getY() + mob.getBbHeight() + 0.1, mob.getZ(), 6, 0.2, 0.05, 0.2, 0);
            return false;
        });
    }

    // ------------------------------------------------------------------ griffes

    /** Trois griffures d'energie partent de son bras, traversent tous ceux qui sont sur leur chemin et s'arretent au premier mur. */
    private static void claw(ServerPlayer player, Move move) {
        float damage = 6 * Skills.scale(player, move);
        sound(player, SoundEvents.RAVAGER_ATTACK, 1.4F, 0.6F);
        JuraForm.act(player, JuraForm.CLAW, CLAW_TIME, t -> {
            if (t == CLAW_AT) slash(player, damage);
            return false;
        });
    }

    private static void slash(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 way = player.getLookAngle(), from = player.getEyePosition().add(0, -1, 0).add(way.scale(1.3));
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.CLAW, from, way, 1, 0, 40);
        Set<Integer> cut = new HashSet<>();
        Vec3[] at = {from};
        sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
        sound(player, SoundEvents.TRIDENT_RIPTIDE_2.value(), 1.2F, 0.9F);
        EarthForm.start(level, player, (j, t) -> {
            Vec3 next = GearForm.stop(player, at[0], at[0].add(way.scale(1.5)));
            boolean wall = next.distanceToSqr(at[0]) < 1.4 * 1.4;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(at[0], next).inflate(1.5, 2.1, 1.5), e -> Moves.canHit(player, e))) if (cut.add(e.getId())) rend(player, e, damage, way);
            at[0] = next;
            show.at(next, way);
            if (t % 2 == 0) level.sendParticles(GREEN, next.x, next.y, next.z, 4, 0.8, 1.2, 0.8, 0);
            if (!wall) return t >= 15;
            level.sendParticles(ParticleTypes.CRIT, next.x, next.y, next.z, 30, 0.8, 1.2, 0.8, 0.3);
            Wild.sound(player, next, SoundEvents.RAVAGER_ATTACK, 1.2F, 1.3F);
            return true;
        }).onEnd = () -> show.leave(3);
    }

    /** Une entaille par griffe, coup sur coup ; la derniere le projette. */
    private static void rend(ServerPlayer player, LivingEntity e, float damage, Vec3 way) {
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            if (t % 2 == 1) return false;
            if (!Wild.strike(player, e, damage, way, t == 4 ? 0.9 : 0, 0)) return true;
            player.serverLevel().sendParticles(ParticleTypes.SWEEP_ATTACK, e.getX(), e.getY() + e.getBbHeight() * (0.3 + 0.12 * t), e.getZ(), 1, 0.2, 0, 0.2, 0);
            Wild.sound(player, e.position(), SoundEvents.PLAYER_ATTACK_STRONG, 1F, 0.7F + 0.1F * t);
            return t >= 4;
        });
    }

    // ------------------------------------------------------------------ seisme

    /** Il se ramasse, bondit, et retombe de tout son poids : le sol se souleve autour de lui et tout le monde s'envole. */
    private static void quake(ServerPlayer player, Move move) {
        float damage = 22 * Skills.scale(player, move);
        sound(player, SoundEvents.RAVAGER_AMBIENT, 1.4F, 0.6F);
        JuraForm.act(player, JuraForm.LEAP, LEAP_MAX, t -> {
            player.fallDistance = 0;
            if (t < CROUCH) return false;
            Vec3 way = EarthForm.flat(player);
            if (t == CROUCH) {
                GumForm.boost(player, way.scale(0.62).add(0, 1.12, 0));
                sound(player, SoundEvents.RAVAGER_STEP, 2F, 0.5F);
                sound(player, SoundEvents.PHANTOM_FLAP, 1.6F, 0.5F);
                return false;
            }
            if (t < CROUCH + 11) return false;
            // le sommet est passe : il tombe comme une pierre
            GumForm.boost(player, way.scale(0.2).add(0, -1.7, 0));
            Vec3 feet = player.position().add(0, 0.2, 0);
            if (!player.onGround() && GearForm.stop(player, feet, feet.add(0, -1.9, 0)).y <= feet.y - 1.89) return false;
            land(player, damage);
            return true;
        });
    }

    private static void land(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 floor = Wild.floor(level, player.position()), at = floor == null ? player.position() : floor;
        int soil = Wild.soil(level, at);
        ShowEntity.show(player, ShowEntity.Kind.QUAKE, at, EarthForm.flat(player), QUAKE, soil, 32);
        Wild.sound(player, at, SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.6F);
        Wild.sound(player, at, SoundEvents.RAVAGER_ROAR, 1.8F, 0.6F);
        Wild.sound(player, at, SoundEvents.MACE_SMASH_GROUND_HEAVY, 2F, 0.6F);
        BlockState state = Block.stateById(soil);
        level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, at.x, at.y + 0.2, at.z, 26, QUAKE * 0.42, 0.1, QUAKE * 0.42, 0.012);
        if (!state.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y + 0.3, at.z, 140, QUAKE * 0.45, 0.3, QUAKE * 0.45, 0.25);
        for (LivingEntity e : GearForm.around(player, at, QUAKE + 0.5, 3.5)) {
            Vec3 away = e.position().subtract(at).multiply(1, 0, 1);
            double far = Math.min(1, away.length() / QUAKE), hold = 1 - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE) * 0.6;
            Vec3 out = away.lengthSqr() < 1e-4 ? EarthForm.flat(player) : away.normalize();
            if (Wild.strike(player, e, (float) (damage * (1 - 0.45 * far)), out, 0, 0)) Wild.toss(e, new Vec3(out.x * 0.55, 1.15 - 0.4 * far, out.z * 0.55).scale(hold));
        }
        JuraForm.act(player, JuraForm.LAND, LAND_TIME, t -> {
            player.fallDistance = 0;
            return false;
        });
    }

    // ------------------------------------------------------------------ cage fossile

    /** Il frappe le sol : le squelette d'un ancetre en sort, et ses cotes se referment sur ceux qui sont la. */
    private static boolean cage(ServerPlayer player, Move move) {
        Vec3 at = Wild.aimed(player, 22);
        if (at == null) return refuse(player, "onepiecemod.jura.noground");
        Vec3 to = at.subtract(player.position()).multiply(1, 0, 1), way = to.lengthSqr() < 1 ? EarthForm.flat(player) : to.normalize();
        float scale = Skills.scale(player, move);
        sound(player, SoundEvents.RAVAGER_AMBIENT, 1.4F, 0.7F);
        JuraForm.act(player, JuraForm.CALL, STOMP_TIME, t -> {
            if (t != STOMP_AT) return false;
            sound(player, SoundEvents.MACE_SMASH_GROUND, 2F, 0.6F);
            sound(player, SoundEvents.RAVAGER_ROAR, 1.6F, 0.7F);
            bones(player, at, way, scale);
            return false;
        });
        return true;
    }

    private static void bones(ServerPlayer player, Vec3 at, Vec3 way, float scale) {
        ServerLevel level = player.serverLevel();
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.FOSSIL, at, way, 1.15, Wild.soil(level, at), RISE + HELD + 40);
        Vec3 side = way.cross(Wild.UP);
        Set<LivingEntity> caught = new HashSet<>();
        Wild.sound(player, at, SoundEvents.BONE_BLOCK_BREAK, 2F, 0.5F);
        Wild.sound(player, at, SoundEvents.ROOTED_DIRT_BREAK, 2F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (t == RISE - 1) {
                Wild.sound(player, at, SoundEvents.EVOKER_FANGS_ATTACK, 2F, 0.6F);
                Wild.sound(player, at, SoundEvents.BONE_BLOCK_PLACE, 2F, 0.6F);
                for (LivingEntity e : GearForm.around(player, at, 4.2, 4)) {
                    Vec3 to = e.position().subtract(at);
                    if (Math.abs(to.dot(way)) > 3.4 || Math.abs(to.dot(side)) > 2.7) continue;
                    // un colosse n'y tient pas : il est seulement mordu
                    if (Wild.strike(player, e, (e.getBbWidth() > 3 ? 16 : 9) * scale, way, 0, 0) && e.getBbWidth() <= 3) caught.add(e);
                }
            }
            if (t < RISE) return false;
            for (LivingEntity e : caught) if (e.isAlive()) hold(e, at, way, side);
            if (t % 20 == 10) for (LivingEntity e : caught) if (e.isAlive()) {
                Wild.strike(player, e, 2.5F * scale, way, 0, 0);
                level.sendParticles(GREEN, e.getX(), e.getY() + e.getBbHeight() / 2, e.getZ(), 10, 0.3, 0.4, 0.3, 0);
            }
            return t >= RISE + HELD;
        }).onEnd = () -> {
            show.leave(BREAK);
            Wild.sound(player, at, SoundEvents.BONE_BLOCK_BREAK, 1.8F, 0.7F);
        };
    }

    /** Entre les cotes : on ne sort pas, on ne saute pas, et on bouge a peine. */
    private static void hold(LivingEntity e, Vec3 at, Vec3 way, Vec3 side) {
        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 4, true, false, true));
        e.addEffect(new MobEffectInstance(MobEffects.JUMP, 10, 200, true, false, false));
        Vec3 to = e.position().subtract(at);
        double along = to.dot(way), off = to.dot(side), a = Mth.clamp(along, -2.1, 2.1) - along, b = Mth.clamp(off, -1.2, 1.2) - off, up = to.y > 1.6 ? -0.5 : Math.min(0, e.getDeltaMovement().y);
        if (Math.abs(a) + Math.abs(b) < 0.01 && to.y <= 1.6) return;
        Wild.toss(e, way.scale(a * 0.6).add(side.scale(b * 0.6)).add(0, up, 0));
    }

    // ------------------------------------------------------------------ meute d'energie

    /** Il appelle : cinq petits predateurs de lumiere courent mordre les ennemis les plus proches. */
    private static void pack(ServerPlayer player, Move move) {
        float damage = 4.5F * Skills.scale(player, move);
        JuraForm.act(player, JuraForm.SKY, SKY_TIME, t -> {
            if (t == SKY_AT) {
                sound(player, SoundEvents.RAVAGER_ROAR, 2.4F, 0.9F);
                sound(player, SoundEvents.WOLF_HOWL, 1.8F, 0.6F);
                Map<Integer, Integer> chased = new HashMap<>();
                for (int i = 0; i < PACK; i++) raptor(player, i, damage, chased);
            }
            return false;
        });
    }

    private static void raptor(ServerPlayer player, int i, float damage, Map<Integer, Integer> chased) {
        ServerLevel level = player.serverLevel();
        Vec3 out = Vec3.directionFromRotation(0, player.getYRot() + (i - 2) * 42), first = Wild.floor(level, player.position().add(out.scale(2.6))), start = first == null || Math.abs(first.y - player.getY()) > 3 ? player.position() : first;
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.RAPTOR, start, out, 0.5, i, HUNT + 20);
        level.sendParticles(GREEN, start.x, start.y + 0.8, start.z, 24, 0.5, 0.6, 0.5, 0);
        Vec3[] at = {start}, way = {out};
        LivingEntity[] prey = {null};
        int[] n = {0, 0};
        EarthForm.start(level, player, (j, t) -> {
            if (t >= HUNT || player.isRemoved() || player.level() != level) return true;
            if (prey[0] == null || !prey[0].isAlive() || prey[0].isRemoved() || t % 24 == 3 * i) prey[0] = quarry(player, at[0], i, chased);
            Vec3 goal = prey[0] != null ? prey[0].position() : player.position().add(Vec3.directionFromRotation(0, t * 5 + i * 72).scale(4));
            Vec3 to = goal.subtract(at[0]).multiply(1, 0, 1);
            double far = to.length(), reach = prey[0] != null ? prey[0].getBbWidth() / 2 + 0.8 : 0.4, step = Math.min(prey[0] != null ? 0.56 : 0.42, Math.max(0, far - reach));
            if (far > 0.1) way[0] = way[0].scale(0.55).add(to.normalize().scale(0.45)).normalize();
            Vec3 next = at[0].add(way[0].scale(step));
            int y = EarthForm.ground(level, next.x, at[0].y + 0.1, next.z, 2);
            // le sol monte ou descend : il suit, ou il tombe ; trop loin, il revient aupres du predateur
            at[0] = new Vec3(next.x, at[0].y + Mth.clamp((y == EarthForm.NONE ? at[0].y - 1 : y + 1) - at[0].y, -0.7, 0.6), next.z);
            if (at[0].distanceToSqr(player.position()) > 40 * 40) at[0] = player.position();
            show.at(at[0], way[0]);
            n[1]--;
            if (prey[0] != null && far <= reach + 0.7 && Math.abs(prey[0].getY() - at[0].y) < 3 && n[1] <= 0) {
                n[1] = 13;
                // le numero change a chaque morsure : le client la joue
                show.setAux(i | ++n[0] << 3);
                if (Wild.strike(player, prey[0], damage, way[0], 0.2, 0)) level.sendParticles(ParticleTypes.CRIT, prey[0].getX(), prey[0].getY() + prey[0].getBbHeight() / 2, prey[0].getZ(), 8, 0.3, 0.3, 0.3, 0.2);
                Wild.sound(player, at[0], SoundEvents.WOLF_GROWL, 0.8F, 0.8F + 0.1F * i);
                Wild.sound(player, at[0], SoundEvents.EVOKER_FANGS_ATTACK, 0.5F, 1.4F);
            }
            if (t % 5 == i) level.sendParticles(GREEN, at[0].x, at[0].y + 0.7, at[0].z, 2, 0.3, 0.3, 0.3, 0);
            return false;
        }).onEnd = () -> {
            show.leave(8);
            level.sendParticles(GREEN, at[0].x, at[0].y + 0.8, at[0].z, 26, 0.5, 0.6, 0.5, 0);
        };
    }

    /** Sa proie : la plus proche, mais ils ne se jettent pas tous sur la meme. */
    private static LivingEntity quarry(ServerPlayer player, Vec3 at, int i, Map<Integer, Integer> chased) {
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(20, 6, 20), e -> Moves.canHit(player, e) && !e.isInWater())) {
            long others = chased.entrySet().stream().filter(c -> c.getKey() != i && c.getValue() == e.getId()).count();
            // les betes paisibles ne l'interessent que si le joueur les vise
            double score = Math.sqrt(e.distanceToSqr(at)) + 5 * others + (e instanceof net.minecraft.world.entity.monster.Enemy || e instanceof net.minecraft.world.entity.player.Player || e == player.getLastHurtMob() || e.getHealth() < e.getMaxHealth() ? 0 : 60);
            if (score < least && score < 40) {
                least = score;
                best = e;
            }
        }
        if (best == null) chased.remove(i);
        else chased.put(i, best.getId());
        return best;
    }

    // ------------------------------------------------------------------ meteorite

    /** Il rugit vers le ciel, et le ciel repond : une meteorite tombe la ou il regarde. */
    private static boolean meteor(ServerPlayer player, Move move) {
        Vec3 goal = Wild.aimed(player, 48);
        if (goal == null) return refuse(player, "onepiecemod.jura.noground");
        float damage = 42 * Skills.scale(player, move);
        JuraForm.act(player, JuraForm.SKY, SKY_TIME, t -> {
            if (t == SKY_AT) {
                sound(player, SoundEvents.WARDEN_ROAR, 3F, 0.9F);
                sound(player, SoundEvents.RAVAGER_ROAR, 3F, 0.5F);
                fall(player, goal, damage);
            }
            return false;
        });
        return true;
    }

    private static void fall(ServerPlayer player, Vec3 goal, float damage) {
        ServerLevel level = player.serverLevel();
        // elle passe au-dessus de lui, un peu sur le cote
        Vec3 flat = EarthForm.flat(player), way = flat.scale(0.55).add(flat.cross(Wild.UP).scale(-0.3)).add(0, -1.15, 0).normalize(), from = goal.subtract(way.scale(58));
        ShowEntity rock = ShowEntity.show(player, ShowEntity.Kind.METEOR, from, way, 1.6, 0, FALL + 20);
        EarthForm.start(level, player, (j, t) -> {
            double u = Math.min(1, (t + 1) / (double) FALL);
            Vec3 next = from.lerp(goal, Math.pow(u, 1.2));
            rock.at(next, way);
            level.sendParticles(ParticleTypes.LARGE_SMOKE, next.x, next.y, next.z, 6, 0.8, 0.8, 0.8, 0.02);
            if (t % 7 == 0) level.playSound(null, goal.x, goal.y, goal.z, SoundEvents.BLAZE_SHOOT, net.minecraft.sounds.SoundSource.PLAYERS, 3F, 0.4F + 0.02F * t);
            // un cercle de flammes montre ou elle va tomber
            for (int i = 0; i < 6; i++) {
                double a = Math.toRadians(60 * i + 13 * t);
                level.sendParticles(ParticleTypes.FLAME, goal.x + Math.cos(a) * CRASH * 0.8, goal.y + 0.15, goal.z + Math.sin(a) * CRASH * 0.8, 1, 0, 0, 0, 0);
            }
            if (u < 1) return false;
            rock.discard();
            crash(player, goal, damage);
            return true;
        }).onEnd = () -> rock.leave(3);
    }

    private static void crash(ServerPlayer player, Vec3 at, float damage) {
        ServerLevel level = player.serverLevel();
        ShowEntity.show(player, ShowEntity.Kind.CRASH, at, EarthForm.flat(player), CRASH, Wild.soil(level, at), 34);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, at.x, at.y + 1, at.z, 2, 1, 0.3, 1, 0);
        level.sendParticles(ParticleTypes.LAVA, at.x, at.y + 0.6, at.z, 50, 2.4, 0.4, 2.4, 0);
        level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, at.x, at.y + 1, at.z, 30, 2.6, 0.6, 2.6, 0.02);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), net.minecraft.sounds.SoundSource.PLAYERS, 5F, 0.5F);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.LIGHTNING_BOLT_IMPACT, net.minecraft.sounds.SoundSource.PLAYERS, 4F, 0.5F);
        Wild.blast(player, at, CRASH, 6, damage, 1.5, 8);
        crater(player, at);
    }

    /** Un bol dans le sol, comme les autres meteorites du mod : coffres, blocs incassables et zones protegees ne sont jamais touches. */
    private static void crater(ServerPlayer player, Vec3 at) {
        ServerLevel level = player.serverLevel();
        BlockPos middle = BlockPos.containing(at.x, at.y - 0.5, at.z);
        int reach = Mth.ceil(CRATER);
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-reach, -reach, -reach), middle.offset(reach, reach, reach))) {
            double dx = pos.getX() + 0.5 - at.x, dy = pos.getY() + 0.5 - at.y, dz = pos.getZ() + 0.5 - at.z, deep = dy < 0 ? dy * 1.7 : dy, edge = CRATER - player.getRandom().nextDouble() * 0.7;
            if (dx * dx + deep * deep + dz * dz > edge * edge) continue;
            BlockState state = level.getBlockState(pos);
            if (ZushiEntity.breakable(player, level, pos, state)) level.setBlockAndUpdate(pos.immutable(), Blocks.AIR.defaultBlockState());
        }
    }

    private JuraWild() {}
}
