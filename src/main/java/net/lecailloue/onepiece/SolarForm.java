package net.lecailloue.onepiece;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.BlockParticleOption;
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
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.IntConsumer;

/**
 * Le fruit du titan solaire : une colonne de lumiere, et le joueur devient un colosse d'or de neuf blocs. Il pousse un cercle solaire
 * de la paume, fait trembler le sol, lance un poing geant de lumiere et s'enferme sous un dome dore. Les durees sont celles des
 * animations du modele (tools/voxel/titan_gestes.py) ; le dessin est cote client (SolarBody).
 */
public final class SolarForm {
    /** Ce que les clients savent (trois bits) : homme, titan, puis chacune de ses attaques. */
    public static final int HUMAN = 0, TITAN = 1, PALM = 2, WAVE = 3, PUNCH = 4, GUARD = 5;
    /** La transformation, en ticks : l'homme se voit jusqu'a SHOWN, le titan grandit de GROW a GROWN, c'est fini a FORMED. */
    public static final int SHOWN = 26, GROW = 27, GROWN = 38, FORMED = 64;
    /** Les attaques : leur duree, et l'instant ou le coup part. */
    public static final int PALM_TIME = 56, WAVE_TIME = 52, PUNCH_TIME = 44, HIT_AT = 15;
    /** La garde : le dome se ferme, tient six secondes, puis s'ouvre. */
    public static final int CLOSED = 18, HELD = 120, OPENING = 13;
    /** En blocs : le rayon du dome, celui de l'onde de choc, et la portee de la paume. */
    public static final double DOME = 6.2, RING = 9.5, REACH = 14;
    /** Il est 4,6 fois plus grand qu'un homme : ses yeux sont alors a la hauteur de ceux du modele. */
    private static final double TALLER = 3.6;
    private static final ResourceLocation BODY = OnePieceMod.id("solar_body");

