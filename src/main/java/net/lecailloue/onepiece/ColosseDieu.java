package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.Offrande;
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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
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
import org.joml.Vector3f;

import java.util.Comparator;
import java.util.HashSet;
import java.util.Set;

/**
 * Le colosse du dieu endormi : un geant de marbre veine d'or qui sort du bassin quand on y jette une offrande (world/Offrande).
 * Ses coups : les deux poings l'un apres l'autre ; la main abattue, dont la faille court droit devant ; les deux poings au sol, dont l'onde fait le tour ; le rocher, arrache et lance ; la charge, l'epaule en avant.
 * Apres une onde, une charge ou un bond, il reste a genoux, sans force : la fente de sa poitrine est a portee. A moitie de sa vie, il se met a bondir et les failles vont par trois.
 * Le modele et les gestes : tools/vege/titan.py, client/ColosseRenderer.
 */
public class ColosseDieu extends PathfinderMob implements Enemy {
    public static final int DEBOUT = 0, EVEIL = 1, POINGS = 2, FAILLE = 3, SEISME = 4, ROCHER = 5, CHARGE = 6, BOND = 7, LASSE = 8;
    /** La duree des gestes, en ticks (ceux de titan.py). */
    public static final int T_EVEIL = 134, T_POINGS = 56, T_FAILLE = 58, T_SEISME = 64, T_ROCHER = 74, T_CHARGE = 72, T_BOND = 74, T_LASSE = 84, T_MORT = 104;
    /** Les instants ou ses coups portent. */
    public static final int COUP_D = 19, COUP_G = 40, ABAT = 23, ONDE = 29, SAISIT = 20, LANCE = 50, ENVOL = 19, CHUTE = 43;
    /** La vitesse de la faille et de l'onde, en blocs par tick. */
    public static final double V_FAILLE = 1.0, V_ONDE = 0.62;
    /** Il commence sous l'eau, assez bas pour disparaitre. */
    private static final double FOND = 6.4;

