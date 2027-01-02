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
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.Set;

/** Ce que le vieil arbre lance : une racine qui jaillit de la terre, ou une feuille coupante qui file en tournant. Le dessin : client/EclatArbreRenderer. */
public class EclatArbre extends Entity {
    public static final int RACINE = 0, FEUILLE = 1;
    /** Le temps que met la racine a sortir, a rester, et a rentrer ; celui que vole la feuille. */
    public static final int SORT = 4, RESTE = 26, RENTRE = 10, VOLE = 46;
    private static final DustParticleOptions SEVE = new DustParticleOptions(new Vector3f(1F, 0.74F, 0.16F), 1.3F), ROUGE = new DustParticleOptions(new Vector3f(0.86F, 0.13F, 0.20F), 1.2F);
    private static final EntityDataAccessor<Integer> GENRE = SynchedEntityData.defineId(EclatArbre.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DELAI = SynchedEntityData.defineId(EclatArbre.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> TAILLE = SynchedEntityData.defineId(EclatArbre.class, EntityDataSerializers.FLOAT);

    private final Set<Integer> touches = new HashSet<>();
    private LivingEntity maitre;
    private float mal = 8;

    public EclatArbre(EntityType<? extends EclatArbre> type, Level level) { super(type, level); }

    private static EclatArbre cree(ServerLevel level, LivingEntity maitre, Vec3 p, float yaw, int genre, int delai, float taille, float mal) {
        EclatArbre e = OnePieceMod.ECLAT_ARBRE.get().create(level);
        e.maitre = maitre;
        e.mal = mal;
        e.entityData.set(GENRE, genre);
        e.entityData.set(DELAI, delai);
        e.entityData.set(TAILLE, taille);
        e.moveTo(p.x, p.y, p.z, yaw, 0);
        level.addFreshEntity(e);
        return e;
    }

    /** Une racine, courbee vers ce cote, apres ce delai. */
    public static EclatArbre racine(ServerLevel level, LivingEntity maitre, Vec3 p, float yaw, int delai, float taille, float mal) { return cree(level, maitre, p, yaw, RACINE, delai, taille, mal); }

    /** Une feuille, lancee la-bas. */
    public static EclatArbre feuille(ServerLevel level, LivingEntity maitre, Vec3 p, Vec3 elan, float mal) {
        EclatArbre e = cree(level, maitre, p, 0, FEUILLE, 0, 1, mal);
        e.setDeltaMovement(elan);
        return e;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(GENRE, RACINE);
        builder.define(DELAI, 0);
        builder.define(TAILLE, 1F);
    }

    public int genre() { return entityData.get(GENRE); }

    public int delai() { return entityData.get(DELAI); }

    public float taille() { return entityData.get(TAILLE); }

    private boolean peut(LivingEntity e) {
        if (e == maitre || !e.isAlive() || e.isSpectator() || e instanceof Player p && p.isCreative()) return false;
        return maitre instanceof VieilArbre v ? v.ennemi(e) : maitre instanceof Sylvestre s ? s.ennemi(e) : !(maitre instanceof Player p) || !e.isAlliedTo(p) && !(e instanceof Player o && !p.canHarmPlayer(o)) && !(e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() == p);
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
        if (genre() == FEUILLE) {
            vole();
            return;
        }
        if (!(level() instanceof ServerLevel server)) return;
        int t = tickCount - delai();
        double r = 1.1 * taille();
        if (t < 0 && tickCount % 2 == 0) for (int i = 0; i < 7; i++) {   // le sol previent
            double a = i * Mth.TWO_PI / 7 + tickCount * 0.12;
            server.sendParticles(SEVE, getX() + Math.cos(a) * r, getY() + 0.1, getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
        if (t == 0) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ROOTED_DIRT.defaultBlockState()), getX(), getY() + 0.3, getZ(), 24, 0.5, 0.2, 0.5, 0.15);
            server.sendParticles(SEVE, getX(), getY() + 0.8, getZ(), 6, 0.4, 0.5, 0.4, 0);
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.ROOTED_DIRT_BREAK, SoundSource.HOSTILE, 1.4F, 0.6F + random.nextFloat() * 0.3F);
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.WOOD_BREAK, SoundSource.HOSTILE, 0.8F, 0.6F + random.nextFloat() * 0.3F);
        }
        if (t >= 0 && t <= SORT) for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(position(), position()).inflate(r + 0.3, 0.5, r + 0.3).expandTowards(0, 1.7 * taille(), 0), this::peut)) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            cogne(e, d.lengthSqr() < 1e-3 ? new Vec3(1, 0, 0) : d.normalize(), 0.35, 0.66);
        }
        if (t > RESTE + RENTRE) discard();
    }

    /** La feuille file, et coupe ce qu'elle traverse. */
    private void vole() {
        Vec3 v = getDeltaMovement(), avant = position();
        setPos(avant.add(v));
        if (!(level() instanceof ServerLevel server)) return;
        setDeltaMovement(v.scale(0.985));
        if (tickCount % 2 == 0) server.sendParticles(tickCount % 4 == 0 ? SEVE : ROUGE, getX(), getY() + 0.2, getZ(), 1, 0.05, 0.05, 0.05, 0);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.45).expandTowards(v.scale(-1)), this::peut)) cogne(e, v.multiply(1, 0, 1).normalize(), 0.45, 0.2);
        if (tickCount > VOLE || tickCount > 2 && !level().getBlockState(blockPosition()).getCollisionShape(level(), blockPosition()).isEmpty()) {
            server.sendParticles(ROUGE, getX(), getY() + 0.2, getZ(), 6, 0.2, 0.2, 0.2, 0);
            discard();
        }
    }

    @Override public boolean shouldBeSaved() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean shouldRenderAtSqrDistance(double distance) { return distance < 96 * 96; }

    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2); }
}
