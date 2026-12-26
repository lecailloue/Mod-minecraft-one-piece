package net.lecailloue.onepiece.ship;

import java.util.UUID;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Une capsule de plongee de la Raie d'Orage : un petit sous-marin a deux places. Elle va ou regarde celui qui la pilote ; on y respire, on y voit
 * clair, et sa coque prend les coups a la place de ceux qui sont dedans. Abimee, elle se repare avec des lingots de fer.
 */
public final class Capsule extends Entity {
    public static final float WHOLE = 100;
    /** L'etat de sa coque ; laquelle des deux elle est (0 : celle de la potence, 1 : celle de la baie). */
    private static final EntityDataAccessor<Float> HULL = SynchedEntityData.defineId(Capsule.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> WHICH = SynchedEntityData.defineId(Capsule.class, EntityDataSerializers.INT);

    private UUID home;
    /** Cote client, celui qui pilote : ce que disent ses touches. */
    public float ahead;
    public boolean rise, sink;
    private int steps, greet;
    private double goalX, goalY, goalZ, goalYaw, goalPitch;

    public Capsule(EntityType<? extends Capsule> type, Level level) { super(type, level); }

    Capsule(ShipEntity ship, int which, Vec3 at, float hull) {
        this(OnePieceMod.CAPSULE.get(), ship.level());
        home = ship.getUUID();
        entityData.set(WHICH, which);
        entityData.set(HULL, hull);
        setPos(at);
        setYRot(ship.getYRot());
        yRotO = getYRot();
    }

    public float hull() { return entityData.get(HULL); }

    public int which() { return entityData.get(WHICH); }

    /** Son bateau, s'il est dans les parages. */
    private ShipEntity ship() {
        for (ShipEntity ship : ShipDeck.fleet(level())) if (ship.getUUID().equals(home) && ship.level() == level() && !ship.isRemoved()) return ship;
        return null;
    }

    // ------------------------------------------------------------------ naviguer

    @Override
    public void tick() {
        super.tick();
        if (isControlledByLocalInstance()) {
            steps = 0;
            syncPacketPositionCodec(getX(), getY(), getZ());
            drive();
            move(MoverType.SELF, getDeltaMovement());
        } else if (steps > 0) {
            lerpPositionAndRotationStep(steps, goalX, goalY, goalZ, goalYaw, goalPitch);
            steps--;
        }
        if (level().isClientSide) {
            double dx = getX() - xo, dy = getY() - yo, dz = getZ() - zo;
            if (isInWater() && dx * dx + dy * dy + dz * dz > 0.01) for (int i = 0; i < 2; i++) {
                level().addParticle(ParticleTypes.BUBBLE, getX() - dx * 5 + random.nextGaussian() * 0.35, getY() + 0.9 + random.nextGaussian() * 0.35, getZ() - dz * 5 + random.nextGaussian() * 0.35, -dx * 0.3, 0.05, -dz * 0.3);
            }
            return;
        }
        for (Entity rider : getPassengers()) if (rider instanceof LivingEntity living) {
            living.setAirSupply(living.getMaxAirSupply());
            living.resetFallDistance();
            if (tickCount % 40 == 0 && hull() > 0) living.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER, 90, 0, true, false, false));
        }
        if (greet > 0 && --greet == 0) greet();
        if (tickCount % 40 == 0 && !isVehicle()) {
            // son bateau l'a deja rentree, ou en a une autre
            ShipEntity ship = ship();
            if (ship != null && !ship.gear.owns(this)) discard();
        }
    }

    /** Le poids, l'eau, et les ordres du pilote. */
    private void drive() {
        Vec3 v = getDeltaMovement();
        LivingEntity pilot = getControllingPassenger();
        double wet = Math.min(1, getFluidHeight(FluidTags.WATER) / getBbHeight());
        if (wet < 0.05) {
            setDeltaMovement(v.x * 0.96, v.y * 0.98 - 0.05, v.z * 0.96);
            return;
        }
        Vec3 push = Vec3.ZERO;
        float pitch = 0;
        if (pilot != null && hull() > 0) {
            push = pilot.getLookAngle().scale(0.052 * ahead).add(0, (rise ? 0.032 : 0) - (sink ? 0.032 : 0), 0);
            setYRot(Mth.rotLerp(0.16F, getYRot(), pilot.getYRot()));
            pitch = ahead * pilot.getXRot() * 0.8F;
        } else if (pilot != null) push = new Vec3(0, 0.02, 0); // en panne, elle remonte toute seule
        setXRot(Mth.lerp(0.12F, getXRot(), pitch));
        double up = v.y * 0.9 + push.y;
        // a la surface, elle flotte aux trois quarts dans l'eau
        if (wet < 0.75) up = Math.min(up, 0.12) - 0.09 * (0.75 - wet);
        setDeltaMovement(v.x * 0.9 + push.x, up, v.z * 0.9 + push.z);
    }

    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int count) {
        goalX = x;
        goalY = y;
        goalZ = z;
        goalYaw = yaw;
        goalPitch = pitch;
        steps = 6;
    }

    @Override
    public LivingEntity getControllingPassenger() { return getFirstPassenger() instanceof Player player ? player : super.getControllingPassenger(); }

    @Override
    protected boolean canAddPassenger(Entity passenger) { return getPassengers().size() < 2; }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity entity, EntityDimensions dimensions, float partial) {
        double along = getPassengers().size() < 2 ? 0 : getPassengers().indexOf(entity) == 0 ? 0.75 : -0.75;
        return new Vec3(0, 0.55, along).yRot(-getYRot() * Mth.DEG_TO_RAD);
    }

    // ------------------------------------------------------------------ y entrer, en sortir, la reparer

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (stack.is(Items.IRON_INGOT) && hull() < WHOLE) {
            if (!level().isClientSide) {
                entityData.set(HULL, Math.min(WHOLE, hull() + 34));
                stack.consume(1, player);
                playSound(SoundEvents.ANVIL_USE, 0.6F, 1.3F);
                player.displayClientMessage(Component.translatable("onepiecemod.bateau.capsule_reparee", Math.round(hull())), true);
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (player.isSecondaryUseActive() || !canAddPassenger(player)) return InteractionResult.PASS;
        if (level().isClientSide) return InteractionResult.SUCCESS;
        return board(player) ? InteractionResult.CONSUME : InteractionResult.PASS;
    }

    boolean board(Player player) {
        if (!player.startRiding(this)) return false;
        playSound(SoundEvents.IRON_TRAPDOOR_CLOSE, 0.8F, 0.7F);
        greet = 15;
        return true;
    }

    /** Le jeu ecrit d'abord comment descendre ; ceci vient juste apres. */
    private void greet() {
        Component help = hull() <= 0 ? Component.translatable("onepiecemod.bateau.capsule_en_panne")
                : Component.translatable("onepiecemod.bateau.capsule_aide", Component.keybind("key.jump"), Component.keybind("key.sprint"), Component.keybind("key.sneak"));
        for (Entity rider : getPassengers()) if (rider instanceof Player player) player.displayClientMessage(help, true);
    }

    @Override
    protected void removePassenger(Entity passenger) {
        super.removePassenger(passenger);
        // pres de son bateau, elle rentre a sa place ; celui qui quitte la partie dedans l'y retrouvera
        if (level().isClientSide || isRemoved() || !(passenger instanceof ServerPlayer player) || !player.isAlive() || player.hasDisconnected()) return;
        ShipEntity ship = ship();
        if (ship != null) ship.gear.leave(this, player);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || isRemoved() || hull() <= 0 || source.getEntity() != null && hasPassenger(source.getEntity())) return false;
        entityData.set(HULL, Math.max(0, hull() - amount));
        playSound(SoundEvents.IRON_GOLEM_DAMAGE, 1, 0.8F);
        if (hull() <= 0) {
            playSound(SoundEvents.IRON_GOLEM_DEATH, 1, 0.7F);
            for (Entity rider : getPassengers()) if (rider instanceof Player player) player.displayClientMessage(Component.translatable("onepiecemod.bateau.capsule_en_panne"), true);
        }
        return true;
    }

    // ------------------------------------------------------------------ ce que le jeu attend d'une entite

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) { builder.define(HULL, WHOLE).define(WHICH, 0); }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        if (tag.hasUUID("Bateau")) home = tag.getUUID("Bateau");
        entityData.set(WHICH, tag.getInt("Laquelle"));
        if (tag.contains("Coque")) entityData.set(HULL, tag.getFloat("Coque"));
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (home != null) tag.putUUID("Bateau", home);
        tag.putInt("Laquelle", which());
        tag.putFloat("Coque", hull());
    }

    @Override
    public boolean isPickable() { return !isRemoved(); }

    @Override
    public boolean isPushedByFluid() { return false; }

    @Override
    protected MovementEmission getMovementEmission() { return MovementEmission.NONE; }

    @Override
    public ItemStack getPickResult() { return ItemStack.EMPTY; }
}
