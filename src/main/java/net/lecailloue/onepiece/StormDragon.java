package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;

/**
 * Le dragon des tempetes : un boss volant de 500 points de vie et de trente blocs de long (modele storm_dragon, voir
 * tools/dragonconvert.py). En vol il file comme un serpent : son corps passe la ou sa tete est passee. Il tourne autour de
 * sa proie, fond sur elle, puis s'enroule pres d'elle pour cracher du feu ou appeler la foudre ; il reste alors un instant
 * a portee d'epee. Sous la moitie de sa vie, il enchaine les deux.
 */
public class StormDragon extends Mob implements Enemy {
    public static final int NONE = 0, BREATH = 1, STORM = 2;
    /** Les deux attaques animees durent quatre secondes et demie ; le jet de feu et le rugissement y ont leur moment. */
    public static final int ACTION_TIME = 90, FIRE_FROM = 22, FIRE_TO = 68, ROAR_AT = 27, DEATH_TIME = 80;
    public static final float WIDTH = 4.6F, HEIGHT = 4.6F;
    /** Combien de blocs de corps suivent le poitrail. */
    public static final float TAIL = 25;

    private static final EntityDataAccessor<Boolean> FLYING = SynchedEntityData.defineId(StormDragon.class, EntityDataSerializers.BOOLEAN);
    /** Numero d'ordre * 4 + attaque : tout changement lance l'animation. */
    private static final EntityDataAccessor<Integer> ACTION = SynchedEntityData.defineId(StormDragon.class, EntityDataSerializers.INT);

    private enum Phase { WAKE, PATROL, CIRCLE, DIVE, LAND, ATTACK, REST }

    /** Un point marque au sol : la foudre y tombe quand le compte arrive a zero. */
    private static final class Mark {
        final Vec3 at;
        int left;

        Mark(Vec3 at, int left) {
            this.at = at;
            this.left = left;
        }
    }

