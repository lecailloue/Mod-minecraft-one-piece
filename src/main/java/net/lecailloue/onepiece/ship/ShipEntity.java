package net.lecailloue.onepiece.ship;

import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Le voilier : vingt blocs de long, une cale, une cabine, une barre. Le serveur le fait naviguer ; chaque client le fait glisser jusqu'a sa place, une
 * fois que tout le monde a bouge ({@link #glide}), et emporte alors ceux qui sont a bord.
 */
public class ShipEntity extends Entity {
    /** Les touches de la barre. */
    public static final int AHEAD = 1, BACK = 2, LEFT = 4, RIGHT = 8;
    /** Un coup donne a la coque : suit les zones de ShipPlan. */
    public static final int STRIKE = 20;
    /** Blocs par tick : toutes voiles dehors (deux fois plus vite qu'une barque), et a reculons. */
    public static final double CRUISE = 0.8, ASTERN = 0.1;
    /** Ce que la coque encaisse avant de ceder. */
    private static final float SOLID = 120;

    private static final EntityDataAccessor<Float> HEADING = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> SPEED = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> TURN = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> RUDDER = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> SAILS = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> OPEN = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> PILOT = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> SLEEP_A = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> SLEEP_B = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> SLEEP_C = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final List<EntityDataAccessor<Integer>> SLEEP = List.of(SLEEP_A, SLEEP_B, SLEEP_C);

    /** Les points de la quille ou l'on cherche l'eau. */
    private static final double[][] FLOATS = {{0, -6}, {0, -3}, {0, 0}, {0, 3.5}, {0, 7}, {2, -2}, {-2, -2}, {2, 4.5}, {-2, 4.5}};

    public final Chest[] chests = new Chest[5];
    /** Les betes et les objets a bord (cote serveur). */
    final Set<Entity> riders = new HashSet<>();
    private double speed, fall;
    private float rudder, damage;
    private int keys, heard, idle, bumps, dull;
    /** Echoue, il a replie ses voiles : il faut relacher la touche avant de les hisser de nouveau. */
    private boolean jammed;
    /** Pour les essais : des touches que personne ne tient. */
    int ghost;
    /** Cote client : ou le serveur dit qu'il est. */
    private Vec3 goal;
    private float known = Float.NaN;
    private double cos, sin;

    public ShipEntity(EntityType<? extends ShipEntity> type, Level level) {
        super(type, level);
        for (int i = 0; i < chests.length; i++) chests[i] = new Chest(i);
        noPhysics = true;
    }

    // ------------------------------------------------------------------ le repere du bateau

    double cos() {
        turn();
        return cos;
    }

    double sin() {
        turn();
        return sin;
    }

    private void turn() {
        if (known == getYRot()) return;
        known = getYRot();
        cos = Math.cos(Math.toRadians(known));
        sin = Math.sin(Math.toRadians(known));
    }

    public Vec3 toWorld(double x, double y, double z) {
        turn();
        return new Vec3(getX() - cos * x + sin * z, getY() + y, getZ() - sin * x - cos * z);
    }

    public Vec3 toWorld(Vec3 at) { return toWorld(at.x, at.y, at.z); }

    public Vec3 toLocal(Vec3 at) {
        turn();
        double dx = at.x - getX(), dz = at.z - getZ();
        return new Vec3(-cos * dx - sin * dz, at.y - getY(), sin * dx - cos * dz);
    }

    /** La meme chose, pour un bateau pose la et tourne comme ca. */
    public static Vec3 toLocal(Vec3 ship, float yaw, Vec3 at) {
        double a = Math.toRadians(yaw), c = Math.cos(a), s = Math.sin(a), dx = at.x - ship.x, dz = at.z - ship.z;
        return new Vec3(-c * dx - s * dz, at.y - ship.y, s * dx - c * dz);
    }

    public static Vec3 toWorld(double px, double py, double pz, float yaw, double x, double y, double z) {
        double a = Math.toRadians(yaw), c = Math.cos(a), s = Math.sin(a);
        return new Vec3(px - c * x + s * z, py + y, pz - s * x - c * z);
    }

    /** Assez pres pour s'y cogner ? */
    boolean close(Entity e) {
        double dx = e.getX() - getX(), dy = e.getY() - getY(), dz = e.getZ() - getZ();
        return dx * dx + dz * dz < 200 && dy > -4 && dy < 18;
    }

    // ------------------------------------------------------------------ ce que tout le monde voit

    public int open() { return entityData.get(OPEN); }

    public boolean sails() { return entityData.get(SAILS); }

    /** La vitesse le long de la quille, en blocs par tick ; negative a reculons. */
    public float pace() { return entityData.get(SPEED); }

    public float turning() { return entityData.get(TURN); }

    /** La roue : -1 a gauche toute, 1 a droite toute. */
    public float rudder() { return entityData.get(RUDDER); }

    public int pilot() { return entityData.get(PILOT); }

    /** La couchette ou dort ce joueur, ou -1. */
    public int berth(Entity who) {
        for (int i = 0; i < SLEEP.size(); i++) if (entityData.get(SLEEP.get(i)) == who.getId()) return i;
        return -1;
    }

    private void open(int what, boolean open) { entityData.set(OPEN, open ? open() | what : open() & ~what); }

    // ------------------------------------------------------------------ la navigation

    @Override
    public void tick() {
        if (level().isClientSide) return;
        if (tickCount % 40 == 1) riders.removeIf(e -> e.isRemoved() || e.level() != level() || !close(e));
        if (getY() < level().getMinBuildHeight() - 40) {
            discard();
            return;
        }
        damage = Math.max(0, damage - 1);
        bunks();
        sail();
    }

    private ServerPlayer helmsman() {
        int id = pilot();
        if (id == 0) return null;
        ServerPlayer player = level().getEntity(id) instanceof ServerPlayer p ? p : null;
        if (player != null && player.isAlive() && !player.isSleeping() && tickCount - heard < 60 && close(player)) return player;
        entityData.set(PILOT, 0);
        keys = 0;
        return null;
    }

    private void sail() {
        ServerPlayer helmsman = helmsman();
        int held = helmsman == null ? ghost : keys;
        // sans personne a la barre, il garde son cap ; sans personne a bord, il replie ses voiles
        if (sails()) {
            idle = held != 0 || helmsman != null || crewed() ? 0 : idle + 1;
            if (idle > 60) hoist(false);
        }
        if ((held & AHEAD) == 0) jammed = false;
        else if (!sails() && !jammed) hoist(true);
        if ((held & BACK) != 0 && sails()) hoist(false);
        if (speed == 0 && rudder == 0 && held == 0 && !sails() && fall == 0 && (dull = (dull + 1) % 10) != 0) return;

        double water = waterline();
        boolean afloat = !Double.isNaN(water);
        double goal = !afloat ? 0 : sails() ? CRUISE * lead() : (held & BACK) != 0 ? -ASTERN : 0;
        speed += (goal - speed) * (goal > speed ? 0.028 : 0.05);
        if (goal == 0 && Math.abs(speed) < 0.006) speed = 0;
        rudder += (((held & RIGHT) != 0 ? 1 : 0) - ((held & LEFT) != 0 ? 1 : 0) - rudder) * 0.16F;
        if (Math.abs(rudder) < 0.01F) rudder = 0;
        if (Math.abs(rudder - rudder()) > 0.01F || rudder == 0) entityData.set(RUDDER, rudder);
        float turn = afloat ? rudder * (0.45F + 1.15F * (float) Math.min(1, Math.abs(speed) / 0.6)) : 0;
        double up = afloat ? Mth.clamp((water - ShipPlan.DRAFT - getY()) * 0.2, -0.12, 0.12) : (fall = Math.max(-0.7, fall - 0.03));
        if (afloat) {
            fall = 0;
            if (Math.abs(up) < 0.0004) up = 0;
        }
        if (speed == 0 && turn == 0 && up == 0) {
            publish(0, 0);
            return;
        }
        double a = Math.toRadians(getYRot() + turn), wayX = -Math.sin(a), wayZ = Math.cos(a), dx = wayX * speed, dz = wayZ * speed;
        Vec3 was = position();
        float before = getYRot();
        // la mer n'est pas encore prete devant l'etrave : il attend
        if (!ready(getX() + dx, getZ() + dz)) {
            publish(0, 0);
            return;
        }
        int now = hits(getX(), getY(), getZ(), getYRot(), false);
        boolean free = to(dx, up, dz, turn, now) || to(dx, up, dz, 0, now);
        if (!free) {
            // il frotte contre la rive : il s'en ecarte un peu
            boolean slid = speed != 0 && (to(dx * 0.4 - wayZ * 0.16, up, dz * 0.4 + wayX * 0.16, turn, now) || to(dx * 0.4 + wayZ * 0.16, up, dz * 0.4 - wayX * 0.16, turn, now));
            if (!slid && !to(0, up, 0, turn, now) && !to(0, 0, 0, turn, now) && !to(0, up, 0, 0, now) && !afloat) fall = 0;
            if (Math.abs(speed) > 0.22) {
                play(SoundEvents.WOOD_BREAK, 1.6F, 0.55F);
                play(SoundEvents.WOODEN_TRAPDOOR_CLOSE, 1.4F, 0.5F);
            }
            speed *= slid ? 0.8 : -0.2;
            if (!slid && ++bumps > 3) {
                jammed = true;
                hoist(false);
            }
        } else if (speed > 0.3) bumps = 0;
        if (Math.abs(speed) > 0.03) hits(getX(), getY(), getZ(), getYRot(), true);
        double gone = (getX() - was.x) * wayX + (getZ() - was.z) * wayZ;
        publish(Math.abs(gone) < 1.0E-4 ? 0 : (float) gone, Mth.wrapDegrees(getYRot() - before));
        if (tickCount % 20 == 0 || speed == 0) ShipLog.of(level().getServer()).write(this);
        if (gone != 0 || getYRot() != before) crew();
    }

    private void publish(float pace, float turn) {
        // il vient de s'arreter : le registre retient l'endroit exact
        if (pace == 0 && turn == 0 && (pace() != 0 || turning() != 0)) ShipLog.of(level().getServer()).write(this);
        entityData.set(HEADING, getYRot());
        entityData.set(SPEED, pace);
        entityData.set(TURN, turn);
    }

    private void hoist(boolean up) {
        if (sails() == up) return;
        entityData.set(SAILS, up);
        bumps = idle = 0;
        play(SoundEvents.WOOL_PLACE, 1.6F, up ? 0.6F : 0.8F);
        play(SoundEvents.LEASH_KNOT_PLACE, 1.4F, up ? 0.7F : 0.9F);
    }

    /** Quelqu'un d'eveille est-il a bord ? */
    private boolean crewed() {
        for (Player player : level().players()) if (player instanceof ServerPlayer p && !p.isSpectator() && ShipDeck.of(p) == this) return true;
        return false;
    }

    /** La part de son allure qu'il garde : il ralentit quand la mer, loin devant, n'est pas encore prete. */
    private double lead() {
        double a = Math.toRadians(getYRot());
        int limit = Math.min(96, level().getServer().getPlayerList().getViewDistance() * 16 - 16);
        for (int far = 32; far <= limit; far += 16) {
            if (!level().hasChunkAt(BlockPos.containing(getX() - Math.sin(a) * far, getY(), getZ() + Math.cos(a) * far))) return Math.max(0.12, (far - 32) / (limit - 16.0));
        }
        return 1;
    }

    private boolean ready(double x, double z) {
        for (int i = -1; i <= 1; i += 2) for (int k = -1; k <= 1; k += 2) if (!level().hasChunkAt(BlockPos.containing(x + 12 * i, getY(), z + 12 * k))) return false;
        return true;
    }

    /** Avance d'autant si rien de nouveau ne touche la coque, et emmene l'equipage. */
    private boolean to(double dx, double dy, double dz, float turn, int limit) {
        if (hits(getX() + dx, getY() + dy, getZ() + dz, getYRot() + turn, false) > limit) return false;
        Vec3 was = position();
        float before = getYRot();
        setPos(was.x + dx, was.y + dy, was.z + dz);
        setYRot(Mth.wrapDegrees(before + turn));
        carry(was, before);
        return true;
    }

    /** Combien de points de la coque sont pris dans le decor ; "smash" : la glace fine et les nenuphars cedent. */
    private int hits(double x, double y, double z, float yaw, boolean smash) {
        double a = Math.toRadians(yaw), c = Math.cos(a), s = Math.sin(a);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        long last = Long.MIN_VALUE;
        BlockState state = Blocks.AIR.defaultBlockState();
        VoxelShape shape = Shapes.empty();
        List<ShipEntity> fleet = ShipDeck.fleet(level());
        int n = 0;
        for (double[] p : ShipPlan.SKIN) {
            double wx = x - c * p[0] + s * p[2], wy = y + p[1], wz = z - s * p[0] - c * p[2];
            at.set(Mth.floor(wx), Mth.floor(wy), Mth.floor(wz));
            if (at.asLong() != last) {
                last = at.asLong();
                state = level().getBlockState(at);
                shape = state.isAir() ? Shapes.empty() : state.getCollisionShape(level(), at);
            }
            if (!shape.isEmpty() && !state.is(BlockTags.LEAVES)) {
                if (state.is(Blocks.LILY_PAD) || state.is(Blocks.ICE) || state.is(Blocks.FROSTED_ICE)) {
                    if (smash) {
                        level().levelEvent(2001, at.immutable(), Block.getId(state));
                        level().setBlockAndUpdate(at.immutable(), state.is(Blocks.LILY_PAD) ? Blocks.AIR.defaultBlockState() : Blocks.WATER.defaultBlockState());
                        last = Long.MIN_VALUE;
                    }
                } else if (inside(shape, wx - at.getX(), wy - at.getY(), wz - at.getZ())) n++;
            }
            if (!level().getWorldBorder().isWithinBounds(wx, wz)) n++;
            for (ShipEntity other : fleet) {
                if (other == this || other.level() != level() || other.distanceToSqr(x, y, z) > 700) continue;
                Vec3 l = other.toLocal(new Vec3(wx, wy, wz));
                if (Math.abs(l.x) < 2.9 && l.z > -8.5 && l.z < 8.6 && l.y > -0.5 && l.y < 5) n++;
            }
        }
        return n;
    }

    private static boolean inside(VoxelShape shape, double x, double y, double z) {
        if (shape == Shapes.block()) return true;
        for (AABB box : shape.toAabbs()) if (box.contains(x, y, z)) return true;
        return false;
    }

    /** La surface de la mer sous la coque, ou NaN s'il n'y en a pas assez pour flotter. */
    private double waterline() {
        double sum = 0;
        int n = 0;
        for (double[] p : FLOATS) {
            Vec3 at = toWorld(p[0], 0, p[1]);
            double level = surface(level(), at.x, getY() + ShipPlan.DRAFT, at.z);
            if (Double.isNaN(level)) continue;
            sum += level;
            n++;
        }
        return n >= 4 ? sum / n : Double.NaN;
    }

    private static double surface(Level level, double x, double near, double z) {
        int top = Mth.floor(near) + 2;
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        for (int y = top; y > top - 5; y--) {
            FluidState fluid = level.getFluidState(at.set(Mth.floor(x), y, Mth.floor(z)));
            if (fluid.is(FluidTags.WATER)) return y + fluid.getOwnHeight() + (y == top && level.getFluidState(at.above()).is(FluidTags.WATER) ? 1 : 0);
        }
        return Double.NaN;
    }

    /** Le bateau vient de bouger : les betes et les objets a bord le suivent, ceux qui sont sur sa route sont pousses. */
    private void carry(Vec3 was, float before) {
        float spun = Mth.wrapDegrees(getYRot() - before);
        for (Iterator<Entity> it = riders.iterator(); it.hasNext(); ) {
            Entity e = it.next();
            Vec3 at = toLocal(was, before, e.position());
            if (e.isRemoved() || e.level() != level() || e.isPassenger() || !ShipPlan.aboard(at.x, at.y, at.z)) {
                it.remove();
                continue;
            }
            e.setPos(toWorld(at));
            e.setYRot(e.getYRot() + spun);
            e.setYHeadRot(e.getYHeadRot() + spun);
            e.setYBodyRot(e.getYRot());
        }
        AABB around = new AABB(getX() - 10, getY() - 1, getZ() - 10, getX() + 10, getY() + 6, getZ() + 10);
        for (Entity e : level().getEntities(this, around, e -> !(e instanceof Player) && !(e instanceof ShipEntity) && !e.noPhysics && !e.isPassenger()
                && !(e.getControllingPassenger() instanceof Player) && e.getBbWidth() < 2 && !riders.contains(e))) {
            Vec3 pushed = shove(e, was, before);
            if (pushed != null) e.setPos(pushed);
        }
    }

    /** Ou la coque pousse quelqu'un qui n'est pas a bord, ou "null" si elle ne le touche pas. */
    public Vec3 shove(Entity e, Vec3 was, float before) {
        Vec3 from = toLocal(was, before, e.position()), to = toLocal(e.position());
        if (Math.abs(to.x) > 5 || to.z < -13 || to.z > 10) return null;
        ShipPlan.Step step = ShipDeck.tool();
        double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
        ShipPlan.move(from.x, from.y, from.z, e.getBbWidth() / 2, e.getBbHeight(), dx, dy, dz, 0, false, open(), step);
        if (!step.stopX && !step.stopZ && step.y == dy) return null;
        return toWorld(from.x + step.x, from.y + step.y, from.z + step.z);
    }

    /** Dit a tous la place de chacun a bord. */
    private void crew() {
        List<Entity> aboard = new java.util.ArrayList<>(riders);
        List<Vec3> spots = new java.util.ArrayList<>();
        for (Entity e : riders) spots.add(toLocal(e.position()));
        for (Player player : level().players()) {
            ShipDeck.Seat seat = player instanceof ServerPlayer p ? ShipDeck.seat(p) : null;
            if (seat == null || seat.ship() != this) continue;
            aboard.add(player);
            spots.add(new Vec3(seat.x(), seat.y(), seat.z()));
        }
        if (aboard.isEmpty()) return;
        int[] who = new int[aboard.size()];
        float[] at = new float[who.length * 3];
        for (int i = 0; i < who.length; i++) {
            who[i] = aboard.get(i).getId();
            at[i * 3] = (float) spots.get(i).x;
            at[i * 3 + 1] = (float) spots.get(i).y;
            at[i * 3 + 2] = (float) spots.get(i).z;
        }
        PacketDistributor.sendToPlayersTrackingEntity(this, new ShipNet.Crew(getId(), who, at));
    }

    // ------------------------------------------------------------------ cote client : il glisse vers sa place

    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int steps) { goal = new Vec3(x, y, z); }

    @Override
    public void recreateFromPacket(ClientboundAddEntityPacket packet) {
        super.recreateFromPacket(packet);
        goal = position();
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (HEADING.equals(key) && level().isClientSide && tickCount == 0) {
            setYRot(entityData.get(HEADING));
            yRotO = getYRot();
        }
    }

    /** Appele une fois par tick, quand tous les autres ont bouge : il continue sur son erre, en rejoignant peu a peu la place que donne le serveur. */
    public void glide() {
        if (goal == null) goal = position();
        float pace = pace(), yaw = getYRot() + turning(), off = Mth.wrapDegrees(entityData.get(HEADING) - yaw);
        yaw += Math.abs(off) > 40 || pace == 0 && turning() == 0 && Math.abs(off) < 0.02F ? off : off * 0.2F;
        double a = Math.toRadians(yaw), x = getX() - Math.sin(a) * pace, z = getZ() + Math.cos(a) * pace, dx = goal.x - x, dy = goal.y - getY(), dz = goal.z - z;
        double far = dx * dx + dy * dy + dz * dz, k = far > 144 || far < 1.0E-6 && pace == 0 ? 1 : 0.2;
        setPos(x + dx * k, getY() + dy * k, z + dz * k);
        setYRot(yaw);
    }

    // ------------------------------------------------------------------ la barre, les portes, les coffres et les couchettes

    void steer(ServerPlayer player, int held) {
        if (pilot() != player.getId()) return;
        heard = tickCount;
        if (held < 0) {
            entityData.set(PILOT, 0);
            keys = 0;
        } else keys = held;
    }

    void report(ServerPlayer player, ShipNet.Step step) {
        if (player.level() != level() || !close(player) || !ShipPlan.aboard(step.x(), step.y(), step.z()) && step.feet() != 2) {
            ShipDeck.rise(player);
            return;
        }
        ShipDeck.sit(player, this, step.x(), step.y(), step.z(), (step.feet() & 1) != 0, (step.feet() & 2) != 0);
    }

    void use(ServerPlayer player, int zone) {
        if (player.isSpectator() || !player.isAlive() || player.isSleeping() || !close(player)) return;
        if (zone == STRIKE) {
            strike(player);
            return;
        }
        switch (zone) {
            case ShipPlan.HELM -> {
                ServerPlayer other = helmsman();
                if (other != null && other != player) player.displayClientMessage(Component.translatable("onepiecemod.voilier.barre_prise", other.getDisplayName()), true);
                else {
                    keys = 0;
                    heard = tickCount;
                    entityData.set(PILOT, player.getId());
                }
            }
            case ShipPlan.GATE -> {
                boolean open = (open() & ShipPlan.DOOR) == 0;
                open(ShipPlan.DOOR, open);
                play(open ? SoundEvents.WOODEN_DOOR_OPEN : SoundEvents.WOODEN_DOOR_CLOSE, 1, 0.95F);
            }
            case ShipPlan.LID -> {
                boolean open = (open() & ShipPlan.HATCH) == 0;
                open(ShipPlan.HATCH, open);
                play(open ? SoundEvents.WOODEN_TRAPDOOR_OPEN : SoundEvents.WOODEN_TRAPDOOR_CLOSE, 1, 0.8F);
            }
            default -> {
                if (zone >= ShipPlan.BERTHS && zone < ShipPlan.ZONES) sleep(player, zone - ShipPlan.BERTHS);
                else if (zone >= ShipPlan.CHESTS && zone < ShipPlan.BERTHS) {
                    Chest chest = chests[zone - ShipPlan.CHESTS];
                    player.openMenu(new SimpleMenuProvider((id, inventory, who) -> ChestMenu.threeRows(id, inventory, chest),
                            Component.translatable("onepiecemod.voilier.coffre", chest.index + 1)));
                    player.awardStat(Stats.OPEN_CHEST);
                }
            }
        }
    }

    /** Un coffre du bord : vingt-sept cases, sauvees avec le bateau. */
    public final class Chest extends SimpleContainer {
        final int index;
        private int users;

        Chest(int index) {
            super(27);
            this.index = index;
        }

        private Vec3 middle() {
            double[] z = ShipPlan.CHEST_ZONES[index];
            return toWorld((z[0] + z[3]) / 2, (z[1] + z[4]) / 2, (z[2] + z[5]) / 2);
        }

        @Override
        public boolean stillValid(Player player) { return !isRemoved() && player.level() == level() && player.distanceToSqr(middle()) < 144; }

        @Override
        public void startOpen(Player player) {
            if (player.isSpectator() || users++ > 0) return;
            open(ShipPlan.CHEST << index, true);
            sound(SoundEvents.CHEST_OPEN);
        }

        @Override
        public void stopOpen(Player player) {
            if (player.isSpectator() || users == 0 || --users > 0) return;
            open(ShipPlan.CHEST << index, false);
            sound(SoundEvents.CHEST_CLOSE);
        }

        private void sound(SoundEvent sound) {
            Vec3 at = middle();
            level().playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.BLOCKS, 0.5F, 0.9F + random.nextFloat() * 0.1F);
        }
    }

    private void sleep(ServerPlayer player, int berth) {
        String home = getUUID() + " " + berth;
        if (!home.equals(player.getData(OnePieceMod.SHIP_BED))) {
            player.setData(OnePieceMod.SHIP_BED, home);
            player.sendSystemMessage(Component.translatable("onepiecemod.voilier.renaitre"));
        }
        if (level().getEntity(entityData.get(SLEEP.get(berth))) instanceof Player other && other.isSleeping()) {
            player.displayClientMessage(Component.translatable("block.minecraft.bed.occupied"), true);
            return;
        }
        if (level().isDay()) {
            player.displayClientMessage(Player.BedSleepingProblem.NOT_POSSIBLE_NOW.getMessage(), true);
            return;
        }
        Vec3 at = toWorld(ShipPlan.BERTHS_AT[berth][0], ShipPlan.BERTHS_AT[berth][1], ShipPlan.BERTHS_AT[berth][2]);
        if (!player.isCreative() && !level().getEntitiesOfClass(Monster.class, new AABB(at, at).inflate(8, 5, 8), monster -> monster.isPreventingPlayerRest(player)).isEmpty()) {
            player.displayClientMessage(Player.BedSleepingProblem.NOT_SAFE.getMessage(), true);
            return;
        }
        if (pilot() == player.getId()) entityData.set(PILOT, 0);
        entityData.set(SLEEP.get(berth), player.getId());
        player.startSleeping(BlockPos.containing(at));
        player.setPos(at);
        player.awardStat(Stats.SLEEP_IN_BED);
        ((ServerLevel) level()).updateSleepingPlayerList();
    }

    /** Les dormeurs suivent le bateau ; celui qui se reveille se releve au pied de sa couchette. */
    private void bunks() {
        for (int i = 0; i < SLEEP.size(); i++) {
            int id = entityData.get(SLEEP.get(i));
            if (id == 0) continue;
            double[] at = ShipPlan.BERTHS_AT[i];
            if (!(level().getEntity(id) instanceof ServerPlayer player)) entityData.set(SLEEP.get(i), 0);
            else if (player.isSleeping()) {
                player.setPos(toWorld(at[0], at[1], at[2]));
                ShipDeck.sit(player, this, at[0], at[1], at[2], false, false);
            } else {
                entityData.set(SLEEP.get(i), 0);
                if (player.isAlive()) put(player, at[3], at[4], at[5]);
            }
        }
    }

    /** Range un joueur a cet endroit du bateau. */
    void put(ServerPlayer player, double x, double y, double z) {
        player.setPos(toWorld(x, y, z));
        PacketDistributor.sendToPlayer(player, new ShipNet.Place(getId(), (float) x, (float) y, (float) z));
    }

    /** Un joueur qui etait a bord en quittant la partie, ou qui renait dans sa couchette, retrouve sa place des qu'il voit le bateau. */
    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        String[] w = player.getData(OnePieceMod.SHIP_PLACE).split(" ");
        if (w.length != 4 || !w[0].equals(getUUID().toString())) return;
        player.setData(OnePieceMod.SHIP_PLACE, "");
        put(player, Double.parseDouble(w[1]), Double.parseDouble(w[2]), Double.parseDouble(w[3]));
    }

    // ------------------------------------------------------------------ le mettre a l'eau, le demonter

    /** Met un voilier a l'eau devant ce joueur, la ou il tient ; "null" si la place manque. */
    static ShipEntity launch(ServerLevel level, Player player, double surface) {
        ShipEntity ship = new ShipEntity(OnePieceMod.SHIP.get(), level);
        double a = Math.toRadians(player.getYRot()), wayX = -Math.sin(a), wayZ = Math.cos(a);
        // de preference en travers, l'echelle du bon cote
        for (int turn : new int[]{90, 0, 60, 120, -90, 180}) {
            double b = Math.toRadians(turn), room = Math.abs(Math.cos(b)) * 10 + Math.abs(Math.sin(b)) * 3.6 + 1.2;
            for (double far = room; far < room + 15; far += 1.5) {
                double x = player.getX() + wayX * far, z = player.getZ() + wayZ * far;
                ship.setPos(x, surface - ShipPlan.DRAFT, z);
                ship.setYRot(Mth.wrapDegrees(player.getYRot() + turn));
                if (!ship.ready(x, z)) continue;
                int wet = 0;
                for (double[] p : FLOATS) {
                    Vec3 at = ship.toWorld(p[0], 0, p[1]);
                    if (Math.abs(surface(level, at.x, surface - 0.1, at.z) - surface) < 0.3) wet++;
                }
                if (wet < FLOATS.length || ship.hits(x, ship.getY(), z, ship.getYRot(), false) > 0) continue;
                ship.yRotO = ship.getYRot();
                ship.entityData.set(HEADING, ship.getYRot());
                level.addFreshEntity(ship);
                ship.play(SoundEvents.GENERIC_SPLASH, 1.5F, 0.6F);
                ShipLog.of(level.getServer()).write(ship);
                return ship;
            }
        }
        return null;
    }

    private void strike(ServerPlayer player) {
        damage += (float) (player.isCreative() ? 45 : Math.max(1, player.getAttributeValue(Attributes.ATTACK_DAMAGE)) * 10 * player.getAttackStrengthScale(0.5F));
        player.resetAttackStrengthTicker();
        Vec3 at = player.getEyePosition().add(player.getLookAngle().scale(2));
        ((ServerLevel) level()).sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SPRUCE_PLANKS.defaultBlockState()), at.x, at.y, at.z, 12, 0.2, 0.2, 0.2, 0.05);
        play(SoundEvents.WOOD_HIT, 1.2F, 0.7F);
        if (damage < SOLID) return;
        play(SoundEvents.WOOD_BREAK, 2, 0.6F);
        for (int i = 0; i < 60; i++) {
            Vec3 p = toWorld(random.nextDouble() * 5 - 2.5, random.nextDouble() * 5, random.nextDouble() * 15 - 7);
            ((ServerLevel) level()).sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SPRUCE_PLANKS.defaultBlockState()), p.x, p.y, p.z, 6, 0.4, 0.4, 0.4, 0.1);
        }
        if (!player.isCreative()) spawnAtLocation(new ItemStack(OnePieceMod.SHIP_ITEM.get()), 1);
        remove(RemovalReason.KILLED);
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && !isRemoved() && reason.shouldDestroy()) {
            for (Container chest : chests) Containers.dropContents(level(), this, chest);
            if (level().getServer() != null) ShipLog.of(level().getServer()).erase(getUUID());
        }
        super.remove(reason);
    }

    private void play(SoundEvent sound, float volume, float pitch) { level().playSound(null, getX(), getY() + 3, getZ(), sound, net.minecraft.sounds.SoundSource.NEUTRAL, volume, pitch); }

    // ------------------------------------------------------------------ ce que le jeu attend d'une entite

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(HEADING, 0F).define(SPEED, 0F).define(TURN, 0F).define(RUDDER, 0F).define(SAILS, false).define(OPEN, 0).define(PILOT, 0)
                .define(SLEEP_A, 0).define(SLEEP_B, 0).define(SLEEP_C, 0);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        entityData.set(HEADING, getYRot());
        entityData.set(OPEN, tag.getInt("Ouvert") & (ShipPlan.DOOR | ShipPlan.HATCH));
        ListTag list = tag.getList("Coffres", Tag.TAG_COMPOUND);
        for (int i = 0; i < chests.length && i < list.size(); i++) ContainerHelper.loadAllItems(list.getCompound(i), chests[i].getItems(), registryAccess());
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        tag.putInt("Ouvert", open() & (ShipPlan.DOOR | ShipPlan.HATCH));
        ListTag list = new ListTag();
        for (Chest chest : chests) list.add(ContainerHelper.saveAllItems(new CompoundTag(), chest.getItems(), registryAccess()));
        tag.put("Coffres", list);
    }

    @Override
    public void onAddedToLevel() {
        super.onAddedToLevel();
        ShipDeck.join(this);
    }

    @Override
    public void onRemovedFromLevel() {
        super.onRemovedFromLevel();
        ShipDeck.leave(this);
    }

    /** Il n'est abime que par celui qui le demonte. */
    @Override
    public boolean hurt(DamageSource source, float amount) { return false; }

    /** On ne le vise pas en entier : ShipPlan.look sait ce qu'on regarde a bord. */
    @Override
    public boolean isPickable() { return false; }

    @Override
    public boolean isPushable() { return false; }

    @Override
    public boolean isPushedByFluid() { return false; }

    @Override
    public void push(double x, double y, double z) { }

    @Override
    public PushReaction getPistonPushReaction() { return PushReaction.IGNORE; }

    @Override
    protected boolean canRide(Entity vehicle) { return false; }

    @Override
    public AABB getBoundingBoxForCulling() { return new AABB(getX() - 12.5, getY() - 1, getZ() - 12.5, getX() + 12.5, getY() + 17, getZ() + 12.5); }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 300 * 300; }
}
