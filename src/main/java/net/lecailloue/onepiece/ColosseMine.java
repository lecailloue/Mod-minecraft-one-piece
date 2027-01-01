package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.CoeurMine;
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
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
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
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Le colosse de la mine d'or : de la roche, des cristaux d'or, un coeur ardent, et une pioche plus haute que lui. Tant qu'il l'a, il fauche, il l'abat (et elle reste plantee), il fait jaillir des filons, il arrache et lance
 * des rochers. A la moitie de sa vie, il la laisse tomber, son coeur s'embrase : les poings, le rayon, la charge. Une pioche l'entame un peu mieux que le reste. Ses points faibles : sa pioche coincee, son coeur ouvert
 * pendant le rayon, et le mur ou il se cogne. Le modele, les gestes et le chemin de la pioche : tools/vege/minier.py, minier_gestes.py ; le dessin : client/ColosseMineRenderer.
 */
public class ColosseMine extends PathfinderMob implements Enemy {
    public static final int DEBOUT = 0, ARRIVE = 1, FAUCHE = 2, ABAT = 3, FILON = 4, ROC = 5, PIETINE = 6, RAGE = 7, MARTEAU = 8, POINGS = 9, COEUR = 10, CHARGE = 11, SONNE = 12, DORT = 13;
    private static final String[] NOMS = {"debout", "arrive", "fauche", "abat", "filon", "roc", "pietine", "rage", "marteau", "poings", "coeur", "charge", "sonne", "dort"};
    /** Une unite de l'atelier, en blocs. */
    public static final float ECHELLE = 0.074F;
    /** Les instants ou ses gestes portent (ceux de minier_gestes.py). */
    public static final int S_EVEILLE = 30, PLANTE_ARRIVE = 95, T_ARRIVE = 120, IMPACT = 33, PLANTE = 24, ARRACHE = 18, LANCE = 50, PIED = 18, LACHE = 16, TOMBE = 29, EMBRASE = 56, POINGS_JOINTS = 29, DROITE = 18, GAUCHE = 38, TIR = 44, TIR_FIN = 96,
            ELAN = 22, ECROULE = 74, T_MORT = 138;
    /** Ce que gagne un coup de pioche. */
    public static final float PIOCHE_BONUS = 1.25F;
    private static final double PORTEE = 26;
    private static final DustParticleOptions OR = new DustParticleOptions(new Vector3f(1F, 0.68F, 0.12F), 1.7F);
    /** Sa pioche est dans sa main. */
    private static final Quaternionf EN_MAIN = new Quaternionf(0, 0, 0, -1000);

    /** Numero d'ordre * 16 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(ColosseMine.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> BRAISE = SynchedEntityData.defineId(ColosseMine.class, EntityDataSerializers.BOOLEAN);
    /** Ou finit son rayon. */
    private static final EntityDataAccessor<Vector3f> BOUT = SynchedEntityData.defineId(ColosseMine.class, EntityDataSerializers.VECTOR3);
    /** Ou il etait, et de quel cote il regardait, quand il a lache sa pioche. */
    private static final EntityDataAccessor<Quaternionf> TERRE = SynchedEntityData.defineId(ColosseMine.class, EntityDataSerializers.QUATERNION);

    /** Les morceaux de coeur qu'on lui a rendus, un bit chacun (world/CoeurMine). */
    private static final EntityDataAccessor<Integer> MORCEAUX = SynchedEntityData.defineId(ColosseMine.class, EntityDataSerializers.INT);

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(false);
    private final Map<Integer, Integer> touches = new HashMap<>();
    /** Le milieu de sa caverne et sa taille, quand c'est la mine qui l'a reveille. */
    private Vec3 centre, cible;
    private double rayon = 18;
    private int timer, repos = 20, filon = 60, roc = 40, coeur = 60, charge = 100, ordre, bloque;
    private float montee;
    /** C'est celui qui dort dans la caverne : il n'est pas enregistre avec le monde, CoeurMine le remet a sa place. */
    public boolean deLaMine;
    private int seul;

    /** Cote client : le geste en cours et son debut, le chemin parcouru, l'ardeur de son coeur, le bout du rayon, et la pose qu'il quitte. */
    public int geste = DEBOUT, debut = -999;
    public boolean braise;
    public float combat, combatO, marche, marcheO, allure, allureO, ardeur, ardeurO;
    public Vec3 bout, boutO;
    public float[] affichee, quittee;

