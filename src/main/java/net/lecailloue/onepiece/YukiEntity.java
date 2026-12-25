package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * Le Yuki Yuki no Mi de Monet : boules de neige, seisme de neige, terre de neige, blizzards,
 * et tout ce qui touche a son corps de neige (fondre dans la neige, equipement).
 */
public class YukiEntity extends PowerEntity {
    public enum Kind { BALL, QUAKE, FIELD, MINI, BIG, BURST }

    public static final int QUAKE_TIME = 36, MINI_TIME = 200, BIG_TIME = 400, FIELD_SPREAD = 50, FIELD_TIME = 1800, GEAR_TIME = 1800, BURST_TIME = 12;
    public static final double QUAKE_LENGTH = 22, MINI_RADIUS = 4.5, BIG_RADIUS = 20, FIELD_RADIUS = 50;

    private static final net.minecraft.resources.ResourceLocation EDGE = OnePieceMod.id("snow_edge");
    private static final net.minecraft.resources.ResourceLocation PLATE = OnePieceMod.id("snow_plate");
    private static final net.minecraft.resources.ResourceLocation PLATE_TOUGH = OnePieceMod.id("snow_plate_tough");
    private static final net.minecraft.resources.ResourceLocation PLATE_WEIGHT = OnePieceMod.id("snow_plate_weight");

    private int life, delay;
    /** La neige posee par la terre de neige, pour la reprendre ensuite. */
    private final List<BlockPos> placed = new ArrayList<>();

    public YukiEntity(EntityType<? extends YukiEntity> type, Level level) { super(type, level); }

    public Kind kind() { return Kind.values()[kindId()]; }

    private static YukiEntity create(Player owner, Kind kind, Vec3 pos, Vec3 direction, float scale) {
        YukiEntity snow = new YukiEntity(OnePieceMod.YUKI.get(), owner.level());
        snow.init(owner, kind.ordinal(), pos, direction);
        snow.setValue(scale);
        return snow;
    }

    /** Le rayon de cette creation, agrandi par les ameliorations. */
    public float radius(double base) { return (float) (base * Math.max(1F, value())); }

    // ---------------------------------------------------------------- la neige comme element

    public static boolean isSnow(BlockState state) {
        return state.is(Blocks.SNOW) || state.is(Blocks.SNOW_BLOCK) || state.is(Blocks.POWDER_SNOW);
    }

    /** Les pieds dans la neige ou sur de la neige. */
    public static boolean onSnow(Player player) {
        BlockPos feet = player.blockPosition();
        return isSnow(player.level().getBlockState(feet)) || isSnow(player.level().getBlockState(feet.below()));
    }

    /** Y a-t-il assez de neige autour pour en tirer des soldats ou des armes ? */
    public static boolean hasSnow(Player player, int r) {
        if (FreeRule.on(player)) return true;
        Level level = player.level();
        BlockPos c = player.blockPosition();
        int found = 0;
        for (BlockPos pos : BlockPos.betweenClosed(c.offset(-r, -3, -r), c.offset(r, 2, r))) {
            if (isSnow(level.getBlockState(pos)) && ++found >= 6) return true;
        }
        return false;
    }