    /** Numero d'ordre * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(ColosseDieu.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> COLERE = SynchedEntityData.defineId(ColosseDieu.class, EntityDataSerializers.BOOLEAN);
    /** Le rocher en vol : ou il est, et s'il vole. */
    private static final EntityDataAccessor<Vector3f> ROC = SynchedEntityData.defineId(ColosseDieu.class, EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<Boolean> VOLE = SynchedEntityData.defineId(ColosseDieu.class, EntityDataSerializers.BOOLEAN);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Set<Integer> touches = new HashSet<>();
    /** Celui du bassin (et non un colosse sorti d'un oeuf) : son arene, sa chute et son depart comptent. */
    public boolean duDieu;
    private Vec3 centre, sortie, roc, vitesse, depart, cible;
    private double rayon = 40;
    private int timer, repos = 20, onde = 120, rocher = 60, elan = 90, bond = 40, seul, ordre, bloque;
    private float ligne;

    /** Cote client : le geste en cours, son debut, le chemin marche, le rocher. */
    public int geste = DEBOUT, debut = -999;
    public float marche, marcheO, allure, allureO;
    public Vec3 pierre = Vec3.ZERO, pierreO = Vec3.ZERO;
    public boolean vole;

    public ColosseDieu(EntityType<? extends ColosseDieu> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 500;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 480).add(Attributes.ARMOR, 14).add(Attributes.ARMOR_TOUGHNESS, 4).add(Attributes.ATTACK_DAMAGE, 11).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.STEP_HEIGHT, 2.1).add(Attributes.FOLLOW_RANGE, 56).add(Attributes.WATER_MOVEMENT_EFFICIENCY, 1);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(COLERE, false);
        builder.define(ROC, new Vector3f());
        builder.define(VOLE, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!level().isClientSide) return;
        if (GESTE.equals(key)) {
            geste = entityData.get(GESTE) & 15;
            debut = tickCount;
        }
        if (VOLE.equals(key)) vole = entityData.get(VOLE);
    }

    public int geste() { return entityData.get(GESTE) & 15; }

    public boolean colere() { return entityData.get(COLERE); }

    /** Il sort de l'eau, a genoux, ici. */
    public void sort(Vec3 ici, Vec3 milieu, double r, float cap) {
        duDieu = true;
        sortie = ici;
        centre = milieu;
        rayon = r;
        noPhysics = true;
        setNoGravity(true);
        moveTo(ici.x, ici.y - FOND, ici.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        lance(EVEIL);
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        entityData.set(GESTE, ++ordre * 16 + g);
        timer = 0;
        touches.clear();
        getNavigation().stop();
        if (g == CHARGE) {
            ligne = getTarget() == null ? yBodyRot : vers(getTarget().position());
            playSound(SoundEvents.RAVAGER_ROAR, 2.4F, 0.5F);
        }
        if (g == LASSE) playSound(SoundEvents.IRON_GOLEM_DAMAGE, 2.4F, 0.4F);
    }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = ticks;
    }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 12) * (rayon + 12) && !(e instanceof ColosseDieu) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    private boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 devant(double loin) { return position().add(Vec3.directionFromRotation(0, getYRot()).scale(loin)); }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        roule(server);
        if (partie(server)) return;
        if (repos > 0) repos--;
        if (onde > 0) onde--;
        if (rocher > 0) rocher--;
        if (elan > 0) elan--;
        if (bond > 0) bond--;
        if (tickCount % 10 == 0) choisit();
        LivingEntity foe = getTarget();
        switch (geste()) {
            case EVEIL -> eveil(server, foe);
            case POINGS -> poings(foe);
            case FAILLE -> faille(server, foe);
            case SEISME -> seisme(server, foe);
            case ROCHER -> rocher(server, foe);
            case CHARGE -> charge(server, foe);
            case BOND -> bond(server, foe);
            case LASSE -> {
                if (timer % 6 == 0) gravats(6);
                if (timer >= T_LASSE) souffle(10);
            }
            default -> chasse(foe);
        }
        if (!colere() && geste() != EVEIL && getHealth() < getMaxHealth() / 2) {
            entityData.set(COLERE, true);
            bond = 20;
            playSound(SoundEvents.RAVAGER_ROAR, 3, 0.4F);
            playSound(SoundEvents.CONDUIT_ATTACK_TARGET, 3, 0.5F);
            Vec3 p = devant(0.9);
            server.sendParticles(ParticleTypes.GLOW, p.x, getY() + 5.4, p.z, 80, 0.3, 0.8, 0.3, 0.4);
        }
    }

    /** Plus personne dans la clairiere : il s'enfonce, l'offrande est perdue. */
    private boolean partie(ServerLevel server) {
        if (!duDieu) return false;
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 14), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 200) {
            if (position().distanceToSqr(centre) > (rayon + 8) * (rayon + 8) && geste() == DEBOUT) {   // il ne quitte pas la clairiere du dieu
                setTarget(null);
                teleportTo(sortie.x, sortie.y, sortie.z);
            }
            return false;
        }
        gravats(80);
        Offrande.dort(server);
        discard();
        return true;
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        if (getTarget() instanceof Player) return;
        level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(44, 20, 44), this::proie).stream().min(Comparator.comparingDouble(this::distanceToSqr)).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    // ------------------------------------------------------------------ les gestes

    private static double doux(double f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }

    /** L'eau bouillonne, il monte, un genou et un poing au sol ; ses yeux s'allument, il se releve. */
    private void eveil(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(Vec3.ZERO);
        if (timer <= 62) setPos(sortie.x, sortie.y - FOND * (1 - doux((timer - 4) / 56.0)), sortie.z);
        if (timer < 66 && timer % 2 == 0) {
            double eau = sortie.y + 1;
            server.sendParticles(ParticleTypes.SPLASH, sortie.x, eau, sortie.z, 60, 2.2, 0.2, 2.2, 0.4);
            server.sendParticles(ParticleTypes.CLOUD, sortie.x, eau, sortie.z, 5, 2, 0.2, 2, 0.05);
            if (timer % 8 == 0) playSound(SoundEvents.DEEPSLATE_BREAK, 2.4F, 0.5F);
            if (timer % 14 == 0) playSound(SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 2, 0.5F);
        }
        if (timer < 90 && timer % 4 == 0) server.sendParticles(ParticleTypes.FALLING_WATER, getX(), getY() + 4, getZ(), 24, 1.8, 1.6, 1.4, 0);
        if (timer == 64) {
            noPhysics = false;
            setNoGravity(false);
            playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.6F, 0.5F);
            souleve(server, position(), 2.5);
        }
        if (timer == 78) playSound(SoundEvents.CONDUIT_ACTIVATE, 3, 0.6F);
        if (timer == 100) playSound(SoundEvents.RAVAGER_ROAR, 3, 0.45F);
        if (timer == 112 || timer == 128) pas(server);
        if (foe != null && timer > 92) face(vers(foe.position()), 3);
        if (timer >= T_EVEIL) souffle(8);
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 12, 30);
        double loin = foe.position().subtract(position()).horizontalDistance() - foe.getBbWidth() / 2, haut = Math.abs(foe.getY() - getY());
        if (repos == 0 && onGround()) {
            if (loin < 8.5 && onde == 0) lance(SEISME);
            else if (colere() && bond == 0 && loin > 6 && loin < 24) lance(BOND);
            else if (loin < 6.2 && haut < 6) lance(random.nextInt(3) == 0 ? FAILLE : POINGS);
            else if (loin > 9 && loin < 26 && elan == 0 && haut < 4 && hasLineOfSight(foe)) lance(CHARGE);
            else if (loin > 11 && rocher == 0 && hasLineOfSight(foe)) lance(ROCHER);
            else if (loin < 15 && haut < 5 && random.nextInt(24) == 0) lance(FAILLE);
        }
        if (geste() != DEBOUT) return;
        if (loin < 3.4) {
            getNavigation().stop();
            face(vers(foe.position()), 6);
        } else avance(foe, colere() ? 1.25 : 1);
    }

    /** Il va droit devant ; s'il bute, il cherche un chemin. */
    private void avance(LivingEntity foe, double vite) {
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        if (bloque > 24) {
            if (tickCount % 10 == 0) getNavigation().moveTo(foe, vite);
            if (getNavigation().isInProgress()) return;
            if (bloque > 60) {
                bloque = 0;
                if (repos == 0 && onGround()) lance(rocher < 40 ? ROCHER : FAILLE);
                return;
            }
        } else if (getNavigation().isInProgress()) getNavigation().stop();
        getMoveControl().setWantedPosition(foe.getX(), foe.getY(), foe.getZ(), vite);
    }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE); }

    private void touche(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().mobAttack(this), mal)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    /** Le poing droit, puis le gauche. */
    private void poings(LivingEntity foe) {
        if (foe != null && (timer < 15 || timer > 25 && timer < 36)) face(vers(foe.position()), 9);
        Vec3 way = Vec3.directionFromRotation(0, getYRot());
        if (timer == COUP_D - 4 || timer == COUP_G - 4) {
            setDeltaMovement(getDeltaMovement().add(way.scale(0.55)));
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2.4F, 0.4F);
        }
        if (timer == COUP_D || timer == COUP_G) {
            playSound(SoundEvents.IRON_GOLEM_ATTACK, 2.4F, 0.5F);
            for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(7, 1, 7), this::ennemi)) {
                double loin = e.position().subtract(position()).horizontalDistance() - e.getBbWidth() / 2;
                if (loin > 7.4 || loin > 2 && Math.abs(Mth.wrapDegrees(vers(e.position()) - yBodyRot)) > 38) continue;
                touche(e, force(), way, 1.3, 0.35);
            }
        }
        if (timer >= T_POINGS) souffle(colere() ? 8 : 16);
    }

    /** Sa main s'abat : une faille court devant lui, les pierres sautent du sol. En colere, trois failles. */
    private void faille(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 19) face(vers(foe.position()), 10);
        if (timer == 14) playSound(SoundEvents.RAVAGER_ATTACK, 2, 0.4F);
        if (timer == ABAT) {
            choc(server, devant(2.6), 1);
            for (LivingEntity e : ennemis(devant(2.6), 2.6)) touche(e, force(), Vec3.directionFromRotation(0, getYRot()), 0.8, 0.5);
        }
        if (timer > ABAT && timer <= ABAT + 16) for (int k = colere() ? -1 : 0; k <= (colere() ? 1 : 0); k++) {
            Vec3 dir = Vec3.directionFromRotation(0, getYRot() + k * 27), p = sol(position().add(dir.scale(3 + (timer - ABAT) * V_FAILLE)));
            poussiere(server, p, 10, 0.5);
            for (LivingEntity e : ennemis(p, 1.5)) if (touches.add(e.getId())) touche(e, force() * 0.85F, dir, 0.35, 0.8);
        }
        if (timer > ABAT && timer < ABAT + 16 && timer % 3 == 0) playSound(SoundEvents.DEEPSLATE_BREAK, 2, 0.5F);
        if (timer >= T_FAILLE) souffle(colere() ? 8 : 18);
    }

    /** Les deux poings : l'onde fait le tour, il faut sauter par-dessus. Ensuite il est sans force. */
    private void seisme(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 24) face(vers(foe.position()), 7);
        if (timer == 14) playSound(SoundEvents.RAVAGER_ROAR, 2, 0.5F);
        if (timer == ONDE) {
            choc(server, devant(3), 1.6F);
            for (LivingEntity e : ennemis(devant(3), 3)) if (touches.add(e.getId())) touche(e, force() * 1.3F, e.position().subtract(position()).multiply(1, 0, 1).normalize(), 0.9, 0.6);
        }
        if (timer > ONDE && timer <= ONDE + 23) onde(server, devant(3), 1.5 + (timer - ONDE) * V_ONDE);
        if (timer < T_SEISME) return;
        onde = colere() ? 170 : 230;
        lance(LASSE);
    }

    private void onde(ServerLevel server, Vec3 o, double r) {
        for (int i = 0, n = (int) (6 + r * 3); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            poussiere(server, sol(new Vec3(o.x + Math.cos(a) * r, o.y, o.z + Math.sin(a) * r)), 2, 0.25);
        }
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(o, o).inflate(r + 1, 4, r + 1), this::ennemi)) {
            Vec3 to = e.position().subtract(o).multiply(1, 0, 1);
            if (to.length() > r + 0.7 || to.length() < r - 1.5 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.1, 0)) || !touches.add(e.getId())) continue;
            touche(e, force() * 0.8F, to.normalize(), 0.6, 0.75);
        }
    }

    /** Il arrache un quartier de roc, le leve, le jette la ou l'on sera. */
    private void rocher(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 49) face(vers(foe.position()), 7);
        if (timer == SAISIT) {
            poussiere(server, sol(devant(2.7)), 60, 1.2);
            playSound(SoundEvents.DEEPSLATE_BREAK, 2.6F, 0.4F);
            playSound(SoundEvents.GENERIC_EXPLODE.value(), 1, 0.8F);
        }
        if (timer == LANCE) {
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2.6F, 0.4F);
            playSound(SoundEvents.RAVAGER_ATTACK, 2, 0.5F);
            roc = devant(3).add(0, 6.6, 0);
            Vec3 but = foe == null ? devant(14) : foe.position().add(0, 0.6, 0);
            double t = Mth.clamp(but.subtract(roc).horizontalDistance() / 1.15, 8, 30);
            if (foe != null) but = but.add(foe.getKnownMovement().multiply(t * 0.7, 0, t * 0.7));
            vitesse = new Vec3((but.x - roc.x) / t, (but.y - roc.y) / t + 0.03 * t, (but.z - roc.z) / t);
            entityData.set(ROC, roc.toVector3f());
            entityData.set(VOLE, true);
        }
        if (timer >= T_ROCHER) {
            rocher = colere() ? 110 : 170;
            souffle(colere() ? 6 : 14);
        }
    }

    /** Le rocher en vol ; ou il tombe, il eclate. */
    private void roule(ServerLevel server) {
        if (roc == null) return;
        Vec3 suite = roc.add(vitesse);
        HitResult mur = level().clip(new ClipContext(roc, suite, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        boolean corps = !ennemis(suite, 1.4).isEmpty();
        if (mur.getType() == HitResult.Type.MISS && !corps && suite.y > level().getMinBuildHeight()) {
            roc = suite;
            vitesse = vitesse.add(0, -0.06, 0);
            entityData.set(ROC, roc.toVector3f());
            return;
        }
        Vec3 p = mur.getType() == HitResult.Type.MISS ? suite : mur.getLocation();
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), p.x, p.y + 0.5, p.z, 120, 1, 0.8, 1, 0.3);
        server.sendParticles(ParticleTypes.EXPLOSION, p.x, p.y + 0.5, p.z, 3, 0.8, 0.4, 0.8, 0);
        level().playSound(null, p.x, p.y, p.z, SoundEvents.GENERIC_EXPLODE.value(), getSoundSource(), 2, 0.7F);
        level().playSound(null, p.x, p.y, p.z, SoundEvents.DEEPSLATE_BREAK, getSoundSource(), 2, 0.5F);
        for (LivingEntity e : ennemis(p, 3.4)) {
            double loin = e.position().distanceTo(p);
            touche(e, force() * (float) Mth.clampedLerp(1.3, 0.6, loin / 3.4), e.position().subtract(p).multiply(1, 0, 1).normalize(), 0.8, 0.45);
        }
        roc = null;
        entityData.set(VOLE, false);
    }

    /** L'epaule au blason en avant, tout droit ; un mur l'arrete net. */
    private void charge(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 16) ligne = Mth.approachDegrees(ligne, vers(foe.position()), 8);
        face(ligne, 12);
        if (timer < 14) return;
        Vec3 way = Vec3.directionFromRotation(0, ligne);
        if (timer <= 58) {
            double vite = (colere() ? 0.72 : 0.6) * (1 - 0.75 * doux((timer - 46) / 12.0));
            setDeltaMovement(way.x * vite, getDeltaMovement().y, way.z * vite);
            for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.5, 0, 0.5).expandTowards(way.scale(1.8)), this::ennemi)) if (touches.add(e.getId())) touche(e, force() * 1.25F, way, 1.9, 0.6);
            if (timer % 5 == 0) pas(server);
        }
        boolean manque = foe != null && timer > 24 && foe.position().subtract(position()).multiply(1, 0, 1).dot(way) < -7;
        if (horizontalCollision && timer > 18) {
            playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.8F, 0.6F);
            gravats(60);
            elan = 220;
            lance(LASSE);
        } else if (manque || timer >= T_CHARGE) {
            elan = 180;
            if (manque) lance(LASSE);
            else souffle(12);
        }
    }

    /** En colere : il se tasse, s'envole, et retombe des deux poings la ou l'on etait. */
    private void bond(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < ENVOL) face(vers(foe.position()), 12);
        if (timer == ENVOL) {
            depart = position();
            Vec3 but = foe == null ? devant(8) : foe.position().add(foe.getKnownMovement().multiply(10, 0, 10));
            Vec3 d = but.subtract(depart).multiply(1, 0, 1);
            if (d.length() > 3) d = d.scale((d.length() - 2.6) / d.length());   // les poings tombent devant lui
            if (d.length() > 24) d = d.normalize().scale(24);
            cible = sol(depart.add(d).add(0, 3, 0));
            if (centre != null && cible.distanceToSqr(centre) > rayon * rayon || cible.y < depart.y - 7) cible = depart;
            noPhysics = true;
            setNoGravity(true);
            playSound(SoundEvents.RAVAGER_ROAR, 2.4F, 0.5F);
            choc(server, depart, 0.6F);
        }
        if (timer > ENVOL && timer <= CHUTE && depart != null) {
            double f = (timer - ENVOL) / (double) (CHUTE - ENVOL);
            setDeltaMovement(Vec3.ZERO);
            setPos(Mth.lerp(f, depart.x, cible.x), Mth.lerp(f, depart.y, cible.y) + 4 * 7.5 * f * (1 - f), Mth.lerp(f, depart.z, cible.z));
            if (timer % 2 == 0) for (int i = 0; i < 20; i++) {   // l'ombre de sa chute
                double a = i * Mth.TWO_PI / 20;
                Vec3 p = cible.add(Vec3.directionFromRotation(0, getYRot()).scale(3));
                server.sendParticles(ParticleTypes.CRIT, p.x + Math.cos(a) * 4, cible.y + 0.2, p.z + Math.sin(a) * 4, 1, 0, 0, 0, 0);
            }
        }
        if (timer == CHUTE) {
            retombe();
            choc(server, devant(3), 2);
            for (LivingEntity e : ennemis(devant(2.4), 4.4)) if (touches.add(e.getId())) touche(e, force() * 1.4F, e.position().subtract(position()).multiply(1, 0, 1).normalize(), 1, 0.8);
        }
        if (timer > CHUTE && timer <= CHUTE + 14) onde(server, devant(3), 3 + (timer - CHUTE) * V_ONDE);
        if (timer < T_BOND) return;
        retombe();
        bond = 240;
        lance(LASSE);
    }

    private void retombe() {
        noPhysics = false;
        setNoGravity(false);
        depart = null;
    }

    // ------------------------------------------------------------------ la pierre et la poussiere

    private java.util.List<LivingEntity> ennemis(Vec3 p, double r) {
        return level().getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(r, 3, r), e -> ennemi(e) && e.position().subtract(p).horizontalDistance() < r + e.getBbWidth() / 2);
    }

    /** Le sol a cet endroit, un peu plus haut ou plus bas que le point donne. */
    private Vec3 sol(Vec3 p) {
        BlockPos.MutableBlockPos q = BlockPos.containing(p.x, p.y + 3, p.z).mutable();
        int n = 0;
        while (n++ < 12 && level().getBlockState(q).getCollisionShape(level(), q).isEmpty()) q.move(0, -1, 0);
        return n > 12 ? p : new Vec3(p.x, q.getY() + 1, p.z);
    }

    private void poussiere(ServerLevel server, Vec3 p, int n, double r) {
        BlockState s = server.getBlockState(BlockPos.containing(p.x, p.y - 0.5, p.z));
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s.isAir() ? Blocks.CALCITE.defaultBlockState() : s), p.x, p.y + 0.15, p.z, n, r, 0.1, r, 0.15);
        if (!server.getFluidState(BlockPos.containing(p.x, p.y + 0.1, p.z)).isEmpty()) server.sendParticles(ParticleTypes.SPLASH, p.x, p.y + 1, p.z, n * 2, r, 0.2, r, 0.3);
    }

    /** Un coup au sol. */
    private void choc(ServerLevel server, Vec3 p, float force) {
        Vec3 s = sol(p);
        poussiere(server, s, (int) (60 * force), 1.3 * force);
        server.sendParticles(ParticleTypes.EXPLOSION, s.x, s.y + 0.4, s.z, (int) (3 * force), 1, 0.2, 1, 0);
        playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.4F + force * 0.6F, 0.55F);
        playSound(SoundEvents.ANVIL_LAND, 1.2F, 0.35F);
    }

    private void souleve(ServerLevel server, Vec3 o, double r) {
        for (int i = 0; i < 40; i++) {
            double a = i * Mth.TWO_PI / 40;
            server.sendParticles(ParticleTypes.CLOUD, o.x + Math.cos(a) * r, o.y + 1.2, o.z + Math.sin(a) * r, 1, 0.1, 0.1, 0.1, 0.06);
        }
    }

    private void pas(ServerLevel server) {
        playSound(SoundEvents.RAVAGER_STEP, 2.4F, 0.4F);
        playSound(SoundEvents.IRON_GOLEM_STEP, 1.6F, 0.4F);
        poussiere(server, sol(position()), 24, 1.2);
    }

    private void gravats(int n) {
        if (level() instanceof ServerLevel server) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), getX(), getY() + 4, getZ(), n, 1.4, 1.8, 1.2, 0.08);
    }

    // ------------------------------------------------------------------ les coups recus

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (!ultime && (geste() == EVEIL || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_DROWNING) || source.is(net.minecraft.world.damagesource.DamageTypes.IN_WALL))) return false;
        if (geste() == LASSE) amount *= 1.8F;   // la fente de sa poitrine est a portee
        boolean fait = super.hurt(source, amount);
        if (fait) {
            gravats(geste() == LASSE ? 16 : 5);
            if (geste() == LASSE && level() instanceof ServerLevel server) {
                Vec3 p = devant(1.2);
                server.sendParticles(ParticleTypes.GLOW, p.x, getY() + 3, p.z, 8, 0.3, 0.6, 0.3, 0.2);
            }
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        retombe();
        roc = null;
        entityData.set(VOLE, false);
        playSound(SoundEvents.CONDUIT_DEACTIVATE, 3, 0.5F);
        if (duDieu) Offrande.tombe(server);
    }

    /** Il tombe a genoux, la fente s'eteint, puis ses pierres se separent. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime % 6 == 0) {
            gravats(20);
            playSound(SoundEvents.DEEPSLATE_BREAK, 2, 0.4F + deathTime / 200F);
        }
        if (deathTime == 16 || deathTime == 74) choc(server, position(), 1);
        if (deathTime < T_MORT) return;
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), getX(), getY() + 1, getZ(), 240, 2, 0.8, 2, 0.2);
        server.sendParticles(ParticleTypes.GLOW, getX(), getY() + 1.6, getZ(), 60, 1, 0.8, 1, 0.4);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        double pas = geste == BOND || geste == EVEIL ? 0 : Math.sqrt((getX() - xo) * (getX() - xo) + (getZ() - zo) * (getZ() - zo));
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.clamp(allure + (pas > 0.02 ? 0.12F : -0.12F), 0, 1);
        Vector3f v = entityData.get(ROC);
        Vec3 r = new Vec3(v.x, v.y, v.z);
        pierreO = pierre == Vec3.ZERO || pierre.distanceToSqr(r) > 40 ? r : pierre;
        pierre = r;
        if (isAlive() && random.nextInt(colere() ? 2 : 7) == 0) {   // la fente laisse filer des etincelles
            Vec3 p = position().add(Vec3.directionFromRotation(0, yBodyRot).scale(0.95));
            level().addParticle(ParticleTypes.GLOW, p.x + random.nextGaussian() * 0.12, p.y + 4.7 + random.nextDouble() * 1.4, p.z + random.nextGaussian() * 0.12, 0, 0.02, 0);
        }
    }

    /** Combien la terre tremble (client/QuakeShake) : ses coups au sol, ses pas. */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut, s = 0;
        if (deathTime > 0) return deathTime > 72 ? 0.4F * Math.max(0, 1 - (deathTime - 72) / 22F) : 0;
        int coup = switch (geste) { case FAILLE -> ABAT; case SEISME -> ONDE; case BOND -> CHUTE; default -> -1; };
        if (coup > 0 && t > coup) s = (geste == BOND ? 1 : geste == SEISME ? 0.8F : 0.5F) * Math.max(0, 1 - (t - coup) / 16);
        if (geste == EVEIL && t < 66) s = 0.22F;
        if (geste == CHARGE && t > 14 && t < 58) s = 0.16F;
        return s;
    }

    @Override public int getMaxHeadYRot() { return 50; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    /** Celui du bassin n'est pas dans la sauvegarde : il faut une nouvelle offrande. */
    @Override public boolean shouldBeSaved() { return !duDieu && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** Les bras, les pierres qui sautent et le rocher sortent de la boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(vole ? 40 : geste == DEBOUT ? 4 : 18); }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.DEEPSLATE_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }

    @Override public float getVoicePitch() { return 0.4F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 2; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) {
        if (level() instanceof ServerLevel server && geste() == DEBOUT) pas(server);
    }

    /** Un pas tous les deux blocs et demi. */
    @Override protected float nextStep() { return (int) moveDist + 2; }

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