    /** Le joueur est-il sous sa forme de titan (des le debut de la colonne de lumiere) ? */
    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.SOLAR && Powers.session(player).form != HUMAN; }

    /** Sous son dome, rien ne le blesse. */
    static boolean guarded(Player player) { return Powers.fruit(player) == Fruit.SOLAR && Powers.session(player).form == GUARD; }

    /** Le titan a-t-il fini de grandir ? */
    private static boolean grown(Player player) {
        AttributeInstance armor = player.getAttribute(Attributes.ARMOR);
        return is(player) && armor != null && armor.hasModifier(BODY);
    }

    /** Change, et pas deja en train d'attaquer. */
    static boolean ready(Player player) { return grown(player) && Powers.session(player).form == TITAN; }

    public static boolean use(ServerPlayer player, Move move) {
        if (move == Move.SOLARFORM) return toggle(player);
        int form = Powers.session(player).form;
        if (form == HUMAN) return refuse(player, "onepiecemod.solar.needform");
        // une attaque peut partir de la garde : le dome s'ouvre
        if (form != TITAN && form != GUARD || form == GUARD && move == Move.SOLARGUARD || !grown(player)) return refuse(player, "onepiecemod.neko.busy");
        switch (move) {
            case SOLARPALM -> palm(player, move);
            case SOLARWAVE -> wave(player, move);
            case SOLARPUNCH -> punch(player, move);
            default -> guard(player);
        }
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.getX(), player.getY() + player.getBbHeight() * 0.6, player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    // ------------------------------------------------------------------ la forme

    private record Gift(Holder<Attribute> attribute, double amount, AttributeModifier.Operation how) {}

    /** Ce que la forme donne, en plus de sa taille : vingt coeurs, un corps d'or, des bras immenses et de grandes enjambees. */
    private static List<Gift> gifts() {
        AttributeModifier.Operation add = AttributeModifier.Operation.ADD_VALUE;
        return List.of(new Gift(Attributes.MAX_HEALTH, 40, add), new Gift(Attributes.ARMOR, 14, add), new Gift(Attributes.ARMOR_TOUGHNESS, 6, add), new Gift(Attributes.ATTACK_DAMAGE, 14, add),
                new Gift(Attributes.KNOCKBACK_RESISTANCE, 1, add), new Gift(Attributes.ENTITY_INTERACTION_RANGE, 7, add), new Gift(Attributes.BLOCK_INTERACTION_RANGE, 6, add),
                new Gift(Attributes.STEP_HEIGHT, 2, add), new Gift(Attributes.JUMP_STRENGTH, 0.35, add), new Gift(Attributes.MOVEMENT_SPEED, 0.15, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    private static void scale(ServerPlayer player, double part) {
        Powers.modifier(player.getAttribute(Attributes.SCALE), new AttributeModifier(BODY, TALLER * part, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    private static boolean toggle(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.form != HUMAN) {
            leave(player);
            return true;
        }
        ServerLevel level = player.serverLevel();
        Vec3 p = player.position();
        if (!level.noCollision(player, new AABB(p.x - 1.4, p.y + 0.01, p.z - 1.4, p.x + 1.4, p.y + 8.4, p.z + 1.4))) return refuse(player, "onepiecemod.solar.noroom");
        s.form = TITAN;
        // dans la colonne de lumiere, il ne bouge presque plus
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, GROWN, 6, true, false, false));
        cool(player);
        sound(player, SoundEvents.BEACON_ACTIVATE, 1.6F, 0.8F);
        EarthForm.start(level, player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || !is(player)) return true;
            if (t < GROW) {
                if (t % 6 == 3) sound(player, SoundEvents.AMETHYST_BLOCK_CHIME, 1.2F, 0.6F + t * 0.035F);
                level.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.2, player.getZ(), 4, 0.9, 1.1, 0.9, 0.06);
                return false;
            }
            if (t == GROW) burst(player);
            float u = Mth.clamp((t - GROW) / (float) (GROWN - GROW), 0, 1);
            scale(player, u * u * (3 - 2 * u));
            if (t < GROWN) return false;
            float part = player.getHealth() / player.getMaxHealth();
            for (Gift gift : gifts()) Powers.modifier(player.getAttribute(gift.attribute), new AttributeModifier(BODY, gift.amount, gift.how));
            player.setHealth(part * player.getMaxHealth());
            sound(player, SoundEvents.IRON_GOLEM_STEP, 2F, 0.4F);
            return true;
        });
        Powers.sync(player);
        return true;
    }

    /** Le titan jaillit : un grand souffle d'or, qui ne fait que repousser. */
    private static void burst(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        level.sendParticles(ParticleTypes.FLASH, player.getX(), player.getY() + 2.5, player.getZ(), 1, 0, 0, 0, 0);
        level.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.5, player.getZ(), 90, 1.2, 1.6, 1.2, 0.35);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.GOLD_BLOCK.defaultBlockState()), player.getX(), player.getY() + 0.6, player.getZ(), 80, 2.2, 0.4, 2.2, 0.2);
        sound(player, SoundEvents.TOTEM_USE, 0.9F, 0.6F);
        sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 0.7F);
        for (LivingEntity e : around(player, 5)) push(e, e.position().subtract(player.position()), 1.1);
    }

    /** Redevient humain de son plein gre, ou parce que l'eau profonde ou le granit marin l'y obligent. */
    private static void leave(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        double half = player.getBbHeight() / 2;
        level.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + half, player.getZ(), 90, 1.4, half * 0.5, 1.4, 0.05);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.GOLD_BLOCK.defaultBlockState()), player.getX(), player.getY() + half, player.getZ(), 120, 1.3, half * 0.5, 1.3, 0.1);
        sound(player, SoundEvents.BEACON_DEACTIVATE, 1.4F, 1.2F);
        ZoanForm.cleanup(player);
        player.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
        Powers.sync(player);
    }

    /** Fin de la forme, quelle qu'en soit la raison : le corps d'homme revient, avec la meme part de vie. */
    static void shrink(ServerPlayer player) {
        AttributeInstance size = player.getAttribute(Attributes.SCALE);
        if (size == null || !size.hasModifier(BODY)) return;
        float part = player.getHealth() / player.getMaxHealth();
        Powers.remove(size, BODY);
        for (Gift gift : gifts()) Powers.remove(player.getAttribute(gift.attribute), BODY);
        if (player.isAlive()) player.setHealth(Math.max(0.5F, part * player.getMaxHealth()));
        player.fallDistance = 0;
    }

    static void tick(ServerPlayer player, boolean off) {
        if (off) {
            leave(player);
            return;
        }
        if (player.getRemainingFireTicks() > 0) player.clearFire();
        if (player.tickCount % 10 == 0) cool(player);
        player.fallDistance = 0;
    }

    private static void cool(ServerPlayer player) { player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 30, 0, true, false, false)); }

    // ------------------------------------------------------------------ les attaques

    /** Joue une attaque jusqu'au bout ; perdre la forme ou en lancer une autre l'arrete. */
    private static void act(ServerPlayer player, int form, int length, IntConsumer step) {
        Powers.Session s = Powers.session(player);
        s.form = form;
        Powers.sync(player);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != form || !is(player)) return true;
            step.accept(t);
            if (t < length) return false;
            s.form = TITAN;
            Powers.sync(player);
            return true;
        });
    }

    /** Ceux qu'il peut toucher, a cette distance de ses pieds. */
    private static List<LivingEntity> around(ServerPlayer player, double radius) {
        Vec3 at = player.position();
        return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius + 1, 4, radius + 1).expandTowards(0, 5, 0),
                e -> Moves.canHit(player, e) && e.position().subtract(at).horizontalDistance() <= radius + e.getBbWidth() / 2);
    }

    private static void push(LivingEntity e, Vec3 way, double force) {
        Vec3 flat = way.multiply(1, 0, 1);
        flat = flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize();
        e.setDeltaMovement(flat.x * force, 0.25 + force * 0.15, flat.z * force);
        e.hurtMarked = true;
    }

    private static boolean strike(ServerPlayer player, LivingEntity e, float damage, Vec3 way, double push) {
        e.invulnerableTime = 0;
        if (!e.hurt(player.damageSources().playerAttack(player), damage)) return false;
        if (push > 0) push(e, way, push);
        return true;
    }

    private static boolean sees(ServerLevel level, ServerPlayer player, Vec3 from, LivingEntity e) {
        return level.clip(new ClipContext(from, e.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS;
    }

    /** La paume s'ouvre : un cercle solaire pousse tout devant lui, puis brule tant qu'il reste allume. */
    private static void palm(ServerPlayer player, Move move) {
        float damage = 16 * Skills.scale(player, move);
        sound(player, SoundEvents.BEACON_POWER_SELECT, 1.6F, 0.7F);
        act(player, PALM, PALM_TIME, t -> {
            if (t < HIT_AT || t > 42) return;
            ServerLevel level = player.serverLevel();
            Vec3 look = player.getLookAngle(), hand = player.getEyePosition().add(0, -1.2, 0).add(look.scale(2.8));
            boolean first = t == HIT_AT;
            if (first) {
                sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.6F, 0.9F);
                sound(player, SoundEvents.WARDEN_SONIC_BOOM, 1F, 1.3F);
                level.sendParticles(ParticleTypes.FLASH, hand.x, hand.y, hand.z, 1, 0, 0, 0, 0);
            }
            for (int i = 0; i < (first ? 12 : 3); i++) {
                Vec3 p = hand.add(look.scale(player.getRandom().nextDouble() * REACH));
                double wide = 0.4 + p.distanceTo(hand) * 0.16;
                level.sendParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, first ? 7 : 2, wide, wide, wide, 0.03);
            }
            if (!first && (t - HIT_AT) % 5 != 0) return;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(hand, hand.add(look.scale(REACH))).inflate(6), e -> Moves.canHit(player, e))) {
                Vec3 to = e.getBoundingBox().getCenter().subtract(hand);
                double along = to.dot(look), half = Math.max(e.getBbWidth(), e.getBbHeight()) / 2;
                if (along < -1.5 || along > REACH + half || to.subtract(look.scale(along)).length() > 2.4 + 0.3 * Math.max(0, along) + half || !sees(level, player, hand, e)) continue;
                if (strike(player, e, first ? damage : damage * 0.14F, look, first ? 2.2 : 0.35)) e.igniteForSeconds(4);
            }
        });
    }

    /** Il ouvre les bras et le sol tremble : trois cercles de lumiere courent autour de lui et font voler ce qu'ils touchent. */
    private static void wave(ServerPlayer player, Move move) {
        float damage = 14 * Skills.scale(player, move);
        Set<Integer> hit = new HashSet<>();
        sound(player, SoundEvents.BEACON_POWER_SELECT, 1.6F, 0.5F);
        act(player, WAVE, WAVE_TIME, t -> {
            if (t < HIT_AT || t > HIT_AT + 16) return;
            ServerLevel level = player.serverLevel();
            if (t == HIT_AT) {
                sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.8F, 0.6F);
                sound(player, SoundEvents.TRIDENT_THUNDER.value(), 1F, 0.8F);
            }
            double left = 1 - Mth.clamp((t - HIT_AT) / 13.0, 0, 1), radius = RING * (0.12 + 0.88 * (1 - left * left * left));
            for (int i = 0; i < 14; i++) {
                double a = Math.PI * 2 * (i + player.getRandom().nextDouble()) / 14;
                level.sendParticles(ParticleTypes.END_ROD, player.getX() + Math.sin(a) * radius, player.getY() + 0.3, player.getZ() + Math.cos(a) * radius, 1, 0.1, 0.1, 0.1, 0.04);
            }
            for (LivingEntity e : around(player, radius)) if (hit.add(e.getId())) strike(player, e, damage, e.position().subtract(player.position()), 1.5);
        });
    }

    /** Le poing gauche, geant et brulant, part la ou il regarde ; il s'arrete au premier mur ou au sol. */
    private static void punch(ServerPlayer player, Move move) {
        float damage = 26 * Skills.scale(player, move);
        sound(player, SoundEvents.RAVAGER_ROAR, 1.2F, 0.6F);
        act(player, PUNCH, PUNCH_TIME, t -> {
            if (t != HIT_AT) return;
            ServerLevel level = player.serverLevel();
            Vec3 look = player.getLookAngle(), from = player.position().add(0, 5.6, 0), to = from.add(look.scale(8));
            Vec3 at = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getLocation(), way = at.subtract(from);
            level.sendParticles(ParticleTypes.FLASH, at.x, at.y, at.z, 1, 0, 0, 0, 0);
            level.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y, at.z, 5, 1.2, 1, 1.2, 0);
            level.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 60, 1, 1, 1, 0.3);
            sound(player, SoundEvents.GENERIC_EXPLODE.value(), 2F, 0.8F);
            sound(player, SoundEvents.ANVIL_LAND, 1F, 0.5F);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(from, at).inflate(4), e -> Moves.canHit(player, e))) {
                // tout ce qui est a moins de trois blocs du trajet du poing
                Vec3 center = e.getBoundingBox().getCenter();
                double along = Mth.clamp(center.subtract(from).dot(way) / Math.max(1.0E-4, way.lengthSqr()), 0.2, 1);
                if (center.distanceTo(from.add(way.scale(along))) > 3 + e.getBbWidth() / 2) continue;
                if (strike(player, e, damage, look, 2.4)) e.igniteForSeconds(4);
            }
        });
    }

    /** Les bras croises sous un dome dore : rien n'entre, ni monstre ni projectile ; les allies a l'interieur sont proteges aussi. */
    private static void guard(ServerPlayer player) {
        sound(player, SoundEvents.BEACON_ACTIVATE, 1.8F, 1.1F);
        act(player, GUARD, CLOSED + HELD, t -> {
            ServerLevel level = player.serverLevel();
            if (t % 10 == 0) player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 14, 5, true, false, false));
            if (t == CLOSED - 6) sound(player, SoundEvents.ANVIL_LAND, 0.8F, 1.4F);
            if (t < 8) return;
            Vec3 center = player.position();
            for (LivingEntity e : around(player, DOME)) {
                Vec3 out = e.position().subtract(center).multiply(1, 0, 1);
                out = (out.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : out.normalize()).scale(0.75);
                e.setDeltaMovement(out.x, 0.12, out.z);
                e.hurtMarked = true;
            }
            for (Projectile p : level.getEntitiesOfClass(Projectile.class, new AABB(center, center).inflate(DOME + 1.5, 10.5, DOME + 1.5), p -> p.getOwner() != player)) {
                Vec3 away = p.position().subtract(center.add(0, 3, 0));
                if (away.length() > 9 || p.getDeltaMovement().dot(away) > 0) continue;
                p.setDeltaMovement(away.normalize().scale(Math.max(0.6, p.getDeltaMovement().length() * 0.8)));
                p.hurtMarked = true;
                level.sendParticles(ParticleTypes.CRIT, p.getX(), p.getY(), p.getZ(), 6, 0.1, 0.1, 0.1, 0.2);
                level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.SHIELD_BLOCK, SoundSource.PLAYERS, 0.8F, 1.3F);
            }
            if (t % 10 == 0) for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(center, center).inflate(DOME, 6, DOME), e -> e != player && !(e instanceof net.minecraft.world.entity.monster.Enemy) && !Moves.canHit(player, e)))
                e.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 20, 3, true, false, true));
            if (t == CLOSED + HELD) sound(player, SoundEvents.BEACON_DEACTIVATE, 1.4F, 1.3F);
        });
    }

    private SolarForm() {}
}
