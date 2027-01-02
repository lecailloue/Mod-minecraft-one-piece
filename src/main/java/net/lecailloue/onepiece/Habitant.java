package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.Habitants;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.OpenDoorGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.npc.Npc;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.pathfinder.PathType;

import java.util.EnumSet;

/**
 * Un habitant des iles : trente-six metiers a Elyshimasi, vingt-cinq a Momijima, chacun son allure (tools/vege/habitants_metiers.py), sa place dans la ville (world/Habitants) et ses trois phrases.
 * Il reste pres de son poste, ouvre les portes, regarde passer les gens ; un clic droit et il s'incline, puis il parle. Le dessin est dans client/HabitantRenderer.
 */
public class Habitant extends PathfinderMob implements Npc {
    /** Dans l'ordre des planches ; c'est aussi le nom des fichiers et la cle des textes. */
    public static final String[] METIERS = {"paysan", "fleuriste", "apiculteur", "boulangere", "cuisinier", "theiere", "pecheur", "poissonniere", "menuisier", "epiciere", "vigneron", "herboriste",
            "forgeron", "armuriere", "charpentier", "sculptrice", "potier", "tisserande", "horloger", "teinturiere", "papetier", "architecte", "verrier", "mosaiste",
            "ancien", "dame", "servante", "garde", "guerriere", "capitaine", "philosophe", "astronome", "voyageur", "marchand", "pretresse", "aventurier",
            // ceux de l'ile d'automne (tools/vege/habitants_automne.py)
            "a_marin", "a_pecheur", "a_tavernier", "a_serveuse", "a_bucheron", "a_fermiere", "a_marchande", "a_garde", "a_capitaine", "a_cartographe", "a_forgeron", "a_mineur", "a_grandmere", "a_musicien", "a_boulangere",
            "a_paysan", "a_couturiere", "a_epices", "a_ancien", "a_messager", "a_guerriere", "a_charpentier", "a_vieux_marin", "a_archere", "a_savant",
            // et ceux qui ont mal tourne (Pirate)
            "p_sabreur", "p_lame", "p_brute"};
    /** Les honnetes gens : les pirates viennent apres. */
    public static final int GENS = METIERS.length - 3;
    /** L'air du musicien : des demi-tons, 99 pour un silence. */
    private static final int[] AIR = {0, 99, 3, 5, 7, 99, 5, 3, 0, 99, -2, 0, 3, 99, 0, 99, 7, 99, 10, 7, 5, 99, 3, 5, 0, 99, 3, -2, 0, 99, 99, 99};
    private static final byte SALUE = 70;
    public static final int SALUT = 26;
    private static final EntityDataAccessor<Integer> METIER = SynchedEntityData.defineId(Habitant.class, EntityDataSerializers.INT);

    /** Son poste dans la ville ; vide s'il sort d'un oeuf. */
    private String poste = "";
    private BlockPos foyer;
    private int rayon = 10, paroles, ecoute;
    private Player client;
    private boolean choisi;
    /** Pour le dessin : il s'incline encore pendant tant de ticks. */
    public int salue;

