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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.Set;

/** Ce que l'epee du roi dechu reveille : une branche de foudre qui jaillit de la pierre, ou un eclair qui tombe du plafond apres un cercle au sol. Dessin : client/EclatRoiRenderer. */
public class EclatRoi extends Entity {
    public static final int FAILLE = 0, FOUDRE = 1;
    /** Le temps que met la branche a sortir, a rester, et a s'eteindre ; celui de l'eclair. */
    public static final int SORT = 3, RESTE = 24, RENTRE = 9, ECLAIR = 9;
    private static final DustParticleOptions ROUGE = new DustParticleOptions(new Vector3f(0.95F, 0.12F, 0.10F), 1.4F), OR = new DustParticleOptions(new Vector3f(1F, 0.72F, 0.22F), 1.2F);
    private static final EntityDataAccessor<Integer> GENRE = SynchedEntityData.defineId(EclatRoi.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DELAI = SynchedEntityData.defineId(EclatRoi.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> TAILLE = SynchedEntityData.defineId(EclatRoi.class, EntityDataSerializers.FLOAT);

    private final Set<Integer> touches = new HashSet<>();
    private LivingEntity maitre;
    private float mal = 8;

    public EclatRoi(EntityType<? extends EclatRoi> type, Level level) { super(type, level); }

    private static EclatRoi cree(ServerLevel level, LivingEntity maitre, Vec3 p, float yaw, int genre, int delai, float taille, float mal) {
        EclatRoi e = OnePieceMod.ECLAT_ROI.get().create(level);
        e.maitre = maitre;
        e.mal = mal;
        e.entityData.set(GENRE, genre);
        e.entityData.set(DELAI, delai);
        e.entityData.set(TAILLE, taille);
        e.moveTo(p.x, p.y, p.z, yaw, 0);
        level.addFreshEntity(e);
        return e;
    }

    /** Une branche de foudre, couchee vers ce cote, apres ce delai. */
    public static EclatRoi faille(ServerLevel level, LivingEntity maitre, Vec3 p, float yaw, int delai, float taille, float mal) { return cree(level, maitre, p, yaw, FAILLE, delai, taille, mal); }

    /** Un eclair, la, apres ce delai. */
    public static EclatRoi foudre(ServerLevel level, LivingEntity maitre, Vec3 p, int delai, float mal) { return cree(level, maitre, p, level.random.nextFloat() * 360, FOUDRE, delai, 1, mal); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(GENRE, FAILLE);
        builder.define(DELAI, 0);
        builder.define(TAILLE, 1F);
    }

    public int genre() { return entityData.get(GENRE); }

    public int delai() { return entityData.get(DELAI); }

    public float taille() { return entityData.get(TAILLE); }

    private boolean peut(LivingEntity e) {
        if (e == maitre || !e.isAlive() || e.isSpectator() || e instanceof Player p && p.isCreative()) return false;
        return maitre instanceof RoiDechu r ? r.ennemi(e) : !(maitre instanceof Player p) || !e.isAlliedTo(p) && !(e instanceof Player o && !p.canHarmPlayer(o)) && !(e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() == p);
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

    @Override
    public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel server)) return;
        boolean foudre = genre() == FOUDRE;
        int t = tickCount - delai();
        double r = foudre ? 1.6 : 1.05 * taille();
        if (t < 0 && tickCount % 2 == 0) for (int i = 0, n = foudre ? 16 : 7; i < n; i++) {   // le sol previent
            double a = i * Mth.TWO_PI / n + tickCount * 0.12;
            server.sendParticles(i % 2 == 0 ? ROUGE : OR, getX() + Math.cos(a) * r, getY() + 0.1, getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
        if (t == 0) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.STONE_BRICKS.defaultBlockState()), getX(), getY() + 0.3, getZ(), foudre ? 40 : 18, 0.5, 0.2, 0.5, 0.15);
            server.sendParticles(ParticleTypes.ELECTRIC_SPARK, getX(), getY() + 0.5, getZ(), foudre ? 24 : 8, 0.5, 0.4, 0.5, 0.3);
            server.sendParticles(ParticleTypes.LAVA, getX(), getY() + 0.3, getZ(), foudre ? 5 : 2, 0.3, 0.1, 0.3, 0);
            if (foudre) level().playSound(null, getX(), getY(), getZ(), SoundEvents.LIGHTNING_BOLT_IMPACT, SoundSource.HOSTILE, 1.6F, 1.1F + random.nextFloat() * 0.3F);
            else level().playSound(null, getX(), getY(), getZ(), SoundEvents.DEEPSLATE_BREAK, SoundSource.HOSTILE, 1.2F, 0.7F + random.nextFloat() * 0.3F);
        }
        if (t >= 0 && t <= SORT) for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(position(), position()).inflate(r + 0.3, 0.5, r + 0.3).expandTowards(0, foudre ? 5 : 1.5 * taille(), 0), this::peut)) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (foudre && d.length() > r + e.getBbWidth() / 2) continue;
            cogne(e, d.lengthSqr() < 1e-3 ? new Vec3(1, 0, 0) : d.normalize(), 0.4, foudre ? 0.5 : 0.62);
        }
        if (t > (foudre ? ECLAIR : RESTE + RENTRE)) discard();
    }

    @Override public boolean shouldBeSaved() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean shouldRenderAtSqrDistance(double distance) { return distance < 96 * 96; }

    @Override public AABB getBoundingBoxForCulling() { return genre() == FOUDRE ? getBoundingBox().inflate(2).expandTowards(0, 18, 0) : getBoundingBox().inflate(2); }
}
