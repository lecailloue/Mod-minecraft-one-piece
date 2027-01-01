package net.lecailloue.onepiece;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.world.Cachots;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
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
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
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
 * Le geolier des cachots oublies : une capuche rouge, une armure a pointes, et un boulet au bout de sa chaine. Tout ce qu'il fait, il le fait avec son boulet : il le traine, le fait tourner au ras du sol, l'abat, le lance
 * et le ramene avec sa proie. A la moitie de sa vie, le fer rougit : le tourbillon, et la cage. Ses points faibles : le boulet plante dans le sol, une pile qui arrete son tourbillon, et le vertige qui suit.
 * On l'appelle avec trois clefs (world/Cachots). Le modele, les gestes et le chemin du boulet : tools/vege/geolier.py, client/GeolierRenderer.
 */
public class Geolier extends PathfinderMob implements Enemy {
    public static final int DEBOUT = 0, ARRIVE = 1, BALAI = 2, MASSUE = 3, LANCER = 4, HAPPE = 5, POING = 6, TOURBILLON = 7, CAGE = 8, RAGE = 9, LASSE = 10;
    private static final String[] NOMS = {"debout", "arrive", "balai", "massue", "lancer", "happe", "poing", "tourbillon", "cage", "rage", "lasse"};
    /** Une unite de l'atelier, en blocs ; la hauteur du milieu du boulet pose au sol ; son rayon. */
    public static final float ECHELLE = 0.052F, POSE = 0.69F, RAYON = 0.66F;
    /** Les instants ou ses coups portent (ceux de geolier.py). */
    public static final int IMPACT = 24, IMPACT_CAGE = 46, FERME = 11, FRAPPE = 11, LACHE = 14, TOMBE_BOULET = 14, TOMBE = 36, ROUGIT = 24, T_ARRIVE = 100;
    private static final double HAUT = 19, PORTEE = 17;
    private static final DustParticleOptions ROUGE = new DustParticleOptions(new Vector3f(0.86F, 0.10F, 0.12F), 1.6F);

    /** Numero d'ordre * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(Geolier.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> BRAISE = SynchedEntityData.defineId(Geolier.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Vector3f> BOULET = SynchedEntityData.defineId(Geolier.class, EntityDataSerializers.VECTOR3);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Map<Integer, Integer> touches = new HashMap<>();
    /** Celui de la serrure (et non un geolier sorti d'un oeuf). */
    public boolean desCachots;
    private Vec3 centre, cible, boulet, depart, elanBoulet = Vec3.ZERO;
    private LivingEntity prise;
    private double rayon = 13;
    private float coupRecu;
    private int timer, repos = 30, loin = 50, special = 60, cage = 120, seul, ordre, bloque, coups, retour;

    /** Cote client : le geste en cours et son debut, le chemin parcouru, le boulet d'un instant a l'autre, et la pose qu'il quitte. */
    public int geste = DEBOUT, debut = -999;
    public boolean braise;
    public float combat, combatO, marche, marcheO, allure, allureO, rougeur, rougeurO;
    public Vec3 la, laO;
    public float[] affichee, quittee;

