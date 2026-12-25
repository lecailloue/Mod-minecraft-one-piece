package net.lecailloue.onepiece;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Ce que montrent les fruits pilotes par le serveur (Perona, la glisse, la terre, la foret, la 3e forme du caoutchouc, le phenix, les dinosaures). HoroForm,
 * SlipForm, EarthForm, ForestForm, GearForm, JuraWild et PteroWild le posent, le deplacent et font les degats ; lui ne fait que se montrer. Le dessin est dans ShowRenderer.
 */
public class ShowEntity extends PowerEntity {
    public enum Kind {
        // Perona : un fantome, celui qui tourne au-dessus d'une tete, l'eclatement, les etoiles, le voile du geant, la brume
        GHOST, HAUNT, POP, STUN, CLOAK, MIST,
        // la glisse
        SLIDE, SPIN, SOAP, FLOOR, PEARL, PUCK, BUMP,
        // la terre
        BOULDER, CRACK, SHOCK, CREST, SLAB, OBELISK, SEAL,
        // la foret
        ROOTS, CAGE, VINE, SPIRIT, GUST, BURST, LEAVES, SEED, SPROUT, GROVE, SKY, FALL,
        // le caoutchouc, troisieme forme : un poing, le poing charge, un choc, l'anneau d'un bond, l'ecrasement, la jambe, l'explosion, les etoiles
        FIST, CANNON, BLOW, RING, LAND, KICK, BOOM, DAZE,
        // sa Fulgurance elastique : un poing de cristal, et le chemin de son bras
        ARM,
        // le phenix : une plume, son impact, l'enveloppe du pique, les chaines, la tornade, le cercle de vie, le cocon, l'explosion, l'oiseau de flammes
        FEATHER, FLARE, PLUNGE, BIND, WHIRL, LIFE, EGG, NOVA, WINGS,
        // le predateur jurassique : le cri, les griffes, le seisme, la cage, la meteorite et son impact, un petit predateur d'energie
        ROAR, CLAW, QUAKE, FOSSIL, METEOR, CRASH, RAPTOR,
        // le pterosaure : une roche de lave et sa gerbe, la tornade, une lame de feu, le volcan, un petit pterosaure de feu
        EMBER, SCORCH, TORNADO, BLADE, VOLCANO, BIRD,
        // et la proie qu'il emporte (son numero dans "aux") : rien a voir, mais le client la garde dans les serres
        GRIP
    }

    /** En combien de ticks il s'efface ; 0 tant qu'il reste. */
    private static final EntityDataAccessor<Integer> LEAVING = SynchedEntityData.defineId(ShowEntity.class, EntityDataSerializers.INT);

    private int end;
    private LivingEntity followed;
    /** Cote client : quand il a commence a s'effacer. */
    private int leftAt = -1;

    /** Cote client, pour un bras : toutes les places du poing, dans l'ordre. */
    public final java.util.List<Vec3> path = new java.util.ArrayList<>();
    /** Cote client : la longueur sortie au tick d'avant et a celui-ci. */
    public float lengthO, length;
    /** Cote client : quand "aux" a change pour la derniere fois (une morsure de la meute). */
    public int turnedAt = -1000;
    private int turn = Integer.MIN_VALUE;

