package net.lecailloue.onepiece;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.IntPredicate;

/**
 * Le fruit du predateur jurassique : un tourbillon de pixels verts, l'homme devient un hybride de lumiere, puis un grand lezard chasseur.
 * Force animale, morsure puissante, coup de queue et charge ; ses grandes attaques sont dans JuraWild. Les durees sont celles des animations du modele
 * (tools/voxel/predateur_gestes.py) ; le dessin est cote client (JuraBody).
 */
public final class JuraForm {
    /** Ce que les clients savent (quatre bits) : homme, predateur, puis chacun de ses gestes ; les six derniers sont ceux de JuraWild. */
    public static final int HUMAN = 0, BEAST = 1, BITE = 2, TAIL = 3, CHARGE = 4, ROAR = 5, CLAW = 6, LEAP = 7, LAND = 8, CALL = 9, SKY = 10;
    /** La transformation, en ticks : l'homme se voit jusqu'a SHOWN, puis l'hybride ; la bete grandit de GROW a GROWN, c'est fini a FORMED. */
    public static final int SHOWN = 18, GROW = 34, GROWN = 44, FORMED = 65;
    /** Les attaques : leur duree, et le moment ou le coup part. La machoire tient sa proie jusqu'a LET_GO. */
    public static final int BITE_TIME = 18, BITE_AT = 7, LET_GO = 13, TAIL_TIME = 19, TAIL_FROM = 6, TAIL_TO = 12, CHARGE_TIME = 32;
    /** En blocs : jusqu'ou va la gueule, et jusqu'ou balaie la queue. */
    public static final double REACH = 5.2, SWEEP = 5.4;
    /** Presque deux fois plus grand qu'un homme : ses yeux sont a la hauteur de ceux du modele. */
    private static final double TALLER = 0.95;
    private static final ResourceLocation BODY = OnePieceMod.id("jura_body");
    private static final DustParticleOptions GREEN = new DustParticleOptions(new Vector3f(0.42F, 0.95F, 0.2F), 1.4F);