    public Geolier(EntityType<? extends Geolier> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 700;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 600).add(Attributes.ARMOR, 14).add(Attributes.ARMOR_TOUGHNESS, 6).add(Attributes.ATTACK_DAMAGE, 11).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.STEP_HEIGHT, 1.1).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(BRAISE, false);
        builder.define(BOULET, new Vector3f());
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
        if (BRAISE.equals(key)) braise = entityData.get(BRAISE);
    }

    public int geste() { return entityData.get(GESTE) & 15; }

    public boolean enBraise() { return entityData.get(BRAISE); }

    public static String nom(int geste) { return NOMS[geste]; }

    /** Ou est le milieu de son boulet. */
    public Vec3 boulet() { return boulet != null ? boulet : new Vec3(entityData.get(BOULET)); }

    // ------------------------------------------------------------------ les chemins du boulet, lus avec le modele

    private static Map<String, float[][]> chemins, tours;

    private static Map<String, float[][]> lit(JsonObject o) {
        Map<String, float[][]> m = new HashMap<>();
        for (var e : o.entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            float[][] t = new float[a.size()][];
            for (int i = 0; i < t.length; i++) {
                JsonArray l = a.get(i).getAsJsonArray();
                t[i] = new float[l.size()];
                for (int k = 0; k < t[i].length; k++) t[i][k] = l.get(k).getAsFloat();
            }
            m.put(e.getKey(), t);
        }
        return m;
    }

    private static synchronized void charge() {
        if (chemins != null) return;
        try (var in = Geolier.class.getResourceAsStream("/assets/onepiecemod/maillages/geolier.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            tours = lit(o.getAsJsonObject("tour"));
            chemins = lit(o.getAsJsonObject("boulet"));
        } catch (IOException e) {
            throw new IllegalStateException("maillages/geolier.json illisible", e);
        }
    }

    private static float entre(float[][] t, float x, int k) {
        if (x <= t[0][0]) return t[0][k];
        for (int i = 1; i < t.length; i++) if (x < t[i][0]) return Mth.lerp((x - t[i - 1][0]) / (t[i][0] - t[i - 1][0]), t[i - 1][k], t[i][k]);
        return t[t.length - 1][k];
    }

    /** De combien de degres il a tourne sur lui-meme, a cet instant de ce geste. */
    public static float tour(int geste, float t) {
        charge();
        float[][] l = tours.get(NOMS[geste]);
        return l == null ? 0 : entre(l, t, 1);
    }

    private static float chemin(int geste, float t, int k) { return entre(chemins.get(NOMS[geste]), t, k); }

    /** Un point autour de lui : l'angle depuis son regard (90 : sa gauche), la distance, la hauteur. */
    private Vec3 autour(double angle, double r, double haut) { return position().add(cap().yRot((float) Math.toRadians(angle)).scale(r)).add(0, haut, 0); }

    // ------------------------------------------------------------------ sa vie

    /** Son boulet s'ecrase au milieu de l'arene ; il saute derriere lui. */
    public void arrive(Vec3 milieu, double r, float cap) {
        desCachots = true;
        centre = milieu;
        rayon = r;
        noPhysics = true;
        setNoGravity(true);
        moveTo(milieu.x, milieu.y + HAUT, milieu.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        boulet = autour(-95, 2.75, 0);
        lance(ARRIVE);
    }

    private void pose(int g) {
        entityData.set(GESTE, ++ordre * 16 + g);
        timer = 0;
        coups = 0;
        retour = 0;
        touches.clear();
        depart = boulet;
        elanBoulet = Vec3.ZERO;
        getNavigation().stop();
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        charge();
        pose(g);
        if (g != HAPPE && g != POING) prise = null;
        if (g == MASSUE || g == CAGE || g == LANCER) cible = null;
        if (g == BALAI || g == TOURBILLON || g == LANCER) son(SoundEvents.CHAIN_PLACE, 2.4F, 0.5F);
        if (g == LASSE) son(SoundEvents.RAVAGER_STUNNED, 2, 0.6F);
    }

    /** Pour les essais et les photos : le fer deja rouge. */
    public void rougit() { entityData.set(BRAISE, true); }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = enBraise() ? ticks / 2 : ticks;
    }

    private void son(SoundEvent s, float volume, float ton) { playSound(s, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private void sonBoulet(SoundEvent s, float volume, float ton) { level().playSound(null, boulet.x, boulet.y, boulet.z, s, SoundSource.HOSTILE, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 30) * (rayon + 30) && !(e instanceof Geolier) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    private boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private Vec3 devant(double d) { return position().add(cap().scale(d)); }

    private Vec3 milieu() { return centre == null ? position() : centre; }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * (enBraise() ? 1.15F : 1); }

    private static double plat(Vec3 a, Vec3 b) { return a.subtract(b).horizontalDistance(); }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        charge();
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        if (boulet == null) boulet = sol(autour(-95, 2.75, 1)).add(0, POSE, 0);
        if (partie(server)) return;
        if (repos > 0) repos--;
        if (loin > 0) loin--;
        if (special > 0) special--;
        if (cage > 0) cage--;
        if (tickCount % 10 == 0) choisit();
        LivingEntity foe = getTarget();
        switch (geste()) {
            case ARRIVE -> arrivee(server, foe);
            case BALAI -> balai(server, foe);
            case MASSUE -> massue(server, foe);
            case LANCER -> lancer(server, foe);
            case HAPPE -> happe(server);
            case POING -> poing(server, foe);
            case TOURBILLON -> tourbillon(server, foe);
            case CAGE -> cage(server, foe);
            case RAGE -> rage(server);
            case LASSE -> {
                traine(server);
                setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5));
                if (timer % 6 == 0) for (int i = 0; i < 3; i++) {
                    double a = tickCount * 0.3 + i * 2.09;
                    server.sendParticles(ParticleTypes.CRIT, getX() + Math.cos(a) * 0.9 + cap().x, getY() + 3.9, getZ() + Math.sin(a) * 0.9 + cap().z, 1, 0, 0, 0, 0);
                }
                if (timer >= 76) souffle(14);
            }
            default -> {
                traine(server);
                chasse(foe);
            }
        }
        if (enBraise() && tickCount % 2 == 0) {
            server.sendParticles(ParticleTypes.FLAME, boulet.x, boulet.y, boulet.z, 2, 0.45, 0.45, 0.45, 0.01);
            if (tickCount % 6 == 0) server.sendParticles(ParticleTypes.LAVA, boulet.x, boulet.y + 0.3, boulet.z, 1, 0.3, 0.2, 0.3, 0);
        }
        entityData.set(BOULET, boulet.toVector3f());
        if (!enBraise() && getHealth() < getMaxHealth() / 2 && geste() != ARRIVE && geste() != RAGE && geste() != HAPPE) lance(RAGE);
    }

    /** Plus personne dans l'arene : il s'en va, la herse se leve, la serrure rend ses clefs. */
    private boolean partie(ServerLevel server) {
        if (!desCachots) return false;
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 7, 16, rayon + 7), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 200) {
            if (geste() == DEBOUT && (plat(position(), centre) > rayon + 9 || getY() < centre.y - 5)) {
                setTarget(null);
                teleportTo(centre.x, centre.y, centre.z);
                setDeltaMovement(Vec3.ZERO);
                boulet = autour(-95, 2.75, POSE);
            }
            return false;
        }
        server.sendParticles(ParticleTypes.LARGE_SMOKE, getX(), getY() + 2.4, getZ(), 60, 0.9, 1.6, 0.9, 0.02);
        Cachots.dort(server);
        discard();
        return true;
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        setAggressive(getTarget() != null);
        if (getTarget() instanceof Player && random.nextInt(6) != 0) return;
        level().getEntitiesOfClass(Player.class, new AABB(milieu(), milieu()).inflate(32, 16, 32), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this))).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 14, 30);
        double d = plat(foe.position(), position()) - foe.getBbWidth() / 2, haut = foe.getY() - getY();
        boolean voit = hasLineOfSight(foe);
        if (repos == 0 && onGround()) {
            int des = random.nextInt(10);
            if (enBraise() && special == 0 && d < 9 && haut < 2.5) lance(TOURBILLON);
            else if (enBraise() && cage == 0 && d > 2.5 && d < 10 && voit && Math.abs(haut) < 2) lance(CAGE);
            else if (d < 3.4 && haut < 2.5) lance(des < 5 ? POING : des < 8 ? BALAI : MASSUE);
            else if (d < 6.2 && haut < 2.5) lance(des < 5 ? BALAI : MASSUE);
            else if (d < 9 && des < 6 && voit) lance(MASSUE);
            else if (d < PORTEE && loin == 0 && voit) lance(LANCER);
            else if (d < 9 && voit) lance(MASSUE);
        }
        if (geste() != DEBOUT) return;
        if (d < 2.4) {
            getNavigation().stop();
            face(vers(foe.position()), 7);
        } else avance(foe);
    }

    /** Il va droit devant, lourdement ; s'il bute, il cherche un chemin. */
    private void avance(LivingEntity foe) {
        Vec3 but = foe.position();
        if (centre != null && plat(but, centre) > rayon + 2) but = centre.add(but.subtract(centre).multiply(1, 0, 1).normalize().scale(rayon + 2));
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        double vite = enBraise() ? 1.2 : 1;
        if (bloque > 16) {
            if (tickCount % 10 == 0) getNavigation().moveTo(but.x, but.y, but.z, vite);
            if (bloque > 50) {
                bloque = 0;
                lance(LANCER);
                return;
            }
            if (getNavigation().isInProgress()) return;
        } else if (getNavigation().isInProgress()) getNavigation().stop();
        getMoveControl().setWantedPosition(but.x, but.y, but.z, vite);
    }

    // ------------------------------------------------------------------ le boulet

    private static double doux(double f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }

    /** Il le traine derriere lui : la chaine tire, le fer racle. */
    private void traine(ServerLevel server) {
        Vec3 main = autour(-90, 1.7, 0), d = boulet.subtract(main).multiply(1, 0, 1), avant = boulet;
        double l = d.length(), x = boulet.x, z = boulet.z;
        if (l > 1.9) {
            double k = Math.max(1.9, l - 1.4) / l;
            x = main.x + d.x * k;
            z = main.z + d.z * k;
        }
        Vec3 c = new Vec3(x, 0, z).subtract(getX(), 0, getZ());
        if (c.length() < 2.05) {   // jamais dans ses jambes
            Vec3 cote = c.length() < 0.1 ? cap().yRot(-1.57F) : c.normalize();
            x = getX() + cote.x * 2.05;
            z = getZ() + cote.z * 2.05;
        }
        double bas = sol(new Vec3(x, Math.min(boulet.y, getY() + 1.5), z)).y + POSE, y = boulet.y;
        if (y > bas + 0.02) {
            elanBoulet = elanBoulet.add(0, -0.09, 0);
            y = Math.max(bas, y + elanBoulet.y);
            if (y == bas && elanBoulet.y < -0.3) {
                sonBoulet(SoundEvents.ANVIL_LAND, 0.9F, 0.55F);
                poussiere(server, new Vec3(x, bas, z), 18, 0.5);
                elanBoulet = Vec3.ZERO;
            }
        } else y = Math.min(bas, y + 0.5);
        boulet = new Vec3(x, y, z);
        double pas = plat(avant, boulet);
        if (pas > 0.06 && y < bas + 0.1) {
            if (tickCount % 3 == 0) poussiere(server, boulet, 3, 0.35);
            if (tickCount % 9 == 0) sonBoulet(SoundEvents.CHAIN_STEP, 1.4F, 0.55F);
            if (tickCount % 14 == 0) sonBoulet(SoundEvents.GRINDSTONE_USE, 0.35F, 0.55F);
        }
    }

    /** Le boulet suit le chemin de ce geste ; s'il tape un mur, il s'y arrete. Rend vrai quand il a tape. */
    private boolean suit(ServerLevel server, double rallonge) {
        Vec3 but = autour(chemin(geste(), timer, 1), chemin(geste(), timer, 2) + rallonge, chemin(geste(), timer, 3));
        if (timer < 7 && depart != null) but = depart.lerp(but, doux(timer / 7.0));
        Vec3 o = new Vec3(getX(), but.y, getZ());
        boolean tape = false;
        if (plat(but, o) > 2.2 && but.y < getY() + 3) {
            Vec3 loin = but.add(but.subtract(o).normalize().scale(RAYON));
            BlockHitResult mur = level().clip(new ClipContext(o, loin, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (mur.getType() != HitResult.Type.MISS) {
                but = mur.getLocation().subtract(but.subtract(o).normalize().scale(RAYON));
                tape = true;
            }
        }
        boulet = but;
        return tape;
    }

    private void poussiere(ServerLevel server, Vec3 p, int n, double large) {
        BlockState b = server.getBlockState(BlockPos.containing(p.x, p.y - POSE - 0.3, p.z));
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b.isAir() ? Blocks.DEEPSLATE_BRICKS.defaultBlockState() : b), p.x, p.y - POSE + 0.15, p.z, n, large, 0.05, large, 0.12);
    }

    private void choc(ServerLevel server, Vec3 p, float force) {
        Vec3 s = sol(p.add(0, 0.5, 0));
        poussiere(server, s.add(0, POSE, 0), (int) (70 * force), 1.1 * force);
        server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, s.x, s.y + 0.3, s.z, (int) (10 * force), 0.9 * force, 0.1, 0.9 * force, 0.02);
        server.sendParticles(ParticleTypes.CRIT, s.x, s.y + 0.5, s.z, (int) (24 * force), 0.6, 0.3, 0.6, 0.7);
        if (enBraise()) server.sendParticles(ParticleTypes.FLAME, s.x, s.y + 0.3, s.z, (int) (50 * force), 0.6, 0.2, 0.6, 0.16);
        level().playSound(null, s.x, s.y, s.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 1.4F + force * 0.5F, 0.7F);
        level().playSound(null, s.x, s.y, s.z, SoundEvents.ANVIL_LAND, SoundSource.HOSTILE, 1.3F, 0.5F);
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
        coups++;
        if (enBraise()) e.igniteForSeconds(3);
        level().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.HOSTILE, 1.4F, 0.6F);
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().scale(0.3).add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    private Vec3 sol(Vec3 p) {
        BlockPos.MutableBlockPos q = BlockPos.containing(p.x, p.y + 1, p.z).mutable();
        int n = 0;
        while (n++ < 24 && level().getBlockState(q).getCollisionShape(level(), q).isEmpty()) q.move(0, -1, 0);
        return n > 24 ? new Vec3(p.x, getY(), p.z) : new Vec3(p.x, q.getY() + level().getBlockState(q).getCollisionShape(level(), q).max(net.minecraft.core.Direction.Axis.Y), p.z);
    }

    /** Un cercle rouge au sol : la ou ca va tomber. */
    private void annonce(ServerLevel server, Vec3 p, double r) {
        for (int i = 0, n = (int) (r * 9); i < n; i++) {
            double a = i * Mth.TWO_PI / n + timer * 0.05;
            server.sendParticles(ROUGE, p.x + Math.cos(a) * r, p.y + 0.12, p.z + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
    }

    // ------------------------------------------------------------------ ses gestes

    private void arrivee(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(Vec3.ZERO);
        Vec3 pose = centre.add(Vec3.directionFromRotation(0, getYRot()).yRot((float) Math.toRadians(-95)).scale(2.75));
        if (timer <= TOMBE_BOULET) {
            double f = timer / (double) TOMBE_BOULET;
            boulet = new Vec3(pose.x, centre.y + POSE + HAUT * (1 - f * f), pose.z);
            annonce(server, new Vec3(pose.x, centre.y, pose.z), 1.6);
        }
        if (timer == TOMBE_BOULET) {
            choc(server, boulet, 1.4F);
            for (LivingEntity e : ennemis(boulet, 2.4, 3)) touche(e, force() * 0.7F, ecart(e, boulet), 1, 0.5);
        }
        if (timer > 22 && timer < TOMBE) annonce(server, centre, 2.4);
        double f = Mth.clamp((timer - TOMBE + 11) / 11.0, 0, 1);
        setPos(centre.x, centre.y + HAUT * (1 - f * f), centre.z);
        if (timer == TOMBE) {
            noPhysics = false;
            setNoGravity(false);
            choc(server, position(), 1.6F);
            for (LivingEntity e : ennemis(position(), 3.6, 3)) touche(e, force() * 0.7F, ecart(e, position()), 1.2, 0.5);
        }
        if (timer == 62 || timer == 68) son(SoundEvents.CHAIN_PLACE, 2.4F, 0.5F);
        if (timer == 76) {
            son(SoundEvents.RAVAGER_ROAR, 3, 0.6F);
            Cachots.nomme(server, this);
        }
        if (foe != null && timer > 84) face(vers(foe.position()), 6);
        if (timer >= T_ARRIVE) souffle(4);
    }

    /** Le boulet fait le tour au ras du sol : il faut sauter par-dessus la chaine. */
    private void balai(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 9) face(vers(foe.position()), 12);
        setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5));
        float a0 = chemin(BALAI, timer - 1, 1), a1 = chemin(BALAI, timer, 1);
        boolean mur = suit(server, 0);
        if (timer < 12) traineeAuSol(server);
        if (timer == 13 || timer == 20 || timer == 27) son(SoundEvents.PLAYER_ATTACK_SWEEP, 2.4F, 0.45F);
        if (timer >= 12 && timer <= 33) {
            fauche(a0, a1, plat(boulet, position()) + 1.1, getY() + 1.0, force() * 1.1F, 40, 1.1, 0.36);
            server.sendParticles(ParticleTypes.CLOUD, boulet.x, boulet.y - 0.3, boulet.z, 2, 0.2, 0.1, 0.2, 0.01);
            poussiere(server, boulet, 4, 0.3);
            if (mur) etincelles(server);
        }
        if (timer >= 46) souffle(18);
    }

    /** Tout ce que la chaine balaie, d'un angle a l'autre, et qui n'a pas saute plus haut que « haut ». */
    private void fauche(float a0, float a1, double r, double haut, float mal, int attente, double push, double up) {
        for (LivingEntity e : ennemis(position(), r, 4)) {
            if (e.getY() > haut || e.getY() + e.getBbHeight() < getY()) continue;
            Vec3 d = e.position().subtract(position());
            double a = Math.toDegrees(Math.atan2(d.x, d.z)) + getYRot(), pad = 9, n = Math.ceil((a0 - pad - a) / 360) * 360 + a;
            if (n > a1 + pad || !encore(e, attente)) continue;
            Vec3 dehors = ecart(e, position());
            touche(e, mal, dehors.add(dehors.yRot(1.57F)).normalize(), push, up);
        }
    }

    private void etincelles(ServerLevel server) {
        server.sendParticles(ParticleTypes.ELECTRIC_SPARK, boulet.x, boulet.y, boulet.z, 5, 0.3, 0.3, 0.3, 0.4);
        if (timer % 3 == 0) sonBoulet(SoundEvents.ANVIL_LAND, 0.7F, 1.1F);
    }

    private void traineeAuSol(ServerLevel server) { if (boulet.y < getY() + 1 && timer % 2 == 0) poussiere(server, boulet, 4, 0.3); }

    /** Il souleve le boulet a deux mains et l'abat : l'onde court au sol, puis le boulet reste plante un moment. */
    private void massue(ServerLevel server, LivingEntity foe) { ecrase(server, foe, 19, IMPACT, 62); }

    private void ecrase(ServerLevel server, LivingEntity foe, int haut, int impact, int fin) {
        if (foe != null && cible == null && timer < haut - 2) face(vers(foe.position()), 10);
        if (geste() == MASSUE && timer < haut - 1) {   // le cercle suit sa proie, puis se fige
            Vec3 but = foe == null ? devant(5) : foe.position().add(foe.getKnownMovement().multiply(3, 0, 3));
            Vec3 d = but.subtract(position()).multiply(1, 0, 1);
            double l = Mth.clamp(d.length(), 3, 8.5);
            d = d.lengthSqr() < 1e-3 ? cap() : d.normalize();
            Vec3 p = sol(position().add(d.scale(l)).add(0, 1, 0));
            if (timer == haut - 2) cible = p;
            else if (timer > 6 && timer % 2 == 0) annonce(server, p, 2.4);
        }
        if (cible == null && timer >= haut - 2) cible = sol(devant(5).add(0, 1, 0));
        if (timer >= haut - 2 && timer < impact && timer % 2 == 0) annonce(server, cible, 2.4);
        if (timer == haut - 8) son(SoundEvents.CHAIN_PLACE, 2.4F, 0.45F);
        if (timer == haut) son(SoundEvents.PLAYER_ATTACK_SWEEP, 2.6F, 0.4F);
        if (timer <= haut) {
            suit(server, 0);
            depart = boulet;
            if (geste() == CAGE && timer < 16) depart = boulet;
        } else if (timer <= impact) {
            double u = (timer - haut) / (double) (impact - haut);
            Vec3 but = cible.add(0, POSE, 0);
            boulet = new Vec3(Mth.lerp(u, depart.x, but.x), Mth.lerp(u * u, depart.y, but.y), Mth.lerp(u, depart.z, but.z));
        }
        if (timer == impact) {
            touches.clear();
            if (geste() == CAGE) Cachots.brise(server);
            choc(server, cible, 1.8F);
            for (LivingEntity e : ennemis(cible, 2.5, 2.6)) if (encore(e, 99)) touche(e, force() * 1.6F, ecart(e, cible), 1, 0.65);
            if (enBraise()) for (int i = 0; i < 10; i++) {
                double a = i * Mth.TWO_PI / 10;
                server.sendParticles(ParticleTypes.LAVA, cible.x + Math.cos(a) * 1.6, cible.y + 0.2, cible.z + Math.sin(a) * 1.6, 2, 0.2, 0.1, 0.2, 0);
            }
        }
        if (timer > impact && timer <= impact + 13) onde(server, cible, 2 + (timer - impact) * 0.55);
        if (timer > impact && timer < fin - 10) {   // plante : il tire dessus, son armure baille
            if (timer == impact + 16 || timer == impact + 28) {
                son(SoundEvents.CHAIN_HIT, 2.4F, 0.5F);
                son(SoundEvents.RAVAGER_STEP, 1.6F, 0.6F);
                poussiere(server, boulet, 20, 0.5);
            }
        }
        if (timer >= fin - 10) traine(server);
        if (timer >= fin) souffle(12);
    }

    /** L'onde du choc : on saute, ou on la prend dans les jambes. */
    private void onde(ServerLevel server, Vec3 o, double r) {
        for (int i = 0, n = (int) (8 + r * 5); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * r, o.y + 0.6, o.z + Math.sin(a) * r));
            if (Math.abs(p.y - o.y) > 1.6) continue;
            poussiere(server, p.add(0, POSE, 0), 2, 0.15);
            server.sendParticles(enBraise() ? ParticleTypes.FLAME : ParticleTypes.CLOUD, p.x, p.y + 0.2, p.z, 0, Math.cos(a) * 0.2, 0.08, Math.sin(a) * 0.2, 0.7);
        }
        for (LivingEntity e : ennemis(o, r + 0.6, 2)) {
            if (plat(e.position(), o) < r - 1.2 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.15, 0)) || !encore(e, 99)) continue;
            touche(e, force() * 0.6F, ecart(e, o), 0.7, 0.45);
        }
    }

    /** Il lance le boulet droit devant, puis le ramene. S'il accroche sa proie, elle revient avec (happe). */
    private void lancer(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5));
        if (foe != null && timer < 12) face(vers(foe.position().add(foe.getKnownMovement().multiply(5, 0, 5))), 14);
        if (timer < LACHE) {
            suit(server, 0);
            if (timer > 3) for (int i = 2; i < 15; i++) {   // la ligne ou il va passer
                Vec3 p = devant(i + (timer % 3) / 3.0);
                if (level().getBlockState(BlockPos.containing(p.x, p.y + 0.8, p.z)).getCollisionShape(level(), BlockPos.containing(p.x, p.y + 0.8, p.z)).isEmpty()) server.sendParticles(ROUGE, p.x, p.y + 0.15, p.z, 1, 0.05, 0, 0.05, 0);
            }
            return;
        }
        if (timer == LACHE) {
            son(SoundEvents.TRIDENT_RIPTIDE_1.value(), 2, 0.5F);
            son(SoundEvents.PLAYER_ATTACK_SWEEP, 2.4F, 0.45F);
        }
        Vec3 avant = boulet;
        if (retour == 0) {
            double y = Math.max(getY() + POSE + 0.12, boulet.y - 1.15);
            Vec3 p = new Vec3(boulet.x + cap().x * 1.45, y, boulet.z + cap().z * 1.45);
            BlockHitResult mur = level().clip(new ClipContext(boulet, p.add(cap().scale(RAYON)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (mur.getType() != HitResult.Type.MISS && plat(boulet, position()) > 1.5) {
                boulet = mur.getLocation().subtract(cap().scale(RAYON));
                choc(server, boulet, 0.8F);
                retour = timer;
            } else boulet = p;
            if (plat(boulet, position()) > PORTEE) retour = timer;
            if (retour > 0) touches.clear();
        } else if (timer > retour + 4) {
            Vec3 main = autour(-60, 2, 1), d = main.subtract(boulet);
            if (timer == retour + 5) son(SoundEvents.CHAIN_PLACE, 2.4F, 0.6F);
            if (d.length() < 2 || timer > 90) {
                loin = enBraise() ? 60 : 100;
                souffle(14);
                return;
            }
            boulet = boulet.add(d.normalize().scale(Math.min(1.25, d.length())));
        }
        if (timer % 2 == 0) poussiere(server, boulet, 5, 0.25);
        if (timer % 4 == 0) sonBoulet(SoundEvents.CHAIN_STEP, 2, 0.7F);
        AABB passe = new AABB(avant, boulet).inflate(RAYON + 0.35);
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, passe, this::ennemi)) {
            if (!encore(e, 99)) continue;
            touche(e, force() * (retour == 0 ? 0.9F : 0.7F), retour == 0 ? cap() : cap().scale(-1), 0.5, 0.25);
            if (retour == 0 && e.isAlive() && !e.isBlocking() && e.getBbWidth() < 2) {
                LivingEntity p = e;
                lance(HAPPE);
                prise = p;
                coupRecu = 0;
                sonBoulet(SoundEvents.CHAIN_HIT, 2.4F, 0.6F);
                return;
            }
        }
    }

    /** La chaine s'est enroulee : il hale sa proie jusqu'a son poing. Un bon coup le fait lacher. */
    private void happe(ServerLevel server) {
        setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5));
        boolean tenu = prise != null && prise.isAlive() && prise.level() == level() && plat(prise.position(), boulet) < 4.5 && coupRecu < 6;
        Vec3 but = devant(2.5).add(0, POSE, 0), d = but.subtract(boulet);
        if (timer > 4) boulet = boulet.add(d.normalize().scale(Math.min(0.62, d.length())));
        if (tenu) {
            Vec3 v = new Vec3(boulet.x - prise.getX(), 0, boulet.z - prise.getZ());
            prise.setDeltaMovement(v.x * 0.45, Math.min(prise.getDeltaMovement().y, 0.1), v.z * 0.45);
            prise.hurtMarked = true;
            prise.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 8, 3, false, false, false));
            face(vers(prise.position()), 10);
            server.sendParticles(ParticleTypes.CRIT, prise.getX(), prise.getY() + 1, prise.getZ(), 2, 0.3, 0.4, 0.3, 0.05);
        }
        if (timer % 5 == 0) sonBoulet(SoundEvents.CHAIN_STEP, 2, 0.6F);
        poussiere(server, boulet, 2, 0.3);
        if (d.length() > 0.9 && timer < 60) return;
        loin = enBraise() ? 60 : 100;
        LivingEntity p = prise;
        if (tenu && plat(p.position(), position()) < 4.5) {
            lance(POING);
            prise = p;
        } else souffle(12);
    }

    /** Un revers de son gantelet gauche. */
    private void poing(ServerLevel server, LivingEntity foe) {
        traine(server);
        LivingEntity e0 = prise != null ? prise : foe;
        if (e0 != null && timer < 10) face(vers(e0.position()), 14);
        if (prise != null && prise.isAlive() && timer < FRAPPE) {
            prise.setDeltaMovement(prise.getDeltaMovement().multiply(0.2, 1, 0.2));
            prise.hurtMarked = true;
        }
        if (timer == 8) {
            son(SoundEvents.PLAYER_ATTACK_SWEEP, 2, 0.5F);
            setDeltaMovement(getDeltaMovement().add(cap().scale(0.35)));
        }
        if (timer == FRAPPE) {
            Vec3 p = devant(2.4);
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, p.x, p.y + 1.8, p.z, 3, 0.5, 0.4, 0.5, 0);
            son(SoundEvents.IRON_GOLEM_ATTACK, 2.4F, 0.6F);
            for (LivingEntity e : ennemis(p, 2.2, 3.4)) if (encore(e, 99)) touche(e, force() * 1.25F, cap(), 1.25, 0.42);
        }
        if (timer >= 26) souffle(12);
    }

    /** Le tourbillon : il tourne comme un lanceur de marteau et marche sur sa proie. Une pile de pierre l'arrete net ; sinon, la tete lui tourne. */
    private void tourbillon(ServerLevel server, LivingEntity foe) {
        float a0 = chemin(TOURBILLON, timer - 1, 1), a1 = chemin(TOURBILLON, timer, 1);
        boolean mur = suit(server, 0);
        if (timer < 14) {
            traineeAuSol(server);
            if (foe != null && timer < 9) face(vers(foe.position()), 12);
        }
        if (timer == 12) son(SoundEvents.RAVAGER_ROAR, 2.4F, 0.8F);
        if (timer > 14 && timer <= 86) {
            if (timer % 11 == 4) son(SoundEvents.PLAYER_ATTACK_SWEEP, 2.4F, 0.45F + timer * 0.002F);
            fauche(a0, a1, plat(boulet, position()) + 0.9, getY() + 2.4, force() * 0.85F, 14, 1.5, 0.4);
            server.sendParticles(ParticleTypes.CLOUD, boulet.x, boulet.y, boulet.z, 2, 0.2, 0.2, 0.2, 0.01);
            if (foe != null) {
                Vec3 d = foe.position().subtract(position()).multiply(1, 0, 1);
                if (d.length() > 2) {
                    d = d.normalize().scale(0.17);
                    setDeltaMovement(getDeltaMovement().multiply(0.4, 1, 0.4).add(d.x, 0, d.z));
                }
            }
            if (mur) {
                etincelles(server);
                if (timer > 30) {   // la chaine s'enroule autour de la pierre
                    choc(server, boulet, 1);
                    special = 220;
                    lance(LASSE);
                    return;
                }
            }
        }
        if (timer < 94) return;
        special = 240;
        lance(LASSE);
    }

    /** Il ferme le poing : des barreaux sortent du sol autour de sa proie, une porte reste ouverte. Puis le boulet s'abat dessus. */
    private void cage(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < FERME) face(vers(foe.position()), 12);
        if (timer == 5) son(SoundEvents.CHAIN_PLACE, 2.4F, 0.5F);
        if (timer == FERME) {
            son(SoundEvents.IRON_GOLEM_ATTACK, 2, 0.6F);
            Vec3 p = sol(foe == null ? devant(5).add(0, 1, 0) : foe.position().add(0, 0.5, 0));
            BlockPos q = BlockPos.containing(p.x, p.y + 0.1, p.z);
            Cachots.enferme(server, q, IMPACT_CAGE - FERME + 4, random);
            cible = new Vec3(q.getX() + 0.5, p.y, q.getZ() + 0.5);
            face(vers(cible), 90);
            if (foe != null && plat(foe.position(), cible) < 0.75 && foe.getBbWidth() < 1) foe.teleportTo(cible.x, foe.getY(), cible.z);
        }
        if (timer < 16) {
            traine(server);
            depart = boulet;
            return;
        }
        if (timer < 24) {   // du sol a la volee
            boulet = depart.lerp(autour(chemin(CAGE, timer, 1), chemin(CAGE, timer, 2), chemin(CAGE, timer, 3)), doux((timer - 15) / 9.0));
            return;
        }
        ecrase(server, foe, 40, IMPACT_CAGE, 82);
        if (geste() != CAGE) cage = 300;
    }

    /** A la moitie de sa vie : il frappe le sol, rugit, et le fer du boulet rougit. */
    private void rage(ServerLevel server) {
        setDeltaMovement(getDeltaMovement().multiply(0.4, 1, 0.4));
        if (timer <= 52) suit(server, 0);
        else traine(server);
        if (timer == 20) {
            choc(server, boulet, 1.8F);
            for (LivingEntity e : ennemis(boulet, 3.4, 3)) touche(e, force(), ecart(e, boulet), 1.3, 0.6);
        }
        if (timer == ROUGIT) {
            entityData.set(BRAISE, true);
            sonBoulet(SoundEvents.FIRECHARGE_USE, 2.4F, 0.5F);
            sonBoulet(SoundEvents.LAVA_EXTINGUISH, 1.6F, 0.5F);
            server.sendParticles(ParticleTypes.FLAME, boulet.x, boulet.y, boulet.z, 70, 0.6, 0.6, 0.6, 0.14);
            server.sendParticles(ParticleTypes.LAVA, boulet.x, boulet.y, boulet.z, 24, 0.5, 0.4, 0.5, 0);
        }
        if (timer == 34) {
            son(SoundEvents.RAVAGER_ROAR, 3, 0.5F);
            if (desCachots) Cachots.rougit(server);
            for (LivingEntity e : ennemis(position(), 7, 4)) {
                e.setDeltaMovement(e.getDeltaMovement().add(ecart(e, position()).scale(1.1)).add(0, 0.3, 0));
                e.hurtMarked = true;
            }
        }
        if (timer < 68) return;
        special = 0;
        cage = 120;
        souffle(8);
    }

    // ------------------------------------------------------------------ les coups recus

    /** Il ne peut plus se garder : le boulet est plante, ou la tete lui tourne. */
    public boolean ouvert() { return geste() == LASSE || geste() == MASSUE && timer > IMPACT && timer < 52 || geste() == CAGE && timer > IMPACT_CAGE && timer < 72; }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (!ultime && (geste() == ARRIVE || geste() == RAGE || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_FIRE) || source.is(DamageTypes.IN_WALL))) return false;
        if (ouvert()) amount *= geste() == LASSE ? 1.9F : 1.5F;
        if (!ultime && !enBraise()) amount = Math.min(amount, Math.max(1, getHealth() - getMaxHealth() * 0.42F) * 1.6F);   // le fer rougit avant qu'il tombe
        boolean fait = super.hurt(source, amount);
        if (fait) {
            coupRecu += amount;
            if (level() instanceof ServerLevel server) server.sendParticles(ouvert() ? ParticleTypes.DAMAGE_INDICATOR : ParticleTypes.CRIT, getX(), getY() + 2.8, getZ(), ouvert() ? 12 : 6, 0.6, 0.8, 0.6, 0.2);
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        noPhysics = false;
        setNoGravity(false);
        prise = null;
        elanBoulet = Vec3.ZERO;
        Cachots.brise(server);
        son(SoundEvents.RAVAGER_DEATH, 3, 0.5F);
        if (desCachots) Cachots.tombe(server);
    }

    /** Il chancelle, tombe a genoux, puis de tout son long ; le fer refroidit. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (boulet != null) {
            traine(server);
            entityData.set(BOULET, boulet.toVector3f());
        }
        if (deathTime == 26) choc(server, position(), 0.7F);
        if (deathTime == 40) entityData.set(BRAISE, false);
        if (deathTime == 57) choc(server, devant(2), 1.4F);
        if (deathTime > 84 && deathTime % 2 == 0) server.sendParticles(ParticleTypes.LARGE_SMOKE, getX() + cap().x * 2, getY() + 0.8, getZ() + cap().z * 2, 10, 1.4, 0.4, 1.4, 0.02);
        if (deathTime < 112) return;
        server.sendParticles(ParticleTypes.POOF, getX() + cap().x * 2, getY() + 0.8, getZ() + cap().z * 2, 60, 1.6, 0.5, 1.6, 0.05);
        if (boulet != null) server.sendParticles(ParticleTypes.POOF, boulet.x, boulet.y, boulet.z, 24, 0.5, 0.5, 0.5, 0.05);
        son(SoundEvents.IRON_DOOR_CLOSE, 3, 0.5F);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        Vector3f b = entityData.get(BOULET);
        Vec3 ici = b.lengthSquared() == 0 ? autour(-95, 2.75, POSE) : new Vec3(b);
        laO = la == null ? ici : la;
        la = ici;
        double pas = position().subtract(xo, yo, zo).horizontalDistance();
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.approach(allure, (float) Mth.clamp(pas / 0.12, 0, 1.4), 0.12F);
        combatO = combat;
        combat = Mth.approach(combat, isAggressive() || geste != DEBOUT ? 1 : 0, 0.07F);
        rougeurO = rougeur;
        rougeur = Mth.approach(rougeur, braise ? 1 : 0, 0.05F);
    }

    /** Combien la terre tremble (client/QuakeShake). */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut, s = 0;
        int[] coups = switch (geste) { case ARRIVE -> new int[] {TOMBE_BOULET, TOMBE}; case MASSUE -> new int[] {IMPACT}; case CAGE -> new int[] {IMPACT_CAGE}; case RAGE -> new int[] {20}; default -> new int[0]; };
        for (int c : coups) if (t > c) s = Math.max(s, 0.6F * (1 - (t - c) / 13));
        if (deathTime > 56) s = Math.max(s, 0.5F * (1 - (deathTime + partialTick - 57) / 13));
        return s;
    }

    @Override public int getMaxHeadYRot() { return 50; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    /** Celui de la serrure n'est pas dans la sauvegarde : il faut remettre les clefs. */
    @Override public boolean shouldBeSaved() { return !desCachots && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** Son boulet vole loin de sa boite. */
    @Override public AABB getBoundingBoxForCulling() { return la == null ? getBoundingBox().inflate(6) : getBoundingBox().inflate(3).minmax(new AABB(la, la).inflate(2)); }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.CHAIN_STEP; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return ouvert() ? SoundEvents.RAVAGER_HURT : SoundEvents.ARMOR_EQUIP_NETHERITE.value(); }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.RAVAGER_DEATH; }

    @Override public float getVoicePitch() { return 0.6F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 1.6F; }

    @Override protected void playStepSound(BlockPos pos, BlockState state) {
        if (!(level() instanceof ServerLevel server) || geste() != DEBOUT) return;
        son(SoundEvents.RAVAGER_STEP, 1.1F, 0.6F);
        son(SoundEvents.ARMOR_EQUIP_IRON.value(), 0.8F, 0.6F);
        poussiere(server, position().add(0, POSE, 0), 6, 0.5);
    }

    @Override protected float nextStep() { return (int) moveDist + 1.3F; }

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
