package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.Parvis;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * L'homme pegase du parvis du vent : un guerrier masque aux flammes vertes, et ses trois formes. L'homme se bat de pres, vite, et lance le feu ; aux deux tiers de sa vie, l'hybride : un centaure aile qui charge, se cabre et
 * lance ses plumes ; au dernier tiers, le pegase, qui vole, pique et souffle vers le vide. Ses points faibles : la foulee, la ruee ou le pique qui rate le laissent a genoux.
 * On l'appelle en allumant les quatre braseros (world/Parvis). Le modele et les gestes : tools/vege/pegase.py, client/PegaseRenderer.
 */
public class HommePegase extends PathfinderMob implements Enemy {
    public static final int HUMAIN = 0, HYBRIDE = 1, COMPLET = 2;
    public static final int DEBOUT = 0, ARRIVE = 1, POINGS = 2, TRAITS = 3, FOULEE = 4, CHANGE = 5, NAIT = 6, LASSE = 7, RUADE = 8, PLUMES = 9, RUEE = 10, PIQUE = 11, SOUFFLE = 12, PILIERS = 13;
    /** Les instants ou ses coups portent (ceux de pegase.py). */
    public static final int POING_D = 12, POING_G = 25, PIED = 41, TRAIT_1 = 14, TRAIT_2 = 24, TRAIT_3 = 34, ABAT = 29, BATTEMENT_1 = 22, BATTEMENT_2 = 38, T_ARRIVE = 84, T_CHANGE = 60, PLONGE = 31;
    /** La taille de chaque forme : l'echelle du dessin, puis la boite. */
    public static final float[] ECHELLE = {0.60F, 0.68F, 0.80F};
    private static final EntityDimensions[] BOITES = {EntityDimensions.scalable(1.5F, 3.7F).withEyeHeight(3.4F), EntityDimensions.scalable(2.5F, 4.6F).withEyeHeight(4.2F), EntityDimensions.scalable(3.0F, 4.0F).withEyeHeight(3.9F)};
    private static final double HAUT = 15;

    /** Numero d'ordre * 256 + forme * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(HommePegase.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> EN_VOL = SynchedEntityData.defineId(HommePegase.class, EntityDataSerializers.BOOLEAN);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.NOTCHED_6).setDarkenScreen(false);
    private final Set<Integer> touches = new HashSet<>();
    /** Celui des braseros (et non un pegase sorti d'un oeuf). */
    public boolean duParvis;
    private Vec3 centre, cible, pivot;
    private double rayon = 17, tour;
    private int timer, repos = 24, loin = 60, elan = 90, special = 40, seul, ordre, bloque, coups;
    private float ligne;

    /** Cote client : la forme, le geste en cours et son debut, le chemin parcouru. */
    public int forme, avant, geste = DEBOUT, debut = -999;
    public boolean vole;
    public float combat, combatO, marche, marcheO, allure, allureO, vol, volO, penche, pencheO;

