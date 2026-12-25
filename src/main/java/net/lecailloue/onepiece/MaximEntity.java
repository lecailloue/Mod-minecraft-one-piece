package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * L'arche d'or : un navire volant de 100 blocs. Les attaques de son maitre la chargent ; pleine, elle desintegre
 * tout ce qui se trouve dessus ou dessous. Le pont est fait de blocs invisibles sur lesquels on peut marcher.
 */
public class MaximEntity extends PowerEntity {
    public static final int FULL = 100, WARNING = 40, BEAM = 60, LEAVE = 50, LIFE = 1800;
    /** Demi-longueur du navire et demi-largeur maximale. */
    public static final int HALF_LENGTH = 50, HALF_WIDTH = 12;
    /** Le coeur d'energie, au-dessus du pont. */
    public static final float CORE_HEIGHT = 9;

    /** Les arches presentes cote serveur : un pont sans arche s'efface tout seul. */
    private static final Set<MaximEntity> ACTIVE = new HashSet<>();

    private final List<BlockPos> deck = new ArrayList<>();
    private Direction forward = Direction.SOUTH;
    private int life, charged = -1;

    public MaximEntity(EntityType<? extends MaximEntity> type, Level level) { super(type, level); }

    /** La ou les flancs droits finissent et ou la proue commence a se resserrer, en ligne droite, jusqu'a 3 blocs du milieu. */
    private static final double PROW = 28, PROW_END = 49, PROW_HALF = 3;

    /** La demi-largeur du pont a cette distance du milieu (negatif : vers la poupe). Le modele suit le meme contour : tools/voxel/arche.py. */
    public static double halfWidth(double z) {
        if (z <= PROW) return HALF_WIDTH;
        return HALF_WIDTH - (HALF_WIDTH - PROW_HALF) * Math.min(1, (z - PROW) / (PROW_END - PROW));
    }

    /** L'energie accumulee, de 0 a 100. */
    public int energy() { return aux(); }

    /** Le tick ou la decharge a commence, ou 0. */
    public float firing() { return value(); }

    public static MaximEntity summon(Player owner) {
        Level level = owner.level();
        Direction way = owner.getDirection(), bow = way.getClockWise();
        MaximEntity ark = new MaximEntity(OnePieceMod.MAXIM.get(), level);
        double y = Math.min(Math.floor(owner.getY()) + 22, level.getMaxBuildHeight() - 45);
        Vec3 at = new Vec3(Math.floor(owner.getX()) + 0.5 + way.getStepX() * 40, y,
                Math.floor(owner.getZ()) + 0.5 + way.getStepZ() * 40);
        // en travers, pour qu'on le voie dans toute sa longueur
        ark.init(owner, 0, at, new Vec3(bow.getStepX(), 0, bow.getStepZ()));
        ark.forward = bow;
        level.addFreshEntity(ark);
        ACTIVE.add(ark);
        ark.lay();
        ark.play(SoundEvents.BEACON_ACTIVATE, 4F, 0.5F);
        ark.play(SoundEvents.LIGHTNING_BOLT_THUNDER, 4F, 0.5F);
        return ark;
    }

    /** Pose le pont : des blocs invisibles, seulement la ou il n'y avait rien. */
    private void lay() {
        Direction right = forward.getClockWise();
        BlockPos middle = BlockPos.containing(getX(), getY() - 1, getZ());
        for (int z = -HALF_LENGTH + 1; z <= HALF_LENGTH - 2; z++) {
            int wide = (int) Math.floor(halfWidth(z) - 0.8);
            for (int x = -wide; x <= wide; x++) {
                BlockPos pos = middle.relative(forward, z).relative(right, x);
                if (!level().isLoaded(pos) || !level().isEmptyBlock(pos)) continue;
                level().setBlock(pos, OnePieceMod.MAXIM_DECK.get().defaultBlockState(), 2 | 16);
                level().scheduleTick(pos, OnePieceMod.MAXIM_DECK.get(), 40 + random.nextInt(20));
                deck.add(pos);
            }
        }
    }

    public int deckSize() { return deck.size(); }

    /** Ce bloc de pont appartient-il encore a une arche ? */
    static boolean holds(Level level, BlockPos pos) {
        ACTIVE.removeIf(MaximEntity::isRemoved);
        for (MaximEntity ark : ACTIVE) {
            if (ark.level() == level && ark.covers(Vec3.atCenterOf(pos), 1)) return true;
        }
        return false;
    }

    /** A l'aplomb du navire, avec une marge. */
    public boolean covers(Vec3 point, double margin) {
        double dx = point.x - getX(), dz = point.z - getZ();
        boolean alongX = Math.abs(direction.x) > 0.5;
        double along = alongX ? dx : dz, across = alongX ? dz : dx;
        return Math.abs(along) <= HALF_LENGTH + margin && Math.abs(across) <= HALF_WIDTH + margin;
    }

    public boolean onDeck(LivingEntity entity) { return covers(entity.position(), 1) && Math.abs(entity.getY() - getY()) < 4; }

    private AABB hull() {
        boolean alongX = Math.abs(direction.x) > 0.5;
        double x = alongX ? HALF_LENGTH : HALF_WIDTH, z = alongX ? HALF_WIDTH : HALF_LENGTH;
        return new AABB(getX() - x, getY() - 10, getZ() - z, getX() + x, getY() + 1, getZ() + z);
    }