    private static void flakes(ServerLevel level, Vec3 at, int count, double spread) {
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()),
                at.x, at.y, at.z, count, spread, spread, spread, 0.12);
        level.sendParticles(ParticleTypes.SNOWFLAKE, at.x, at.y, at.z, count, spread, spread, spread, 0.05);
    }

    // ---------------------------------------------------------------- fondre dans la neige

    /** Se fondre dans la neige, ou reapparaitre sur la neige visee. */
    public static boolean step(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (!s.snowMeld) {
            if (!onSnow(player) && !FreeRule.on(player)) {
                player.displayClientMessage(Component.translatable("onepiecemod.snow.need"), true);
                return false;
            }
            meld(player);
            return true;
        }
        Vec3 dest = snowSpot(player);
        if (dest == null) {
            player.displayClientMessage(Component.translatable("onepiecemod.snow.nowhere"), true);
            return false;
        }
        flakes(player.serverLevel(), player.position().add(0, 1, 0), 30, 0.4);
        burst(player);
        player.teleportTo(player.serverLevel(), dest.x, dest.y, dest.z, player.getYRot(), player.getXRot());
        player.fallDistance = 0;
        unmeld(player);
        flakes(player.serverLevel(), dest.add(0, 1, 0), 40, 0.5);
        return true;
    }

    /** Ou reapparaitre : de la neige, la ou le joueur regarde, avec la place de se tenir debout. */
    private static Vec3 snowSpot(ServerPlayer player) {
        HitResult hit = player.pick(160, 1, false);
        if (hit.getType() != HitResult.Type.BLOCK) return null;
        BlockPos pos = ((BlockHitResult) hit).getBlockPos();
        Level level = player.level();
        for (BlockPos c : new BlockPos[]{pos, pos.above(), pos.below()}) {
            BlockState state = level.getBlockState(c);
            if (!isSnow(state) && (!FreeRule.on(player) || state.getCollisionShape(level, c).isEmpty())) continue;
            double y = state.is(Blocks.SNOW) ? c.getY() + Math.max(0, state.getValue(SnowLayerBlock.LAYERS) - 1) / 8.0 : c.getY() + 1;
            Vec3 dest = new Vec3(c.getX() + 0.5, y, c.getZ() + 0.5);
            for (int up = 0; up <= 2; up++) {
                AABB box = player.getBoundingBox().move(dest.add(0, up, 0).subtract(player.position()));
                if (level.noCollision(box)) return dest.add(0, up, 0);
            }
        }
        return null;
    }

    /** La neige jaillit la ou il disparait, et la ou il revient. */
    private static void burst(ServerPlayer player) {
        if (player.isAlive() && !player.isRemoved()) player.level().addFreshEntity(create(player, Kind.BURST, player.position(), Vec3.directionFromRotation(0, player.getYRot()), 1));
    }

    public static void meld(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        s.snowMeld = true;
        player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 10, 0, false, false, false));
        flakes(player.serverLevel(), player.position().add(0, 1, 0), 40, 0.4);
        burst(player);
        player.level().playSound(null, player.blockPosition(), SoundEvents.SNOW_BREAK, SoundSource.PLAYERS, 1.2F, 0.7F);
        Powers.sync(player);
    }

    /** Il reprend sa forme, tout de suite. */
    public static void unmeld(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (!s.snowMeld) return;
        s.snowMeld = false;
        player.removeEffect(MobEffects.INVISIBILITY);
        flakes(player.serverLevel(), player.position().add(0, 1, 0), 40, 0.4);
        burst(player);
        player.level().playSound(null, player.blockPosition(), SoundEvents.SNOW_PLACE, SoundSource.PLAYERS, 1.2F, 1.1F);
        Powers.sync(player);
    }

    // ---------------------------------------------------------------- equipement de neige

    /** Arme, bouclier et armure de neige : pour un soldat vise, pour tous les soldats (accroupi) ou pour soi. */
    public static boolean gear(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (!hasSnow(player, 10)) {
            player.displayClientMessage(Component.translatable("onepiecemod.snow.need"), true);
            return false;
        }
        s.snowmen.removeIf(man -> man.isRemoved() || !man.isAlive());
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        SnowSoldier chosen = null;
        double best = 0.9;
        for (SnowSoldier man : s.snowmen) {
            Vec3 to = man.getBoundingBox().getCenter().subtract(eye);
            if (to.length() > 24) continue;
            double dot = to.normalize().dot(look);
            if (dot > best) {
                best = dot;
                chosen = man;
            }
        }
        int all = SnowSoldier.SWORD | SnowSoldier.SHIELD | SnowSoldier.ARMOR;
        if (chosen != null) chosen.give(all);
        else if (player.isShiftKeyDown() && !s.snowmen.isEmpty()) for (SnowSoldier man : s.snowmen) man.give(all);
        else startGear(player, all);
        flakes(player.serverLevel(), player.position().add(0, 1, 0), 30, 0.5);
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_HURT_FREEZE, SoundSource.PLAYERS, 1F, 1.4F);
        player.level().playSound(null, player.blockPosition(), SoundEvents.SNOW_PLACE, SoundSource.PLAYERS, 1.5F, 0.7F);
        return true;
    }

    public static void startGear(ServerPlayer player, int mask) {
        Powers.Session s = Powers.session(player);
        s.gearMask = mask;
        s.gearTicks = GEAR_TIME;
        Powers.modifier(player.getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(EDGE, 8, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.ARMOR), new AttributeModifier(PLATE, 10, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.ARMOR_TOUGHNESS), new AttributeModifier(PLATE_TOUGH, 3, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), new AttributeModifier(PLATE_WEIGHT, 0.3, AttributeModifier.Operation.ADD_VALUE));
        Powers.sync(player);
    }

    public static void stopGear(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.gearTicks <= 0 && s.gearMask == 0) return;
        s.gearTicks = 0;
        s.gearMask = 0;
        Powers.remove(player.getAttribute(Attributes.ATTACK_DAMAGE), EDGE);
        Powers.remove(player.getAttribute(Attributes.ARMOR), PLATE);
        Powers.remove(player.getAttribute(Attributes.ARMOR_TOUGHNESS), PLATE_TOUGH);
        Powers.remove(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), PLATE_WEIGHT);
        flakes(player.serverLevel(), player.position().add(0, 1, 0), 30, 0.5);
        Powers.sync(player);
    }

    /** Tout ce que le fruit laisse derriere lui est range (changement de fruit, deconnexion). */
    public static void cleanup(ServerPlayer player) {
        unmeld(player);
        stopGear(player);
        Powers.Session s = Powers.session(player);
        s.blizzardTicks = 0;
        for (SnowSoldier man : s.snowmen) if (!man.isRemoved()) man.melt();
        s.snowmen.clear();
    }

    /** Chaque tick, pour l'utilisateur du fruit. */
    public static void playerTick(ServerPlayer player, Powers.Session s, boolean off) {
        if (!off) player.setTicksFrozen(0);
        if (s.blizzardTicks > 0) s.blizzardTicks--;
        if (off) {
            unmeld(player);
            stopGear(player);
            return;
        }
        if (s.snowMeld) {
            // a peine hors de la neige, il reprend forme
            if (!onSnow(player) && !FreeRule.on(player)) {
                unmeld(player);
            } else {
                player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 10, 0, false, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 10, 1, false, false, false));
                if (player.tickCount % 3 == 0) {
                    player.serverLevel().sendParticles(ParticleTypes.SNOWFLAKE, player.getX(), player.getY() + 0.4, player.getZ(), 3, 0.25, 0.3, 0.25, 0.01);
                }
            }
        } else if (player.tickCount % 10 == 0 && onSnow(player)) {
            // a l'aise sur la neige
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 30, 0, false, false, false));
        }
        if (s.gearTicks > 0 && --s.gearTicks == 0) stopGear(player);
    }

    // ---------------------------------------------------------------- les techniques

    /** Une rafale d'une dizaine de boules de neige, qui ralentissent. */
    public static void snowballs(Player owner) {
        Vec3 look = owner.getLookAngle();
        Vec3 from = owner.getEyePosition().add(look.scale(0.8)).add(0, -0.25, 0);
        var random = owner.getRandom();
        int count = 10 + Math.round(Skills.scale(owner, Move.SNOWBALLS) - 1);
        for (int i = 0; i < count; i++) {
            Vec3 way = look.add((random.nextDouble() - 0.5) * 0.3, (random.nextDouble() - 0.5) * 0.22, (random.nextDouble() - 0.5) * 0.3).normalize();
            YukiEntity ball = create(owner, Kind.BALL, from, way, 1);
            ball.delay = i * 2;
            owner.level().addFreshEntity(ball);
        }
        owner.level().playSound(null, owner.blockPosition(), SoundEvents.SNOW_GOLEM_SHOOT, SoundSource.PLAYERS, 1.5F, 0.8F);
    }

    /** Un petit seisme de neige file droit devant. */
    public static void shake(Player owner) {
        Vec3 way = Vec3.directionFromRotation(0, owner.getYRot());
        YukiEntity quake = create(owner, Kind.QUAKE, owner.position(), way, Skills.scale(owner, Move.SNOWQUAKE));
        owner.level().addFreshEntity(quake);
        quake.play(SoundEvents.SNOW_BREAK, 3F, 0.5F);
        quake.play(SoundEvents.GENERIC_EXPLODE.value(), 1F, 1.4F);
    }

    /** Une immense etendue de neige autour de lui. */
    public static void field(Player owner) {
        YukiEntity field = create(owner, Kind.FIELD, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()),
                Skills.scale(owner, Move.SNOWFIELD));
        owner.level().addFreshEntity(field);
        field.play(SoundEvents.PLAYER_HURT_FREEZE, 3F, 0.5F);
        field.play(SoundEvents.SNOW_BREAK, 3F, 0.4F);
    }

    /** Un mini blizzard qui le suit comme une barriere : rien ne peut le toucher. */
    public static void mini(Player owner) {
        YukiEntity storm = create(owner, Kind.MINI, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()),
                Skills.scale(owner, Move.BLIZZARD));
        owner.level().addFreshEntity(storm);
        Powers.session(owner).blizzardTicks = 4;
        storm.play(SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 3F, 0.5F);
        storm.play(SoundEvents.PLAYER_HURT_FREEZE, 2F, 0.6F);
    }

    /** Un immense blizzard qui reste la ou il est ne, bordé d'une barriere. */
    public static void big(Player owner) {
        YukiEntity storm = create(owner, Kind.BIG, owner.position(), Vec3.directionFromRotation(0, owner.getYRot()),
                Skills.scale(owner, Move.WHITEOUT));
        owner.level().addFreshEntity(storm);
        storm.play(SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 4F, 0.4F);
        storm.play(SoundEvents.PLAYER_HURT_FREEZE, 3F, 0.4F);
    }

    // ---------------------------------------------------------------- comportement

    @Override
    protected int lifetime() {
        return switch (kind()) {
            case BALL -> 80;
            case QUAKE -> 100;
            case FIELD -> 2600;
            case MINI -> MINI_TIME + 60;
            case BIG -> BIG_TIME + 60;
            case BURST -> 60;
        };
    }

    @Override
    public void tick() {
        // la neige posee est reprise, meme si son createur meurt
        if (!level().isClientSide && kind() == Kind.FIELD && !placed.isEmpty() && (owner == null || !owner.isAlive()
                || owner.isRemoved() || owner.level() != level() || tickCount > lifetime())) {
            melt(Integer.MAX_VALUE);
        }
        super.tick();
    }

    @Override
    protected void act() {
        life++;
        switch (kind()) {
            case BALL -> ball();
            case QUAKE -> quakeStep();
            case FIELD -> fieldStep();
            case MINI -> miniStep();
            case BIG -> bigStep();
            case BURST -> { if (life > BURST_TIME) discard(); }
        }
    }

    private void puff(Vec3 at, int amount) {
        if (level() instanceof ServerLevel server) flakes(server, at, amount, 0.25);
    }

    private void slow(LivingEntity target, int ticks, int level) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, level, false, true), owner);
        target.setTicksFrozen(Math.min(target.getTicksRequiredToFreeze() + 40, target.getTicksFrozen() + ticks));
    }

    private void ball() {
        if (life <= delay) return;
        if (aux() == 0) {
            setAux(1);
            play(SoundEvents.SNOW_HIT, 0.8F, 1.4F);
        }
        Vec3 from = position(), next = from.add(direction.scale(1.5));
        for (LivingEntity target : crossed(from, next, 0.35)) {
            strike(target, 3, 0.3);
            // ralenti 5 secondes
            slow(target, 100, 3);
            puff(next, 14);
            discard();
            return;
        }
        setPos(next.x, next.y, next.z);
        spray(ParticleTypes.SNOWFLAKE, next, 1, 0.05, 0.01);
        if (inWall() || life > delay + 28) {
            puff(next, 10);
            discard();
        }
    }

    private void quakeStep() {
        double length = QUAKE_LENGTH * Math.max(1F, value());
        double front = Math.min(length, life + 2.0);
        if (life <= length) {
            Vec3 side = new Vec3(-direction.z, 0, direction.x);
            Vec3 centre = position().add(direction.scale(front));
            double width = 1.6 + front * 0.12;
            AABB box = new AABB(centre, centre).inflate(width + 1.5, 3, width + 1.5);
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, box)) {
                if (!Moves.canHit(owner, target) || hit.contains(target.getId())) continue;
                Vec3 rel = target.position().subtract(position());
                double along = rel.dot(direction), across = Math.abs(rel.dot(side));
                if (along < front - 1.6 || along > front + 1.2 || across > width) continue;
                hit.add(target.getId());
                strike(target, 9, 0);
                slow(target, 60, 2);
                if (target.getMaxHealth() <= 200) {
                    target.setDeltaMovement(direction.x * 0.5, 0.75, direction.z * 0.5);
                    target.hurtMarked = true;
                }
            }
            puff(centre.add(0, 0.4, 0), 16);
            if (life % 3 == 0) play(SoundEvents.SNOW_BREAK, 1.5F, 0.6F);
        }
        if (life >= QUAKE_TIME) discard();
    }

    // ---- terre de neige

    private void fieldStep() {
        double full = radius(FIELD_RADIUS);
        if (life <= FIELD_SPREAD) {
            sprinkle(full * (life - 1) / FIELD_SPREAD, full * life / FIELD_SPREAD);
        } else if (life >= FIELD_TIME) {
            melt(150);
            if (placed.isEmpty()) discard();
        }
        if (life % 6 == 0 && life < FIELD_TIME) spray(ParticleTypes.SNOWFLAKE, owner.position().add(0, 5, 0), 40, 12, 0.02);
    }

    /** Pose de la neige sur le sol des colonnes comprises entre ces deux rayons. */
    private void sprinkle(double from, double to) {
        if (!(level() instanceof ServerLevel server)) return;
        BlockPos centre = blockPosition();
        int r = (int) Math.ceil(to);
        var random = server.getRandom();
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if ((life > 1 && d < from) || d >= to) continue;
                int x = centre.getX() + dx, z = centre.getZ() + dz;
                if (server.getChunkSource().getChunkNow(x >> 4, z >> 4) == null) continue;
                int top = server.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                BlockPos at = new BlockPos(x, top, z);
                // la mer gele en surface
                if (HieEntity.frost(server, at.below())) continue;
                if (!server.getBlockState(at).isAir()) continue;
                BlockState snow = Blocks.SNOW.defaultBlockState().setValue(SnowLayerBlock.LAYERS, 1 + random.nextInt(3));
                if (snow.canSurvive(server, at)) {
                    server.setBlock(at, snow, 3);
                    placed.add(at);
                }
            }
        }
    }

    /** Reprend de la neige posee, la derniere posee d'abord. */
    private void melt(int count) {
        if (!(level() instanceof ServerLevel server)) return;
        for (int i = 0; i < count && !placed.isEmpty(); i++) {
            BlockPos pos = placed.remove(placed.size() - 1);
            if (server.getChunkSource().getChunkNow(pos.getX() >> 4, pos.getZ() >> 4) == null) continue;
            if (server.getBlockState(pos).is(Blocks.SNOW)) server.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
        }
    }

    // ---- blizzards

    private void miniStep() {
        setPos(owner.getX(), owner.getY(), owner.getZ());
        Powers.Session s = Powers.session(owner);
        s.blizzardTicks = Math.max(s.blizzardTicks, 4);
        float radius = radius(MINI_RADIUS);
        if (life % 5 == 0) {
            AABB area = new AABB(position(), position()).inflate(radius + 1, 2.5, radius + 1);
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, area)) {
                if (!Moves.canHit(owner, target)) continue;
                Vec3 out = target.position().subtract(position()).multiply(1, 0, 1);
                if (out.length() > radius + 0.8) continue;
                strike(target, 3, 0);
                slow(target, 40, 1);
                if (out.lengthSqr() > 0.01) {
                    out = out.normalize().scale(0.6);
                    target.setDeltaMovement(out.x, 0.15, out.z);
                    target.hurtMarked = true;
                }
            }
        }
        // le vent arrete les projectiles
        for (Projectile shot : level().getEntitiesOfClass(Projectile.class, new AABB(position(), position()).inflate(radius + 1, 3, radius + 1))) {
            if (shot.getOwner() == owner || shot.position().subtract(position()).horizontalDistance() > radius + 0.8) continue;
            puff(shot.position(), 8);
            shot.discard();
        }
        spray(ParticleTypes.SNOWFLAKE, position().add(0, 1.2, 0), 8, radius * 0.5, 0.06);
        if (life % 12 == 1) play(SoundEvents.BREEZE_IDLE_GROUND, 1.5F, 0.6F);
        if (life >= MINI_TIME) discard();
    }

    private void bigStep() {
        float radius = radius(BIG_RADIUS);
        if (life % 10 == 0) {
            AABB area = new AABB(position(), position()).inflate(radius + 3, 12, radius + 3);
            for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, area)) {
                if (!Moves.canHit(owner, target)) continue;
                Vec3 out = target.position().subtract(position()).multiply(1, 0, 1);
                double distance = out.length();
                if (distance > radius + 1.5) continue;
                if (distance >= radius - 1.5) {
                    // la barriere : de gros degats, et elle repousse
                    strike(target, 16, 0);
                    if (out.lengthSqr() > 0.01) {
                        Vec3 push = out.normalize().scale(distance >= radius ? 1.1 : -1.1);
                        target.setDeltaMovement(push.x, 0.3, push.z);
                        target.hurtMarked = true;
                    }
                } else {
                    // a l'interieur, le froid ronge sans cesse
                    strike(target, 2, 0);
                }
                // plus lent a marcher, plus lent a frapper
                slow(target, 30, 2);
                target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 30, 2, false, false), owner);
                target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 30, 1, false, false), owner);
            }
        }
        for (Projectile shot : level().getEntitiesOfClass(Projectile.class, new AABB(position(), position()).inflate(radius + 3, 12, radius + 3))) {
            double distance = shot.position().subtract(position()).horizontalDistance();
            if (shot.getOwner() == owner || distance < radius - 1.5 || distance > radius + 1.5) continue;
            puff(shot.position(), 8);
            shot.discard();
        }
        for (int i = 0; i < 10; i++) {
            double a = random.nextDouble() * Math.PI * 2;
            spray(ParticleTypes.SNOWFLAKE, position().add(Math.cos(a) * radius, 1 + random.nextDouble() * 9, Math.sin(a) * radius), 3, 0.6, 0.02);
        }
        spray(ParticleTypes.SNOWFLAKE, position().add(0, 3, 0), 25, radius * 0.55, 0.04);
        if (life % 15 == 1) play(SoundEvents.BREEZE_IDLE_GROUND, 3F, 0.5F);
        if (life >= BIG_TIME) discard();
    }
}
