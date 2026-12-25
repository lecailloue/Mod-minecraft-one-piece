package net.lecailloue.onepiece;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForgeMod;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Le fruit du pterosaure : un tourbillon de feu, et le joueur devient le Pterosaure des braises. Il vole vite, crache une rafale de
 * feu et pique en flammes ; ses grandes attaques sont dans PteroWild. Les durees sont celles des animations du modele ; le dessin est cote client (PteroBody).
 */
public final class PteroForm {
    /** Ce que les clients savent (quatre bits) : homme, pterosaure, celui qui crache, celui qui pique ; puis les gestes de PteroWild. */
    public static final int HUMAN = 0, PTERO = 1, BREATH = 2, DIVE = 3, BLADES = 4, GRAB = 5, CARRY = 6, EMBERS = 7, GUST = 8, CRY = 9, CALL = 10;
    /** La transformation, en ticks : l'homme se voit jusqu'a SHOWN, la creature jaillit a BORN, c'est fini a FORMED. */
    public static final int SHOWN = 18, BORN = 23, FORMED = 44;
    public static final int BREATH_TIME = 52, FIRE_FROM = 12, FIRE_TO = 41;
    /** Le pique : il se cabre, plonge, et la gerbe de feu part quatre ticks apres le choc. */
    public static final int REAR = 15, DIVE_MAX = 50, IMPACT_TIME = 20, BURST_AT = 4;
    /** Portee de la rafale devant le bec, et rayon de la gerbe de feu, en blocs. */
    public static final double REACH = 8, BURST = 4;
    private static final float SPEED = 0.06F, NORMAL_SPEED = 0.05F;
    private static final ResourceLocation BODY = OnePieceMod.id("ptero_body");

