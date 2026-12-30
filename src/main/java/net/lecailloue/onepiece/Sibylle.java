package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.Sibylles;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;

/**
 * La Sibylle engloutie : une prophetesse noyee, qui flotte au-dessus de l'eau de sa crypte. Le trepied rallume l'appelle (world/Sibylles).
 * Cinq attaques : les larmes, trois orbes qui suivent leur proie ; la vague, qui court au ras de l'eau, il faut etre au sec sur les gradins ; le regard, un rayon lent qu'un mur arrete, et qui la laisse
 * sans force ; les geysers, sous un cercle de bulles ; et quand sa vie est a moitie, elle ouvre l'autre oeil et plonge pour ressortir ailleurs. Le modele et les gestes : tools/vege/sibylle.py, client/SibylleRenderer.
 */
public class Sibylle extends PathfinderMob implements Enemy {
    public static final int VEILLE = 0, EMERGE = 1, LARMES = 2, VAGUE = 3, REGARD = 4, GEYSERS = 5, PLONGE = 6, LASSE = 7;
    /** La duree des gestes, en ticks (ceux de sibylle.py). */
    public static final int T_EMERGE = 104, T_LARMES = 60, T_VAGUE = 54, T_REGARD = 88, T_GEYSERS = 74, T_PLONGE = 62, T_LASSE = 66, T_MORT = 76;
    /** Le rayon part et s'arrete a ces ticks du geste. */
    public static final int RAYON_DE = 16, RAYON_A = 76;
    /** Au-dessus de l'eau : le bas de sa traine. En dessous : assez pour disparaitre. */
    private static final double HAUT = 0.9, FOND = -7.2;

    /** Numero d'ordre * 8 + geste : tout changement lance le geste. */
    private static final EntityDataAccessor<Integer> GESTE = SynchedEntityData.defineId(Sibylle.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> COLERE = SynchedEntityData.defineId(Sibylle.class, EntityDataSerializers.BOOLEAN);
    /** Ou finit son rayon. */
    private static final EntityDataAccessor<Vector3f> VISEE = SynchedEntityData.defineId(Sibylle.class, EntityDataSerializers.VECTOR3);

    private static final DustParticleOptions LUMIERE = new DustParticleOptions(new Vector3f(0.29F, 0.89F, 0.83F), 1.5F), FIN = new DustParticleOptions(new Vector3f(0.55F, 1F, 0.95F), 0.9F);

    /** Une larme de lumiere en vol. */
    private static final class Larme {
        Vec3 p, v;
        int vie;
        LivingEntity proie;
    }

    private record Geyser(Vec3 ici, int ne) {}

    private final ServerBossEvent bar = (ServerBossEvent) new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10).setDarkenScreen(true).setCreateWorldFog(true);
    private final List<Larme> larmes = new ArrayList<>();
    private final List<Geyser> geysers = new ArrayList<>();
    private final Set<Integer> touches = new HashSet<>();
    /** Celle de la crypte (et non une Sibylle sortie d'un oeuf) : sa chute et son depart comptent. */
    public boolean duTemple;
    private Vec3 centre;
    private double rayon = 9;
    private int timer, repos = 20, vague = 60, regard = 100, geyser = 140, plonge = 60, seul, ordre;
    private Vec3 vise = Vec3.ZERO, but;

    /** Cote client : le geste en cours, son debut ; ce que la robe retient du mouvement ; le bout du rayon. */
    public int geste = VEILLE, debut = -999;
    public float traine, traineO, derive, deriveO;
    public Vec3 bout = Vec3.ZERO, boutO = Vec3.ZERO;