    /** Le joueur est-il sous sa forme de predateur (des le debut du tourbillon) ? */
    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.JURA && Powers.session(player).form != HUMAN; }

    /** A-t-il fini de grandir ? */
    private static boolean grown(Player player) {
        AttributeInstance armor = player.getAttribute(Attributes.ARMOR);
        return is(player) && armor != null && armor.hasModifier(BODY);
    }

    /** Change, et pas deja en train d'attaquer. */
    static boolean ready(Player player) { return grown(player) && Powers.session(player).form == BEAST; }

    public static boolean use(ServerPlayer player, Move move) {
        if (move == Move.JURAFORM) return toggle(player);
        int form = Powers.session(player).form;
        if (form == HUMAN) return refuse(player, "onepiecemod.jura.needform");
        if (form != BEAST || !grown(player)) return refuse(player, "onepiecemod.neko.busy");
        switch (move) {
            case JURABITE -> bite(player, move);
            case JURATAIL -> tail(player, move);
            case JURACHARGE -> charge(player, move);
            default -> { return JuraWild.use(player, move); }
        }
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.getX(), player.getY() + player.getBbHeight() * 0.7, player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    // ------------------------------------------------------------------ la forme

    private record Gift(Holder<Attribute> attribute, double amount, AttributeModifier.Operation how) {}

    /** Ce que la forme donne, en plus de sa taille : huit coeurs, des ecailles, la force animale et la vitesse terrestre. */
    private static List<Gift> gifts() {
        AttributeModifier.Operation add = AttributeModifier.Operation.ADD_VALUE;
        return List.of(new Gift(Attributes.MAX_HEALTH, 16, add), new Gift(Attributes.ARMOR, 8, add), new Gift(Attributes.ARMOR_TOUGHNESS, 3, add), new Gift(Attributes.ATTACK_DAMAGE, 8, add), new Gift(Attributes.ATTACK_KNOCKBACK, 0.8, add),
                new Gift(Attributes.KNOCKBACK_RESISTANCE, 0.7, add), new Gift(Attributes.ENTITY_INTERACTION_RANGE, 2.2, add), new Gift(Attributes.BLOCK_INTERACTION_RANGE, 1.5, add), new Gift(Attributes.STEP_HEIGHT, 1, add),
                new Gift(Attributes.JUMP_STRENGTH, 0.2, add), new Gift(Attributes.SAFE_FALL_DISTANCE, 7, add), new Gift(Attributes.MOVEMENT_SPEED, 0.6, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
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
        if (!level.noCollision(player, new AABB(p.x - 0.6, p.y + 0.01, p.z - 0.6, p.x + 0.6, p.y + 3.55, p.z + 0.6))) return refuse(player, "onepiecemod.jura.noroom");
        s.form = BEAST;
        // dans le tourbillon, il ne bouge presque plus
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, GROWN, 6, true, false, false));
        sound(player, SoundEvents.BEACON_POWER_SELECT, 1.3F, 0.7F);
        EarthForm.start(level, player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || !is(player)) return true;
            if (t < GROW) {
                if (t % 5 == 2) sound(player, SoundEvents.EXPERIENCE_ORB_PICKUP, 0.7F, 0.5F + t * 0.03F);
                if (t == SHOWN) sound(player, SoundEvents.WARDEN_ROAR, 0.8F, 1.7F);
                level.sendParticles(GREEN, player.getX(), player.getY() + 1.1, player.getZ(), 5, 0.8, 1, 0.8, 0);
                return false;
            }
            if (t == GROW) {
                level.sendParticles(GREEN, player.getX(), player.getY() + 1.6, player.getZ(), 90, 1.2, 1.4, 1.2, 0);
                level.sendParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + 1.6, player.getZ(), 30, 1.3, 1.4, 1.3, 0);
                sound(player, SoundEvents.GENERIC_EXPLODE.value(), 0.7F, 1.3F);
            }
            if (t == GROWN + 1) {
                sound(player, SoundEvents.RAVAGER_ROAR, 2F, 0.7F);
                sound(player, SoundEvents.ENDER_DRAGON_GROWL, 0.7F, 1.4F);
                // son cri fait reculer ceux qui sont tout pres
                for (LivingEntity e : around(player, 5)) push(e, e.position().subtract(player.position()), 1);
                return true;
            }
            float u = Mth.clamp((t - GROW) / (float) (GROWN - GROW), 0, 1);
            scale(player, u * u * (3 - 2 * u));
            if (t == GROWN) {
                float part = player.getHealth() / player.getMaxHealth();
                for (Gift gift : gifts()) Powers.modifier(player.getAttribute(gift.attribute), new AttributeModifier(BODY, gift.amount, gift.how));
                player.setHealth(part * player.getMaxHealth());
            }
            return false;
        });
        Powers.sync(player);
        return true;
    }

    /** Redevient humain de son plein gre, ou parce que l'eau profonde ou le granit marin l'y obligent. */
    private static void leave(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        double half = player.getBbHeight() / 2;
        level.sendParticles(GREEN, player.getX(), player.getY() + half, player.getZ(), 110, 0.9, half * 0.5, 0.9, 0);
        level.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + half, player.getZ(), 24, 0.7, half * 0.4, 0.7, 0.03);
        sound(player, SoundEvents.BEACON_DEACTIVATE, 1.1F, 1.5F);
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

    static void tick(ServerPlayer player, boolean off) { if (off) leave(player); }

    // ------------------------------------------------------------------ les attaques

    /** Joue une attaque ; elle s'arrete a son heure, ou plus tot si "step" dit vrai. Perdre la forme l'arrete aussi. */
    static void act(ServerPlayer player, int form, int length, IntPredicate step) {
        Powers.Session s = Powers.session(player);
        s.form = form;
        Powers.sync(player);
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != form || !is(player)) return true;
            if (!step.test(t) && t < length) return false;
            // une attaque peut en enchainer une autre : le bond, puis le choc
            if (s.form != form) return true;
            s.form = BEAST;
            Powers.sync(player);
            return true;
        });
    }

    /** Ceux qu'il peut toucher, a cette distance de ses pieds. */
    private static List<LivingEntity> around(ServerPlayer player, double radius) {
        Vec3 at = player.position();
        return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius + 1, 2, radius + 1).expandTowards(0, 2, 0),
                e -> Moves.canHit(player, e) && e.position().subtract(at).horizontalDistance() <= radius + e.getBbWidth() / 2);
    }

    private static void push(LivingEntity e, Vec3 way, double force) {
        Vec3 flat = way.multiply(1, 0, 1);
        flat = flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize();
        e.setDeltaMovement(flat.x * force, 0.22 + force * 0.14, flat.z * force);
        e.hurtMarked = true;
    }

    private static boolean strike(ServerPlayer player, LivingEntity e, float damage, Vec3 way, double push) {
        e.invulnerableTime = 0;
        if (!e.hurt(player.damageSources().playerAttack(player), damage)) return false;
        if (push > 0) push(e, way, push);
        return true;
    }

    private static Vec3 flat(ServerPlayer player) { return Vec3.directionFromRotation(0, player.getYRot()); }

    /** Le plus proche de l'axe du regard, a portee de gueule. */
    private static LivingEntity prey(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        LivingEntity best = null;
        double score = 0.55;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(REACH + 1), e -> Moves.canHit(player, e))) {
            // le point de son corps le plus proche de la gueule : un petit monstre au pied du predateur compte aussi
            AABB box = e.getBoundingBox();
            Vec3 near = new Vec3(Mth.clamp(eye.x, box.minX, box.maxX), Mth.clamp(eye.y, box.minY, box.maxY), Mth.clamp(eye.z, box.minZ, box.maxZ)), to = near.subtract(eye), center = box.getCenter().subtract(eye);
            if (to.length() > REACH || level.clip(new ClipContext(eye, box.getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS) continue;
            double dot = Math.max(center.normalize().dot(look), to.lengthSqr() < 1.0E-4 ? 1 : to.normalize().dot(look));
            // ce qui est juste devant ses pattes est a portee, meme sans baisser les yeux
            Vec3 ahead = e.position().subtract(player.position()).multiply(1, 0, 1);
            if (ahead.length() < 4.2 && ahead.lengthSqr() > 1.0E-4) dot = Math.max(dot, ahead.normalize().dot(flat(player)) - 0.15);
            if (dot > score) {
                score = dot;
                best = e;
            }
        }
        return best;
    }

    /** Il bondit, sa gueule claque sur la proie, la secoue, puis la jette. */
    private static void bite(ServerPlayer player, Move move) {
        float damage = 20 * Skills.scale(player, move);
        LivingEntity[] held = {null};
        sound(player, SoundEvents.RAVAGER_AMBIENT, 1.4F, 0.8F);
        act(player, BITE, BITE_TIME, t -> {
            ServerLevel level = player.serverLevel();
            Vec3 way = flat(player);
            if (t == BITE_AT - 2 && player.onGround()) {
                player.setDeltaMovement(way.x * 0.7, 0.12, way.z * 0.7);
                player.hurtMarked = true;
            }
            if (t == BITE_AT) {
                Vec3 mouth = player.getEyePosition().add(way.scale(2.4)).add(0, -0.7, 0);
                sound(player, SoundEvents.EVOKER_FANGS_ATTACK, 2F, 0.6F);
                sound(player, SoundEvents.RAVAGER_ATTACK, 1.6F, 0.8F);
                level.sendParticles(ParticleTypes.CRIT, mouth.x, mouth.y, mouth.z, 24, 0.6, 0.5, 0.6, 0.3);
                LivingEntity e = prey(player);
                if (e != null && strike(player, e, damage, way, 0)) {
                    e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2));
                    player.heal(4);
                    held[0] = e;
                }
            }
            LivingEntity e = held[0];
            if (e == null || !e.isAlive() || t <= BITE_AT) return false;
            // les petites proies restent dans la gueule, ballottees de gauche a droite
            boolean small = e.getBbWidth() < 1.7F && e.getMaxHealth() <= 120;
            if (t < LET_GO) {
                if (small) {
                    Vec3 side = new Vec3(-way.z, 0, way.x), at = player.position().add(way.scale(3)).add(side.scale(0.8 * Math.sin((t - BITE_AT) * 1.8))).add(0, 1.5 - e.getBbHeight() * 0.35, 0);
                    Vec3 go = at.subtract(e.position());
                    e.setDeltaMovement(go.scale(Math.min(1, 1.1 / Math.max(0.01, go.length()))));
                    e.hurtMarked = true;
                    e.fallDistance = 0;
                }
                if ((t - BITE_AT) % 2 == 0) strike(player, e, damage * 0.15F, way, 0);
            } else if (t == LET_GO) push(e, way, small ? 1.5 : 0.7);
            return false;
        });
    }

    /** Il tourne sur lui-meme : la queue fauche tout autour. */
    private static void tail(ServerPlayer player, Move move) {
        float damage = 13 * Skills.scale(player, move);
        Set<Integer> hit = new HashSet<>();
        sound(player, SoundEvents.RAVAGER_STEP, 1.6F, 0.6F);
        act(player, TAIL, TAIL_TIME, t -> {
            if (t < TAIL_FROM || t > TAIL_TO) return false;
            ServerLevel level = player.serverLevel();
            if (t == TAIL_FROM) {
                sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 2F, 0.5F);
                sound(player, SoundEvents.PHANTOM_FLAP, 1.6F, 0.6F);
            }
            for (int i = 0; i < 8; i++) {
                double a = player.getRandom().nextDouble() * Math.PI * 2, r = SWEEP * (0.6 + 0.4 * player.getRandom().nextDouble());
                BlockState ground = level.getBlockState(player.blockPosition().below());
                if (!ground.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), player.getX() + Math.cos(a) * r, player.getY() + 0.2, player.getZ() + Math.sin(a) * r, 3, 0.3, 0.1, 0.3, 0.1);
            }
            for (LivingEntity e : around(player, SWEEP)) if (hit.add(e.getId()) && strike(player, e, damage, e.position().subtract(player.position()), 1.9))
                sound(player, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.4F, 0.7F);
            return false;
        });
    }

    /** Il fonce tete baissee la ou il regarde, et renverse ce qu'il touche ; un mur l'arrete net. */
    private static void charge(ServerPlayer player, Move move) {
        float damage = 15 * Skills.scale(player, move);
        Set<Integer> hit = new HashSet<>();
        Vec3[] last = {player.position()};
        sound(player, SoundEvents.RAVAGER_ROAR, 1.6F, 1F);
        act(player, CHARGE, CHARGE_TIME, t -> {
            ServerLevel level = player.serverLevel();
            Vec3 way = flat(player);
            double speed = 0.95 * Math.min(1, (t + 2) / 6.0);
            player.setDeltaMovement(way.x * speed, Math.min(player.getDeltaMovement().y, 0.1), way.z * speed);
            player.hurtMarked = true;
            player.fallDistance = 0;
            if (t % 3 == 0) sound(player, SoundEvents.RAVAGER_STEP, 1.3F, 0.7F + 0.1F * (t % 2));
            BlockState ground = level.getBlockState(player.blockPosition().below());
            if (!ground.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), player.getX(), player.getY() + 0.1, player.getZ(), 10, 0.7, 0.1, 0.7, 0.2);
            // une boite de trois blocs devant lui
            Vec3 front = player.position().add(way.scale(1.8));
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(front, front).inflate(1.6, 0, 1.6).expandTowards(0, 3.2, 0), e -> Moves.canHit(player, e))) {
                if (!hit.add(e.getId())) continue;
                Vec3 side = new Vec3(-way.z, 0, way.x);
                double aside = e.position().subtract(player.position()).dot(side) < 0 ? -0.6 : 0.6;
                if (strike(player, e, damage, way.add(side.scale(aside)), 1.7)) sound(player, SoundEvents.RAVAGER_ATTACK, 1.4F, 0.9F);
            }
            // arrete par un mur : le choc secoue ceux qui sont autour
            boolean stuck = t > 8 && player.horizontalCollision && player.position().subtract(last[0]).horizontalDistance() < 0.12;
            last[0] = player.position();
            if (!stuck) return false;
            sound(player, SoundEvents.GENERIC_EXPLODE.value(), 0.9F, 1.1F);
            level.sendParticles(ParticleTypes.CLOUD, front.x, front.y + 1.4, front.z, 24, 0.7, 0.8, 0.7, 0.1);
            for (LivingEntity e : around(player, 3.6)) if (hit.add(e.getId())) strike(player, e, damage * 0.6F, e.position().subtract(player.position()), 1.2);
            return true;
        });
    }

    private JuraForm() {}
}