    /** Le coeur d'energie, un peu en avant du milieu. */
    public Vec3 core() {
        return position().add(forward.getStepX() * 4, CORE_HEIGHT, forward.getStepZ() * 4);
    }

    /** Le maitre vise-t-il l'arche ? Le coeur d'energie, ou la coque s'il n'a pas d'ennemi dans le viseur. */
    public boolean fedBy(Player player) {
        if (charged >= 0 || isRemoved() || player.level() != level()) return false;
        Vec3 eye = player.getEyePosition(), end = eye.add(player.getLookAngle().scale(140));
        Vec3 core = core();
        if (new AABB(core, core).inflate(4.5).clip(eye, end).isPresent()) return true;
        return !onDeck(player) && hull().clip(eye, end).isPresent() && Moves.aimedTarget(player, 48) == null;
    }

    private static int gain(Move move) {
        return switch (move) {
            case KARI -> 10;
            case RAIKYU, HODEN, RAIUN -> 15;
            case RAIRYU -> 20;
            case RAIGO -> 35;
            case MAMARAGAN -> 40;
            default -> 0;
        };
    }

    /** Une attaque lancee sur l'arche : elle l'avale. */
    public void feed(Move move) {
        if (charged >= 0 || owner == null) return;
        // chaque niveau d'energie reduit ce qu'il faut pour remplir l'arche
        int needed = Math.max(10, Math.round(FULL * (1 - Skills.step(Skills.Boost.ENERGY) * Skills.level(owner, Move.MAXIM, Skills.FORCE))));
        int energy = FreeRule.on(owner) ? FULL : Math.min(FULL, energy() + Math.round(gain(move) * (float) FULL / needed));
        setAux(energy);
        Vec3 core = core();
        GoroEntity.bolt(owner, owner.getEyePosition().add(owner.getLookAngle()), core, true);
        spray(ParticleTypes.ELECTRIC_SPARK, core, 80, 1.5, 0.8);
        play(SoundEvents.LIGHTNING_BOLT_IMPACT, 3F, 0.7F);
        play(SoundEvents.RESPAWN_ANCHOR_CHARGE, 4F, 0.6F + energy / 100F);
        if (energy >= FULL) {
            charged = life;
            owner.displayClientMessage(Component.translatable("onepiecemod.maxim.full"), true);
            play(SoundEvents.BEACON_POWER_SELECT, 5F, 0.5F);
        } else {
            owner.displayClientMessage(Component.translatable("onepiecemod.maxim.energy", energy), true);
        }
    }

    @Override
    protected int lifetime() { return LIFE + WARNING + BEAM + LEAVE + 20; }

    @Override
    protected void act() {
        life++;
        // son maitre ne se blesse pas en sautant du navire
        if (covers(owner.position(), 3) && owner.getY() < getY() + 6) owner.fallDistance = 0;
        if (charged >= 0) {
            int since = life - charged;
            if (since == WARNING) {
                setValue(tickCount);
                play(SoundEvents.LIGHTNING_BOLT_THUNDER, 6F, 0.5F);
                play(SoundEvents.GENERIC_EXPLODE.value(), 5F, 0.4F);
            }
            if (since >= WARNING && since < WARNING + BEAM && (since - WARNING) % 5 == 0) disintegrate();
            if (since >= WARNING + BEAM + LEAVE) discard();
        } else if (life >= LIFE) {
            discard();
        }
        if (life % 30 == 0) play(SoundEvents.BEACON_AMBIENT, 4F, 0.6F);
    }

    /** Tout ce qui est sur le navire ou dessous disparait. */
    private void disintegrate() {
        AABB zone = hull().inflate(1, 0, 1).expandTowards(0, 16, 0).expandTowards(0, -100, 0);
        for (LivingEntity victim : level().getEntitiesOfClass(LivingEntity.class, zone)) {
            if (!Moves.canHit(owner, victim) || !covers(victim.position(), 1.5)) continue;
            Vec3 at = victim.position().add(0, victim.getBbHeight() / 2, 0);
            victim.invulnerableTime = 0;
            victim.hurt(level().damageSources().mobProjectile(this, owner), 1_000_000F);
            spray(ParticleTypes.FLASH, at, 1, 0, 0);
            spray(ParticleTypes.END_ROD, at, 40, 0.4, 0.15);
            spray(ParticleTypes.ELECTRIC_SPARK, at, 40, 0.5, 0.6);
            // il n'en reste rien
            if (!(victim instanceof Player) && !victim.isAlive()) victim.discard();
        }
        play(SoundEvents.LIGHTNING_BOLT_IMPACT, 6F, 0.6F);
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && ACTIVE.remove(this)) {
            // ceux qui etaient a bord redescendent en douceur
            for (Player player : level().players()) {
                if (covers(player.position(), 2) && player.getY() > getY() - 3 && player.getY() < getY() + 20) {
                    player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 300, 0, false, false));
                }
            }
            for (BlockPos pos : deck) {
                if (level().isLoaded(pos) && level().getBlockState(pos).is(OnePieceMod.MAXIM_DECK.get())) {
                    level().setBlock(pos, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16);
                }
            }
            deck.clear();
        }
        super.remove(reason);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 256 * 256; }
}
