package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetTimePacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.item.ItemTossEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Le fruit de la Lune (divin) : plus fort la nuit, une epee en croissant de lune et des techniques qui ne marchent que
 * la nuit. Chaque technique remplit un peu la lune ; pleine, elle devient rouge sang.
 */
public class LunaEntity extends PowerEntity {
    public enum Kind { RIFT, SLASH, GIANT, TRAIL, BLADES, RAIN, DASH, MOON, BLOOD }

    // durees en ticks, partagees avec le dessin
    public static final int RIFT_TIME = 120, GROW_TIME = 200, BLADE_TIME = 22, RAIN_TIME = 50, DASH_TIME = 20, TRAIL_TIME = 14;
    public static final int FALL_RISE = 15, FALL_DROP_FROM = 20, FALL_IMPACT = 52, FALL_TIME = 100;
    public static final int BLOOD_RISE = 20, BLOOD_MARK = 26, BLOOD_KILL = 132, BLOOD_TIME = 196;
    /** Au-dela du rayon, les bords du cratere remontent en pente sur quelques blocs. */
    private static final int SLOPE = 9;
    public static final double SLASH_RANGE = 64, BLADE_RANGE = 20, CRATER = 30, PIERCE_RANGE = 30, BLOOD_RADIUS = 100;
    /** La lune qui tombe : hauteur de depart au-dessus du point d'impact, et son rayon. */
    public static final float MOON_HEIGHT = 95, FALL_MOON_RADIUS = 14;
    public static final int FULL = 7;

    private static final ResourceLocation NIGHT_DAMAGE = OnePieceMod.id("moon_damage"), NIGHT_SPEED = OnePieceMod.id("moon_speed"),
            NIGHT_LIFE = OnePieceMod.id("moon_life"), NIGHT_ARMOR = OnePieceMod.id("moon_armor"), NIGHT_TOUGH = OnePieceMod.id("moon_tough"),
            GROW_REACH = OnePieceMod.id("moon_reach"), GROW_BLOCK = OnePieceMod.id("moon_block"), GROW_DAMAGE = OnePieceMod.id("moon_grow"),
            MOON_FLIGHT = OnePieceMod.id("moon_flight");

    private double travelled;
    private int lastSweep = -10;
    private boolean released;
    /** Les adversaires soumis par la lune rouge, et ceux dont l'IA a ete coupee par elle. */
    private final List<LivingEntity> victims = new ArrayList<>();
    private final Set<Integer> frozen = new HashSet<>();
    /** Le cratere : colonnes {x, z, haut, bas, distance au centre} a creuser, et la colonne en cours. */
    private List<int[]> columns;
    private int dug;
    /** Tombee au fond de l'eau : le cratere reste rempli. */
    private boolean drowned;

    public LunaEntity(EntityType<? extends LunaEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static LunaEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction, float scale) {
        LunaEntity luna = new LunaEntity(OnePieceMod.LUNA.get(), owner.level());
        luna.init(owner, kind.ordinal(), pos, direction);
        luna.setValue(scale);
        return luna;
    }

    @Override
    protected int lifetime() {
        return switch (kind()) {
            case RIFT -> RIFT_TIME;
            case SLASH -> 80;
            case GIANT -> GROW_TIME + 10;
            case TRAIL -> TRAIL_TIME;
            case BLADES -> BLADE_TIME;
            case RAIN -> RAIN_TIME;
            case DASH -> DASH_TIME + 2;
            case MOON -> FALL_TIME;
            case BLOOD -> BLOOD_TIME;
        };
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 320 * 320; }

    /** Les dessins sont bien plus grands que la creation : il ne faut pas les couper quand leur centre sort de l'ecran. */
    @Override
    public AABB getBoundingBoxForCulling() {
        double r = switch (kind()) {
            case MOON -> 140;
            case BLOOD -> 130;
            case RIFT -> 70;
            case BLADES -> 30 * Math.max(1F, value());
            case SLASH, GIANT -> 16;
            case TRAIL, RAIN, DASH -> 40;
        };
        return getBoundingBox().inflate(r);
    }

    // ---------------------------------------------------------------- la nuit

    /** Est-ce la nuit dans ce monde ? */
    public static boolean isNight(Level level) {
        long t = level.getDayTime() % 24000;
        return t >= 12600 && t < 23400;
    }

