package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Les seismes de Barbe Blanche (Gura Gura no Mi). Ils detruisent le terrain, mais jamais les coffres, les blocs
 * incassables ou les zones protegees, ni le sol sous les pieds de leur lanceur.
 */
public class GuraEntity extends PowerEntity {
    public enum Kind { PUNCH, SHOCK, FISSURE, QUAKE, TILT, BUBBLE }

    /** Coup de seisme : depart de l'onde, vitesse et portee. */
    public static final int SHOCK_START = 4;
    public static final float SHOCK_SPEED = 1.6F, SHOCK_RANGE = 20;
    /** Crevasses : trois branches qui partent devant le lanceur. */
    public static final float FISSURE_START = 2.5F, FISSURE_LENGTH = 26, FISSURE_SPEED = 2;
    /** Grand tremblement : des vagues de terrain toutes les 14 ticks. */
    public static final int QUAKE_WAVES = 5, QUAKE_EVERY = 14, QUAKE_END = 80;
    public static final float QUAKE_SPEED = 1.1F, QUAKE_RADIUS = 20;
    /** Shima Yurashi : un tsunami de terre traverse la zone dans un sens, puis dans l'autre, lentement ; la derniere vague retombe en cercle. */
    public static final int TILT_FIRST = 10, TILT_SECOND = 70, TILT_SLAM = 130, TILT_END = 166;
    public static final float TILT_RADIUS = 24, TILT_HEIGHT = 9, SLAM_SPEED = 0.9F;

    /** Position de la crete du tsunami le long de l'axe de bascule (en blocs depuis le centre), ou NaN s'il n'y a pas de vague. */
    public static float tsunamiPosition(float age, float radius) {
        if (age >= TILT_FIRST && age < TILT_SECOND) return Mth.lerp((age - TILT_FIRST) / (TILT_SECOND - TILT_FIRST), -radius, radius);
        if (age >= TILT_SECOND && age < TILT_SLAM) return Mth.lerp((age - TILT_SECOND) / (TILT_SLAM - TILT_SECOND), radius, -radius);
        return Float.NaN;
    }

    /** Hauteur de la vague a la distance signee off de la crete (sens : +1 ou -1) : front raide, longue pente derriere. */
    public static float tsunamiHeight(float off, float way) {
        float width = off * way > 0 ? 4F : 13F;
        if (Math.abs(off) >= width) return 0;
        return TILT_HEIGHT * (float) Math.pow(1 - Math.abs(off) / width, 1.4);
    }
    /** Bulle sismique. */
    public static final float BUBBLE_SPEED = 1.3F, BUBBLE_RANGE = 26, BURST_RADIUS = 6.5F;
    public static final int BURST_TIME = 16;

    /** Nombre de blocs projetes en l'air pendant ce tick (au-dela ils sont pulverises). */
    private int thrown;
    private final java.util.Set<java.util.UUID> slammed = new java.util.HashSet<>();
    private float travelled;
    private int burst = -1;
    /** Vu du client : tick auquel la bulle a eclate. */
    private int clientBurst = -1;

    public GuraEntity(EntityType<? extends GuraEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    /** Agrandissement de la zone d'effet ("value" porte le niveau de force). */
    public float zone() { return 1 + Skills.step(Skills.Boost.ZONE) * value(); }

    public static void use(Player owner, Kind kind) {
        GuraEntity quake = new GuraEntity(OnePieceMod.GURA.get(), owner.level());
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 look = owner.getLookAngle();
        Vec3 pos = switch (kind) {
            case SHOCK -> owner.getEyePosition().add(look.scale(2.4)).add(0, -0.2, 0);
            case BUBBLE -> owner.getEyePosition().add(look.scale(1.8)).add(0, -0.3, 0);
            default -> owner.position();
        };
        quake.init(owner, kind.ordinal(), pos, kind == Kind.SHOCK || kind == Kind.BUBBLE ? look : flat);
        Move upgraded = switch (kind) {
            case SHOCK -> Move.KAISHIN;
            case FISSURE -> Move.FISSURE;
            case QUAKE -> Move.QUAKE;
            case TILT -> Move.TILT;
            case BUBBLE -> Move.BUBBLE;
            default -> null;
        };
        if (upgraded != null) quake.setValue(Skills.level(owner, upgraded, Skills.FORCE));
        owner.level().addFreshEntity(quake);
        switch (kind) {
            case SHOCK -> {
                quake.sound(SoundEvents.GLASS_BREAK, 2F, 0.5F);
                quake.sound(SoundEvents.WARDEN_SONIC_BOOM, 1.5F, 0.8F);
            }
            case FISSURE -> {
                quake.sound(SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.5F);
                quake.sound(SoundEvents.GLASS_BREAK, 1.5F, 0.6F);
            }
            case QUAKE, TILT -> {
                quake.sound(SoundEvents.LIGHTNING_BOLT_THUNDER, 2F, 0.5F);
                quake.sound(SoundEvents.GLASS_BREAK, 2F, 0.4F);
            }
            case BUBBLE -> quake.sound(SoundEvents.BEACON_ACTIVATE, 1.5F, 1.6F);
            case PUNCH -> {}
        }
    }

    /** Le petit eclat qui accompagne chaque coup de poing. */
    public static void punch(Player owner, LivingEntity target) {
        GuraEntity crack = new GuraEntity(OnePieceMod.GURA.get(), owner.level());
        Vec3 centre = target.getBoundingBox().getCenter();
        Vec3 way = centre.subtract(owner.getEyePosition()).normalize();
        crack.init(owner, Kind.PUNCH.ordinal(), centre.subtract(way.scale(target.getBbWidth() / 2 + 0.1)), way);
        owner.level().addFreshEntity(crack);
        crack.sound(SoundEvents.GLASS_BREAK, 0.8F, 0.8F);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && kind() == Kind.BUBBLE && aux() == 1 && clientBurst < 0) clientBurst = tickCount;
    }

