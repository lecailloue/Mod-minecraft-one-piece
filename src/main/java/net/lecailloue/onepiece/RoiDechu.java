package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.TroneRoi;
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
import net.minecraft.world.entity.projectile.Projectile;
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
 * Le roi dechu, dans la salle du trone du vieux chateau : une armure vide que sa couronne tient debout. Il fauche, il revient, il fend le sol, il y plante son epee (la pierre s'ouvre en branches de foudre), il fonce, et il pare :
 * qui frappe sa garde recoit la riposte. A la moitie de sa vie, sa couronne s'embrase, et la foudre tombe ou il montre. Ses points faibles : son dos quand il pare, son epee enfoncee, et le mur ou se plante son estoc.
 * Le modele, les gestes et le chemin de la lame : tools/vege/roi.py, roi_gestes.py ; le dessin : client/RoiRenderer ; comment on l'appelle : world/TroneRoi.
 */
public class RoiDechu extends PathfinderMob implements Enemy {
    public static final int DEBOUT = 0, ARRIVE = 1, FAUCHE = 2, REVERS = 3, FEND = 4, FAILLE = 5, PARADE = 6, RIPOSTE = 7, ESTOC = 8, FOUDRE = 9, COLERE = 10, SONNE = 11, DORT = 12;
    private static final String[] NOMS = {"garde", "arrive", "fauche", "revers", "fend", "faille", "parade", "riposte", "estoc", "foudre", "colere", "sonne", "arrive"};
    /** Une unite de l'atelier, en blocs. */
    public static final float ECHELLE = 0.05F;
    /** Les instants ou ses gestes portent (ceux de roi_gestes.py). */
    public static final int LEVE = 66, ARRIVE_SOL = 142, T_ARRIVE = 166, FAUCHE_A = 21, FAUCHE_B = 29, IMPACT = 32, PLANTE = 27, ELAN = 22, ELAN_FIN = 30, JETTE = 47, EMBRASE = 54, T_MORT = 112, ECROULE = 90;
    private static final double PORTEE = 24;
    private static final DustParticleOptions ROUGE = new DustParticleOptions(new Vector3f(0.95F, 0.12F, 0.10F), 1.5F), OR = new DustParticleOptions(new Vector3f(1F, 0.72F, 0.22F), 1.3F);

    /** Numero d'ordre * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(RoiDechu.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> ARDENT = SynchedEntityData.defineId(RoiDechu.class, EntityDataSerializers.BOOLEAN);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Map<Integer, Integer> touches = new HashMap<>();
    private Vec3 centre, cible;
    private double rayon = 18;
    private int timer, repos = 20, faille = 80, foudre = 40, estoc = 60, parade = 50, ordre, bloque, seul, recus;
    /** C'est celui du chateau : il n'est pas enregistre avec le monde, TroneRoi le remet a sa place. */
    public boolean duTrone;

    /** Cote client : le geste en cours et son debut, le chemin parcouru, l'ardeur de sa couronne, et la pose qu'il quitte. */
    public int geste = DEBOUT, debut = -999;
    public boolean ardent;
    public float marche, marcheO, allure, allureO, ardeur, ardeurO;
    public float[] affichee, quittee;

    public RoiDechu(EntityType<? extends RoiDechu> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 800;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 650).add(Attributes.ARMOR, 14).add(Attributes.ARMOR_TOUGHNESS, 8).add(Attributes.ATTACK_DAMAGE, 12).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.29).add(Attributes.STEP_HEIGHT, 1.3).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(ARDENT, false);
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
        if (ARDENT.equals(key)) ardent = entityData.get(ARDENT);
    }

    public int geste() { return entityData.get(GESTE) & 15; }

    public boolean estArdent() { return entityData.get(ARDENT); }

    public static String nom(int geste) { return NOMS[geste]; }

    // ------------------------------------------------------------------ le chemin de la lame, lu avec le modele

    private static Map<String, Map<String, float[][]>> chemins;

    private static synchronized Map<String, Map<String, float[][]>> chemins() {
        if (chemins != null) return chemins;
        Map<String, Map<String, float[][]>> tout = new HashMap<>();
        try (var in = RoiDechu.class.getResourceAsStream("/assets/onepiecemod/maillages/roi_chemins.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (var g : o.entrySet()) for (var p : g.getValue().getAsJsonObject().entrySet()) {
                JsonArray a = p.getValue().getAsJsonArray();
                float[][] t = new float[a.size()][3];
                for (int i = 0; i < t.length; i++) for (int k = 0; k < 3; k++) t[i][k] = a.get(i).getAsJsonArray().get(k).getAsFloat();
                tout.computeIfAbsent(g.getKey(), c -> new HashMap<>()).put(p.getKey(), t);
            }
        } catch (IOException e) {
            throw new IllegalStateException("maillages/roi_chemins.json illisible", e);
        }
        return chemins = tout;
    }

    /** Ou est ce point (la pointe, la garde, sa main...) a cet instant de ce geste, dans son repere : x a sa gauche, z devant lui. */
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

    /** Il n'est pas la : seule son epee est plantee dans le sol, devant le trone. */
    public void endort(Vec3 la, float yaw) {
        duTrone = true;
        centre = la;
        moveTo(la.x, la.y, la.z, yaw, 0);
        yBodyRot = yBodyRotO = yHeadRot = yHeadRotO = yaw;
        pose(DORT);
    }

    /** L'armure se releve autour de l'epee. */
    public void arrive(Vec3 milieu, double r) {
        centre = milieu;
        rayon = r;
        lance(ARRIVE);
    }

    private void pose(int g) {
        entityData.set(GESTE, ++ordre * 16 + g);
        timer = 0;
        touches.clear();
        cible = null;
        getNavigation().stop();
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        pose(g);
        if (g == FAUCHE || g == FEND || g == ESTOC) son(SoundEvents.ARMOR_EQUIP_NETHERITE.value(), 2, 0.6F);
        if (g == PARADE) son(SoundEvents.SHIELD_BLOCK, 1.6F, 0.6F);
        if (g == SONNE) son(SoundEvents.ANVIL_LAND, 1.2F, 0.5F);
    }

    /** Pour les essais et les photos : sa couronne deja en feu. */
    public void embrase() { entityData.set(ARDENT, true); }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = estArdent() ? ticks / 2 : ticks;
    }

    private void son(SoundEvent s, float volume, float ton) { playSound(s, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private void sonA(Vec3 p, SoundEvent s, float volume, float ton) { level().playSound(null, p.x, p.y, p.z, s, SoundSource.HOSTILE, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 30) * (rayon + 30) && !(e instanceof RoiDechu) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private Vec3 devant(double d) { return position().add(cap().scale(d)); }

    private Vec3 milieu() { return centre == null ? position() : centre; }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * (estArdent() ? 1.15F : 1); }

    private static double plat(Vec3 a, Vec3 b) { return a.subtract(b).horizontalDistance(); }

    private void freine() { setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5)); }

    /** Plus personne dans la salle : l'armure retombe, l'epee reste. */
    private boolean partie(ServerLevel server) {
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 16, 18, rayon + 20), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 240) {
            if (geste() == DEBOUT && (plat(position(), centre) > rayon + 14 || getY() < centre.y - 7)) {
                setTarget(null);
                teleportTo(centre.x, centre.y, centre.z);
                setDeltaMovement(Vec3.ZERO);
            }
            return false;
        }
        server.sendParticles(ROUGE, getX(), getY() + 2.4, getZ(), 90, 0.8, 1.4, 0.8, 0);
        server.sendParticles(ParticleTypes.LARGE_SMOKE, getX(), getY() + 2, getZ(), 40, 0.8, 1.2, 0.8, 0.02);
        TroneRoi.rendort(server);
        discard();
        return true;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(getHealth() / getMaxHealth());
        bar.setVisible(geste() != DORT);
        timer++;
        if (geste() == DORT) {
            setDeltaMovement(0, getDeltaMovement().y, 0);
            if (tickCount % 9 == 0) {
                Vec3 l = devant(1.3).add(0, random.nextDouble() * 2.2, 0);
                server.sendParticles(random.nextBoolean() ? ROUGE : OR, l.x, l.y, l.z, 1, 0.3, 0.2, 0.3, 0);
            }
            return;
        }
        if (duTrone && geste() != ARRIVE && partie(server)) return;
        if (repos > 0) repos--;
        if (faille > 0) faille--;
        if (foudre > 0) foudre--;
        if (estoc > 0) estoc--;
        if (parade > 0) parade--;
        if (recus > 0 && tickCount % 24 == 0) recus--;
        if (tickCount % 10 == 0) choisit();
        LivingEntity foe = getTarget();
        switch (geste()) {
            case ARRIVE -> arrivee(server, foe);
            case FAUCHE -> fauche(server, foe);
            case REVERS -> revers(server, foe);
            case FEND -> fend(server, foe);
            case FAILLE -> faille(server, foe);
            case PARADE -> parade(server, foe);
            case RIPOSTE -> riposte(server, foe);
            case ESTOC -> estoc(server, foe);
            case FOUDRE -> foudre(server, foe);
            case COLERE -> colere(server);
            case SONNE -> {
                freine();
                if (timer % 5 == 0) for (int i = 0; i < 3; i++) {
                    double a = tickCount * 0.3 + i * 2.09;
                    server.sendParticles(ParticleTypes.CRIT, getX() + cap().x * 0.8 + Math.cos(a) * 0.8, getY() + 4.6, getZ() + cap().z * 0.8 + Math.sin(a) * 0.8, 1, 0, 0, 0, 0);
                }
                if (timer >= 80) souffle(8);
            }
            default -> chasse(foe);
        }
        if (estArdent() && tickCount % 2 == 0) {
            Vec3 c = position().add(cap().scale(0.2)).add(0, geste() == SONNE ? 3.8 : 5.1, 0);
            server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 1, 0.32, 0.12, 0.32, 0.012);
            if (tickCount % 8 == 0) server.sendParticles(ROUGE, c.x, c.y + 0.2, c.z, 2, 0.5, 0.3, 0.5, 0);
        }
        if (!estArdent() && getHealth() < getMaxHealth() / 2 && geste() != ARRIVE && geste() != COLERE) lance(COLERE);
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        setAggressive(getTarget() != null);
        if (getTarget() instanceof Player && random.nextInt(6) != 0) return;
        level().getEntitiesOfClass(Player.class, new AABB(milieu(), milieu()).inflate(34, 16, 34), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this))).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 14, 30);
        double d = plat(foe.position(), position()) - foe.getBbWidth() / 2, haut = foe.getY() - getY();
        boolean voit = hasLineOfSight(foe);
        if (repos == 0 && onGround()) {
            int des = random.nextInt(10);
            if (parade == 0 && recus >= 3 && d < 7) lance(PARADE);
            else if (estArdent() && foudre == 0 && d < PORTEE) lance(FOUDRE);
            else if (faille == 0 && d < 9) lance(FAILLE);
            else if (d < 4.6 && haut < 4) lance(des < 6 ? FAUCHE : des < 9 ? FEND : parade == 0 ? PARADE : FAUCHE);
            else if (d < 6.4 && haut < 4 && des < 6) lance(FEND);
            else if (estoc == 0 && d > 5 && d < 15 && voit && Math.abs(haut) < 2.5) lance(ESTOC);
            else if (faille == 0 && d < PORTEE) lance(FAILLE);
        }
        if (geste() != DEBOUT) return;
        if (d < 2.6) {
            getNavigation().stop();
            face(vers(foe.position()), 9);
        } else avance(foe);
    }

    private void avance(LivingEntity foe) {
        Vec3 but = foe.position();
        if (centre != null && plat(but, centre) > rayon + 6) but = centre.add(but.subtract(centre).multiply(1, 0, 1).normalize().scale(rayon + 6));
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        double vite = plat(but, position()) > 8 || estArdent() ? 1.35 : 1;
        if (bloque > 16) {
            if (tickCount % 10 == 0) getNavigation().moveTo(but.x, but.y, but.z, vite);
            if (bloque > 60) {
                bloque = 0;
                lance(FAILLE);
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
        poussiere(server, s, (int) (70 * force), 1.1 * force);
        server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, s.x, s.y + 0.3, s.z, (int) (8 * force), force, 0.1, force, 0.02);
        server.sendParticles(ParticleTypes.CRIT, s.x, s.y + 0.5, s.z, (int) (26 * force), 0.5, 0.3, 0.5, 0.7);
        server.sendParticles(ROUGE, s.x, s.y + 0.5, s.z, (int) (16 * force), 0.8 * force, 0.4, 0.8 * force, 0);
        sonA(s, SoundEvents.GENERIC_EXPLODE.value(), 1.2F + force * 0.5F, 0.7F);
        sonA(s, SoundEvents.ANVIL_LAND, 0.9F, 0.55F);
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

    /** Une branche de foudre sortira de ce sol, apres ce temps. */
    private void branche(ServerLevel server, Vec3 p, float yaw, int delai, float taille) { EclatRoi.faille(server, this, sol(p.add(0, 0.6, 0)), yaw, delai, taille, force() * 0.85F); }

    /** Huit chemins (ou six) depuis ce point : les eclairs courent dans la pierre, de plus en plus loin. */
    private void etoile(ServerLevel server, Vec3 o, int n, double tour, int pas, int delai) {
        for (int i = 0; i < n; i++) {
            double a = tour + i * Mth.TWO_PI / n, y = o.y;
            for (int k = 1; k <= pas; k++) {
                Vec3 p = sol(new Vec3(o.x + Math.cos(a) * (k * 2.3 + 0.4), y + 1, o.z + Math.sin(a) * (k * 2.3 + 0.4)));
                if (!vide(level(), new Vec3(p.x, y + 1.2, p.z)) || Math.abs(p.y - y) > 2.5) break;
                y = p.y;
                branche(server, p, (float) Math.toDegrees(a) - 90, delai + k * 3, 0.72F + k * 0.07F);
                a += (random.nextDouble() - 0.5) * 0.22;
            }
        }
    }

    // ------------------------------------------------------------------ ses gestes

    /** L'epee s'eveille, l'armure se recompose autour d'elle, il ouvre les yeux, se leve, et fend le sol. */
    private void arrivee(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(0, getDeltaMovement().y, 0);
        if (timer % 20 == 2 && timer < 60) {
            son(SoundEvents.BELL_BLOCK, 4, 0.5F);
            son(SoundEvents.BELL_RESONATE, 2, 0.5F);
        }
        if (timer < 58) {
            for (int i = 0; i < 5; i++) {   // la poussiere rouge se rassemble
                double a = random.nextDouble() * Mth.TWO_PI, r = 3.5, y = random.nextDouble() * 4;
                server.sendParticles(i < 3 ? ParticleTypes.FLAME : ParticleTypes.CRIMSON_SPORE, getX() + Math.cos(a) * r, getY() + y, getZ() + Math.sin(a) * r, 0, -Math.cos(a), (2 - y) * 0.2, -Math.sin(a), 0.16);
            }
            if (timer % 5 == 0) son(SoundEvents.ARMOR_EQUIP_NETHERITE.value(), 1.6F, 0.5F + timer * 0.008F);
        }
        if (timer == LEVE) {
            son(SoundEvents.BEACON_ACTIVATE, 2, 0.6F);
            if (duTrone) TroneRoi.nomme(server);
        }
        if (timer == 84) son(SoundEvents.ARMOR_EQUIP_NETHERITE.value(), 3, 0.5F);
        if (timer == 136) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.4F);
        if (timer > 150 || timer < ARRIVE_SOL - 8 && timer > 100 && foe != null) { if (foe != null) face(vers(foe.position()), 6); }
        if (timer == ARRIVE_SOL) {
            Vec3 p = point(ARRIVE, "pointe", ARRIVE_SOL);
            choc(server, p, 1.5F);
            for (LivingEntity e : ennemis(p, 3, 4)) touche(e, force() * 0.6F, ecart(e, position()), 1.2, 0.5);
        }
        if (timer >= T_ARRIVE) souffle(2);
    }

    /** La lame passe devant lui, de sa droite a sa gauche ; souvent, elle revient. */
    private void fauche(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 18) face(vers(foe.position()), 11);
        freine();
        if (timer > 6 && timer < 21 && timer % 2 == 0) for (int i = 0; i <= 16; i++) {
            Vec3 p = position().add(cap().yRot((i - 8) * 0.2F).scale(4.9));
            server.sendParticles(ROUGE, p.x, sol(p.add(0, 1, 0)).y + 0.12, p.z, 1, 0, 0, 0, 0);
        }
        if (timer == 20) setDeltaMovement(getDeltaMovement().add(cap().scale(0.7)));
        if (timer == FAUCHE_A) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.45F);
        if (timer >= FAUCHE_A && timer <= FAUCHE_B) {
            balaie(FAUCHE, force() * 1.1F, cap().yRot(1.2F), 1.1, 0.34);
            Vec3 f = point(FAUCHE, "pointe", timer);
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, f.x, f.y, f.z, 1, 0.2, 0.2, 0.2, 0);
        }
        if (timer == 33 && foe != null && plat(foe.position(), position()) < 7 && random.nextInt(10) < (estArdent() ? 9 : 6)) {
            lance(REVERS);
            return;
        }
        if (timer >= 52) souffle(12);
    }

    private void revers(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 7) face(vers(foe.position()), 9);
        freine();
        if (timer == 6) setDeltaMovement(getDeltaMovement().add(cap().scale(0.8)));
        if (timer == 8) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.55F);
        if (timer >= 8 && timer <= 16) balaie(REVERS, force() * 1.25F, cap().yRot(-1.2F), 1.2, 0.5);
        if (timer == 24 && estArdent() && foe != null && plat(foe.position(), position()) < 8 && random.nextBoolean()) {
            lance(FEND);
            timer = 9;
            return;
        }
        if (timer >= 40) souffle(14);
    }

    /** Tout ce que la lame traverse entre l'instant d'avant et celui-ci. */
    private void balaie(int g, float mal, Vec3 way, double push, double up) {
        List<LivingEntity> la = ennemis(position(), 8, 7);
        for (int s = 0; s < 3; s++) {
            float t = timer - 1 + s / 3F;
            Vec3 a = point(g, "garde", t), p = point(g, "pointe", t);
            for (LivingEntity e : la) {
                AABB b = e.getBoundingBox().inflate(0.75);
                boolean dedans = false;
                for (int i = 0; i <= 8 && !dedans; i++) dedans = b.contains(a.lerp(p, i / 8.0));
                if (dedans && encore(e, 99)) touche(e, mal, way, push, up);
            }
        }
    }

    /** De tout la-haut, droit devant ; la fente continue toute seule. */
    private void fend(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 25) face(vers(foe.position()), 10);
        if (timer > 8 && timer < IMPACT && timer % 2 == 0) for (int i = 2; i < (estArdent() ? 26 : 13); i++) for (int s = -1; s <= 1; s += 2) {
            Vec3 p = devant(i * 0.5).add(cap().yRot(1.57F).scale(s * 0.7));
            server.sendParticles(ROUGE, p.x, sol(p.add(0, 1, 0)).y + 0.1, p.z, 1, 0, 0, 0, 0);
        }
        if (timer == 28) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.35F);
        if (timer >= 29 && timer <= IMPACT) balaie(FEND, force() * 1.55F, cap(), 0.9, 0.45);
        if (timer == IMPACT) {
            cible = sol(devant(5).add(0, 1, 0));
            choc(server, cible, 1.5F);
            if (estArdent()) for (int i = 0; i < 5; i++) branche(server, devant(7.2 + i * 2.1), getYRot(), 2 + i * 3, 0.8F + i * 0.06F);
        }
        if (cible != null && timer > IMPACT && timer <= IMPACT + 6) onde(server, cible, 1.4 + (timer - IMPACT) * 0.5, force() * 0.5F);
        if (timer >= 68) souffle(12);
    }

    /** L'onde du choc : on saute, ou on la prend dans les jambes. */
    private void onde(ServerLevel server, Vec3 o, double r, float mal) {
        for (int i = 0, n = (int) (8 + r * 5); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * r, o.y + 0.6, o.z + Math.sin(a) * r));
            if (Math.abs(p.y - o.y) > 1.6) continue;
            poussiere(server, p, 2, 0.15);
            server.sendParticles(OR, p.x, p.y + 0.25, p.z, 1, 0.1, 0.1, 0.1, 0);
        }
        for (LivingEntity e : ennemis(o, r + 0.6, 2)) {
            if (plat(e.position(), o) < r - 1.2 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.15, 0)) || !encore(e, 99)) continue;
            touche(e, mal, ecart(e, o), 0.6, 0.4);
        }
    }

    /** Il enfonce son epee, et la pierre s'ouvre tout autour. Tant qu'elle y est, il ne peut pas se garder. */
    private void faille(ServerLevel server, LivingEntity foe) {
        freine();
        Vec3 o = devant(1.3);
        if (timer > 6 && timer < PLANTE && timer % 2 == 0) for (int i = 0; i < 8; i++) for (int k = 1; k < 12; k++) {   // les chemins rougeoient avant de s'ouvrir
            double a = getYRot() * Mth.DEG_TO_RAD + i * Mth.TWO_PI / 8;
            Vec3 p = o.add(Math.cos(a) * k * 0.9, 0, Math.sin(a) * k * 0.9);
            if ((k + timer / 2) % 2 == 0) server.sendParticles(k % 2 == 0 ? ROUGE : OR, p.x, sol(p.add(0, 1, 0)).y + 0.1, p.z, 1, 0, 0, 0, 0);
        }
        if (timer == 10) son(SoundEvents.WARDEN_SONIC_CHARGE, 1.6F, 0.8F);
        if (timer == PLANTE) {
            choc(server, o, 1.3F);
            son(SoundEvents.LIGHTNING_BOLT_THUNDER, 1.6F, 1.4F);
            for (LivingEntity e : ennemis(o, 2.4, 3)) if (encore(e, 99)) touche(e, force() * 1.2F, ecart(e, position()), 1.2, 0.6);
            etoile(server, o, 8, getYRot() * Mth.DEG_TO_RAD, 5, 0);
        }
        if (timer == PLANTE + 20 && estArdent()) {
            son(SoundEvents.LIGHTNING_BOLT_THUNDER, 1.4F, 1.6F);
            etoile(server, o, 8, getYRot() * Mth.DEG_TO_RAD + Math.PI / 8, 5, 4);
        }
        if (timer < 78) return;
        faille = 240;
        souffle(12);
    }

    /** La lame en travers : devant, rien ne passe. Qui la frappe recoit la riposte ; par derriere, il est nu. */
    private void parade(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null) face(vers(foe.position()), 2.4F);
        if (timer % 6 == 0 && timer < 52) {
            Vec3 m = point(PARADE, "milieu", timer);
            server.sendParticles(OR, m.x, m.y, m.z, 3, 0.4, 0.8, 0.4, 0);
        }
        if (timer < 62) return;
        parade = 160;
        recus = 0;
        souffle(16);
    }

    private boolean garde() { return geste() == PARADE && timer > 4 && timer < 54; }

    private void riposte(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 5) face(vers(foe.position()), 30);
        if (timer == 3) setDeltaMovement(getDeltaMovement().add(cap().scale(0.9)));
        if (timer == 5) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.6F);
        if (timer >= 5 && timer <= 14) balaie(RIPOSTE, force() * 1.35F, cap(), 1, 0.85);
        if (timer < 40) return;
        parade = 140;
        recus = 0;
        souffle(10);
    }

    /** La pointe en avant, il traverse la salle. S'il trouve un mur, son epee y reste un moment. */
    private void estoc(ServerLevel server, LivingEntity foe) {
        if (timer < ELAN) {
            freine();
            if (foe != null && timer < 18) face(vers(foe.position()), 12);
            if (timer > 5 && timer % 2 == 0) for (int i = 3; i < 26; i++) {
                Vec3 p = devant(i * 0.5);
                if (!vide(level(), p.add(0, 1.2, 0))) break;
                server.sendParticles(i % 2 == 0 ? ROUGE : OR, p.x, sol(p.add(0, 1, 0)).y + 0.1, p.z, 1, 0, 0, 0, 0);
            }
            return;
        }
        if (timer == ELAN) {
            son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.7F);
            son(SoundEvents.RAVAGER_ATTACK, 1.4F, 0.6F);
        }
        if (timer < ELAN_FIN) {
            setDeltaMovement(cap().x * 1.25, Math.min(0, getDeltaMovement().y), cap().z * 1.25);
            server.sendParticles(ROUGE, getX(), getY() + 1.5, getZ(), 6, 0.4, 0.8, 0.4, 0);
            balaie(ESTOC, force() * 1.5F, cap(), 1.5, 0.45);
            for (LivingEntity e : ennemis(devant(1), 1.2, 3)) if (encore(e, 99)) touche(e, force() * 1.2F, cap(), 1.3, 0.45);
            if (horizontalCollision && timer > ELAN + 1) {
                Vec3 p = devant(2).add(0, 2.4, 0);
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.STONE_BRICKS.defaultBlockState()), p.x, p.y, p.z, 90, 0.6, 0.8, 0.6, 0.2);
                sonA(p, SoundEvents.GENERIC_EXPLODE.value(), 1.6F, 0.8F);
                setDeltaMovement(cap().scale(-0.3));
                estoc = 170;
                lance(SONNE);
            }
            return;
        }
        freine();
        if (timer < 56) return;
        estoc = estArdent() ? 110 : 170;
        souffle(12);
    }

    /** L'epee dans la main gauche, la droite appelle : la foudre tombe la ou il montre, apres un cercle au sol. */
    private void foudre(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < JETTE) face(vers(foe.position()), 5);
        Vec3 m = point(FOUDRE, "main_d", timer);
        if (timer > 12 && timer < JETTE) {
            for (int i = 0; i < 3; i++) {
                double a = timer * 0.5 + i * 2.09;
                server.sendParticles(i == 0 ? OR : ROUGE, m.x + Math.cos(a) * 0.7, m.y + Math.sin(a * 0.7) * 0.4, m.z + Math.sin(a) * 0.7, 1, 0, 0, 0, 0);
            }
            if (timer % 9 == 0) son(SoundEvents.BEACON_AMBIENT, 2, 1.4F + timer * 0.01F);
        }
        if (timer >= 18 && timer <= 42 && timer % 6 == 0) {
            int n = 0;
            for (LivingEntity e : ennemis(position(), PORTEE, 10)) {
                if (n++ >= 3) break;
                EclatRoi.foudre(server, this, sol(e.position().add(e.getKnownMovement().multiply(6, 0, 6)).add(0, 0.6, 0)), 24, force() * 1.1F);
                double a = random.nextDouble() * Mth.TWO_PI, r = 2.6 + random.nextDouble() * 2.4;
                EclatRoi.foudre(server, this, sol(e.position().add(Math.cos(a) * r, 0.6, Math.sin(a) * r)), 27, force() * 1.1F);
            }
        }
        if (timer == JETTE) {
            son(SoundEvents.LIGHTNING_BOLT_IMPACT, 2, 0.8F);
            for (int i = 0; i < 8; i++) {
                double a = i * Mth.TWO_PI / 8;
                EclatRoi.foudre(server, this, sol(position().add(Math.cos(a) * 5.4, 0.6, Math.sin(a) * 5.4)), 8 + i * 2, force());
            }
        }
        if (timer < 88) return;
        foudre = 260;
        souffle(12);
    }

    /** A la moitie de sa vie : il chancelle, se ramasse sur son epee, et sa couronne s'embrase. */
    private void colere(ServerLevel server) {
        freine();
        if (timer == 2) son(SoundEvents.RAVAGER_HURT, 2.4F, 0.6F);
        Vec3 c = position().add(0, 4.6, 0);
        if (timer > 24 && timer < EMBRASE) {
            for (int i = 0; i < 4; i++) {
                Vec3 d = new Vec3(random.nextGaussian(), random.nextGaussian() * 0.6, random.nextGaussian()).normalize().scale(3.6);
                server.sendParticles(ParticleTypes.FLAME, c.x + d.x, c.y + d.y, c.z + d.z, 0, -d.x, -d.y, -d.z, 0.08);
            }
            if (timer % 8 == 0) son(SoundEvents.BELL_BLOCK, 3, 0.5F + timer * 0.004F);
        }
        if (timer == EMBRASE) {
            entityData.set(ARDENT, true);
            if (duTrone) TroneRoi.embrase(server);
            server.sendParticles(ParticleTypes.FLASH, c.x, c.y, c.z, 1, 0, 0, 0, 0);
            server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 120, 0.4, 0.4, 0.4, 0.22);
            server.sendParticles(ROUGE, c.x, c.y, c.z, 80, 1.4, 1, 1.4, 0);
            son(SoundEvents.LIGHTNING_BOLT_THUNDER, 3, 0.8F);
            son(SoundEvents.WITHER_SPAWN, 1, 1.3F);
            for (LivingEntity e : ennemis(position(), 7, 5)) touche(e, force() * 0.4F, ecart(e, position()), 1.6, 0.5);
            for (int i = 0; i < 6; i++) EclatRoi.foudre(server, this, sol(position().add(Math.cos(i * 1.047) * 7, 0.6, Math.sin(i * 1.047) * 7)), 2 + i * 2, force());
        }
        if (timer < 98) return;
        foudre = 30;
        souffle(4);
    }

    // ------------------------------------------------------------------ les coups recus

    /** Il ne peut plus se garder : il voit des chandelles, son epee est dans la pierre, ou sa main est levee. */
    public boolean ouvert() { return geste() == SONNE || geste() == FAILLE && timer > PLANTE && timer < 66 || geste() == FEND && timer > IMPACT && timer < 54 || geste() == ESTOC && timer > ELAN_FIN && timer < 48; }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity(), direct = source.getDirectEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (!ultime && (geste() == DORT || geste() == ARRIVE || geste() == COLERE || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypes.IN_WALL))) return false;
        if (source.is(DamageTypeTags.IS_FIRE)) amount *= 0.4F;
        Vec3 venu = direct != null ? direct.position() : source.getSourcePosition();
        if (!ultime && garde() && venu != null && level() instanceof ServerLevel server) {
            Vec3 d = venu.subtract(position()).multiply(1, 0, 1);
            if (d.lengthSqr() < 1e-4 || d.normalize().dot(cap()) > 0.15) {   // de face : la lame prend tout
                Vec3 m = point(PARADE, "milieu", timer);
                server.sendParticles(ParticleTypes.CRIT, m.x, m.y, m.z, 24, 0.3, 0.5, 0.3, 0.5);
                server.sendParticles(ParticleTypes.ELECTRIC_SPARK, m.x, m.y, m.z, 10, 0.3, 0.5, 0.3, 0.2);
                sonA(m, SoundEvents.ANVIL_LAND, 1.2F, 1.3F);
                if (direct instanceof Projectile) direct.setDeltaMovement(direct.getDeltaMovement().scale(-0.6));
                if (from instanceof LivingEntity f && plat(f.position(), position()) < 6.5) {
                    if (proie(f)) setTarget(f);
                    lance(RIPOSTE);
                }
                return false;
            }
            amount *= 1.4F;   // de dos
        }
        if (ouvert()) amount *= geste() == SONNE ? 1.9F : 1.45F;
        if (!ultime && !estArdent()) amount = Math.min(amount, Math.max(1, getHealth() - getMaxHealth() * 0.42F) * 1.6F);   // sa couronne s'embrase avant qu'il tombe
        boolean fait = super.hurt(source, amount);
        if (fait && level() instanceof ServerLevel server) {
            recus++;
            Vec3 p = from == null ? position().add(0, 2.6, 0) : position().add(from.getEyePosition().subtract(position()).multiply(1, 0, 1).normalize().scale(0.9)).add(0, Mth.clamp(from.getEyeY() - getY(), 0.8, 4.4), 0);
            server.sendParticles(ParticleTypes.CRIT, p.x, p.y, p.z, 8, 0.25, 0.25, 0.25, 0.3);
            if (ouvert()) server.sendParticles(ParticleTypes.DAMAGE_INDICATOR, p.x, p.y, p.z, 8, 0.4, 0.4, 0.4, 0.2);
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        son(SoundEvents.RAVAGER_DEATH, 2.4F, 0.6F);
        if (duTrone) TroneRoi.tombe(server);
    }

    /** Il chancelle, tombe a genoux sur son epee, baisse la tete, et l'armure se defait en cendres d'or. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime == 40) choc(server, position(), 0.8F);
        if (deathTime == 60) {
            entityData.set(ARDENT, false);
            son(SoundEvents.FIRE_EXTINGUISH, 2, 0.6F);
        }
        if (deathTime == ECROULE) son(SoundEvents.ARMOR_EQUIP_NETHERITE.value(), 3, 0.4F);
        if (deathTime >= ECROULE && deathTime % 2 == 0) {
            server.sendParticles(OR, getX(), getY() + 1.6, getZ(), 24, 0.9, 1.1, 0.9, 0);
            server.sendParticles(ParticleTypes.WHITE_ASH, getX(), getY() + 2, getZ(), 30, 0.9, 1.1, 0.9, 0);
        }
        if (deathTime < T_MORT) return;
        server.sendParticles(ParticleTypes.POOF, getX(), getY() + 1, getZ(), 50, 0.9, 0.9, 0.9, 0.03);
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
        allure = Mth.approach(allure, geste == DEBOUT ? (float) Mth.clamp(pas / 0.09, 0, 2) : 0, 0.16F);
        ardeurO = ardeur;
        ardeur = Mth.approach(ardeur, ardent ? 1 : 0, ardent ? 0.12F : 0.05F);
    }

    /** Combien la terre tremble (client/QuakeShake). */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut, s = 0;
        int c = switch (geste) { case ARRIVE -> ARRIVE_SOL; case FEND -> IMPACT; case FAILLE -> PLANTE; case COLERE -> EMBRASE; case SONNE -> 0; default -> 999; };
        if (t > c) s = 0.5F * (1 - (t - c) / 13);
        return Math.max(0, s);
    }

    @Override public int getMaxHeadYRot() { return 50; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean shouldBeSaved() { return !duTrone && super.shouldBeSaved(); }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean isPickable() { return geste() != DORT && super.isPickable(); }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (estArdent()) tag.putBoolean("Ardent", true);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(ARDENT, tag.getBoolean("Ardent"));
    }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL && geste() != DORT) discard();
        else noActionTime = 0;
    }

    /** Sa cape et son epee vont plus loin que sa boite. */
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(5); }

    @Override protected SoundEvent getAmbientSound() { return geste() == DORT ? null : SoundEvents.ARMOR_EQUIP_IRON.value(); }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return ouvert() ? SoundEvents.RAVAGER_HURT : SoundEvents.IRON_GOLEM_HURT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.RAVAGER_DEATH; }

    @Override public float getVoicePitch() { return 0.6F + random.nextFloat() * 0.1F; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (geste() != DEBOUT) return;
        son(SoundEvents.ARMOR_EQUIP_NETHERITE.value(), 0.8F, 0.6F);
        son(SoundEvents.IRON_GOLEM_STEP, 1.2F, 0.7F);
    }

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