    public ShowEntity(EntityType<? extends ShowEntity> type, Level level) { super(type, level); }

    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int steps) {
        super.lerpTo(x, y, z, yaw, pitch, steps);
        if (kind() != Kind.ARM || (aux() & SnakeForm.BACK) != 0) return;
        if (path.isEmpty()) path.add(position());
        Vec3 next = new Vec3(x, y, z);
        if (next.distanceToSqr(path.get(path.size() - 1)) > 1e-4) path.add(next);
    }

    public Kind kind() { return Kind.values()[kindId()]; }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(LEAVING, 0);
    }

    /** "value" : une taille ou un rayon ; "aux" : la cible, le bloc dont c'est fait, ou une variante ; "time" : sa duree. */
    static ShowEntity show(ServerPlayer owner, Kind kind, Vec3 pos, Vec3 direction, double value, int aux, int time) {
        ShowEntity show = new ShowEntity(OnePieceMod.SHOW.get(), owner.level());
        show.init(owner, kind.ordinal(), pos, direction.lengthSqr() < 1e-6 ? new Vec3(0, 0, 1) : direction);
        show.setValue((float) value);
        show.setAux(aux);
        show.end = time;
        owner.level().addFreshEntity(show);
        return show;
    }

    /** Accroche a un etre : le client le dessine sur lui, le serveur le garde pres de lui. */
    static ShowEntity on(ServerPlayer owner, Kind kind, LivingEntity target, double value, int time) {
        ShowEntity show = show(owner, kind, target.position(), EarthForm.flat(owner), value, target.getId(), time);
        show.followed = target;
        return show;
    }

    /** Porte par le lanceur. Un seul de chaque sorte : le nouveau remplace l'ancien. */
    static ShowEntity wear(ServerPlayer owner, Kind kind, double value, int aux, int time) {
        ShowEntity old = Powers.session(owner).shows.remove(kind), show = show(owner, kind, owner.position(), EarthForm.flat(owner), value, aux, time);
        if (old != null) old.discard();
        show.followed = owner;
        Powers.session(owner).shows.put(kind, show);
        return show;
    }

    /** Toujours porte ? Sinon (autre monde, reapparition) on le remet. */
    static void keep(ServerPlayer owner, Kind kind, double value, int time) {
        ShowEntity worn = Powers.session(owner).shows.get(kind);
        if (worn == null || worn.isRemoved() || worn.level() != owner.level()) wear(owner, kind, value, 0, time);
    }

    static void drop(ServerPlayer owner, Kind kind, int fade) {
        ShowEntity worn = Powers.session(owner).shows.remove(kind);
        if (worn != null) worn.leave(fade);
    }

    /** Plus rien sur lui : le fruit a change, ou ses pouvoirs sont partis. */
    static void clear(ServerPlayer owner) {
        for (ShowEntity worn : Powers.session(owner).shows.values()) worn.leave(5);
        Powers.session(owner).shows.clear();
    }

    void at(Vec3 pos) { setPos(pos.x, pos.y, pos.z); }

    void at(Vec3 pos, Vec3 way) {
        at(pos);
        if (way.lengthSqr() > 1e-6) face(way);
    }

    void size(double value) { setValue((float) value); }

    /** Il s'efface en "ticks", puis disparait. */
    void leave(int ticks) {
        if (isRemoved() || entityData.get(LEAVING) > 0) return;
        entityData.set(LEAVING, Math.max(1, ticks));
        end = tickCount + Math.max(1, ticks);
    }

    /** De 1 (bien la) a 0 (parti). */
    public float left(float age) {
        int leaving = entityData.get(LEAVING);
        return leaving <= 0 || leftAt < 0 ? 1 : Math.max(0, 1 - (age - leftAt) / leaving);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && leftAt < 0 && entityData.get(LEAVING) > 0) leftAt = tickCount;
        if (level().isClientSide && aux() != turn) {
            if (turn != Integer.MIN_VALUE) turnedAt = tickCount;
            turn = aux();
        }
        lengthO = length;
        length = value();
    }

    /** Combien il fait trembler l'ecran de ceux qui sont tout pres (client/QuakeShake). */
    public float shake(float partialTick) {
        float age = tickCount + partialTick;
        return switch (kind()) {
            case ROAR -> 0.32F * Math.max(0, 1 - age / 24);
            case QUAKE -> 0.9F * Math.max(0, 1 - age / 13);
            case CRASH -> 1.3F * Math.max(0, 1 - age / 20);
            case FOSSIL -> 0.35F * Math.max(0, 1 - age / 10);
            case VOLCANO -> 0.5F * Math.max(0, 1 - age / 18);
            default -> 0;
        };
    }

    @Override
    protected void act() {
        if (followed != null && !followed.isRemoved()) at(followed.position());
        if (tickCount > end) discard();
    }

    @Override
    protected boolean detached() { return true; }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 160 * 160; }

    /** Le dessin est bien plus grand que la creation. */
    @Override
    public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(kind() == Kind.SKY || kind() == Kind.FALL ? 60 : kind() == Kind.WHIRL || kind() == Kind.WINGS ? 16 : 6 + 3 * Math.max(1, value())); }
}
