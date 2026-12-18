package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/** La gravite de Fujitora (Zushi Zushi no Mi). Seules les meteorites touchent aux blocs. */
public class ZushiEntity extends PowerEntity {
    public enum Kind { CRUSH, TIGER, LIFT, METEOR, ROCK, GIANT }

    public static final double CRUSH_RADIUS = 4.5;
    public static final double LIFT_RADIUS = 8;
    /** La chute est tres rapide : un peu plus d'une demi-seconde. */
    public static final int METEOR_FALL = 12;
    public static final int GIANT_FALL = 10;
    public static final int ROCK_DURATION = 300;
    /** Meteorite chargee : limite de blocs, un bloc tous les 2 ticks, lancement force apres 15 s. */
    public static final int MAX_BLOCKS = 64;
    private static final int ABSORB_EVERY = 2;
    private static final int MAX_HOLD = 300;

    /** Le depart et le point d'atterrissage, connus du client pour le repere au sol et la chute. */
    private static final EntityDataAccessor<Vector3f> START = SynchedEntityData.defineId(ZushiEntity.class, EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<Vector3f> TARGET = SynchedEntityData.defineId(ZushiEntity.class, EntityDataSerializers.VECTOR3);
    private int clientFall;

    private final List<LivingEntity> lifted = new ArrayList<>();
    private Vec3 goal = Vec3.ZERO;
    private int fall;

    /** Cote de la meteorite chargee, selon le nombre de blocs avales. */
    public static float size(float blocks) { return 1.5F + 3.5F * blocks / MAX_BLOCKS; }

    /** Rayon du cratere de la meteorite chargee. */
    public static float craterRadius(float blocks) { return 2F + 5F * blocks / MAX_BLOCKS; }

    public ZushiEntity(EntityType<? extends ZushiEntity> type, Level level) { super(type, level); }

    /** Agrandissement de la zone (gravite, vague, meteore) : "value" porte le niveau de force. */
    public float zone() {
        Kind kind = kind();
        return kind == Kind.CRUSH || kind == Kind.TIGER || kind == Kind.METEOR ? 1 + Skills.step(Skills.Boost.ZONE) * value() : 1;
    }

    /** Le soulevement va plus haut : le meme facteur pour la montee, la descente et le dessin. */
    public float liftScale() { return kind() == Kind.LIFT ? 1 + Skills.step(Skills.Boost.LIFT) * value() : 1; }

    /** La meteorite chargee avale plus de blocs avec ses niveaux de force. */
    public int maxBlocks() { return Math.round(MAX_BLOCKS * Skills.scale(owner, Move.GIANT)); }

    public Kind kind() { return Kind.values()[kindId()]; }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(START, new Vector3f()).define(TARGET, new Vector3f());
    }

    private void path(Vec3 start, Vec3 end) {
        entityData.set(START, start.toVector3f());
        entityData.set(TARGET, end.toVector3f());
    }

    public Vec3 start() { return new Vec3(entityData.get(START)); }

    public Vec3 target() { return new Vec3(entityData.get(TARGET)); }

    public boolean falling() { return kind() == Kind.METEOR || kind() == Kind.GIANT && aux() == 1; }

    /** Avancement de la chute, vu du client (0 a 1). */
    public float fallProgress(float partialTick) {
        int ticks = kind() == Kind.METEOR ? METEOR_FALL : GIANT_FALL;
        return Mth.clamp((clientFall + partialTick) / ticks, 0, 1);
    }