    public static boolean needsSword(Move move) {
        return move == Move.MOONSLASH || move == Move.MOONGROW || move == Move.MOONPIERCE || move == Move.MOONBLADES || move == Move.MOONDASH;
    }

    public static boolean holding(Player player) {
        return player.getMainHandItem().is(OnePieceMod.MOON_SWORD.get());
    }

    private static boolean hasSword(Player player) {
        for (ItemStack stack : player.getInventory().items) if (stack.is(OnePieceMod.MOON_SWORD.get())) return true;
        for (ItemStack stack : player.getInventory().offhand) if (stack.is(OnePieceMod.MOON_SWORD.get())) return true;
        return false;
    }

    public static void init() {
        // l'epee ne se jette pas et ne se perd pas a la mort
        NeoForge.EVENT_BUS.addListener((ItemTossEvent e) -> {
            if (e.getEntity().getItem().is(OnePieceMod.MOON_SWORD.get())) e.setCanceled(true);
        });
        NeoForge.EVENT_BUS.addListener((LivingDropsEvent e) -> e.getDrops().removeIf(drop -> drop.getItem().is(OnePieceMod.MOON_SWORD.get())));
    }

    private static void setNight(ServerPlayer player, boolean on) {
        set(player, Attributes.ATTACK_DAMAGE, NIGHT_DAMAGE, 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL, on);
        set(player, Attributes.MOVEMENT_SPEED, NIGHT_SPEED, 0.35, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL, on);
        set(player, Attributes.MAX_HEALTH, NIGHT_LIFE, 20, AttributeModifier.Operation.ADD_VALUE, on);
        set(player, Attributes.ARMOR, NIGHT_ARMOR, 6, AttributeModifier.Operation.ADD_VALUE, on);
        set(player, Attributes.ARMOR_TOUGHNESS, NIGHT_TOUGH, 3, AttributeModifier.Operation.ADD_VALUE, on);
    }

    private static void set(ServerPlayer player, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                            ResourceLocation id, double amount, AttributeModifier.Operation operation, boolean on) {
        if (on) Powers.modifier(player.getAttribute(attribute), new AttributeModifier(id, amount, operation));
        else Powers.remove(player.getAttribute(attribute), id);
    }

    private static void setGrow(ServerPlayer player, boolean on) {
        set(player, Attributes.ENTITY_INTERACTION_RANGE, GROW_REACH, 12, AttributeModifier.Operation.ADD_VALUE, on);
        set(player, Attributes.BLOCK_INTERACTION_RANGE, GROW_BLOCK, 18, AttributeModifier.Operation.ADD_VALUE, on);
        set(player, Attributes.ATTACK_DAMAGE, GROW_DAMAGE, 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL, on);
    }

