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
import net.minecraft.util.Mth;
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

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.IntConsumer;

/**
 * Le fruit du dragon. Sa forme animale est le dragon des tempetes lui-meme, le meme modele que le boss : on vole, on est
 * bien plus fort et plus resistant, et on se bat avec ses attaques (le souffle de feu, le pique, la foudre). Le dessin du
 * corps est cote client (DragonBody).
 */
public final class DragonForm {
    /** Ce que les clients savent (les deux bits de la forme) : homme, dragon, dragon qui crache du feu, dragon qui appelle la foudre. */
    public static final int HUMAN = 0, DRAGON = 1, BREATH = 2, STORM = 3;
    /** Les attaques sont les animations du boss, jouees une fois et demie plus vite. */
    public static final float SPEED = 1.5F;
    public static final int ACTION_TIME = 60, FIRE_FROM = 15, FIRE_TO = 45, ROAR_AT = 18;
    /** Portee du souffle et de la foudre, en blocs. */
    public static final double REACH = 16, SKY = 26;
    private static final int DIVE_TIME = 16;
    private static final ResourceLocation BODY = OnePieceMod.id("dragon_body");

    /** Le joueur est-il sous sa forme de dragon ? */
    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.DRAGON && Powers.session(player).form != HUMAN; }

    public static boolean use(ServerPlayer player, Move move) {
        if (move == Move.DRAGONFORM) return toggle(player);
        int form = Powers.session(player).form;
        if (form == HUMAN) return refuse(player, "onepiecemod.dragon.needform");
        if (form != DRAGON && move != Move.DRAGONDIVE) return refuse(player, "onepiecemod.neko.busy");
        switch (move) {
            case DRAGONBREATH -> breath(player, move);
            case DRAGONDIVE -> dive(player, move);
            case DRAGONSTORM -> storm(player, move);
            default -> { return false; }
        }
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

    /** Ce que la forme donne : une taille de dragon, le vol, dix coeurs de plus, des ecailles, des griffes qui portent loin. */
    private static List<Gift> gifts() {
        AttributeModifier.Operation add = AttributeModifier.Operation.ADD_VALUE;
        return List.of(new Gift(Attributes.SCALE, 2, AttributeModifier.Operation.ADD_MULTIPLIED_BASE), new Gift(NeoForgeMod.CREATIVE_FLIGHT, 1, add),
                new Gift(Attributes.MAX_HEALTH, 20, add), new Gift(Attributes.ARMOR, 10, add), new Gift(Attributes.ATTACK_DAMAGE, 9, add),
                new Gift(Attributes.KNOCKBACK_RESISTANCE, 0.8, add), new Gift(Attributes.ENTITY_INTERACTION_RANGE, 5, add),
                new Gift(Attributes.BLOCK_INTERACTION_RANGE, 4, add), new Gift(Attributes.STEP_HEIGHT, 1, add));
    }

    private static boolean toggle(ServerPlayer player) {
        if (Powers.session(player).form != HUMAN) {
            leave(player);
            return true;
        }
        ServerLevel level = player.serverLevel();
        Vec3 p = player.position();
        if (!level.noCollision(player, new AABB(p.x - 0.9, p.y + 0.01, p.z - 0.9, p.x + 0.9, p.y + 5.4, p.z + 0.9))) return refuse(player, "onepiecemod.dragon.noroom");
        Powers.session(player).form = DRAGON;
        float part = player.getHealth() / player.getMaxHealth();
        for (Gift gift : gifts()) Powers.modifier(player.getAttribute(gift.attribute), new AttributeModifier(BODY, gift.amount, gift.how));
        player.setHealth(part * player.getMaxHealth());
        gleam(player);
        // un eclair, un rugissement, et il quitte le sol
        StormDragon.bolt(level, p);
        level.sendParticles(ParticleTypes.CLOUD, p.x, p.y + 1.5, p.z, 60, 1.6, 1.2, 1.6, 0.06);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y + 2, p.z, 50, 1.6, 1.8, 1.6, 0.3);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 2.5F, 1.2F);
        if (player.onGround()) {
            player.setDeltaMovement(player.getDeltaMovement().add(0, 0.75, 0));
            player.hurtMarked = true;
        }
        EarthForm.start(level, player, (job, t) -> {
            if (t == 4 && is(player)) lift(player);
            return t >= 4;
        });
        Powers.sync(player);
        return true;
    }

    private static void lift(ServerPlayer player) {
        if (player.getAbilities().flying) return;
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
    }

    /** Redevient humain de son plein gre, ou parce que l'eau ou le granit marin l'y obligent. */
    private static void leave(ServerPlayer player) {
        ZoanForm.cleanup(player);
        ServerLevel level = player.serverLevel();
        level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.2, player.getZ(), 50, 1.2, 1, 1.2, 0.05);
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
        if (player.isCreative() || player.isSpectator()) return;
        player.getAbilities().flying = false;
        player.onUpdateAbilities();
        player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 80, 0, true, false, false));
    }

    static void tick(ServerPlayer player, boolean off) {
        if (off) {
            leave(player);
            return;
        }
        if (player.getRemainingFireTicks() > 0) player.clearFire();
        if (player.tickCount % 10 == 0) gleam(player);
        if (player.getAbilities().flying && player.tickCount % 36 == 0) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 0.6F, 0.7F);
    }

    private static void gleam(ServerPlayer player) { player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 30, 0, true, false, false)); }

    // ------------------------------------------------------------------ les attaques

    /** Joue une attaque animee jusqu'au bout ; mourir ou redevenir humain l'arrete. */
    private static void act(ServerPlayer player, int form, IntConsumer step) {
        Powers.Session s = Powers.session(player);
        s.form = form;
        Powers.sync(player);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != form || !is(player)) return true;
            step.accept(t);
            if (t < ACTION_TIME) return false;
            s.form = DRAGON;
            Powers.sync(player);
            return true;
        });
    }

    /** Un long jet de feu, la ou le joueur regarde ; on peut continuer a voler en crachant. */
    private static void breath(ServerPlayer player, Move move) {
        float damage = 5 * Skills.scale(player, move);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.5F, 1.6F);
        act(player, BREATH, t -> {
            if (t < FIRE_FROM || t > FIRE_TO) return;
            if (t % 3 == 0) sound(player, SoundEvents.BLAZE_SHOOT, 1.6F, 0.55F + player.getRandom().nextFloat() * 0.15F);
            if ((t - FIRE_FROM) % 5 == 2) burn(player, damage);
        });
    }

    private static void burn(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 look = player.getLookAngle(), mouth = player.getEyePosition().add(look.scale(1.6)).add(0, -1, 0);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(mouth, mouth.add(look.scale(REACH))).inflate(5), e -> Moves.canHit(player, e))) {
            Vec3 to = e.getBoundingBox().getCenter().subtract(mouth);
            double far = to.length(), off = Math.toDegrees(Math.acos(Mth.clamp(to.normalize().dot(look), -1, 1)));
            // le jet s'elargit : de pres il touche presque tout ce qui est devant
            if (far > REACH + e.getBbWidth() / 2 || far > 3 && off > 13 + 50 / far) continue;
            if (level.clip(new ClipContext(mouth, e.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS) continue;
            e.invulnerableTime = 0;
            if (e.hurt(player.damageSources().playerAttack(player), damage)) e.igniteForSeconds(5);
        }
    }

    /** Il fond droit devant et renverse tout ce qu'il traverse. */
    private static void dive(ServerPlayer player, Move move) {
        float damage = 12 * Skills.scale(player, move);
        Set<Integer> hit = new HashSet<>();
        lift(player);
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 2, 1.4F);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || !is(player)) return true;
            Vec3 look = player.getLookAngle();
            boolean over = t >= DIVE_TIME;
            player.setDeltaMovement(look.scale(over ? 0.5 : t < 3 ? 1 : 1.7));
            player.hurtMarked = true;
            player.fallDistance = 0;
            if (t % 4 == 0) sound(player, SoundEvents.ENDER_DRAGON_FLAP, 1.5F, 0.7F);
            for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(1.4).expandTowards(look.scale(2.5)), e -> Moves.canHit(player, e))) {
                if (hit.add(e.getId())) EarthForm.hurt(player, e, damage, look, 1.2);
            }
            return over;
        });
    }

    /** Un eclair annonce : l'endroit, et le moment ou il tombe. */
    private record Strike(Vec3 at, int when, boolean aimed) {}

    /** Il se dresse et rugit : trois salves d'eclairs tombent sur les ennemis les plus proches, ou la ou le joueur regarde. */
    private static void storm(ServerPlayer player, Move move) {
        float damage = 9 * Skills.scale(player, move);
        List<Strike> strikes = new ArrayList<>();
        sound(player, SoundEvents.ENDER_DRAGON_GROWL, 1.5F, 0.6F);
        act(player, STORM, t -> {
            ServerLevel level = player.serverLevel();
            if (t == ROAR_AT) {
                sound(player, SoundEvents.ENDER_DRAGON_GROWL, 4, 0.8F);
                sound(player, SoundEvents.TRIDENT_THUNDER.value(), 4, 0.8F);
            }
            if (t == ROAR_AT + 1 || t == ROAR_AT + 10 || t == ROAR_AT + 19) {
                List<LivingEntity> foes = level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(SKY), e -> Moves.canHit(player, e) && e.distanceTo(player) < SKY);
                foes.sort(Comparator.comparingDouble(player::distanceToSqr));
                for (LivingEntity e : foes.subList(0, Math.min(5, foes.size()))) strikes.add(new Strike(e.position(), t + 5, true));
                if (foes.isEmpty()) strikes.add(new Strike(player.pick(40, 1, false).getLocation(), t + 5, true));
            }
            // quelques eclairs perdus autour de lui, sans danger
            if (t > ROAR_AT && t < ROAR_AT + 27 && t % 5 == 0) {
                double a = player.getRandom().nextDouble() * Math.PI * 2, d = 5 + player.getRandom().nextDouble() * 6;
                Vec3 at = player.position().add(Math.cos(a) * d, 0, Math.sin(a) * d);
                strikes.add(new Strike(new Vec3(at.x, StormDragon.floor(level, at), at.z), t + 1, false));
            }
            for (Strike strike : List.copyOf(strikes)) {
                if (t < strike.when) {
                    if (strike.aimed) level.sendParticles(ParticleTypes.ELECTRIC_SPARK, strike.at.x, strike.at.y + 0.2, strike.at.z, 6, 0.8, 0.1, 0.8, 0.05);
                    continue;
                }
                strikes.remove(strike);
                StormDragon.bolt(level, strike.at);
                if (!strike.aimed) continue;
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(strike.at, strike.at).inflate(2.3, 3, 2.3), e -> Moves.canHit(player, e))) {
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, damage, Vec3.ZERO, 0);
                    e.igniteForSeconds(2);
                }
            }
        });
    }

    private DragonForm() {}
}