    /** La trajectoire : elle accelere jusqu'a s'ecraser. */
    public static Vec3 fallPoint(Vec3 start, Vec3 end, double progress) {
        return start.lerp(end, Math.pow(progress, 1.7));
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && falling()) clientFall++;
        if (level().isClientSide && kind() == Kind.ROCK) sparks();
    }

    /** Une poussiere violette tombe du rocher et reste derriere quand on avance. */
    private void sparks() {
        net.minecraft.world.entity.Entity rider = level().getEntity(ownerId());
        if (rider == null) return;
        for (int i = 0; i < 3; i++) {
            double angle = random.nextDouble() * Mth.TWO_PI;
            double r = 0.3 + random.nextDouble() * 1.1;
            level().addParticle(new DustParticleOptions(new Vector3f(0.61F, 0.25F, 0.82F), 0.8F + random.nextFloat() * 0.7F),
                    rider.getX() + Math.cos(angle) * r, rider.getY() - 0.7 - random.nextDouble() * 0.4,
                    rider.getZ() + Math.sin(angle) * r, 0, 0, 0);
        }
        level().addParticle(ParticleTypes.REVERSE_PORTAL, rider.getX(), rider.getY() - 0.9, rider.getZ(),
                (random.nextDouble() - 0.5) * 0.1, -0.08, (random.nextDouble() - 0.5) * 0.1);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 160 * 160; }

    /** L'endroit vise : la cible sous le viseur, sinon le sol regarde. */
    private static Vec3 aimPoint(Player owner) {
        LivingEntity target = Moves.aimedTarget(owner, 32);
        if (target != null) return target.position();
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle();
        HitResult hit = owner.level().clip(new ClipContext(eye, eye.add(look.scale(32)),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        Vec3 point = hit.getLocation().subtract(look.scale(0.1));
        BlockPos pos = BlockPos.containing(point);
        for (int i = 0; i < 32 && owner.level().getBlockState(pos.below()).getCollisionShape(owner.level(), pos.below()).isEmpty(); i++) {
            pos = pos.below();
        }
        return new Vec3(point.x, pos.getY(), point.z);
    }

    public static void use(Player owner, Kind kind) {
        ZushiEntity gravity = new ZushiEntity(OnePieceMod.ZUSHI.get(), owner.level());
        Vec3 flat = Vec3.directionFromRotation(0, owner.getYRot());
        Vec3 pos = switch (kind) {
            case CRUSH -> aimPoint(owner);
            case GIANT -> holdPosition(owner);
            case TIGER -> owner.position().add(flat).add(0, 1, 0);
            case METEOR -> {
                gravity.goal = aimPoint(owner);
                // il arrive de tres haut, par-dessus l'epaule
                Vec3 sky = gravity.goal.subtract(flat.scale(14)).add(0, 48, 0);
                gravity.path(sky, gravity.goal);
                yield sky;
            }
            default -> owner.position();
        };
        gravity.init(owner, kind.ordinal(), pos, flat);
        Move upgraded = switch (kind) {
            case CRUSH -> Move.JIGOKU;
            case TIGER -> Move.MOKO;
            case LIFT -> Move.LIFT;
            case METEOR -> Move.METEOR;
            default -> null;
        };
        if (upgraded != null) gravity.setValue(Skills.level(owner, upgraded, Skills.FORCE));
        if (kind == Kind.GIANT) gravity.path(pos, aimPoint(owner));
        owner.level().addFreshEntity(gravity);
        if (kind == Kind.GIANT) Powers.session(owner).meteor = gravity;
        switch (kind) {
            case CRUSH -> gravity.sound(SoundEvents.BEACON_DEACTIVATE, 1.5F, 0.5F);
            case TIGER -> gravity.sound(SoundEvents.WARDEN_SONIC_BOOM, 0.8F, 1.3F);
            case LIFT -> gravity.sound(SoundEvents.BEACON_ACTIVATE, 1F, 0.6F);
            case METEOR -> gravity.sound(SoundEvents.LIGHTNING_BOLT_THUNDER, 1F, 0.6F);
            case ROCK -> gravity.sound(SoundEvents.STONE_BREAK, 1F, 0.6F);
            case GIANT -> gravity.sound(SoundEvents.BEACON_ACTIVATE, 1F, 0.5F);
        }
    }

    private void sound(net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        level().playSound(null, blockPosition(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    private List<LivingEntity> enemies(Vec3 centre, double radius, double height) {
        AABB box = new AABB(centre.x - radius, centre.y - 2, centre.z - radius, centre.x + radius, centre.y + height, centre.z + radius);
        return level().getEntitiesOfClass(LivingEntity.class, box,
                e -> Moves.canHit(owner, e) && e.position().subtract(centre).horizontalDistance() <= radius);
    }

    /** Deplace une cible sans la faire entrer dans un bloc ; les tres gros monstres restent en place. */
    private boolean move(LivingEntity target, double dy) {
        if (target.getMaxHealth() > 100 || !level().noCollision(target, target.getBoundingBox().move(0, dy, 0))) return false;
        target.teleportTo(target.getX(), target.getY() + dy, target.getZ());
        target.setDeltaMovement(Vec3.ZERO);
        target.fallDistance = 0;
        return true;
    }

    @Override
    protected void act() {
        age++;
        switch (kind()) {
            case CRUSH -> crush();
            case TIGER -> tiger();
            case LIFT -> lift();
            case METEOR -> meteor();
            case GIANT -> giant();
            case ROCK -> {
                setPos(owner.getX(), owner.getY(), owner.getZ());
                if (Powers.session(owner).rockTicks <= 0) discard();
                // le rocher dure plus longtemps que la limite commune
                else if (tickCount > 190) tickCount = 0;
            }
        }
    }

    /** Jigoku Tabi : tout ce qui est dans la zone est plaque au sol. */
    private void crush() {
        for (LivingEntity enemy : enemies(position(), CRUSH_RADIUS * zone(), 8)) {
            enemy.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 6, false, false), owner);
            enemy.setDeltaMovement(0, -1.2, 0);
            enemy.hurtMarked = true;
            if (age % 10 == 0) strike(enemy, 4, 0);
        }
        if (age >= 60) discard();
    }

    /** Moko : une vague de gravite a l'horizontale qui balaie tout. */
    private void tiger() {
        Vec3 next = position().add(direction.scale(1.1));
        setPos(next.x, next.y, next.z);
        strikeBox(new AABB(next, next).inflate(2.4 * zone(), 1.6 * zone(), 2.4 * zone()), 14, 3);
        if (age > 14) discard();
    }

    /** Les ennemis s'envolent, puis retombent d'un coup. */
    private void lift() {
        if (age == 1) lifted.addAll(enemies(position(), LIFT_RADIUS, 4));
        lifted.removeIf(e -> !e.isAlive() || e.level() != level());
        float height = liftScale();
        for (LivingEntity enemy : lifted) {
            if (age <= 25) {
                move(enemy, 0.2 * height);
            } else if (age <= 32) {
                for (int i = 0; i < 3; i++) if (!move(enemy, -0.5 * height)) break;
            }
        }
        if (age == 33) {
            for (LivingEntity enemy : lifted) {
                strike(enemy, 12, 0);
                if (level() instanceof ServerLevel server) {
                    server.sendParticles(ParticleTypes.EXPLOSION, enemy.getX(), enemy.getY() + 0.3, enemy.getZ(), 2, 0.5, 0.1, 0.5, 0);
                }
            }
            sound(SoundEvents.ANVIL_LAND, 0.8F, 0.5F);
        }
        if (age > 36) discard();
    }

    /** Un meteore arrache au ciel : il blesse et creuse un petit cratere. */
    private void meteor() {
        if (age <= METEOR_FALL) {
            Vec3 next = fallPoint(origin, goal, (double) age / METEOR_FALL);
            setPos(next.x, next.y, next.z);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.FLAME, next.x, next.y + 1, next.z, 8, 0.8, 0.8, 0.8, 0.02);
                server.sendParticles(ParticleTypes.LARGE_SMOKE, next.x, next.y + 1.5, next.z, 4, 0.8, 0.8, 0.8, 0.01);
            }
        }
        if (age == METEOR_FALL) {
            for (LivingEntity enemy : enemies(goal, 6 * zone(), 5)) {
                double distance = enemy.position().distanceTo(goal);
                strike(enemy, distance < 3 * zone() ? 30 : 18, 1.6);
            }
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.EXPLOSION_EMITTER, goal.x, goal.y + 1, goal.z, 1, 0, 0, 0, 0);
                server.sendParticles(ParticleTypes.LAVA, goal.x, goal.y + 0.5, goal.z, 40, 2.5, 0.2, 2.5, 0);
            }
            sound(SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.5F);
            crater(goal, 3 * zone());
        }
        if (age > METEOR_FALL + 8) discard();
    }

    // ------------------------------------------------------------ meteorite chargee

    /** Haut dans le ciel devant le lanceur : il leve les yeux pour la voir grossir. */
    private static Vec3 holdPosition(Player owner) {
        return owner.position().add(Vec3.directionFromRotation(0, owner.getYRot()).scale(18)).add(0, 30, 0);
    }

    private void giant() {
        if (Powers.fruit(owner) != Fruit.ZUSHI) {
            discard();
            return;
        }
        if (aux() == 0) {
            Vec3 hold = holdPosition(owner);
            setPos(hold.x, hold.y, hold.z);
            path(hold, aimPoint(owner));
            if (age % ABSORB_EVERY == 0 && value() < maxBlocks() && absorb()) setValue(value() + 1);
            if (age % 10 == 0) sound(SoundEvents.STONE_PLACE, 1.5F, 0.5F);
            if (age >= MAX_HOLD) launch();
            // la charge peut durer plus longtemps que la limite commune
            else if (tickCount > 150) tickCount = 0;
            return;
        }
        fall++;
        Vec3 next = fallPoint(origin, goal, (double) fall / GIANT_FALL);
        setPos(next.x, next.y, next.z);
        if (level() instanceof ServerLevel server) {
            double half = size(value()) / 2;
            server.sendParticles(ParticleTypes.FLAME, next.x, next.y + half, next.z, 12, half, half, half, 0.02);
            server.sendParticles(ParticleTypes.LARGE_SMOKE, next.x, next.y + half * 1.5, next.z, 6, half, half, half, 0.01);
        }
        if (fall >= GIANT_FALL) impact();
    }

    /** La touche est relachee : la meteorite part vers l'endroit vise. */
    public void launch() {
        if (kind() != Kind.GIANT || aux() != 0 || isRemoved()) return;
        goal = aimPoint(owner);
        origin = position();
        path(origin, goal);
        setAux(1);
        tickCount = 0;
        sound(SoundEvents.LIGHTNING_BOLT_THUNDER, 1.5F, 0.5F);
    }

    /** Pour les captures : une meteorite deja chargee. */
    public void preload(int blocks) { setValue(Math.min(blocks, MAX_BLOCKS)); }

    private void impact() {
        float blocks = value();
        float power = blocks / MAX_BLOCKS;
        double radius = craterRadius(blocks);
        for (LivingEntity enemy : enemies(goal, radius + 3, radius + 3)) {
            double distance = enemy.position().distanceTo(goal);
            float damage = 18 + 32 * power;
            strike(enemy, distance <= radius ? damage : damage / 2, 2);
        }
        if (level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.EXPLOSION_EMITTER, goal.x, goal.y + 1, goal.z, 1 + (int) (power * 8), radius / 2, 0.5, radius / 2, 0);
            server.sendParticles(ParticleTypes.LAVA, goal.x, goal.y + 0.5, goal.z, 30 + (int) blocks, radius / 2, 0.3, radius / 2, 0);
        }
        sound(SoundEvents.GENERIC_EXPLODE.value(), 3F, 0.4F);
        crater(goal, radius);
        discard();
    }

    // ------------------------------------------------------------ blocs

    /**
     * Les coffres, fours et autres blocs qui contiennent quelque chose, les blocs incassables ou tres
     * resistants (obsidienne) et les zones protegees ne sont jamais touches.
     */
    static boolean breakable(Player owner, ServerLevel server, BlockPos pos, BlockState state) {
        if (state.isAir() || !state.getFluidState().isEmpty() || state.hasBlockEntity()) return false;
        if (state.getDestroySpeed(server, pos) < 0 || state.getBlock().getExplosionResistance() >= 600) return false;
        if (!owner.mayBuild() || !server.mayInteract(owner, pos)) return false;
        return !NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(server, pos, state, owner)).isCanceled();
    }

    /** Arrache un bloc de surface autour du lanceur. */
    private boolean absorb() {
        if (!(level() instanceof ServerLevel server)) return false;
        for (int attempt = 0; attempt < 40; attempt++) {
            double angle = random.nextDouble() * Mth.TWO_PI;
            double distance = 3 + random.nextDouble() * 9;
            BlockPos.MutableBlockPos pos = BlockPos.containing(owner.getX() + Math.cos(angle) * distance,
                    owner.getY() + 4, owner.getZ() + Math.sin(angle) * distance).mutable();
            for (int depth = 0; depth < 28; depth++, pos.move(Direction.DOWN)) {
                BlockState state = server.getBlockState(pos);
                if (state.getCollisionShape(server, pos).isEmpty()) continue;
                if (!breakable(owner, server, pos, state)) break;
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state),
                        pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 12, 0.2, 0.6, 0.2, 0.1);
                server.setBlockAndUpdate(pos.immutable(), Blocks.AIR.defaultBlockState());
                return true;
            }
        }
        return false;
    }

    /** Creuse un bol sous l'impact et rase ce qui depasse. Les blocs detruits ne lachent rien. */
    private void crater(Vec3 centre, double radius) {
        if (!(level() instanceof ServerLevel server)) return;
        BlockPos middle = BlockPos.containing(centre.x, centre.y - 0.5, centre.z);
        int reach = Mth.ceil(radius);
        int effects = 0;
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-reach, -reach, -reach), middle.offset(reach, reach, reach))) {
            double dx = pos.getX() + 0.5 - centre.x;
            double dy = pos.getY() + 0.5 - centre.y;
            double dz = pos.getZ() + 0.5 - centre.z;
            double depth = dy < 0 ? dy * 1.5 : dy;
            double edge = radius - random.nextDouble() * 0.7;
            if (dx * dx + depth * depth + dz * dz > edge * edge) continue;
            BlockState state = server.getBlockState(pos);
            if (!breakable(owner, server, pos, state)) continue;
            if (effects < 40 && random.nextInt(10) == 0) {
                server.levelEvent(2001, pos, Block.getId(state));
                effects++;
            }
            server.setBlockAndUpdate(pos.immutable(), Blocks.AIR.defaultBlockState());
        }
    }
}