    public HommePegase(EntityType<? extends HommePegase> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 600;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 540).add(Attributes.ARMOR, 10).add(Attributes.ARMOR_TOUGHNESS, 4).add(Attributes.ATTACK_DAMAGE, 9).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.34).add(Attributes.STEP_HEIGHT, 1.6).add(Attributes.FOLLOW_RANGE, 56);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(EN_VOL, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (GESTE.equals(key)) {
            refreshDimensions();
            if (!level().isClientSide) return;
            avant = forme;
            forme = forme();
            geste = geste();
            debut = tickCount;
        }
        if (EN_VOL.equals(key)) vole = entityData.get(EN_VOL);
    }

    public int geste() { return entityData.get(GESTE) & 15; }

    public int forme() { return entityData.get(GESTE) >> 4 & 15; }

    public boolean enVol() { return entityData.get(EN_VOL); }

    @Override
    protected EntityDimensions getDefaultDimensions(Pose pose) { return BOITES[Math.min(2, forme())]; }

    /** Il descend du ciel, bras ouverts, au milieu du parvis. */
    public void arrive(Vec3 milieu, double r, float cap) {
        duParvis = true;
        centre = milieu;
        rayon = r;
        noPhysics = true;
        setNoGravity(true);
        moveTo(milieu.x, milieu.y + HAUT, milieu.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        lance(ARRIVE);
    }

    private void pose(int forme, int g) {
        entityData.set(GESTE, ++ordre * 256 + forme * 16 + g);
        timer = 0;
        coups = 0;
        touches.clear();
        getNavigation().stop();
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        pose(forme(), g);
        if (g == FOULEE || g == RUEE) {
            ligne = getTarget() == null ? yBodyRot : vers(getTarget().position());
            playSound(g == RUEE ? SoundEvents.HORSE_ANGRY : SoundEvents.PLAYER_ATTACK_SWEEP, 2, 0.6F);
        }
        if (g == LASSE) playSound(SoundEvents.HORSE_BREATHE, 2.4F, 0.6F);
        if (g == LASSE || g == SOUFFLE || g == RUADE) aTerre();
        if (g == PIQUE || g == PILIERS) decolle();
        if (g == PILIERS) {   // sorti d'un oeuf, il tourne au-dessus de sa proie
            pivot = centre != null ? centre : sol(getTarget() == null ? position() : getTarget().position());
            tour = Math.atan2(getZ() - pivot.z, getX() - pivot.x);
        }
    }

    /** Passe a cette forme (aussi pour les essais et les photos). */
    public void devient(int forme, int g) {
        aTerre();
        pose(forme, g);
    }

    private void decolle() {
        entityData.set(EN_VOL, true);
        setNoGravity(true);
    }

    private void aTerre() {
        entityData.set(EN_VOL, false);
        setNoGravity(false);
        noPhysics = false;
    }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = ticks;
    }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 26) * (rayon + 26) && !(e instanceof HommePegase) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private Vec3 devant(double d) { return position().add(cap().scale(d)); }

    private Vec3 milieu() { return centre == null ? position() : centre; }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        if (partie(server)) return;
        if (repos > 0) repos--;
        if (loin > 0) loin--;
        if (elan > 0) elan--;
        if (special > 0) special--;
        if (tickCount % 10 == 0) choisit();
        rattrape(server);
        LivingEntity foe = getTarget();
        switch (geste()) {
            case ARRIVE -> arrivee(server, foe);
            case POINGS -> poings(server, foe);
            case TRAITS -> traits(server, foe);
            case FOULEE, RUEE -> ruee(server, foe);
            case CHANGE -> change(server);
            case NAIT -> {
                if (foe != null && timer > 20) face(vers(foe.position()), 6);
                if (timer == 12) playSound(forme() == HYBRIDE ? SoundEvents.HORSE_ANGRY : SoundEvents.HORSE_DEATH, 3, 0.6F);
                if (timer >= 48) souffle(8);
            }
            case LASSE -> {
                if (timer % 8 == 0) server.sendParticles(ParticleTypes.SMOKE, getX(), getY() + 2, getZ(), 6, 0.6, 0.6, 0.6, 0.01);
                if (timer >= (forme() == HUMAIN ? 70 : forme() == HYBRIDE ? 82 : 88)) souffle(10);
            }
            case RUADE -> ruade(server, foe);
            case PLUMES -> plumes(server, foe);
            case PIQUE -> pique(server, foe);
            case SOUFFLE -> tempete(server, foe);
            case PILIERS -> piliers(server, foe);
            default -> chasse(foe);
        }
        int doit = getHealth() < getMaxHealth() / 3 ? COMPLET : getHealth() < getMaxHealth() * 2 / 3 ? HYBRIDE : HUMAIN;
        if (doit > forme() && geste() != CHANGE && geste() != ARRIVE && geste() != NAIT) {
            setHealth(Math.max(getHealth(), getMaxHealth() * (forme() == HUMAIN ? 0.55F : 0.22F)));   // un seul coup ne saute pas une forme
            aTerre();
            lance(CHANGE);
        }
    }

    /** Plus personne sur le parvis : il remonte au ciel, les braseros s'eteignent. */
    private boolean partie(ServerLevel server) {
        if (!duParvis) return false;
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 22, 60, rayon + 22), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 200) {
            if (geste() == DEBOUT && (position().multiply(1, 0, 1).distanceTo(centre.multiply(1, 0, 1)) > rayon + 6 || getY() < centre.y - 6)) {   // il revient d'un coup d'aile
                setTarget(null);
                eclat(server, position().add(0, 1.5, 0), 40);
                teleportTo(centre.x, centre.y, centre.z);
                setDeltaMovement(Vec3.ZERO);
                eclat(server, position().add(0, 1.5, 0), 40);
            }
            return false;
        }
        eclat(server, position().add(0, 1.5, 0), 80);
        Parvis.dort(server);
        discard();
        return true;
    }

    /** Ceux que le vent jette du parvis ne se tuent pas : un courant d'air les porte jusqu'en bas. */
    private void rattrape(ServerLevel server) {
        if (!duParvis || tickCount % 4 != 0) return;
        for (Player p : level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 22, 50, rayon + 22), this::proie))
            if (p.getY() < centre.y - 5 && p.getDeltaMovement().y < -0.7 && !p.onGround()) p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 70, 0, false, false, true));
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        setAggressive(getTarget() != null);
        if (getTarget() instanceof Player p && Math.abs(p.getY() - milieu().y) < 9) return;
        level().getEntitiesOfClass(Player.class, new AABB(milieu(), milieu()).inflate(40, 30, 40), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this) + (e.getY() < milieu().y - 6 ? 900 : 0))).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    // ------------------------------------------------------------------ les gestes de tous

    private static double doux(double f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }

    private void arrivee(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(Vec3.ZERO);
        if (timer <= 48) setPos(centre.x, centre.y + HAUT * (1 - Math.pow(timer / 48.0, 1.6)), centre.z);
        if (timer % 3 == 0 && timer < 48) {
            eclat(server, position().add(0, 2, 0), 6);
            if (timer % 12 == 0) playSound(SoundEvents.PHANTOM_FLAP, 2, 0.6F);
        }
        if (timer == 49) {
            aTerre();
            choc(server, position(), 1.2F);
            feu(FeuPegase.PILIER, position(), Vec3.ZERO, 0, 0);
            for (LivingEntity e : ennemis(position(), 4)) touche(e, force() * 0.6F, ecart(e), 1.1, 0.5);
        }
        if (foe != null && timer > 60) face(vers(foe.position()), 8);
        if (timer >= T_ARRIVE) souffle(6);
    }

    /** Il se ramasse, une colonne de feu vert l'avale ; il en ressort plus grand. */
    private void change(ServerLevel server) {
        setDeltaMovement(getDeltaMovement().multiply(0.4, 1, 0.4));
        if (timer == 1) playSound(SoundEvents.CONDUIT_ACTIVATE, 3, 0.6F);
        if (timer < 44 && timer % 2 == 0) for (int i = 0; i < 6; i++) {
            double a = random.nextDouble() * Mth.TWO_PI, r = 5 - timer * 0.08;
            server.sendParticles(ParticleTypes.GLOW, getX() + Math.cos(a) * r, getY() + random.nextDouble() * 4, getZ() + Math.sin(a) * r, 0, -Math.cos(a) * 0.3, 0.05, -Math.sin(a) * 0.3, 1);
        }
        if (timer == 38) feu(FeuPegase.PILIER, position(), Vec3.ZERO, 0, 1);
        if (timer == 48) {
            choc(server, position(), 1.6F);
            playSound(SoundEvents.TRIDENT_THUNDER.value(), 2, 1.2F);
            for (LivingEntity e : ennemis(position(), 6)) touche(e, force() * 0.7F, ecart(e), 1.6, 0.5);
        }
        if (timer < T_CHANGE) return;
        int f = Math.min(COMPLET, forme() + 1);
        pose(f, NAIT);
        loin = 40;
        elan = 70;
        special = 30;
        if (duParvis) Parvis.forme(server, f);
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 16, 30);
        double d = foe.position().subtract(position()).horizontalDistance() - foe.getBbWidth() / 2, haut = Math.abs(foe.getY() - getY());
        boolean voit = hasLineOfSight(foe);
        if (repos == 0 && onGround()) switch (forme()) {
            case HUMAIN -> {
                if (d < 4.2 && haut < 3) lance(random.nextInt(5) == 0 && elan == 0 ? FOULEE : POINGS);
                else if (d > 7 && elan == 0 && voit && haut < 3) lance(FOULEE);
                else if (d > 6 && loin == 0 && voit) lance(TRAITS);
            }
            case HYBRIDE -> {
                if (d < 5.5 && special == 0) lance(RUADE);
                else if (d > 7 && elan == 0 && voit && haut < 3) lance(RUEE);
                else if (loin == 0 && voit) lance(random.nextInt(3) == 0 ? TRAITS : PLUMES);
                else if (d < 5) lance(RUADE);
            }
            default -> {
                if (special == 0) lance(PILIERS);
                else if (elan == 0) lance(PIQUE);
                else if (loin == 0 && d < 16) lance(SOUFFLE);
                else if (d < 5) lance(RUADE);
            }
        }
        if (geste() != DEBOUT) return;
        if (d < (forme() == HUMAIN ? 2.2 : 3.4)) {
            getNavigation().stop();
            face(vers(foe.position()), 9);
        } else avance(foe, forme() == HUMAIN ? 1 : 1.15);
    }

    /** Il va droit devant ; s'il bute, il cherche un chemin. Il ne se jette pas dans le vide. */
    private void avance(LivingEntity foe, double vite) {
        Vec3 but = foe.position();
        if (centre != null) {
            Vec3 d = but.subtract(centre).multiply(1, 0, 1);
            if (d.length() > rayon - 1.5) but = centre.add(d.normalize().scale(rayon - 1.5));
        }
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        if (bloque > 16) {
            if (tickCount % 10 == 0) getNavigation().moveTo(but.x, but.y, but.z, vite);
            if (bloque > 50) {
                bloque = 0;
                if (forme() == HUMAIN) lance(TRAITS);
                else if (forme() == HYBRIDE) lance(PLUMES);
                else lance(PIQUE);
                return;
            }
            if (getNavigation().isInProgress()) return;
        } else if (getNavigation().isInProgress()) getNavigation().stop();
        getMoveControl().setWantedPosition(but.x, but.y, but.z, vite);
    }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE); }

    private Vec3 ecart(LivingEntity e) { return e.position().subtract(position()).multiply(1, 0, 1).normalize(); }

    void touche(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().mobAttack(this), mal)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    private void feu(int genre, Vec3 p, Vec3 vitesse, int attente, int taille) {
        FeuPegase f = OnePieceMod.FEU_PEGASE.get().create(level());
        f.prepare(this, genre, attente, taille);
        f.moveTo(p.x, p.y, p.z, (float) (Mth.atan2(-vitesse.x, vitesse.z) * Mth.RAD_TO_DEG), 0);
        f.setDeltaMovement(vitesse);
        level().addFreshEntity(f);
    }

    // ------------------------------------------------------------------ l'homme

    /** Droite, gauche, puis un coup de pied tournant qui balaie tout autour. */
    private void poings(ServerLevel server, LivingEntity foe) {
        if (foe != null && (timer < 10 || timer > 15 && timer < 23 || timer > 28 && timer < 36)) face(vers(foe.position()), 14);
        if (timer == POING_D - 3 || timer == POING_G - 3 || timer == PIED - 5) {
            double d = foe == null ? 0 : foe.position().subtract(position()).horizontalDistance();
            if (d > 2.2) setDeltaMovement(getDeltaMovement().add(cap().scale(Math.min(0.75, d * 0.16))));
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.6F, 0.8F);
        }
        if (timer == POING_D || timer == POING_G) {
            Vec3 p = devant(2).add(0, 2, 0);
            eclat(server, p, 14);
            playSound(SoundEvents.BLAZE_SHOOT, 1, 1.3F);
            for (LivingEntity e : ennemis(devant(1.8), 2.3)) {
                touche(e, force(), cap(), 0.45, 0.12);
                e.igniteForSeconds(2);
            }
        }
        if (timer == PIED) {
            playSound(SoundEvents.PLAYER_ATTACK_CRIT, 2, 0.6F);
            for (int i = 0; i < 26; i++) {
                double a = i * Mth.TWO_PI / 26;
                server.sendParticles(ParticleTypes.GLOW, getX() + Math.cos(a) * 3, getY() + 1.6, getZ() + Math.sin(a) * 3, 1, 0.1, 0.1, 0.1, 0.05);
            }
            for (LivingEntity e : ennemis(position(), 3.8)) touche(e, force() * 1.2F, ecart(e), 1.3, 0.4);
        }
        if (timer >= 54) souffle(12);
    }

    /** Trois boules de feu vert, une main apres l'autre. L'hybride en lance trois a la fois. */
    private void traits(ServerLevel server, LivingEntity foe) {
        if (foe != null) face(vers(foe.position()), 12);
        if (timer == TRAIT_1 || timer == TRAIT_2 || timer == TRAIT_3) {
            Vec3 d = devant(1.4).add(cap().yRot(timer == TRAIT_2 ? 1.57F : -1.57F).scale(0.8)).add(0, forme() == HUMAIN ? 2.7 : 3.6, 0);
            Vec3 but = foe == null ? devant(12).add(0, 1, 0) : foe.position().add(0, foe.getBbHeight() * 0.5, 0).add(foe.getKnownMovement().multiply(6, 0, 6));
            Vec3 v = but.subtract(d).normalize().scale(1.05);
            for (int k = forme() == HYBRIDE ? -1 : 0; k <= (forme() == HYBRIDE ? 1 : 0); k++) feu(FeuPegase.BOULE, d, v.yRot(k * 0.24F), 0, 0);
            playSound(SoundEvents.BLAZE_SHOOT, 2, 0.7F);
            playSound(SoundEvents.FIRECHARGE_USE, 1.6F, 0.6F);
        }
        if (timer < 48) return;
        loin = forme() == HUMAIN ? 110 : 90;
        souffle(10);
    }

    /** La foulee de l'homme, la ruee du centaure : tout droit, une trainee de flammes derriere lui. Un mur, ou une proie qui s'ecarte, et il perd l'equilibre. */
    private void ruee(ServerLevel server, LivingEntity foe) {
        boolean h = geste() == FOULEE;
        int pret = h ? 9 : 14, fin = h ? 26 : 54;
        if (foe != null && timer < pret + 2) ligne = Mth.approachDegrees(ligne, vers(foe.position()), 14);
        face(ligne, 20);
        if (timer == pret) playSound(h ? SoundEvents.TRIDENT_RIPTIDE_1.value() : SoundEvents.HORSE_GALLOP, 2, 0.8F);
        if (timer < pret) return;
        Vec3 way = Vec3.directionFromRotation(0, ligne);
        boolean vide = false, mur = false;
        if (timer <= fin) {
            double vite = h ? 1.05 : 0.78;
            Vec3 p = position().add(way.scale(vite * 2 + getBbWidth() / 2));
            vide = centre != null && p.subtract(centre).horizontalDistance() > rayon + 0.5 || sol(p).y < getY() - 2.5;
            mur = horizontalCollision && timer > pret + 2;
            if (!vide) setDeltaMovement(way.x * vite, getDeltaMovement().y, way.z * vite);
            else setDeltaMovement(0, getDeltaMovement().y, 0);
            for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.6, 0, 0.6).expandTowards(way.scale(1.4)), this::ennemi)) if (touches.add(e.getId())) {
                touche(e, force() * (h ? 1.1F : 1.4F), way, h ? 0.8 : 1.6, h ? 0.35 : 0.6);
                e.igniteForSeconds(3);
                coups++;
            }
            if (timer % (h ? 3 : 4) == 0) feu(FeuPegase.TRAINEE, sol(position()), Vec3.ZERO, 0, 0);
            if (!h && timer % 5 == 0) pas(server);
        }
        if (mur) {
            choc(server, devant(1.4), 0.8F);
            fini(h, true);
        } else if (vide) fini(h, coups == 0);
        else if (timer >= (h ? 40 : 62)) fini(h, coups == 0);
    }

    private void fini(boolean h, boolean rate) {
        elan = h ? 120 : 150;
        setDeltaMovement(0, getDeltaMovement().y, 0);
        if (rate) lance(LASSE);
        else souffle(10);
    }

    // ------------------------------------------------------------------ l'hybride

    /** Il se cabre, puis ses sabots s'abattent : une onde de feu fait le tour. Le pegase le fait aussi. */
    private void ruade(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 22) face(vers(foe.position()), 9);
        if (timer == 8) playSound(SoundEvents.HORSE_ANGRY, 2.6F, 0.6F);
        if (timer == ABAT) {
            choc(server, devant(2), 1.5F);
            for (LivingEntity e : ennemis(devant(2), 3)) if (touches.add(e.getId())) touche(e, force() * 1.4F, ecart(e), 0.9, 0.7);
            for (int i = 0; i < 7; i++) feu(FeuPegase.TRAINEE, sol(devant(2).add(new Vec3(2.6, 0, 0).yRot(i * Mth.TWO_PI / 7))), Vec3.ZERO, 0, 0);
        }
        if (timer > ABAT && timer <= ABAT + 16) onde(server, devant(2), 1.5 + (timer - ABAT) * 0.7);
        if (timer < 54) return;
        special = 130;
        souffle(14);
    }

    private void onde(ServerLevel server, Vec3 o, double r) {
        for (int i = 0, n = (int) (8 + r * 4); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * r, o.y, o.z + Math.sin(a) * r));
            server.sendParticles(ParticleTypes.GLOW, p.x, p.y + 0.3, p.z, 2, 0.1, 0.25, 0.1, 0.02);
            server.sendParticles(ParticleTypes.CLOUD, p.x, p.y + 0.2, p.z, 0, Math.cos(a) * 0.2, 0.05, Math.sin(a) * 0.2, 1);
        }
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(o, o).inflate(r + 1, 4, r + 1), this::ennemi)) {
            Vec3 to = e.position().subtract(o).multiply(1, 0, 1);
            if (to.length() > r + 0.7 || to.length() < r - 1.5 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.1, 0)) || !touches.add(e.getId())) continue;
            touche(e, force() * 0.8F, to.normalize(), 0.7, 0.6);
        }
    }

    /** Deux battements d'ailes : chacun jette un eventail de plumes tranchantes. */
    private void plumes(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 36) face(vers(foe.position()), 10);
        if (timer == 14 || timer == 31) playSound(SoundEvents.PHANTOM_FLAP, 2.4F, 0.6F);
        if (timer == BATTEMENT_1 || timer == BATTEMENT_2) {
            playSound(SoundEvents.ENDER_DRAGON_FLAP, 2.4F, 1.1F);
            playSound(SoundEvents.TRIDENT_THROW.value(), 2, 0.7F);
            Vec3 d = devant(1).add(0, 3.4, 0), but = foe == null ? devant(12).add(0, 1, 0) : foe.position().add(0, foe.getBbHeight() * 0.5, 0);
            Vec3 v = but.subtract(d).normalize().scale(1.25);
            int n = timer == BATTEMENT_1 ? 4 : 3;
            for (int k = -n; k <= n; k++) feu(FeuPegase.PLUME, d.add(cap().yRot(-1.57F).scale(k * 0.35)), v.yRot(-k * 0.15F + (timer == BATTEMENT_1 ? 0 : 0.07F)), 0, 0);
            vent(server, 6, 0.35);
        }
        if (timer < 58) return;
        loin = 110;
        souffle(12);
    }

    /** Un souffle qui repousse ce qui est devant lui. */
    private void vent(ServerLevel server, double long_, double pousse) {
        Vec3 o = position().add(0, 1.6, 0);
        for (int i = 0; i < 40; i++) {
            Vec3 d = cap().yRot((float) (random.nextGaussian() * 0.42));
            server.sendParticles(ParticleTypes.CLOUD, o.x + d.x * 2, o.y + random.nextDouble() * 2, o.z + d.z * 2, 0, d.x * 0.9, 0.02, d.z * 0.9, 1);
        }
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(long_, 3, long_), this::ennemi)) {
            Vec3 to = e.position().subtract(position()).multiply(1, 0, 1);
            if (to.length() > long_ || to.normalize().dot(cap()) < 0.35 && to.length() > 2 || abrite(e)) continue;
            double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE), k = pousse * (1.25 - to.length() / long_ * 0.6) * (e.isShiftKeyDown() ? 0.35 : 1);
            e.setDeltaMovement(e.getDeltaMovement().add(to.normalize().scale(k * held)).add(0, 0.05, 0));
            e.hurtMarked = true;
        }
    }

    /** Une colonne entre lui et sa proie arrete le vent. */
    private boolean abrite(LivingEntity e) {
        Vec3 a = position().add(0, 1.6, 0), b = e.position().add(0, 1, 0);
        return level().clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS;
    }

    // ------------------------------------------------------------------ le pegase

    /** Il monte, guette, et plonge. Touche ou non, il s'ecrase ; s'il a manque sa proie, il reste couche, a bout de souffle. */
    private void pique(ServerLevel server, LivingEntity foe) {
        if (timer <= 26) {
            Vec3 haut = (foe == null ? position() : foe.position()).add(cap().scale(-9));
            if (centre != null) {
                Vec3 d = haut.subtract(centre).multiply(1, 0, 1);
                if (d.length() > rayon) haut = centre.add(d.normalize().scale(rayon));
            }
            haut = new Vec3(haut.x, (centre == null ? foe == null ? getY() : foe.getY() : centre.y) + 9, haut.z);
            setDeltaMovement(haut.subtract(position()).scale(0.14));
            if (foe != null) face(vers(foe.position()), 14);
            if (timer % 9 == 1) playSound(SoundEvents.ENDER_DRAGON_FLAP, 2, 1.2F);
            if (timer == 18) playSound(SoundEvents.HORSE_ANGRY, 3, 0.8F);
            return;
        }
        if (timer == 27) {
            cible = sol(foe == null ? devant(9) : foe.position().add(foe.getKnownMovement().multiply(5, 0, 5)).add(0, 1, 0));
            if (centre != null && cible.y < centre.y - 4) cible = centre;
            face(vers(cible), 90);
            playSound(SoundEvents.PHANTOM_SWOOP, 3, 0.7F);
        }
        if (timer < PLONGE) {
            setDeltaMovement(Vec3.ZERO);
            return;
        }
        noPhysics = true;
        Vec3 d = cible.subtract(position());
        double vite = Math.min(1.5, 0.9 + (timer - PLONGE) * 0.15);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.7), this::ennemi)) if (touches.add(e.getId())) {
            touche(e, force() * 1.6F, cap(), 1.4, 0.5);
            coups++;
        }
        eclat(server, position().add(0, 2, 0), 5);
        if (d.length() > vite + 0.2 && timer < 70) {
            setDeltaMovement(d.normalize().scale(vite));
            return;
        }
        setPos(cible.x, cible.y, cible.z);
        setDeltaMovement(Vec3.ZERO);
        aTerre();
        choc(server, position(), 1.8F);
        for (LivingEntity e : ennemis(position(), 4)) if (touches.add(e.getId())) touche(e, force(), ecart(e), 1, 0.6);
        for (int i = 0; i < 6; i++) feu(FeuPegase.TRAINEE, sol(position().add(new Vec3(3, 0, 0).yRot(i * Mth.TWO_PI / 6))), Vec3.ZERO, 0, 0);
        elan = 150;
        if (coups == 0) lance(LASSE);
        else souffle(10);
    }

    /** Trois grands battements : le vent pousse vers le vide, des plumes filent dedans. Une colonne abrite ; accroupi, on tient mieux. */
    private void tempete(ServerLevel server, LivingEntity foe) {
        if (foe != null) face(vers(foe.position()), 5);
        if (timer == 12 || timer == 33 || timer == 49) playSound(SoundEvents.ENDER_DRAGON_FLAP, 3, 0.8F);
        boolean bat = timer >= 24 && timer <= 30 || timer >= 40 && timer <= 46 || timer >= 56 && timer <= 62;
        if (bat) vent(server, 20, 0.26);
        if (timer == 25 || timer == 41 || timer == 57) {
            playSound(SoundEvents.TRIDENT_RIPTIDE_2.value(), 2.4F, 0.6F);
            Vec3 d = devant(2).add(0, 3, 0), but = foe == null ? devant(12) : foe.position().add(0, 1, 0), v = but.subtract(d).normalize().scale(1.35);
            for (int k = -2; k <= 2; k++) feu(FeuPegase.PLUME, d, v.yRot(k * 0.2F), 0, 0);
        }
        if (timer < 76) return;
        loin = 150;
        souffle(10);
    }

    /** Il galope dans le ciel autour du parvis ; sous ses proies, le sol rougeoie de vert, puis une colonne de feu jaillit. */
    private void piliers(ServerLevel server, LivingEntity foe) {
        Vec3 o = pivot == null ? milieu() : pivot;
        tour += 0.055;
        double r = Math.min(rayon - 3, 12), h = o.y + 8 * doux(timer / 24.0) * (timer > 120 ? 1 - doux((timer - 120) / 20.0) : 1);
        Vec3 but = new Vec3(o.x + Math.cos(tour) * r, h, o.z + Math.sin(tour) * r);
        noPhysics = true;
        setDeltaMovement(but.subtract(position()).scale(0.2));
        Vec3 v = getDeltaMovement();
        if (v.horizontalDistanceSqr() > 0.01) face((float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG), 12);
        if (timer % 12 == 0) playSound(SoundEvents.HORSE_GALLOP, 2, 0.8F);
        if (timer % 20 == 0) playSound(SoundEvents.ENDER_DRAGON_FLAP, 1.6F, 1.3F);
        if (timer > 20 && timer < 116 && timer % 13 == 0) {
            List<Player> l = level().getEntitiesOfClass(Player.class, new AABB(o, o).inflate(rayon + 4, 14, rayon + 4), this::proie);
            java.util.ArrayList<LivingEntity> tous = new java.util.ArrayList<>(l);
            if (foe != null && !tous.contains(foe)) tous.add(foe);
            for (LivingEntity e : tous) feu(FeuPegase.PILIER, sol(e.position().add(e.getKnownMovement().multiply(7, 0, 7)).add(0, 0.5, 0)), Vec3.ZERO, 24, 0);
            double a = random.nextDouble() * Mth.TWO_PI, q = Math.sqrt(random.nextDouble()) * (rayon - 3);
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * q, o.y + 0.5, o.z + Math.sin(a) * q));
            if (Math.abs(p.y - o.y) < 3) feu(FeuPegase.PILIER, p, Vec3.ZERO, 24, 0);
        }
        if (timer < 142) return;
        aTerre();
        setPos(getX(), sol(position()).y, getZ());
        special = 260;
        elan = Math.min(elan, 20);
        souffle(8);
    }

    // ------------------------------------------------------------------ le sol, le feu, la poussiere

    private List<LivingEntity> ennemis(Vec3 p, double r) {
        return level().getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(r, 3.4, r), e -> ennemi(e) && e.position().subtract(p).horizontalDistance() < r + e.getBbWidth() / 2);
    }

    private Vec3 sol(Vec3 p) {
        BlockPos.MutableBlockPos q = BlockPos.containing(p.x, p.y + 2, p.z).mutable();
        int n = 0;
        while (n++ < 24 && level().getBlockState(q).getCollisionShape(level(), q).isEmpty()) q.move(0, -1, 0);
        return n > 24 ? p.add(0, -24, 0) : new Vec3(p.x, q.getY() + level().getBlockState(q).getCollisionShape(level(), q).max(net.minecraft.core.Direction.Axis.Y), p.z);
    }

    static void eclat(ServerLevel server, Vec3 p, int n) {
        server.sendParticles(ParticleTypes.GLOW, p.x, p.y, p.z, n, 0.5, 0.6, 0.5, 0.25);
        server.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.x, p.y, p.z, n / 3, 0.6, 0.6, 0.6, 0.1);
    }

    private void choc(ServerLevel server, Vec3 p, float force) {
        Vec3 s = sol(p);
        BlockState b = server.getBlockState(BlockPos.containing(s.x, s.y - 0.5, s.z));
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b.isAir() ? Blocks.CALCITE.defaultBlockState() : b), s.x, s.y + 0.2, s.z, (int) (50 * force), 1.2 * force, 0.1, 1.2 * force, 0.15);
        eclat(server, s.add(0, 0.6, 0), (int) (36 * force));
        playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.2F + force * 0.5F, 0.8F);
        playSound(SoundEvents.ANVIL_LAND, 0.8F, 0.5F);
    }

    private void pas(ServerLevel server) {
        playSound(forme() == HUMAIN ? SoundEvents.ARMOR_EQUIP_NETHERITE.value() : SoundEvents.HORSE_GALLOP, forme() == HUMAIN ? 0.7F : 1.8F, 0.8F);
        Vec3 p = position();
        if (forme() != COMPLET) server.sendParticles(ParticleTypes.GLOW, p.x, p.y + 0.2, p.z, 4, 0.5, 0.1, 0.5, 0.03);
    }

    // ------------------------------------------------------------------ les coups recus

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (!ultime && (geste() == ARRIVE || geste() == CHANGE || geste() == NAIT || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_FIRE) || source.is(DamageTypes.IN_WALL))) return false;
        if (geste() == LASSE) amount *= 1.8F;
        if (!ultime && forme() < COMPLET) amount = Math.min(amount, Math.max(1, getHealth() - getMaxHealth() * (forme() == HUMAIN ? 0.5F : 0.2F)) * 1.6F);   // il change avant de tomber
        boolean fait = super.hurt(source, amount);
        if (fait) {
            if (level() instanceof ServerLevel server) eclat(server, position().add(0, getBbHeight() * 0.6, 0), geste() == LASSE ? 16 : 5);
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        aTerre();
        if (forme() != COMPLET) pose(COMPLET, DEBOUT);
        playSound(SoundEvents.HORSE_DEATH, 3, 0.5F);
        if (duParvis) Parvis.tombe(server);
    }

    /** Il se cabre une derniere fois, s'effondre, et s'en va en braises vertes. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime == 56) choc(server, position(), 1);
        if (deathTime > 70 && deathTime % 3 == 0) eclat(server, position().add(0, 1.4, 0), 14);
        if (deathTime < 112) return;
        eclat(server, position().add(0, 1.4, 0), 120);
        playSound(SoundEvents.CONDUIT_DEACTIVATE, 3, 0.7F);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        double pas = position().subtract(xo, yo, zo).horizontalDistance();
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.approach(allure, (float) Mth.clamp(pas / (forme == HUMAIN ? 0.17 : 0.22), 0, 1.6), 0.14F);
        volO = vol;
        vol = Mth.approach(vol, vole ? 1 : 0, 0.12F);
        combatO = combat;
        combat = Mth.approach(combat, isAggressive() || geste != DEBOUT ? 1 : 0, 0.08F);
        pencheO = penche;
        penche = Mth.lerp(0.2F, penche, (float) Mth.clamp((getY() - yo) * 40, -34, 34));
    }

    /** Combien la terre tremble (client/QuakeShake). */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut;
        int coup = switch (geste) { case ARRIVE -> 49; case CHANGE -> 48; case RUADE -> ABAT; default -> -1; };
        if (geste == LASSE && forme == COMPLET && t < 14) return 0.6F * (1 - t / 14);
        return coup > 0 && t > coup ? 0.6F * Math.max(0, 1 - (t - coup) / 14) : 0;
    }

    @Override public int getMaxHeadYRot() { return 60; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    /** Celui des braseros n'est pas dans la sauvegarde : il faut les rallumer. */
    @Override public boolean shouldBeSaved() { return !duParvis && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** Ses ailes et ses flammes sortent de la boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(5); }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return forme() == HUMAIN ? SoundEvents.ARMOR_EQUIP_NETHERITE.value() : SoundEvents.HORSE_HURT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.HORSE_DEATH; }

    @Override public float getVoicePitch() { return 0.6F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 1.6F; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) {
        if (level() instanceof ServerLevel server && geste() == DEBOUT) pas(server);
    }

    @Override protected float nextStep() { return (int) moveDist + (forme() == HUMAIN ? 1.4F : 2); }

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
}
