package net.lecailloue.onepiece;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Les grandes attaques du pterosaure : les lames de feu, les serres, la pluie de braises, la tornade, la nuee de feu et le volcan.
 * Les gestes sont dans PteroBody (animations de tools/voxel/pterosaure_gestes.py), les effets dans DinoShow.
 */
public final class PteroWild {
    /** Les gestes, en ticks : leur duree, et le moment ou l'attaque part. */
    public static final int BLADES_TIME = 20, BLADE_AT = 6, SWOOP_MAX = 18, CLIMB = 25, CARRY_TIME = 31, RAIN_TIME = 56, SLAM_TIME = 24, SLAM_AT = 10, CRY_TIME = 22, CRY_AT = 6;
    /** Le volcan : il sort, il crache, il rentre. */
    public static final int RISE = 16, SINK = 16;
    private static final int WHIRL = 100, BURN = 110, FLIGHT = 130, BIRDS = 6;
    /** En blocs : le pied du volcan. */
    public static final double FOOT = 5.4;

    static boolean use(ServerPlayer player, Move move) {
        switch (move) {
            case PTEROBLADES -> blades(player, move);
            case PTEROGRAB -> { return grab(player, move); }
            case PTEROEMBERS -> embers(player, move);
            case PTEROTWISTER -> twister(player, move);
            case PTEROFLOCK -> flock(player, move);
            default -> { return volcano(player, move); }
        }
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) { Wild.sound(player, player.position().add(0, 2, 0), sound, volume, pitch); }

    // ------------------------------------------------------------------ lames de feu

    /** Une aile, puis l'autre : deux lames de feu qui se croisent en filant tout droit. */
    private static void blades(ServerPlayer player, Move move) {
        float damage = 10 * Skills.scale(player, move);
        sound(player, SoundEvents.PHANTOM_FLAP, 1.6F, 0.8F);
        PteroForm.act(player, PteroForm.BLADES, BLADES_TIME, t -> {
            // la seconde part deux ticks plus tard, plus vite : elles se rejoignent en croix
            if (t == BLADE_AT) blade(player, 0, 1.4, damage);
            if (t == BLADE_AT + 2) blade(player, 1, 1.75, damage);
            return false;
        });
    }

