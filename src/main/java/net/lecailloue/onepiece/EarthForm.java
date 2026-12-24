package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.DoubleTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Le fruit de la terre (divin). Sept techniques : un rocher lance (plus il est gros, plus il frappe), une vague de
 * sol, l'ecrasement (une fosse refermee par un couvercle), l'arene (un mur de terre autour de soi), le clap (deux
 * dalles qui se referment), l'ecrasement maximal (les deux ensemble) et la terre (six cubes arraches puis lances).
 *
 * Tout est pilote par des "taches" qui avancent d'un pas a chaque tick du serveur ; les blocs poses ou retires
 * sont temporaires : ils reprennent leur place apres quelques secondes. Les gros morceaux de terre en vol sont des
 * entites d'affichage de blocs (rien a dessiner cote client).
 */
public final class EarthForm {
    static final BlockState AIR = Blocks.AIR.defaultBlockState();
    private static final int FLAGS = 2 | 16;
    static final int NONE = Integer.MIN_VALUE;

    interface Step { boolean run(Job job, int t); }

    static final class Job {
        final ServerLevel level;
        final ServerPlayer owner;
        final Step step;
        int t;
        boolean fire;
        Runnable onEnd;
        final List<Entity> tracked = new ArrayList<>();

        Job(ServerLevel level, ServerPlayer owner, Step step) {
            this.level = level;
            this.owner = owner;
            this.step = step;
        }

        Display.BlockDisplay block(Display.BlockDisplay old, BlockState state, Vec3 base, float sx, float sy, float sz, float yaw) {
            if (old != null && old.isRemoved()) old = null;
            Display.BlockDisplay e = display(level, old, state, base, sx, sy, sz, yaw);
            if (old == null && e != null) tracked.add(e);
            return e;
        }

        void drop(Entity e) {
            if (e == null) return;
            e.discard();
            tracked.remove(e);
        }

        Display.BlockDisplay dir(Display.BlockDisplay old, BlockState state, Vec3 from, Vec3 dir, float w, float h, float len) {
            if (old != null && old.isRemoved()) old = null;
            Display.BlockDisplay e = displayDir(level, old, state, from, dir, w, h, len);
            if (old == null && e != null) tracked.add(e);
            return e;
        }

        void end() {
            if (onEnd != null) {
                Runnable run = onEnd;
                onEnd = null;
                run.run();
            }
            for (Entity e : tracked) e.discard();
            tracked.clear();
            if (CHARGING.get(owner.getUUID()) == this) CHARGING.remove(owner.getUUID());
        }
    }

    private static final class Temp {
        final BlockPos pos;
        BlockState placed;
        final BlockState original;
        long until;

        Temp(BlockPos pos, BlockState placed, BlockState original, long until) {
            this.pos = pos;
            this.placed = placed;
            this.original = original;
            this.until = until;
        }
    }

    /** Un bloc de terre en vol : un rocher, ou l'un des six cubes. */
    private static final class Flying {
        /** Le bloc, ses eclats, ses fissures d'ambre et sa trainee de poussiere : voir ShowRenderer. */
        ShowEntity dress;
        final BlockState state;
        Vec3 pos;
        final Vec3 vel;
        final float size, damage;
        int ttl;

        Flying(ShowEntity dress, BlockState state, Vec3 pos, Vec3 vel, float size, float damage, int ttl) {
            this.dress = dress;
            this.state = state;
            this.pos = pos;
            this.vel = vel;
            this.size = size;
            this.damage = damage;
            this.ttl = ttl;
        }
    }

    private static final class Cube {
        final BlockState state;
        final Vec3 from;
        final double angle;
        final int index;
        Vec3 base;
        ShowEntity dress;
        Flying fly;
        boolean done;

        Cube(BlockState state, Vec3 from, double angle, int index) {
            this.state = state;
            this.from = from;
            this.base = from;
            this.angle = angle;
            this.index = index;
        }
    }

    private static final List<Job> JOBS = new ArrayList<>();
    private static final Map<ServerLevel, Map<Long, Temp>> TEMPS = new HashMap<>();
    private static final Map<UUID, Job> CHARGING = new HashMap<>();

