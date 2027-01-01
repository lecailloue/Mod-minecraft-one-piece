package net.lecailloue.onepiece;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.Set;

/** Ce que le colosse de la mine arrache a la pierre : un rocher lance, un rocher qui tombe du plafond, ou une gerbe de cristaux d'or qui jaillit du sol et y reste un moment. Dessin : client/EclatMineRenderer. */
public class EclatMine extends Entity {
    public static final int ROCHER = 0, CHUTE = 1, FILON = 2;
    /** Le temps que mettent les cristaux a sortir, a rester, et a rentrer. */
    public static final int SORT = 4, RESTE = 120, RENTRE = 12;
    private static final DustParticleOptions OR = new DustParticleOptions(new Vector3f(1F, 0.68F, 0.12F), 1.5F);
    private static final EntityDataAccessor<Integer> GENRE = SynchedEntityData.defineId(EclatMine.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DELAI = SynchedEntityData.defineId(EclatMine.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> TAILLE = SynchedEntityData.defineId(EclatMine.class, EntityDataSerializers.FLOAT);

    private final Set<Integer> touches = new HashSet<>();
    private LivingEntity maitre;
    private float mal = 8;
    private int chaud;

    public EclatMine(EntityType<? extends EclatMine> type, Level level) { super(type, level); }

    private static EclatMine cree(ServerLevel level, LivingEntity maitre, Vec3 p, int genre, int delai, float taille, float mal) {
        EclatMine e = OnePieceMod.ECLAT_MINE.get().create(level);
        e.maitre = maitre;
        e.mal = mal;
        e.entityData.set(GENRE, genre);
        e.entityData.set(DELAI, delai);
        e.entityData.set(TAILLE, taille);
        e.moveTo(p.x, p.y, p.z, e.random.nextFloat() * 360, 0);
        e.refreshDimensions();
        return e;
    }

    /** Une gerbe de cristaux, apres ce delai. */
    public static EclatMine filon(ServerLevel level, LivingEntity maitre, Vec3 p, int delai, float taille, float mal) {
        EclatMine e = cree(level, maitre, p, FILON, delai, taille, mal);
        level.addFreshEntity(e);
        return e;
    }

    /** Un rocher, de la main du colosse jusque-la. */
    static void rocher(ServerLevel level, LivingEntity maitre, Vec3 de, Vec3 a, float mal) {
        EclatMine e = cree(level, maitre, de, ROCHER, 0, 1, mal);
        Vec3 d = a.subtract(de);
        double plat = d.horizontalDistance(), t = Math.max(7, plat / 1.05);
        e.setDeltaMovement(d.x / t, d.y / t + 0.05 * t / 2, d.z / t);
        level.addFreshEntity(e);
    }

    /** Un rocher du plafond, qui tombe la. */
    static void chute(ServerLevel level, LivingEntity maitre, Vec3 la, int delai, float mal) {
        Vec3 sol = ColosseMine.sol(level, la.add(0, 1, 0), la.y), haut = level.clip(new ClipContext(sol.add(0, 1, 0), sol.add(0, 16, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, maitre)).getLocation();
        if (haut.y - sol.y < 4) return;
        level.addFreshEntity(cree(level, maitre, new Vec3(sol.x, haut.y - 1.4, sol.z), CHUTE, delai, 0.75F, mal));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(GENRE, ROCHER);
        builder.define(DELAI, 0);
        builder.define(TAILLE, 1F);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (GENRE.equals(key) || TAILLE.equals(key)) refreshDimensions();
    }

    public int genre() { return entityData.get(GENRE); }

    public int delai() { return entityData.get(DELAI); }

    public float taille() { return entityData.get(TAILLE); }

    @Override
    public EntityDimensions getDimensions(Pose pose) { return genre() == FILON ? EntityDimensions.scalable(1.3F * taille(), 2.5F * taille()) : EntityDimensions.scalable(1.5F * taille(), 1.5F * taille()); }

    /** Des cristaux bien sortis : ils barrent le passage, et le rayon. */
    public boolean dresse() { return genre() == FILON && isAlive() && tickCount > delai() + SORT && tickCount < delai() + RESTE; }

    @Override public boolean canBeCollidedWith() { return dresse(); }

    @Override public boolean isPickable() { return dresse(); }

    private boolean peut(LivingEntity e) {
        if (e == maitre || !e.isAlive() || e.isSpectator() || e instanceof Player p && p.isCreative()) return false;
        return maitre instanceof ColosseMine c ? c.ennemi(e) : !(maitre instanceof Player p) || !e.isAlliedTo(p) && !(e instanceof Player o && !p.canHarmPlayer(o)) && !(e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() == p);
    }

    private void cogne(LivingEntity e, Vec3 way, double push, double up) {
        if (!touches.add(e.getId())) return;
        e.invulnerableTime = 0;
        DamageSource source = maitre instanceof Player p ? damageSources().playerAttack(p) : maitre != null ? damageSources().mobAttack(maitre) : damageSources().generic();
        if (!e.hurt(source, mal)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().scale(0.3).add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    private void debris(ServerLevel server, int n, double large, double haut) {
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), getX(), getY() + haut, getZ(), n, large, haut * 0.6, large, 0.15);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RAW_GOLD_BLOCK.defaultBlockState()), getX(), getY() + haut, getZ(), n / 2, large, haut * 0.6, large, 0.18);
    }

    @Override
    public void tick() {
        super.tick();
        if (genre() == FILON) cristaux();
        else pierre();
    }

    private void cristaux() {
        if (!(level() instanceof ServerLevel server)) return;
        int t = tickCount - delai();
        float r = 0.95F * taille();
        if (t < 0 && tickCount % 2 == 0) for (int i = 0; i < 9; i++) {   // le sol luit avant de s'ouvrir
            double a = i * Mth.TWO_PI / 9 + tickCount * 0.1;
            server.sendParticles(OR, getX() + Math.cos(a) * r, getY() + 0.1, getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
        if (t == 0) {
            debris(server, 30, 0.5, 0.3);
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.HOSTILE, 1.8F, 0.6F + random.nextFloat() * 0.2F);
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.DEEPSLATE_BREAK, SoundSource.HOSTILE, 1.6F, 0.6F);
        }
        if (t >= 0 && t <= SORT) for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(position(), position()).inflate(r + 0.5, 0.5, r + 0.5).expandTowards(0, 2.2 * taille(), 0), this::peut)) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            cogne(e, d.lengthSqr() < 1e-3 ? new Vec3(1, 0, 0) : d.normalize(), 0.45, 0.72);
        }
        if (t > RESTE + RENTRE) discard();
    }

    /** Le rayon du coeur le fond peu a peu. */
    void chauffe() {
        if (level() instanceof ServerLevel server && tickCount % 3 == 0) server.sendParticles(ParticleTypes.LAVA, getX(), getY() + 1, getZ(), 1, 0.3, 0.5, 0.3, 0);
        if (++chaud > 24) brise();
    }

    /** Il vole en eclats. */
    public void brise() {
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        debris(server, 40, 0.5, 1);
        level().playSound(null, getX(), getY(), getZ(), SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.HOSTILE, 1.6F, 0.8F);
        discard();
    }

    /** Un coup suffit a casser ces cristaux ; un mineur y trouve une pepite ou deux. */
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (!dresse() || !(level() instanceof ServerLevel) || !(source.getEntity() instanceof Player)) return false;
        if (maitre instanceof ColosseMine) spawnAtLocation(Items.GOLD_NUGGET, 1 + random.nextInt(2));
        brise();
        return true;
    }

    private void pierre() {
        if (level().isClientSide) return;
        boolean attend = genre() == CHUTE && tickCount < delai();
        if (attend) {
            if (level() instanceof ServerLevel server && tickCount % 2 == 0) {
                Vec3 s = ColosseMine.sol(level(), position(), getY());
                server.sendParticles(new BlockParticleOption(ParticleTypes.FALLING_DUST, Blocks.DEEPSLATE.defaultBlockState()), getX(), getY(), getZ(), 2, 0.4, 0.1, 0.4, 0);
                for (int i = 0; i < 8; i++) server.sendParticles(OR, s.x + Math.cos(i * 0.785) * 1.2, s.y + 0.1, s.z + Math.sin(i * 0.785) * 1.2, 1, 0, 0, 0, 0);
            }
            return;
        }
        Vec3 v = getDeltaMovement(), de = position().add(0, 0.7 * taille(), 0), a = de.add(v);
        HitResult mur = level().clip(new ClipContext(de, a.add(v.normalize().scale(0.5)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        if (level() instanceof ServerLevel server) {
            boolean corps = !level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().expandTowards(v).inflate(0.2), this::peut).isEmpty();
            if (mur.getType() != HitResult.Type.MISS || corps || tickCount > 140) {
                Vec3 p = mur.getType() != HitResult.Type.MISS ? mur.getLocation() : position();
                setPos(p.x, p.y - 0.3, p.z);
                double r = genre() == CHUTE ? 1.7 : 2.7;
                for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(r, 2.4, r), this::peut)) {
                    Vec3 d = e.position().subtract(p).multiply(1, 0, 1).add(v.multiply(0.6, 0, 0.6));
                    cogne(e, d.lengthSqr() < 1e-3 ? new Vec3(1, 0, 0) : d.normalize(), 0.9, 0.4);
                }
                debris(server, 110, 0.9, 0.7);
                server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX(), getY() + 0.5, getZ(), 8, 0.8, 0.3, 0.8, 0.02);
                level().playSound(null, getX(), getY(), getZ(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 1.6F, 0.8F);
                level().playSound(null, getX(), getY(), getZ(), SoundEvents.DEEPSLATE_BREAK, SoundSource.HOSTILE, 2.4F, 0.5F);
                discard();
                return;
            }
            if (tickCount % 2 == 0) debris(server, 2, 0.3, 0.5);
        }
        setPos(position().add(v));
        setDeltaMovement(v.x, v.y - (genre() == CHUTE ? 0.07 : 0.05), v.z);
    }

    @Override public boolean shouldBeSaved() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean shouldRenderAtSqrDistance(double distance) { return distance < 96 * 96; }

    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(1.5); }

}
