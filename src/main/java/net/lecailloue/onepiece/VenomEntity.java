package net.lecailloue.onepiece;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Tout le poison qui prend forme. Le geant de poison : un demon rouge et gluant de vingt blocs, dresse derriere son maitre douze secondes. Il ecrase du
 * poing ce qui est proche, lance des boules de poison sur ce qui est loin, souffle une brume, et charge quand on relance
 * la technique. BLOB est la boule qu'il lance. HYDRA est l'hydre a trois tetes : ses cous s'etirent jusqu'a la cible,
 * chaque tete mord (ou crache si c'est loin), puis les trois soufflent ensemble. CLOUD est le nuage d'ou sort un crane,
 * POOL la maree et ses tentacules, SPLASH l'eclaboussure d'un impact. Le dessin est dans VenomRenderer et VenomBits.
 */
public class VenomEntity extends PowerEntity {
    public static final int GIANT = 0, BLOB = 1, HYDRA = 2, SPLASH = 3, CLOUD = 4, POOL = 5;
    /** Actions envoyees au client : un poing, un lancer, la brume, la charge ; pour l'hydre, morsure, crachat, souffle. */
    public static final int SLAM = 1, THROW = 2, MIST = 3, CHARGE = 4, BITE = 5, SPIT = 6, BREATH = 7;
    public static final int LIFE = 240, BEAT = 14, HIT = 10, RELEASE = 8, MIST_TIME = 26, CHARGE_TIME = 24;
    public static final int HYDRA_LIFE = 112, BREATH_AT = 58, BREATH_TIME = 36;
    public static final int SPLASH_LIFE = 34, CLOUD_LIFE = 160, POOL_LIFE = 130;
    /** A quelle distance derriere le maitre il se tient. */
    public static final double BACK = 9, HYDRA_BACK = 10;
    /** Les trois gueules, en blocs : vers la droite, vers le haut, vers l'avant. */
    public static final double[][] MOUTH = {{0.2, 14, 9}, {11, 9.6, 8}, {-11, 10.2, 8}};

    private static final EntityDataAccessor<Vector3f> GOAL = SynchedEntityData.defineId(VenomEntity.class, EntityDataSerializers.VECTOR3);
    /** numero d'ordre * 64 + bras (ou tete) * 8 + action : tout changement lance l'animation. */
    private static final EntityDataAccessor<Integer> ACT = SynchedEntityData.defineId(VenomEntity.class, EntityDataSerializers.INT);

    static final DustParticleOptions FOG = new DustParticleOptions(new Vector3f(0.86F, 0.24F, 0.42F), 3.4F),
            RED_FOG = new DustParticleOptions(new Vector3f(0.84F, 0.14F, 0.28F), 3.2F),
            DROP = new DustParticleOptions(new Vector3f(0.85F, 0.06F, 0.16F), 1.5F);
    /** Combien de ticks il reste la : la recharge amelioree allonge sa vie. */
    private static final EntityDataAccessor<Integer> SPAN = SynchedEntityData.defineId(VenomEntity.class, EntityDataSerializers.INT);
    private static final Map<UUID, VenomEntity> GIANTS = new HashMap<>();

    /** Pour les photos de test : il reste ou il est, meme si son maitre s'eloigne. */
    public boolean still;
    private float power = 1;
    private int sequence, arm, charging = -1, misting = -1, chargeReady;
    private final int[] action = new int[3], since = {-99, -99, -99};
    private final Vec3[] goal = new Vec3[3];
    private LivingEntity prey;
    private Vec3 blown = Vec3.ZERO;
    private double aside;
    /** Une boule du crachat : petite, elle ne blesse que ce qu'elle touche et tombe moins vite. */
    private boolean small;
    private Vec3 from = Vec3.ZERO, to = Vec3.ZERO, bend = Vec3.ZERO;

    /** Cote client : quand chaque bras, la brume et la charge ont commence. */
    public final int[] armAct = new int[3], armStart = {-999, -999, -999};
    public final Vec3[] armGoal = {Vec3.ZERO, Vec3.ZERO, Vec3.ZERO};
    public int mistStart = -999, chargeStart = -999, breathStart = -999;
    public Vec3 breathGoal = Vec3.ZERO, breathOld = Vec3.ZERO;
    /** Cote client : les dernieres places d'une boule (sa trainee), et le relief sous une nappe. */
    public final Vec3[] trail = new Vec3[10];
    public float[] relief;
    public int reliefAt;

    public VenomEntity(EntityType<? extends VenomEntity> type, Level level) { super(type, level); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GOAL, new Vector3f()).define(ACT, 0).define(SPAN, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!ACT.equals(key) || !level().isClientSide) return;
        int act = entityData.get(ACT), kind = act & 7, side = Math.min(2, act >> 3 & 7);
        Vector3f g = entityData.get(GOAL);
        if (kind == SLAM || kind == THROW || kind == BITE || kind == SPIT) {
            armAct[side] = kind;
            armStart[side] = tickCount;
            armGoal[side] = new Vec3(g.x, g.y, g.z);
        } else if (kind == MIST) mistStart = tickCount;
        else if (kind == CHARGE) chargeStart = tickCount;
        else if (kind == BREATH) {
            breathStart = tickCount;
            breathGoal = breathOld = new Vec3(g.x, g.y, g.z);
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        if (kindId() == BLOB) {
            for (int i = trail.length - 1; i > 0; i--) trail[i] = trail[i - 1] == null ? position() : trail[i - 1];
            trail[0] = position();
        }
        if (kindId() != HYDRA) return;
        // le souffle suit la cible, et se voit : trois jets de poison
        int s = tickCount - breathStart;
        if (s < 0 || s > breathTime()) return;
        Vector3f g = entityData.get(GOAL);
        breathOld = breathGoal;
        breathGoal = breathGoal.lerp(new Vec3(g.x, g.y, g.z), 0.35);
        if (s < 9 || s > breathTime() - 7) return;
        for (double[] m : MOUTH) {
            Vec3 way = Vec3.directionFromRotation(0, getYRot()), mouth = position().add(-way.z * m[0] + way.x * m[2], m[1], way.x * m[0] + way.z * m[2]);
            for (int i = 0; i < 4; i++) {
                double k = random.nextDouble(), wide = 0.15 + 1.1 * k;
                Vec3 at = mouth.lerp(breathGoal, k).add((random.nextDouble() - 0.5) * wide, (random.nextDouble() - 0.5) * wide, (random.nextDouble() - 0.5) * wide);
                level().addAlwaysVisibleParticle(i % 3 == 0 ? DROP : RED_FOG, true, at.x, at.y, at.z, 0, 0, 0);
            }
        }
    }

    private void send(int kind, int side, Vec3 at) {
        entityData.set(GOAL, new Vector3f((float) at.x, (float) at.y, (float) at.z));
        entityData.set(ACT, ++sequence * 64 + side * 8 + kind);
    }

    // ------------------------------------------------------------------ appels

    public static VenomEntity of(ServerPlayer player) {
        VenomEntity giant = GIANTS.get(player.getUUID());
        return giant == null || giant.isRemoved() ? null : giant;
    }

    public static void summon(ServerPlayer player, float power) {
        dismiss(player);
        VenomEntity giant = new VenomEntity(OnePieceMod.VENOM.get(), player.level());
        Vec3 dir = EarthForm.flat(player);
        giant.init(player, GIANT, giant.floor(player.position().subtract(dir.scale(BACK)), player.getY()), dir);
        giant.power = power;
        giant.stretch(player);
        GIANTS.put(player.getUUID(), giant);
        player.level().addFreshEntity(giant);
        giant.sound(player.position(), SoundEvents.WARDEN_ROAR, 1.4F, 0.7F);
        giant.sound(player.position(), SoundEvents.SLIME_SQUISH, 1.8F, 0.4F);
    }

    /** L'hydre se dresse derriere son maitre, ou a cote du geant s'il est deja la. */
    public static void hydra(ServerPlayer player, float power, LivingEntity target) {
        VenomEntity hydra = new VenomEntity(OnePieceMod.VENOM.get(), player.level());
        Vec3 dir = EarthForm.flat(player);
        hydra.aside = of(player) == null ? 0 : 15;
        hydra.init(player, HYDRA, hydra.floor(hydra.post(player.position(), dir, HYDRA_BACK), player.getY()), dir);
        hydra.power = power;
        hydra.stretch(player);
        hydra.prey = target;
        player.level().addFreshEntity(hydra);
        hydra.sound(player.position(), SoundEvents.ENDER_DRAGON_GROWL, 1.1F, 1.2F);
        hydra.sound(player.position(), SoundEvents.SLIME_SQUISH, 1.8F, 0.5F);
    }

    /** La recharge amelioree de sa technique allonge aussi sa vie. */
    private void stretch(ServerPlayer player) {
        Move move = switch (kindId()) {
            case CLOUD -> Move.POISONCLOUD;
            case POOL -> Move.POISONPOOL;
            case HYDRA -> Move.POISONHYDRA;
            case GIANT -> Move.POISONGIANT;
            default -> null;
        };
        if (move != null) entityData.set(SPAN, Math.round(base(kindId()) * Skills.lasting(player, move)));
    }

    private static VenomEntity create(ServerPlayer player, int kind, Vec3 at, Vec3 way, float value) {
        VenomEntity venom = new VenomEntity(OnePieceMod.VENOM.get(), player.level());
        venom.init(player, kind, at, way);
        venom.setValue(value);
        venom.stretch(player);
        return venom;
    }

    /** Le crachat : trois boules en eventail. */
    static void shots(ServerPlayer player, float power) {
        Vec3 look = player.getLookAngle(), side = Vec3.directionFromRotation(0, player.getYRot() + 90);
        for (int i = -1; i <= 1; i++) {
            Vec3 speed = look.add(side.scale(i * 0.10)).normalize().scale(1.25).add(0, 0.06, 0);
            VenomEntity ball = create(player, BLOB, player.getEyePosition().add(look.scale(0.9)).add(side.scale(i * 0.3)).add(0, -0.25, 0), speed, 0.5F);
            ball.small = true;
            ball.power = power;
            ball.setDeltaMovement(speed);
            player.level().addFreshEntity(ball);
        }
    }

    /** Le nuage : il reste huit secondes, et son crane regarde celui qui l'a lance. */
    static void cloud(ServerPlayer player, Vec3 at, float radius) {
        Vec3 way = player.position().subtract(at).multiply(1, 0, 1);
        player.level().addFreshEntity(create(player, CLOUD, at, way.lengthSqr() < 0.01 ? EarthForm.flat(player) : way, radius));
    }

    /** La maree : elle part des pieds de son maitre et reste six secondes. */
    static void pool(ServerPlayer player, Vec3 at, float radius) {
        player.level().addFreshEntity(create(player, POOL, at, new Vec3(0, 0, 1), radius));
    }

    /** Le poison s'ecrase : une couronne de gouttes et une flaque qui s'efface vite. */
    private void splash(Vec3 at, float size) {
        if (owner instanceof ServerPlayer player) level().addFreshEntity(create(player, SPLASH, at, new Vec3(0, 0, 1), size));
    }

    /** L'endroit ou se tenir : derriere le maitre, et decale sur le cote si la place est prise. */
    private Vec3 post(Vec3 master, Vec3 dir, double back) {
        return master.subtract(dir.scale(back)).add(-dir.z * aside, 0, dir.x * aside);
    }

    /** Rappuyer pendant que le geant est la : il charge droit devant. Vrai si la touche est prise. */
    public static boolean charge(ServerPlayer player) {
        VenomEntity giant = of(player);
        if (giant == null) return false;
        if (giant.charging >= 0 || giant.age < 16 || giant.age > giant.span() - CHARGE_TIME - 6 || giant.age < giant.chargeReady) return true;
        Vec3 dir = EarthForm.flat(player), side = new Vec3(-dir.z, 0, dir.x);
        giant.charging = 0;
        giant.chargeReady = giant.age + 60;
        giant.from = giant.position();
        giant.to = player.position().add(dir.scale(15));
        // il contourne son maitre au lieu de lui passer dessus
        giant.bend = side.scale(giant.sequence % 2 == 0 ? 8 : -8);
        giant.direction = dir;
        giant.hit.clear();
        giant.send(CHARGE, 0, giant.to);
        giant.sound(giant.position(), SoundEvents.RAVAGER_ROAR, 1.8F, 0.6F);
        return true;
    }

    public static void dismiss(ServerPlayer player) {
        VenomEntity giant = GIANTS.remove(player.getUUID());
        if (giant != null && !giant.isRemoved()) giant.discard();
    }

    // ------------------------------------------------------------------ vie

    @Override protected int lifetime() { return span(); }

    /** Sa duree de vie, en ticks. */
    public int span() {
        int span = entityData.get(SPAN);
        return span > 0 ? span : base(kindId());
    }

    /** Une hydre qui vit plus longtemps souffle plus longtemps. */
    public int breathTime() { return BREATH_TIME + span() - HYDRA_LIFE; }

    private static int base(int kind) {
        return switch (kind) {
            case BLOB -> 60;
            case HYDRA -> HYDRA_LIFE;
            case SPLASH -> SPLASH_LIFE;
            case CLOUD -> CLOUD_LIFE;
            case POOL -> POOL_LIFE;
            default -> LIFE;
        };
    }

    /** Le sol sous ce point, ou la hauteur du maitre s'il n'y en a pas. */
    private Vec3 floor(Vec3 at, double y) {
        if (!(level() instanceof net.minecraft.server.level.ServerLevel server)) return at;
        int g = EarthForm.ground(server, at.x, y, at.z, 4);
        return new Vec3(at.x, g == EarthForm.NONE || Math.abs(g + 1 - y) > 6 ? y : g + 1, at.z);
    }

    @Override
    protected void act() {
        if (!(owner instanceof ServerPlayer master) || Powers.fruit(owner) != Fruit.DOKU) {
            discard();
            return;
        }
        age++;
        switch (kindId()) {
            case BLOB -> blob(master);
            case HYDRA -> hydra(master);
            case CLOUD -> cloud(master);
            case POOL -> pool(master);
            case SPLASH -> { }
            default -> giant(master);
        }
    }

    /** Une fois par seconde, le crane referme sa machoire : tous ceux qui sont dans le nuage sont ronges et ont le tournis. */
    private void cloud(ServerPlayer master) {
        int t = age - 1;
        double r = value() * Math.min(1, (t + 4) / 16.0);
        if (t % 3 == 0) scatter(RED_FOG, 3, r, 2.4);
        if (t % 20 != 10) return;
        for (LivingEntity e : PoisonForm.near(master, position(), r)) {
            PoisonForm.venom(e, 80, 1);
            e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 100, 0));
            e.invulnerableTime = 0;
            EarthForm.hurt(master, e, 2F, Vec3.ZERO, 0);
        }
        sound(position(), SoundEvents.EVOKER_FANGS_ATTACK, 0.7F, 0.55F);
    }

    /** La nappe ralentit et empoisonne tout ce qu'elle recouvre. */
    private void pool(ServerPlayer master) {
        int t = age - 1;
        double r = value() * Math.min(1, (t + 1) / 14.0) * Math.min(1, (span() - t) / 10.0);
        if (t % 2 == 0) scatter(DROP, 2, r, 0.5);
        if (t == 24 || t == 64 || t == 104) sound(position(), SoundEvents.SLIME_SQUISH, 1.3F, 0.4F);
        if (t % 10 != 5) return;
        for (LivingEntity e : PoisonForm.near(master, position(), r)) {
            PoisonForm.venom(e, 100, 1);
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 2));
            if (t % 20 != 5) continue;
            e.invulnerableTime = 0;
            EarthForm.hurt(master, e, 2F, Vec3.ZERO, 0);
        }
    }

    /** Quelques particules au hasard dans un disque. */
    private void scatter(DustParticleOptions dust, int count, double radius, double high) {
        for (int i = 0; i < count; i++) {
            double a = random.nextDouble() * Math.PI * 2, d = radius * Math.sqrt(random.nextDouble());
            spray(dust, position().add(Math.cos(a) * d, 0.2 + random.nextDouble() * high, Math.sin(a) * d), 1, 0.1, 0);
        }
    }

    private void giant(ServerPlayer master) {
        Vec3 dir = EarthForm.flat(master);
        if (charging >= 0) charging(master);
        else follow(master, dir, BACK);
        if (age % 10 == 1) {
            master.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 20, 0, true, false, false));
            master.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 20, 0, true, false, false));
        }
        master.fallDistance = 0;
        if (age % 2 == 0) {
            spray(FOG, position().add(0, 0.6, 0), 4, 3.4, 0);
            spray(DROP, position().add(0, 9, 0), 3, 3.2, 0);
        }
        if (age % 116 == 6 && age < span() - 40) {
            misting = 0;
            send(MIST, 0, position());
            sound(position(), SoundEvents.ENDER_DRAGON_GROWL, 1.2F, 0.6F);
        }
        if (misting >= 0) mist(master);
        if (charging < 0 && misting < 0 && age >= 34 && age < span() - 24 && (age - 34) % BEAT == 0) aim(master, still ? Vec3.directionFromRotation(0, getYRot()) : dir);
        for (int s = 0; s < 2; s++) {
            if (goal[s] == null) continue;
            int beat = age - since[s];
            if (action[s] == SLAM && beat == HIT) slam(master, goal[s], dir);
            if (action[s] == THROW && beat == RELEASE) launch(goal[s], s);
        }
    }

    /** Il suit son maitre en glissant. */
    private void follow(ServerPlayer master, Vec3 dir, double back) {
        if (still) return;
        Vec3 gap = floor(post(master.position(), dir, back), master.getY()).subtract(position());
        Vec3 step = gap.length() > 40 ? gap : gap.scale(Math.min(0.22, 1.6 / Math.max(1e-3, gap.length())));
        setPos(getX() + step.x, getY() + step.y, getZ() + step.z);
        setYRot(getYRot() + Mth.clamp(Mth.wrapDegrees(master.getYRot() - getYRot()) * 0.25F, -14, 14));
    }

    /** Trois tetes : chacune mord a son tour, ou crache si la cible est loin, puis elles soufflent toutes ensemble. */
    private void hydra(ServerPlayer master) {
        Vec3 dir = still ? Vec3.directionFromRotation(0, getYRot()) : EarthForm.flat(master);
        follow(master, dir, HYDRA_BACK);
        Vec3 front = position().add(dir.scale(HYDRA_BACK));
        if (prey == null || !prey.isAlive() || prey.isRemoved() || prey.position().distanceTo(front) > 40) prey = PoisonForm.nearest(master, front.add(dir.scale(8)), 14);
        if (age % 2 == 0) spray(RED_FOG, position().add(0, 0.6, 0), 5, 4, 0);
        for (int h = 0; h < 3; h++) {
            if (age == 14 + h * 10 && prey != null) {
                boolean far = prey.position().distanceTo(front) > 15;
                action[h] = far ? SPIT : BITE;
                since[h] = age;
                goal[h] = prey.position().add(0, Math.min(1.2, prey.getBbHeight() / 2), 0);
                send(action[h], h, goal[h]);
                sound(position().add(0, 9, 0), SoundEvents.RAVAGER_ATTACK, 1.5F, 0.7F + h * 0.12F);
            }
            if (goal[h] == null) continue;
            int beat = age - since[h];
            if (action[h] == BITE && beat == HIT) bite(master, goal[h], dir);
            if (action[h] == SPIT && beat == RELEASE) {
                double[] m = MOUTH[h];
                spit(position().add(-dir.z * m[0] + dir.x * m[2], m[1], dir.x * m[0] + dir.z * m[2]), goal[h]);
            }
        }
        int s = age - BREATH_AT;
        if (s < 0 || s > breathTime()) return;
        // plus personne a viser : elle souffle la ou son maitre regarde
        if (prey != null) blown = prey.position();
        else if (s == 0) blown = still ? front.add(dir.scale(9)) : PoisonForm.aim(master, 22);
        Vec3 at = blown.add(0, 0.8, 0);
        if (s == 0) {
            send(BREATH, 0, at);
            sound(position(), SoundEvents.ENDER_DRAGON_GROWL, 1.4F, 0.7F);
        }
        if (s % 3 == 0) entityData.set(GOAL, new Vector3f((float) at.x, (float) at.y, (float) at.z));
        if (s == 10) sound(at, SoundEvents.FIRE_EXTINGUISH, 1.4F, 0.5F);
        if (s >= 13 && s <= breathTime() - 9 && (s - 13) % 7 == 0) {
            for (LivingEntity e : PoisonForm.near(master, blown, 3)) {
                e.invulnerableTime = 0;
                EarthForm.hurt(master, e, 3F * power, Vec3.ZERO, 0);
                PoisonForm.venom(e, 160, 1);
            }
            spray(RED_FOG, at, 14, 1.8, 0);
            splash(blown, 0.9F);
        }
    }

    /** Une gueule se referme sur la cible. */
    private void bite(ServerPlayer master, Vec3 at, Vec3 dir) {
        for (LivingEntity e : PoisonForm.near(master, at.subtract(0, 0.8, 0), 2.6)) {
            e.invulnerableTime = 0;
            EarthForm.hurt(master, e, 7F * power, dir, 0.3);
            PoisonForm.venom(e, 160, 1);
        }
        spray(DROP, at, 30, 0.9, 0);
        spray(RED_FOG, at, 8, 1.2, 0);
        splash(at.subtract(0, 0.6, 0), 0.8F);
        sound(at, SoundEvents.EVOKER_FANGS_ATTACK, 1.5F, 0.7F);
        sound(at, SoundEvents.SLIME_BLOCK_BREAK, 1.3F, 0.7F);
    }

    /** Choisit le bras et sa cible : un poing pour ce qui est proche, une boule pour ce qui est loin. */
    private void aim(ServerPlayer master, Vec3 dir) {
        Vec3 post = still ? position().add(dir.scale(BACK)) : master.position();
        LivingEntity close = PoisonForm.nearest(master, post.add(dir.scale(3)), 10);
        LivingEntity far = close != null || still ? null : Moves.aimedTarget(master, 32);
        if (close == null && far == null) far = PoisonForm.nearest(master, post.add(dir.scale(14)), 16);
        LivingEntity target = close != null ? close : far;
        if (target == null) return;
        arm = 1 - arm;
        action[arm] = close != null ? SLAM : THROW;
        since[arm] = age;
        goal[arm] = target.position();
        send(action[arm], arm, goal[arm]);
        sound(position().add(0, 10, 0), SoundEvents.SLIME_ATTACK, 1.6F, 0.4F);
    }

    /** Le poing s'ecrase : la terre tremble, le poison eclabousse. */
    private void slam(ServerPlayer master, Vec3 at, Vec3 dir) {
        for (LivingEntity e : PoisonForm.near(master, at, 3.2)) {
            e.invulnerableTime = 0;
            Vec3 way = e.position().subtract(master.position()).multiply(1, 0, 1);
            EarthForm.hurt(master, e, 9F * power, way.lengthSqr() < 1e-4 ? dir : way.normalize(), 0.6);
            PoisonForm.venom(e, 160, 1);
        }
        spray(FOG, at.add(0, 0.5, 0), 16, 1.8, 0);
        spray(DROP, at.add(0, 0.6, 0), 30, 1.4, 0);
        splash(at, 1.6F);
        spray(ParticleTypes.EXPLOSION, at.add(0, 0.6, 0), 2, 0.8, 0);
        sound(at, SoundEvents.GENERIC_EXPLODE.value(), 1F, 0.6F);
        sound(at, SoundEvents.SLIME_BLOCK_BREAK, 1.6F, 0.5F);
    }

    /** La boule part de la main tendue et retombe sur la cible. */
    private void launch(Vec3 at, int s) {
        Vec3 way = Vec3.directionFromRotation(0, getYRot()), out = new Vec3(-way.z, 0, way.x).scale(s == 0 ? 5 : -5);
        spit(position().add(way.scale(6)).add(out).add(0, 13, 0), at.add(0, 0.8, 0));
    }

    private void spit(Vec3 hand, Vec3 aim) {
        int time = Mth.clamp((int) (hand.distanceTo(aim) / 1.5), 6, 26);
        VenomEntity ball = new VenomEntity(OnePieceMod.VENOM.get(), level());
        ball.init(owner, BLOB, hand, aim.subtract(hand));
        ball.power = power;
        ball.setValue(kindId() == HYDRA ? 1.3F : 1.6F);
        ball.setDeltaMovement(aim.subtract(hand).scale(1.0 / time).add(0, 0.5 * 0.06 * time, 0));
        level().addFreshEntity(ball);
        sound(hand, SoundEvents.LLAMA_SPIT, 1.6F, 0.5F);
    }

    /** La brume : un souffle rose qui s'etale autour du geant et de son maitre. */
    private void mist(ServerPlayer master) {
        double r = 3 + misting * 0.42;
        for (int i = 0; i < 14; i++) {
            double a = random.nextDouble() * Math.PI * 2;
            spray(FOG, master.position().add(Math.cos(a) * r, 0.4 + random.nextDouble() * 1.6, Math.sin(a) * r), 1, 0.3, 0);
        }
        if (misting == 12 || misting == 24) for (LivingEntity e : PoisonForm.near(master, master.position(), r)) {
            e.invulnerableTime = 0;
            EarthForm.hurt(master, e, 2F * power, Vec3.ZERO, 0);
            PoisonForm.venom(e, 100, 1);
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1));
        }
        if (++misting >= MIST_TIME) misting = -1;
    }

    private void charging(ServerPlayer master) {
        double k = (++charging) / (double) CHARGE_TIME;
        Vec3 at = from.lerp(to, k * k * (3 - 2 * k)).add(bend.scale(Math.sin(Math.PI * Math.min(1, k * 1.15))));
        at = floor(at, master.getY());
        setPos(at.x, Mth.lerp(0.4, getY(), at.y), at.z);
        setYRot(getYRot() + Mth.clamp(Mth.wrapDegrees((float) (Mth.atan2(-direction.x, direction.z) * Mth.RAD_TO_DEG) - getYRot()) * 0.3F, -20, 20));
        spray(FOG, position().add(0, 1, 0), 14, 2.6, 0);
        for (LivingEntity e : PoisonForm.near(master, position().add(direction.scale(2)), 5.5)) {
            if (!hit.add(e.getId())) continue;
            e.invulnerableTime = 0;
            EarthForm.hurt(master, e, 12F * power, direction, 1.3);
            PoisonForm.venom(e, 200, 1);
            spray(DROP, e.position().add(0, 1, 0), 40, 0.8, 0);
            sound(e.position(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.4F, 0.5F);
        }
        if (charging >= CHARGE_TIME) charging = -1;
    }

    /** Une boule en vol : petite (le crachat) elle ne blesse que ce qu'elle touche, grosse elle eclabousse tout autour. */
    private void blob(ServerPlayer master) {
        Vec3 at = position(), speed = getDeltaMovement(), next = at.add(speed);
        HitResult wall = level().clip(new ClipContext(at, next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        boolean struck = wall.getType() != HitResult.Type.MISS;
        if (struck) next = wall.getLocation();
        LivingEntity met = level().getEntitiesOfClass(LivingEntity.class, new AABB(at, next).inflate(small ? 0.55 : 0.8), e -> Moves.canHit(master, e))
                .stream().min(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null);
        setPos(next.x, next.y, next.z);
        setDeltaMovement(speed.add(0, small ? -0.035 : -0.06, 0));
        spray(DROP, next, small ? 1 : 3, small ? 0.1 : 0.4, 0);
        if (!struck && met == null) return;
        if (small) {
            for (LivingEntity e : PoisonForm.near(master, next, 1.8)) PoisonForm.venom(e, 100, 0);
            if (met != null) {
                met.invulnerableTime = 0;
                EarthForm.hurt(master, met, 4F * power, speed.normalize(), 0.15);
                PoisonForm.venom(met, 120, 1);
            }
        } else for (LivingEntity e : PoisonForm.near(master, next, 2.8)) {
            e.invulnerableTime = 0;
            Vec3 way = e.position().subtract(master.position()).multiply(1, 0, 1).normalize();
            EarthForm.hurt(master, e, 6F * power, way, 0.35);
            PoisonForm.venom(e, 140, 1);
        }
        spray(RED_FOG, next, small ? 4 : 14, small ? 0.4 : 1.2, 0);
        spray(DROP, next, small ? 16 : 30, small ? 0.5 : 1.1, 0);
        sound(next, SoundEvents.SLIME_BLOCK_BREAK, small ? 1F : 1.6F, small ? 0.8F : 0.6F);
        splash(next, small ? 0.5F : 1.25F);
        discard();
    }

    private void sound(Vec3 at, net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        level().playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.PLAYERS, volume, pitch);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 192 * 192; }
}
