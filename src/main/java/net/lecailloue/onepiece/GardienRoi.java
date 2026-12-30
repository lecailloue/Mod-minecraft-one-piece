package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.FeuxSacres;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.HashSet;
import java.util.Set;

/**
 * Le gardien du dernier roi : un crane de marbre sous des lauriers d'or, une armure de laque rouge, une cape en lambeaux, un genou a terre devant le tombeau. Qui touche au coffre du roi le reveille (world/FeuxSacres).
 * Trois attaques : deux coups de sabre puis un grand fauchage ; le fracas, dont l'onde court au sol ; la charge, lame en avant, qui le laisse sonne s'il finit dans un mur.
 * A moitie de sa vie, le fil de son sabre s'emballe : le fracas fait jaillir des pointes. Le modele et les gestes : tools/vege/gardien.py, client/GardienRenderer.
 */
public class GardienRoi extends PathfinderMob implements Enemy {
    public static final int GARDE = 0, DORT = 1, REVEIL = 2, ESTOC = 3, FRACAS = 4, CHARGE = 5, SONNE = 6;
    /** La duree des gestes, en ticks (ceux de gardien.py). */
    public static final int T_REVEIL = 90, T_ESTOC = 60, T_FRACAS = 48, T_CHARGE = 46, T_SONNE = 50, T_MORT = 46;

    /** Numero d'ordre * 8 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(GardienRoi.class, EntityDataSerializers.INT);
    /** Le fil du sabre s'emballe. */
    private static final EntityDataAccessor<Boolean> COLERE = SynchedEntityData.defineId(GardienRoi.class, EntityDataSerializers.BOOLEAN);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.BLUE, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Set<Integer> touches = new HashSet<>();
    /** Celui du tombeau (et non un gardien sorti d'un oeuf) : il a un poste, et sa chute libere le coffre. */
    public boolean duRoi;
    private Vec3 poste = Vec3.ZERO;
    private float cap;
    private int timer, repos = 20, elan = 60, onde = 100, seul, ordre;
    private float ligne;

    /** Cote client : le geste en cours, son debut, le chemin marche. */
    public int geste = GARDE, debut = -999, avant = GARDE;
    public float marche, marcheO, allure, allureO;