    /** Le joueur est-il sous sa forme de pterosaure (des le debut du tourbillon) ? */
    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.PTERO && Powers.session(player).form != HUMAN; }

    /** La creature est-elle sortie du tourbillon ? */
    private static boolean born(Player player) {
        AttributeInstance scale = player.getAttribute(Attributes.SCALE);
        return is(player) && scale != null && scale.hasModifier(BODY);
    }

    /** Change, et pas deja en train d'attaquer. */
    static boolean ready(Player player) { return born(player) && Powers.session(player).form == PTERO; }

    public static boolean use(ServerPlayer player, Move move) {
        if (move == Move.PTEROFORM) return toggle(player);
        int form = Powers.session(player).form;
        if (form == HUMAN) return refuse(player, "onepiecemod.ptero.needform");
        if (form != PTERO || !born(player)) return refuse(player, "onepiecemod.neko.busy");
        if (move != Move.PTEROBREATH && move != Move.PTERODIVE) return PteroWild.use(player, move);
        if (move == Move.PTEROBREATH) breath(player, move);
        else dive(player, move);
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.getX(), player.getY() + 2, player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    // ------------------------------------------------------------------ la forme

    private record Gift(Holder<Attribute> attribute, double amount, AttributeModifier.Operation how) {}

    /** Ce que la forme donne : sa taille, le vol, cinq coeurs de plus, un cuir epais, un bec qui porte loin. */
    private static List<Gift> gifts() {
        AttributeModifier.Operation add = AttributeModifier.Operation.ADD_VALUE;
        return List.of(new Gift(Attributes.SCALE, 0.8, AttributeModifier.Operation.ADD_MULTIPLIED_BASE), new Gift(NeoForgeMod.CREATIVE_FLIGHT, 1, add),
                new Gift(Attributes.MAX_HEALTH, 10, add), new Gift(Attributes.ARMOR, 8, add), new Gift(Attributes.ATTACK_DAMAGE, 6, add),
                new Gift(Attributes.KNOCKBACK_RESISTANCE, 0.5, add), new Gift(Attributes.ENTITY_INTERACTION_RANGE, 2.5, add),
                new Gift(Attributes.BLOCK_INTERACTION_RANGE, 2, add), new Gift(Attributes.STEP_HEIGHT, 0.5, add));
    }

    private static boolean toggle(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.form != HUMAN) {
            leave(player);
            return true;
        }
        ServerLevel level = player.serverLevel();
        Vec3 p = player.position();
        if (!level.noCollision(player, new AABB(p.x - 0.55, p.y + 0.01, p.z - 0.55, p.x + 0.55, p.y + 3.3, p.z + 0.55))) return refuse(player, "onepiecemod.ptero.noroom");
        s.form = PTERO;
        // dans le tourbillon, il ne bouge presque plus
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, BORN, 6, true, false, false));
        cool(player);
        sound(player, SoundEvents.FIRECHARGE_USE, 1.2F, 0.6F);
        EarthForm.start(level, player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || !is(player)) return true;
            if (t < BORN) {
                if (t % 5 == 0) sound(player, SoundEvents.BLAZE_SHOOT, 0.7F, 0.7F + t * 0.03F);
                level.sendParticles(ParticleTypes.FLAME, player.getX(), player.getY() + 1, player.getZ(), 5, 0.7, 0.8, 0.7, 0.04);
                return false;
            }
            if (t == BORN) hatch(player);
            if (t < BORN + 4) return false;
            lift(player);
            return true;
        });
        Powers.sync(player);
        return true;
    }

    /** La creature jaillit : la taille, la vie, les ailes. */
    private static void hatch(ServerPlayer player) {
        float part = player.getHealth() / player.getMaxHealth();
        for (Gift gift : gifts()) Powers.modifier(player.getAttribute(gift.attribute), new AttributeModifier(BODY, gift.amount, gift.how));
        player.setHealth(part * player.getMaxHealth());
        player.serverLevel().sendParticles(ParticleTypes.LAVA, player.getX(), player.getY() + 1.4, player.getZ(), 25, 0.9, 0.8, 0.9, 0);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.6F, 1.7F);
        sound(player, SoundEvents.ENDER_DRAGON_FLAP, 1.5F, 0.9F);
        if (player.onGround()) {
            player.setDeltaMovement(player.getDeltaMovement().add(0, 0.6, 0));
            player.hurtMarked = true;
        }
    }

    static void lift(ServerPlayer player) {
        player.getAbilities().setFlyingSpeed(SPEED);
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
    }

    /** Redevient humain de son plein gre, ou parce que l'eau ou le granit marin l'y obligent. */
    private static void leave(ServerPlayer player) {
        ZoanForm.cleanup(player);
        player.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
        player.serverLevel().sendParticles(ParticleTypes.FLAME, player.getX(), player.getY() + 1.2, player.getZ(), 40, 0.8, 0.9, 0.8, 0.06);
        player.serverLevel().sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1.2, player.getZ(), 20, 0.7, 0.8, 0.7, 0.03);
        sound(player, SoundEvents.FIRE_EXTINGUISH, 0.8F, 0.8F);
        Powers.sync(player);
    }

    /** Fin de la forme, quelle qu'en soit la raison : le corps d'homme revient, avec la meme part de vie, et retombe doucement. */
    static void shrink(ServerPlayer player) {
        AttributeInstance scale = player.getAttribute(Attributes.SCALE);
        if (scale == null || !scale.hasModifier(BODY)) return;
        float part = player.getHealth() / player.getMaxHealth();
        for (Gift gift : gifts()) Powers.remove(player.getAttribute(gift.attribute), BODY);
        if (player.isAlive()) player.setHealth(Math.max(0.5F, part * player.getMaxHealth()));
        player.fallDistance = 0;
        player.getAbilities().setFlyingSpeed(NORMAL_SPEED);
        if (!player.isCreative() && !player.isSpectator()) {
            player.getAbilities().flying = false;
            player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 80, 0, true, false, false));
        }
        player.onUpdateAbilities();
    }

    static void tick(ServerPlayer player, boolean off) {
        if (off) {
            leave(player);
            return;
        }
        if (player.getRemainingFireTicks() > 0) player.clearFire();
        if (player.tickCount % 10 == 0) cool(player);
        if (player.getAbilities().flying && player.tickCount % 24 == 0) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 0.4F, 1.1F);
    }

    private static void cool(ServerPlayer player) { player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 30, 0, true, false, false)); }

    // ------------------------------------------------------------------ les attaques

    /** Joue une attaque ; elle s'arrete a son heure, ou plus tot si "step" dit vrai. Perdre la forme l'arrete aussi. */
    static void act(ServerPlayer player, int form, int length, java.util.function.IntPredicate step) {
        Powers.Session s = Powers.session(player);
        s.form = form;
        Powers.sync(player);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != form || !is(player)) return true;
            if (!step.test(t) && t < length) return false;
            // une attaque peut en enchainer une autre : fondre, puis emporter
            if (s.form != form) return true;
            s.form = PTERO;
            Powers.sync(player);
            return true;
        });
    }

    /** Une rafale de feu sort du bec, la ou le joueur regarde ; on peut continuer a voler en crachant. */
    private static void breath(ServerPlayer player, Move move) {
        float damage = 5 * Skills.scale(player, move);
        Powers.Session s = Powers.session(player);
        s.form = BREATH;
        Powers.sync(player);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.2F, 1.9F);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != BREATH || !is(player)) return true;
            if (t >= FIRE_FROM && t <= FIRE_TO) {
                if (t % 3 == 0) sound(player, SoundEvents.BLAZE_SHOOT, 1.3F, 0.75F + player.getRandom().nextFloat() * 0.15F);
                if ((t - FIRE_FROM) % 5 == 2) burn(player, damage);
            }
            if (t < BREATH_TIME) return false;
            s.form = PTERO;
            Powers.sync(player);
            return true;
        });
    }

    private static void burn(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 look = player.getLookAngle(), beak = player.getEyePosition().add(look.scale(1.2)).add(0, -0.4, 0);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(beak, beak.add(look.scale(REACH))).inflate(2.5), e -> Moves.canHit(player, e))) {
            Vec3 to = e.getBoundingBox().getCenter().subtract(beak);
            double along = to.dot(look), half = e.getBbWidth() / 2;
            // un jet etroit, qui s'elargit un peu ; les grands s'y brulent plus facilement
            if (along < -0.8 || along > REACH + half || to.subtract(look.scale(along)).length() > 1 + 0.1 * along + Math.max(half, e.getBbHeight() * 0.35)) continue;
            if (level.clip(new ClipContext(beak, e.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS) continue;
            e.invulnerableTime = 0;
            if (!e.hurt(player.damageSources().playerAttack(player), damage)) continue;
            e.igniteForSeconds(5);
            level.sendParticles(ParticleTypes.FLAME, e.getX(), e.getY() + e.getBbHeight() / 2, e.getZ(), 12, half, e.getBbHeight() / 4, half, 0.05);
        }
    }

    /** Il se cabre, puis plonge la ou le joueur regarde, toujours vers le bas ; a l'arrivee, une gerbe de feu. */
    private static void dive(ServerPlayer player, Move move) {
        float damage = 14 * Skills.scale(player, move);
        Powers.Session s = Powers.session(player);
        Set<Integer> hit = new HashSet<>();
        s.form = DIVE;
        lift(player);
        Powers.sync(player);
        sound(player, SoundEvents.ENDER_DRAGON_FLAP, 1.6F, 0.8F);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != DIVE || !is(player)) return true;
            player.fallDistance = 0;
            player.hurtMarked = true;
            if (t < REAR) {
                player.setDeltaMovement(0, t < 11 ? 0.34 : 0.03, 0);
                return false;
            }
            if (t == REAR) sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.6F, 1.8F);
            ServerLevel level = player.serverLevel();
            Vec3 look = player.getLookAngle(), way = new Vec3(look.x, Math.min(look.y, -0.35), look.z).normalize(), feet = player.position().add(0, 0.3, 0);
            player.setDeltaMovement(way.scale(1.7));
            level.sendParticles(ParticleTypes.FLAME, player.getX(), player.getY() + 1.8, player.getZ(), 6, 0.7, 0.7, 0.7, 0.02);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(1).expandTowards(way.scale(2)), e -> Moves.canHit(player, e))) {
                if (hit.add(e.getId())) EarthForm.hurt(player, e, damage * 0.5F, way, 0.4);
            }
            boolean struck = level.clip(new ClipContext(feet, feet.add(way.scale(2.4)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS;
            if (!struck && t < DIVE_MAX) return false;
            s.form = PTERO;
            Powers.sync(player);
            player.setDeltaMovement(way.x * 0.3, 0.05, way.z * 0.3);
            EarthForm.start(level, player, (burst, u) -> {
                if (player.isRemoved() || !is(player)) return true;
                if (u < BURST_AT) return false;
                blaze(player, damage);
                return true;
            });
            return true;
        });
    }

    /** La gerbe de feu : tout ce qui est autour brule et recule. */
    private static void blaze(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 at = player.position();
        player.fallDistance = 0;
        level.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y + 0.8, at.z, 4, 1.2, 0.3, 1.2, 0);
        level.sendParticles(ParticleTypes.FLAME, at.x, at.y + 0.6, at.z, 90, 1.8, 0.4, 1.8, 0.16);
        level.sendParticles(ParticleTypes.LAVA, at.x, at.y + 0.5, at.z, 25, 1.6, 0.3, 1.6, 0);
        sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.4F, 1.1F);
        sound(player, SoundEvents.FIRECHARGE_USE, 1.6F, 0.6F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(BURST + 1, 3, BURST + 1), e -> Moves.canHit(player, e))) {
            Vec3 away = e.position().subtract(at).multiply(1, 0, 1);
            if (away.length() > BURST + e.getBbWidth() / 2) continue;
            e.invulnerableTime = 0;
            EarthForm.hurt(player, e, damage, away.lengthSqr() < 0.01 ? Vec3.directionFromRotation(0, player.getYRot()) : away.normalize(), 1);
            e.igniteForSeconds(5);
        }
    }

    private PteroForm() {}
}
