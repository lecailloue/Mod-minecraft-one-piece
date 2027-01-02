package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.CoeurArbre;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Le vieil arbre, au coeur de l'arbre colossal : un gardien de bois sous un manteau de feuilles, qui pousse d'un gland d'or (world/CoeurArbre). De son baton il balaie, il fait courir des racines, il appelle ses enfants (Sylvestre) ;
 * il souleve une tempete de feuilles, il ecrase, et quand sa rune s'allume il se soigne : il faut alors la frapper fort. Une hache l'entame mieux, et le feu le mord. Le modele, les gestes, le chemin du baton :
 * tools/vege/ancetre.py, ancetre_gestes.py ; le dessin : client/VieilArbreRenderer.
 */
public class VieilArbre extends PathfinderMob implements Enemy {
    public static final int DEBOUT = 0, ARRIVE = 1, BALAI = 2, RACINES = 3, TEMPETE = 4, APPEL = 5, RONCE = 6, ECRASE = 7, COLERE = 8, SONNE = 9;
    private static final String[] NOMS = {"garde", "arrive", "balai", "racines", "tempete", "appel", "ronce", "ecrase", "colere", "sonne"};
    /** Une unite de l'atelier, en blocs. */
    public static final float ECHELLE = 0.078F;
    /** Les instants ou ses gestes portent (ceux de ancetre_gestes.py). */
    public static final int POUSSE = 46, ARRIVE_SOL = 77, T_ARRIVE = 110, BALAI_A = 24, BALAI_B = 33, PLANTE = 26, VENT_A = 18, VENT_B = 100, APPELLE = 34, OUVRE = 30, SOIN_FIN = 84, PIED = 22, EMBRASE = 56, T_MORT = 118, EFFEUILLE = 92;
    public static final float HACHE_BONUS = 1.25F;
    private static final double PORTEE = 24;
    private static final DustParticleOptions SEVE = new DustParticleOptions(new Vector3f(1F, 0.74F, 0.16F), 1.6F), FEUILLES = new DustParticleOptions(new Vector3f(0.86F, 0.13F, 0.20F), 1.7F);

    /** Numero d'ordre * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(VieilArbre.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> FURIE = SynchedEntityData.defineId(VieilArbre.class, EntityDataSerializers.BOOLEAN);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Map<Integer, Integer> touches = new HashMap<>();
    private Vec3 centre, cible;
    private double rayon = 20;
    private int timer, repos = 20, racines = 50, tempete = 160, appel = 70, ronce = 300, ordre, bloque, seul, appels;
    private float blessure;
    /** C'est celui de l'arbre colossal : il n'est pas enregistre avec le monde, CoeurArbre le fait pousser. */
    public boolean duCoeur;

    /** Cote client : le geste en cours et son debut, le chemin parcouru, l'ardeur de sa rune, et la pose qu'il quitte. */
    public int geste = DEBOUT, debut = -999;
    public boolean furie;
    public float marche, marcheO, allure, allureO, ardeur, ardeurO;
    public float[] affichee, quittee;