    public Habitant(EntityType<? extends Habitant> type, Level level) {
        super(type, level);
        xpReward = 0;
        setPersistenceRequired();
        setPathfindingMalus(PathType.WATER, 24);
        setPathfindingMalus(PathType.WATER_BORDER, 6);
        if (getNavigation() instanceof GroundPathNavigation marche) marche.setCanOpenDoors(true);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 40).add(Attributes.MOVEMENT_SPEED, 0.42).add(Attributes.FOLLOW_RANGE, 24);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new PanicGoal(this, 1));
        goalSelector.addGoal(2, new Bavarde());
        goalSelector.addGoal(3, new OpenDoorGoal(this, true));
        goalSelector.addGoal(4, new MoveTowardsRestrictionGoal(this, 0.55));
        goalSelector.addGoal(5, new LookAtPlayerGoal(this, Player.class, 7, 0.03F));
        WaterAvoidingRandomStrollGoal flane = new WaterAvoidingRandomStrollGoal(this, 0.5, 0) {
            @Override
            public boolean canUse() {
                setInterval(rayon > 11 ? 110 : 260);   // les flaneurs marchent plus souvent que ceux qui tiennent un etal
                return super.canUse();
            }
        };
        goalSelector.addGoal(6, flane);
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Habitant.class, 5, 0.012F));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
    }

    /** On lui parle : il s'arrete et regarde qui l'appelle. */
    private final class Bavarde extends Goal {
        private Bavarde() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

        @Override
        public boolean canUse() { return ecoute > 0 && client != null && client.isAlive() && client.distanceToSqr(Habitant.this) < 64; }

        @Override
        public void start() { getNavigation().stop(); }

        @Override
        public void stop() { client = null; }

        @Override
        public boolean requiresUpdateEveryTick() { return true; }

        @Override
        public void tick() {
            ecoute--;
            getLookControl().setLookAt(client, 30, 30);
        }
    }

    // ------------------------------------------------------------------ qui il est

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(METIER, 0);
    }

    public int metier() { return Math.floorMod(entityData.get(METIER), METIERS.length); }

    public String nom() { return METIERS[metier()]; }

    public void devient(int metier) {
        entityData.set(METIER, metier);
        choisi = true;
    }

    /** Le rang d'un metier, ou -1. */
    public static int rang(String nom) {
        for (int i = 0; i < METIERS.length; i++) if (METIERS[i].equals(nom)) return i;
        return -1;
    }

    /** Il s'installe : son metier, l'endroit ou il revient toujours, jusqu'ou il s'en eloigne. */
    public void sInstalle(int metier, String poste, BlockPos foyer, int rayon) {
        devient(metier);
        this.poste = poste;
        habite(foyer, rayon);
    }

    private void habite(BlockPos foyer, int rayon) {
        this.foyer = foyer;
        this.rayon = rayon;
        restrictTo(foyer, rayon);
    }

    public String poste() { return poste; }

    @Override
    protected Component getTypeName() { return Component.translatable("onepiecemod.habitant." + nom()); }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType type, SpawnGroupData data) {
        if (!choisi) devient(random.nextInt(GENS));
        if (foyer == null) habite(blockPosition(), rayon);
        return super.finalizeSpawn(level, difficulty, type, data);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putString("Metier", nom());
        tag.putString("Poste", poste);
        tag.putInt("Rayon", rayon);
        if (foyer != null) tag.putLong("Foyer", foyer.asLong());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        int m = rang(tag.getString("Metier"));
        if (m >= 0) devient(m);
        poste = tag.getString("Poste");
        if (tag.contains("Foyer")) habite(BlockPos.of(tag.getLong("Foyer")), Math.max(2, tag.getInt("Rayon")));
    }

    // ------------------------------------------------------------------ ce qu'il fait

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || !isAlive()) return InteractionResult.PASS;
        if (!level().isClientSide && ecoute < 60) {   // pas deux phrases a la fois
            client = player;
            ecoute = 80;
            level().broadcastEntityEvent(this, SALUE);
            // une mission, un etal : sa fenetre s'ouvre ; sinon, une phrase en passant
            if (!(player instanceof net.minecraft.server.level.ServerPlayer p && net.lecailloue.onepiece.world.Quetes.parle(this, p, paroles)))
                player.sendSystemMessage(Component.literal("<").append(getDisplayName()).append("> ").append(Component.translatable("onepiecemod.habitant." + nom() + "." + paroles)));
            paroles = (paroles + 1) % 3;
        }
        return InteractionResult.sidedSuccess(level().isClientSide);
    }

    /** On lui repond : il ecoute encore un moment. */
    public void ecoute(Player player) {
        client = player;
        ecoute = 50;
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == SALUE) salue = SALUT;
        else super.handleEntityEvent(id);
    }

    @Override
    public void tick() {
        super.tick();
        if (salue > 0) salue--;
    }

    /** Le musicien joue : un air de luth, puis il se repose. */
    public boolean joue() { return nom().equals("a_musicien") && (tickCount + getId() * 97) % 640 < 384 && getDeltaMovement().horizontalDistanceSqr() < 0.001; }

    private void musique() {
        int t = (tickCount + getId() * 97) % 640;
        if (t % 6 != 0 || !joue() || !(level() instanceof ServerLevel level) || level.getNearestPlayer(this, 24) == null) return;
        int note = AIR[t / 6 % AIR.length];
        if (note == 99) return;
        level.playSound(null, getX(), getY() + 1, getZ(), SoundEvents.NOTE_BLOCK_GUITAR.value(), SoundSource.NEUTRAL, 0.45F, (float) Math.pow(2, (note - 2) / 12.0));
        if (t % 12 == 0) level.sendParticles(net.minecraft.core.particles.ParticleTypes.NOTE, getX() + random.nextGaussian() * 0.35, getY() + 2.1, getZ() + random.nextGaussian() * 0.35, 0, (note + 12) / 24.0, 0, 0, 1);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (ecoute > 0 && client == null) ecoute = 0;
        musique();
        // tombe dans le port, pousse trop loin : il rentre quand personne ne regarde
        if (tickCount % 200 == 0 && foyer != null && (!foyer.closerThan(blockPosition(), rayon + 24) || isInWater()) && level().getNearestPlayer(this, 24) == null && level().isLoaded(foyer)) {
            getNavigation().stop();
            moveTo(foyer.getX() + 0.5, foyer.getY(), foyer.getZ() + 0.5, getYRot(), 0);
        }
    }

    /** Il ne saute pas d'une terrasse a l'autre : il prend l'escalier. */
    @Override
    public int getMaxFallDistance() { return 1; }

    @Override
    public void remove(RemovalReason reason) {
        super.remove(reason);
        if (reason.shouldDestroy() && !poste.isEmpty() && level() instanceof ServerLevel level) Habitants.libere(level, poste);
    }

    @Override
    public boolean removeWhenFarAway(double distance) { return false; }

    @Override
    public boolean canBeLeashed() { return false; }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.PLAYER_HURT; }

    @Override
    protected SoundEvent getDeathSound() { return SoundEvents.PLAYER_DEATH; }

    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(0.8); }
}