    /** Age de l'eclatement de la bulle, vu du client ; negatif tant qu'elle vole. */
    public float burstAge(float partialTick) { return clientBurst < 0 ? -1 : tickCount - clientBurst + partialTick; }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 96 * 96; }

    @Override
    protected void act() {
        age++;
        thrown = 0;
        if (Powers.fruit(owner) != Fruit.GURA) {
            discard();
            return;
        }
        switch (kind()) {
            case PUNCH -> {
                if (age >= 10) discard();
            }
            case SHOCK -> shock();
            case FISSURE -> fissure();
            case QUAKE -> quake();
            case TILT -> tilt();
            case BUBBLE -> bubble();
        }
    }

    // ------------------------------------------------------------ coup de seisme

    /** Rayon de l'onde a une distance donnee du poing. */
    public static float shockRadius(float distance) { return 1.2F + Math.min(distance, SHOCK_RANGE) * 0.17F; }

    private void shock() {
        float distance = (age - SHOCK_START) * SHOCK_SPEED;
        if (distance > 0 && distance <= SHOCK_RANGE) {
            Vec3 centre = origin.add(direction.scale(distance));
            float radius = shockRadius(distance) * zone();
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate(radius + 1.5))) {
                if (Moves.canHit(owner, target) && hit.add(target.getId())) {
                    strike(target, 24, 3);
                    fling(target, direction.scale(1.4).add(0, 0.6, 0));
                }
            }
            carve(centre, radius, 3);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.CLOUD, centre.x, centre.y, centre.z, 8, radius / 2, radius / 2, radius / 2, 0.05);
            }
        }
        if (age > SHOCK_START + SHOCK_RANGE / SHOCK_SPEED + 6) discard();
    }

    /** Pulverise une tranche de terrain autour d'un point de l'onde. */
    private void carve(Vec3 centre, float radius, int maxThrown) {
        if (!(level() instanceof ServerLevel server)) return;
        int reach = Mth.ceil(radius);
        BlockPos middle = BlockPos.containing(centre);
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-reach, -reach, -reach), middle.offset(reach, reach, reach))) {
            Vec3 to = Vec3.atCenterOf(pos).subtract(centre);
            double along = to.dot(direction);
            if (Math.abs(along) > 1 || to.subtract(direction.scale(along)).length() > radius - random.nextDouble() * 0.6) continue;
            if (random.nextInt(7) == 0 && thrown < maxThrown) {
                toss(server, pos.immutable(), direction.scale(0.7).add(0, 0.45, 0));
            } else {
                destroy(server, pos.immutable());
            }
        }
    }

    // ------------------------------------------------------------ crevasses

    /**
     * Le trace d'une branche (0, 1 ou 2) a la distance s du depart. Le client fait le meme calcul pour dessiner
     * les eclairs de la fissure.
     */
    public static Vec3 branch(int seed, int branch, Vec3 origin, float yRot, float s) {
        int step = Mth.floor(s / 2);
        float t = s / 2 - step;
        float zigzag = Mth.lerp(t, noise(seed + branch * 31, step), noise(seed + branch * 31, step + 1)) * Math.min(1, s / 5);
        Vec3 way = Vec3.directionFromRotation(0, yRot + (branch - 1) * 26);
        Vec3 side = new Vec3(-way.z, 0, way.x);
        return origin.add(way.scale(s)).add(side.scale(zigzag * 1.4));
    }

    private static float noise(int seed, int i) { return Mth.frac(Mth.sin(seed * 12.9898F + i * 78.233F) * 43758.547F) * 2 - 1; }

    private void fissure() {
        if (!(level() instanceof ServerLevel server)) return;
        float from = FISSURE_START + (age - 1) * FISSURE_SPEED;
        if (from < FISSURE_LENGTH) {
            for (int b = 0; b < 3; b++) {
                for (float s = from; s < from + FISSURE_SPEED; s += 0.5F) {
                    Vec3 point = branch(getId(), b, origin, getYRot(), s);
                    for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class,
                            new AABB(point, point).inflate(1.8 * zone(), 3, 1.8 * zone()))) {
                        if (Moves.canHit(owner, target) && hit.add(target.getId())) {
                            strike(target, 22, 0.5);
                            fling(target, new Vec3(0, 0.7, 0));
                        }
                    }
                    split(server, point, s);
                }
                Vec3 tip = branch(getId(), b, origin, getYRot(), from);
                server.sendParticles(ParticleTypes.EXPLOSION, tip.x, tip.y + 0.3, tip.z, 1, 0, 0, 0, 0);
            }
            if (age % 3 == 1) sound(SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 0.6F);
        }
        if (age > 45) discard();
    }

    /** Ouvre le sol en un point : large et profond au milieu de la course, plus fin au bout. */
    private void split(ServerLevel server, Vec3 point, float s) {
        double width = (s > FISSURE_LENGTH - 7 ? 0.7 : 1.25) * zone();
        int span = Mth.ceil(width);
        int depth = s < 5 ? 3 : s > FISSURE_LENGTH - 5 ? 3 : 6;
        BlockPos middle = BlockPos.containing(point);
        for (int dx = -span; dx <= span; dx++) {
            for (int dz = -span; dz <= span; dz++) {
                BlockPos column = middle.offset(dx, 0, dz);
                double dist = Math.hypot(column.getX() + 0.5 - point.x, column.getZ() + 0.5 - point.z);
                if (dist > width || underOwner(column)) continue;
                int deep = dist < 0.6 ? depth : depth / 2;
                for (int dy = 2; dy >= -deep; dy--) {
                    BlockPos pos = column.above(dy);
                    if (dy >= -1 && thrown < 6 && random.nextInt(9) == 0) {
                        Vec3 away = new Vec3(pos.getX() + 0.5 - point.x, 0, pos.getZ() + 0.5 - point.z);
                        toss(server, pos, away.scale(0.25).add(0, 0.4 + random.nextDouble() * 0.3, 0));
                    } else {
                        destroy(server, pos);
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------ grand tremblement

    /** Rayon de la vague numero "wave" a l'age donne ; negatif si elle n'est pas partie. */
    public static float waveRadius(int wave, float age) { return (age - 1 - wave * QUAKE_EVERY) * QUAKE_SPEED; }

    private void quake() {
        if (!(level() instanceof ServerLevel server)) return;
        for (int wave = 0; wave < QUAKE_WAVES; wave++) {
            float radius = waveRadius(wave, age);
            if (radius < 0 || radius > (QUAKE_RADIUS * zone())) continue;
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class,
                    new AABB(origin, origin).inflate(radius, 6, radius))) {
                double distance = target.position().subtract(origin).horizontalDistance();
                if (distance <= radius && distance > radius - QUAKE_SPEED && Moves.canHit(owner, target)) {
                    strike(target, 8, 0);
                    Vec3 away = target.position().subtract(origin).multiply(1, 0, 1).normalize();
                    fling(target, away.scale(0.35).add(0, 0.75, 0));
                }
            }
            // des blocs sautent au passage de la vague et le sol se creve
            int count = Mth.ceil(radius / 4);
            for (int i = 0; i < count; i++) {
                double angle = random.nextDouble() * Mth.TWO_PI;
                BlockPos ground = ground(server, origin.x + Math.cos(angle) * radius, origin.z + Math.sin(angle) * radius);
                if (ground == null || underOwner(ground)) continue;
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, server.getBlockState(ground)),
                        ground.getX() + 0.5, ground.getY() + 1.1, ground.getZ() + 0.5, 8, 0.4, 0.2, 0.4, 0.1);
                if (thrown < 4) toss(server, ground, new Vec3(0, 0.45 + random.nextDouble() * 0.35, 0));
                if (random.nextInt(3) == 0) destroy(server, ground.below());
            }
        }
        if (age % QUAKE_EVERY == 1 && age < QUAKE_WAVES * QUAKE_EVERY) sound(SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.4F);
        if (age >= QUAKE_END) discard();
    }

    // ------------------------------------------------------------ l'ile bascule

    private void tilt() {
        if (!(level() instanceof ServerLevel server)) return;
        Vec3 side = new Vec3(-direction.z, 0, direction.x);
        float radius = TILT_RADIUS * zone();
        float crest = tsunamiPosition(age, radius);
        if (age == TILT_FIRST || age == TILT_SECOND) {
            sound(SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.4F);
            sound(SoundEvents.GLASS_BREAK, 2F, 0.4F);
        }
        // la crete pousse tout ce qu'elle croise, de plus en plus fort au centre de la vague
        if (!Float.isNaN(crest) && age % 4 == 0) {
            float way = age < TILT_SECOND ? 1 : -1;
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(origin, origin).inflate(radius, 14, radius),
                    e -> Moves.canHit(owner, e) && e.position().subtract(origin).horizontalDistance() <= radius)) {
                Vec3 rel = target.position().subtract(origin);
                float off = (float) (rel.x * side.x + rel.z * side.z) - crest;
                float h = tsunamiHeight(off, way);
                if (h < 1.5F) continue;
                strike(target, 3 + h * 0.6F, 0);
                fling(target, side.scale(0.9 * way).add(0, 0.5 + h * 0.07, 0));
            }
        }
        // le dernier choc : une vague circulaire qui retombe vers l'exterieur, lentement
        if (age >= TILT_SLAM && age < TILT_END) {
            float ring = (age - TILT_SLAM) * SLAM_SPEED;
            if (age == TILT_SLAM) {
                sound(SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.3F);
                sound(SoundEvents.GLASS_BREAK, 2F, 0.4F);
            }
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(origin, origin).inflate(radius, 14, radius),
                    e -> Moves.canHit(owner, e) && e.position().subtract(origin).horizontalDistance() <= radius)) {
                if (slammed.contains(target.getUUID())) continue;
                if (Math.abs(target.position().subtract(origin).horizontalDistance() - ring) > 2.5) continue;
                slammed.add(target.getUUID());
                strike(target, 20, 0);
                fling(target, new Vec3(0, -1.6, 0));
            }
        }
        // pendant que le sol penche, des rochers sont arraches partout
        if (age >= TILT_FIRST && age <= TILT_SLAM) {
            for (int i = 0; i < 12 && thrown < 3; i++) {
                double angle = random.nextDouble() * Mth.TWO_PI;
                double distance = 5 + random.nextDouble() * ((TILT_RADIUS * zone()) - 5);
                BlockPos ground = ground(server, origin.x + Math.cos(angle) * distance, origin.z + Math.sin(angle) * distance);
                if (ground == null) continue;
                double way = age < TILT_SECOND ? 1 : -1;
                toss(server, ground, side.scale(0.5 * way).add(0, 0.6 + random.nextDouble() * 0.3, 0));
            }
        }
        if (age >= TILT_END) discard();
    }

    // ------------------------------------------------------------ bulle sismique

    private void bubble() {
        if (!(level() instanceof ServerLevel server)) return;
        if (burst >= 0) {
            if (age - burst >= BURST_TIME) discard();
            return;
        }
        Vec3 from = position();
        for (float s = 0.3F; s <= BUBBLE_SPEED; s += 0.33F) {
            Vec3 point = from.add(direction.scale(s));
            boolean touched = !level().getBlockState(BlockPos.containing(point)).getCollisionShape(level(), BlockPos.containing(point)).isEmpty()
                    || !level().getEntitiesOfClass(LivingEntity.class, new AABB(point, point).inflate(0.7), e -> Moves.canHit(owner, e)).isEmpty();
            if (touched) {
                setPos(point.x, point.y, point.z);
                burst(server);
                return;
            }
        }
        Vec3 next = from.add(direction.scale(BUBBLE_SPEED));
        setPos(next.x, next.y, next.z);
        travelled += BUBBLE_SPEED;
        if (travelled >= BUBBLE_RANGE) burst(server);
    }

    private void burst(ServerLevel server) {
        burst = age;
        setAux(1);
        Vec3 centre = position();
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(centre, centre).inflate((BURST_RADIUS * zone()) + 2))) {
            double distance = target.getBoundingBox().getCenter().distanceTo(centre);
            if (distance > (BURST_RADIUS * zone()) + 2 || !Moves.canHit(owner, target)) continue;
            strike(target, distance < 3 ? 45 : 24, 3);
            fling(target, target.getBoundingBox().getCenter().subtract(centre).normalize().scale(1.2).add(0, 0.8, 0));
        }
        int reach = Mth.ceil((BURST_RADIUS * zone()));
        BlockPos middle = BlockPos.containing(centre);
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-reach, -reach, -reach), middle.offset(reach, reach, reach))) {
            Vec3 to = Vec3.atCenterOf(pos).subtract(centre);
            if (to.length() > (BURST_RADIUS * zone()) - random.nextDouble() * 0.9 || underOwner(pos)) continue;
            if (random.nextInt(8) == 0 && thrown < 45) {
                toss(server, pos.immutable(), to.normalize().scale(0.6).add(0, 0.5, 0));
            } else {
                destroy(server, pos.immutable());
            }
        }
        server.sendParticles(ParticleTypes.EXPLOSION_EMITTER, centre.x, centre.y, centre.z, 3, 2, 1, 2, 0);
        sound(SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.5F);
        sound(SoundEvents.GLASS_BREAK, 3F, 0.3F);
    }

    // ------------------------------------------------------------ outils

    private void sound(SoundEvent sound, float volume, float pitch) {
        level().playSound(null, blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private void fling(LivingEntity target, Vec3 push) {
        if (target.getMaxHealth() > 100) return;
        target.setDeltaMovement(push);
        target.hasImpulse = true;
        target.hurtMarked = true;
    }

    /** Le sol sous les pieds du lanceur reste en place. */
    private boolean underOwner(BlockPos pos) {
        return pos.getY() < owner.getY() + 0.5
                && Math.hypot(pos.getX() + 0.5 - owner.getX(), pos.getZ() + 0.5 - owner.getZ()) < 2.2;
    }

    /** Le premier bloc solide sous le niveau du seisme, ou null. */
    private BlockPos ground(ServerLevel server, double x, double z) {
        BlockPos.MutableBlockPos pos = BlockPos.containing(x, origin.y + 4, z).mutable();
        for (int i = 0; i < 14; i++) {
            if (!server.getBlockState(pos).getCollisionShape(server, pos).isEmpty()) return pos.immutable();
            pos.move(0, -1, 0);
        }
        return null;
    }

    private boolean destroy(ServerLevel server, BlockPos pos) {
        BlockState state = server.getBlockState(pos);
        if (!ZushiEntity.breakable(owner, server, pos, state)) return false;
        if (random.nextInt(14) == 0) server.levelEvent(2001, pos, Block.getId(state));
        server.setBlockAndUpdate(pos, Blocks.AIR.defaultBlockState());
        return true;
    }

    /** Arrache un bloc et l'envoie en l'air : il retombe en gravats. */
    private void toss(ServerLevel server, BlockPos pos, Vec3 velocity) {
        BlockState state = server.getBlockState(pos);
        if (!state.isCollisionShapeFullBlock(server, pos)) {
            destroy(server, pos);
            return;
        }
        if (!ZushiEntity.breakable(owner, server, pos, state)) return;
        FallingBlockEntity block = FallingBlockEntity.fall(server, pos, state);
        block.dropItem = false;
        block.setDeltaMovement(velocity);
        block.hurtMarked = true;
        thrown++;
    }

    // ------------------------------------------------------------ secousses de l'ecran

    /** Force de la secousse a cet instant (0 a 1), pour le client. */
    public float shake(float partialTick) {
        float t = tickCount + partialTick;
        return switch (kind()) {
            case PUNCH -> Math.max(0, 0.25F - t * 0.035F);
            case SHOCK -> Math.max(0, 1 - t / 16F);
            case FISSURE -> Math.max(0, 1 - t / 24F);
            case QUAKE -> t < QUAKE_END ? 0.9F * (1 - 0.4F * t / QUAKE_END) : 0;
            case TILT -> t < TILT_END ? 0.5F : 0;
            case BUBBLE -> burstAge(partialTick) < 0 ? 0 : Math.max(0, 1.2F - burstAge(partialTick) / 14F);
        };
    }

    /** Inclinaison de l'ecran, en degres, quand l'ile bascule. */
    public float tiltAngle(float partialTick) {
        if (kind() != Kind.TILT) return 0;
        float t = tickCount + partialTick;
        if (t >= TILT_END) return 0;
        if (t < TILT_FIRST) return -5 * t / TILT_FIRST;
        if (t < TILT_SECOND) return 16 * Mth.sin((t - TILT_FIRST) / (TILT_SECOND - TILT_FIRST) * Mth.PI);
        if (t < TILT_SLAM) return -16 * Mth.sin((t - TILT_SECOND) / (TILT_SLAM - TILT_SECOND) * Mth.PI);
        return 0;
    }
}