    public ColosseMine(EntityType<? extends ColosseMine> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 0);
        xpReward = 800;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 700).add(Attributes.ARMOR, 16).add(Attributes.ARMOR_TOUGHNESS, 8).add(Attributes.ATTACK_DAMAGE, 12).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0.25).add(Attributes.STEP_HEIGHT, 1.3).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(BRAISE, false);
        builder.define(BOUT, new Vector3f());
        builder.define(TERRE, EN_MAIN);
        builder.define(MORCEAUX, 0);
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

    /** Ou gisait le colosse quand il a lache sa pioche (x, y, z, et son cap dans w), ou null s'il la tient. */
    public Quaternionf aTerre() {
        Quaternionf q = entityData.get(TERRE);
        return q.w < -900 ? null : q;
    }

    public static String nom(int geste) { return NOMS[geste]; }

    // ------------------------------------------------------------------ le chemin de la pioche et des poings, lu avec le modele

    private static Map<String, Map<String, float[][]>> chemins;

    private static synchronized Map<String, Map<String, float[][]>> chemins() {
        if (chemins != null) return chemins;
        Map<String, Map<String, float[][]>> tout = new HashMap<>();
        try (var in = ColosseMine.class.getResourceAsStream("/assets/onepiecemod/maillages/minier.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (var g : o.entrySet()) for (var p : g.getValue().getAsJsonObject().entrySet()) {
                JsonArray a = p.getValue().getAsJsonArray();
                float[][] t = new float[a.size()][3];
                for (int i = 0; i < t.length; i++) for (int k = 0; k < 3; k++) t[i][k] = a.get(i).getAsJsonArray().get(k).getAsFloat();
                tout.computeIfAbsent(g.getKey(), c -> new HashMap<>()).put(p.getKey(), t);
            }
        } catch (IOException e) {
            throw new IllegalStateException("maillages/minier.json illisible", e);
        }
        return chemins = tout;
    }

    /** Ou est ce point de lui (la pointe de sa pioche, son poing...) a cet instant de ce geste. */
    private Vec3 point(int g, String quoi, float t) {
        float[][] l = chemins().get(NOMS[g]).get(quoi);
        int i = Mth.clamp((int) t, 0, l.length - 1), j = Math.min(i + 1, l.length - 1);
        float f = Mth.clamp(t - i, 0, 1), x = Mth.lerp(f, l[i][0], l[j][0]), y = Mth.lerp(f, l[i][1], l[j][1]), z = Mth.lerp(f, l[i][2], l[j][2]);
        Vec3 c = cap();
        return position().add(c.x * z + c.z * x, y, c.z * z - c.x * x);
    }

    // ------------------------------------------------------------------ sa vie

    /** La mine le reveille : il sort de son sommeil la ou il etait, et ne quitte pas sa caverne. */
    public void arrive(Vec3 milieu, double r) {
        centre = milieu;
        rayon = r;
        lance(ARRIVE);
    }

    /** Il dort la, tourne de ce cote, avec ces morceaux de son coeur dans la poitrine. */
    public void endort(Vec3 la, float yaw, int bits) {
        deLaMine = true;
        centre = la;
        moveTo(la.x, la.y, la.z, yaw, 0);
        yBodyRot = yBodyRotO = yHeadRot = yHeadRotO = yaw;
        entityData.set(MORCEAUX, bits);
        pose(DORT);
    }

    public int morceaux() { return entityData.get(MORCEAUX); }

    /** On vient de lui rendre un morceau : sa poitrine rougeoie. */
    public void coeur(int bits) {
        entityData.set(MORCEAUX, bits);
        if (!(level() instanceof ServerLevel server)) return;
        Vec3 c = poitrine();
        server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 30, 0.3, 0.3, 0.3, 0.06);
        server.sendParticles(ParticleTypes.LAVA, c.x, c.y, c.z, 6, 0.2, 0.2, 0.2, 0);
        son(SoundEvents.RESPAWN_ANCHOR_CHARGE, 2, 0.6F);
        son(SoundEvents.DEEPSLATE_PLACE, 2, 0.5F);
        son(SoundEvents.WARDEN_HEARTBEAT, 3, 0.7F);
    }

    private Vec3 poitrine() { return position().add(cap().scale(1.6)).add(0, 2.4, 0); }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (geste() != DORT || hand != InteractionHand.MAIN_HAND) return super.mobInteract(player, hand);
        if (level() instanceof ServerLevel server && deLaMine) CoeurMine.touche(server, this, player, player.getItemInHand(hand));
        return InteractionResult.sidedSuccess(level().isClientSide);
    }

    /** Plus personne dans la caverne : il se rendort la ou il etait. */
    private boolean partie(ServerLevel server) {
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(rayon + 22, 24, rayon + 22), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (seul < 240) {
            if (geste() == DEBOUT && (plat(position(), centre) > rayon + 14 || getY() < centre.y - 9)) {
                setTarget(null);
                teleportTo(centre.x, centre.y, centre.z);
                setDeltaMovement(Vec3.ZERO);
            }
            return false;
        }
        server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX(), getY() + 2, getZ(), 60, 1.2, 1.6, 1.2, 0.02);
        CoeurMine.rendort(server);
        discard();
        return true;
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
        if (g == FAUCHE || g == ABAT) son(SoundEvents.GRINDSTONE_USE, 1.2F, 0.5F);
        if (g == SONNE) son(SoundEvents.RAVAGER_STUNNED, 2.4F, 0.5F);
        if (g == CHARGE) son(SoundEvents.RAVAGER_ROAR, 2.6F, 0.55F);
    }

    /** Pour les essais et les photos : sa pioche deja par terre, son coeur deja ardent. */
    public void embrase() {
        entityData.set(BRAISE, true);
        if (aTerre() == null) entityData.set(TERRE, new Quaternionf((float) getX(), (float) getY(), (float) getZ(), getYRot()));
    }

    private void souffle(int ticks) {
        lance(DEBOUT);
        repos = enBraise() ? ticks * 2 / 3 : ticks;
    }

    private void son(SoundEvent s, float volume, float ton) { playSound(s, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private void sonA(Vec3 p, SoundEvent s, float volume, float ton) { level().playSound(null, p.x, p.y, p.z, s, SoundSource.HOSTILE, volume, ton * (0.94F + random.nextFloat() * 0.12F)); }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.distanceToSqr(centre == null ? position() : centre) < (rayon + 30) * (rayon + 30) && !(e instanceof ColosseMine) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    private Vec3 cap() { return Vec3.directionFromRotation(0, getYRot()); }

    private Vec3 devant(double d) { return position().add(cap().scale(d)); }

    private Vec3 milieu() { return centre == null ? position() : centre; }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * (enBraise() ? 1.15F : 1); }

    private static double plat(Vec3 a, Vec3 b) { return a.subtract(b).horizontalDistance(); }

    private void freine() { setDeltaMovement(getDeltaMovement().multiply(0.5, 1, 0.5)); }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(getHealth() / getMaxHealth());
        bar.setVisible(geste() != DORT);
        timer++;
        if (geste() == DORT) {
            setDeltaMovement(0, getDeltaMovement().y, 0);
            int bits = morceaux();
            if (bits != 0 && tickCount % 34 == 0) son(SoundEvents.WARDEN_HEARTBEAT, 0.8F + 0.4F * Integer.bitCount(bits), 0.6F);
            if (bits != 0 && tickCount % 6 == 0) {
                Vec3 c = poitrine();
                server.sendParticles(ParticleTypes.SMALL_FLAME, c.x, c.y, c.z, Integer.bitCount(bits), 0.25, 0.25, 0.25, 0.004);
            }
            if (tickCount % 50 == 0) server.sendParticles(OR, getX(), getY() + 3, getZ(), 4, 1.3, 1.2, 1.3, 0);
            return;
        }
        if (deLaMine && geste() != ARRIVE && partie(server)) return;
        if (repos > 0) repos--;
        if (filon > 0) filon--;
        if (roc > 0) roc--;
        if (coeur > 0) coeur--;
        if (charge > 0) charge--;
        if (tickCount % 10 == 0) choisit();
        for (EclatMine e : level().getEntitiesOfClass(EclatMine.class, getBoundingBox().inflate(1, 0, 1), EclatMine::dresse)) e.brise();   // il passe a travers ses propres cristaux
        LivingEntity foe = getTarget();
        switch (geste()) {
            case ARRIVE -> arrivee(server, foe);
            case FAUCHE -> fauche(server, foe);
            case ABAT -> abat(server, foe);
            case FILON -> filon(server, foe);
            case ROC -> roc(server, foe);
            case PIETINE -> pietine(server, foe);
            case RAGE -> rage(server);
            case MARTEAU -> marteau(server, foe);
            case POINGS -> poings(server, foe);
            case COEUR -> coeur(server, foe);
            case CHARGE -> charge(server, foe);
            case SONNE -> {
                freine();
                if (timer % 5 == 0) for (int i = 0; i < 3; i++) {
                    double a = tickCount * 0.3 + i * 2.09;
                    server.sendParticles(ParticleTypes.CRIT, getX() + cap().x * 1.4 + Math.cos(a), getY() + 5.2, getZ() + cap().z * 1.4 + Math.sin(a), 1, 0, 0, 0, 0);
                }
                if (timer >= 80) souffle(10);
            }
            default -> chasse(foe);
        }
        if (enBraise() && tickCount % 3 == 0) {
            Vec3 c = position().add(cap().scale(1.1)).add(0, 3.5, 0);
            server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 1, 0.25, 0.25, 0.25, 0.01);
            if (tickCount % 9 == 0) server.sendParticles(ParticleTypes.LAVA, c.x, c.y, c.z, 1, 0.2, 0.1, 0.2, 0);
        }
        if (!enBraise() && getHealth() < getMaxHealth() / 2 && geste() != ARRIVE && geste() != RAGE) lance(RAGE);
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        setAggressive(getTarget() != null);
        if (getTarget() instanceof Player && random.nextInt(6) != 0) return;
        level().getEntitiesOfClass(Player.class, new AABB(milieu(), milieu()).inflate(36, 18, 36), this::proie).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(this))).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    private void chasse(LivingEntity foe) {
        if (foe == null) return;
        getLookControl().setLookAt(foe, 12, 30);
        double d = plat(foe.position(), position()) - foe.getBbWidth() / 2, haut = foe.getY() - getY();
        boolean voit = hasLineOfSight(foe);
        if (repos == 0 && onGround()) {
            int des = random.nextInt(10);
            if (enBraise()) {
                if (coeur == 0 && d > 3.5 && d < 20 && voit) lance(COEUR);
                else if (charge == 0 && d > 5 && d < 24 && voit && Math.abs(haut) < 2.5) lance(CHARGE);
                else if (d < 4.8 && haut < 4) lance(des < 6 ? POINGS : MARTEAU);
                else if (d < 7 && haut < 4) lance(MARTEAU);
            } else if (d < 2.8 && haut < 4) lance(des < 4 ? PIETINE : des < 8 ? FAUCHE : ABAT);
            else if (d < 5.6 && haut < 4) lance(des < 6 ? FAUCHE : ABAT);
            else if (d < 8 && haut < 4 && des < 5) lance(ABAT);
            else if (filon == 0 && d < PORTEE) lance(FILON);
            else if (roc == 0 && d > 6 && d < PORTEE && voit) lance(ROC);
        }
        if (geste() != DEBOUT) return;
        if (d < 2.6) {
            getNavigation().stop();
            face(vers(foe.position()), 6);
        } else avance(foe);
    }

    /** Il va droit devant, lourdement ; s'il bute, il cherche un chemin. */
    private void avance(LivingEntity foe) {
        Vec3 but = foe.position();
        if (centre != null && plat(but, centre) > rayon) but = centre.add(but.subtract(centre).multiply(1, 0, 1).normalize().scale(rayon));
        bloque = horizontalCollision ? bloque + 2 : Math.max(0, bloque - 1);
        double vite = enBraise() ? 1.3 : 1;
        if (bloque > 16) {
            if (tickCount % 10 == 0) getNavigation().moveTo(but.x, but.y, but.z, vite);
            if (bloque > 60) {
                bloque = 0;
                lance(enBraise() ? MARTEAU : FILON);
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
        poussiere(server, s, (int) (80 * force), 1.2 * force);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RAW_GOLD_BLOCK.defaultBlockState()), s.x, s.y + 0.3, s.z, (int) (14 * force), 0.7, 0.2, 0.7, 0.2);
        server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, s.x, s.y + 0.3, s.z, (int) (10 * force), force, 0.1, force, 0.02);
        server.sendParticles(ParticleTypes.CRIT, s.x, s.y + 0.5, s.z, (int) (24 * force), 0.6, 0.3, 0.6, 0.7);
        if (enBraise()) server.sendParticles(ParticleTypes.FLAME, s.x, s.y + 0.3, s.z, (int) (36 * force), 0.6, 0.2, 0.6, 0.15);
        sonA(s, SoundEvents.GENERIC_EXPLODE.value(), 1.4F + force * 0.5F, 0.62F);
        sonA(s, SoundEvents.DEEPSLATE_BREAK, 2.4F, 0.5F);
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

    /** Un cercle d'or au sol : la ou ca va tomber. */
    private void annonce(ServerLevel server, Vec3 p, double r) {
        for (int i = 0, n = (int) (r * 8); i < n; i++) {
            double a = i * Mth.TWO_PI / n + timer * 0.05;
            server.sendParticles(OR, p.x + Math.cos(a) * r, p.y + 0.12, p.z + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
    }

    /** L'onde du choc : on saute, ou on la prend dans les jambes. */
    private void onde(ServerLevel server, Vec3 o, double r, float mal) {
        for (int i = 0, n = (int) (8 + r * 5); i < n; i++) {
            double a = i * Mth.TWO_PI / n;
            Vec3 p = sol(new Vec3(o.x + Math.cos(a) * r, o.y + 0.6, o.z + Math.sin(a) * r));
            if (Math.abs(p.y - o.y) > 1.6) continue;
            poussiere(server, p, 2, 0.15);
            if (enBraise()) server.sendParticles(ParticleTypes.FLAME, p.x, p.y + 0.2, p.z, 0, Math.cos(a) * 0.2, 0.08, Math.sin(a) * 0.2, 0.7);
            else server.sendParticles(OR, p.x, p.y + 0.25, p.z, 1, 0.1, 0.1, 0.1, 0);
        }
        for (LivingEntity e : ennemis(o, r + 0.6, 2)) {
            if (plat(e.position(), o) < r - 1.2 || !e.onGround() && level().noCollision(e, e.getBoundingBox().move(0, -0.15, 0)) || !encore(e, 99)) continue;
            touche(e, mal, ecart(e, o), 0.7, 0.45);
        }
    }

    /** Une gerbe de cristaux d'or sortira de ce sol, apres ce temps. */
    private void cristal(ServerLevel server, Vec3 p, int delai, float taille) { EclatMine.filon(server, this, sol(p.add(0, 0.6, 0)), delai, taille, force() * 0.85F); }

    // ------------------------------------------------------------------ ses gestes

    /** Son coeur s'allume, il se releve, leve sa pioche, et la plante : la caverne tremble. */
    private void arrivee(ServerLevel server, LivingEntity foe) {
        setDeltaMovement(0, getDeltaMovement().y, 0);
        if (timer == 6 || timer == 16 || timer == 24) son(SoundEvents.WARDEN_HEARTBEAT, 3, 0.7F);
        if (timer == S_EVEILLE) {
            Vec3 c = position().add(cap().scale(1.6)).add(0, 2.4, 0);
            server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 40, 0.3, 0.3, 0.3, 0.08);
            son(SoundEvents.FIRECHARGE_USE, 2, 0.5F);
            son(SoundEvents.BEACON_ACTIVATE, 2, 0.6F);
        }
        if (timer > 30 && timer < 74 && timer % 4 == 0) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), getX(), getY() + 3, getZ(), 16, 1.2, 1.6, 1.2, 0.05);
            son(SoundEvents.DEEPSLATE_STEP, 2, 0.5F);
        }
        if (timer == 78) {
            son(SoundEvents.RAVAGER_ROAR, 3.4F, 0.45F);
            if (deLaMine) CoeurMine.nomme(server);
        }
        if (timer == PLANTE_ARRIVE) {
            choc(server, devant(1.9), 1.8F);
            for (LivingEntity e : ennemis(position(), 5, 4)) touche(e, force() * 0.5F, ecart(e, position()), 1.4, 0.5);
        }
        if (foe != null && timer > 104) face(vers(foe.position()), 6);
        if (timer >= T_ARRIVE) souffle(4);
    }

    /** Sa pioche passe devant lui au ras du sol, de sa droite a sa gauche ; dans son dos, on ne craint rien. */
    private void fauche(ServerLevel server, LivingEntity foe) {
        if (foe != null && timer < 18) face(vers(foe.position()), 9);
        freine();
        if (timer > 5 && timer < 21 && timer % 2 == 0) for (int i = 0; i <= 18; i++) {
            Vec3 p = position().add(cap().yRot((i - 9) * 0.19F).scale(5.3));
            server.sendParticles(OR, p.x, sol(p.add(0, 1, 0)).y + 0.12, p.z, 1, 0, 0, 0, 0);
        }
        if (timer == 21) setDeltaMovement(getDeltaMovement().add(cap().scale(0.55)));
        if (timer == 22) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.35F);
        if (timer >= 21 && timer <= 29) {
            balaie(FAUCHE, force() * 1.2F, cap().yRot(1.2F), 1.5, 0.42);
            Vec3 f = point(FAUCHE, "fer", timer);
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, f.x, f.y, f.z, 1, 0.2, 0.2, 0.2, 0);
            if (f.y < getY() + 1.8) poussiere(server, sol(f), 10, 0.5);
        }
        if (timer >= 52) souffle(14);
    }

    /** Tout ce que le manche, le fer et la pointe traversent entre l'instant d'avant et celui-ci. */
    private void balaie(int g, float mal, Vec3 way, double push, double up) {
        List<LivingEntity> la = ennemis(position(), 8, 7);
        for (int s = 0; s < 3; s++) {
            float t = timer - 1 + s / 3F;
            Vec3 m = point(g, "manche", t), f = point(g, "fer", t), p = point(g, "pointe", t);
            for (LivingEntity e : la) {
                AABB b = e.getBoundingBox().inflate(0.9);
                boolean dedans = false;
                for (int i = 0; i <= 5 && !dedans; i++) dedans = b.contains(m.lerp(f, i / 5.0)) || b.contains(f.lerp(p, i / 5.0));
                if (dedans && encore(e, 99)) touche(e, mal, way, push, up);
            }
        }
    }

    /** De tout la-haut, il abat sa pioche : des cristaux courent droit devant, et elle reste coincee dans la pierre. */
    private void abat(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 25) face(vers(foe.position()), 9);
        Vec3 la = sol(devant(5).add(0, 1, 0));
        if (timer > 8 && timer < IMPACT && timer % 2 == 0) annonce(server, la, 2);
        if (timer == 28) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.35F);
        if (timer == IMPACT) {
            cible = la;
            choc(server, la, 1.7F);
            for (LivingEntity e : ennemis(la, 2.4, 2.8)) if (encore(e, 99)) touche(e, force() * 1.7F, ecart(e, position()), 1, 0.6);
            double y = la.y;
            for (int i = 0; i < 6; i++) {   // la veine qu'il a ouverte
                Vec3 p = sol(devant(7.4 + i * 2).add(0, y - getY() + 1, 0));
                if (!vide(level(), new Vec3(p.x, y + 1.2, p.z)) || Math.abs(p.y - y) > 2.5) break;
                y = p.y;
                cristal(server, p, 3 + i * 3, 0.7F + i * 0.09F);
            }
        }
        if (cible != null && timer > IMPACT && timer <= IMPACT + 8) onde(server, cible, 2 + (timer - IMPACT) * 0.5, force() * 0.6F);
        if (timer == 47 || timer == 62 || timer == 78) {   // il tire dessus
            son(SoundEvents.ANVIL_LAND, 0.9F, 0.5F);
            son(SoundEvents.RAVAGER_STEP, 1.8F, 0.5F);
            poussiere(server, sol(devant(4.6).add(0, 1, 0)), 26, 0.5);
        }
        if (timer >= 94) souffle(10);
    }

    /** Il plante son pommeau : la mine repond, et des filons jaillissent sous les pieds de ses proies. */
    private void filon(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 20) face(vers(foe.position()), 9);
        if (timer == 8) son(SoundEvents.AMETHYST_BLOCK_RESONATE, 3, 0.5F);
        if (timer == PLANTE) {
            choc(server, devant(1.9), 1);
            son(SoundEvents.AMETHYST_CLUSTER_BREAK, 3, 0.5F);
        }
        if (timer == PLANTE || timer == PLANTE + 10 || timer == PLANTE + 20) {
            int n = 0;
            for (LivingEntity e : ennemis(position(), PORTEE, 12)) {
                if (n++ >= 4) break;
                Vec3 p = e.position().add(e.getKnownMovement().multiply(7, 0, 7));
                cristal(server, vide(level(), p.add(0, 0.5, 0)) ? p : e.position(), 15, 1);
                double a = random.nextDouble() * Mth.TWO_PI;
                cristal(server, e.position().add(Math.cos(a) * 3.2, 0, Math.sin(a) * 3.2), 18, 0.75F);
            }
        }
        if (timer < 60) return;
        filon = 190;
        souffle(12);
    }

    /** Il plonge la main droite dans le sol, en arrache un rocher plein de pepites, et le lance. */
    private void roc(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < LANCE - 3) face(vers(foe.position()), 9);
        if (timer == 14 || timer == ARRACHE || timer == 23) {
            Vec3 p = sol(point(ROC, "main_d", timer).add(0, 1, 0));
            poussiere(server, p, 60, 0.7);
            sonA(p, SoundEvents.DEEPSLATE_BREAK, 2.6F, 0.5F);
        }
        if (timer > 24 && timer < 46 && timer % 3 == 0) poussiere(server, sol(position().add(cap().yRot(-0.8F).scale(2)).add(0, 1, 0)), 8, 0.5);
        if (timer == LANCE) {
            Vec3 de = point(ROC, "main_d", LANCE).add(cap().scale(1.2)).add(0, 0.2, 0), a = foe != null ? foe.position().add(foe.getKnownMovement().multiply(9, 0, 9)) : devant(12);
            EclatMine.rocher(server, this, de, a, force() * 1.35F);
            son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.35F);
            son(SoundEvents.RAVAGER_ATTACK, 2.4F, 0.5F);
        }
        if (timer < 72) return;
        roc = 130;
        souffle(12);
    }

    /** Un pied leve, et la terre tremble tout autour. */
    private void pietine(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 12) face(vers(foe.position()), 6);
        if (timer > 2 && timer < PIED && timer % 2 == 0) annonce(server, sol(position().add(0, 1, 0)), 3.4);
        if (timer == PIED) {
            cible = sol(devant(0.8).add(0, 1, 0));
            choc(server, cible, 1.4F);
            for (LivingEntity e : ennemis(position(), 3.4, 2.4)) if (encore(e, 99)) touche(e, force(), ecart(e, position()), 1.2, 0.55);
        }
        if (cible != null && timer > PIED && timer < PIED + 10) onde(server, cible, 3.4 + (timer - PIED) * 0.5, force() * 0.55F);
        if (timer >= 40) souffle(12);
    }

    /** A la moitie de sa vie : il chancelle, sa pioche lui echappe, il se ramasse sur son coeur, et il s'embrase. */
    private void rage(ServerLevel server) {
        freine();
        if (timer == 2) son(SoundEvents.RAVAGER_HURT, 3, 0.5F);
        if (timer == LACHE && aTerre() == null) entityData.set(TERRE, new Quaternionf((float) getX(), (float) getY(), (float) getZ(), getYRot()));
        if (timer == TOMBE) {
            Vec3 p = position().add(cap().scale(3.6)).add(cap().yRot(1.57F).scale(2.4));
            choc(server, p, 1);
            sonA(p, SoundEvents.ANVIL_LAND, 2, 0.45F);
        }
        Vec3 c = position().add(cap().scale(1.3)).add(0, 3.4, 0);
        if (timer > 32 && timer < EMBRASE) {
            for (int i = 0; i < 4; i++) {   // la lumiere rentre en lui
                Vec3 d = new Vec3(random.nextGaussian(), random.nextGaussian() * 0.6, random.nextGaussian()).normalize().scale(4);
                server.sendParticles(ParticleTypes.FLAME, c.x + d.x, c.y + d.y, c.z + d.z, 0, -d.x, -d.y, -d.z, 0.07);
            }
            if (timer % 7 == 0) son(SoundEvents.WARDEN_HEARTBEAT, 3, 0.6F + timer * 0.006F);
        }
        if (timer == EMBRASE) {
            if (deLaMine) CoeurMine.embrase(server);
            entityData.set(BRAISE, true);
            server.sendParticles(ParticleTypes.FLASH, c.x, c.y, c.z, 1, 0, 0, 0, 0);
            server.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 120, 0.5, 0.5, 0.5, 0.24);
            server.sendParticles(ParticleTypes.LAVA, c.x, c.y, c.z, 30, 0.8, 0.6, 0.8, 0);
            son(SoundEvents.RAVAGER_ROAR, 3.6F, 0.42F);
            son(SoundEvents.FIRECHARGE_USE, 3, 0.5F);
            for (LivingEntity e : ennemis(position(), 8, 5)) touche(e, force() * 0.4F, ecart(e, position()), 1.7, 0.5);
        }
        if (timer < 94) return;
        coeur = 40;
        charge = 90;
        souffle(6);
    }

    /** Les deux poings joints, et une couronne de cristaux tout autour. */
    private void marteau(ServerLevel server, LivingEntity foe) {
        freine();
        if (foe != null && timer < 23) face(vers(foe.position()), 10);
        Vec3 la = sol(devant(3.9).add(0, 1, 0));
        if (timer > 6 && timer < POINGS_JOINTS && timer % 2 == 0) annonce(server, la, 2.8);
        if (timer == 26) son(SoundEvents.PLAYER_ATTACK_SWEEP, 3, 0.4F);
        if (timer == POINGS_JOINTS) {
            cible = la;
            choc(server, la, 2);
            for (LivingEntity e : ennemis(la, 2.8, 3)) if (encore(e, 99)) touche(e, force() * 1.7F, ecart(e, position()), 1, 0.7);
            for (int i = 0; i < 7; i++) {
                double a = i * Mth.TWO_PI / 7 + random.nextDouble() * 0.5, r = 5 + random.nextDouble() * 2;
                Vec3 p = sol(la.add(Math.cos(a) * r, 1, Math.sin(a) * r));
                if (Math.abs(p.y - la.y) < 2.5 && plat(p, position()) > 3) cristal(server, p, 9 + random.nextInt(6), 0.7F + random.nextFloat() * 0.35F);
            }
        }
        if (cible != null && timer > POINGS_JOINTS && timer < POINGS_JOINTS + 12) onde(server, cible, 2.6 + (timer - POINGS_JOINTS) * 0.5, force() * 0.6F);
        if (timer >= 60) souffle(14);
    }

    /** La droite, puis la gauche, en avancant. */
    private void poings(ServerLevel server, LivingEntity foe) {
        freine();
        boolean deux = timer > 23;
        int impact = deux ? GAUCHE : DROITE;
        if (foe != null && (timer < 14 || timer > 23 && timer < 34)) face(vers(foe.position()), 11);
        if (timer == DROITE - 3 || timer == GAUCHE - 3) {
            setDeltaMovement(getDeltaMovement().add(cap().scale(0.75)));
            son(SoundEvents.PLAYER_ATTACK_SWEEP, 2.6F, 0.45F);
        }
        if (timer == impact) {
            touches.clear();
            Vec3 p = point(POINGS, deux ? "main_g" : "main_d", timer);
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, p.x, p.y, p.z, 3, 0.5, 0.4, 0.5, 0);
            server.sendParticles(ParticleTypes.FLAME, p.x, p.y, p.z, 16, 0.4, 0.4, 0.4, 0.08);
            son(SoundEvents.IRON_GOLEM_ATTACK, 2.6F, 0.5F);
            for (LivingEntity e : ennemis(devant(3.2), 2.6, 4)) if (encore(e, 99)) touche(e, force() * (deux ? 1.35F : 1.1F), cap(), deux ? 1.5 : 0.6, deux ? 0.5 : 0.25);
        }
        if (timer >= 56) souffle(10);
    }

    /** Il ouvre les bras, et son coeur crache un rayon qui suit lentement sa proie. Un pilier ou un cristal l'arretent. */
    private void coeur(ServerLevel server, LivingEntity foe) {
        freine();
        Vec3 de = point(COEUR, "coeur", timer);
        if (foe != null) face(vers(foe.position()), timer < 36 ? 8 : timer < TIR_FIN ? 1.9F : 0);
        if (timer < TIR) {
            for (int i = 0; i < 5; i++) {
                Vec3 d = new Vec3(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).normalize().scale(3.4);
                server.sendParticles(ParticleTypes.FLAME, de.x + d.x, de.y + d.y, de.z + d.z, 0, -d.x, -d.y, -d.z, 0.08);
            }
            if (timer % 9 == 0) son(SoundEvents.WARDEN_HEARTBEAT, 3, 0.7F + timer * 0.012F);
            if (timer == 30) son(SoundEvents.WARDEN_SONIC_CHARGE, 2, 0.8F);
            montee = foe == null ? 0 : pente(de, foe);
        }
        if (timer >= TIR && timer < TIR_FIN) {
            if (timer == TIR) {
                son(SoundEvents.FIRECHARGE_USE, 3, 0.5F);
                son(SoundEvents.BLAZE_SHOOT, 3, 0.5F);
            }
            if (timer % 6 == 0) son(SoundEvents.BLAZE_BURN, 3, 0.6F);
            if (foe != null) montee = Mth.approach(montee, pente(de, foe), 1.6F);
            Vec3 sens = Vec3.directionFromRotation(montee, getYRot()), fin = de.add(sens.scale(24));
            BlockHitResult mur = level().clip(new ClipContext(de, fin, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (mur.getType() != HitResult.Type.MISS) fin = mur.getLocation();
            for (EclatMine e : level().getEntitiesOfClass(EclatMine.class, new AABB(de, fin).inflate(1), EclatMine::dresse)) {
                var la = e.getBoundingBox().inflate(0.15).clip(de, fin);
                if (la.isEmpty()) continue;
                fin = la.get();
                e.chauffe();
            }
            entityData.set(BOUT, fin.toVector3f());
            server.sendParticles(ParticleTypes.LAVA, fin.x, fin.y, fin.z, 2, 0.1, 0.1, 0.1, 0);
            server.sendParticles(ParticleTypes.FLAME, fin.x, fin.y, fin.z, 6, 0.2, 0.2, 0.2, 0.08);
            for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(de, fin).inflate(1.5), this::ennemi)) {
                if (!e.getBoundingBox().inflate(0.5).clip(de, fin).isPresent() && !e.getBoundingBox().inflate(0.5).contains(de) || !encore(e, 8)) continue;
                touche(e, force() * 0.5F, sens, 0.35, 0.08);
                e.igniteForSeconds(3);
            }
        }
        if (timer < 110) return;
        coeur = 210;
        souffle(16);
    }

    private static float pente(Vec3 de, LivingEntity e) {
        Vec3 d = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(de);
        return (float) Mth.clamp(-Mth.atan2(d.y, d.horizontalDistance()) * Mth.RAD_TO_DEG, -35, 50);
    }

    /** A quatre pattes, droit devant lui. S'il trouve un mur avant sa proie, il en voit des chandelles, et le plafond lui tombe dessus. */
    private void charge(ServerLevel server, LivingEntity foe) {
        if (timer < ELAN) {
            freine();
            if (foe != null && timer < 17) face(vers(foe.position()), 10);
            if (timer > 5 && timer % 2 == 0) for (int i = 3; i < 20; i++) for (int s = -1; s <= 1; s += 2) {
                Vec3 p = devant(i).add(cap().yRot(1.57F).scale(s * 1.7));
                if (!vide(level(), p.add(0, 1.2, 0))) continue;
                server.sendParticles(OR, p.x, sol(p.add(0, 1, 0)).y + 0.12, p.z, 1, 0, 0, 0, 0);
            }
            if (timer == 12 || timer == 18) poussiere(server, position(), 30, 1);
            return;
        }
        if (foe != null && plat(foe.position(), position()) > 4) face(vers(foe.position()), 1.1F);
        double vite = Math.min(0.66, 0.2 + (timer - ELAN) * 0.07);
        setDeltaMovement(cap().x * vite, Math.min(0, getDeltaMovement().y), cap().z * vite);
        if ((timer - ELAN) % 7 == 0) {
            son(SoundEvents.RAVAGER_STEP, 2.6F, 0.45F);
            son(SoundEvents.DEEPSLATE_BREAK, 1.8F, 0.5F);
            poussiere(server, position(), 40, 1.1);
        }
        for (LivingEntity e : ennemis(devant(1.2), 2, 3.4)) if (encore(e, 30)) touche(e, force() * 1.5F, cap().add(ecart(e, position()).scale(0.5)), 1.7, 0.75);
        boolean mur = horizontalCollision && timer > ELAN + 5;
        if (mur) {
            Vec3 p = devant(1.6).add(0, 2.5, 0);
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), p.x, p.y, p.z, 120, 1, 1.4, 1, 0.2);
            sonA(p, SoundEvents.GENERIC_EXPLODE.value(), 2.4F, 0.55F);
            setDeltaMovement(cap().scale(-0.35).add(0, 0.2, 0));
            for (int i = 0; i < 6; i++) {
                double a = random.nextDouble() * Mth.TWO_PI, r = 2.5 + random.nextDouble() * 5;
                EclatMine.chute(server, this, position().add(Math.cos(a) * r, 0, Math.sin(a) * r), 8 + i * 4, force() * 0.8F);
            }
            charge = 200;
            lance(SONNE);
        } else if (timer > ELAN + 46 || centre != null && plat(position(), centre) > rayon + 6) {
            charge = 170;
            souffle(18);
        }
    }

    // ------------------------------------------------------------------ les coups recus

    /** Il ne peut plus se garder : sa pioche est coincee, son coeur est grand ouvert, ou il voit des chandelles. */
    public boolean ouvert() { return geste() == SONNE || geste() == ABAT && timer > IMPACT && timer < 80 || geste() == COEUR && timer > 36 && timer < 104 || geste() == MARTEAU && timer > POINGS_JOINTS && timer < 46; }

    /** Le coup vient d'une pioche. */
    private static boolean pioche(DamageSource source) {
        if (!(source.getDirectEntity() instanceof LivingEntity e)) return false;
        ItemStack s = e.getMainHandItem();
        return s.is(ItemTags.PICKAXES) || s.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.PICKAXE_DIG);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        Entity from = source.getEntity();
        boolean ultime = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY), pic = pioche(source);
        if (!ultime && (geste() == DORT || geste() == ARRIVE || geste() == RAGE || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_FIRE) || source.is(DamageTypes.IN_WALL))) return false;
        if (pic) amount *= PIOCHE_BONUS;
        if (ouvert()) amount *= geste() == SONNE ? 1.9F : 1.5F;
        if (!ultime && !enBraise()) amount = Math.min(amount, Math.max(1, getHealth() - getMaxHealth() * 0.42F) * 1.6F);   // son coeur s'embrase avant qu'il tombe
        boolean fait = super.hurt(source, amount);
        if (fait && level() instanceof ServerLevel server) {
            Vec3 p = from == null ? position().add(0, 3, 0) : position().add(from.getEyePosition().subtract(position()).multiply(1, 0, 1).normalize().scale(1.5)).add(0, Mth.clamp(from.getEyeY() - getY(), 0.8, 5.5), 0);
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), p.x, p.y, p.z, pic ? 26 : 8, 0.3, 0.3, 0.3, 0.1);
            if (pic) {   // des eclats, des pepites, et le son du fer sur la pierre
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RAW_GOLD_BLOCK.defaultBlockState()), p.x, p.y, p.z, 10, 0.25, 0.25, 0.25, 0.12);
                server.sendParticles(ParticleTypes.CRIT, p.x, p.y, p.z, 12, 0.2, 0.2, 0.2, 0.4);
                sonA(p, SoundEvents.DEEPSLATE_BREAK, 1.6F, 0.9F);
                sonA(p, SoundEvents.ANVIL_LAND, 0.35F, 1.7F);
            }
            if (ouvert()) server.sendParticles(ParticleTypes.DAMAGE_INDICATOR, p.x, p.y, p.z, 8, 0.4, 0.4, 0.4, 0.2);
            if (getTarget() == null && from instanceof LivingEntity f && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel)) return;
        bar.setProgress(0);
        son(SoundEvents.RAVAGER_DEATH, 3.4F, 0.42F);
        if (deLaMine) CoeurMine.tombe((ServerLevel) level());
    }

    /** Il tombe a genoux, s'affaisse, son coeur s'eteint, et il s'ecroule en tas de pierres. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime == 30) choc(server, position(), 1);
        if (deathTime == 52) entityData.set(BRAISE, false);
        if (deathTime == 64) choc(server, devant(1.6), 1.2F);
        if (deathTime >= ECROULE && deathTime < ECROULE + 22 && deathTime % 2 == 0) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), getX() + cap().x, getY() + 1.6, getZ() + cap().z, 40, 1.4, 1, 1.4, 0.1);
            son(SoundEvents.DEEPSLATE_BREAK, 2.4F, 0.5F + random.nextFloat() * 0.3F);
        }
        if (deathTime == ECROULE + 12) choc(server, devant(0.8), 1.6F);
        if (deathTime > 116 && deathTime % 2 == 0) server.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX() + cap().x, getY() + 0.4, getZ() + cap().z, 6, 1.6, 0.2, 1.6, 0.01);
        if (deathTime < T_MORT) return;
        server.sendParticles(ParticleTypes.POOF, getX() + cap().x, getY() + 0.5, getZ() + cap().z, 60, 1.8, 0.3, 1.8, 0.04);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        Vector3f b = entityData.get(BOUT);
        boutO = bout == null || geste != COEUR || tickCount - debut < TIR + 2 ? new Vec3(b) : bout;
        bout = new Vec3(b);
        double pas = position().subtract(xo, yo, zo).horizontalDistance();
        marcheO = marche;
        marche += (float) pas;
        allureO = allure;
        allure = Mth.approach(allure, geste == DEBOUT ? (float) Mth.clamp(pas / 0.09, 0, 1) : 0, 0.12F);
        combatO = combat;
        combat = Mth.approach(combat, isAggressive() || geste != DEBOUT ? 1 : 0, 0.06F);
        ardeurO = ardeur;
        ardeur = Mth.approach(ardeur, braise ? 1 : 0, braise ? 0.12F : 0.05F);
    }

    /** Combien la terre tremble (client/QuakeShake). */
    public float secousse(float partialTick) {
        float t = tickCount + partialTick - debut, s = 0;
        int[] coups = switch (geste) { case ARRIVE -> new int[] {PLANTE_ARRIVE}; case ABAT -> new int[] {IMPACT}; case FILON -> new int[] {PLANTE}; case PIETINE -> new int[] {PIED}; case RAGE -> new int[] {TOMBE, EMBRASE}; case MARTEAU -> new int[] {POINGS_JOINTS}; case SONNE -> new int[] {0}; default -> new int[0]; };
        for (int c : coups) if (t > c) s = Math.max(s, 0.6F * (1 - (t - c) / 14));
        if (geste == CHARGE && t > ELAN) s = Math.max(s, 0.16F);
        if (geste == COEUR && t > TIR && t < TIR_FIN) s = Math.max(s, 0.10F);
        if (deathTime > ECROULE) s = Math.max(s, 0.5F * (1 - (deathTime + partialTick - ECROULE) / 24));
        return s;
    }

    @Override public int getMaxHeadYRot() { return 50; }

    @Override public boolean isPushable() { return false; }

    @Override public boolean shouldBeSaved() { return !deLaMine && super.shouldBeSaved(); }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean fireImmune() { return true; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("Dort", geste() == DORT);
        if (enBraise()) tag.putBoolean("Braise", true);
        if (centre != null) {
            tag.putDouble("CX", centre.x);
            tag.putDouble("CY", centre.y);
            tag.putDouble("CZ", centre.z);
            tag.putDouble("Rayon", rayon);
        }
        Quaternionf q = aTerre();
        if (q == null) return;
        tag.putFloat("PX", q.x);
        tag.putFloat("PY", q.y);
        tag.putFloat("PZ", q.z);
        tag.putFloat("PW", q.w);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.getBoolean("Dort")) pose(DORT);
        entityData.set(BRAISE, tag.getBoolean("Braise"));
        if (tag.contains("Rayon")) {
            centre = new Vec3(tag.getDouble("CX"), tag.getDouble("CY"), tag.getDouble("CZ"));
            rayon = tag.getDouble("Rayon");
        }
        if (tag.contains("PW")) entityData.set(TERRE, new Quaternionf(tag.getFloat("PX"), tag.getFloat("PY"), tag.getFloat("PZ"), tag.getFloat("PW")));
    }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL && geste() != DORT) discard();
        else noActionTime = 0;
    }

    /** Sa pioche et son rayon vont plus loin que sa boite. */
    @Override
    public AABB getBoundingBoxForCulling() {
        AABB b = getBoundingBox().inflate(5);
        Quaternionf q = aTerre();
        if (q != null) b = b.minmax(new AABB(q.x, q.y, q.z, q.x, q.y, q.z).inflate(8));
        return geste == COEUR && bout != null ? b.minmax(new AABB(bout, bout)) : b;
    }

    @Override protected SoundEvent getAmbientSound() { return geste() == DORT ? null : SoundEvents.DEEPSLATE_STEP; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return ouvert() ? SoundEvents.RAVAGER_HURT : SoundEvents.DEEPSLATE_HIT; }

    @Override protected SoundEvent getDeathSound() { return SoundEvents.RAVAGER_DEATH; }

    @Override public float getVoicePitch() { return 0.5F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 2; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (!(level() instanceof ServerLevel server) || geste() != DEBOUT) return;
        son(SoundEvents.RAVAGER_STEP, 1.8F, 0.45F);
        son(SoundEvents.DEEPSLATE_STEP, 1.4F, 0.5F);
        poussiere(server, position(), 12, 0.8);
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
