package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.Comparator;

/**
 * Le petit peuple du vieil arbre (VieilArbre) : le rejeton, qui marche et saute ; la souche, deux poings enormes ; la biche d'ecorce, qui charge. Il les fait sortir de terre ; ils y retournent avec lui.
 * Ceux de l'arbre colossal sont paisibles (world/CoeurArbre) : ils s'y promenent, et ne se fachent que si on les frappe, ou si on leur prend le gland d'or. Les modeles : tools/vege/ancetre.py ; leurs pas : client/SylvestreRenderer.
 */
public class Sylvestre extends PathfinderMob implements Enemy {
    public static final int REJETON = 0, SOUCHE = 1, BICHE = 2;
    public static final int DEBOUT = 0, SORT = 1, COUP = 2, BOND = 3, RETOUR = 4, SALUE = 5, CACHE = 6;
    /** Combien de blocs fait une unite de l'atelier. */
    public static final float[] ECHELLE = {0.036F, 0.060F, 0.046F};
    public static final int T_SORT = 26, T_RETOUR = 24, T_SALUE = 30;
    /** Quand le coup porte, et quand il finit ; quand le bond part, et quand il finit. */
    public static final int[] COUP_A = {7, 14, 8}, COUP_B = {16, 32, 18}, BOND_A = {8, 20, 16}, BOND_B = {28, 46, 46};
    private static final EntityDimensions[] TAILLES = {EntityDimensions.scalable(0.75F, 1.25F).withEyeHeight(0.95F), EntityDimensions.scalable(1.9F, 2.5F).withEyeHeight(1.7F), EntityDimensions.scalable(1.1F, 1.75F).withEyeHeight(1.5F)};
    private static final double[] VIE = {24, 90, 46}, FORCE = {5, 11, 8}, PAS = {0.30, 0.21, 0.30};
    private static final DustParticleOptions SEVE = new DustParticleOptions(new Vector3f(1F, 0.74F, 0.16F), 1.2F), FEUILLES = new DustParticleOptions(new Vector3f(0.86F, 0.13F, 0.20F), 1.2F);

    private static final EntityDataAccessor<Integer> GENRE = SynchedEntityData.defineId(Sylvestre.class, EntityDataSerializers.INT);
    /** Numero d'ordre * 8 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(Sylvestre.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> PAISIBLE = SynchedEntityData.defineId(Sylvestre.class, EntityDataSerializers.BOOLEAN);
    /** Ce qu'il fait dans l'arbre (world/PetitPeuple) : 0 rien, sinon il tient boutique, ou il joue. */
    private static final EntityDataAccessor<Integer> METIER = SynchedEntityData.defineId(Sylvestre.class, EntityDataSerializers.INT);

    private VieilArbre pere;
    private int timer, repos = 20, ordre, attend, salue = 100, offre;
    private boolean porte;
    private Vec3 elan;
    /** Un sifflet l'a appele : il se bat pour celui-la, un moment. */
    private java.util.UUID maitre;
    private Player patron;
    private int vie;
    /** C'est un de ceux de l'arbre colossal : CoeurArbre veille sur eux. */
    public boolean duCoeur;

    /** Cote client : le geste en cours et son debut, le chemin parcouru, et l'allure. */
    public int geste = DEBOUT, debut = -999;
    public float marche, marcheO, allure, allureO;

