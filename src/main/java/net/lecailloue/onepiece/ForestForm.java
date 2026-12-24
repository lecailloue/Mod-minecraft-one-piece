package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * Le fruit de la foret. Passif : immobile en plein jour, on se soigne. Cinq techniques : des racines qui frappent,
 * des racines qui retiennent, la transformation en arbre geant, une foret de chenes lances sur la cible, et un arbre
 * du ciel qui s'abat sur elle puis la garde cinq secondes dans un tronc creux.
 *
 * Comme pour la terre, les morceaux d'arbre sont des entites d'affichage de blocs pilotees par les memes taches
 * (EarthForm), donc rien a dessiner cote client.
 */
public final class ForestForm {
    private static final ResourceLocation TREE_SCALE = OnePieceMod.id("forest_tree_scale");
    private static final BlockState LOG = Blocks.OAK_LOG.defaultBlockState();
    private static final BlockState LEAVES = Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);

    // ------------------------------------------------------------------ passif

    /** Le jour : de l'aube au couchant, sans regarder la meteo. */
    public static boolean day(ServerLevel level) {
        long t = level.getDayTime() % 24000L;
        return t < 12500L;
    }

    /** Chaque tick : immobile en plein jour pendant une seconde, on gagne un point de vie par seconde. */
    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off) {
            s.still = 0;
            return;
        }
        Vec3 here = player.position();
        if (here.distanceToSqr(s.stillAt) < 0.0004) {
            s.still++;
        } else {
            s.still = 0;
            s.stillAt = here;
        }
        if (s.still >= 20 && s.still % 20 == 0 && day(player.serverLevel()) && player.getHealth() < player.getMaxHealth()) {
            player.heal(1F);
            player.serverLevel().sendParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + player.getBbHeight() * 0.6, player.getZ(),
                    4, 0.4, 0.5, 0.4, 0.02);
        }
    }

    public static void cleanup(ServerPlayer player) {
        endTree(player);
        Powers.Session s = Powers.session(player);
        s.still = 0;
    }

    // ------------------------------------------------------------------ lancement

    /** Rappuyer sur l'arbre geant reprend forme humaine. */
    public static boolean release(ServerPlayer player, Move move) {
        if (move != Move.FORESTTREE) return false;
        if (!Powers.session(player).tree) return false;
        endTree(player);
        return true;
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case FORESTTREE -> tree(player, move);
            case FORESTROOTS -> { if (target == null) return false; roots(player, move, target); }
            case FORESTBIND -> { if (target == null) return false; bind(player, move, target); }
            case FORESTOAKS -> { if (target == null) return false; oaks(player, move, target); }
            case FORESTSKY -> { if (target == null) return false; sky(player, move, target); }
            case FORESTVINE -> { if (target == null) return false; vine(player, move, target); }
            case FORESTSEED -> { if (target == null) return false; seed(player, move, target); }
            case FORESTLEAVES -> leaves(player, move);
            case FORESTGROVE -> grove(player, move);
            default -> { return false; }
        }
        return true;
    }

    private static boolean alive(ServerPlayer player) {
        return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.MORI;
    }

    /** En arbre geant, tout frappe un peu plus fort. */
    private static float power(ServerPlayer player, Move move) {
        return Skills.scale(player, move) * (Powers.session(player).tree ? 1.5F : 1F);
    }

    /** Tronc de chene : le grain suit l'axe local z, celui dans lequel les blocs affiches sont allonges. */
    private static final BlockState LOG_Z = Blocks.OAK_LOG.defaultBlockState().setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS, net.minecraft.core.Direction.Axis.Z);

    /** Les blocs d'un chene vanilla : {x, hauteur, z, 1 = tronc}. Tronc de 5, deux etages de 5 x 5, puis 3 x 3 et une croix. */
    private static final int[][] TREE = treeCells();
    static final int TREE_BLOCKS = TREE.length;

    /** Pour ShowRenderer : les memes blocs, dessines cote client (l'arbre porte, celui qui vole, celui qui tombe). */
    public static int[][] cells() { return TREE; }

    private static int[][] treeCells() {
        List<int[]> cells = new ArrayList<>();
        for (int k = 0; k < 5; k++) cells.add(new int[]{0, k, 0, 1});
        for (int k = 2; k <= 5; k++) {
            int r = k <= 3 ? 2 : 1;
            for (int x = -r; x <= r; x++) {
                for (int z = -r; z <= r; z++) {
                    if (x == 0 && z == 0 && k < 5) continue;
                    boolean corner = Math.abs(x) == r && Math.abs(z) == r;
                    // coins : on en garde un sur trois aux grands etages (comme dans le jeu), jamais au sommet
                    if (corner && (k >= 4 || (x * 3 + z * 5 + k) % 3 != 0)) continue;
                    if (k == 5 && corner) continue;
                    cells.add(new int[]{x, k, z, 0});
                }
            }
        }
        return cells.toArray(new int[0][]);
    }

    /**
     * Un vrai chene fait de blocs de taille s (1 = taille du jeu), pose sur "base" le long de l'axe donne.
     * Chaque bloc est un affichage : les textures gardent leurs pixels carres.
     */
    private static void drawTree(EarthForm.Job job, Display.BlockDisplay[] parts, Vec3 base, Vec3 axis, float s) {
        Vec3 d = axis.lengthSqr() < 1e-6 ? new Vec3(0, 1, 0) : axis.normalize();
        float yaw = (float) Math.atan2(d.x, d.z);
        float pitch = (float) Math.asin(Mth.clamp(d.y, -1.0, 1.0));
        org.joml.Quaternionf q = new org.joml.Quaternionf().rotateY(yaw).rotateX(-pitch);
        org.joml.Vector3f ux = q.transform(new org.joml.Vector3f(1, 0, 0));
        org.joml.Vector3f vz = q.transform(new org.joml.Vector3f(0, 1, 0));
        Vec3 u = new Vec3(ux.x, ux.y, ux.z), v = new Vec3(vz.x, vz.y, vz.z);
        for (int i = 0; i < TREE.length; i++) {
            int[] c = TREE[i];
            Vec3 from = base.add(u.scale(c[0] * s)).add(v.scale(c[2] * s)).add(d.scale(c[1] * s));
            parts[i] = job.dir(parts[i], c[3] == 1 ? LOG_Z : LEAVES, from, d, s, s, s);
        }
    }

    // ------------------------------------------------------------------ racines qui frappent

    /** Les bras tendus, deux racines partent des mains et frappent la cible huit fois. */
    private static void roots(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        ShowEntity arms = ShowEntity.wear(player, ShowEntity.Kind.ROOTS, 1, target.getId(), 60);
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.2F, 0.6F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 40 || !target.isAlive()) return true;
            Vec3 aim = target.getBoundingBox().getCenter();
            if (aim.distanceToSqr(player.getEyePosition()) > 24 * 24) return true;
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 1, true, false, false));
            if (t % 5 == 2) {
                target.invulnerableTime = 0;
                EarthForm.hurt(player, target, 2.5F * power, aim.subtract(player.getEyePosition()).normalize(), 0.15);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), aim.x, aim.y, aim.z, 5, 0.3, 0.3, 0.3, 0.05);
                level.playSound(null, target.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 0.8F, 1.2F);
            }
            return false;
        }).onEnd = () -> arms.leave(7);
    }

    // ------------------------------------------------------------------ racines qui retiennent

    /** Des racines sortent du sol autour de la cible : elle ne bouge plus pendant cinq secondes. */
    private static void bind(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        int g0 = EarthForm.ground(level, target.getX(), target.getY(), target.getZ(), 3);
        double floor = g0 == EarthForm.NONE ? target.getY() : g0 + 1;
        // la cage reste la ou la cible a ete prise
        Vec3 anchor = target.position();
        ShowEntity cage = ShowEntity.show(player, ShowEntity.Kind.CAGE, new Vec3(anchor.x, floor + 0.02, anchor.z), EarthForm.flat(player), 1, target.getId(), 120);
        level.playSound(null, target.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.4F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 100 || !target.isAlive()) return true;
            if (t % 4 == 0) {
                target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 6, true, false, false));
                target.addEffect(new MobEffectInstance(MobEffects.JUMP, 10, 200, true, false, false));
            }
            Vec3 v = target.getDeltaMovement();
            if (Math.abs(v.x) > 0.01 || Math.abs(v.z) > 0.01) {
                target.setDeltaMovement(0, Math.min(v.y, 0), 0);
                target.hurtMarked = true;
            }
            if (t % 20 == 10) EarthForm.hurt(player, target, 1.5F * power, Vec3.ZERO, 0);
            return false;
        }).onEnd = () -> cage.leave(9);
    }

    // ------------------------------------------------------------------ arbre geant

    private static void tree(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        Powers.Session s = Powers.session(player);
        s.tree = true;
        AttributeInstance scale = player.getAttribute(Attributes.SCALE);
        if (scale != null && scale.getModifier(TREE_SCALE) == null) {
            scale.addTransientModifier(new AttributeModifier(TREE_SCALE, 1.5, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        int strength = 3 + Skills.level(player, move, Skills.FORCE) / 2;
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.5F, 0.4F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), player.getX(), player.getY() + 1.5, player.getZ(), 25, 0.8, 1.2, 0.8, 0.1);
        // l'esprit de l'arbre : son masque, ses bras, ses pieds de racines
        ShowEntity.wear(player, ShowEntity.Kind.SPIRIT, 1, 0, 72000);
        burst(player, player.position().add(0, 3, 0), 2.6);
        EarthForm.Job job = EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !s.tree) return true;
            if (t % 20 == 19) ShowEntity.keep(player, ShowEntity.Kind.SPIRIT, 1, 72000);
            if (t % 10 == 0) {
                player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 30, 0, true, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 30, strength, true, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 30, 1, true, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 3, true, false, false));
            }
            return false;
        });
        job.onEnd = () -> endTree(player);
    }

    /** Reprendre forme humaine : plus de grande taille, plus d'effets d'arbre. */
    public static void endTree(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        boolean was = s.tree;
        s.tree = false;
        AttributeInstance scale = player.getAttribute(Attributes.SCALE);
        if (scale != null && scale.getModifier(TREE_SCALE) != null) scale.removeModifier(TREE_SCALE);
        if (was) {
            ShowEntity.drop(player, ShowEntity.Kind.SPIRIT, 8);
            burst(player, player.position().add(0, 2, 0), 2.2);
            player.removeEffect(MobEffects.INVISIBILITY);
            player.removeEffect(MobEffects.DAMAGE_BOOST);
            player.removeEffect(MobEffects.DAMAGE_RESISTANCE);
            player.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
        }
    }

    // ------------------------------------------------------------------ foret de chenes

    private static final class Oak {
        final int index;
        final Vec3 base;
        final Display.BlockDisplay[] parts = new Display.BlockDisplay[TREE_BLOCKS];
        boolean flying, done;
        /** Le sceau d'ou il pousse, puis le vent qui le suit. */
        ShowEntity show;
        Vec3 pos = Vec3.ZERO, dir = new Vec3(0, 1, 0);
        int ttl;

        Oak(int index, Vec3 base) {
            this.index = index;
            this.base = base;
        }
    }

    /** Cinq chenes poussent autour de soi, s'envolent et partent l'un apres l'autre sur la cible. */
    private static void oaks(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        int count = 5 + Math.round(Skills.step(Skills.Boost.TREES) * Skills.level(player, move, Skills.FORCE));
        double ring = 4 + 0.7 * count;
        List<Oak> oaks = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            double a = i * 2 * Math.PI / count + 0.4;
            double x = player.getX() + Math.cos(a) * ring, z = player.getZ() + Math.sin(a) * ring;
            int g = EarthForm.ground(level, x, player.getY(), z, 3);
            double y = g == EarthForm.NONE ? player.getY() : g + 1;
            Oak oak = new Oak(i, new Vec3(x, y, z));
            oak.show = ShowEntity.show(player, ShowEntity.Kind.SPROUT, oak.base.add(0, 0.02, 0), EarthForm.flat(player), 1.2, -1, 60);
            oaks.add(oak);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.5F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            boolean busy = false;
            for (Oak o : oaks) {
                if (o.done) continue;
                busy = true;
                if (o.flying) {
                    if (flyOak(j, player, o, power)) o.done = true;
                    continue;
                }
                double grow = Math.min(1.0, (t + 1) / 14.0);
                double lift = t < 14 ? 0 : Math.min(1.0, (t - 14) / 12.0);
                Vec3 aim = target.isAlive() ? target.getBoundingBox().getCenter() : player.getEyePosition().add(player.getLookAngle().scale(20));
                Vec3 standing = o.base.add(0, 3 * grow, 0);
                Vec3 hover = o.base.add(0, 6.5, 0);
                Vec3 center = standing.lerp(hover, lift);
                Vec3 toward = aim.subtract(center).normalize();
                Vec3 axis = new Vec3(0, 1, 0).lerp(toward, lift).normalize();
                drawOak(j, o, center, axis, (float) grow);
                if (t < 14 && t % 4 == o.index % 4) {
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), o.base.x, o.base.y + 0.2, o.base.z, 5, 0.4, 0.1, 0.4, 0.05);
                }
                if (t >= 28 + 5 * o.index) {
                    o.flying = true;
                    o.pos = center;
                    o.dir = toward;
                    o.ttl = 45;
                    o.show.leave(5);
                    // en vol, le chene et son vent sont dessines ensemble, sans retard
                    for (Display.BlockDisplay part : o.parts) j.drop(part);
                    o.show = ShowEntity.show(player, ShowEntity.Kind.GUST, center, toward, 1, 0, 60);
                    level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1F, 0.5F);
                }
            }
            return !busy;
        }).onEnd = () -> {
            for (Oak o : oaks) o.show.leave(5);
        };
    }

    /** Les feuilles et les echardes volent. */
    private static void burst(ServerPlayer owner, Vec3 at, double size) { ShowEntity.show(owner, ShowEntity.Kind.BURST, at, EarthForm.flat(owner), size, 0, 16); }

    /** Un chene autour de son centre (6 blocs de long), la couronne devant. */
    private static void drawOak(EarthForm.Job job, Oak o, Vec3 center, Vec3 axis, float grow) {
        float k = Math.max(0.05F, grow);
        drawTree(job, o.parts, center.subtract(axis.scale(3F * k)), axis, k);
    }

    /** Un pas de vol : true quand l'arbre a frappe. */
    private static boolean flyOak(EarthForm.Job job, ServerPlayer owner, Oak o, float power) {
        ServerLevel level = job.level;
        o.pos = o.pos.add(o.dir.scale(1.8));
        o.ttl--;
        o.show.at(o.pos, o.dir);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), o.pos.x, o.pos.y, o.pos.z, 2, 1, 1, 1, 0.02);
        Vec3 front = o.pos.add(o.dir.scale(3.2));
        boolean hit = !level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(front, 5, 5, 5), e -> Moves.canHit(owner, e)).isEmpty()
                || EarthForm.solid(level, BlockPos.containing(front.add(o.dir)));
        if (hit || o.ttl <= 0) {
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(front, 9, 9, 9), x -> Moves.canHit(owner, x))) {
                EarthForm.hurt(owner, e, 9F * power, o.dir, 1.0);
            }
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), front.x, front.y, front.z, 22, 1.5, 1.5, 1.5, 0.12);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), front.x, front.y, front.z, 12, 1, 1, 1, 0.1);
            burst(owner, front, 2.2);
            o.show.discard();
            level.playSound(null, BlockPos.containing(front), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1F, 1.2F);
            return true;
        }
        return false;
    }


    // ------------------------------------------------------------------ liane

    /** Une liane part de la main, s'accroche a la cible et tire le joueur vers elle, puis frappe. */
    private static void vine(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        ShowEntity rope = ShowEntity.wear(player, ShowEntity.Kind.VINE, 1, target.getId(), 40);
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.3F, 0.8F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !target.isAlive()) return true;
            Vec3 aim = target.getBoundingBox().getCenter();
            double dist = player.position().distanceTo(target.position());
            if (t < 14 && dist > 2.4) {
                Vec3 pull = aim.subtract(player.getEyePosition()).normalize().scale(1.5);
                player.setDeltaMovement(pull.x, Math.max(pull.y, 0.12), pull.z);
                player.hurtMarked = true;
                player.fallDistance = 0;
                return false;
            }
            if (dist < 5) {
                EarthForm.hurt(player, target, 7F * power, aim.subtract(player.getEyePosition()).normalize(), 0.8);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), aim.x, aim.y, aim.z, 10, 0.5, 0.5, 0.5, 0.1);
                burst(player, aim, 0.9);
                level.playSound(null, target.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.2F, 0.7F);
            }
            player.fallDistance = 0;
            return true;
        }).onEnd = () -> rope.leave(5);
    }

    // ------------------------------------------------------------------ tempete de feuilles

    /** Un tourbillon de feuilles coupantes autour de soi, quatre secondes. */
    private static void leaves(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float zone = Skills.scale(player, move);
        float dmg = 2.5F * (Powers.session(player).tree ? 1.5F : 1F);
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.5F, 1.4F);
        ShowEntity storm = ShowEntity.wear(player, ShowEntity.Kind.LEAVES, 3.5 * zone, 0, 100);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 80) return true;
            double radius = 3.5 * zone;
            double a = t * 0.55;
            for (int i = 0; i < 3; i++) {
                double ang = a + i * Math.PI * 2 / 3;
                double r = radius * (0.5 + 0.5 * ((i * 5 + t) % 12) / 12.0);
                double y = player.getY() + 0.3 + ((i * 7 + t * 2) % 20) / 10.0;
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), player.getX() + Math.cos(ang) * r, y, player.getZ() + Math.sin(ang) * r, 1, 0, 0, 0, 0);
            }
            if (t % 5 == 2) {
                level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 0.6F, 1.6F);
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(radius, 1.5, radius), x -> Moves.canHit(player, x))) {
                    Vec3 way = e.position().subtract(player.position()).multiply(1, 0, 1);
                    way = way.lengthSqr() < 1e-4 ? Vec3.ZERO : way.normalize();
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, dmg, way, 0.35);
                }
            }
            return false;
        }).onEnd = () -> storm.leave(8);
    }

    // ------------------------------------------------------------------ graine

    private static final BlockState SAPLING = Blocks.OAK_SAPLING.defaultBlockState();

    /** Une graine se plante dans la cible : trois secondes plus tard, un chene perce de l'interieur et la projette en l'air. */
    private static void seed(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        Display.BlockDisplay[] oak = new Display.BlockDisplay[TREE_BLOCKS];
        Vec3[] seedAt = {player.getEyePosition().add(player.getLookAngle().scale(0.8))};
        int[] planted = {-1};
        ShowEntity acorn = ShowEntity.show(player, ShowEntity.Kind.SEED, seedAt[0], player.getLookAngle(), 1, 0, 40);
        ShowEntity[] sprout = new ShowEntity[1];
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.2F, 1.3F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !target.isAlive()) return true;
            Vec3 aim = target.getBoundingBox().getCenter();
            if (planted[0] < 0) {
                Vec3 way = aim.subtract(seedAt[0]);
                if (way.length() < 1.6 || t > 30) {
                    planted[0] = t;
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), aim.x, aim.y, aim.z, 8, 0.3, 0.4, 0.3, 0.05);
                    acorn.discard();
                    sprout[0] = ShowEntity.on(player, ShowEntity.Kind.SPROUT, target, 1, 70);
                    return false;
                }
                seedAt[0] = seedAt[0].add(way.normalize().scale(2.0));
                acorn.at(seedAt[0], way);
                return false;
            }
            int age = t - planted[0];
            float grow = Math.min(1F, (age + 1) / 60F);
            drawTree(j, oak, target.position().add(0, -0.1, 0), new Vec3(0, 1, 0), 0.15F + 0.85F * grow);
            if (age % 4 == 0) target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 8, 2, true, false, false));
            if (age % 20 == 10) EarthForm.hurt(player, target, 1F * power, Vec3.ZERO, 0);
            if (age == 59) {
                EarthForm.hurt(player, target, 14F * power, new Vec3(0, 1, 0), 0.2);
                target.setDeltaMovement(target.getDeltaMovement().x, 1.2, target.getDeltaMovement().z);
                target.hurtMarked = true;
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), target.getX(), target.getY() + 1, target.getZ(), 30, 1.5, 1.5, 1.5, 0.15);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), target.getX(), target.getY() + 0.5, target.getZ(), 12, 0.6, 0.6, 0.6, 0.12);
                burst(player, target.position().add(0, 2, 0), 2.4);
                level.playSound(null, target.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.2F, 1.3F);
                return true;
            }
            return false;
        }).onEnd = () -> {
            acorn.discard();
            if (sprout[0] != null) sprout[0].leave(6);
        };
    }

    // ------------------------------------------------------------------ bosquet

    /** Un cercle de jeunes pousses autour de soi : ceux du camp qui y restent se soignent, les ennemis sont ralentis. */
    private static void grove(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float zone = Skills.scale(player, move);
        double radius = 6 * zone;
        Vec3 centre = player.position();
        int n = 10;
        Display.BlockDisplay[] shoots = new Display.BlockDisplay[n];
        int g0 = EarthForm.ground(level, centre.x, centre.y, centre.z, 3);
        double floor = g0 == EarthForm.NONE ? centre.y : g0 + 1;
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.5F, 0.6F);
        ShowEntity circle = ShowEntity.show(player, ShowEntity.Kind.GROVE, new Vec3(centre.x, floor + 0.02, centre.z), EarthForm.flat(player), radius, 0, 190);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 160) return true;
            float size = (float) (0.3 + 1.0 * Math.min(1.0, (t + 1) / 20.0));
            for (int i = 0; i < n; i++) {
                double a = i * 2 * Math.PI / n;
                shoots[i] = j.block(shoots[i], SAPLING, new Vec3(centre.x + Math.cos(a) * radius, floor, centre.z + Math.sin(a) * radius), size, size, size, 0F);
            }
            if (t % 4 == 0) {
                double a = level.random.nextDouble() * 2 * Math.PI, r = radius * Math.sqrt(level.random.nextDouble());
                level.sendParticles(ParticleTypes.HAPPY_VILLAGER, centre.x + Math.cos(a) * r, floor + 0.3, centre.z + Math.sin(a) * r, 2, 0.2, 0.3, 0.2, 0.02);
            }
            if (t % 10 == 5) {
                List<net.minecraft.world.entity.player.Player> friends = new ArrayList<>(level.getEntitiesOfClass(net.minecraft.world.entity.player.Player.class,
                        new AABB(centre.x - radius, centre.y - 3, centre.z - radius, centre.x + radius, centre.y + 4, centre.z + radius),
                        p -> p != player && p.isAlive() && !Moves.canHit(player, p) && p.distanceToSqr(centre.x, p.getY(), centre.z) <= radius * radius));
                if (player.distanceToSqr(centre.x, player.getY(), centre.z) <= radius * radius) friends.add(player);
                for (net.minecraft.world.entity.player.Player friend : friends) {
                    if (friend.getHealth() < friend.getMaxHealth()) {
                        friend.heal(1F);
                        level.sendParticles(ParticleTypes.HEART, friend.getX(), friend.getY() + friend.getBbHeight() + 0.2, friend.getZ(), 1, 0.2, 0.1, 0.2, 0);
                    }
                }
            }
            if (t % 10 == 0) {
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class,
                        new AABB(centre.x - radius, centre.y - 2, centre.z - radius, centre.x + radius, centre.y + 3, centre.z + radius),
                        x -> Moves.canHit(player, x) && x.distanceToSqr(centre.x, x.getY(), centre.z) <= radius * radius)) {
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 1, true, false, false));
                }
            }
            return false;
        }).onEnd = () -> circle.leave(12);
    }

    // ------------------------------------------------------------------ arbre du ciel

    /** Un arbre geant se forme dans le ciel au-dessus de la cible, puis s'abat sur elle ; si elle survit, un tronc creux la garde. */
    private static void sky(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        int g0 = EarthForm.ground(level, target.getX(), target.getY(), target.getZ(), 3);
        int G = g0 == EarthForm.NONE ? Mth.floor(target.getY()) - 1 : g0;
        double top = G + 38;
        Display.BlockDisplay[] shows = new Display.BlockDisplay[TREE_BLOCKS];
        double[] at = {target.getX(), top, target.getZ(), 0};
        int[] hitAt = {-1};
        // un sceau s'ouvre dans le ciel, un autre marque le sol ; puis le vent de la chute
        ShowEntity seal = ShowEntity.show(player, ShowEntity.Kind.SKY, new Vec3(target.getX(), G + 1.03, target.getZ()), EarthForm.flat(player), 37, 0, 90);
        ShowEntity[] wind = new ShowEntity[1];
        level.playSound(null, target.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.8F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            float k = Math.min(1F, (t + 1) / 24F);
            if (t < 24) {
                at[0] = target.getX();
                at[2] = target.getZ();
                seal.at(new Vec3(at[0], G + 1.03, at[2]));
            } else if (hitAt[0] < 0) {
                if (wind[0] == null) {
                    for (Display.BlockDisplay part : shows) j.drop(part);
                    wind[0] = ShowEntity.show(player, ShowEntity.Kind.FALL, new Vec3(at[0], at[1], at[2]), EarthForm.flat(player), 3, 0, 60);
                }
                at[3] = Math.min(4.5, at[3] + 0.3 + (t == 24 ? 0.7 : 0));
                at[1] -= at[3];
                if (at[1] <= G + 1) {
                    at[1] = G + 1;
                    hitAt[0] = t;
                    wind[0].setAux(1);
                    seal.leave(8);
                    impact(level, player, target, at[0], G, at[2], power);
                }
            }
            if (wind[0] != null) wind[0].at(new Vec3(at[0], at[1], at[2]));
            else drawTree(j, shows, new Vec3(at[0], at[1], at[2]), new Vec3(0, 1, 0), 3F * k);
            return hitAt[0] >= 0 && t >= hitAt[0] + 6;
        }).onEnd = () -> {
            seal.leave(6);
            if (wind[0] != null) wind[0].leave(5);
        };
    }

    private static void impact(ServerLevel level, ServerPlayer owner, LivingEntity target, double x, int G, double z, float power) {
        Vec3 center = new Vec3(x, G + 1, z);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(center, 10, 8, 10), c -> Moves.canHit(owner, c))) {
            Vec3 way = e.position().subtract(center).multiply(1, 0, 1);
            way = way.lengthSqr() < 1e-4 ? Vec3.ZERO : way.normalize();
            EarthForm.hurt(owner, e, (e == target ? 30F : 12F) * power, way, 1.2);
        }
        level.playSound(null, BlockPos.containing(center), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 2F, 0.5F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), x, G + 2, z, 60, 4, 1.5, 4, 0.2);
        burst(owner, new Vec3(x, G + 3, z), 4.6);
        ShowEntity.show(owner, ShowEntity.Kind.SHOCK, new Vec3(x, G + 1.03, z), EarthForm.flat(owner), 8, net.minecraft.world.level.block.Block.getId(LOG), 15);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), x, G + 1.5, z, 25, 2, 1, 2, 0.15);
        if (target.isAlive()) cage(level, target);
    }

    /** Un tronc creux de 5 x 5 : la cible reste au milieu, sans etouffer, cinq secondes. */
    private static void cage(ServerLevel level, LivingEntity target) {
        int cx = Mth.floor(target.getX()), cz = Mth.floor(target.getZ());
        int y = Mth.floor(target.getY());
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                boolean wall = Math.abs(dx) == 2 || Math.abs(dz) == 2;
                for (int dy = 0; dy < 3; dy++) {
                    BlockPos pos = new BlockPos(cx + dx, y + dy, cz + dz);
                    // jamais sur quelqu'un d'autre : le tronc ne doit enfermer que la cible
                    if (wall && level.getEntitiesOfClass(LivingEntity.class, new AABB(pos), e -> e != target).isEmpty()) EarthForm.place(level, pos, LOG, 100);
                }
                EarthForm.place(level, new BlockPos(cx + dx, y + 3, cz + dz), wall ? LOG : LEAVES, 100);
            }
        }
        target.teleportTo(cx + 0.5, y, cz + 0.5);
        target.setDeltaMovement(Vec3.ZERO);
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 6, true, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, 100, 200, true, false, false));
    }

    private ForestForm() {}
}