    private final ServerBossEvent bar = new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.BLUE, BossEvent.BossBarOverlay.NOTCHED_10);
    private final Part[] parts;
    /** Le chemin parcouru, pour que le corps suive la tete (des deux cotes). */
    public final Trail trail = new Trail();

    private Phase phase = Phase.WAKE;
    private int timer, length, passed, calm, next = BREATH, sequence;
    private boolean enraged, combo;
    private double pace = 0.3, spin = 1;
    /** L'assiette voulue : le jeu remet la tete des monstres a plat a chaque tick, on la garde donc ici. */
    private float tilt;
    private Vec3 home, spot = Vec3.ZERO;
    private final Set<Integer> struck = new HashSet<>();
    private final List<Mark> marks = new ArrayList<>();
    /** Ne au-dessus de l'ile de la foudre ou dans un orage : il ne reste pas dans la sauvegarde (voir StormLair). */
    public boolean wild;

    /** Cote client : 1 quand le sol est tout pres ; le corps ondule alors moins, pour ne pas passer dessous. */
    public float near, nearO;
    /** 0 : enroule sur place, 1 : etire en plein vol ; et la meme chose au tick d'avant. */
    private float fly, flyO;
    /** Cote client : l'attaque en cours, le tick ou elle a commence, et l'avance de l'ondulation. */
    public int action, actionStart = -999;
    public float stride, strideO;

    public StormDragon(EntityType<? extends StormDragon> type, Level level) {
        super(type, level);
        noPhysics = true;
        noCulling = true;
        setNoGravity(true);
        setPersistenceRequired();
        xpReward = 500;
        bar.setDarkenScreen(true);
        parts = new Part[7];
        for (int i = 0; i < parts.length; i++) parts[i] = new Part(this, i == 0 ? 2.8F : 2.3F, i == 0 ? 2.6F : 2.3F);
        // les zones de frappe portent les numeros qui suivent celui du dragon
        setId(ENTITY_COUNTER.getAndAdd(parts.length + 1) + 1);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 500)
                .add(Attributes.MOVEMENT_SPEED, 0.6)
                .add(Attributes.ATTACK_DAMAGE, 13)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.FOLLOW_RANGE, 72);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(FLYING, false).define(ACTION, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!ACTION.equals(key) || !level().isClientSide) return;
        action = entityData.get(ACTION) & 3;
        actionStart = tickCount;
    }

    // ------------------------------------------------------------------ zones de frappe

    /** La tete ou un morceau du corps : le frapper, c'est frapper le dragon. */
    public static final class Part extends net.neoforged.neoforge.entity.PartEntity<StormDragon> {
        private final EntityDimensions size;

        Part(StormDragon dragon, float width, float height) {
            super(dragon);
            size = EntityDimensions.scalable(width, height);
            refreshDimensions();
        }

        /** Place le centre de la zone. */
        private void centre(Vec3 at) {
            xo = xOld = getX();
            yo = yOld = getY();
            zo = zOld = getZ();
            setPos(at.x, at.y - size.height() / 2, at.z);
        }

        @Override protected void defineSynchedData(SynchedEntityData.Builder builder) {}

        @Override protected void readAdditionalSaveData(CompoundTag tag) {}

        @Override protected void addAdditionalSaveData(CompoundTag tag) {}

        @Override public boolean isPickable() { return true; }

        @Override public boolean hurt(DamageSource source, float amount) { return !isInvulnerableTo(source) && getParent().hurt(source, amount); }

        @Override public boolean is(Entity entity) { return this == entity || getParent() == entity; }

        @Override public Packet<ClientGamePacketListener> getAddEntityPacket(ServerEntity entity) { throw new UnsupportedOperationException(); }

        @Override public EntityDimensions getDimensions(Pose pose) { return size == null ? super.getDimensions(pose) : size; }

        @Override public boolean shouldBeSaved() { return false; }
    }

    @Override
    public void setId(int id) {
        super.setId(id);
        if (parts != null) for (int i = 0; i < parts.length; i++) parts[i].setId(id + i + 1);
    }

    @Override public boolean isMultipartEntity() { return true; }

    @Override public net.neoforged.neoforge.entity.PartEntity<?>[] getParts() { return parts; }

    /** Enroule, les zones entourent le poitrail ; en vol, elles s'espacent le long du chemin. */
    private void placeParts() {
        Vec3 chest = position().add(0, 2.3, 0), look = look(), flat = Vec3.directionFromRotation(0, getYRot());
        float w = smooth(fly);
        parts[0].centre(chest.add(flat.scale(1.0)).add(0, 1.5, 0).lerp(chest.add(look.scale(3.4)).add(0, 0.9, 0), w));
        for (int i = 1; i < parts.length; i++) {
            float turn = (getYRot() + 90 + i * 60) * Mth.DEG_TO_RAD;
            Vec3 coil = position().add(-Mth.sin(turn) * 2, 1.2, Mth.cos(turn) * 2), path = trail.at(i * 3.6F, 1);
            parts[i].centre(path == null ? coil : coil.lerp(path.add(0, 2.3, 0), w));
        }
    }

    // ------------------------------------------------------------------ le chemin

    /** Le chemin du poitrail, tick par tick : la distance parcourue, la place, le cap et l'assiette. */
    public static final class Trail {
        private static final int SIZE = 160;
        private final float[] dist = new float[SIZE], yaw = new float[SIZE], pitch = new float[SIZE];
        private final Vec3[] at = new Vec3[SIZE];
        private int last = -1, count;

        private int slot(int ago) { return Math.floorMod(last - ago, SIZE); }

        public void add(Vec3 here, float yRot, float xRot) {
            float total = 0, turn = yRot;
            if (count > 0) {
                double step = here.distanceTo(at[last]);
                // un saut (teleportation) efface tout
                if (step > 12) count = 0;
                else {
                    total = dist[last] + (float) step;
                    turn = yaw[last] + Mth.wrapDegrees(yRot - yaw[last]);
                }
            }
            last = (last + 1) % SIZE;
            count = Math.min(count + 1, SIZE);
            dist[last] = total;
            yaw[last] = turn;
            pitch[last] = xRot;
            at[last] = here;
        }

        public boolean empty() { return count < 2; }

        /** Le nombre de ticks (avec sa fraction) depuis que le poitrail etait "back" blocs plus tot sur le chemin. */
        private float ago(float back, float partialTick) {
            float wanted = Mth.lerp(partialTick, dist[slot(1)], dist[last]) - back;
            int i = 0;
            while (i < count - 1 && dist[slot(i)] > wanted) i++;
            if (i == 0) return 1 - partialTick;
            float near = dist[slot(i - 1)], far = dist[slot(i)];
            return i - 1 + (near - far > 1e-5F ? Mth.clamp((near - wanted) / (near - far), 0, 1) : 1);
        }

        private static float mix(float[] v, int near, int far, float f) { return v[near] + (v[far] - v[near]) * f; }

        /** Le cap et l'assiette a cet endroit du chemin (en degres, sans saut de 360). */
        public float[] heading(float back, float partialTick) {
            float a = ago(back, partialTick);
            int i = Math.min((int) a, count - 1), j = Math.min(i + 1, count - 1);
            return new float[]{mix(yaw, slot(i), slot(j), a - (int) a), mix(pitch, slot(i), slot(j), a - (int) a)};
        }

        Vec3 at(float back, float partialTick) {
            if (empty()) return null;
            float a = ago(back, partialTick);
            int i = Math.min((int) a, count - 1), j = Math.min(i + 1, count - 1);
            return at[slot(i)].lerp(at[slot(j)], a - (int) a);
        }
    }

    // ------------------------------------------------------------------ vie de tous les jours

    /** 0 enroule, 1 en vol. */
    public float flight(float partialTick) { return smooth(Mth.lerp(partialTick, flyO, fly)); }

    private static float smooth(float k) {
        k = Mth.clamp(k, 0, 1);
        return k * k * (3 - 2 * k);
    }

    private Vec3 look() { return Vec3.directionFromRotation(level().isClientSide ? getXRot() : tilt, getYRot()); }

    @Override
    public void tick() {
        super.tick();
        flyO = fly;
        fly = Mth.clamp(fly + (entityData.get(FLYING) ? 0.055F : -0.055F), 0, 1);
        trail.add(position(), getYRot(), getXRot());
        placeParts();
        if (level().isClientSide) sparkle();
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!level().isClientSide && isAlive() && !isNoAi()) think();
        yBodyRot = getYRot();
    }

    /** Il traverse tout et ne tombe jamais ; le client suit simplement les positions du serveur. */
    @Override
    public void travel(Vec3 input) {
        if (!level().isClientSide && !isNoAi()) move(MoverType.SELF, getDeltaMovement());
    }

    @Override public boolean isPushable() { return false; }

    @Override protected void doPush(Entity entity) {}

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean canUsePortal(boolean passengers) { return false; }

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override public boolean shouldBeSaved() { return !wild && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    @Override public void thunderHit(ServerLevel level, LightningBolt bolt) {}

    /** Le modele depasse de beaucoup la boite du poitrail. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(28); }

    @Override public boolean shouldRenderAtSqrDistance(double distance) { return distance < 256 * 256; }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.DROWN) || source.is(DamageTypes.FALL) || source.is(DamageTypes.CRAMMING)
                || source.is(DamageTypes.LIGHTNING_BOLT) || source.getEntity() == this) return false;
        boolean hurt = super.hurt(source, amount);
        if (hurt && !level().isClientSide && source.getEntity() instanceof LivingEntity striker && prey(striker) && (!prey(getTarget()) || random.nextInt(3) == 0)) setTarget(striker);
        return hurt;
    }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.ENDER_DRAGON_GROWL; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ENDER_DRAGON_HURT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.ENDER_DRAGON_DEATH; }

    @Override public int getAmbientSoundInterval() { return 260; }

    @Override public float getVoicePitch() { return 1.1F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 4; }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        bar.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bar.removePlayer(player);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (home != null) {
            tag.putDouble("HomeX", home.x);
            tag.putDouble("HomeY", home.y);
            tag.putDouble("HomeZ", home.z);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("HomeX")) home = new Vec3(tag.getDouble("HomeX"), tag.getDouble("HomeY"), tag.getDouble("HomeZ"));
        bar.setName(getDisplayName());
        phase = Phase.PATROL;
    }

    // ------------------------------------------------------------------ cerveau

    private void go(Phase phase) {
        this.phase = phase;
        timer = 0;
        calm = 0;
        passed = 0;
    }

    private void fly(boolean on) { entityData.set(FLYING, on); }

    /** Lance une des deux attaques animees (aussi appele par les tests). */
    public void act(int kind) {
        entityData.set(FLYING, false);
        entityData.set(ACTION, ++sequence * 4 + kind);
        next = kind;
        spot = position();
        go(Phase.ATTACK);
    }

    /** Pour les photos de test : en vol ou enroule. */
    public void pose(boolean flying) { fly(flying); }

    /** Pour les tests : il fond tout de suite sur sa proie. */
    public void pounce() { go(Phase.DIVE); }

    /** Pour les tests : il vient se poser pres de sa proie pour cette attaque. */
    public void come(int kind) {
        next = kind;
        go(Phase.LAND);
    }

    /** Une proie possible : vivante, pas trop loin, et pas en mode creatif. */
    private boolean prey(LivingEntity e) {
        return e != null && e != this && e.isAlive() && !e.isRemoved() && e.level() == level() && e.distanceToSqr(this) < 96 * 96
                && !(e instanceof StormDragon) && !(e instanceof Player player && (player.isCreative() || player.isSpectator()));
    }

    /** Il ne blesse que sa proie et les joueurs : le betail et les autres betes ne risquent rien. */
    private boolean foe(LivingEntity e) { return prey(e) && (e == getTarget() || e instanceof Player); }

    private LivingEntity hunt() {
        if (prey(getTarget())) return getTarget();
        LivingEntity best = null;
        double near = 72 * 72;
        for (Player player : level().players()) {
            double d = player.distanceToSqr(this);
            if (d < near && prey(player)) {
                near = d;
                best = player;
            }
        }
        setTarget(best);
        return best;
    }

    private void think() {
        bar.setProgress(getHealth() / getMaxHealth());
        if (home == null) home = position().add(0, 14, 0);
        if (wild && tickCount % 40 == 0 && level().getNearestPlayer(this, 220) == null) {
            discard();
            return;
        }
        LivingEntity prey = hunt();
        if (!enraged && getHealth() < getMaxHealth() / 2) {
            enraged = true;
            next = STORM;
        }
        timer++;
        if (prey == null && phase != Phase.WAKE && phase != Phase.ATTACK && phase != Phase.PATROL) go(Phase.PATROL);
        switch (phase) {
            case WAKE -> {
                fly(false);
                settle(position(), prey == null ? getYRot() : yawTo(prey.position()), 5);
                if (timer == 8) roar(1);
                if (timer > 44) go(prey == null ? Phase.PATROL : Phase.CIRCLE);
            }
            case PATROL -> {
                fly(true);
                around(home, 26, 0, 0.5);
                if (prey != null && timer > 20) {
                    roar(1.1F);
                    go(Phase.CIRCLE);
                }
            }
            case CIRCLE -> {
                if (timer == 1) {
                    spin = random.nextBoolean() ? 1 : -1;
                    length = (enraged ? 45 : 80) + random.nextInt(50);
                }
                fly(true);
                around(prey.position(), 18, 11, enraged ? 0.75 : 0.62);
                if (timer >= length) choose(prey);
            }
            case DIVE -> dive(prey);
            case LAND -> land(prey);
            case ATTACK -> {
                settle(spot, prey == null ? getYRot() : yawTo(prey.position()), next == BREATH ? enraged ? 3.2F : 2.2F : 3);
                if (timer == 1 && entityData.get(ACTION) % 4 == NONE) act(next);
                if (next == BREATH) breath(timer);
                else storm(timer);
                if (timer >= ACTION_TIME) {
                    entityData.set(ACTION, ++sequence * 4);
                    go(Phase.REST);
                }
            }
            case REST -> {
                settle(spot, yawTo(prey.position()), 3);
                if (timer < (enraged ? 12 : 30)) break;
                // enrage, il enchaine une fois avec l'autre attaque
                if (enraged && !combo) {
                    combo = true;
                    next = next == BREATH ? STORM : BREATH;
                    go(Phase.LAND);
                } else {
                    combo = false;
                    next = next == BREATH ? STORM : BREATH;
                    go(Phase.CIRCLE);
                }
            }
        }
        strikeMarks();
        // la tete se tourne vers la proie, sauf quand l'animation la guide
        float turn = prey == null || phase == Phase.ATTACK ? 0 : Mth.clamp(Mth.wrapDegrees(yawTo(prey.position()) - getYRot()), -50, 50);
        yHeadRot = getYRot() + turn;
    }

    private void choose(LivingEntity prey) {
        boolean covered = surface(prey.getX(), prey.getZ()) > prey.getY() + 4;
        // proie sous un toit : seul l'orage peut encore l'inquieter
        if (covered) next = STORM;
        else if (random.nextFloat() < 0.4F && hasLineOfSight(prey)) {
            go(Phase.DIVE);
            return;
        }
        go(Phase.LAND);
    }

    private double surface(double x, double z) { return level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(x), Mth.floor(z)); }

    private float yawTo(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    /** Vole vers ce point en virant doucement, comme un serpent. */
    private void glide(Vec3 goal, double speed, float agility) {
        Vec3 to = goal.subtract(position());
        float pitch = (float) (-Mth.atan2(to.y, to.horizontalDistance()) * Mth.RAD_TO_DEG);
        setYRot(Mth.approachDegrees(getYRot(), yawTo(goal), agility));
        tilt = Mth.approachDegrees(tilt, Mth.clamp(pitch, -48, 48), agility * 0.7F);
        setXRot(tilt);
        pace += (speed - pace) * 0.1;
        setDeltaMovement(look().scale(pace));
    }

    /** Tourne autour de ce point, au-dessus du terrain. */
    private void around(Vec3 centre, double radius, double high, double speed) {
        double a = Math.atan2(getZ() - centre.z, getX() - centre.x) + spin * 0.75;
        double x = centre.x + Math.cos(a) * radius, z = centre.z + Math.sin(a) * radius, wave = Math.sin(tickCount * 0.045) * 2.5;
        glide(new Vec3(x, Math.max(centre.y + high + wave, Math.max(surface(x, z), surface(getX(), getZ())) + 5), z), speed, 5);
    }

    /** S'arrete en douceur a cet endroit, tourne vers ce cap. */
    private void settle(Vec3 at, float yaw, float agility) {
        Vec3 gap = at.subtract(position());
        double far = gap.length();
        setDeltaMovement(getDeltaMovement().lerp(gap.scale(Math.min(0.14, 0.75 / Math.max(far, 0.001))), 0.3));
        tilt = Mth.approachDegrees(tilt, 0, 4);
        setXRot(tilt);
        setYRot(Mth.approachDegrees(getYRot(), yaw, agility));
        pace = 0.25;
    }

    private void roar(float pitch) { playSound(SoundEvents.ENDER_DRAGON_GROWL, 6, pitch); }

    // ------------------------------------------------------------------ attaque 1 : le pique

    private void dive(LivingEntity prey) {
        fly(true);
        if (timer == 1) {
            struck.clear();
            roar(1.3F);
        }
        Vec3 look = look();
        if (passed == 0) {
            Vec3 aim = prey.position().add(prey.getDeltaMovement().multiply(4, 0, 4)).add(0, -0.3, 0), to = aim.subtract(position());
            double far = to.length();
            glide(aim, timer < 12 ? 0.6 : enraged ? 1.35 : 1.15, 6.5F);
            if (far < 3 || timer > 12 && far < 14 && to.normalize().dot(look) < 0.1 || timer > 100) passed = 1;
        } else {
            glide(position().add(look.x * 16, 9, look.z * 16), 1, 4);
            if (++passed > 28) go(Phase.CIRCLE);
        }
        if (timer % 3 == 0) playSound(SoundEvents.ENDER_DRAGON_FLAP, 3, 0.7F);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.6).expandTowards(look.scale(3)), this::foe)) {
            if (!struck.add(e.getId())) continue;
            if (!e.hurt(damageSources().mobAttack(this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE))) continue;
            e.setDeltaMovement(e.getDeltaMovement().add(look.x * 1.1, 0.55, look.z * 1.1));
            e.hurtMarked = true;
        }
    }

    // ------------------------------------------------------------------ se poser

    /** Il vient s'enrouler pres de sa proie : au ras du sol pour le feu, un peu plus haut et plus loin pour la foudre. */
    private void land(LivingEntity prey) {
        if (timer == 1 || timer % 10 == 0 && calm == 0) {
            Vec3 side = position().subtract(prey.position()).multiply(1, 0, 1);
            side = side.lengthSqr() < 0.1 ? new Vec3(1, 0, 0) : side.normalize();
            Vec3 at = prey.position().add(side.scale(next == BREATH ? 6.4 : 9.5));
            spot = new Vec3(at.x, Mth.clamp(surface(at.x, at.z), prey.getY() - 3, prey.getY() + 3) + (next == BREATH ? 0.1 : 2.2), at.z);
        }
        double far = position().distanceTo(spot);
        if (far > 8 && calm == 0) {
            fly(true);
            glide(spot.add(0, 1, 0), 0.65, 6.5F);
            // il tourne en rond sans arriver : il se pose quand meme
            if (timer > 120) calm = 1;
            return;
        }
        fly(false);
        settle(spot, yawTo(prey.position()), 7);
        if (++calm > 20 && far < 1.5 || calm > 90) act(next);
    }

    // ------------------------------------------------------------------ attaque 2 : le souffle de feu

    /** L'ecart du jet, en degres, a droite (+) ou a gauche (-) : le meme balayage que l'animation. */
    public static float sweep(float age) { return -10 * Mth.cos((age - 36) * Mth.PI / 20); }

    /** La gueule, d'ou part le feu. */
    public Vec3 mouth() { return position().add(Vec3.directionFromRotation(0, getYRot()).scale(2.65)).add(0, 2.45, 0); }

    private void breath(int t) {
        if (t == 2) playSound(SoundEvents.ENDER_DRAGON_GROWL, 3, 1.6F);
        if (t < FIRE_FROM || t > FIRE_TO) return;
        if (t % 4 == 2) playSound(SoundEvents.BLAZE_SHOOT, 3, 0.55F + random.nextFloat() * 0.15F);
        if (t < FIRE_FROM + 4 || t % 5 != 0) return;
        Vec3 mouth = mouth();
        float aim = getYRot() + sweep(t);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(13, 5, 13), this::foe)) {
            Vec3 to = e.getBoundingBox().getCenter().subtract(mouth);
            double flat = to.horizontalDistance();
            float off = Math.abs(Mth.wrapDegrees((float) (Mth.atan2(-to.x, to.z) * Mth.RAD_TO_DEG) - aim));
            // le jet s'elargit : de pres il touche presque tout ce qui est devant
            if (flat > 12.5 || off > 13 + 50 / Math.max(1.5, flat) || to.y > 2.5 || to.y < -6) continue;
            if (level().clip(new ClipContext(mouth, e.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) continue;
            if (e.hurt(damageSources().inFire(), 5)) e.igniteForSeconds(4);
        }
    }

    // ------------------------------------------------------------------ attaque 3 : la foudre

    private void storm(int t) {
        if (t == 2) playSound(SoundEvents.ENDER_DRAGON_GROWL, 3, 0.6F);
        if (t == ROAR_AT) {
            roar(0.8F);
            playSound(SoundEvents.TRIDENT_THUNDER.value(), 6, 0.8F);
        }
        // elle vise l'endroit ou l'on est : il faut bouger pendant que les etincelles tournent au sol
        if (t == 28 || t == 42 || t == 56 || enraged && (t == 35 || t == 49 || t == 63)) {
            for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(48), this::foe)) marks.add(new Mark(e.position(), 16));
        }
        if (t >= 30 && t <= 66 && t % 6 == 0) {
            double a = random.nextDouble() * Math.PI * 2, d = 5 + random.nextDouble() * 9, x = getX() + Math.cos(a) * d, z = getZ() + Math.sin(a) * d;
            marks.add(new Mark(new Vec3(x, Math.min(surface(x, z), getY() + 6), z), 10));
        }
    }

    private void strikeMarks() {
        if (marks.isEmpty() || !(level() instanceof ServerLevel server)) return;
        for (Iterator<Mark> it = marks.iterator(); it.hasNext(); ) {
            Mark mark = it.next();
            if (--mark.left > 0) {
                if (mark.left % 2 == 0) for (int i = 0; i < 6; i++) {
                    double a = i * Math.PI / 3 + mark.left * 0.35, r = 0.5 + mark.left * 0.11;
                    server.sendParticles(ParticleTypes.ELECTRIC_SPARK, mark.at.x + Math.cos(a) * r, mark.at.y + 0.15, mark.at.z + Math.sin(a) * r, 1, 0, 0.05, 0, 0);
                }
                continue;
            }
            it.remove();
            bolt(server, mark.at);
            for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(mark.at, mark.at).inflate(2.3, 3, 2.3), this::foe)) {
                if (e.hurt(damageSources().lightningBolt(), 9)) e.igniteForSeconds(2);
            }
        }
    }

    /** Un eclair qui se voit et s'entend, mais n'allume rien : les constructions ne risquent rien. */
    static void bolt(ServerLevel level, Vec3 at) {
        LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(level);
        if (bolt == null) return;
        bolt.moveTo(at);
        bolt.setVisualOnly(true);
        level.addFreshEntity(bolt);
    }

    // ------------------------------------------------------------------ mort

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel server) {
            entityData.set(ACTION, ++sequence * 4);
            fly(false);
            marks.clear();
            if (wild) net.lecailloue.onepiece.world.StormLair.slain(server);
        }
    }

    /** Il s'eleve dans un dernier orage et se dissipe. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        setPos(getX(), getY() + 0.03, getZ());
        if (deathTime % 8 == 1) {
            double a = random.nextDouble() * Math.PI * 2, d = 2 + random.nextDouble() * 5, x = getX() + Math.cos(a) * d, z = getZ() + Math.sin(a) * d;
            bolt(server, new Vec3(x, Math.min(surface(x, z), getY() + 4), z));
        }
        server.sendParticles(ParticleTypes.ELECTRIC_SPARK, getX(), getY() + 2, getZ(), 14, 2.2, 1.6, 2.2, 0.3);
        server.sendParticles(ParticleTypes.CLOUD, getX(), getY() + 1.5, getZ(), 5, 2, 1.2, 2, 0.03);
        if (deathTime < DEATH_TIME) return;
        server.sendParticles(ParticleTypes.EXPLOSION_EMITTER, getX(), getY() + 2, getZ(), 2, 1, 1, 1, 0);
        server.playSound(null, getX(), getY(), getZ(), SoundEvents.LIGHTNING_BOLT_THUNDER, SoundSource.HOSTILE, 8, 0.7F);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ cote client

    /** De 0 (le sol est loin) a 1 (les pieds y touchent). */
    public static float nearGround(Level level, Entity body) {
        Vec3 feet = body.position();
        HitResult hit = level.clip(new ClipContext(feet.add(0, 1.5, 0), feet.add(0, -3.5, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, body));
        return hit.getType() == HitResult.Type.MISS ? 0 : (float) Mth.clamp((3.2 - (feet.y - hit.getLocation().y)) / 2.7, 0, 1);
    }

    /** Un tick de flammes, de la gueule vers ce point ; "carry" est l'elan du dragon, "power" allonge le jet. */
    public static void flames(Level level, Vec3 mouth, Vec3 way, Vec3 carry, float power, int age) {
        net.minecraft.util.RandomSource random = level.random;
        for (int i = 0; i < 18; i++) {
            double v = (0.5 + random.nextDouble() * 0.45) * power, s = 0.09;
            Vec3 go = way.add(random.nextGaussian() * s, random.nextGaussian() * s * 0.7 + 0.05, random.nextGaussian() * s).scale(v).add(carry.scale(0.8)), at = mouth.add(way.scale(1 + random.nextDouble() * 3));
            level.addParticle(i == 17 && age % 4 == 0 ? ParticleTypes.LAVA : i == 16 ? ParticleTypes.SMOKE : ParticleTypes.FLAME, true, at.x, at.y, at.z, go.x, go.y, go.z);
        }
    }

    /** Un tick d'etincelles autour du dragon qui appelle la foudre. */
    public static void sparks(Level level, Vec3 feet) {
        net.minecraft.util.RandomSource random = level.random;
        for (int i = 0; i < 5; i++) {
            level.addParticle(ParticleTypes.ELECTRIC_SPARK, true, feet.x + (random.nextDouble() - 0.5) * 7, feet.y + random.nextDouble() * 6, feet.z + (random.nextDouble() - 0.5) * 7,
                    random.nextGaussian() * 0.4, random.nextGaussian() * 0.4, random.nextGaussian() * 0.4);
        }
    }

    /** Une bouffee de nuage quelque part le long du corps en vol. */
    public static void wisp(Level level, Trail trail) {
        net.minecraft.util.RandomSource random = level.random;
        Vec3 at = trail.at(4 + random.nextFloat() * (TAIL - 6), 1);
        level.addParticle(ParticleTypes.CLOUD, true, at.x + random.nextGaussian(), at.y + 1.5 + random.nextGaussian(), at.z + random.nextGaussian(), 0, 0, 0);
    }

    /** La hauteur du sol sous ce point. */
    static double floor(ServerLevel level, Vec3 at) {
        return level.clip(new ClipContext(at.add(0, 3, 0), at.add(0, -24, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, net.minecraft.world.phys.shapes.CollisionContext.empty())).getLocation().y;
    }

    /** Avance de l'ondulation, flammes du souffle, etincelles de l'orage. */
    private void sparkle() {
        strideO = stride;
        double speed = Math.sqrt(distanceToSqr(xo, yo, zo));
        stride += (0.55F + 0.9F * (float) Math.min(speed, 1.6)) / 20F;
        nearO = near;
        near += (nearGround(level(), this) - near) * 0.2F;
        int age = tickCount - actionStart;
        if (action == BREATH && age >= FIRE_FROM && age <= FIRE_TO) flames(level(), mouth(), Vec3.directionFromRotation(24, getYRot() + sweep(age)), Vec3.ZERO, 1, age);
        if (action == STORM && age > 8 && age < 74) sparks(level(), position());
        if (fly > 0.6F && !trail.empty()) wisp(level(), trail);
    }
}
