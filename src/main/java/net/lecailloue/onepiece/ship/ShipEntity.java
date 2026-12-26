package net.lecailloue.onepiece.ship;

import java.util.Comparator;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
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
import net.minecraft.server.level.TicketType;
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
import net.minecraft.world.level.ChunkPos;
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
 * Un bateau ou l'on marche : le voilier d'aventure, le grand navire et les autres, selon son plan ({@link ShipPlan}). Le serveur le fait naviguer ; chaque client le fait glisser jusqu'a sa place, une
 * fois que tout le monde a bouge ({@link #glide}), et emporte alors ceux qui sont a bord.
 */
public class ShipEntity extends Entity {
    /** Les touches de la barre. */
    public static final int AHEAD = 1, BACK = 2, LEFT = 4, RIGHT = 8;
    private static final EntityDataAccessor<Float> HEADING = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> SPEED = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> TURN = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> RUDDER = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> SAILS = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> OPEN = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> PILOT = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    /** Quelle barre tient le pilote. */
    private static final EntityDataAccessor<Integer> WHEEL = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    /** Les coffres ouverts, un bit chacun. */
    private static final EntityDataAccessor<Long> LIDS_A = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Long> LIDS_B = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.LONG);
    /** Combien de fois ses pinces ont claque. */
    private static final EntityDataAccessor<Integer> CLAPS = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);
    /** Qui dort dans chaque couchette ("qui" : un numero d'entite, ou 0). */
    private static final EntityDataAccessor<CompoundTag> BUNKS = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.COMPOUND_TAG);
    /** Ce que montrent ses vitrines ("0" a "4"). */
    private static final EntityDataAccessor<CompoundTag> RELICS = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.COMPOUND_TAG);
    static final int CASES = 5;
    /** Ses ameliorations, quatre bits chacune (voir ShipRefit). */
    private static final EntityDataAccessor<Integer> REFIT = SynchedEntityData.defineId(ShipEntity.class, EntityDataSerializers.INT);

    public final ShipPlan plan;
    /** Ses coffres, crees quand on les ouvre. */
    private final Chest[] chests;
    final ShipGear gear;
    /** Les betes et les objets a bord (cote serveur). */
    final Set<Entity> riders = new HashSet<>();
    /** Ceux a qui l'on redit leur place, et jusqu'a quand. */
    private final java.util.Map<java.util.UUID, Integer> late = new java.util.HashMap<>();
    private double speed, fall;
    private float rudder, damage;
    private int keys, heard, idle, bumps, dull;
    /** Echoue, il a replie ses voiles : il faut relacher la touche avant de les hisser de nouveau. */
    private boolean jammed;
    /** Pour les essais : des touches que personne ne tient. */
    int ghost;
    /** Et la plus grande allure qu'il ait prise. */
    double most;
    /** Cote client : ou le serveur dit qu'il est. */
    private Vec3 goal;
    private float known = Float.NaN;
    private double cos, sin;
    private final ItemStack[] relics = {ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY};

    public ShipEntity(EntityType<? extends ShipEntity> type, Level level, String kind) {
        super(type, level);
        plan = ShipPlan.of(kind);
        chests = new Chest[plan.chests.length];
        gear = new ShipGear(this);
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
    public boolean close(Entity e) { return close(e.getX(), e.getY(), e.getZ(), plan.reach + 5); }

    private boolean close(double x, double y, double z, double far) {
        double dx = x - getX(), dy = y - getY(), dz = z - getZ();
        return dx * dx + dz * dz < far * far && dy > -4 && dy < plan.top + 6;
    }

    /** Pour un joueur a bord : son ordinateur se fige parfois une seconde ou deux, et le bateau file jusqu'a cinquante blocs par seconde. */
    boolean holds(double x, double y, double z) { return close(x, y, z, plan.reach + 5 + 40 * Math.abs(speed)); }

    private boolean holds(Entity e) { return holds(e.getX(), e.getY(), e.getZ()); }

    // ------------------------------------------------------------------ ce que tout le monde voit

    public int open() { return entityData.get(OPEN); }

    public boolean sails() { return entityData.get(SAILS); }

    /** La vitesse le long de la quille, en blocs par tick ; negative a reculons. */
    public float pace() { return entityData.get(SPEED); }

    public float turning() { return entityData.get(TURN); }

    /** La roue : -1 a gauche toute, 1 a droite toute. */
    public float rudder() { return entityData.get(RUDDER); }

    public int pilot() { return entityData.get(PILOT); }

    /** La barre que tient le pilote : sa boite a cliquer, puis sa place (voir ShipPlan.helms). */
    public double[] helm() { return plan.helms[Mth.clamp(entityData.get(WHEEL), 0, plan.helms.length - 1)]; }

    /** Ce coffre est-il ouvert ? */
    public boolean lid(int i) { return (entityData.get(i < 64 ? LIDS_A : LIDS_B) >>> (i & 63) & 1) != 0; }

    private void lid(int i, boolean open) {
        EntityDataAccessor<Long> lids = i < 64 ? LIDS_A : LIDS_B;
        long bit = 1L << (i & 63);
        entityData.set(lids, open ? entityData.get(lids) | bit : entityData.get(lids) & ~bit);
    }

    /** Qui dort la : un numero d'entite, ou 0. */
    private int sleeper(int berth) {
        int[] who = entityData.get(BUNKS).getIntArray("qui");
        return berth < who.length ? who[berth] : 0;
    }

    private void bed(int berth, int who) {
        int[] all = java.util.Arrays.copyOf(entityData.get(BUNKS).getIntArray("qui"), plan.berths.length);
        all[berth] = who;
        CompoundTag tag = new CompoundTag();
        tag.putIntArray("qui", all);
        entityData.set(BUNKS, tag);
    }

    /** La couchette ou dort ce joueur, ou -1. */
    public int berth(Entity who) {
        int[] all = entityData.get(BUNKS).getIntArray("qui");
        for (int i = 0; i < all.length; i++) if (all[i] == who.getId()) return i;
        return -1;
    }

    /** Une porte (son numero), ou l'etat d'un engin (ShipGear.TERRACE et les suivants). */
    void state(int i, boolean open) { entityData.set(OPEN, open ? open() | 1 << i : open() & ~(1 << i)); }

    public boolean state(int i) { return (open() >> i & 1) != 0; }

    /** L'objet expose dans cette vitrine (de 0 a 4). */
    public ItemStack relic(int i) { return i < CASES ? relics[i] : ItemStack.EMPTY; }

    void relic(int i, ItemStack stack) {
        CompoundTag all = entityData.get(RELICS).copy();
        if (stack.isEmpty()) all.remove("" + i);
        else all.put("" + i, stack.save(registryAccess()));
        entityData.set(RELICS, all);
        relics[i] = stack;
    }

    private void unwrap() { for (int i = 0; i < CASES; i++) relics[i] = ItemStack.parseOptional(registryAccess(), entityData.get(RELICS).getCompound("" + i)); }

    public int claps() { return entityData.get(CLAPS); }

    /** Le niveau de ses voiles ou de ses coffres (ShipRefit.SPEED ou HOLD). */
    public int refit(int what) { return Math.min(entityData.get(REFIT) >> 4 * what & 15, ShipRefit.max(what)); }

    void refit(int what, int level) { entityData.set(REFIT, entityData.get(REFIT) & ~(15 << 4 * what) | Mth.clamp(level, 0, ShipRefit.max(what)) << 4 * what); }

    /** Son allure toutes voiles dehors, avec les voiles qu'il a. */
    public double cruise() { return ShipRefit.cruise(plan, refit(ShipRefit.SPEED)); }

    void clap() { entityData.set(CLAPS, claps() + 1); }

    /** Range dans les coffres du bord ; rend ce qui n'y tient pas. */
    ItemStack store(ItemStack stack) {
        ItemStack left = stack.copy();
        for (int i = 0; i < chests.length && !left.isEmpty(); i++) left = chest(i).addItem(left);
        return left;
    }

    Chest chest(int i) {
        if (chests[i] == null) chests[i] = new Chest(i);
        return chests[i];
    }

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
        welcome();
        gear.tick();
        sail();
    }

    private ServerPlayer helmsman() {
        int id = pilot();
        if (id == 0) return null;
        ServerPlayer player = level().getEntity(id) instanceof ServerPlayer p ? p : null;
        if (player != null && player.isAlive() && !player.isSleeping() && tickCount - heard < ShipDeck.FROZEN && holds(player)) {
            // fige, il ne tourne plus la roue : le bateau va droit
            if (tickCount - heard > 30) keys &= ~(LEFT | RIGHT);
            return player;
        }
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
        boolean moored = state(ShipGear.ANCHOR);
        if (moored && sails()) hoist(false);
        if ((held & AHEAD) == 0) jammed = false;
        else if (moored && !jammed) {
            jammed = true;
            if (helmsman != null) helmsman.displayClientMessage(Component.translatable("onepiecemod.bateau.ancre_au_fond"), true);
        } else if (!sails() && !jammed) hoist(true);
        if ((held & BACK) != 0 && sails()) hoist(false);
        if (speed == 0 && rudder == 0 && held == 0 && !sails() && fall == 0 && !gear.dashing() && (dull = (dull + 1) % 10) != 0) return;

        double water = waterline();
        boolean afloat = !Double.isNaN(water);
        double goal = !afloat || moored ? 0 : sails() ? cruise() * lead() : (held & BACK) != 0 ? -plan.astern : 0;
        // l'Espadon qui charge : vingt-cinq blocs par seconde, le temps d'un elan, et davantage avec de meilleures voiles
        boolean dash = afloat && !moored && gear.dashing();
        if (dash) goal = 1.25 * cruise() / plan.cruise * lead();
        if (goal > 0 && tickCount % 10 == 0) scout();
        // les derniers noeuds ne trainent pas : il atteint pour de bon sa pleine vitesse
        speed = goal > speed ? Math.min(goal, speed + Math.max((goal - speed) * (dash ? 0.2 : plan.surge), 0.006)) : speed + (goal - speed) * plan.surge * 1.8;
        if (goal == 0 && Math.abs(speed) < 0.006) speed = 0;
        rudder += (((held & RIGHT) != 0 ? 1 : 0) - ((held & LEFT) != 0 ? 1 : 0) - rudder) * 0.16F;
        if (Math.abs(rudder) < 0.01F) rudder = 0;
        if (Math.abs(rudder - rudder()) > 0.01F || rudder == 0) entityData.set(RUDDER, rudder);
        float turn = afloat && !moored ? rudder * (float) (plan.pivot + plan.swing * Math.min(1, Math.abs(speed) / 0.6)) : 0;
        double up = afloat ? Mth.clamp((water - plan.draft - getY()) * 0.2, -0.12, 0.12) : (fall = Math.max(-0.7, fall - 0.03));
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
            speed *= 0.6;
            publish(0, 0);
            return;
        }
        int now = hits(getX(), getY(), getZ(), getYRot(), false);
        // lance, il avance en deux fois : il ne saute par-dessus rien
        int parts = Math.abs(speed) > 1.3 ? 2 : 1;
        boolean free = true;
        for (int i = 1; i <= parts && free; i++) {
            free = to(dx / parts, up / parts, dz / parts, turn / parts, now) || to(dx / parts, up / parts, dz / parts, 0, now);
            if (free && i < parts) hits(getX(), getY(), getZ(), getYRot(), true);
        }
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
        most = Math.max(most, gone);
        publish(Math.abs(gone) < 1.0E-4 ? 0 : (float) gone, Mth.wrapDegrees(getYRot() - before));
        if (tickCount % 20 == 0 || speed == 0) ShipLog.of(level().getServer()).write(this);
        if (gone != 0 || getYRot() != before) {
            ShipDeck.haul(this);
            crew();
        }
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
        // plus il est rapide, plus il regarde loin
        double a = Math.toRadians(getYRot()), eager = Math.max(1, cruise() / 1.25);
        for (int far = 32, more = (int) plan.fore - 12; far <= 96 * eager; far += 16) {
            if (!charted(getX() - Math.sin(a) * (far + more), getZ() + Math.cos(a) * (far + more))) return Math.max(0.12, (far - 32) / (80.0 * eager));
        }
        return 1;
    }

    private static final TicketType<ChunkPos> SEA = TicketType.create("onepiecemod_bateau", Comparator.comparingLong(ChunkPos::toLong), 60);

    /** Fait preparer la mer loin devant l'etrave : a pleine vitesse, la distance de rendu de ses passagers n'y suffit pas toujours. */
    private void scout() {
        double a = Math.toRadians(getYRot()), wayX = -Math.sin(a), wayZ = Math.cos(a);
        for (int far = 16, last = (int) (208 * Math.max(1, cruise() / 1.25)); far <= last; far += 16) for (int side = -16; side <= 16; side += 32) {
            ChunkPos at = new ChunkPos(Mth.floor(getX() + wayX * far + wayZ * side) >> 4, Mth.floor(getZ() + wayZ * far - wayX * side) >> 4);
            ((ServerLevel) level()).getChunkSource().addRegionTicket(SEA, at, 1, at);
        }
    }

    /** Ce coin de mer est-il pret pour de bon, et pas seulement demande ? */
    private boolean charted(double x, double z) { return ((ServerLevel) level()).getChunkSource().getChunkNow(Mth.floor(x) >> 4, Mth.floor(z) >> 4) != null; }

    private boolean ready(double x, double z) {
        for (int i = -1; i <= 1; i += 2) for (int k = -1; k <= 1; k += 2) if (!charted(x + plan.reach * i, z + plan.reach * k)) return false;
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
        for (double[] p : plan.skin) {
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
            } else if (smash && plan.draft > 1 && weed(state)) {
                // sa quille est profonde : elle coupe les algues, qui sinon pousseraient dans la cale
                level().setBlock(at.immutable(), Blocks.WATER.defaultBlockState(), 2 | 16);
                last = Long.MIN_VALUE;
            }
            if (!level().getWorldBorder().isWithinBounds(wx, wz)) n++;
            for (ShipEntity other : fleet) {
                if (other == this || other.level() != level() || other.distanceToSqr(x, y, z) > Mth.square(plan.reach + other.plan.reach + 2)) continue;
                Vec3 l = other.toLocal(new Vec3(wx, wy, wz));
                if (other.plan.aboard(l.x, Math.max(0.5, l.y), l.z) && l.y > -0.5) n++;
            }
        }
        return n;
    }

    /** Une plante de mer, qu'on traverse. */
    private static boolean weed(BlockState state) { return !state.isAir() && !state.is(Blocks.WATER) && !state.is(Blocks.BUBBLE_COLUMN) && state.getFluidState().is(FluidTags.WATER); }

    /** On vient de le poser la : ce qui nageait a cet endroit se retrouve a cote de la coque, et les algues sont coupees. */
    private void clear() {
        for (Entity e : level().getEntities(this, getBoundingBoxForCulling(), e -> !(e instanceof ShipEntity) && !e.isPassenger() && !e.isSpectator())) {
            Vec3 at = toLocal(e.position());
            if (at.y > plan.draft + 1 || !plan.aboard(at.x, Math.max(0.5, at.y), at.z)) continue;
            Vec3 to = toWorld((at.x >= 0 ? 1 : -1) * (plan.beam + 1 + e.getBbWidth() / 2), at.y, at.z);
            e.teleportTo(to.x, to.y, to.z);
        }
        if (plan.draft < 1) return;
        int r = (int) Math.ceil(plan.reach);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        for (int x = -r; x <= r; x++) {
            for (int z = -r; z <= r; z++) {
                for (int y = 0; y <= plan.draft; y++) {
                    at.set(Mth.floor(getX()) + x, Mth.floor(getY()) + y, Mth.floor(getZ()) + z);
                    Vec3 l = toLocal(Vec3.atCenterOf(at));
                    if (plan.aboard(l.x, Math.max(0.5, l.y), l.z) && weed(level().getBlockState(at)) && level().getBlockState(at).getCollisionShape(level(), at).isEmpty())
                        level().setBlock(at.immutable(), Blocks.WATER.defaultBlockState(), 2 | 16);
                }
            }
        }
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
        for (double[] p : plan.floats) {
            Vec3 at = toWorld(p[0], 0, p[1]);
            double level = surface(level(), at.x, getY() + plan.draft, at.z);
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
            if (e.isRemoved() || e.level() != level() || e.isPassenger() || !plan.aboard(at.x, at.y, at.z)) {
                it.remove();
                continue;
            }
            e.setPos(toWorld(at));
            e.setYRot(e.getYRot() + spun);
            e.setYHeadRot(e.getYHeadRot() + spun);
            e.setYBodyRot(e.getYRot());
        }
        AABB around = new AABB(getX() - plan.reach, getY() - 1, getZ() - plan.reach, getX() + plan.reach, getY() + plan.deck + 3, getZ() + plan.reach);
        for (Entity e : level().getEntities(this, around, e -> !(e instanceof Player) && !(e instanceof ShipEntity) && !e.noPhysics && !e.isPassenger()
                && !(e.getControllingPassenger() instanceof Player) && e.getBbWidth() < 2 && !riders.contains(e))) {
            Vec3 pushed = shove(e, was, before);
            if (pushed != null) e.setPos(pushed);
        }
    }

    /** Ou la coque pousse quelqu'un qui n'est pas a bord, ou "null" si elle ne le touche pas. */
    public Vec3 shove(Entity e, Vec3 was, float before) {
        Vec3 from = toLocal(was, before, e.position()), to = toLocal(e.position());
        if (Math.abs(to.x) > plan.beam + 2 || to.z < -plan.fore - 2 || to.z > plan.aft + 2) return null;
        ShipPlan.Step step = ShipDeck.tool();
        double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
        plan.move(from.x, from.y, from.z, e.getBbWidth() / 2, e.getBbHeight(), dx, dy, dz, 0, false, open(), step);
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
        if (RELICS.equals(key) && level().isClientSide) unwrap();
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
        double far = dx * dx + dy * dy + dz * dz, k = far > Mth.square(12 + 8 * Math.abs(pace)) || far < 1.0E-6 && pace == 0 ? 1 : 0.2;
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
        if (player.level() != level() || !holds(player) || !plan.around(step.x(), step.y(), step.z()) && step.feet() != 2) {
            ShipDeck.rise(player);
            return;
        }
        ShipDeck.sit(player, this, step.x(), step.y(), step.z(), (step.feet() & 1) != 0, (step.feet() & 2) != 0);
        double[] at = awaited(player);
        if (at != null && Math.abs(step.x() - at[0]) < 1.5 && Math.abs(step.y() - at[1]) < 0.9 && Math.abs(step.z() - at[2]) < 1.5) settled(player);
    }

    public void use(ServerPlayer player, int zone) {
        if (player.isSpectator() || !player.isAlive() || player.isSleeping() || !holds(player)) return;
        if (zone == ShipPlan.STRIKE) strike(player);
        else if (zone == ShipPlan.SNAP) gear.snap(player);
        else if (zone >= ShipPlan.GEAR && zone < ShipPlan.GEAR + plan.gears.length) gear.use(player, zone - ShipPlan.GEAR);
        else if (zone >= ShipPlan.BOARD && zone < ShipPlan.BOARD + plan.gangways.length) {
            double[] at = plan.gangways[zone - ShipPlan.BOARD];
            put(player, at[0], at[1], at[2]);
        } else if (zone >= ShipPlan.HELM && zone < ShipPlan.HELM + plan.helms.length) {
            ServerPlayer other = helmsman();
            if (other != null && other != player) player.displayClientMessage(Component.translatable("onepiecemod.voilier.barre_prise", other.getDisplayName()), true);
            else {
                keys = 0;
                heard = tickCount;
                entityData.set(WHEEL, zone - ShipPlan.HELM);
                entityData.set(PILOT, player.getId());
            }
        } else if (zone >= ShipPlan.DOOR && zone < ShipPlan.DOOR + plan.doors.length) {
            int i = zone - ShipPlan.DOOR;
            boolean open = !state(i), hatch = plan.doorNames[i].equals("hatch");
            state(i, open);
            double[] d = plan.doors[i];
            sound(hatch ? open ? SoundEvents.WOODEN_TRAPDOOR_OPEN : SoundEvents.WOODEN_TRAPDOOR_CLOSE : open ? SoundEvents.WOODEN_DOOR_OPEN : SoundEvents.WOODEN_DOOR_CLOSE,
                    toWorld((d[0] + d[3]) / 2, (d[1] + d[4]) / 2, (d[2] + d[5]) / 2), 1);
        } else if (zone >= ShipPlan.CHEST && zone < ShipPlan.CHEST + plan.chests.length) {
            Chest chest = chest(zone - ShipPlan.CHEST);
            player.openMenu(new SimpleMenuProvider((id, inventory, who) -> ShipRefit.menu(refit(ShipRefit.HOLD), id, inventory, chest), Component.translatable("onepiecemod.voilier.coffre", chest.index + 1)));
            player.awardStat(Stats.OPEN_CHEST);
        } else if (zone >= ShipPlan.BERTH && zone < ShipPlan.BERTH + plan.berths.length) sleep(player, zone - ShipPlan.BERTH);
    }

    private void sound(SoundEvent sound, Vec3 at, float volume) {
        level().playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.BLOCKS, volume, 0.9F + random.nextFloat() * 0.1F);
    }

    /** Un coffre du bord : vingt-sept cases, ou jusqu'a cinquante-quatre une fois agrandi, sauvees avec le bateau. */
    public final class Chest extends SimpleContainer {
        final int index;
        private int users;

        Chest(int index) {
            super(ShipRefit.room(ShipRefit.max(ShipRefit.HOLD)));
            this.index = index;
        }

        /** Range ce qui tient dans les cases qu'il a aujourd'hui : d'abord avec ses pareils, puis dans une case vide. */
        @Override
        public ItemStack addItem(ItemStack stack) {
            ItemStack left = stack.copy();
            for (int pass = 0; pass < 2; pass++) for (int i = 0; i < ShipRefit.room(refit(ShipRefit.HOLD)) && !left.isEmpty(); i++) {
                ItemStack there = getItem(i);
                if (pass == 0 ? !ItemStack.isSameItemSameComponents(there, left) : !there.isEmpty()) continue;
                int more = Math.min(left.getCount(), getMaxStackSize(left) - there.getCount());
                if (more <= 0) continue;
                if (there.isEmpty()) setItem(i, left.split(more));
                else {
                    there.grow(more);
                    left.shrink(more);
                    setChanged();
                }
            }
            return left;
        }

        private Vec3 middle() {
            double[] z = plan.chests[index];
            return toWorld((z[0] + z[3]) / 2, (z[1] + z[4]) / 2, (z[2] + z[5]) / 2);
        }

        @Override
        public boolean stillValid(Player player) { return !isRemoved() && player.level() == level() && player.distanceToSqr(middle()) < 144; }

        @Override
        public void startOpen(Player player) {
            if (player.isSpectator() || users++ > 0) return;
            lid(index, true);
            sound(SoundEvents.CHEST_OPEN, middle(), 0.5F);
        }

        @Override
        public void stopOpen(Player player) {
            if (player.isSpectator() || users == 0 || --users > 0) return;
            lid(index, false);
            sound(SoundEvents.CHEST_CLOSE, middle(), 0.5F);
        }
    }

    private void sleep(ServerPlayer player, int berth) {
        String home = getUUID() + " " + berth;
        if (!home.equals(player.getData(OnePieceMod.SHIP_BED))) {
            player.setData(OnePieceMod.SHIP_BED, home);
            player.sendSystemMessage(Component.translatable("onepiecemod.voilier.renaitre"));
        }
        if (level().getEntity(sleeper(berth)) instanceof Player other && other.isSleeping()) {
            player.displayClientMessage(Component.translatable("block.minecraft.bed.occupied"), true);
            return;
        }
        if (level().isDay()) {
            player.displayClientMessage(Player.BedSleepingProblem.NOT_POSSIBLE_NOW.getMessage(), true);
            return;
        }
        Vec3 at = toWorld(plan.sleepers[berth][0], plan.sleepers[berth][1], plan.sleepers[berth][2]);
        if (!player.isCreative() && !level().getEntitiesOfClass(Monster.class, new AABB(at, at).inflate(8, 5, 8), monster -> monster.isPreventingPlayerRest(player)).isEmpty()) {
            player.displayClientMessage(Player.BedSleepingProblem.NOT_SAFE.getMessage(), true);
            return;
        }
        if (pilot() == player.getId()) entityData.set(PILOT, 0);
        bed(berth, player.getId());
        player.startSleeping(BlockPos.containing(at));
        player.setPos(at);
        player.awardStat(Stats.SLEEP_IN_BED);
        ((ServerLevel) level()).updateSleepingPlayerList();
    }

    /** Les dormeurs suivent le bateau ; celui qui se reveille se releve au pied de sa couchette. */
    private void bunks() {
        if (entityData.get(BUNKS).isEmpty()) return;
        for (int i = 0; i < plan.berths.length; i++) {
            int id = sleeper(i);
            if (id == 0) continue;
            double[] at = plan.sleepers[i];
            if (!(level().getEntity(id) instanceof ServerPlayer player)) bed(i, 0);
            else if (player.isSleeping()) {
                player.setPos(toWorld(at[0], at[1], at[2]));
                ShipDeck.sit(player, this, at[0], at[1], at[2], false, false);
            } else {
                bed(i, 0);
                if (player.isAlive()) put(player, at[6], at[7], at[8]);
            }
        }
    }

    /** Range un joueur a cet endroit du bateau. */
    public void put(ServerPlayer player, double x, double y, double z) {
        player.setPos(toWorld(x, y, z));
        PacketDistributor.sendToPlayer(player, new ShipNet.Place(getId(), (float) x, (float) y, (float) z));
    }

    /** Un joueur qui etait a bord en quittant la partie, ou qui renait dans sa couchette, retrouve sa place des qu'il voit le bateau. */
    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        double[] at = awaited(player);
        if (at != null) put(player, at[0], at[1], at[2]);
    }

    /** La place ou ce joueur doit se retrouver sur ce bateau, ou "null". */
    private double[] awaited(Player player) {
        String place = player.getData(OnePieceMod.SHIP_PLACE);
        if (place.isEmpty() || !place.startsWith(getStringUUID())) return null;
        String[] w = place.split(" ");
        return w.length != 4 ? null : new double[]{Double.parseDouble(w[1]), Double.parseDouble(w[2]), Double.parseDouble(w[3])};
    }

    /** Le bateau peut s'effacer et revenir pendant que le joueur arrive : on lui redit sa place tant qu'il n'y est pas. */
    private void welcome() {
        if (tickCount % 5 != 0) return;
        for (Player who : level().players()) {
            double[] at = awaited(who);
            if (at == null || !(who instanceof ServerPlayer player) || !player.isAlive()) continue;
            if (tickCount > late.computeIfAbsent(player.getUUID(), id -> tickCount + 200)) settled(player);
            else put(player, at[0], at[1], at[2]);
        }
    }

    private void settled(Player player) {
        late.remove(player.getUUID());
        player.setData(OnePieceMod.SHIP_PLACE, "");
    }

    // ------------------------------------------------------------------ le mettre a l'eau, le demonter

    /** Met un voilier a l'eau devant ce joueur, la ou il tient ; "null" si la place manque. */
    static ShipEntity launch(EntityType<ShipEntity> type, ServerLevel level, Player player, double surface) {
        ShipEntity ship = type.create(level);
        ShipPlan plan = ship.plan;
        double a = Math.toRadians(player.getYRot()), wayX = -Math.sin(a), wayZ = Math.cos(a);
        // de preference en travers, l'echelle du bon cote
        for (int turn : new int[]{90, 0, 60, 120, -90, 180}) {
            double b = Math.toRadians(turn), room = Math.abs(Math.cos(b)) * (plan.reach + 0.5) + Math.abs(Math.sin(b)) * (plan.beam + 0.6) + 1.2;
            for (double far = room; far < room + 8 + plan.reach * 0.6; far += 1.5) {
                double x = player.getX() + wayX * far, z = player.getZ() + wayZ * far;
                ship.setPos(x, surface - plan.draft, z);
                ship.setYRot(Mth.wrapDegrees(player.getYRot() + turn));
                if (!ship.ready(x, z)) continue;
                int wet = 0;
                for (double[] p : plan.floats) {
                    Vec3 at = ship.toWorld(p[0], 0, p[1]);
                    if (Math.abs(surface(level, at.x, surface - 0.1, at.z) - surface) < 0.3) wet++;
                }
                if (wet < plan.floats.length || ship.hits(x, ship.getY(), z, ship.getYRot(), false) > 0) continue;
                ship.yRotO = ship.getYRot();
                ship.entityData.set(HEADING, ship.getYRot());
                level.addFreshEntity(ship);
                ship.clear();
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
        if (damage < Math.min(300, 120 + (plan.reach - 12.2) * 8)) return;
        play(SoundEvents.WOOD_BREAK, 2, 0.6F);
        for (int i = 0; i < 60; i++) {
            Vec3 p = toWorld((random.nextDouble() * 1.6 - 0.8) * plan.beam, random.nextDouble() * (plan.deck + 2), (random.nextDouble() * 1.6 - 0.8) * plan.aft);
            ((ServerLevel) level()).sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SPRUCE_PLANKS.defaultBlockState()), p.x, p.y, p.z, 6, 0.4, 0.4, 0.4, 0.1);
        }
        if (!player.isCreative()) spawnAtLocation(ShipRefit.pack(this, new ItemStack(BuiltInRegistries.ITEM.get(OnePieceMod.id(plan.name)))), (float) plan.draft);
        remove(RemovalReason.KILLED);
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && !isRemoved() && reason.shouldDestroy()) {
            for (Container chest : chests) if (chest != null) Containers.dropContents(level(), BlockPos.containing(getX(), getY() + plan.draft, getZ()), chest);
            gear.drop();
            if (level().getServer() != null) ShipLog.of(level().getServer()).erase(getUUID());
        }
        super.remove(reason);
    }

    private void play(SoundEvent sound, float volume, float pitch) { level().playSound(null, getX(), getY() + 3, getZ(), sound, net.minecraft.sounds.SoundSource.NEUTRAL, volume, pitch); }

    // ------------------------------------------------------------------ ce que le jeu attend d'une entite

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(HEADING, 0F).define(SPEED, 0F).define(TURN, 0F).define(RUDDER, 0F).define(SAILS, false).define(OPEN, 0).define(PILOT, 0)
                .define(WHEEL, 0).define(LIDS_A, 0L).define(LIDS_B, 0L).define(CLAPS, 0).define(BUNKS, new CompoundTag()).define(RELICS, new CompoundTag()).define(REFIT, 0);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        entityData.set(HEADING, getYRot());
        entityData.set(OPEN, tag.getInt("Ouvert") & ((1 << plan.doors.length) - 1 | ShipGear.KEPT));
        gear.load(tag);
        ShipRefit.read(tag, this);
        entityData.set(RELICS, tag.getCompound("Vitrines"));
        unwrap();
        ListTag list = tag.getList("Coffres", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            // "N" : le numero du coffre ; les premiers voiliers les rangeaient tous dans l'ordre
            int n = list.getCompound(i).contains("N") ? list.getCompound(i).getInt("N") : i;
            if (n >= 0 && n < chests.length) ContainerHelper.loadAllItems(list.getCompound(i), chest(n).getItems(), registryAccess());
        }
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        tag.putInt("Ouvert", open());
        gear.save(tag);
        ShipRefit.write(tag, this);
        if (!entityData.get(RELICS).isEmpty()) tag.put("Vitrines", entityData.get(RELICS));
        ListTag list = new ListTag();
        for (Chest chest : chests) {
            if (chest == null || chest.isEmpty()) continue;
            CompoundTag one = ContainerHelper.saveAllItems(new CompoundTag(), chest.getItems(), registryAccess());
            one.putInt("N", chest.index);
            list.add(one);
        }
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
        // personne aux alentours, le jeu le met de cote : le registre retient l'endroit exact
        if (!level().isClientSide && getRemovalReason() == RemovalReason.UNLOADED_TO_CHUNK && level().getServer() != null) ShipLog.of(level().getServer()).write(this);
        ShipDeck.leave(this);
    }

    /** Cache dans la brume, on ne le voit que de pres, ou d'a bord. */
    @Override
    public boolean broadcastToPlayer(ServerPlayer player) {
        return !state(ShipGear.CLOAK) || ShipDeck.of(player) == this || player.distanceToSqr(this) < Mth.square(plan.reach + 24) || awaited(player) != null;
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
    public AABB getBoundingBoxForCulling() { return new AABB(getX() - plan.reach - 1, getY() - 1, getZ() - plan.reach - 1, getX() + plan.reach + 1, getY() + plan.top + 5, getZ() + plan.reach + 1); }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 400 * 400; }
}