    public static void register() {
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post event) -> tickAll());
    }

    // ------------------------------------------------------------------ boucle

    /** Un pas de toutes les taches, puis le retour des blocs arrives a echeance. */
    public static void tickAll() {
        if (!JOBS.isEmpty()) {
            for (Job job : new ArrayList<>(JOBS)) {
                boolean done;
                try {
                    done = job.step.run(job, job.t++);
                } catch (RuntimeException e) {
                    OnePieceMod.LOGGER.error("[TERRE] tache interrompue", e);
                    done = true;
                }
                if (done) {
                    job.end();
                    JOBS.remove(job);
                }
            }
        }
        if (!TEMPS.isEmpty()) {
            for (Map.Entry<ServerLevel, Map<Long, Temp>> entry : TEMPS.entrySet()) {
                ServerLevel level = entry.getKey();
                long now = level.getGameTime();
                Iterator<Temp> it = entry.getValue().values().iterator();
                while (it.hasNext()) {
                    Temp temp = it.next();
                    if (temp.until <= now) {
                        restore(level, temp);
                        it.remove();
                    }
                }
            }
        }
    }

    /** Tout reprend sa place tout de suite (fin de test, changement de fruit du serveur). */
    public static void flush() {
        for (Job job : new ArrayList<>(JOBS)) job.end();
        JOBS.clear();
        CHARGING.clear();
        for (Map.Entry<ServerLevel, Map<Long, Temp>> entry : TEMPS.entrySet()) {
            for (Temp temp : entry.getValue().values()) restore(entry.getKey(), temp);
        }
        TEMPS.clear();
    }

    public static void cleanup(ServerPlayer player) {
        for (Job job : new ArrayList<>(JOBS)) {
            if (job.owner == player) {
                job.end();
                JOBS.remove(job);
            }
        }
        CHARGING.remove(player.getUUID());
    }

    /** Rappuyer sur le rocher le lance. */
    public static boolean release(ServerPlayer player, Move move) {
        if (move != Move.EARTHROCK) return false;
        Job job = CHARGING.get(player.getUUID());
        if (job == null) return false;
        job.fire = true;
        return true;
    }

    public static boolean charging(ServerPlayer player) { return CHARGING.containsKey(player.getUUID()); }

    public static boolean busy() { return !JOBS.isEmpty(); }

    static Job start(ServerLevel level, ServerPlayer owner, Step step) {
        Job job = new Job(level, owner, step);
        JOBS.add(job);
        return job;
    }

    private static boolean alive(ServerPlayer player) {
        return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.TSUCHI;
    }

    // ------------------------------------------------------------------ lancement

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case EARTHROCK -> rock(player, move);
            case EARTHWAVE -> wave(player, move);
            case EARTHARENA -> arena(player, move);
            case EARTHLAND -> { return land(player, move); }
            case EARTHCRUSH -> { if (target == null) return false; crush(player, move, target); }
            case EARTHCLAP -> { if (target == null) return false; press(player, move, target, false); }
            case EARTHMAX -> { if (target == null) return false; press(player, move, target, true); }
            default -> { return false; }
        }
        return true;
    }

    // ------------------------------------------------------------------ rocher

    /** Le rocher se forme devant soi tant qu'on attend (3 s max), grossit, et part sur la cible quand on rappuie. */
    private static void rock(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        BlockState state = rockState(level, player);
        Flying[] fly = new Flying[1];
        ShowEntity dress = ShowEntity.show(player, ShowEntity.Kind.BOULDER, player.position().add(flat(player).scale(1.3)), flat(player), 0.4, id(state), 170);
        ShowEntity crack = crack(player, player.position().add(flat(player).scale(1.8)), 1.7, 110);
        Job job = start(level, player, (j, t) -> {
            if (fly[0] != null) return fly(j, player, fly[0]);
            if (!alive(player)) return true;
            float size = 1F + 3.5F * Math.min(t, 60) / 60F;
            float k = Math.min(1F, t / 10F);
            Vec3 look = flat(player);
            double ahead = 0.8 + size * 0.5;
            Vec3 base = new Vec3(player.getX() + look.x * ahead, player.getY() + 0.4 + k * 1.2 - (1 - k) * size, player.getZ() + look.z * ahead);
            dress.at(base.add(0, size / 2, 0), look);
            dress.size(size);
            if (t % 5 == 0) {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), base.x, player.getY() + 0.2, base.z, 6, size * 0.3, 0.1, size * 0.3, 0.05);
            }
            if (t % 10 == 0) level.playSound(null, player.blockPosition(), SoundEvents.STONE_BREAK, SoundSource.PLAYERS, 0.8F, 0.6F + size * 0.1F);
            if (j.fire || t >= 100) {
                CHARGING.remove(player.getUUID());
                Vec3 center = base.add(0, size / 2, 0);
                LivingEntity target = Moves.aimedTarget(player, 60);
                Vec3 dir = target != null ? target.getBoundingBox().getCenter().subtract(center).normalize() : player.getLookAngle();
                float damage = (3F + 3.2F * size) * power;
                fly[0] = new Flying(dress, state, center, dir.scale(1.5), size, damage, 50);
                crack.leave(12);
                level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.6F, 1.4F);
            }
            return false;
        });
        job.onEnd = () -> {
            dress.discard();
            crack.leave(10);
        };
        CHARGING.put(player.getUUID(), job);
    }

    private static BlockState rockState(ServerLevel level, ServerPlayer player) {
        BlockState earth = earthBlock(level.getBlockState(player.blockPosition().below()));
        return earth.is(Blocks.DIRT) ? Blocks.COBBLESTONE.defaultBlockState() : earth;
    }

    /** Un pas de vol : true quand le bloc a explose. */
    private static boolean fly(Job job, ServerPlayer owner, Flying f) {
        ServerLevel level = job.level;
        f.pos = f.pos.add(f.vel);
        f.ttl--;
        f.dress.at(f.pos, f.vel);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, f.state), f.pos.x, f.pos.y, f.pos.z, 2, f.size * 0.3, f.size * 0.3, f.size * 0.3, 0.02);
        AABB box = AABB.ofSize(f.pos, f.size, f.size, f.size).inflate(0.25);
        boolean hit = !level.getEntitiesOfClass(LivingEntity.class, box, e -> Moves.canHit(owner, e)).isEmpty();
        if (!hit && f.vel.lengthSqr() > 1e-4) {
            hit = solid(level, BlockPos.containing(f.pos.add(f.vel.normalize().scale(f.size * 0.5))));
        }
        if (hit || f.ttl <= 0) {
            impact(level, owner, f);
            f.dress.discard();
            return true;
        }
        return false;
    }

    private static void impact(ServerLevel level, ServerPlayer owner, Flying f) {
        double r = f.size * 0.5 + 1.5;
        Vec3 way = f.vel.lengthSqr() > 1e-4 ? f.vel.normalize() : Vec3.ZERO;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(f.pos, r * 2, r * 2, r * 2), x -> Moves.canHit(owner, x))) {
            hurt(owner, e, f.damage, way, 0.6 + f.size * 0.2);
        }
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, f.state), f.pos.x, f.pos.y, f.pos.z, (int) (12 + 8 * f.size), r * 0.5, r * 0.5, r * 0.5, 0.1);
        shock(owner, new Vec3(f.pos.x, f.pos.y - f.size * 0.35, f.pos.z), 1.2 + f.size * 0.75, f.state);
        level.playSound(null, BlockPos.containing(f.pos), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1F, 0.8F);
    }

    // ------------------------------------------------------------------ vague

    /** Le sol se souleve en marches de plus en plus hautes et emporte tout devant. */
    private static void wave(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        // l'amelioration de zone allonge la vague (22 blocs de base) et, des le niveau 3, l'elargit
        float zone = Skills.scale(player, move);
        Vec3 dir = flat(player);
        Vec3 right = new Vec3(-dir.z, 0, dir.x);
        Vec3 start = player.position().add(dir.scale(2));
        Set<Integer> hit = new HashSet<>();
        int steps = Math.round(22 * zone);
        int half = zone >= 1.45F ? 2 : 1;
        int[] ref = {Mth.floor(player.getY())};
        level.playSound(null, player.blockPosition(), SoundEvents.GRAVEL_BREAK, SoundSource.PLAYERS, 1.2F, 0.5F);
        ShowEntity crest = ShowEntity.show(player, ShowEntity.Kind.CREST, start, dir, half == 2 ? 1.6 : 1, id(rockState(level, player)), steps + 12);
        start(level, player, (j, t) -> {
            if (t >= steps) {
                crest.leave(8);
                return true;
            }
            int h = 1 + t * 4 / steps;
            Vec3 center = start.add(dir.scale(t));
            for (int side = -half; side <= half; side++) {
                Vec3 p = center.add(right.scale(side));
                int x = Mth.floor(p.x), z = Mth.floor(p.z);
                int g = ground(level, p.x, ref[0], p.z, 3);
                if (g == NONE) continue;
                if (side == 0) ref[0] = g + 1;
                AABB column = new AABB(x, g + 1, z, x + 1, g + 1 + h, z + 1).inflate(0.25, 0.2, 0.25);
                List<LivingEntity> inside = level.getEntitiesOfClass(LivingEntity.class, column, e -> Moves.canHit(player, e));
                for (LivingEntity e : inside) {
                    if (!hit.add(e.getId())) continue;
                    hurt(player, e, 5F, dir, 1.4);
                    e.setDeltaMovement(e.getDeltaMovement().add(0, 0.5, 0));
                    e.hurtMarked = true;
                }
                BlockState mat = earthBlock(level.getBlockState(new BlockPos(x, g, z)));
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), x + 0.5, g + 1.2, z + 0.5, 4, 0.4, 0.2, 0.4, 0.05);
                if (!inside.isEmpty()) continue;
                for (int y = g + 1; y <= g + h; y++) {
                    BlockPos pos = new BlockPos(x, y, z);
                    if (level.getBlockState(pos).canBeReplaced()) place(level, pos, mat, 60);
                }
            }
            // la poussiere roule en tete, au pied des marches qui se dressent
            crest.at(new Vec3(center.x + dir.x * 0.7, ref[0] + h * 0.35, center.z + dir.z * 0.7), dir);
            if (t % 4 == 0) level.playSound(null, BlockPos.containing(center), SoundEvents.STONE_BREAK, SoundSource.PLAYERS, 1F, 0.7F);
            return false;
        }).onEnd = () -> crest.leave(8);
    }

    // ------------------------------------------------------------------ ecrasement

    /** Une fosse s'ouvre sous la cible, puis un couvercle de terre tombe dessus. */
    private static void crush(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        int cx = Mth.floor(target.getX()), cz = Mth.floor(target.getZ());
        int g0 = ground(level, target.getX(), target.getY(), target.getZ(), 3);
        int G = g0 == NONE ? Mth.floor(target.getY()) - 1 : g0;
        BlockState mat = earthBlock(level.getBlockState(new BlockPos(cx, G, cz)));
        // le couvercle de 5 x 5 et le sceau qui descend avec lui
        ShowEntity seal = ShowEntity.show(player, ShowEntity.Kind.SEAL, new Vec3(cx + 0.5, G + 9, cz + 0.5), Vec3.directionFromRotation(0, 0), 2.4, id(mat) + 2, 20);
        start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            if (t == 0) {
                crack(player, new Vec3(cx + 0.5, G + 1, cz + 0.5), 3.6, 16);
                pit(level, cx, G, cz, 120);
                level.playSound(null, BlockPos.containing(cx, G, cz), SoundEvents.GRAVEL_BREAK, SoundSource.PLAYERS, 1.4F, 0.5F);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), cx + 0.5, G + 1.0, cz + 0.5, 25, 1.2, 0.3, 1.2, 0.1);
            }
            if (t < 12) pull(target, cx, cz, G);
            if (t >= 4 && t < 12) {
                double y = G + 9 - (t - 3) * 1.125;
                seal.at(new Vec3(cx + 0.5, y, cz + 0.5));
            }
            if (t == 12) {
                seal.discard();
                pin(target, cx, cz, G);
                squeeze(level, player, new AABB(cx - 1, G - 4, cz - 1, cx + 2, G + 1, cz + 2), 9F * power);
                lid(level, cx, G, cz, mat, 80);
                level.playSound(null, BlockPos.containing(cx, G, cz), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.2F, 0.7F);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), cx + 0.5, G + 1.0, cz + 0.5, 25, 1.8, 0.3, 1.8, 0.1);
                shock(player, new Vec3(cx + 0.5, G + 1.02, cz + 0.5), 4.6, mat);
                return true;
            }
            return false;
        }).onEnd = () -> seal.leave(7);
    }

    /** La fosse : une cuvette de 5 x 5 en haut, un puits de 3 x 3 dessous, un fond de terre. */
    private static void pit(ServerLevel level, int cx, int G, int cz, int ticks) {
        for (int dx = -2; dx <= 2; dx++) for (int dz = -2; dz <= 2; dz++) place(level, new BlockPos(cx + dx, G, cz + dz), AIR, ticks);
        for (int dy = 1; dy <= 3; dy++) {
            for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) place(level, new BlockPos(cx + dx, G - dy, cz + dz), AIR, ticks);
        }
        BlockState floor = earthBlock(level.getBlockState(new BlockPos(cx, G - 4, cz)));
        for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
            BlockPos pos = new BlockPos(cx + dx, G - 4, cz + dz);
            if (!solid(level, pos)) place(level, pos, floor, ticks);
        }
    }

    /** Le couvercle : une dalle de 5 x 5 au niveau du sol. */
    private static void lid(ServerLevel level, int cx, int G, int cz, BlockState mat, int ticks) {
        for (int dx = -2; dx <= 2; dx++) for (int dz = -2; dz <= 2; dz++) place(level, new BlockPos(cx + dx, G, cz + dz), mat, ticks);
    }

    /** La cible tombe dans la fosse. */
    private static void pull(LivingEntity target, int cx, int cz, int G) {
        if (target == null || !target.isAlive()) return;
        if (Math.abs(target.getX() - (cx + 0.5)) < 1.4 && Math.abs(target.getZ() - (cz + 0.5)) < 1.4 && target.getY() > G - 3 + 0.05) {
            target.setDeltaMovement(0, -1.0, 0);
            target.hurtMarked = true;
            target.fallDistance = 0;
        }
    }

    /** Au fond de la fosse, quoi qu'il arrive. */
    private static void pin(LivingEntity target, int cx, int cz, int G) {
        if (target == null || !target.isAlive()) return;
        if (Math.abs(target.getX() - (cx + 0.5)) < 1.4 && Math.abs(target.getZ() - (cz + 0.5)) < 1.4 && target.getY() > G - 3 + 0.3) {
            target.teleportTo(target.getX(), G - 3, target.getZ());
            target.fallDistance = 0;
        }
    }

    private static void squeeze(ServerLevel level, ServerPlayer owner, AABB box, float damage) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box, x -> Moves.canHit(owner, x))) {
            hurt(owner, e, damage, Vec3.ZERO, 0);
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2));
        }
    }

    // ------------------------------------------------------------------ clap et ecrasement maximal

    /**
     * Deux dalles sortent du sol de chaque cote de la cible puis se referment sur elle. L'ecrasement maximal en est
     * la version geante : une fois refermees, elles s'enfoncent dans une fosse ouverte sous la cible.
     */
    private static void press(ServerPlayer player, Move move, LivingEntity target, boolean big) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 tp = target.position();
        Vec3 away = new Vec3(tp.x - player.getX(), 0, tp.z - player.getZ());
        Vec3 dir = away.lengthSqr() < 1e-4 ? flat(player) : away.normalize();
        Vec3 right = new Vec3(-dir.z, 0, dir.x);
        int cx = Mth.floor(tp.x), cz = Mth.floor(tp.z);
        int g0 = ground(level, tp.x, tp.y, tp.z, 3);
        int G = g0 == NONE ? Mth.floor(tp.y) - 1 : g0;
        Vec3 c = new Vec3(cx + 0.5, G, cz + 0.5);
        float th = big ? 3F : 2F, wd = big ? 5F : 3F, ht = big ? 5F : 4F;
        double far = big ? 6.5 : 4.5, near = th / 2 + 0.05;
        int rise = 8, hold = big ? 4 : 6, close = 6;
        int hit = rise + hold + close;
        BlockState mat = earthBlock(level.getBlockState(new BlockPos(cx, G, cz)));
        // chaque dalle porte une main sculptee tournee vers la cible
        ShowEntity[] carved = new ShowEntity[2];
        for (int s = 0; s < 2; s++) carved[s] = ShowEntity.show(player, ShowEntity.Kind.SLAB, c.add(right.scale((s == 0 ? -1 : 1) * far)).add(0, 1 - ht, 0), right.scale(s == 0 ? 1 : -1), wd, id(mat) * 2 + (big ? 1 : 0), 90);
        start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            if (t == 0) {
                crack(player, c.add(0, 1, 0), big ? 5.5 : 3.4, hit + 4);
                for (int s = -1; s <= 1; s += 2) holes(level, c.add(right.scale(s * far)), right, dir, th / 2, wd / 2, G, 120);
                level.playSound(null, BlockPos.containing(c), SoundEvents.GRAVEL_BREAK, SoundSource.PLAYERS, 1.4F, 0.5F);
            }
            double lat;
            double y;
            if (t < hit) {
                double k = Math.min(1.0, (t + 1) / (double) rise);
                y = G + 1 - ht * 0.6 * (1 - k);
                double p = Math.max(0.0, Math.min(1.0, (t - rise - hold + 1) / (double) close));
                lat = far - (far - near) * p * p;
            } else {
                double sink = big ? Math.max(0.0, Math.min(1.0, (t - hit - 1) / 8.0)) : 0.0;
                y = G + 1 - ht * sink;
                lat = near;
            }
            for (int s = 0; s < 2; s++) {
                Vec3 p = c.add(right.scale((s == 0 ? -1 : 1) * lat));
                carved[s].at(new Vec3(p.x, y, p.z), right.scale(s == 0 ? 1 : -1));
            }
            if (t < rise && t % 2 == 0) {
                for (int s = -1; s <= 1; s += 2) {
                    Vec3 p = c.add(right.scale(s * far));
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), p.x, G + 1.2, p.z, 8, wd * 0.3, 0.2, wd * 0.3, 0.05);
                }
            }
            if (t == hit - 1) {
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c.x - 9, G - 2, c.z - 9, c.x + 9, G + ht + 2, c.z + 9), x -> Moves.canHit(player, x))) {
                    Vec3 v = e.position().subtract(c);
                    if (Math.abs(v.dot(right)) <= th + 0.3 && Math.abs(v.dot(dir)) <= wd / 2 + 0.3) {
                        hurt(player, e, (big ? 12F : 10F) * power, Vec3.ZERO, 0);
                        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2));
                    }
                }
                level.playSound(null, BlockPos.containing(c), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.4F, 0.6F);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), c.x, G + 1.5, c.z, 30, 1.0, 1.0, 1.0, 0.15);
                shock(player, new Vec3(c.x, G + 1.02, c.z), big ? 6.5 : 4.2, mat);
            }
            if (!big) return t >= hit + 8;
            if (t == hit + 1) pit(level, cx, G, cz, 160);
            if (t > hit + 1 && t < hit + 10) pull(target, cx, cz, G);
            if (t == hit + 10) {
                pin(target, cx, cz, G);
                squeeze(level, player, new AABB(cx - 1, G - 4, cz - 1, cx + 2, G + 1, cz + 2), 14F * power);
                lid(level, cx, G, cz, mat, 100);
                level.playSound(null, BlockPos.containing(c), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.6F, 0.5F);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), c.x, G + 1.0, c.z, 40, 2.0, 0.3, 2.0, 0.12);
                shock(player, new Vec3(c.x, G + 1.02, c.z), 9, mat);
                crack(player, new Vec3(c.x, G + 1, c.z), 6.5, 40);
                return true;
            }
            return false;
        }).onEnd = () -> {
            for (ShowEntity hand : carved) hand.leave(4);
        };
    }

    /** Les trous laisses au sol par une dalle qui sort : la terre est "prise" a cet endroit. */
    private static void holes(ServerLevel level, Vec3 center, Vec3 right, Vec3 dir, double halfR, double halfD, int G, int ticks) {
        for (int dx = -5; dx <= 5; dx++) {
            for (int dz = -5; dz <= 5; dz++) {
                BlockPos p = new BlockPos(Mth.floor(center.x) + dx, G, Mth.floor(center.z) + dz);
                Vec3 v = new Vec3(p.getX() + 0.5 - center.x, 0, p.getZ() + 0.5 - center.z);
                if (Math.abs(v.dot(right)) <= halfR + 0.1 && Math.abs(v.dot(dir)) <= halfD + 0.1) {
                    place(level, p, AIR, ticks);
                    place(level, p.below(), AIR, ticks);
                }
            }
        }
    }

    // ------------------------------------------------------------------ arene

    /** Un mur de terre de 4 blocs de haut et 2 d'epaisseur se dresse autour de soi, a 15 blocs. */
    private static void arena(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        // l'amelioration de zone agrandit l'arene (15 blocs de rayon de base)
        double radius = 15 * Skills.scale(player, move);
        int reach = (int) Math.ceil(radius) + 1;
        int baseY = Mth.floor(player.getY());
        int px = Mth.floor(player.getX()), pz = Mth.floor(player.getZ());
        List<int[]> columns = new ArrayList<>();
        for (int dx = -reach; dx <= reach; dx++) {
            for (int dz = -reach; dz <= reach; dz++) {
                double r = Math.sqrt(dx * dx + dz * dz);
                if (r < radius - 2 || r >= radius) continue;
                int g = ground(level, px + dx + 0.5, baseY, pz + dz + 0.5, 10);
                if (g == NONE || Math.abs(g - baseY) > 10) continue;
                columns.add(new int[]{px + dx, g, pz + dz});
            }
        }
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.2F, 0.5F);
        BlockState under = rockState(level, player);
        Vec3 middle = new Vec3(player.getX(), baseY, player.getZ());
        ShowEntity.show(player, ShowEntity.Kind.SEAL, middle.add(0, 0.03, 0), flat(player), radius - 3, 0, 90).leave(90);
        shock(player, middle.add(0, 0.02, 0), 5, under);
        start(level, player, (j, t) -> {
            if (t == 9) for (int i = 0; i < 8; i++) {
                // huit obelisques sur la crete du mur
                double a = i * Math.PI / 4;
                double ox = px + 0.5 + Math.cos(a) * (radius - 1), oz = pz + 0.5 + Math.sin(a) * (radius - 1);
                int best = NONE;
                for (int[] col : columns) if (col[0] == Mth.floor(ox) && col[2] == Mth.floor(oz)) best = col[1];
                if (best != NONE) ShowEntity.show(player, ShowEntity.Kind.OBELISK, new Vec3(ox, best + 5, oz), new Vec3(px + 0.5 - ox, 0, pz + 0.5 - oz), 1, i, 588);
            }
            if (t % 3 == 0 && t <= 9) {
                int h = t / 3 + 1;
                int n = 0;
                for (int[] col : columns) {
                    BlockState mat = earthBlock(level.getBlockState(new BlockPos(col[0], col[1], col[2])));
                    BlockPos pos = new BlockPos(col[0], col[1] + h, col[2]);
                    if (!level.getBlockState(pos).canBeReplaced()) continue;
                    if (!level.getEntitiesOfClass(LivingEntity.class, new AABB(pos)).isEmpty()) continue;
                    place(level, pos, mat, 600);
                    if (n++ % 7 == 0) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, mat), pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 3, 0.4, 0.3, 0.4, 0.05);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.STONE_BREAK, SoundSource.PLAYERS, 1.5F, 0.5F);
            }
            return t >= 9;
        });
    }

    // ------------------------------------------------------------------ la terre

    /** Six cubes de 3 blocs sont arraches du sol, flottent autour de soi, puis partent sur la cible un a un. */
    private static boolean land(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        // chaque niveau d'amelioration arrache un cube de plus (6 de base)
        int count = 6 + Math.round(Skills.step(Skills.Boost.CUBES) * Skills.level(player, move, Skills.FORCE));
        double ring = 3.8 + 0.35 * (count - 6);
        List<Cube> cubes = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            double a = i * 2 * Math.PI / count + 0.5;
            int bx = Mth.floor(player.getX() + Math.cos(a) * 5.5) - 1;
            int bz = Mth.floor(player.getZ() + Math.sin(a) * 5.5) - 1;
            int g = ground(level, bx + 1.5, player.getY(), bz + 1.5, 3);
            if (g == NONE) continue;
            BlockState mat = earthBlock(level.getBlockState(new BlockPos(bx + 1, g, bz + 1)));
            for (int dx = 0; dx < 3; dx++) for (int dy = 0; dy < 3; dy++) for (int dz = 0; dz < 3; dz++) {
                place(level, new BlockPos(bx + dx, g - 2 + dy, bz + dz), AIR, 400);
            }
            cubes.add(new Cube(mat, new Vec3(bx + 1.5, g - 2, bz + 1.5), a, i));
        }
        if (cubes.isEmpty()) return false;
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.2F, 0.6F);
        ShowEntity seal = ShowEntity.wear(player, ShowEntity.Kind.SEAL, ring, 1, 200);
        shock(player, player.position().add(0, 0.05, 0), 5, cubes.get(0).state);
        for (Cube cube : cubes) cube.dress = ShowEntity.show(player, ShowEntity.Kind.BOULDER, cube.from.add(0, 1.5, 0), flat(player), 3, id(cube.state), 200);
        start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            boolean busy = false, waiting = false;
            for (Cube cube : cubes) {
                if (cube.done) continue;
                busy = true;
                if (cube.fly == null) waiting = true;
                if (cube.fly != null) {
                    if (fly(j, player, cube.fly)) cube.done = true;
                    continue;
                }
                double k = Math.min(1.0, t / 20.0);
                double ease = k * k * (3 - 2 * k);
                double spin = cube.angle + t * 0.03;
                Vec3 hover = new Vec3(player.getX() + Math.cos(spin) * ring, player.getY() + 4.2 + (cube.index % 2) * 1.3 + Math.sin(t * 0.2 + cube.index) * 0.15,
                        player.getZ() + Math.sin(spin) * ring);
                cube.base = cube.from.lerp(hover, ease);
                cube.dress.at(cube.base.add(0, 1.5, 0));
                if (t % 6 == cube.index % 6 && t < 20) {
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, cube.state), cube.base.x, cube.base.y, cube.base.z, 4, 1, 0.3, 1, 0.05);
                }
                if (t >= 26 + 6 * cube.index) {
                    Vec3 center = cube.base.add(0, 1.5, 0);
                    LivingEntity target = Moves.aimedTarget(player, 60);
                    Vec3 dir = target != null ? target.getBoundingBox().getCenter().subtract(center).normalize() : player.getLookAngle();
                    cube.fly = new Flying(cube.dress, cube.state, center, dir.scale(1.7), 3F, 8F, 45);
                    level.playSound(null, player.blockPosition(), SoundEvents.STONE_BREAK, SoundSource.PLAYERS, 1F, 0.5F);
                }
            }
            if (!waiting) seal.leave(12);
            return !busy;
        }).onEnd = () -> {
            seal.leave(8);
            for (Cube cube : cubes) if (!cube.done) cube.dress.discard();
        };
        return true;
    }

    // ------------------------------------------------------------------ aides

    private static int id(BlockState state) { return net.minecraft.world.level.block.Block.getId(state); }

    /** Le sol qui se fend en etoile, l'ambre qui luit dans les fissures. */
    private static ShowEntity crack(ServerPlayer owner, Vec3 at, double radius, int time) {
        int g = ground(owner.serverLevel(), at.x, at.y, at.z, 2);
        ShowEntity crack = ShowEntity.show(owner, ShowEntity.Kind.CRACK, new Vec3(at.x, g == NONE || Math.abs(g + 1 - at.y) > 3 ? at.y : g + 1.02, at.z), flat(owner), radius, 0, time + 10);
        start(owner.serverLevel(), owner, (j, t) -> {
            if (t < time) return crack.isRemoved();
            crack.leave(10);
            return true;
        });
        return crack;
    }

    /** Un grand coup sur la terre : sceau, poussiere et morceaux du sol qui sautent. */
    private static void shock(ServerPlayer owner, Vec3 at, double radius, BlockState state) { ShowEntity.show(owner, ShowEntity.Kind.SHOCK, at, flat(owner), radius, id(state), 15); }

    static Vec3 flat(ServerPlayer player) { return Vec3.directionFromRotation(0, player.getYRot()); }

    static void hurt(ServerPlayer owner, LivingEntity e, float damage, Vec3 way, double push) {
        if (!Moves.canHit(owner, e)) return;
        e.hurt(owner.damageSources().playerAttack(owner), damage);
        if (push > 0) {
            e.setDeltaMovement(e.getDeltaMovement().add(way.x * push, 0.25 + push * 0.1, way.z * push));
            e.hurtMarked = true;
        }
    }

    static boolean solid(ServerLevel level, BlockPos pos) {
        return !level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    /** Le bloc du sol sous (x, z) : le plus haut plein avec du vide au-dessus, en partant de "up" blocs au-dessus de y. */
    static int ground(ServerLevel level, double x, double y, double z, int up) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int by = Mth.floor(y) + up; by >= Mth.floor(y) - 12; by--) {
            pos.set(bx, by, bz);
            if (!solid(level, pos)) continue;
            pos.set(bx, by + 1, bz);
            if (!solid(level, pos)) return by;
        }
        return NONE;
    }

    /** La matiere qu'on tire d'un sol : terre pour la terre et l'herbe, grès pour le sable, la pierre reste de la pierre. */
    static BlockState earthBlock(BlockState surface) {
        if (surface.is(BlockTags.SAND)) return (surface.is(Blocks.RED_SAND) ? Blocks.RED_SANDSTONE : Blocks.SANDSTONE).defaultBlockState();
        if (surface.is(BlockTags.BASE_STONE_OVERWORLD) || surface.is(BlockTags.TERRACOTTA)) return surface.getBlock().defaultBlockState();
        return Blocks.DIRT.defaultBlockState();
    }

    /** Pose un bloc temporaire (l'ancien reviendra apres "ticks"). */
    static boolean place(ServerLevel level, BlockPos pos, BlockState state, int ticks) {
        Map<Long, Temp> map = TEMPS.computeIfAbsent(level, l -> new HashMap<>());
        Temp old = map.get(pos.asLong());
        BlockState current = level.getBlockState(pos);
        if (old == null) {
            if (current.getDestroySpeed(level, pos) < 0 || level.getBlockEntity(pos) != null) return false;
            if (current.is(state.getBlock())) return false;
            map.put(pos.asLong(), new Temp(pos.immutable(), state, current, level.getGameTime() + ticks));
        } else {
            old.placed = state;
            old.until = level.getGameTime() + ticks;
        }
        level.setBlock(pos, state, FLAGS);
        return true;
    }

    private static void restore(ServerLevel level, Temp temp) {
        BlockState current = level.getBlockState(temp.pos);
        // quelqu'un a construit autre chose a la place : on n'y touche pas
        if (!(current.is(temp.placed.getBlock()) || current.isAir() || current.canBeReplaced())) return;
        level.setBlock(temp.pos, temp.original, FLAGS);
        if (solid(level, temp.pos)) {
            for (Entity e : level.getEntitiesOfClass(Entity.class, new AABB(temp.pos), x -> !(x instanceof Display))) {
                e.teleportTo(e.getX(), temp.pos.getY() + 1.0, e.getZ());
            }
        }
    }

    static ListTag floats(float... values) {
        ListTag list = new ListTag();
        for (float v : values) list.add(FloatTag.valueOf(v));
        return list;
    }

    /** Un bloc affiche, de taille et de lacet voulus, pose par son centre-bas. Reappeler avec le meme objet le deplace. */
    static Display.BlockDisplay display(ServerLevel level, Display.BlockDisplay old, BlockState state, Vec3 base,
                                                float sx, float sy, float sz, float yaw) {
        Display.BlockDisplay e = old;
        if (e == null) {
            e = EntityType.BLOCK_DISPLAY.create(level);
            if (e == null) return null;
        }
        double cos = Math.cos(yaw), sin = Math.sin(yaw);
        double hx = sx / 2.0, hz = sz / 2.0;
        // le centre du bloc reste sur le point : on retire le decalage du coin tourne
        float tx = (float) -(hx * cos + hz * sin);
        float tz = (float) -(-hx * sin + hz * cos);
        CompoundTag tag = new CompoundTag();
        CompoundTag block = new CompoundTag();
        block.putString("Name", BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString());
        if (!state.getValues().isEmpty()) {
            CompoundTag props = new CompoundTag();
            for (var entry : state.getValues().entrySet()) {
                props.putString(entry.getKey().getName(), propertyValue(entry.getKey(), entry.getValue()));
            }
            block.put("Properties", props);
        }
        tag.put("block_state", block);
        CompoundTag transformation = new CompoundTag();
        transformation.put("left_rotation", floats(0F, (float) Math.sin(yaw / 2), 0F, (float) Math.cos(yaw / 2)));
        transformation.put("right_rotation", floats(0F, 0F, 0F, 1F));
        transformation.put("scale", floats(sx, sy, sz));
        transformation.put("translation", floats(tx, 0F, tz));
        tag.put("transformation", transformation);
        tag.putInt("teleport_duration", 2);
        // eclaire a fond : l'origine peut tomber dans un bloc plein (le sol) et le bloc affiche serait noir
        CompoundTag light = new CompoundTag();
        light.putInt("sky", 15);
        light.putInt("block", 15);
        tag.put("brightness", light);
        tag.putFloat("view_range", 6F);
        ListTag pos = new ListTag();
        pos.add(DoubleTag.valueOf(base.x));
        pos.add(DoubleTag.valueOf(base.y));
        pos.add(DoubleTag.valueOf(base.z));
        tag.put("Pos", pos);
        tag.put("Rotation", floats(0F, 0F));
        e.load(tag);
        if (old == null) level.addFreshEntity(e);
        return e;
    }

    /** Une boite qui part de "from" et s'etire sur "len" dans la direction "dir" (section w x h centree sur l'axe). */
    static Display.BlockDisplay displayDir(ServerLevel level, Display.BlockDisplay old, BlockState state, Vec3 from, Vec3 dir,
                                           float w, float h, float len) {
        Display.BlockDisplay e = old;
        if (e == null) {
            e = EntityType.BLOCK_DISPLAY.create(level);
            if (e == null) return null;
        }
        Vec3 d = dir.lengthSqr() < 1e-6 ? new Vec3(0, 1, 0) : dir.normalize();
        float yaw = (float) Math.atan2(d.x, d.z);
        float pitch = (float) Math.asin(Mth.clamp(d.y, -1.0, 1.0));
        org.joml.Quaternionf q = new org.joml.Quaternionf().rotateY(yaw).rotateX(-pitch);
        org.joml.Vector3f shift = q.transform(new org.joml.Vector3f(-w / 2, -h / 2, 0));
        CompoundTag tag = new CompoundTag();
        CompoundTag block = new CompoundTag();
        block.putString("Name", BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString());
        if (!state.getValues().isEmpty()) {
            CompoundTag props = new CompoundTag();
            for (var entry : state.getValues().entrySet()) {
                props.putString(entry.getKey().getName(), propertyValue(entry.getKey(), entry.getValue()));
            }
            block.put("Properties", props);
        }
        tag.put("block_state", block);
        CompoundTag transformation = new CompoundTag();
        transformation.put("left_rotation", floats(q.x, q.y, q.z, q.w));
        transformation.put("right_rotation", floats(0F, 0F, 0F, 1F));
        transformation.put("scale", floats(w, h, len));
        transformation.put("translation", floats(shift.x, shift.y, shift.z));
        tag.put("transformation", transformation);
        tag.putInt("teleport_duration", 2);
        // eclaire a fond : l'origine peut tomber dans un bloc plein (le sol) et le bloc affiche serait noir
        CompoundTag light = new CompoundTag();
        light.putInt("sky", 15);
        light.putInt("block", 15);
        tag.put("brightness", light);
        tag.putFloat("view_range", 6F);
        ListTag pos = new ListTag();
        pos.add(DoubleTag.valueOf(from.x));
        pos.add(DoubleTag.valueOf(from.y));
        pos.add(DoubleTag.valueOf(from.z));
        tag.put("Pos", pos);
        tag.put("Rotation", floats(0F, 0F));
        e.load(tag);
        if (old == null) level.addFreshEntity(e);
        return e;
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static String propertyValue(net.minecraft.world.level.block.state.properties.Property property, Comparable value) {
        return property.getName(value);
    }

    private EarthForm() {}
}