    public Sibylle(EntityType<? extends Sibylle> type, Level level) {
        super(type, level);
        setPersistenceRequired();
        setNoGravity(true);
        noPhysics = true;
        xpReward = 400;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, 420).add(Attributes.ARMOR, 6).add(Attributes.ATTACK_DAMAGE, 8).add(Attributes.KNOCKBACK_RESISTANCE, 1).add(Attributes.FOLLOW_RANGE, 40);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(GESTE, 0);
        builder.define(COLERE, false);
        builder.define(VISEE, new Vector3f());
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!GESTE.equals(key) || !level().isClientSide) return;
        geste = entityData.get(GESTE) & 7;
        debut = tickCount;
        bout = boutO = Vec3.ZERO;
    }

    public int geste() { return entityData.get(GESTE) & 7; }

    public boolean colere() { return entityData.get(COLERE); }

    /** Elle monte de l'eau, au milieu de sa salle. eau : le niveau ou l'on marche, les pieds dans l'eau. */
    public void appelle(Vec3 milieu, double r, float cap) {
        duTemple = true;
        centre = milieu;
        rayon = r;
        moveTo(milieu.x, milieu.y + FOND, milieu.z, cap, 0);
        yBodyRot = yHeadRot = cap;
        lance(EMERGE);
    }

    /** Lance un geste (aussi appele par les essais). */
    public void lance(int g) {
        entityData.set(GESTE, ++ordre * 8 + g);
        timer = 0;
        touches.clear();
        if (g == REGARD) vise = position().add(Vec3.directionFromRotation(0, getYRot()).scale(5));
        if (g == LARMES || g == GEYSERS) playSound(SoundEvents.ELDER_GUARDIAN_AMBIENT, 3, 0.7F);
        if (g == VAGUE) playSound(SoundEvents.CONDUIT_AMBIENT, 3, 0.6F);
        if (g == LASSE) playSound(SoundEvents.ELDER_GUARDIAN_HURT, 3, 0.6F);
    }

    private void souffle(int ticks) {
        lance(VEILLE);
        repos = ticks;
        but = null;
    }

    /** Le niveau ou l'on marche, les pieds dans l'eau ; le client ne connait que l'eau de la crypte, ou la hauteur ou elle flotte. */
    public double eau() { return centre != null ? centre.y : level().isClientSide && Math.abs(getY() - Sibylles.plan().centre().getY()) < 4 && level().dimension() == net.lecailloue.onepiece.world.Travel.GRAND_LINE ? Sibylles.plan().centre().getY() : getY() - HAUT; }

    private float vers(Vec3 at) { return (float) (Mth.atan2(getX() - at.x, at.z - getZ()) * Mth.RAD_TO_DEG); }

    private boolean proie(LivingEntity e) {
        return e != null && e != this && e.isAlive() && e.level() == level() && e.position().distanceToSqr(centre) < 34 * 34 && !(e instanceof Sibylle) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    private boolean ennemi(LivingEntity e) { return proie(e) && (e == getTarget() || e == getLastHurtByMob() || e instanceof Player || e instanceof net.minecraft.world.entity.OwnableEntity o && o.getOwner() instanceof Player); }

    private List<LivingEntity> ennemis(AABB la) { return level().getEntitiesOfClass(LivingEntity.class, la, this::ennemi); }

    private void face(float yaw, float vite) {
        setYRot(Mth.approachDegrees(getYRot(), yaw, vite));
        yBodyRot = yHeadRot = getYRot();
    }

    /** Elle ne marche pas : elle glisse, sans que rien ne l'arrete. */
    @Override public void travel(Vec3 way) {}

    private void glisse(double x, double z, double haut, double vite, double monte) {
        double dx = x - getX(), dz = z - getZ(), d = Math.sqrt(dx * dx + dz * dz), k = d < 1e-4 ? 0 : Math.min(vite, d * 0.12) / d;
        setPos(getX() + dx * k, getY() + Mth.clamp(eau() + haut - getY(), -monte, monte), getZ() + dz * k);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel server)) return;
        if (centre == null) centre = position().subtract(0, HAUT, 0);   // celle d'un oeuf reste ou elle est nee
        setDeltaMovement(Vec3.ZERO);
        bar.setProgress(getHealth() / getMaxHealth());
        timer++;
        if (repos > 0) repos--;
        if (vague > 0) vague--;
        if (regard > 0) regard--;
        if (geyser > 0) geyser--;
        if (plonge > 0) plonge--;
        volent(server);
        jaillissent(server);
        if (tickCount % 10 == 0) choisit();
        if (partie(server)) return;
        LivingEntity foe = getTarget();
        if (foe != null && geste() != LASSE) getLookControl().setLookAt(foe, 10, 30);
        switch (geste()) {
            case EMERGE -> emerge(server, foe);
            case LARMES -> larmes(foe);
            case VAGUE -> vague(server, foe);
            case REGARD -> regard(server, foe);
            case GEYSERS -> geysers(server, foe);
            case PLONGE -> plonge(server, foe);
            case LASSE -> {
                glisse(getX(), getZ(), HAUT - 0.8, 0, 0.05);
                if (timer % 8 == 0) server.sendParticles(ParticleTypes.DRIPPING_WATER, getX(), getY() + 4, getZ(), 12, 0.8, 1, 0.8, 0);
                if (timer >= T_LASSE) souffle(14);
            }
            default -> veille(foe);
        }
        if (!colere() && getHealth() < getMaxHealth() / 2) {
            entityData.set(COLERE, true);
            plonge = 20;
            playSound(SoundEvents.ELDER_GUARDIAN_CURSE, 3, 0.7F);
            playSound(SoundEvents.CONDUIT_ATTACK_TARGET, 3, 0.5F);
            server.sendParticles(ParticleTypes.GLOW, getX(), getY() + 4.8, getZ(), 80, 0.6, 0.6, 0.6, 0.4);
        }
    }

    /** Plus personne dans la salle : elle redescend, et le trepied s'eteint. */
    private boolean partie(ServerLevel server) {
        seul = level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(30), Player::isAlive).isEmpty() ? seul + 1 : 0;
        if (!duTemple || seul < 200) return false;
        Sibylles.dort(server);
        discard();
        return true;
    }

    private void choisit() {
        if (!proie(getTarget())) setTarget(null);
        if (getTarget() instanceof Player) return;
        level().getEntitiesOfClass(Player.class, new AABB(centre, centre).inflate(26, 14, 26), this::proie).stream().min(Comparator.comparingDouble(this::distanceToSqr)).ifPresent(this::setTarget);
        if (getTarget() == null && proie(getLastHurtByMob())) setTarget(getLastHurtByMob());
    }

    // ------------------------------------------------------------------ les gestes

    private void emerge(ServerLevel server, LivingEntity foe) {
        if (timer > 10) setPos(getX(), eau() + Mth.lerp(doux((timer - 10) / 66.0), FOND, HAUT), getZ());
        if (foe != null && timer > 60) face(vers(foe.position()), 4);
        if (timer % 3 == 0 && timer < 80) {
            double r = 1 + timer * 0.03;
            server.sendParticles(ParticleTypes.SPLASH, getX(), eau() + 0.95, getZ(), 40, r, 0.05, r, 0.2);
            server.sendParticles(ParticleTypes.BUBBLE_POP, getX(), eau() + 1, getZ(), 14, r, 0.1, r, 0.04);
            server.sendParticles(ParticleTypes.GLOW, getX(), eau() + 1.4, getZ(), 6, r, 0.5, r, 0.1);
        }
        if (timer == 12) playSound(SoundEvents.CONDUIT_ACTIVATE, 3, 0.5F);
        if (timer == 30) playSound(SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 2, 0.5F);
        if (timer == 78) {
            playSound(SoundEvents.ELDER_GUARDIAN_CURSE, 2.4F, 0.8F);
            anneau(server, 3);
        }
        if (timer >= T_EMERGE) souffle(12);
    }

    private static double doux(double f) {
        f = Mth.clamp(f, 0, 1);
        return f * f * (3 - 2 * f);
    }

    /** Elle tourne autour de sa proie, sans s'eloigner du milieu, et choisit. */
    private void veille(LivingEntity foe) {
        if (foe == null) {
            glisse(centre.x, centre.z, HAUT, 0.1, 0.06);
            return;
        }
        face(vers(foe.position()), 6);
        double loin = foe.position().subtract(position()).horizontalDistance();
        if (but == null || timer % 40 == 0) {
            double a = Math.atan2(getZ() - foe.getZ(), getX() - foe.getX()) + (random.nextBoolean() ? 0.7 : -0.7);
            but = dansLaSalle(foe.position().add(Math.cos(a) * 6, 0, Math.sin(a) * 6));
        }
        glisse(but.x, but.z, HAUT, colere() ? 0.22 : 0.16, 0.06);
        if (repos > 0) return;
        if (colere() && plonge == 0) lance(PLONGE);
        else if (loin < 9 && vague == 0) lance(VAGUE);
        else if (regard == 0 && loin > 3) lance(REGARD);
        else if (geyser == 0) lance(GEYSERS);
        else lance(LARMES);
    }

    private Vec3 dansLaSalle(Vec3 p) {
        Vec3 d = p.subtract(centre).multiply(1, 0, 1);
        double r = Math.min(d.length(), rayon - 4);
        return centre.add(d.lengthSqr() < 1e-6 ? Vec3.ZERO : d.normalize().scale(r));
    }

    private float force() { return (float) getAttributeValue(Attributes.ATTACK_DAMAGE); }

    private void touche(LivingEntity e, float mal, Vec3 way, double push, double up) {
        e.invulnerableTime = 0;
        if (!e.hurt(damageSources().indirectMagic(this, this), mal)) return;
        double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(e.getDeltaMovement().add(way.x * push * held, up * held, way.z * push * held));
        e.hurtMarked = true;
    }

    /** L'orbe entre ses mains, dans le monde. */
    private Vec3 orbe() { return position().add(Vec3.directionFromRotation(0, getYRot()).scale(0.9)).add(0, 4.3, 0); }

    /** Son oeil. */
    public Vec3 oeil() { return position().add(Vec3.directionFromRotation(0, getYRot()).scale(0.4)).add(0, 5.03, 0); }

    /** Trois larmes (six en colere) quittent l'orbe, une par une. */
    private void larmes(LivingEntity foe) {
        glisse(getX(), getZ(), HAUT, 0, 0.06);
        if (foe != null) face(vers(foe.position()), 7);
        if (foe != null && (timer == 14 || timer == 23 || timer == 32)) for (int i = 0; i < (colere() ? 2 : 1); i++) {
            Larme l = new Larme();
            l.p = orbe();
            l.v = foe.getEyePosition().subtract(l.p).normalize().yRot((colere() ? i * 1.2F - 0.6F : (timer - 23) * 0.05F)).add(0, 0.25, 0).normalize().scale(0.34);
            l.proie = foe;
            larmes.add(l);
            playSound(SoundEvents.TRIDENT_RIPTIDE_1.value(), 1.4F, 1.6F);
            playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 2, 0.7F);
        }
        if (timer >= T_LARMES) souffle(colere() ? 14 : 26);
    }

    /** Les larmes en vol : elles s'inclinent vers leur proie, un mur les brise. */
    private void volent(ServerLevel server) {
        for (Iterator<Larme> it = larmes.iterator(); it.hasNext(); ) {
            Larme l = it.next();
            if (l.proie != null && l.proie.isAlive() && l.vie > 4 && l.vie < 60) {
                Vec3 veut = l.proie.getEyePosition().subtract(0, 0.3, 0).subtract(l.p).normalize();
                l.v = l.v.normalize().scale(0.90).add(veut.scale(0.10)).normalize().scale(Math.min(0.62, 0.34 + l.vie * 0.012));
            }
            Vec3 suite = l.p.add(l.v);
            boolean mur = level().clip(new ClipContext(l.p, suite, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS;
            LivingEntity pris = ennemis(new AABB(l.p, suite).inflate(0.45)).stream().findFirst().orElse(null);
            for (int k = 0; k < 3; k++) {
                Vec3 q = l.p.lerp(suite, k / 3.0);
                server.sendParticles(LUMIERE, q.x, q.y, q.z, 3, 0.13, 0.13, 0.13, 0);
                server.sendParticles(FIN, q.x, q.y, q.z, 2, 0.05, 0.05, 0.05, 0);
            }
            server.sendParticles(ParticleTypes.BUBBLE_POP, l.p.x, l.p.y, l.p.z, 1, 0.1, 0.1, 0.1, 0.01);
            l.p = suite;
            if (pris == null && !mur && ++l.vie < 110) continue;
            server.sendParticles(ParticleTypes.GLOW, suite.x, suite.y, suite.z, 16, 0.2, 0.2, 0.2, 0.3);
            server.sendParticles(ParticleTypes.SPLASH, suite.x, suite.y, suite.z, 24, 0.3, 0.3, 0.3, 0.2);
            level().playSound(null, suite.x, suite.y, suite.z, SoundEvents.AMETHYST_CLUSTER_BREAK, getSoundSource(), 1.2F, 0.9F);
            if (pris != null) {
                touche(pris, force() * 0.75F, l.v.multiply(1, 0, 1).normalize(), 0.35, 0.15);
                pris.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), this);
            }
            it.remove();
        }
    }

    /** Elle leve le monde fendu et l'abat : la vague part au ras de l'eau, il faut etre plus haut qu'elle. */
    private void vague(ServerLevel server, LivingEntity foe) {
        glisse(getX(), getZ(), timer < 20 ? HAUT + 0.8 : HAUT - 0.5, 0, timer < 20 ? 0.05 : 0.4);
        if (foe != null && timer < 18) face(vers(foe.position()), 7);
        if (timer == 14) playSound(SoundEvents.CONDUIT_ATTACK_TARGET, 2.4F, 0.6F);
        for (int n = 0; n < (colere() ? 2 : 1); n++) {
            int t = timer - 24 - n * 12;
            if (t == 0) {
                playSound(SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 3, 0.5F);
                playSound(SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 0.6F);
            }
            if (t >= 0 && t <= 27) deferle(server, 1.5 + t * 0.56, n);
        }
        if (timer >= T_VAGUE + (colere() ? 10 : 0)) {
            vague = 170;
            souffle(colere() ? 12 : 22);
        }
    }

    private void deferle(ServerLevel server, double r, int n) {
        for (int i = 0, k = (int) (10 + r * 7); i < k; i++) {
            double a = i * Mth.TWO_PI / k, x = getX() + Math.cos(a) * r, z = getZ() + Math.sin(a) * r;
            if (new Vec3(x, centre.y, z).distanceToSqr(centre) > (rayon + 4) * (rayon + 4)) continue;
            server.sendParticles(ParticleTypes.SPLASH, x, eau() + 1.1, z, 4, 0.15, 0.25, 0.15, 0.3);
            if (i % 3 == 0) server.sendParticles(ParticleTypes.BUBBLE_POP, x, eau() + 1.7, z, 1, 0.15, 0.2, 0.15, 0.03);
            if (i % 5 == 0) server.sendParticles(LUMIERE, x, eau() + 1.3, z, 1, 0.1, 0.2, 0.1, 0);
        }
        for (LivingEntity e : ennemis(new AABB(position(), position()).inflate(r + 1, 9, r + 1))) {
            Vec3 to = e.position().subtract(position()).multiply(1, 0, 1);
            if (to.length() > r + 0.6 || to.length() < r - 1.4 || e.getY() > eau() + 0.95 || !touches.add(e.getId() * 2 + n)) continue;
            touche(e, force(), to.normalize(), 0.9, 0.45);
        }
    }

    /** Un trait de lumiere sort de son oeil et rampe vers sa proie ; un mur l'arrete. Apres, elle n'a plus de force. */
    private void regard(ServerLevel server, LivingEntity foe) {
        glisse(getX(), getZ(), HAUT, 0, 0.06);
        if (timer == 4) playSound(SoundEvents.BEACON_ACTIVATE, 3, 1.5F);
        if (foe != null) {
            Vec3 a = foe.position().add(0, foe.getBbHeight() * 0.5, 0), d = a.subtract(vise);
            double pas = timer < RAYON_DE ? 0.5 : colere() ? 0.30 : 0.235;
            vise = d.length() < pas ? a : vise.add(d.normalize().scale(pas));
            face(vers(vise), 14);
        }
        Vec3 o = oeil(), way = vise.subtract(o).normalize();
        Vec3 fin = level().clip(new ClipContext(o.add(way), o.add(way.scale(34)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getLocation();
        entityData.set(VISEE, new Vector3f((float) fin.x, (float) fin.y, (float) fin.z));
        if (timer >= RAYON_DE && timer < RAYON_A) {
            if (timer % 12 == 4) playSound(SoundEvents.GUARDIAN_ATTACK, 2.4F, 0.6F);
            server.sendParticles(ParticleTypes.GLOW, fin.x, fin.y, fin.z, 3, 0.12, 0.12, 0.12, 0.1);
            server.sendParticles(ParticleTypes.CLOUD, fin.x, fin.y, fin.z, 1, 0.1, 0.1, 0.1, 0.02);
            if (timer % 7 == 0) for (LivingEntity e : ennemis(new AABB(o, fin).inflate(0.6))) {
                if (e.getBoundingBox().inflate(0.28).clip(o, fin).isEmpty()) continue;
                touche(e, force() * 0.42F, way.multiply(1, 0, 1), 0.1, 0);
                e.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 70, 0), this);
            }
        }
        if (timer >= T_REGARD) {
            regard = 260;
            lance(LASSE);
        }
    }

    /** Des bulles dessinent un cercle sous sa proie ; une seconde apres, l'eau en jaillit. */
    private void geysers(ServerLevel server, LivingEntity foe) {
        glisse(getX(), getZ(), HAUT + 0.5, 0, 0.05);
        if (foe != null) face(vers(foe.position()), 5);
        if (timer == 14 || timer == 28 || timer == 42 || timer == 54 && colere()) {
            for (LivingEntity e : ennemis(new AABB(centre, centre).inflate(rayon + 5, 12, rayon + 5))) geysers.add(new Geyser(sol(e.position().add(e.getKnownMovement().multiply(6, 0, 6))), tickCount));
            if (colere()) for (int i = 0; i < 3; i++) geysers.add(new Geyser(sol(centre.add((random.nextDouble() - 0.5) * rayon * 1.6, 1, (random.nextDouble() - 0.5) * rayon * 1.6)), tickCount));
            playSound(SoundEvents.BUBBLE_COLUMN_UPWARDS_INSIDE, 3, 0.7F);
        }
        if (timer >= T_GEYSERS) {
            geyser = 240;
            souffle(colere() ? 14 : 24);
        }
    }

    /** Le sol sous ce point. */
    private Vec3 sol(Vec3 p) {
        BlockPos.MutableBlockPos q = BlockPos.containing(p.x, p.y + 0.5, p.z).mutable();
        while (q.getY() > centre.y - 1 && level().getBlockState(q).getCollisionShape(level(), q).isEmpty()) q.move(0, -1, 0);
        return new Vec3(p.x, q.getY() + 1, p.z);
    }

    private void jaillissent(ServerLevel server) {
        for (Iterator<Geyser> it = geysers.iterator(); it.hasNext(); ) {
            Geyser g = it.next();
            int t = tickCount - g.ne;
            double x = g.ici.x, y = Math.max(g.ici.y, eau() + 0.95), z = g.ici.z;
            if (t < 22) for (int i = 0; i < 9; i++) {
                double a = i * Mth.TWO_PI / 9 + t * 0.22, r = 1.35 - t * 0.012;
                server.sendParticles(i % 3 == 0 ? FIN : ParticleTypes.BUBBLE_POP, x + Math.cos(a) * r, y + 0.1, z + Math.sin(a) * r, 1, 0, 0.02, 0, 0);
            }
            else {
                for (int i = 0; i < 9; i++) server.sendParticles((ParticleOptions) (i % 4 == 3 ? ParticleTypes.CLOUD : ParticleTypes.SPLASH), x, y + i * 0.55, z, i % 4 == 3 ? 2 : 9, 0.32, 0.25, 0.32, 0.12);
                server.sendParticles(LUMIERE, x, y + 1.6, z, 6, 0.3, 1.2, 0.3, 0);
                if (t == 22) {
                    level().playSound(null, x, y, z, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, getSoundSource(), 1.6F, 0.8F);
                    for (LivingEntity e : ennemis(new AABB(g.ici, g.ici).inflate(1.35, 4.5, 1.35))) if (e.position().subtract(g.ici).horizontalDistance() < 1.6) touche(e, force() * 0.85F, Vec3.ZERO, 0, 0.95);
                }
                if (t > 28) it.remove();
            }
        }
    }

    /** En colere : elle s'enfonce, glisse sous l'eau, et ressort dans le dos de sa proie. */
    private void plonge(ServerLevel server, LivingEntity foe) {
        if (timer < 24) setPos(getX(), eau() + Mth.lerp(doux((timer - 6) / 16.0), HAUT, FOND), getZ());
        if (timer == 10 || timer == 40) {
            playSound(SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 2.4F, 0.5F);
            server.sendParticles(ParticleTypes.SPLASH, getX(), eau() + 1, getZ(), 160, 1.2, 0.2, 1.2, 0.5);
        }
        if (timer == 26) {
            Vec3 la = foe == null ? centre : dansLaSalle(foe.position().subtract(foe.getLookAngle().multiply(1, 0, 1).normalize().scale(3.6)));
            setPos(la.x, getY(), la.z);
            if (foe != null) face(vers(foe.position()), 180);
        }
        if (timer > 26 && timer < 40) {
            double r = 1.8;
            for (int i = 0; i < 8; i++) server.sendParticles(ParticleTypes.BUBBLE_POP, getX() + Math.cos(i * 0.785 + timer) * r, eau() + 1, getZ() + Math.sin(i * 0.785 + timer) * r, 1, 0.1, 0.02, 0.1, 0.01);
            server.sendParticles(LUMIERE, getX(), eau() + 1, getZ(), 5, 0.9, 0.05, 0.9, 0);
        }
        if (timer >= 36) setPos(getX(), eau() + Mth.lerp(doux((timer - 36) / 12.0), FOND, HAUT), getZ());
        if (timer == 42) {
            anneau(server, 3.4);
            for (LivingEntity e : ennemis(new AABB(getX(), eau(), getZ(), getX(), eau() + 4, getZ()).inflate(3.4, 0, 3.4))) touche(e, force() * 0.9F, e.position().subtract(position()).multiply(1, 0, 1).normalize(), 0.9, 0.5);
        }
        if (timer >= T_PLONGE) {
            plonge = 260;
            souffle(8);
        }
    }

    private void anneau(ServerLevel server, double r) {
        for (int i = 0; i < 48; i++) {
            double a = i * Mth.TWO_PI / 48;
            server.sendParticles(ParticleTypes.CLOUD, getX() + Math.cos(a) * r, eau() + 1.1, getZ() + Math.sin(a) * r, 1, 0.1, 0.1, 0.1, 0.04);
            server.sendParticles(LUMIERE, getX() + Math.cos(a) * r * 0.8, eau() + 1.3, getZ() + Math.sin(a) * r * 0.8, 1, 0.1, 0.3, 0.1, 0);
        }
    }

    // ------------------------------------------------------------------ les coups recus

    /** Sous l'eau, rien ne l'atteint. */
    private boolean cachee() { return centre != null && getY() < eau() - 3; }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide) return super.hurt(source, amount);
        if (!source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (geste() == EMERGE || cachee() || source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_DROWNING)) return false;
            if (geste() == LASSE) amount *= 1.6F;
        }
        boolean fait = super.hurt(source, amount);
        if (fait && level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 3.4, getZ(), 14, 0.6, 1, 0.6, 0.1);
            if (getTarget() == null && source.getEntity() instanceof LivingEntity f && centre != null && proie(f)) setTarget(f);
        }
        return fait;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!(level() instanceof ServerLevel server)) return;
        bar.setProgress(0);
        larmes.clear();
        geysers.clear();
        playSound(SoundEvents.ELDER_GUARDIAN_DEATH, 3, 0.6F);
        if (duTemple) Sibylles.vaincue(server);
    }

    /** Elle leve les bras, l'orbe se vide de sa lumiere, et l'eau la reprend. */
    @Override
    protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel server) || isRemoved()) return;
        if (deathTime > 34) setPos(getX(), getY() - 0.09, getZ());
        if (deathTime % 3 == 0) {
            server.sendParticles(ParticleTypes.GLOW, getX(), getY() + 4, getZ(), 8, 0.6, 0.8, 0.6, 0.3);
            server.sendParticles(ParticleTypes.BUBBLE_POP, getX(), getY() + 2.5, getZ(), 12, 0.8, 1.6, 0.8, 0.05);
        }
        if (deathTime % 16 == 0) playSound(SoundEvents.AMETHYST_CLUSTER_BREAK, 2, 0.5F + deathTime / 120F);
        if (deathTime < T_MORT) return;
        server.sendParticles(ParticleTypes.END_ROD, getX(), getY() + 4, getZ(), 90, 0.4, 0.4, 0.4, 0.16);
        server.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 2, getZ(), 200, 1, 1, 1, 0.4);
        playSound(SoundEvents.CONDUIT_DEACTIVATE, 3, 0.6F);
        remove(RemovalReason.KILLED);
    }

    // ------------------------------------------------------------------ le reste

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        Vec3 pas = new Vec3(getX() - xo, 0, getZ() - zo), devant = Vec3.directionFromRotation(0, yBodyRot);
        traineO = traine;
        deriveO = derive;
        traine += ((float) Mth.clamp(pas.dot(devant) * 5, -1, 1) - traine) * 0.12F;
        derive += ((float) Mth.clamp(pas.dot(new Vec3(devant.z, 0, -devant.x)) * 5, -1, 1) - derive) * 0.12F;
        Vector3f v = entityData.get(VISEE);
        Vec3 b = new Vec3(v.x, v.y, v.z);
        boutO = bout == Vec3.ZERO ? b : bout;
        bout = b;
        if (!isAlive()) return;
        // l'orbe laisse filer une lueur (les gouttes qui tombent d'elle : client/CrypteAmbiance)
        if (random.nextInt(colere() ? 3 : 10) == 0) {
            Vec3 o = position().add(Vec3.directionFromRotation(0, yBodyRot).scale(1)).add(0, 3.9, 0);
            level().addParticle(ParticleTypes.GLOW, o.x + random.nextGaussian() * 0.15, o.y + random.nextGaussian() * 0.1, o.z + random.nextGaussian() * 0.15, 0, 0.02, 0);
        }
    }

    @Override public boolean isPushedByFluid() { return false; }

    @Override public boolean isPushable() { return false; }

    @Override protected void doPush(Entity entity) {}

    @Override public boolean causeFallDamage(float distance, float multiplier, DamageSource source) { return false; }

    @Override protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {}

    @Override public boolean canBeLeashed() { return false; }

    @Override public boolean removeWhenFarAway(double distance) { return false; }

    /** Celle de la crypte n'est pas dans la sauvegarde : il faut rallumer le trepied. */
    @Override public boolean shouldBeSaved() { return !duTemple && super.shouldBeSaved(); }

    @Override
    public void checkDespawn() {
        if (level().getDifficulty() == Difficulty.PEACEFUL) discard();
        else noActionTime = 0;
    }

    /** L'aureole, la robe et le rayon depassent de la boite. */
    @Override public AABB getBoundingBoxForCulling() { return geste == REGARD ? getBoundingBox().inflate(34) : getBoundingBox().inflate(4); }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.ELDER_GUARDIAN_AMBIENT; }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ELDER_GUARDIAN_HURT; }

    @Override protected SoundEvent getDeathSound() { return null; }

    @Override public float getVoicePitch() { return 0.6F + random.nextFloat() * 0.1F; }

    @Override protected float getSoundVolume() { return 1.6F; }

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
