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
    private static final BlockState ROOT = Blocks.MANGROVE_ROOTS.defaultBlockState();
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

    /**
     * Un chene de la taille de ceux du jeu (a l'echelle s) : un tronc de 5 blocs et une couronne de feuilles (deux
     * etages de 5 x 5, puis deux de 3 x 3), le long de l'axe donne a partir de "base".
     */
    private static void drawTree(EarthForm.Job job, Display.BlockDisplay[] parts, Vec3 base, Vec3 axis, float s) {
        parts[0] = job.dir(parts[0], LOG, base, axis, s, s, 5F * s);
        parts[1] = job.dir(parts[1], LEAVES, base.add(axis.scale(2F * s)), axis, 5F * s, 5F * s, 2F * s);
        parts[2] = job.dir(parts[2], LEAVES, base.add(axis.scale(4F * s)), axis, 3F * s, 3F * s, s);
        parts[3] = job.dir(parts[3], LEAVES, base.add(axis.scale(5F * s)), axis, 3F * s, 3F * s, s);
    }

    // ------------------------------------------------------------------ racines qui frappent

    /** Les bras tendus, deux racines partent des mains et frappent la cible huit fois. */
    private static void roots(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        Display.BlockDisplay[] arms = new Display.BlockDisplay[2];
        level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.2F, 0.6F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 40 || !target.isAlive()) return true;
            Vec3 look = player.getLookAngle();
            Vec3 right = Vec3.directionFromRotation(0, player.getYRot() + 90);
            Vec3 aim = target.getBoundingBox().getCenter();
            if (aim.distanceToSqr(player.getEyePosition()) > 24 * 24) return true;
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 1, true, false, false));
            for (int s = 0; s < 2; s++) {
                Vec3 hand = player.getEyePosition().add(0, -0.55, 0).add(look.scale(0.5)).add(right.scale(s == 0 ? -0.45 : 0.45));
                // les racines ondulent autour de la cible
                Vec3 end = aim.add(right.scale(Math.sin(t * 0.9 + s * 3) * 0.35)).add(0, Math.cos(t * 0.7 + s) * 0.2, 0);
                Vec3 way = end.subtract(hand);
                arms[s] = j.dir(arms[s], ROOT, hand, way, 0.22F, 0.22F, (float) way.length());
            }
            if (t % 5 == 2) {
                target.invulnerableTime = 0;
                EarthForm.hurt(player, target, 2.5F * power, aim.subtract(player.getEyePosition()).normalize(), 0.15);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), aim.x, aim.y, aim.z, 8, 0.3, 0.3, 0.3, 0.05);
                level.playSound(null, target.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 0.8F, 1.2F);
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ racines qui retiennent

    /** Des racines sortent du sol autour de la cible : elle ne bouge plus pendant cinq secondes. */
    private static void bind(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        int g0 = EarthForm.ground(level, target.getX(), target.getY(), target.getZ(), 3);
        double floor = g0 == EarthForm.NONE ? target.getY() : g0 + 1;
        int n = 8;
        Display.BlockDisplay[] columns = new Display.BlockDisplay[n];
        Vec3 anchor = target.position();
        level.playSound(null, target.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1.4F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 100 || !target.isAlive()) return true;
            double grow = Math.min(1.0, (t + 1) / 8.0);
            for (int i = 0; i < n; i++) {
                double a = i * 2 * Math.PI / n;
                double r = 0.8 + (i % 2) * 0.15;
                float height = (float) ((1.4 + (i % 3) * 0.35) * grow * Math.max(target.getBbHeight() / 1.8, 1.0));
                columns[i] = j.block(columns[i], ROOT, new Vec3(anchor.x + Math.cos(a) * r, floor, anchor.z + Math.sin(a) * r), 0.4F, height, 0.4F, 0F);
            }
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
        });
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
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), player.getX(), player.getY() + 1.5, player.getZ(), 60, 0.8, 1.2, 0.8, 0.1);
        Display.BlockDisplay[] parts = new Display.BlockDisplay[4];
        EarthForm.Job job = EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !s.tree) return true;
            Vec3 p = player.position();
            drawTree(j, parts, p, new Vec3(0, 1, 0), 1.2F);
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
        final Display.BlockDisplay[] parts = new Display.BlockDisplay[4];
        boolean flying, done;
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
            oaks.add(new Oak(i, new Vec3(x, y, z)));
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
                    level.playSound(null, player.blockPosition(), SoundEvents.GRASS_BREAK, SoundSource.PLAYERS, 1F, 0.5F);
                }
            }
            return !busy;
        });
    }

    /** Un chene autour de son centre (6 blocs de long), la couronne devant. */
    private static void drawOak(EarthForm.Job job, Oak o, Vec3 center, Vec3 axis, float grow) {
        drawTree(job, o.parts, center.subtract(axis.scale(3F * grow)), axis, grow);
    }

    /** Un pas de vol : true quand l'arbre a frappe. */
    private static boolean flyOak(EarthForm.Job job, ServerPlayer owner, Oak o, float power) {
        ServerLevel level = job.level;
        o.pos = o.pos.add(o.dir.scale(1.8));
        o.ttl--;
        drawOak(job, o, o.pos, o.dir, 1F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), o.pos.x, o.pos.y, o.pos.z, 3, 1, 1, 1, 0.02);
        Vec3 front = o.pos.add(o.dir.scale(3.2));
        boolean hit = !level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(front, 5, 5, 5), e -> Moves.canHit(owner, e)).isEmpty()
                || EarthForm.solid(level, BlockPos.containing(front.add(o.dir)));
        if (hit || o.ttl <= 0) {
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(front, 9, 9, 9), x -> Moves.canHit(owner, x))) {
                EarthForm.hurt(owner, e, 9F * power, o.dir, 1.0);
            }
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), front.x, front.y, front.z, 50, 1.5, 1.5, 1.5, 0.12);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), front.x, front.y, front.z, 25, 1, 1, 1, 0.1);
            level.playSound(null, BlockPos.containing(front), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1F, 1.2F);
            for (Display.BlockDisplay part : o.parts) job.drop(part);
            return true;
        }
        return false;
    }

    // ------------------------------------------------------------------ arbre du ciel

    /** Un arbre geant se forme dans le ciel au-dessus de la cible, puis s'abat sur elle ; si elle survit, un tronc creux la garde. */
    private static void sky(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = power(player, move);
        int g0 = EarthForm.ground(level, target.getX(), target.getY(), target.getZ(), 3);
        int G = g0 == EarthForm.NONE ? Mth.floor(target.getY()) - 1 : g0;
        double top = G + 38;
        Display.BlockDisplay[] shows = new Display.BlockDisplay[4];
        double[] at = {target.getX(), top, target.getZ(), 0};
        int[] hitAt = {-1};
        level.playSound(null, target.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.8F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player)) return true;
            float k = Math.min(1F, (t + 1) / 24F);
            if (t < 24) {
                at[0] = target.getX();
                at[2] = target.getZ();
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), at[0], G + 1.1, at[2], 6, 2.5, 0.1, 2.5, 0.02);
            } else if (hitAt[0] < 0) {
                at[3] = Math.min(4.5, at[3] + 0.3 + (t == 24 ? 0.7 : 0));
                at[1] -= at[3];
                if (at[1] <= G + 1) {
                    at[1] = G + 1;
                    hitAt[0] = t;
                    impact(level, player, target, at[0], G, at[2], power);
                }
            }
            drawTree(j, shows, new Vec3(at[0], at[1], at[2]), new Vec3(0, 1, 0), 3F * k);
            return hitAt[0] >= 0 && t >= hitAt[0] + 6;
        });
    }

    private static void impact(ServerLevel level, ServerPlayer owner, LivingEntity target, double x, int G, double z, float power) {
        Vec3 center = new Vec3(x, G + 1, z);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(center, 10, 8, 10), c -> Moves.canHit(owner, c))) {
            Vec3 way = e.position().subtract(center).multiply(1, 0, 1);
            way = way.lengthSqr() < 1e-4 ? Vec3.ZERO : way.normalize();
            EarthForm.hurt(owner, e, (e == target ? 30F : 12F) * power, way, 1.2);
        }
        level.playSound(null, BlockPos.containing(center), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 2F, 0.5F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LEAVES), x, G + 2, z, 150, 4, 1.5, 4, 0.2);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, LOG), x, G + 1.5, z, 60, 2, 1, 2, 0.15);
        level.sendParticles(ParticleTypes.EXPLOSION, x, G + 2, z, 3, 1.5, 0.5, 1.5, 0);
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