    public Sylvestre(EntityType<? extends Sylvestre> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 24).add(Attributes.ARMOR, 3).add(Attributes.ATTACK_DAMAGE, 5).add(Attributes.MOVEMENT_SPEED, 0.3).add(Attributes.STEP_HEIGHT, 1.1).add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.2);
    }

    /** Il sort de terre, la, apres ce temps. */
    public static Sylvestre nait(ServerLevel level, Vec3 p, int genre, VieilArbre pere, LivingEntity proie, int delai) {
        Sylvestre s = OnePieceMod.SYLVESTRE.get().create(level);
        s.genre(genre);
        s.pere = pere;
        float yaw = proie == null ? level.random.nextFloat() * 360 : (float) Math.toDegrees(Math.atan2(-(proie.getX() - p.x), proie.getZ() - p.z));
        s.moveTo(p.x, p.y, p.z, yaw, 0);
        s.yBodyRot = s.yHeadRot = yaw;
        s.setTarget(proie);
        level.addFreshEntity(s);
        s.lance(delai > 0 ? CACHE : SORT);
        s.attend = delai;
        return s;
    }

    public void genre(int g) {
        entityData.set(GENRE, g);
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(VIE[g]);
        getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(FORCE[g]);
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(PAS[g]);
        getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(g == SOUCHE ? 0.9 : 0.2);
        setHealth(getMaxHealth());
        refreshDimensions();
    }

    /** L'un de ceux qui vivent dans l'arbre. */
    public void paisible(boolean oui) { entityData.set(PAISIBLE, oui); }

    public void metier(int m) {
        entityData.set(METIER, m);
        if (m == net.lecailloue.onepiece.world.PetitPeuple.CACHE || m == net.lecailloue.onepiece.world.PetitPeuple.FARCEUR) getAttribute(Attributes.SCALE).setBaseValue(m == net.lecailloue.onepiece.world.PetitPeuple.CACHE ? 0.62 : 0.86);
    }

    public int metier() { return entityData.get(METIER); }

    /** Appele par un sifflet : quarante-cinq secondes a son service. */
    public void ami(Player p) {
        maitre = p.getUUID();
        patron = p;
        vie = 900;
    }

    public boolean estAmi() { return maitre != null; }

    public boolean estPaisible() { return entityData.get(PAISIBLE); }

    public VieilArbre pere() { return pere; }

    public int genre() { return Mth.clamp(entityData.get(GENRE), 0, 2); }

    public int geste() { return entityData.get(GESTE) & 7; }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GENRE, REJETON);
        builder.define(GESTE, 0);
        builder.define(PAISIBLE, false);
        builder.define(METIER, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (GENRE.equals(key) || METIER.equals(key)) refreshDimensions();
        if (GESTE.equals(key) && level().isClientSide) {
            geste = geste();
            debut = tickCount;
        }
    }

    /** Ou s'ecrit le nom des marchands : au-dessus de leurs chapeaux, de leur ombrelle, de leurs bois. */
    private static final float[] NOM = {0, 1.95F, 2.75F, 3.3F, 2.75F, 2.05F, 2.05F};

    @Override
    protected EntityDimensions getDefaultDimensions(Pose pose) {
        EntityDimensions d = TAILLES[genre()];
        int m = metier();
        return m <= 0 || m >= NOM.length ? d : d.withAttachments(net.minecraft.world.entity.EntityAttachments.builder().attach(net.minecraft.world.entity.EntityAttachment.NAME_TAG, 0, NOM[m], 0));
    }

    @Override
    protected void registerGoals() {   // quand il est paisible, il se promene
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6) {
            @Override public boolean canUse() { return estPaisible() && metier() == 0 && geste() == DEBOUT && super.canUse(); }
            @Override public boolean canContinueToUse() { return estPaisible() && metier() == 0 && geste() == DEBOUT && super.canContinueToUse(); }
        });
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 7) { @Override public boolean canUse() { return estPaisible() && super.canUse(); } });
        goalSelector.addGoal(7, new RandomLookAroundGoal(this) { @Override public boolean canUse() { return estPaisible() && super.canUse(); } });
    }

    public void lance(int g) {
        entityData.set(GESTE, ++ordre * 8 + g);
        timer = 0;
        porte = false;
        getNavigation().stop();
    }

    /** Il retourne a la terre. */
    public void retourne() { if (isAlive() && geste() != RETOUR) lance(RETOUR); }

    private boolean proie(LivingEntity e) { return e != null && e != this && e.isAlive() && e.level() == level() && distanceToSqr(e) < 44 * 44 && !(maitre == null ? e instanceof Sylvestre || e instanceof VieilArbre : e.getUUID().equals(maitre) || e instanceof Sylvestre s && (s.estPaisible() || s.maitre != null)) && !(e instanceof Player p && (p.isCreative() || p.isSpectator())); }

    boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || maitre == null && e instanceof Player); }

    private void son(SoundEvent s, float volume, float ton) { level().playSound(null, getX(), getY(), getZ(), s, SoundSource.HOSTILE, volume, ton + (random.nextFloat() - 0.5F) * 0.1F); }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private void face(Entity e, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), (float) Math.toDegrees(Math.atan2(-(e.getX() - getX()), e.getZ() - getZ())), vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private void cogne(Vec3 o, double r, float mal, double push, double up) {
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(o, o).inflate(r, 1.6, r), this::ennemi)) {
            if (!e.hurt(damageSources().mobAttack(this), mal)) continue;
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1).normalize();
            double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
            e.setDeltaMovement(e.getDeltaMovement().scale(0.4).add(d.x * push * held, up * held, d.z * push * held));
            e.hurtMarked = true;
            porte = true;
        }
    }

    private void terre(ServerLevel server, int n, double large) { server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ROOTED_DIRT.defaultBlockState()), getX(), getY() + 0.15, getZ(), n, large, 0.1, large, 0.08); }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        if (attend > 0) {   // encore sous la terre
            attend--;
            setDeltaMovement(0, getDeltaMovement().y, 0);
            if (attend == 0) lance(SORT);
            return;
        }
        timer++;
        if (repos > 0) repos--;
        if (salue > 0) salue--;
        if (offre > 0) offre--;
        if (pere != null && (pere.isRemoved() || !pere.isAlive())) retourne();
        int g = genre();
        float mal = (float) getAttributeValue(Attributes.ATTACK_DAMAGE), w = getBbWidth();
        LivingEntity foe = getTarget();
        if (foe != null && !proie(foe)) setTarget(foe = null);
        if (maitre != null) {
            foe = sert(server, foe);
            if (isRemoved()) return;
        } else if (foe == null && !estPaisible() && tickCount % 10 == 0) {
            level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(26, 12, 26), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this))).ifPresent(this::setTarget);
            if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
            foe = getTarget();
        }
        switch (geste()) {
            case SORT -> {
                setDeltaMovement(0, getDeltaMovement().y, 0);
                if (timer < 18) terre(server, 4 + g * 3, w * 0.5);
                if (timer == 2) son(SoundEvents.ROOTED_DIRT_BREAK, 1.6F, 0.7F);
                if (timer == 12) {
                    son(SoundEvents.AZALEA_LEAVES_BREAK, 1.4F, 0.8F);
                    server.sendParticles(SEVE, getX(), getY() + 0.6, getZ(), 10, w * 0.5, 0.5, w * 0.5, 0);
                }
                if (timer >= T_SORT) lance(DEBOUT);
            }
            case RETOUR -> {
                setDeltaMovement(0, getDeltaMovement().y, 0);
                terre(server, 4, w * 0.5);
                if (timer >= T_RETOUR) {
                    server.sendParticles(FEUILLES, getX(), getY() + 0.5, getZ(), 16, w * 0.5, 0.4, w * 0.5, 0);
                    discard();
                }
            }
            case SALUE -> {
                setDeltaMovement(0, getDeltaMovement().y, 0);
                if (timer >= T_SALUE) lance(DEBOUT);
            }
            case COUP -> {
                setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5));
                if (foe != null && timer < COUP_A[g] - 2) face(foe, 14);
                if (timer == COUP_A[g]) {
                    cogne(position().add(cap().scale(w * 0.5 + 0.7)).add(0, 0.5, 0), 0.7 + w * 0.5, mal, g == SOUCHE ? 0.9 : 0.35, g == SOUCHE ? 0.35 : 0.12);
                    son(g == SOUCHE ? SoundEvents.RAVAGER_ATTACK : SoundEvents.PLAYER_ATTACK_SWEEP, 1, g == REJETON ? 1.5F : 0.8F);
                    if (g == SOUCHE) terre(server, 24, 1);
                }
                if (timer >= COUP_B[g]) calme(12);
            }
            case BOND -> bond(server, g, foe, mal, w);
            default -> chasse(foe, g, w);
        }
    }

    /** Il suit celui qui l'a siffle, et s'en prend a qui il frappe, ou a qui le frappe. */
    private LivingEntity sert(ServerLevel server, LivingEntity foe) {
        Player m = server.getPlayerByUUID(maitre);
        if (m == null && patron != null && !patron.isRemoved() && patron.level() == server) m = patron;
        if (--vie <= 0 || m == null || !m.isAlive() || distanceToSqr(m) > 40 * 40) {
            retourne();
            return null;
        }
        if (tickCount % 8 == 0 && (foe == null || distanceToSqr(m) > 20 * 20)) {
            LivingEntity frappe = m.getLastHurtMob(), frappeur = m.getLastHurtByMob();
            foe = proie(frappe) && m.tickCount - m.getLastHurtMobTimestamp() < 200 ? frappe : proie(frappeur) ? frappeur : proie(getLastHurtByMob()) ? getLastHurtByMob() : null;
            setTarget(foe);
        }
        if (foe == null && geste() == DEBOUT && tickCount % 8 == 0 && distanceToSqr(m) > 4 * 4) getNavigation().moveTo(m, 1.25);
        return foe;
    }

    private void calme(int ticks) {
        lance(DEBOUT);
        repos = ticks + random.nextInt(8);
    }

    /** Le rejeton saute sur sa proie ; la souche ecrase la terre de ses deux poings ; la biche charge tout droit. */
    private void bond(ServerLevel server, int g, LivingEntity foe, float mal, float w) {
        if (timer < BOND_A[g]) {
            setDeltaMovement(0, getDeltaMovement().y, 0);
            if (foe != null) face(foe, 16);
            if (g == BICHE && timer % 4 == 0) terre(server, 6, 0.4);
            return;
        }
        if (g == REJETON) {
            if (timer == BOND_A[g]) {
                Vec3 d = foe == null ? cap().scale(3) : foe.position().subtract(position()).multiply(1, 0, 1);
                setDeltaMovement(d.scale(Math.min(1, 7 / Math.max(0.1, d.length())) * 0.15).add(0, 0.46, 0));
                hasImpulse = true;
                son(SoundEvents.FOX_SCREECH, 0.7F, 1.7F);
            } else if (!porte) cogne(position().add(0, 0.5, 0), 0.75, mal * 1.2F, 0.5, 0.25);
            if (timer > BOND_A[g] + 4 && onGround() || timer > BOND_B[g]) calme(22);
        } else if (g == SOUCHE) {
            setDeltaMovement(0, getDeltaMovement().y, 0);
            if (timer == BOND_A[g]) {
                son(SoundEvents.GENERIC_EXPLODE.value(), 1, 0.8F);
                son(SoundEvents.ROOTED_DIRT_BREAK, 2, 0.5F);
                terre(server, 70, 2);
                cogne(position().add(cap().scale(1.2)), 3.6, mal * 1.1F, 0.8, 0.6);
                for (int i = 0; i < 24; i++) {
                    double a = i * Mth.TWO_PI / 24;
                    server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX() + Math.cos(a) * 3, getY() + 0.1, getZ() + Math.sin(a) * 3, 0, Math.cos(a), 0.1, Math.sin(a), 0.03);
                }
            }
            if (timer >= BOND_B[g]) calme(40);
        } else {
            if (timer == BOND_A[g]) {
                elan = cap();
                son(SoundEvents.GOAT_PREPARE_RAM, 1.4F, 0.8F);
            }
            if (elan == null) elan = cap();
            setDeltaMovement(elan.x * 0.62, getDeltaMovement().y, elan.z * 0.62);
            if (timer % 2 == 0) terre(server, 5, 0.3);
            if (!porte) {
                cogne(position().add(elan.scale(0.9)).add(0, 0.5, 0), 0.95, mal * 1.25F, 1.4, 0.45);
                if (porte) son(SoundEvents.GOAT_RAM_IMPACT, 1.4F, 0.9F);
            }
            if (horizontalCollision && timer > BOND_A[g] + 3 || timer > BOND_A[g] + 20 || porte && timer > BOND_A[g] + 8) calme(36);
        }
    }

    private void chasse(LivingEntity foe, int g, float w) {
        if (estPaisible() || foe == null) {
            if (estPaisible() && g != SOUCHE && metier() != net.lecailloue.onepiece.world.PetitPeuple.CACHE && salue == 0 && onGround()) {   // un petit salut a qui s'approche
                Player p = level().getNearestPlayer(this, 5);
                salue = 60;
                if (p != null && !p.isSpectator()) {
                    face(p, 180);
                    lance(SALUE);
                    salue = 400 + random.nextInt(400);
                    son(SoundEvents.AZALEA_LEAVES_HIT, 1, 1.3F);
                }
            }
            return;
        }
        getLookControl().setLookAt(foe, 30, 30);
        double d = foe.position().subtract(position()).horizontalDistance() - foe.getBbWidth() / 2 - w / 2;
        boolean niveau = Math.abs(foe.getY() - getY()) < 2.2;
        if (repos == 0 && niveau && onGround()) {
            if (g == REJETON && d > 2 && d < 6 && random.nextInt(8) == 0 || g == SOUCHE && d < 2.4 && random.nextInt(5) == 0 || g == BICHE && d > 2.5 && d < 11 && random.nextInt(5) == 0 && hasLineOfSight(foe)) {
                lance(BOND);
                return;
            }
            if (d < (g == SOUCHE ? 1.2 : 0.8)) {
                lance(COUP);
                return;
            }
        }
        if (tickCount % 6 == 0 && d > 0.3) getNavigation().moveTo(foe, 1.15);
    }

    /** Une poignee de baies, et un rejeton paisible rend ce qu'il a trouve. */
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        ItemStack tenu = player.getItemInHand(hand);
        if (metier() > 0 && estPaisible()) {   // il tient boutique, ou il joue
            if (hand == InteractionHand.MAIN_HAND && geste() != CACHE && geste() != RETOUR && level() instanceof ServerLevel server) net.lecailloue.onepiece.world.PetitPeuple.parle(server, this, player);
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (!estPaisible() || geste() != DEBOUT || !(tenu.is(Items.GLOW_BERRIES) || tenu.is(Items.SWEET_BERRIES) || tenu.is(Items.APPLE))) return super.mobInteract(player, hand);
        if (level() instanceof ServerLevel server) {
            if (offre > 0) return InteractionResult.CONSUME;
            offre = 2400;
            tenu.consume(1, player);
            face(player, 180);
            lance(SALUE);
            son(SoundEvents.FOX_EAT, 1, 1.3F);
            server.sendParticles(ParticleTypes.HEART, getX(), getY() + getBbHeight() + 0.3, getZ(), 5, 0.3, 0.2, 0.3, 0);
            ItemStack don = random.nextInt(4) == 0 ? new ItemStack(OnePieceMod.FEUILLE_OR.get()) : switch (random.nextInt(genre() == BICHE ? 4 : 7)) {
                case 0 -> new ItemStack(Items.EMERALD, 1 + random.nextInt(2));
                case 1 -> new ItemStack(Items.HONEY_BOTTLE);
                case 2 -> new ItemStack(Items.GOLDEN_CARROT, 2);
                case 3 -> new ItemStack(OnePieceMod.BERRYS.get(1).get());
                case 4 -> new ItemStack(Items.GOLD_NUGGET, 4 + random.nextInt(6));
                case 5 -> new ItemStack(Items.AMETHYST_SHARD, 1 + random.nextInt(3));
                default -> new ItemStack(Items.BONE_MEAL, 3 + random.nextInt(4));
            };
            Vec3 v = player.position().subtract(position()).normalize().scale(0.15);
            ItemEntity e = new ItemEntity(level(), getX(), getY() + 0.8, getZ(), don, v.x, 0.2, v.z);
            e.setDefaultPickUpDelay();
            level().addFreshEntity(e);
        }
        return InteractionResult.sidedSuccess(level().isClientSide);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        if (source.getEntity() instanceof Sylvestre || source.getEntity() instanceof VieilArbre || source.is(DamageTypes.IN_WALL) || geste() == CACHE || source.is(DamageTypes.FALL)) return false;
        if (maitre != null && source.getEntity() != null && source.getEntity().getUUID().equals(maitre)) return false;
        if (metier() > 0) {   // un marchand ne se bat pas : il rentre sous terre, et boude
            if (geste() != RETOUR && source.getEntity() instanceof Player) {
                net.lecailloue.onepiece.world.PetitPeuple.boude(this);
                retourne();
            }
            return false;
        }
        boolean fait = super.hurt(source, amount);
        if (fait && level() instanceof ServerLevel server) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DARK_OAK_LOG.defaultBlockState()), getX(), getY() + getBbHeight() * 0.6, getZ(), 8, 0.2, 0.2, 0.2, 0.06);
            server.sendParticles(FEUILLES, getX(), getY() + getBbHeight(), getZ(), 3, 0.2, 0.2, 0.2, 0);
            if (estPaisible() && source.getEntity() instanceof LivingEntity e && proie(e)) for (Sylvestre s : level().getEntitiesOfClass(Sylvestre.class, getBoundingBox().inflate(12), Sylvestre::estPaisible)) s.sefache(e);
        }
        return fait;
    }

    public void sefache(LivingEntity e) {
        if (metier() > 0) {
            net.lecailloue.onepiece.world.PetitPeuple.boude(this);
            retourne();
            return;
        }
        paisible(false);
        setTarget(e);
        repos = 10;
        son(SoundEvents.FOX_AGGRO, 1, genre() == REJETON ? 1.6F : 0.8F);
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        double pas = position().subtract(xo, yo, zo).horizontalDistance();
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.approach(allure, (float) Mth.clamp(pas / 0.07, 0, 1), 0.2F);
    }

    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || deathTime < 20 || isRemoved()) return;
        server.sendParticles(FEUILLES, getX(), getY() + 0.5, getZ(), 24, getBbWidth() * 0.5, 0.4, getBbWidth() * 0.5, 0);
        server.sendParticles(ParticleTypes.POOF, getX(), getY() + 0.4, getZ(), 10, getBbWidth() * 0.4, 0.3, getBbWidth() * 0.4, 0.02);
        remove(RemovalReason.KILLED);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Genre", genre());
        tag.putBoolean("Paisible", estPaisible());
        tag.putInt("Metier", metier());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        if (tag.contains("Genre")) genre(Mth.clamp(tag.getInt("Genre"), 0, 2));
        super.readAdditionalSaveData(tag);
        paisible(tag.getBoolean("Paisible"));
        metier(tag.getInt("Metier"));
    }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL && !estPaisible()) discard();
        else noActionTime = 0;
    }

    @Override public boolean shouldBeSaved() { return pere == null && !duCoeur && maitre == null && super.shouldBeSaved(); }

    @Override protected boolean shouldDropLoot() { return maitre == null && metier() == 0 && super.shouldDropLoot(); }

    @Override public boolean shouldDropExperience() { return maitre == null && metier() == 0 && super.shouldDropExperience(); }

    @Override public boolean removeWhenFarAway(double d) { return false; }

    @Override public boolean isPickable() { return geste() != RETOUR && geste() != CACHE && super.isPickable(); }

    @Override public boolean isPushable() { return geste() == DEBOUT && metier() == 0 && super.isPushable(); }

    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(1.5); }

    @Override protected SoundEvent getAmbientSound() { return genre() == REJETON ? SoundEvents.AZALEA_LEAVES_STEP : SoundEvents.WOOD_STEP; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.WOOD_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.WOOD_BREAK; }

    @Override public float getVoicePitch() { return (genre() == REJETON ? 1.3F : genre() == SOUCHE ? 0.6F : 0.95F) + random.nextFloat() * 0.1F; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) { playSound(genre() == SOUCHE ? SoundEvents.RAVAGER_STEP : SoundEvents.WOOD_STEP, genre() == SOUCHE ? 0.5F : 0.15F, genre() == REJETON ? 1.4F : 0.9F); }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }
}