    /** Fin de la grande lame, de la lune rouge, du vol... et de tout ce que le fruit donnait. */
    public static void cleanup(ServerPlayer player, Fruit now) {
        Powers.Session s = Powers.session(player);
        setNight(player, false);
        setGrow(player, false);
        Powers.remove(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), MOON_FLIGHT);
        s.growTicks = 0;
        s.bloodTicks = 0;
        s.moonCharge = 0;
        if (s.giant != null) s.giant.discard();
        if (s.blood != null) s.blood.discard();
        s.giant = null;
        s.blood = null;
        if (now != Fruit.LUNE) {
            player.getInventory().clearOrCountMatchingItems(stack -> stack.is(OnePieceMod.MOON_SWORD.get()), -1, player.inventoryMenu.getCraftSlots());
        }
    }

    /** Chaque tick, pour l'utilisateur du fruit. */
    public static void playerTick(ServerPlayer player, Powers.Session s, boolean off) {
        boolean night = !off && isNight(player.level());
        if (player.tickCount % 10 == 0) {
            setNight(player, night);
            if (night) player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 260, 0, false, false, false));
        }
        if (night && player.tickCount % 40 == 0 && player.getHealth() < player.getMaxHealth()) player.heal(2F);
        if (player.tickCount % 40 == 5 && !hasSword(player)) player.addItem(new ItemStack(OnePieceMod.MOON_SWORD.get()));
        if (s.growTicks > 0) {
            if (off || --s.growTicks == 0) {
                setGrow(player, false);
                Powers.sync(player);
            } else if (player.tickCount % 10 == 0) {
                setGrow(player, true);
            }
        }
        if (s.bloodTicks > 0) s.bloodTicks--;
    }

    // ---------------------------------------------------------------- aides

    private static boolean foe(Player owner, LivingEntity target) {
        if (!Moves.canHit(owner, target)) return false;
        return target instanceof Enemy || target instanceof Player || target instanceof SeaMonster || (target instanceof Mob mob && mob.getTarget() == owner);
    }

    private static LivingEntity nearestFoe(Player owner, double range) {
        LivingEntity best = null;
        double bestDistance = range * range;
        for (LivingEntity target : owner.level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(range), t -> foe(owner, t))) {
            double d = target.distanceToSqr(owner);
            if (d < bestDistance) {
                best = target;
                bestDistance = d;
            }
        }
        return best;
    }

    /** Deplace le joueur (et son client) la ou il est ; marche aussi pour un joueur factice. */
    private static void jump(ServerPlayer player, Vec3 to) {
        player.moveTo(to.x, to.y, to.z, player.getYRot(), player.getXRot());
        if (!(player instanceof FakePlayer) && player.connection != null) {
            player.connection.teleport(to.x, to.y, to.z, player.getYRot(), player.getXRot());
        }
        player.fallDistance = 0;
    }

    private static void fly(ServerPlayer player, boolean on) {
        if (on) {
            Powers.modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(MOON_FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
        } else {
            Powers.remove(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), MOON_FLIGHT);
            if (!player.isCreative() && !player.isSpectator()) {
                player.getAbilities().flying = false;
                player.onUpdateAbilities();
            }
        }
    }

    private static void hover(ServerPlayer player) {
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
    }

    // ---------------------------------------------------------------- les techniques

    /** Une fissure dans le ciel : la nuit tombe. */
    public static void rift(ServerPlayer owner) {
        ServerLevel level = owner.serverLevel();
        MinecraftServer server = level.getServer();
        level.addFreshEntity(create(owner, Kind.RIFT, owner.position().add(0, 42, 0), Vec3.directionFromRotation(0, owner.getYRot()), 1));
        ServerLevel overworld = server.overworld();
        long day = overworld.getDayTime(), t = day % 24000;
        if (t < 12600 || t >= 23400) {
            overworld.setDayTime(day - t + (t >= 23400 ? 24000 : 0) + 15000);
            for (ServerLevel each : server.getAllLevels()) {
                server.getPlayerList().broadcastAll(new ClientboundSetTimePacket(each.getGameTime(), each.getDayTime(),
                        each.getGameRules().getBoolean(GameRules.RULE_DAYLIGHT)), each.dimension());
            }
        }
        level.playSound(null, owner.blockPosition(), SoundEvents.ENDER_DRAGON_GROWL, SoundSource.PLAYERS, 3F, 0.6F);
        level.playSound(null, owner.blockPosition(), SoundEvents.END_PORTAL_SPAWN, SoundSource.PLAYERS, 2F, 0.8F);
    }

    /** Un croissant de lune file droit vers l'endroit vise. */
    public static void slash(Player owner) {
        Vec3 from = owner.getEyePosition().add(owner.getLookAngle().scale(1.5)).add(0, -0.3, 0);
        Vec3 way = aimPoint(owner, 90).subtract(from);
        if (way.lengthSqr() < 1) way = owner.getLookAngle();
        LunaEntity slash = create(owner, Kind.SLASH, from, way, 1);
        owner.level().addFreshEntity(slash);
        slash.play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.6F);
        slash.play(SoundEvents.AMETHYST_BLOCK_CHIME, 2F, 0.5F);
    }

    /** L'epee et sa portee sont cinq fois plus grandes pendant dix secondes. */
    public static void grow(ServerPlayer owner) {
        Powers.Session s = Powers.session(owner);
        if (s.giant != null) s.giant.discard();
        s.growTicks = GROW_TIME;
        setGrow(owner, true);
        s.giant = create(owner, Kind.GIANT, owner.getEyePosition(), owner.getLookAngle(), 5);
        owner.level().addFreshEntity(s.giant);
        s.giant.play(SoundEvents.BEACON_ACTIVATE, 2F, 1.4F);
        Powers.sync(owner);
    }

    /** Un dash qui transperce l'adversaire le plus proche. */
    public static boolean pierce(ServerPlayer owner) {
        LivingEntity target = nearestFoe(owner, PIERCE_RANGE);
        if (target == null) target = Moves.aimedTarget(owner, PIERCE_RANGE);
        if (target == null) {
            owner.displayClientMessage(Component.translatable("onepiecemod.no_target"), true);
            return false;
        }
        Vec3 mid = new Vec3(0, owner.getBbHeight() / 2, 0);
        Vec3 from = owner.position();
        Vec3 center = target.getBoundingBox().getCenter();
        Vec3 way = center.subtract(from.add(mid)).normalize();
        double distance = center.distanceTo(from.add(mid)) + 3.5;
        Vec3 end = reach(owner, way, distance);
        LunaEntity trail = create(owner, Kind.TRAIL, from.add(mid), way, 1);
        trail.setValue((float) end.distanceTo(from));
        owner.level().addFreshEntity(trail);
        for (LivingEntity hit : trail.crossed(from.add(mid), end.add(mid), 1.4)) {
            if (trail.hit.add(hit.getId())) trail.strike(hit, 30F, 0.6);
        }
        jump(owner, end);
        trail.play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
        trail.play(SoundEvents.TRIDENT_RIPTIDE_3.value(), 1.5F, 1.4F);
        return true;
    }

    /** Des mini lames en croissant partent dans toutes les directions, sur vingt blocs. */
    public static void blades(Player owner) {
        LunaEntity blades = create(owner, Kind.BLADES, owner.position().add(0, owner.getBbHeight() * 0.6, 0), owner.getLookAngle(), Skills.scale(owner, Move.MOONBLADES));
        owner.level().addFreshEntity(blades);
        blades.play(SoundEvents.AMETHYST_CLUSTER_BREAK, 3F, 0.6F);
        blades.play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 1.6F);
    }

    /** Trois dashs de dix blocs, chacun laissant une pluie de croissants. */
    public static void dash3(Player owner) {
        owner.level().addFreshEntity(create(owner, Kind.DASH, owner.position(), owner.getLookAngle(), 1));
    }

    /** Il s'envole a trente blocs et fait tomber une lune geante sur l'endroit vise. */
    public static void fall(ServerPlayer owner) {
        Vec3 aim = under(owner, aimPoint(owner, 140));
        Vec3 away = owner.position().subtract(aim);
        LunaEntity moon = create(owner, Kind.MOON, aim, away.lengthSqr() < 1 ? owner.getLookAngle() : away, Skills.scale(owner, Move.MOONFALL));
        owner.level().addFreshEntity(moon);
        moon.play(SoundEvents.BEACON_POWER_SELECT, 3F, 0.5F);
    }

    /** Le sol sous le point vise : visee dans le vide, ou sur un adversaire en l'air, la lune tombe quand meme jusqu'en bas. */
    private static Vec3 under(Player owner, Vec3 aim) {
        Vec3 from = aim.subtract(owner.getLookAngle().scale(0.3)).add(0, 0.3, 0);
        var floor = owner.level().clip(new ClipContext(from, from.add(0, -300, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        return floor.getType() == net.minecraft.world.phys.HitResult.Type.MISS || floor.isInside() ? aim : floor.getLocation();
    }

    /** La lune pleine devient rouge : tous les adversaires de l'ile sont soumis puis tues. */
    public static void blood(ServerPlayer owner) {
        Powers.Session s = Powers.session(owner);
        if (s.blood != null) s.blood.discard();
        s.blood = create(owner, Kind.BLOOD, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()), Skills.scale(owner, Move.BLOODMOON));
        owner.level().addFreshEntity(s.blood);
    }

    // ---------------------------------------------------------------- le comportement

    public static final Vec3[] RAYS = rays();

    /** Les directions des mini lames : un anneau autour de lui, deux couronnes en biais, le haut et le bas. */
    private static Vec3[] rays() {
        List<Vec3> list = new ArrayList<>();
        int[][] rings = {{0, 24}, {26, 12}, {-26, 12}, {55, 8}, {-55, 8}};
        for (int[] ring : rings) {
            double pitch = Math.toRadians(ring[0]);
            for (int i = 0; i < ring[1]; i++) {
                double yaw = (i + (ring[0] != 0 && (ring[0] > 0) == (i % 2 == 0) ? 0.5 : 0)) * Math.PI * 2 / ring[1];
                list.add(new Vec3(Math.cos(pitch) * Math.cos(yaw), Math.sin(pitch), Math.cos(pitch) * Math.sin(yaw)));
            }
        }
        list.add(new Vec3(0, 1, 0));
        list.add(new Vec3(0, -1, 0));
        return list.toArray(new Vec3[0]);
    }

    /** Le tick du serveur pour cette creation. */
    @Override
    protected void act() {
        switch (kind()) {
            case RIFT -> {
                if (tickCount % 8 == 0) spray(ParticleTypes.REVERSE_PORTAL, position().add(0, -6, 0), 12, 5, 0.1);
            }
            case SLASH -> slashTick();
            case GIANT -> giantTick();
            case BLADES -> bladesTick();
            case RAIN -> rainTick();
            case DASH -> dashTick();
            case MOON -> moonTick();
            case BLOOD -> bloodTick();
            case TRAIL -> {
            }
        }
    }

    private void slashTick() {
        Vec3 from = position(), to = from.add(direction.scale(1.8));
        for (LivingEntity target : crossed(from, to, 2.4)) {
            if (hit.add(target.getId())) strike(target, 18F, 0.9);
        }
        setPos(to.x, to.y, to.z);
        travelled += 1.8;
        if (tickCount % 2 == 0) spray(ParticleTypes.END_ROD, to, 1, 0.9, 0.02);
        if (travelled > SLASH_RANGE || inWall()) {
            spray(ParticleTypes.END_ROD, to, 20, 1.2, 0.2);
            discard();
        }
    }

    private void giantTick() {
        Powers.Session s = Powers.session(owner);
        if (s.growTicks <= 0) {
            discard();
            return;
        }
        Vec3 look = owner.getLookAngle();
        Vec3 at = owner.getEyePosition().add(0, -0.55, 0).add(look.scale(0.5));
        setPos(at.x, at.y, at.z);
        direction = look;
        face(look);
        // chaque coup d'epee balaie tout le devant, tres loin
        if (owner.swinging && owner.swingTime == 0 && tickCount - lastSweep > 5) {
            lastSweep = tickCount;
            hit.clear();
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(16))) {
                if (!Moves.canHit(owner, target)) continue;
                Vec3 to = target.getBoundingBox().getCenter().subtract(owner.getEyePosition());
                if (to.length() <= 16 && to.normalize().dot(look) > 0.75) strike(target, 16F, 1.4);
            }
            play(SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
            spray(ParticleTypes.END_ROD, at.add(look.scale(6)), 8, 3, 0.1);
        }
    }

    private void bladesTick() {
        float scale = Math.max(1F, value());
        double range = BLADE_RANGE * scale, radius = tickCount * 1.3;
        if (radius > range) {
            discard();
            return;
        }
        Vec3 at = position();
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius + 3))) {
            if (!Moves.canHit(owner, target)) continue;
            Vec3 to = target.getBoundingBox().getCenter().subtract(at);
            double distance = to.length();
            if (distance < 0.5 || Math.abs(distance - radius) > 1.6 + target.getBbWidth() / 2) continue;
            Vec3 unit = to.scale(1 / distance);
            for (int i = 0; i < RAYS.length; i++) {
                double dot = RAYS[i].dot(unit);
                if (dot <= 0) continue;
                double side = distance * Math.sqrt(Math.max(0, 1 - dot * dot));
                if (side < 1.3 + target.getBbWidth() / 2 && hit.add(target.getId() * 128 + i)) strike(target, 7F, 0.15);
            }
        }
    }

    private void rainTick() {
        Vec3 from = position(), to = from.add(direction.scale(value()));
        if (tickCount % 5 == 0) {
            hit.clear();
            for (LivingEntity target : crossed(from.add(0, 2, 0), to.add(0, 2, 0), 3.0)) {
                if (hit.add(target.getId())) strike(target, 9F, 0.15);
            }
        }
        if (tickCount % 4 == 0) {
            double t = random.nextDouble();
            spray(ParticleTypes.END_ROD, from.add(direction.scale(value() * t)).add(0, 3, 0), 4, 1.4, 0.05);
        }
    }

    private void dashTick() {
        if (!(owner instanceof ServerPlayer player)) {
            discard();
            return;
        }
        setPos(owner.getX(), owner.getY(), owner.getZ());
        if (tickCount == 1 || tickCount == 9 || tickCount == 17) {
            Vec3 way = owner.getLookAngle();
            Vec3 from = owner.position();
            Vec3 end = reach(owner, way, 10);
            double length = end.distanceTo(from);
            if (length < 1) return;
            LunaEntity rain = create(owner, Kind.RAIN, from.add(0, 0.9, 0), way, 1);
            rain.setValue((float) length);
            level().addFreshEntity(rain);
            jump(player, end);
            play(SoundEvents.TRIDENT_RIPTIDE_2.value(), 1.5F, 1.5F);
            play(SoundEvents.AMETHYST_BLOCK_CHIME, 2F, 0.6F);
        }
    }

    private void moonTick() {
        if (!(owner instanceof ServerPlayer player)) {
            discard();
            return;
        }
        int t = tickCount;
        player.fallDistance = 0;
        if (t == 1) fly(player, true);
        if (t == 4) hover(player);
        if (t <= FALL_RISE) {
            // il monte d'environ trente blocs, sans traverser un plafond
            Vec3 up = player.position().add(0, 2.1, 0);
            if (level().noCollision(player, player.getBoundingBox().move(0, 2.1, 0))) jump(player, up);
        } else if (t < FALL_IMPACT) {
            player.setDeltaMovement(Vec3.ZERO);
            player.hurtMarked = true;
        }
        if (t >= FALL_DROP_FROM && t < FALL_IMPACT) {
            Vec3 moon = origin.add(0, moonHeight(t), 0);
            spray(ParticleTypes.END_ROD, moon, 6, FALL_MOON_RADIUS * 0.6, 0.05);
            if (t % 8 == 0) level().playSound(null, origin.x, origin.y, origin.z, SoundEvents.FIRECHARGE_USE, SoundSource.PLAYERS, 6F, 0.5F);
        }
        if (t == FALL_IMPACT) impact();
        if (t > FALL_IMPACT) dig();
    }

    /** La hauteur du centre de la lune au-dessus du point d'impact (partagee avec le dessin). */
    public static float moonHeight(float age) {
        float p = Math.min(1F, Math.max(0F, (age - FALL_DROP_FROM) / (FALL_IMPACT - FALL_DROP_FROM)));
        return FALL_MOON_RADIUS * 0.8F + (1 - p * p) * MOON_HEIGHT;
    }

    private void impact() {
        ServerLevel server = (ServerLevel) level();
        double radius = CRATER * Math.max(1F, value());
        // les degats, plus forts au centre
        for (LivingEntity target : server.getEntitiesOfClass(LivingEntity.class, new AABB(origin, origin).inflate(radius, radius, radius))) {
            if (!Moves.canHit(owner, target)) continue;
            double d = target.position().distanceTo(origin);
            if (d > radius) continue;
            strike(target, (float) (70 * (1 - 0.7 * d / radius)), 2.5);
        }
        server.playSound(null, origin.x, origin.y, origin.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 12F, 0.4F);
        server.playSound(null, origin.x, origin.y, origin.z, SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.PLAYERS, 12F, 0.5F);
        server.sendParticles(ParticleTypes.END_ROD, origin.x, origin.y + 3, origin.z, 90, radius * 0.5, 4, radius * 0.5, 0.4);
        // le cratere : un bol de trente blocs de rayon, creuse de l'interieur vers l'exterieur ; tout ce qui est au-dessus part avec
        // (arbres, herbe, colline), et la ou le terrain est plus haut les bords s'evasent au lieu de tomber a pic
        columns = new ArrayList<>();
        int r = (int) radius + SLOPE, cy = (int) Math.floor(origin.y + 0.01), cx = (int) Math.floor(origin.x), cz = (int) Math.floor(origin.z);
        int bottomLimit = server.getMinBuildHeight() + 1;
        drowned = !server.getFluidState(new BlockPos(cx, cy, cz)).isEmpty();
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d > r) continue;
                double floor = d < radius ? -radius * 0.43 * Math.sqrt(1 - (d / radius) * (d / radius)) : (d - radius) * 2.4;
                // un fond un peu bossele, comme un vrai sol
                floor += 0.8 * Math.sin(dx * 0.43 + 1.3) * Math.cos(dz * 0.37 - 0.6) + random.nextDouble() * 0.6 - 0.3;
                int bottom = Math.max(bottomLimit, cy + (int) Math.round(floor));
                int top = Math.min(server.getHeight(Heightmap.Types.WORLD_SURFACE, cx + dx, cz + dz) - 1, cy + 60);
                if (top >= bottom) columns.add(new int[]{cx + dx, cz + dz, top, bottom, (int) d});
            }
        }
        columns.sort((a, b) -> Integer.compare(a[4], b[4]));
    }

    private void dig() {
        if (columns == null) return;
        ServerLevel server = (ServerLevel) level();
        BlockState air = Blocks.AIR.defaultBlockState(), water = Blocks.WATER.defaultBlockState();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        double rim = CRATER * Math.max(1F, value()) - 3;
        for (int left = 12000; left > 0 && dug < columns.size(); dug++) {
            int[] c = columns.get(dug);
            // au bord, ce qui reste reagit : l'eau coule, les plantes et les feuilles qui ne tiennent plus a rien disparaissent
            boolean edge = c[4] >= rim, wet = false;
            for (int y = c[2]; y >= c[3]; y--, left--) {
                pos.set(c[0], y, c[1]);
                BlockState state = server.getBlockState(pos);
                if (state.isAir() || state.getDestroySpeed(server, pos) < 0) continue;
                if (drowned && !state.getFluidState().isEmpty()) {
                    wet = true;
                    if (state.is(Blocks.WATER)) continue;
                }
                server.setBlock(pos, wet ? water : air, edge ? 3 : 2 | 16);
                left -= edge ? 4 : 1;
            }
        }
        if (dug < columns.size()) {
            int[] c = columns.get(dug);
            server.sendParticles(ParticleTypes.EXPLOSION, c[0], c[3] + 1, c[1], 2, 1, 1, 1, 0);
        }
        if (dug >= columns.size()) columns = null;
    }

    private void bloodTick() {
        if (!(owner instanceof ServerPlayer player)) {
            discard();
            return;
        }
        ServerLevel server = (ServerLevel) level();
        Powers.Session s = Powers.session(owner);
        int t = tickCount;
        setPos(owner.getX(), owner.getY(), owner.getZ());
        player.fallDistance = 0;
        if (t == 1) {
            s.invulnerableTicks = BLOOD_TIME + 10;
            s.bloodTicks = BLOOD_TIME;
            fly(player, true);
            Powers.sync(player);
            play(SoundEvents.WITHER_SPAWN, 5F, 0.5F);
            play(SoundEvents.ENDER_DRAGON_GROWL, 5F, 0.4F);
        }
        if (t == 4) hover(player);
        if (t <= BLOOD_RISE) {
            Vec3 up = owner.position().add(0, 1.15, 0);
            if (level().noCollision(owner, owner.getBoundingBox().move(0, 1.15, 0))) jump(player, up);
        } else {
            player.setDeltaMovement(Vec3.ZERO);
            player.hurtMarked = true;
        }
        if (t == BLOOD_RISE) {
            // la distance jusqu'au sol, pour le cercle de sang
            Vec3 from = owner.position();
            var ground = server.clip(new ClipContext(from, from.add(0, -400, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, owner));
            setAux((int) Math.max(4, from.y - ground.getLocation().y));
        }
        if (t == BLOOD_MARK) mark(player);
        if (t > BLOOD_MARK && t < BLOOD_KILL) hold(server, t);
        // une spirale de sang autour de lui
        if (t > 4 && t < BLOOD_KILL + 20) {
            for (int i = 0; i < 3; i++) {
                double a = t * 0.35 + i * Math.PI * 2 / 3, r = 2.2 + Math.min(4, t * 0.05);
                server.sendParticles(new DustParticleOptions(new Vector3f(0.9F, 0.03F, 0.08F), 1.4F), owner.getX() + Math.cos(a) * r,
                        owner.getY() + ((t * 0.25 + i) % 4) - 1, owner.getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
            }
        }
        if (t % 4 == 0 && t > 10 && t < BLOOD_KILL) {
            server.sendParticles(new DustParticleOptions(new Vector3f(0.75F, 0.02F, 0.06F), 2.2F), owner.getX(), owner.getY() - 10, owner.getZ(),
                    40, 30, 14, 30, 0);
        }
        if (t == BLOOD_KILL) execute(server);
    }

    private void mark(ServerPlayer player) {
        ServerLevel server = (ServerLevel) level();
        List<LivingEntity> list = server.getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().inflate(BLOOD_RADIUS, 250, BLOOD_RADIUS), t -> foe(player, t));
        for (LivingEntity target : list) {
            if (victims.size() >= 150) break;
            if (target.position().multiply(1, 0, 1).distanceTo(player.position().multiply(1, 0, 1)) > BLOOD_RADIUS) continue;
            victims.add(target);
            freeze(target);
            if (target instanceof Mob mob && !mob.isNoAi()) {
                mob.setNoAi(true);
                frozen.add(mob.getId());
            }
            if (target instanceof ServerPlayer other) other.displayClientMessage(Component.translatable("onepiecemod.moon.submitted"), true);
        }
        play(SoundEvents.WARDEN_SONIC_CHARGE, 6F, 0.5F);
    }

    private static void freeze(LivingEntity target) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 100, false, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, 60, 128, false, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 4, false, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.GLOWING, 60, 0, false, false, false));
    }

    /** Les adversaires restent cloues sous la lune, une colonne de sang rouge au-dessus d'eux. */
    private void hold(ServerLevel server, int t) {
        victims.removeIf(v -> !v.isAlive() || v.isRemoved());
        if (t % 4 == 0) {
            DustParticleOptions blood = new DustParticleOptions(new Vector3f(0.85F, 0.02F, 0.05F), 1.6F);
            for (LivingEntity victim : victims) {
                if (t % 20 == 0) freeze(victim);
                server.sendParticles(blood, victim.getX(), victim.getY() + 3, victim.getZ(), 10, 0.25, 3, 0.25, 0);
            }
        }
    }

    private void execute(ServerLevel server) {
        // des foudres rouges et blanches sur les premiers condamnes
        int bolts = 0;
        for (LivingEntity victim : victims) {
            if (!victim.isAlive() || bolts >= 10) continue;
            net.minecraft.world.entity.LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(server);
            if (bolt == null) continue;
            bolt.moveTo(victim.getX(), victim.getY(), victim.getZ());
            bolt.setVisualOnly(true);
            server.addFreshEntity(bolt);
            bolts++;
        }
        for (LivingEntity victim : victims) {
            if (!victim.isAlive()) continue;
            server.sendParticles(new DustParticleOptions(new Vector3f(0.8F, 0F, 0.05F), 2.5F), victim.getX(), victim.getY() + victim.getBbHeight() / 2, victim.getZ(),
                    60, 0.5, 0.8, 0.5, 0.2);
            server.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, victim.getX(), victim.getY() + 1, victim.getZ(), 20, 0.4, 0.8, 0.4, 0.1);
            victim.invulnerableTime = 0;
            victim.hurt(server.damageSources().genericKill(), Float.MAX_VALUE);
        }
        play(SoundEvents.ENDER_DRAGON_DEATH, 6F, 0.5F);
        play(SoundEvents.LIGHTNING_BOLT_THUNDER, 8F, 0.4F);
        victims.clear();
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && !released && owner instanceof ServerPlayer player) {
            released = true;
            if (kind() == Kind.MOON) {
                fly(player, false);
                player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 300, 0, false, false, false));
            } else if (kind() == Kind.BLOOD) {
                fly(player, false);
                player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 600, 0, false, false, false));
                Powers.Session s = Powers.session(player);
                s.bloodTicks = 0;
                s.invulnerableTicks = Math.min(s.invulnerableTicks, 20);
                s.blood = null;
                Powers.sync(player);
                // ceux qui ont survecu sont liberes
                for (LivingEntity victim : victims) {
                    if (!victim.isAlive()) continue;
                    victim.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
                    victim.removeEffect(MobEffects.JUMP);
                    victim.removeEffect(MobEffects.WEAKNESS);
                    victim.removeEffect(MobEffects.GLOWING);
                    if (victim instanceof Mob mob && frozen.contains(mob.getId())) mob.setNoAi(false);
                }
            }
        }
        super.remove(reason);
    }
}