    public GardienRoi(EntityType<? extends GardienRoi> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        xpReward = 300;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 360).add(Attributes.ARMOR, 10).add(Attributes.ATTACK_DAMAGE, 9).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.25).add(Attributes.STEP_HEIGHT, 1.5).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(COLERE, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!GESTE.equals(key) || !level().isClientSide) return;
        avant = geste;
        geste = entityData.get(GESTE) & 7;
        debut = tickCount;
    }

    public int geste() { return entityData.get(GESTE) & 7; }

    public boolean dort() { return geste() == DORT; }

    public boolean colere() { return entityData.get(COLERE); }

    /** Un genou a terre a cet endroit, jusqu'a ce qu'on le reveille. */
    public void poste(Vec3 ici, float cap) {
        duRoi = true;
        poste = ici;
        this.cap = cap;
        moveTo(ici.x, ici.y, ici.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        rendort();
    }

    private void rendort() {
        lance(DORT);
        setTarget(null);
        setHealth(getMaxHealth());
        entityData.set(COLERE, false);
        bar.setVisible(false);
        setDeltaMovement(Vec3.ZERO);
    }

    /** On a touche au tresor : la pierre craque, il se releve. */
    public void eveille(LivingEntity intrus) {
        if (!dort()) return;
        lance(REVEIL);
        setTarget(intrus);
        bar.setVisible(true);
        playSound(SoundEvents.DEEPSLATE_BREAK, 3, 0.5F);
        playSound(SoundEvents.CONDUIT_ACTIVATE, 3, 0.6F);
        if (level() instanceof ServerLevel server) for (ServerPlayer p : server.players()) if (p.distanceToSqr(this) < 60 * 60) p.displayClientMessage(Component.translatable("onepiecemod.gardien.eveil"), true);
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        entityData.set(GESTE, ++ordre * 8 + g);
        timer = 0;
        touches.clear();
        getNavigation().stop();
        if (g == CHARGE) {
            ligne = getTarget() == null ? yBodyRot : vers(getTarget().position());
            playSound(SoundEvents.SHIELD_BLOCK, 2, 0.5F);
        }
    }

    private void souffle(int ticks) {
        lance(GARDE);
        repos = ticks;
    }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(this) < 48 * 48 && !(e instanceof GardienRoi) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    /** Il frappe les intrus et ceux qui le combattent, pas les betes qui passent. */
    private boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        if (dort()) {
            setDeltaMovement(0, Math.min(0, getDeltaMovement().y), 0);
            face(cap, 180);
            return;
        }
        if (duRoi) garde();
        if (dort()) return;
        if (repos > 0) repos--;
        if (elan > 0) elan--;
        if (onde > 0) onde--;
        if (tickCount % 10 == 0) choisit();
        LivingEntity foe = getTarget();
        switch (geste()) {
            case REVEIL -> reveil(foe);
            case ESTOC -> estoc(foe);
            case FRACAS -> fracas(foe);
            case CHARGE -> charge(foe);
            case SONNE -> {
                if (timer >= T_SONNE) souffle(6);
            }
            default -> chasse(foe);
        }
        if (!colere() && getHealth() < getMaxHealth() / 2) {
            entityData.set(COLERE, true);
            playSound(SoundEvents.CONDUIT_ATTACK_TARGET, 3, 0.5F);
            playSound(SoundEvents.RAVAGER_ROAR, 2.5F, 0.5F);
            eclats(getX(), getY() + 4.4, getZ(), 80, 0.8);
        }
    }

    /** Il ne quitte pas le tombeau ; quand il n'y a plus personne, il reprend sa place et sa pose. */
    private void garde() {
        boolean loin = position().distanceToSqr(poste) > 44 * 44;
        seul = level().getEntitiesOfClass(Player.class, new AABB(poste, poste).inflate(48), this::proie).isEmpty() ? seul + 1 : 0;
        if (!loin && seul < 200) return;
        seul = 0;
        moveTo(poste.x, poste.y, poste.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        if (!loin || !proie(getTarget())) rendort();
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        if (getTarget() instanceof Player) return;
        level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(36, 16, 36), this::proie).stream().min(Comparator.comparingDouble(this::distanceToSqr)).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    private void reveil(LivingEntity foe) {
        if (timer < 40 && timer % 4 == 0) {
            gravats(16);
            playSound(SoundEvents.DEEPSLATE_BREAK, 1.6F, 0.5F + timer / 100F);
        }
        if (foe != null && timer > 24) face(vers(foe.position()), 4);
        if (timer == 54) {
            playSound(SoundEvents.ANVIL_LAND, 1.6F, 0.5F);
            onde(0.5, 0, 0);
        }
        if (timer == 62) playSound(SoundEvents.RAVAGER_ROAR, 3, 0.55F);
        if (timer >= T_REVEIL) souffle(4);
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 20, 30);
        double loin = foe.position().subtract(position()).horizontalDistance() - foe.getBbWidth() / 2, haut = Math.abs(foe.getY() - getY());
        if (loin < 7 && onde == 0 && repos == 0 && onGround()) lance(FRACAS);
        else if (loin < 5.2 && repos == 0 && haut < 5) lance(ESTOC);
        else if (loin > 8 && loin < 26 && elan == 0 && repos == 0 && onGround() && haut < 4 && hasLineOfSight(foe)) lance(CHARGE);
        else if (loin < 3) {
            getNavigation().stop();
            face(vers(foe.position()), 8);
        } else if (tickCount % 5 == 0) getNavigation().moveTo(foe, colere() ? 1.25 : 1);
    }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE); }

    /** Un coup de haut en bas, un revers, puis il fauche tout devant lui (ticks 11, 25 et 43). */
    private void estoc(LivingEntity foe) {
        if (foe != null && (timer < 9 || timer > 14 && timer < 23 || timer > 29 && timer < 38)) face(vers(foe.position()), 11);
        Vec3 way = Vec3.directionFromRotation(0, getYRot());
        if (timer == 9 || timer == 23) {
            setDeltaMovement(getDeltaMovement().add(way.scale(0.42)));
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2, 0.6F);
        }
        if (timer == 11 || timer == 25) frappe(6.6, 32, force(), way, 0.7, 0.15);
        if (timer == 40) playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2, 0.5F);
        if (timer == 41 || timer == 43) frappe(6.2, 100, force() * 1.2F, null, 0.9, 0.3);
        if (timer >= T_ESTOC) souffle(colere() ? 10 : 18);
    }

    /** Tout ce qui est devant lui, jusqu'a reach blocs et a half degres de chaque cote ; une seule fois par coup. */
    private void frappe(double reach, float half, float mal, Vec3 way, double push, double up) {
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(reach, 1, reach), this::ennemi)) {
            Vec3 to = e.position().subtract(position()).multiply(1, 0, 1);
            double loin = to.length() - e.getBbWidth() / 2;
            if (loin > reach || loin > 1.4 && Math.abs(Mth.wrapDegrees(vers(e.position()) - yBodyRot)) > half) continue;
            if (half > 90 && !touches.add(e.getId())) continue;
            touche(e, mal, way != null ? way : to.normalize(), push, up);
        }
    }

    private void touche(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().mobAttack(this), mal)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    /** Il leve le sabre a deux mains et l'abat : l'onde court au sol, on y echappe en sautant. */
    private void fracas(LivingEntity foe) {
        if (foe != null && timer < 18) face(vers(foe.position()), 9);
        if (timer == 14) playSound(SoundEvents.RAVAGER_ATTACK, 2, 0.5F);
        if (timer == 22) {
            playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.8F, 0.6F);
            playSound(SoundEvents.ANVIL_LAND, 1.4F, 0.4F);
            touches.clear();
        }
        if (timer >= 22 && timer <= 34) onde(1.5 + (timer - 22) * 0.8, force() * 0.9F, 0.75);
        if (colere() && timer >= 24 && timer <= 36 && timer % 2 == 0) pointes(2.5 + (timer - 24) * 0.85);
        if (timer >= T_FRACAS) {
            onde = 150;
            souffle(colere() ? 8 : 16);
        }
    }

    /** Un cercle de poussiere qui s'elargit ; il soulage du sol ceux qui y ont les pieds. */
    private void onde(double r, float mal, double up) {
        if (!(level() instanceof ServerLevel server)) return;
        Vec3 o = position().add(Vec3.directionFromRotation(0, getYRot()).scale(mal > 0 ? 3 : 0));
        int n = (int) (8 + r * 5);
        for (int i = 0; i < n; i++) {
            double a = i * Mth.TWO_PI / n, x = o.x + Math.cos(a) * r, z = o.z + Math.sin(a) * r;
            BlockState sol = server.getBlockState(BlockPos.containing(x, getY() - 0.3, z));
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sol.isAir() ? Blocks.CALCITE.defaultBlockState() : sol), x, getY() + 0.15, z, 3, 0.2, 0.05, 0.2, 0.12);
        }
        if (mal <= 0) return;
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(o, o).inflate(r + 1, 2.5, r + 1), this::ennemi)) {
            Vec3 to = e.position().subtract(o).multiply(1, 0, 1);
            if (to.length() > r + 0.6 || to.length() < r - 1.6 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.1, 0)) || !touches.add(e.getId())) continue;
            touche(e, mal, to.normalize(), 0.5, up);
        }
    }

    /** En colere : cinq rangees de pointes de cristal jaillissent du sol et filent vers dehors. */
    private void pointes(double r) {
        if (!(level() instanceof ServerLevel server)) return;
        for (int i = 0; i < 5; i++) {
            Vec3 p = position().add(Vec3.directionFromRotation(0, getYRot() + (i - 2) * 26).scale(r + 2));
            eclats(p.x, getY() + 0.4, p.z, 14, 0.25);
            server.sendParticles(ParticleTypes.END_ROD, p.x, getY() + 0.9, p.z, 3, 0.15, 0.6, 0.15, 0.02);
            for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(0.9, 2, 0.9), this::ennemi)) if (touches.add(-e.getId() - 1)) touche(e, force() * 0.8F, Vec3.directionFromRotation(0, getYRot()), 0.2, 0.6);
        }
        playSound(SoundEvents.AMETHYST_CLUSTER_BREAK, 2, 0.6F);
    }

    /** Lame en avant, tout droit ; un mur l'arrete net et il reste sonne : c'est le moment de frapper. */
    private void charge(LivingEntity foe) {
        if (foe != null && timer < 13) ligne = Mth.approachDegrees(ligne, vers(foe.position()), 7);
        face(ligne, 14);
        if (timer < 10) return;
        Vec3 way = Vec3.directionFromRotation(0, ligne);
        double vite = colere() ? 0.62 : 0.52;
        setDeltaMovement(way.x * vite, getDeltaMovement().y, way.z * vite);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.4, 0, 0.4).expandTowards(way.scale(1.6)), this::ennemi)) if (touches.add(e.getId())) touche(e, force() * 1.4F, way, 1.5, 0.5);
        if (timer % 4 == 0 && level() instanceof ServerLevel server) {
            playSound(SoundEvents.IRON_GOLEM_STEP, 2, 0.6F);
            BlockState sol = getBlockStateOn();
            if (!sol.isAir()) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sol), getX(), getY() + 0.2, getZ(), 18, 1, 0.1, 1, 0.1);
        }
        boolean manque = foe != null && timer > 18 && foe.position().subtract(position()).multiply(1, 0, 1).dot(way) < -4;
        if (horizontalCollision && timer > 14) {
            elan = 160;
            playSound(SoundEvents.ANVIL_LAND, 1.6F, 0.6F);
            gravats(40);
            lance(SONNE);
        } else if (timer > T_CHARGE || manque) {
            elan = 130;
            souffle(12);
        }
    }

    // ------------------------------------------------------------------ les coups recus

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (dort() && !ultime) {   // on frappe la statue : elle se reveille, sans une egratignure
            if (from instanceof Player p && proie(p)) eveille(p);
            return false;
        }
        if (geste() == REVEIL && !ultime || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_DROWNING)) return false;
        if (geste() == SONNE) amount *= 1.5F;
        else if (geste() == GARDE && from != null && !source.is(DamageTypeTags.BYPASSES_ARMOR) && Math.abs(Mth.wrapDegrees(vers(from.position()) - yBodyRot)) < 60) {   // de face, il pare du plat de la lame
            amount *= 0.6F;
            playSound(SoundEvents.ANVIL_PLACE, 0.5F, 1.5F);
        }
        boolean fait = super.hurt(source, amount);
        if (fait) {
            gravats(5);
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        playSound(SoundEvents.CONDUIT_DEACTIVATE, 3, 0.5F);
        if (duRoi) FeuxSacres.tombe(server);
    }

    /** Il ploie, ses yeux s'eteignent, puis il tombe en morceaux. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime % 5 == 0) {
            gravats(20);
            playSound(SoundEvents.DEEPSLATE_BREAK, 2, 0.5F + deathTime / 80F);
        }
        if (deathTime < T_MORT) return;
        for (int i = 0; i < 4; i++) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, (i < 2 ? Blocks.CALCITE : Blocks.POLISHED_BLACKSTONE).defaultBlockState()), getX(), getY() + 1.6, getZ(), 60, 0.8, 1, 0.8, 0.15);
        eclats(getX(), getY() + 2.4, getZ(), 60, 0.5);
        playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.6F, 0.6F);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    private void gravats(int n) {
        if (level() instanceof ServerLevel server) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), getX(), getY() + 2.6, getZ(), n, 0.8, 1.4, 0.8, 0.08);
    }

    private void eclats(double x, double y, double z, int n, double r) {
        if (level() instanceof ServerLevel server) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.LIGHT_BLUE_STAINED_GLASS.defaultBlockState()), x, y, z, n, r, r, r, 0.15);
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        double pas = Math.sqrt((getX() - xo) * (getX() - xo) + (getZ() - zo) * (getZ() - zo));
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.clamp(allure + (pas > 0.015 ? 0.16F : -0.16F), 0, 1);
        if (geste == DORT || !isAlive()) return;
        // le regard laisse filer des etincelles
        if (random.nextInt(colere() ? 1 : 4) == 0) {
            Vec3 c = position().add(Vec3.directionFromRotation(0, yBodyRot).scale(0.7));
            level().addParticle(ParticleTypes.GLOW, c.x + random.nextGaussian() * 0.35, c.y + 5.5 + random.nextGaussian() * 0.25, c.z + random.nextGaussian() * 0.35, 0, 0.03, 0);
        }
    }

    @Override public int getMaxHeadYRot() { return 45; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean canBeCollidedWith() { return isAlive() && dort(); }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    /** Celui du tombeau n'est pas dans la sauvegarde : FeuxSacres le redresse quand on approche. */
    @Override public boolean shouldBeSaved() { return !duRoi && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL || duRoi && tickCount % 40 == 0 && level().players().stream().noneMatch(p -> p.distanceToSqr(this) < 130 * 130)) discard();
        else noActionTime = 0;
    }

    /** Le sabre et la cape depassent de la boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(5); }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.DEEPSLATE_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }

    @Override public float getVoicePitch() { return 0.5F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 1.6F; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) { playSound(SoundEvents.IRON_GOLEM_STEP, 1.2F, 0.55F); }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        bar.addPlayer(player);
        bar.setVisible(!dort());
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bar.removePlayer(player);
    }
}