    public VieilArbre(EntityType<? extends VieilArbre> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 900;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 800).add(Attributes.ARMOR, 12).add(Attributes.ARMOR_TOUGHNESS, 6).add(Attributes.ATTACK_DAMAGE, 12).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.23).add(Attributes.STEP_HEIGHT, 1.6).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(FURIE, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!level().isClientSide) return;
        if (GESTE.equals(key)) {
            geste = geste();
            debut = tickCount;
            quittee = affichee;
        }
        if (FURIE.equals(key)) furie = entityData.get(FURIE);
    }

    public int geste() { return entityData.get(GESTE) & 15; }

    public boolean enColere() { return entityData.get(FURIE); }

    public static String nom(int geste) { return NOMS[geste]; }

    // ------------------------------------------------------------------ le chemin du baton, lu avec le modele

    private static Map<String, Map<String, float[][]>> chemins;

    private static synchronized Map<String, Map<String, float[][]>> chemins() {
        if (chemins != null) return chemins;
        Map<String, Map<String, float[][]>> tout = new HashMap<>();
        try (var in = VieilArbre.class.getResourceAsStream("/assets/onepiecemod/maillages/ancetre_chemins.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (var g : o.entrySet()) for (var p : g.getValue().getAsJsonObject().entrySet()) {
                JsonArray a = p.getValue().getAsJsonArray();
                float[][] t = new float[a.size()][3];
                for (int i = 0; i < t.length; i++) for (int k = 0; k < 3; k++) t[i][k] = a.get(i).getAsJsonArray().get(k).getAsFloat();
                tout.computeIfAbsent(g.getKey(), c -> new HashMap<>()).put(p.getKey(), t);
            }
        } catch (IOException e) {
            throw new IllegalStateException("maillages/ancetre_chemins.json illisible", e);
        }
        return chemins = tout;
    }

    /** Ou est ce point (sa lanterne, le talon de son baton, sa main...) a cet instant de ce geste, dans son repere : x a sa gauche, z devant lui. */
    public static Vec3 repere(int g, String quoi, float t) {
        Map<String, float[][]> m = chemins().get(NOMS[g]);
        float[][] l = m == null ? null : m.get(quoi);
        if (l == null) return null;
        int i = Mth.clamp((int) t, 0, l.length - 1), j = Math.min(i + 1, l.length - 1);
        float f = Mth.clamp(t - i, 0, 1);
        return new Vec3(Mth.lerp(f, l[i][0], l[j][0]), Mth.lerp(f, l[i][1], l[j][1]), Mth.lerp(f, l[i][2], l[j][2]));
    }

    private Vec3 point(int g, String quoi, float t) {
        Vec3 p = repere(g, quoi, t), c = cap();
        return position().add(c.x * p.z + c.z * p.x, p.y, c.z * p.z - c.x * p.x);
    }

    // ------------------------------------------------------------------ sa vie

    /** Il pousse la, d'un gland d'or, tourne de ce cote. */
    public void arrive(Vec3 milieu, double r, float yaw) {
        duCoeur = true;
        centre = milieu;
        rayon = r;
        moveTo(milieu.x, milieu.y, milieu.z, yaw, 0);
        yBodyRot = yBodyRotO = yHeadRot = yHeadRotO = yaw;
        lance(ARRIVE);
    }

    private void pose(int g) {
        entityData.set(GESTE, ++ordre * 16 + g);
        timer = 0;
        blessure = 0;
        touches.clear();
        cible = null;
        getNavigation().stop();
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        pose(g);
        if (g == BALAI || g == ECRASE) son(SoundEvents.WOOD_STEP, 3, 0.4F);
        if (g == TEMPETE) son(SoundEvents.BREEZE_INHALE, 3, 0.5F);
        if (g == SONNE) son(SoundEvents.WARDEN_HURT, 2, 0.5F);
    }

    /** Pour les essais et les photos : deja en colere. */
    public void enrage() { entityData.set(FURIE, true); }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = enColere() ? ticks * 2 / 3 : ticks;
    }

    private void son(SoundEvent s, float volume, float ton) { playSound(s, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private void sonA(Vec3 p, SoundEvent s, float volume, float ton) { level().playSound(null, p.x, p.y, p.z, s, SoundSource.HOSTILE, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 30) * (rayon + 30) && !(e instanceof VieilArbre) && !(e instanceof Sylvestre) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private Vec3 devant(double d) { return position().add(cap().scale(d)); }

    private Vec3 milieu() { return centre == null ? position() : centre; }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * (enColere() ? 1.15F : 1); }

    private static double plat(Vec3 a, Vec3 b) { return a.subtract(b).horizontalDistance(); }

    private void freine() { setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5)); }

    /** Plus personne dans le creux : il redevient graine. */
    private boolean partie(ServerLevel server) {
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 16, 30, rayon + 16), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 240) {
            if (geste() == DEBOUT && (plat(position(), centre) > rayon + 9 || getY() < centre.y - 6)) {
                setTarget(null);
                teleportTo(centre.x, centre.y, centre.z);
                setDeltaMovement(Vec3.ZERO);
            }
            return false;
        }
        server.sendParticles(FEUILLES, getX(), getY() + 4, getZ(), 160, 2, 2.4, 2, 0);
        orphelins(server);
        CoeurArbre.rendort(server);
        discard();
        return true;
    }

    /** Ses enfants retournent a la terre avec lui. */
    private void orphelins(ServerLevel server) { for (Sylvestre s : server.getEntitiesOfClass(Sylvestre.class, getBoundingBox().inflate(50), s -> s.pere() == this)) s.retourne(); }

    private int enfants() { return level().getEntitiesOfClass(Sylvestre.class, getBoundingBox().inflate(40), s -> s.isAlive() && s.pere() == this).size(); }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        if (duCoeur && geste() != ARRIVE && partie(server)) return;
        if (repos > 0) repos--;
        if (racines > 0) racines--;
        if (tempete > 0) tempete--;
        if (appel > 0) appel--;
        if (ronce > 0) ronce--;
        if (tickCount % 10 == 0) choisit();
        LivingEntity foe = getTarget();
        switch (geste()) {
            case ARRIVE -> arrivee(server, foe);
            case BALAI -> balai(server, foe);
            case RACINES -> racines(server, foe);
            case TEMPETE -> tempete(server, foe);
            case APPEL -> appel(server, foe);
            case RONCE -> ronce(server);
            case ECRASE -> ecrase(server, foe);
            case COLERE -> colere(server);
            case SONNE -> {
                freine();
                if (timer % 5 == 0) for (int i = 0; i < 3; i++) {
                    double a = tickCount * 0.3 + i * 2.09;
                    server.sendParticles(ParticleTypes.CRIT, getX() + cap().x * 1.6 + Math.cos(a) * 1.3, getY() + 6.4, getZ() + cap().z * 1.6 + Math.sin(a) * 1.3, 1, 0, 0, 0, 0);
                }
                if (timer >= 84) souffle(10);
            }
            default -> chasse(foe);
        }
        if (tickCount % 6 == 0) server.sendParticles(FEUILLES, getX(), getY() + 6.4, getZ(), 1, 1.9, 1, 1.5, 0);   // il perd ses feuilles
        if (enColere() && tickCount % 4 == 0) server.sendParticles(SEVE, getX(), getY() + 3, getZ(), 1, 1.2, 2, 1.2, 0);
        if (!enColere() && getHealth() < getMaxHealth() / 2 && geste() != ARRIVE && geste() != COLERE) lance(COLERE);
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        setAggressive(getTarget() != null);
        if (getTarget() instanceof Player && random.nextInt(6) != 0) return;
        level().getEntitiesOfClass(Player.class, new AABB(milieu(), milieu()).inflate(34, 24, 34), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this))).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 12, 30);
        double d = plat(foe.position(), position()) - foe.getBbWidth() / 2, haut = foe.getY() - getY();
        if (repos == 0 && onGround()) {
            int des = random.nextInt(10);
            if (appel == 0 && enfants() < 3) lance(APPEL);
            else if (ronce == 0 && getHealth() < getMaxHealth() * 0.85F) lance(RONCE);
            else if (tempete == 0 && d < 12) lance(TEMPETE);
            else if (d < 3.2 && haut < 5) lance(des < 6 ? ECRASE : BALAI);
            else if (d < 7 && haut < 5) lance(des < 7 ? BALAI : RACINES);
            else if (racines == 0 && d < PORTEE) lance(RACINES);
        }
        if (geste() != DEBOUT) return;
        if (d < 3.4) {
            getNavigation().stop();
            face(vers(foe.position()), 5);
        } else avance(foe);
    }

    private void avance(LivingEntity foe) {
        Vec3 but = foe.position();
        if (centre != null && plat(but, centre) > rayon) but = centre.add(but.subtract(centre).multiply(1, 0, 1).normalize().scale(rayon));
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        double vite = enColere() ? 1.3 : 1;
        if (bloque > 16) {
            if (tickCount % 10 == 0) getNavigation().moveTo(but.x, but.y, but.z, vite);
            if (bloque > 60) {
                bloque = 0;
                lance(RACINES);
                return;
            }
            if (getNavigation().isInProgress()) return;
        } else if (getNavigation().isInProgress()) getNavigation().stop();
        getMoveControl().setWantedPosition(but.x, but.y, but.z, vite);
    }

    // ------------------------------------------------------------------ de quoi cogner

    private static boolean vide(Level level, Vec3 p) {
        BlockPos q = BlockPos.containing(p);
        return level.getBlockState(q).getCollisionShape(level, q).isEmpty();
    }

    /** Le sol sous ce point. */
    static Vec3 sol(Level level, Vec3 p, double sinon) {
        BlockPos.MutableBlockPos q = BlockPos.containing(p.x, p.y + 1, p.z).mutable();
        int n = 0;
        while (n++ < 24 && level.getBlockState(q).getCollisionShape(level, q).isEmpty()) q.move(0, -1, 0);
        return n > 24 ? new Vec3(p.x, sinon, p.z) : new Vec3(p.x, q.getY() + level.getBlockState(q).getCollisionShape(level, q).max(Direction.Axis.Y), p.z);
    }

    private Vec3 sol(Vec3 p) { return sol(level(), p, getY()); }

    private void poussiere(ServerLevel server, Vec3 p, int n, double large) {
        BlockState b = server.getBlockState(BlockPos.containing(p.x, p.y - 0.3, p.z));
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b.isAir() ? Blocks.DEEPSLATE.defaultBlockState() : b), p.x, p.y + 0.15, p.z, n, large, 0.05, large, 0.12);
    }

    private void choc(ServerLevel server, Vec3 p, float force) {
        Vec3 s = sol(p.add(0, 0.5, 0));
        poussiere(server, s, (int) (90 * force), 1.4 * force);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ROOTED_DIRT.defaultBlockState()), s.x, s.y + 0.3, s.z, (int) (40 * force), 1.2 * force, 0.2, 1.2 * force, 0.2);
        server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, s.x, s.y + 0.3, s.z, (int) (8 * force), force, 0.1, force, 0.02);
        server.sendParticles(SEVE, s.x, s.y + 0.4, s.z, (int) (16 * force), 1.2 * force, 0.3, 1.2 * force, 0);
        sonA(s, SoundEvents.GENERIC_EXPLODE.value(), 1.2F + force * 0.5F, 0.6F);
        sonA(s, SoundEvents.ROOTED_DIRT_BREAK, 3, 0.5F);
    }

    private List<LivingEntity> ennemis(Vec3 p, double r, double haut) {
        return level().getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(r + 1, haut, r + 1), e -> ennemi(e) && plat(e.position(), p) < r + e.getBbWidth() / 2);
    }

    private Vec3 ecart(LivingEntity e, Vec3 p) {
        Vec3 d = e.position().subtract(p).multiply(1, 0, 1);
        return d.lengthSqr() < 1e-4 ? cap() : d.normalize();
    }

    /** Un meme coup ne touche quelqu'un qu'une fois (ou tous les tant de ticks). */
    private boolean encore(LivingEntity e, int attente) {
        Integer avant = touches.get(e.getId());
        if (avant != null && timer - avant < attente) return false;
        touches.put(e.getId(), timer);
        return true;
    }

    private void touche(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().mobAttack(this), mal)) return;
        level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.HOSTILE, 1.4F, 0.6F);
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().scale(0.3).add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    /** Une racine sortira de ce sol, tournee vers ce cote, apres ce temps. */
    private void racine(ServerLevel server, Vec3 p, float yaw, int delai, float taille) { EclatArbre.racine(server, this, sol(p.add(0, 0.6, 0)), yaw, delai, taille, force() * 0.85F); }

    /** Une file de racines, droit devant ce cap. */
    private void file(ServerLevel server, Vec3 o, float yaw, int n, double pas, int delai) {
        Vec3 c = Vec3.directionFromRotation(0, yaw);
        double y = o.y;
        for (int k = 0; k < n; k++) {
            Vec3 p = sol(o.add(c.scale(1.6 + k * pas)).add(c.z * 0.5 * Math.sin(k * 1.7), y - o.y + 1, -c.x * 0.5 * Math.sin(k * 1.7)));
            if (!vide(level(), new Vec3(p.x, y + 1.2, p.z)) || Math.abs(p.y - y) > 2.6) break;
            y = p.y;
            racine(server, p, yaw + (random.nextFloat() - 0.5F) * 40, delai + k * 3, 0.75F + Math.min(k, 5) * 0.07F);
        }
    }

    // ------------------------------------------------------------------ ses gestes

    /** Il sort d'une pousse, grandit, se deplie, et plante son baton. */
    private void arrivee(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(0, getDeltaMovement().y, 0);
        if (timer < POUSSE + 4) {
            double f = timer / (double) POUSSE, r = 0.6 + 3 * f;
            if (timer % 2 == 0) for (int i = 0; i < 6; i++) {
                double a = i * 1.047 + timer * 0.23;
                server.sendParticles(i % 2 == 0 ? SEVE : FEUILLES, getX() + Math.cos(a) * r, getY() + 0.3 + f * 5 * ((i + timer / 2) % 6) / 6, getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
            }
            poussiere(server, position(), 6, 0.6 + f);
            if (timer % 7 == 0) son(SoundEvents.WOOD_BREAK, 2, 0.5F + random.nextFloat() * 0.3F);
            if (timer % 12 == 0) {
                son(SoundEvents.ROOTED_DIRT_BREAK, 3, 0.5F);
                double a = random.nextDouble() * Mth.TWO_PI;
                racine(server, position().add(Math.cos(a) * 4, 0, Math.sin(a) * 4), random.nextFloat() * 360, 4, 0.7F);
            }
        }
        if (timer == POUSSE + 6) {
            son(SoundEvents.WARDEN_ROAR, 3, 0.55F);
            if (duCoeur) CoeurArbre.nomme(server);
        }
        if (foe != null && timer > POUSSE && timer < ARRIVE_SOL - 6) face(vers(foe.position()), 5);
        if (timer == ARRIVE_SOL) {
            Vec3 p = point(ARRIVE, "talon", ARRIVE_SOL);
            choc(server, p, 1.6F);
            for (LivingEntity e : ennemis(p, 4, 4)) touche(e, force() * 0.5F, ecart(e, position()), 1.4, 0.5);
        }
        if (timer >= T_ARRIVE) souffle(6);
    }

    /** Le baton passe devant lui, au ras du sol, de sa droite a sa gauche. */
    private void balai(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 20) face(vers(foe.position()), 8);
        freine();
        if (timer > 6 && timer < BALAI_A && timer % 2 == 0) for (int i = 0; i <= 18; i++) {
            Vec3 p = position().add(cap().yRot((i - 9) * 0.19F).scale(6));
            server.sendParticles(i % 2 == 0 ? SEVE : FEUILLES, p.x, sol(p.add(0, 1, 0)).y + 0.12, p.z, 1, 0, 0, 0, 0);
        }
        if (timer == BALAI_A) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.35F);
        if (timer >= BALAI_A && timer <= BALAI_B) {
            balaie(BALAI, "hampe", "crosse", force() * 1.2F, cap().yRot(1.2F), 1.7, 0.45);
            Vec3 f = point(BALAI, "crosse", timer);
            server.sendParticles(FEUILLES, f.x, f.y, f.z, 8, 0.6, 0.6, 0.6, 0);
        }
        if (timer == 30 && enColere()) for (int i = -2; i <= 2; i++) EclatArbre.feuille(server, this, position().add(0, 2.2, 0).add(cap().scale(2.5)), cap().yRot(i * 0.28F).scale(0.95), force() * 0.5F);
        if (timer >= 58) souffle(14);
    }

    private void balaie(int g, String a0, String b0, float mal, Vec3 way, double push, double up) {
        List<LivingEntity> la = ennemis(position(), 10, 8);
        for (int s = 0; s < 3; s++) {
            float t = timer - 1 + s / 3F;
            Vec3 a = point(g, a0, t), b = point(g, b0, t);
            for (LivingEntity e : la) {
                AABB q = e.getBoundingBox().inflate(1.15);
                boolean dedans = false;
                for (int i = 0; i <= 8 && !dedans; i++) dedans = q.contains(a.lerp(b, i / 8.0));
                if (dedans && encore(e, 99)) touche(e, mal, way, push, up);
            }
        }
    }

    /** Il plante son baton : des racines courent droit devant (trois files quand il est en colere). */
    private void racines(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 21) face(vers(foe.position()), 8);
        int files = enColere() ? 1 : 0;
        if (timer > 6 && timer < PLANTE && timer % 2 == 0) for (int j = -files; j <= files; j++) for (int i = 2; i < 18; i++) {
            Vec3 p = position().add(cap().yRot(j * 0.42F).scale(2 + i));
            if (!vide(level(), p.add(0, 1.2, 0))) break;
            server.sendParticles(SEVE, p.x, sol(p.add(0, 1, 0)).y + 0.12, p.z, 1, 0.15, 0, 0.15, 0);
        }
        if (timer == PLANTE) {
            Vec3 p = point(RACINES, "talon", PLANTE);
            choc(server, p, 1.2F);
            for (LivingEntity e : ennemis(p, 2.4, 3)) if (encore(e, 99)) touche(e, force() * 1.2F, ecart(e, position()), 1, 0.5);
            for (int j = -files; j <= files; j++) file(server, p, getYRot() - j * 24, 9, 1.9, 1);
        }
        if (timer < 66) return;
        racines = 130;
        souffle(12);
    }

    /** La tempete : ses feuilles tournent autour de lui, de plus en plus large ; elles coupent, et attirent. */
    private void tempete(ServerLevel server, LivingEntity foe) {
        freine();
        if (timer >= VENT_A && timer <= VENT_B) {
            double r = vent(timer);
            if (timer % 9 == 0) son(SoundEvents.BREEZE_WHIRL, 2.4F, 0.6F + random.nextFloat() * 0.2F);
            if (timer % 3 == 0) for (int i = 0; i < 8; i++) {
                double a = i * 0.785 + timer * 0.31;
                server.sendParticles(i % 3 == 0 ? SEVE : FEUILLES, getX() + Math.cos(a) * r, getY() + 0.4 + (i % 4) * 1.2, getZ() + Math.sin(a) * r, 1, 0.2, 0.3, 0.2, 0);
            }
            for (LivingEntity e : ennemis(position(), r + 2.5, 7)) {
                double d = plat(e.position(), position());
                Vec3 v = ecart(e, position());
                if (d > r - 1.6 && d < r + 1.3 && encore(e, 12)) touche(e, force() * 0.45F, new Vec3(-v.z, 0, v.x).add(v.scale(0.5)), 0.7, 0.3);
                else if (d > r && timer % 2 == 0) {   // le vent tire vers lui
                    e.setDeltaMovement(e.getDeltaMovement().add(v.scale(-0.05)));
                    e.hurtMarked = true;
                }
            }
            if (timer % (enColere() ? 7 : 11) == 0) {
                double a = timer * 0.37;
                for (int i = 0; i < 2; i++) EclatArbre.feuille(server, this, position().add(Math.cos(a + i * Math.PI) * 2.2, 1.4, Math.sin(a + i * Math.PI) * 2.2), new Vec3(Math.cos(a + i * Math.PI), 0, Math.sin(a + i * Math.PI)).scale(0.7), force() * 0.5F);
            }
        }
        if (timer < 114) return;
        tempete = 330;
        souffle(14);
    }

    /** Jusqu'ou va le vent, a cet instant de la tempete. */
    public static double vent(float t) { return 2.6 + 5.4 * Mth.clamp((t - VENT_A) / 52, 0, 1) - 3 * Mth.clamp((t - VENT_B + 8) / 12, 0, 1); }

    /** La lanterne de son baton flamboie : ses enfants sortent de terre. */
    private void appel(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 30) face(vers(foe.position()), 5);
        Vec3 l = point(APPEL, "lanterne", timer);
        if (timer > 20 && timer < 74) server.sendParticles(ParticleTypes.END_ROD, l.x, l.y, l.z, 2, 0.3, 0.3, 0.3, 0.08);
        if (timer == APPELLE) {
            son(SoundEvents.BELL_RESONATE, 3, 0.8F);
            son(SoundEvents.BEACON_POWER_SELECT, 3, 0.6F);
            int[] qui = enColere() ? new int[] {Sylvestre.BICHE, Sylvestre.BICHE, Sylvestre.REJETON, Sylvestre.REJETON} : appels % 2 == 0 ? new int[] {Sylvestre.REJETON, Sylvestre.REJETON, Sylvestre.REJETON} : new int[] {Sylvestre.SOUCHE, Sylvestre.REJETON, Sylvestre.REJETON};
            appels++;
            for (int i = 0; i < qui.length; i++) {
                double a = (getYRot() + 90) * Mth.DEG_TO_RAD + (i - (qui.length - 1) / 2.0) * 1.1;
                Vec3 p = position().add(Math.cos(a) * 5.4, 0, Math.sin(a) * 5.4);
                if (!vide(level(), p.add(0, 1, 0))) p = position().add(cap().scale(3));
                Sylvestre.nait(server, sol(p.add(0, 1, 0)), qui[i], this, foe, i * 5);
            }
        }
        if (timer < 86) return;
        appel = enColere() ? 420 : 520;
        souffle(10);
    }

    /** Ses racines sortent tout autour, par couronnes ; sa rune s'allume, la seve remonte en lui. Un grand coup la-dessus, et il s'ecroule. */
    private void ronce(ServerLevel server) {
        freine();
        if (timer == 14) son(SoundEvents.WARDEN_SONIC_CHARGE, 2, 0.6F);
        for (int k = 0; k < 3; k++) {
            int quand = OUVRE + k * 14;
            double r = 3.4 + k * 3;
            if (timer > quand - 14 && timer < quand && timer % 2 == 0) for (int i = 0; i < 24; i++) {
                double a = i * Mth.TWO_PI / 24;
                server.sendParticles(SEVE, getX() + Math.cos(a) * r, sol(position().add(Math.cos(a) * r, 1, Math.sin(a) * r)).y + 0.12, getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
            }
            if (timer == quand) {
                int n = 7 + k * 4;
                for (int i = 0; i < n; i++) {
                    double a = i * Mth.TWO_PI / n + k;
                    Vec3 p = position().add(Math.cos(a) * r, 0, Math.sin(a) * r);
                    if (vide(level(), p.add(0, 1.2, 0))) racine(server, p, (float) Math.toDegrees(a) - 90, random.nextInt(3), 0.85F);
                }
                son(SoundEvents.ROOTED_DIRT_BREAK, 3, 0.4F);
            }
        }
        if (timer > OUVRE && timer < SOIN_FIN) {
            heal(enColere() ? 1.6F : 1.2F);
            if (timer % 2 == 0) {
                double a = random.nextDouble() * Mth.TWO_PI, r = 4;
                server.sendParticles(ParticleTypes.END_ROD, getX() + Math.cos(a) * r, getY() + 0.3, getZ() + Math.sin(a) * r, 0, -Math.cos(a), 1.2, -Math.sin(a), 0.16);
            }
            if (timer % 10 == 0) son(SoundEvents.BEACON_AMBIENT, 2, 1.3F);
        }
        if (timer < 100) return;
        ronce = 420;
        souffle(12);
    }

    /** Un pied, et la terre tremble tout autour. */
    private void ecrase(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 14) face(vers(foe.position()), 6);
        Vec3 o = devant(1.4);
        if (timer > 4 && timer < PIED && timer % 2 == 0) for (int i = 0; i < 26; i++) {
            double a = i * Mth.TWO_PI / 26;
            server.sendParticles(SEVE, o.x + Math.cos(a) * 3.6, getY() + 0.12, o.z + Math.sin(a) * 3.6, 1, 0, 0, 0, 0);
        }
        if (timer == PIED) {
            choc(server, o, 1.5F);
            for (LivingEntity e : ennemis(o, 3.6, 2.6)) if (encore(e, 99)) touche(e, force() * 1.25F, ecart(e, position()), 1.3, 0.7);
        }
        if (timer > PIED && timer <= PIED + 9) onde(server, o, 3.4 + (timer - PIED) * 0.6, force() * 0.6F);
        if (timer >= 48) souffle(12);
    }

    /** L'onde du choc : on saute, ou on la prend dans les jambes. */
    private void onde(ServerLevel server, Vec3 o, double r, float mal) {
        for (int i = 0, n = (int) (8 + r * 5); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * r, o.y + 0.6, o.z + Math.sin(a) * r));
            if (Math.abs(p.y - o.y) > 1.6) continue;
            poussiere(server, p, 2, 0.15);
            server.sendParticles(SEVE, p.x, p.y + 0.25, p.z, 1, 0.1, 0.1, 0.1, 0);
        }
        for (LivingEntity e : ennemis(o, r + 0.6, 2)) {
            if (plat(e.position(), o) < r - 1.2 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.15, 0)) || !encore(e, 99)) continue;
            touche(e, mal, ecart(e, o), 0.6, 0.4);
        }
    }

    /** A la moitie de sa vie : il chancelle, se replie, et sa rune flamboie. */
    private void colere(ServerLevel server) {
        freine();
        if (timer == 2) son(SoundEvents.WARDEN_HURT, 3, 0.5F);
        Vec3 c = position().add(cap().scale(1)).add(0, 4.6, 0);
        if (timer > 24 && timer < EMBRASE) for (int i = 0; i < 4; i++) {
            Vec3 d = new Vec3(random.nextGaussian(), random.nextGaussian() * 0.6, random.nextGaussian()).normalize().scale(4.5);
            server.sendParticles(ParticleTypes.END_ROD, c.x + d.x, c.y + d.y, c.z + d.z, 0, -d.x, -d.y, -d.z, 0.07);
        }
        if (timer == EMBRASE) {
            entityData.set(FURIE, true);
            if (duCoeur) CoeurArbre.enrage(server);
            server.sendParticles(ParticleTypes.FLASH, c.x, c.y, c.z, 1, 0, 0, 0, 0);
            server.sendParticles(SEVE, c.x, c.y, c.z, 140, 2.2, 2, 2.2, 0);
            server.sendParticles(FEUILLES, c.x, c.y, c.z, 160, 3, 2.4, 3, 0);
            son(SoundEvents.WARDEN_ROAR, 4, 0.45F);
            for (LivingEntity e : ennemis(position(), 9, 6)) touche(e, force() * 0.4F, ecart(e, position()), 1.8, 0.5);
            for (int i = 0; i < 12; i++) {
                double a = i * Mth.TWO_PI / 12;
                Vec3 p = position().add(Math.cos(a) * 5, 0, Math.sin(a) * 5);
                if (vide(level(), p.add(0, 1.2, 0))) racine(server, p, (float) Math.toDegrees(a) - 90, 2 + i % 3, 1);
            }
        }
        if (timer < 106) return;
        appel = 20;
        souffle(4);
    }

    // ------------------------------------------------------------------ les coups recus

    /** Il ne peut plus se garder : il voit des chandelles, son baton est dans la terre, ou sa rune est a nu. */
    public boolean ouvert() { return geste() == SONNE || geste() == RACINES && timer > PLANTE && timer < 52 || geste() == RONCE && timer > OUVRE && timer < SOIN_FIN; }

    private static boolean hache(DamageSource source) {
        if (!(source.getDirectEntity() instanceof LivingEntity e)) return false;
        var s = e.getMainHandItem();
        return s.is(net.minecraft.tags.ItemTags.AXES) || s.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.AXE_DIG);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY), bois = hache(source);
        if (!ultime && (geste() == ARRIVE || geste() == COLERE || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypes.IN_WALL))) return false;
        if (bois) amount *= HACHE_BONUS;
        if (source.is(DamageTypeTags.IS_FIRE)) amount *= 1.5F;
        if (!ultime && geste() == TEMPETE && timer > VENT_A && timer < VENT_B && source.is(DamageTypeTags.IS_PROJECTILE)) return false;   // le vent les emporte
        if (ouvert()) amount *= geste() == SONNE ? 1.9F : 1.45F;
        if (!ultime && !enColere()) amount = Math.min(amount, Math.max(1, getHealth() - getMaxHealth() * 0.42F) * 1.6F);   // sa rune flamboie avant qu'il tombe
        float avant = getHealth();
        boolean fait = super.hurt(source, amount);
        if (fait && level() instanceof ServerLevel server) {
            Vec3 p = from == null ? position().add(0, 3.5, 0) : position().add(from.getEyePosition().subtract(position()).multiply(1, 0, 1).normalize().scale(1.5)).add(0, Mth.clamp(from.getEyeY() - getY(), 0.8, 6.5), 0);
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DARK_OAK_LOG.defaultBlockState()), p.x, p.y, p.z, bois ? 26 : 10, 0.3, 0.3, 0.3, 0.1);
            server.sendParticles(FEUILLES, p.x, p.y + 0.5, p.z, 5, 0.5, 0.5, 0.5, 0);
            if (bois) sonA(p, SoundEvents.AXE_STRIP, 1.6F, 0.7F);
            if (ouvert()) server.sendParticles(ParticleTypes.DAMAGE_INDICATOR, p.x, p.y, p.z, 8, 0.4, 0.4, 0.4, 0.2);
            if (geste() == RONCE && timer > OUVRE && timer < SOIN_FIN && (blessure += avant - getHealth()) > 45) {   // sa rune a cede
                server.sendParticles(SEVE, getX(), getY() + 5, getZ(), 80, 1, 1, 1, 0);
                ronce = 420;
                lance(SONNE);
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
        son(SoundEvents.WARDEN_DEATH, 4, 0.5F);
        orphelins(server);
        if (duCoeur) CoeurArbre.tombe(server);
    }

    /** Il chancelle, tombe a genoux, s'appuie sur son baton, et toutes ses feuilles s'envolent. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime == 44) choc(server, position(), 1.2F);
        if (deathTime == 66) entityData.set(FURIE, false);
        if (deathTime >= 60 && deathTime % 2 == 0) {
            server.sendParticles(FEUILLES, getX(), getY() + 4, getZ(), 26, 2, 1.8, 2, 0);
            server.sendParticles(SEVE, getX(), getY() + 3, getZ(), 8, 1.6, 2, 1.6, 0);
        }
        if (deathTime == EFFEUILLE) son(SoundEvents.WOOD_BREAK, 4, 0.4F);
        if (deathTime < T_MORT) return;
        server.sendParticles(ParticleTypes.POOF, getX(), getY() + 1.5, getZ(), 70, 1.6, 1.6, 1.6, 0.03);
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
        allure = Mth.approach(allure, geste == DEBOUT ? (float) Mth.clamp(pas / 0.08, 0, 1) : 0, 0.12F);
        ardeurO = ardeur;
        float rune = furie ? 0.7F : 0.25F;
        int t = tickCount - debut;
        if (geste == RONCE && t > 20 && t < SOIN_FIN || geste == COLERE && t > 30) rune = 1;
        ardeur = Mth.approach(ardeur, deathTime > 60 ? 0 : rune, 0.06F);
    }

    /** Combien la terre tremble (client/QuakeShake). */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut, s = 0;
        int c = switch (geste) { case ARRIVE -> ARRIVE_SOL; case RACINES -> PLANTE; case ECRASE -> PIED; case COLERE -> EMBRASE; default -> 999; };
        if (t > c) s = 0.6F * (1 - (t - c) / 14);
        if (geste == ARRIVE && t < POUSSE) s = 0.14F;
        return Math.max(0, s);
    }

    @Override public boolean fireImmune() { return false; }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (enColere()) tag.putBoolean("Furie", true);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(FURIE, tag.getBoolean("Furie"));
    }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** Ses bois, son baton et sa tempete vont plus loin que sa boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(8); }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.WOOD_STEP; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return ouvert() ? SoundEvents.WARDEN_HURT : SoundEvents.WOOD_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.WARDEN_DEATH; }

    @Override public float getVoicePitch() { return 0.45F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 2; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (!(level() instanceof ServerLevel server) || geste() != DEBOUT) return;
        son(SoundEvents.RAVAGER_STEP, 1.8F, 0.4F);
        son(SoundEvents.WOOD_STEP, 2, 0.4F);
        poussiere(server, position(), 14, 1);
    }

    @Override public int getMaxHeadYRot() { return 50; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean shouldBeSaved() { return !duCoeur && super.shouldBeSaved(); }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override protected float nextStep() { return (int) moveDist + 1.0F; }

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