    private static void blade(ServerPlayer player, int which, double speed, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 way = player.getLookAngle(), from = player.getEyePosition().add(0, -0.9, 0).add(way.scale(1.2));
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.BLADE, from, way, 1, which, 40);
        Set<Integer> cut = new HashSet<>();
        Vec3[] at = {from};
        sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 1.8F, 0.6F + 0.15F * which);
        sound(player, SoundEvents.BLAZE_SHOOT, 1.2F, 0.8F);
        EarthForm.start(level, player, (j, t) -> {
            Vec3 next = GearForm.stop(player, at[0], at[0].add(way.scale(speed)));
            boolean wall = next.distanceToSqr(at[0]) < speed * speed * 0.86;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(at[0], next).inflate(2, 1.8, 2), e -> Moves.canHit(player, e))) {
                if (!cut.add(e.getId()) || !Wild.strike(player, e, damage, way, 0.55, 4)) continue;
                level.sendParticles(ParticleTypes.FLAME, e.getX(), e.getY() + e.getBbHeight() / 2, e.getZ(), 12, 0.3, 0.4, 0.3, 0.06);
            }
            at[0] = next;
            show.at(next, way);
            level.sendParticles(ParticleTypes.FLAME, next.x, next.y, next.z, 4, 1, 0.7, 1, 0.02);
            if (!wall) return t >= 14;
            level.sendParticles(ParticleTypes.LAVA, next.x, next.y, next.z, 8, 0.6, 0.6, 0.6, 0);
            Wild.sound(player, next, SoundEvents.FIRECHARGE_USE, 1F, 0.8F);
            return true;
        }).onEnd = () -> show.leave(3);
    }

    // ------------------------------------------------------------------ serres

    /** Il fond sur sa proie, l'emporte tres haut, et la lache. */
    private static boolean grab(ServerPlayer player, Move move) {
        LivingEntity prey = prey(player, 18);
        if (prey == null) return refuse(player, "onepiecemod.no_target");
        float power = Skills.scale(player, move);
        PteroForm.lift(player);
        sound(player, SoundEvents.PHANTOM_SWOOP, 1.8F, 0.8F);
        PteroForm.act(player, PteroForm.GRAB, SWOOP_MAX, t -> {
            player.fallDistance = 0;
            if (!prey.isAlive() || prey.isRemoved()) return true;
            Vec3 to = prey.position().add(0, prey.getBbHeight() + 0.1, 0).subtract(player.position());
            if (to.length() > 1.7 + prey.getBbWidth() / 2) {
                GumForm.boost(player, to.normalize().scale(Math.min(1.5, 0.25 + to.length() * 0.45)));
                return false;
            }
            if (!Wild.strike(player, prey, 7 * power, Wild.UP, 0, 0)) return true;
            sound(player, SoundEvents.PLAYER_ATTACK_CRIT, 1.6F, 0.7F);
            sound(player, SoundEvents.PHANTOM_BITE, 1.8F, 0.6F);
            // trop gros pour etre emporte : il est seulement lacere
            if (prey.getBbWidth() > 2.4F || prey.getMaxHealth() > 250) {
                Wild.strike(player, prey, 12 * power, Wild.UP, 0, 0);
                GumForm.boost(player, new Vec3(0, 0.7, 0));
            } else carry(player, prey, 20 * power);
            return true;
        });
        return true;
    }

    /** L'ennemi vise ; a defaut, le plus proche devant lui. */
    private static LivingEntity prey(ServerPlayer player, double range) {
        LivingEntity best = Moves.aimedTarget(player, range);
        if (best != null) return best;
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        double least = 0.45;
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range), e -> Moves.canHit(player, e) && player.hasLineOfSight(e))) {
            Vec3 to = e.getBoundingBox().getCenter().subtract(eye);
            double score = to.normalize().dot(look) - 0.02 * to.length();
            if (to.length() > range || score < least) continue;
            least = score;
            best = e;
        }
        return best;
    }

    private static void carry(ServerPlayer player, LivingEntity prey, float crash) {
        double low = prey.getY();
        ShowEntity.wear(player, ShowEntity.Kind.GRIP, 1, prey.getId(), CLIMB + 1);
        PteroForm.act(player, PteroForm.CARRY, CARRY_TIME, t -> {
            player.fallDistance = 0;
            if (!prey.isAlive() || prey.isRemoved()) return true;
            if (t < CLIMB) {
                Vec3 ahead = EarthForm.flat(player).scale(0.16);
                GumForm.boost(player, new Vec3(ahead.x, t < 3 ? 0.4 : 0.82, ahead.z));
                hang(player, prey, low);
                if (t % 8 == 1) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 1.2F, 1F);
                return false;
            }
            if (t == CLIMB) {
                ShowEntity.drop(player, ShowEntity.Kind.GRIP, 1);
                GumForm.boost(player, new Vec3(0, 0.25, 0));
                sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.2F, 1.8F);
                drop(player, prey, crash);
            }
            return false;
        });
    }

    /** Il pend sous les serres. Un joueur garde la main sur son corps : on le tire ; les autres sont poses la. */
    private static void hang(ServerPlayer player, LivingEntity prey, double low) {
        Vec3 at = new Vec3(player.getX(), Math.max(low, player.getY() - prey.getBbHeight() - 0.05), player.getZ());
        prey.fallDistance = 0;
        if (prey instanceof ServerPlayer) {
            Vec3 to = at.subtract(prey.position()).add(player.getDeltaMovement());
            Wild.toss(prey, to.scale(Math.min(1, 1.6 / Math.max(0.01, to.length()))));
        } else if (prey.level().noCollision(prey, prey.getBoundingBox().move(at.subtract(prey.position())).deflate(0.05))) {
            prey.moveTo(at.x, at.y, at.z, prey.getYRot(), prey.getXRot());
            prey.setDeltaMovement(Vec3.ZERO);
        }
    }

    /** Il tombe comme une pierre ; a l'arrivee, le sol eclate. */
    private static void drop(ServerPlayer player, LivingEntity prey, float damage) {
        ServerLevel level = player.serverLevel();
        EarthForm.start(level, player, (j, t) -> {
            if (!prey.isAlive() || prey.isRemoved() || prey.level() != level || t > 80) return true;
            prey.fallDistance = 0;
            Vec3 feet = prey.position().add(0, 0.1, 0);
            Wild.toss(prey, new Vec3(0, -1.9, 0));
            if (!prey.onGround() && !prey.isInWater() && GearForm.stop(player, feet, feet.add(0, -2, 0)).y <= feet.y - 1.99) return false;
            Vec3 floor = Wild.floor(level, prey.position()), at = floor == null ? prey.position() : floor;
            int soil = Wild.soil(level, at);
            BlockState state = Block.stateById(soil);
            ShowEntity.show(player, ShowEntity.Kind.SHOCK, at, EarthForm.flat(player), 2.6, soil, 15);
            if (!state.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y + 0.2, at.z, 60, 0.9, 0.2, 0.9, 0.2);
            Wild.sound(player, at, SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 0.9F);
            Wild.sound(player, at, SoundEvents.PLAYER_BIG_FALL, 2F, 0.6F);
            Wild.strike(player, prey, damage, Wild.UP, 0, 0);
            for (LivingEntity e : GearForm.around(player, at, 2.8, 2)) if (e != prey) Wild.strike(player, e, damage * 0.5F, e.position().subtract(at).multiply(1, 0, 1).normalize(), 0.6, 0);
            return true;
        });
    }

    // ------------------------------------------------------------------ pluie de braises

    /** D'en haut, des boules de lave tombent sous lui : une sur deux vise un ennemi. S'il est au sol, il s'envole d'abord. */
    private static void embers(ServerPlayer player, Move move) {
        float damage = 5.5F * Skills.scale(player, move);
        ServerLevel level = player.serverLevel();
        PteroForm.lift(player);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.2F, 1.6F);
        PteroForm.act(player, PteroForm.EMBERS, RAIN_TIME, t -> {
            player.fallDistance = 0;
            Vec3 floor = Wild.floor(level, player.position()), v = player.getDeltaMovement();
            double high = floor == null ? 20 : player.getY() - floor.y;
            if (t < 20 && high < 8) GumForm.boost(player, new Vec3(v.x * 0.6, 0.55, v.z * 0.6));
            if (t < 8 || t > RAIN_TIME - 6 || t % 3 != 0) return false;
            var r = player.getRandom();
            Vec3 heart = player.position().add(0, 0.5, 0), from = heart.add((r.nextDouble() - 0.5) * 3, 0, (r.nextDouble() - 0.5) * 3), to = null;
            if (t % 2 == 0) {
                var below = GearForm.around(player, player.position(), 9, 40).stream().filter(e -> e.getY() < player.getY()).toList();
                if (!below.isEmpty()) to = below.get(r.nextInt(below.size())).position();
            }
            if (to == null) {
                double a = r.nextDouble() * Math.PI * 2, far = 6.5 * Math.sqrt(r.nextDouble());
                to = player.position().add(Math.cos(a) * far, 0, Math.sin(a) * far);
                Vec3 ground = Wild.floor(level, to);
                to = ground == null ? to.add(0, -20, 0) : ground;
            }
            Wild.lob(player, from, to, 0, Mth.clamp((int) (from.distanceTo(to) / 1.15), 4, 40), 1.25, damage, 2.7);
            Wild.sound(player, from, SoundEvents.BLAZE_SHOOT, 0.8F, 0.6F + r.nextFloat() * 0.2F);
            return false;
        });
    }

    // ------------------------------------------------------------------ tornade de feu

    /** Un grand battement d'ailes leve une tornade brulante : elle avance, aspire les ennemis et les fait tourner. */
    private static void twister(ServerPlayer player, Move move) {
        float damage = 2 * Skills.scale(player, move);
        PteroForm.act(player, PteroForm.GUST, SLAM_TIME, t -> {
            if (t == 5) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 2F, 0.6F);
            if (t == SLAM_AT) whirl(player, damage);
            return false;
        });
    }

    private static void whirl(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 way = EarthForm.flat(player), first = Wild.floor(level, player.position().add(way.scale(4)));
        Vec3[] at = {first == null ? player.position().add(way.scale(4)) : first};
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.TORNADO, at[0], way, 1, 0, WHIRL + 20);
        Wild.sound(player, at[0], SoundEvents.BLAZE_SHOOT, 2F, 0.4F);
        EarthForm.start(level, player, (j, t) -> {
            boolean end = t >= WHIRL;
            Vec3 next = at[0].add(way.scale(0.34));
            int y = EarthForm.ground(level, next.x, at[0].y, next.z, 2);
            // contre une pente trop raide, elle tourne sur place
            if (y != EarthForm.NONE || !EarthForm.solid(level, net.minecraft.core.BlockPos.containing(next.x, at[0].y + 1, next.z))) {
                at[0] = new Vec3(next.x, at[0].y + Mth.clamp((y == EarthForm.NONE ? at[0].y - 1 : y + 1) - at[0].y, -0.5, 0.5), next.z);
                show.at(at[0]);
            }
            for (LivingEntity e : GearForm.around(player, at[0], 7, 11)) {
                if (e.getY() < at[0].y - 3) continue;
                Vec3 to = at[0].subtract(e.position()).multiply(1, 0, 1), in = to.lengthSqr() < 0.04 ? Vec3.ZERO : to.normalize(), round = in.cross(Wild.UP);
                double hold = 1 - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE) * 0.7;
                if (end) Wild.toss(e, in.scale(-0.95).add(0, 0.8, 0).scale(hold));
                else Wild.toss(e, in.scale(to.length() > 2.2 ? 0.46 : 0.06).add(round.scale(0.46)).add(way.scale(0.32)).add(0, e.getY() < at[0].y + 5.5 ? 0.32 : 0.02, 0).scale(hold));
                if (t % 8 == 3 && to.length() < 5) Wild.strike(player, e, damage, Wild.UP, 0, 3);
            }
            if (t % 3 == 0) level.sendParticles(ParticleTypes.FLAME, at[0].x, at[0].y + 1.5, at[0].z, 4, 1.4, 1.6, 1.4, 0.06);
            if (t % 12 == 6) Wild.sound(player, at[0], SoundEvents.ENDER_DRAGON_FLAP, 1F, 0.6F);
            if (t % 14 == 2) Wild.sound(player, at[0], SoundEvents.FIRE_AMBIENT, 2F, 0.7F);
            return end;
        }).onEnd = () -> show.leave(9);
    }

    // ------------------------------------------------------------------ nuee de feu

    /** Il crie : six petits pterosaures de feu se jettent sur les ennemis et explosent. */
    private static void flock(ServerPlayer player, Move move) {
        float damage = 8 * Skills.scale(player, move);
        PteroForm.act(player, PteroForm.CRY, CRY_TIME, t -> {
            if (t == CRY_AT) {
                sound(player, SoundEvents.PHANTOM_SWOOP, 2F, 0.5F);
                sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.8F, 1.9F);
            }
            if (t >= CRY_AT && t < CRY_AT + BIRDS) bird(player, t - CRY_AT, damage);
            return false;
        });
    }

    private static void bird(ServerPlayer player, int i, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 look = player.getLookAngle(), right = EarthForm.flat(player).cross(Wild.UP), first = look.scale(0.8).add(right.scale((i % 2 == 0 ? 1 : -1) * (0.35 + 0.2 * (i / 2)))).add(0, 0.25 + 0.12 * (i % 3), 0).normalize();
        Vec3 from = player.getEyePosition().add(first.scale(1.5));
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.BIRD, from, first, 0.38, i, FLIGHT + 20);
        Vec3[] at = {from}, way = {first};
        LivingEntity[] prey = {null};
        EarthForm.start(level, player, (j, t) -> {
            if (t >= FLIGHT || player.isRemoved() || player.level() != level) return true;
            if (t >= 5 && (prey[0] == null || !prey[0].isAlive() || prey[0].isRemoved())) prey[0] = target(player, at[0], i);
            Vec3 goal = prey[0] != null ? prey[0].getBoundingBox().getCenter() : player.position().add(Vec3.directionFromRotation(0, t * 7 + i * 60).scale(4.5)).add(0, 3.2 + 0.5 * Math.sin(t * 0.2 + i), 0);
            Vec3 to = goal.subtract(at[0]);
            double turn = t < 5 ? 0 : Math.min(0.5, 0.14 + 0.012 * t);
            if (to.lengthSqr() > 0.01) way[0] = way[0].scale(1 - turn).add(to.normalize().scale(turn)).normalize();
            Vec3 next = at[0].add(way[0].scale(prey[0] != null ? 0.95 : 0.6)), stop = GearForm.stop(player, at[0], next);
            boolean wall = stop.distanceToSqr(next) > 1e-4;
            LivingEntity hit = GearForm.touched(player, at[0], stop, 0.5);
            at[0] = stop;
            show.at(stop, way[0]);
            level.sendParticles(ParticleTypes.FLAME, stop.x, stop.y, stop.z, 2, 0.15, 0.15, 0.15, 0.01);
            if (hit == null && !wall) return false;
            // sans proie, un mur le fait seulement tourner
            if (hit == null && prey[0] == null) {
                way[0] = way[0].scale(-1).add(0, 0.4, 0).normalize();
                return false;
            }
            Wild.scorch(player, stop, 2.8, damage, 4);
            show.discard();
            return true;
        }).onEnd = () -> show.leave(6);
    }

    /** Le plus proche ; mais chacun commence par le sien, s'il y en a assez. */
    private static LivingEntity target(ServerPlayer player, Vec3 at, int i) {
        var near = player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(26, 18, 26), e -> Moves.canHit(player, e)
                        && (e instanceof net.minecraft.world.entity.monster.Enemy || e instanceof net.minecraft.world.entity.player.Player || e == player.getLastHurtMob() || e.getHealth() < e.getMaxHealth())).stream()
                .sorted(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(at))).toList();
        return near.isEmpty() ? null : near.get(i % near.size());
    }

    // ------------------------------------------------------------------ volcan

    /** Il s'abat vers le sol : un volcan en sort la ou il regarde, et crache des roches de lave tout autour. */
    private static boolean volcano(ServerPlayer player, Move move) {
        Vec3 at = Wild.aimed(player, 30);
        if (at == null) return refuse(player, "onepiecemod.jura.noground");
        float power = Skills.scale(player, move);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.8F, 1.1F);
        PteroForm.act(player, PteroForm.CALL, SLAM_TIME, t -> {
            if (t == 5) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 2F, 0.6F);
            if (t == SLAM_AT) erupt(player, at, power);
            return false;
        });
        return true;
    }

    private static void erupt(ServerPlayer player, Vec3 at, float power) {
        ServerLevel level = player.serverLevel();
        int soil = Wild.soil(level, at);
        BlockState state = Block.stateById(soil);
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.VOLCANO, at, EarthForm.flat(player), 1, soil, RISE + BURN + SINK + 20);
        Map<Integer, Integer> burnt = new HashMap<>();
        Vec3 mouth = at.add(0, 5.2, 0);
        Wild.sound(player, at, SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.4F);
        Wild.sound(player, at, SoundEvents.ROOTED_DIRT_BREAK, 3F, 0.4F);
        EarthForm.start(level, player, (j, t) -> {
            if (t < RISE && !state.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y + 0.3, at.z, 24, FOOT * 0.45, 0.3, FOOT * 0.45, 0.2);
            // ce qui est sur ses flancs est jete dehors et brule
            for (LivingEntity e : GearForm.around(player, at, FOOT + 0.4, 5)) {
                if (e.getY() < at.y - 1.5 || t - burnt.getOrDefault(e.getId(), -100) < 14) continue;
                boolean first = !burnt.containsKey(e.getId());
                burnt.put(e.getId(), t);
                Vec3 out = e.position().subtract(at).multiply(1, 0, 1);
                out = out.lengthSqr() < 1e-3 ? EarthForm.flat(player) : out.normalize();
                if (Wild.strike(player, e, (first ? 14 : 4) * power, out, 0, 6)) Wild.toss(e, out.scale(first ? 0.75 : 0.5).add(0, first ? 0.85 : 0.35, 0));
            }
            if (t == RISE - 6) {
                Wild.sound(player, mouth, SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.6F);
                Wild.sound(player, mouth, SoundEvents.LAVA_POP, 3F, 0.5F);
                level.sendParticles(ParticleTypes.LAVA, mouth.x, mouth.y, mouth.z, 40, 0.8, 0.6, 0.8, 0);
            }
            if (t >= RISE && t < RISE + BURN) {
                if (t % 4 == 0) spit(player, at, mouth, 6.5F * power);
                if (t % 6 == 0) level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, mouth.x, mouth.y + 5, mouth.z, 4, 1, 1, 1, 0.03);
                if (t % 12 == 0) Wild.sound(player, mouth, SoundEvents.LAVA_AMBIENT, 2F, 0.7F);
            }
            return t >= RISE + BURN;
        }).onEnd = () -> show.leave(SINK);
    }

    /** Une roche de lave en cloche : deux fois sur trois vers un ennemi, sinon au hasard autour. */
    private static void spit(ServerPlayer player, Vec3 at, Vec3 mouth, float damage) {
        var r = player.getRandom();
        var near = r.nextInt(3) == 0 ? java.util.List.<LivingEntity>of() : GearForm.around(player, at, 16, 8);
        Vec3 to;
        if (!near.isEmpty()) to = near.get(r.nextInt(near.size())).position();
        else {
            double a = r.nextDouble() * Math.PI * 2, far = 6 + 8 * r.nextDouble();
            Vec3 there = at.add(Math.cos(a) * far, 0, Math.sin(a) * far), floor = Wild.floor(player.serverLevel(), there);
            to = floor == null ? there : floor;
        }
        double far = to.subtract(at).horizontalDistance();
        Wild.lob(player, mouth, to, 6 + far * 0.18, 14 + (int) (far * 0.7), 1.1, damage, 2.6);
        Wild.sound(player, mouth, SoundEvents.BLAZE_SHOOT, 1.2F, 0.5F + r.nextFloat() * 0.2F);
    }

    private PteroWild() {}
}
