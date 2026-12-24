package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleOptions;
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
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.IntPredicate;
import java.util.function.Predicate;

/**
 * Les attaques du phenix : une volee de plumes de feu, un pique, des chaines d'or, une tornade, un cercle de flammes qui soignent, et la
 * renaissance : un cocon, puis une explosion. Quand elle est prete, elle le sauve aussi de la mort. Prendre la forme, voler et eclairer : ZoanForm.
 * Les gestes sont dans ZoanRender, les effets dans PhoenixShow (modeles phoenix_*, sculptes dans tools/voxel/phenix.py).
 */
public final class PhoenixForm {
    /** Ce que les clients savent (trois bits) : homme, phenix, puis chacune de ses attaques. */
    public static final int HUMAN = 0, BIRD = 1, FEATHERS = 2, DIVE = 3, CHAINS = 4, TWISTER = 5, LIFE = 6, EGG = 7;
    /** Les gestes, en ticks : leur duree, et le moment ou l'attaque part. Les plumes : une salve tous les SALVO ticks. */
    public static final int FEATHERS_TIME = 24, SALVO = 6, DIVE_TIME = 32, DIVE_FROM = 6, DIVE_TO = 28, CHAINS_TIME = 16, CHAINS_AT = 5, TWISTER_TIME = 22, TWISTER_AT = 8,
            LIFE_TIME = 30, LIFE_AT = 8, EGG_TIME = 40;
    /** En blocs : le cercle de flammes, et l'explosion de la renaissance. */
    private static final double CIRCLE = 6, NOVA = 12, CRASH = 5;
    /** Combien de temps restent les chaines, la tornade et le cercle. */
    private static final int BOUND = 60, WHIRL = 80, CIRCLE_TIME = 160;
    private static final ResourceLocation CLAWS = OnePieceMod.id("phoenix_claws");
    private static final Vec3 UP = new Vec3(0, 1, 0);

    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.PHOENIX && Powers.session(player).form != HUMAN; }

    /** Dans son cocon, rien ne l'atteint. */
    static boolean safe(Player player) { return Powers.fruit(player) == Fruit.PHOENIX && Powers.session(player).form == EGG; }

    /** Le bec et les serres : cinq degats de plus et un peu plus loin ; ce qu'il touche prend feu (Powers.onDamage). */
    static void claws(ServerPlayer player, boolean on) {
        if (on) {
            Powers.modifier(player.getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(CLAWS, 5, AttributeModifier.Operation.ADD_VALUE));
            Powers.modifier(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), new AttributeModifier(CLAWS, 1.2, AttributeModifier.Operation.ADD_VALUE));
        } else {
            Powers.remove(player.getAttribute(Attributes.ATTACK_DAMAGE), CLAWS);
            Powers.remove(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), CLAWS);
        }
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity aimed) {
        int form = Powers.session(player).form;
        if (move == Move.PHOENIXFORM) {
            if (form > BIRD) return refuse(player, "onepiecemod.neko.busy");
            ZoanForm.toggle(player);
            return true;
        }
        if (form == HUMAN) return refuse(player, "onepiecemod.phoenix.needform");
        if (form != BIRD) return refuse(player, "onepiecemod.neko.busy");
        switch (move) {
            case PHOENIXFEATHERS -> feathers(player, move);
            case PHOENIXDIVE -> dive(player, move);
            case PHOENIXCHAINS -> { return chains(player, move, aimed); }
            case PHOENIXTWISTER -> twister(player, move);
            case PHOENIXLIFE -> life(player, move);
            default -> rebirth(player, move, false);
        }
        return true;
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, Vec3 at, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, at.x, at.y, at.z, sound, SoundSource.PLAYERS, volume, pitch);
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) { sound(player, player.position().add(0, 1, 0), sound, volume, pitch); }

    /** Un nuage de petites flammes, bleues et orange. */
    private static void sparks(ServerLevel level, Vec3 at, int count, double wide, double high, double speed) {
        for (ParticleOptions flame : new ParticleOptions[]{ParticleTypes.SOUL_FIRE_FLAME, ParticleTypes.FLAME}) level.sendParticles(flame, at.x, at.y, at.z, count, wide, high, wide, speed);
    }

    /** Joue une attaque ; elle s'arrete a son heure, ou plus tot si "step" dit vrai. Perdre la forme l'arrete aussi. */
    private static EarthForm.Job act(ServerPlayer player, int form, int length, IntPredicate step) {
        Powers.Session s = Powers.session(player);
        s.form = form;
        Powers.sync(player);
        return EarthForm.start(player.serverLevel(), player, (job, t) -> {
            if (player.isRemoved() || !player.isAlive() || Powers.session(player) != s || s.form != form || !is(player)) return true;
            if (!step.test(t) && t < length) return false;
            s.form = BIRD;
            Powers.sync(player);
            return true;
        });
    }

    private static boolean strike(ServerPlayer player, LivingEntity e, float damage, Vec3 way, double push, int fire) {
        if (!Moves.canHit(player, e)) return false;
        e.invulnerableTime = 0;
        if (!e.hurt(player.damageSources().playerAttack(player), damage)) return false;
        e.igniteForSeconds(fire);
        if (push > 0) {
            e.setDeltaMovement(way.x * push, Math.max(way.y * push, 0.2 + push * 0.18), way.z * push);
            e.hurtMarked = true;
        }
        return true;
    }

    /** Le sol sous ce point, jusqu'a vingt-quatre blocs plus bas ; a defaut, ce point. */
    private static Vec3 floor(ServerLevel level, Vec3 at) {
        for (int down = 0; down <= 12; down += 12) {
            int y = EarthForm.ground(level, at.x, at.y - down, at.z, down == 0 ? 2 : 0);
            if (y != EarthForm.NONE) return new Vec3(at.x, y + 1, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------ plumes de feu

    /** Trois battements d'ailes, cinq plumes a chaque fois, en eventail de plus en plus serre. */
    private static void feathers(ServerPlayer player, Move move) {
        float damage = 2.2F * Skills.scale(player, move);
        act(player, FEATHERS, FEATHERS_TIME, t -> {
            if (t < SALVO || t > 3 * SALVO || t % SALVO != 0) return false;
            Vec3 look = player.getLookAngle(), right = EarthForm.flat(player).cross(UP), heart = player.position().add(0, 1.15, 0);
            double open = Math.toRadians(14 - 3.0 * t / SALVO);
            for (int i = -2; i <= 2; i++) feather(player, heart.add(right.scale(i * 0.62)).add(look.scale(0.7)), look.scale(Math.cos(i * open)).add(right.scale(Math.sin(i * open))).normalize(), damage);
            sound(player, SoundEvents.PHANTOM_FLAP, 1.2F, 1.4F);
            sound(player, SoundEvents.BLAZE_SHOOT, 0.45F, 1.7F);
            return false;
        });
    }

    private static void feather(ServerPlayer player, Vec3 from, Vec3 way, float damage) {
        ServerLevel level = player.serverLevel();
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.FEATHER, from, way, 0.9, 0, 60);
        Vec3[] at = {from};
        EarthForm.start(level, player, (j, t) -> {
            Vec3 next = GearForm.stop(player, at[0], at[0].add(way.scale(1.6)));
            boolean wall = next.distanceToSqr(at[0]) < 1.5 * 1.5;
            LivingEntity hit = GearForm.touched(player, at[0], next, 0.4);
            at[0] = next;
            show.at(next, way);
            if (hit != null) strike(player, hit, damage, way, 0.12, 4);
            if (hit != null || wall) {
                Vec3 there = hit != null ? GearForm.near(hit, next) : next;
                ShowEntity.show(player, ShowEntity.Kind.FLARE, there, way.scale(-1), 1.3, 0, 12);
                sparks(level, there, 3, 0.15, 0.15, 0.05);
                sound(player, there, SoundEvents.FIRECHARGE_USE, 0.35F, 1.6F);
                show.discard();
                return true;
            }
            return t >= 18;
        }).onEnd = () -> show.leave(3);
    }

    // ------------------------------------------------------------------ pique ardent

    /** Il se cabre, replie ses ailes et fonce dans son enveloppe de feu ; ce qu'il heurte s'envole, et contre le sol ou un mur, il explose. */
    private static void dive(ServerPlayer player, Move move) {
        float damage = 9 * Skills.scale(player, move);
        ServerLevel level = player.serverLevel();
        Set<Integer> hit = new HashSet<>();
        Vec3[] way = {player.getLookAngle()};
        act(player, DIVE, DIVE_TIME, t -> {
            player.fallDistance = 0;
            if (t < DIVE_FROM) {
                if (t == 1) sound(player, SoundEvents.PHANTOM_SWOOP, 1.6F, 0.7F);
                GumForm.boost(player, player.getLookAngle().scale(-0.12).add(0, 0.14, 0));
                return false;
            }
            if (t == DIVE_FROM) {
                way[0] = player.getLookAngle();
                ShowEntity.wear(player, ShowEntity.Kind.PLUNGE, 0.8, 0, DIVE_TIME);
                sound(player, SoundEvents.BLAZE_SHOOT, 1.6F, 0.6F);
                sound(player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1.4F, 0.6F);
            }
            if (t >= DIVE_TO) {
                ShowEntity.drop(player, ShowEntity.Kind.PLUNGE, 4);
                return false;
            }
            // il peut courber sa course
            way[0] = way[0].scale(0.82).add(player.getLookAngle().scale(0.18)).normalize();
            Vec3 speed = way[0].scale(1.75), heart = player.position().add(0, player.getBbHeight() / 2, 0);
            GumForm.boost(player, speed);
            sparks(level, heart, 3, 0.5, 0.5, 0.02);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().expandTowards(speed).inflate(1.3, 0.8, 1.3), e -> Moves.canHit(player, e))) {
                if (hit.add(e.getId()) && strike(player, e, damage, way[0], 1, 5)) sound(player, e.position(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1F, 0.8F);
            }
            Vec3 wall = GearForm.stop(player, heart, heart.add(speed.scale(1.15)));
            // en piquant vers le bas, toucher le sol suffit ; au ras du sol, il file
            boolean landed = player.onGround() && way[0].y < -0.35;
            if (t < DIVE_FROM + 2 || !landed && wall.distanceToSqr(heart) > speed.scale(1.1).lengthSqr()) return false;
            blast(player, landed ? player.position() : wall, CRASH, 10 * Skills.scale(player, move), 0.9);
            sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 1.1F);
            GumForm.boost(player, way[0].multiply(-0.35, 0, -0.35).add(0, 0.42, 0));
            return true;
        }).onEnd = () -> ShowEntity.drop(player, ShowEntity.Kind.PLUNGE, 4);
    }

    /** Une explosion de flammes : moitie moins forte au bord. Elle ne casse aucun bloc. */
    private static void blast(ServerPlayer player, Vec3 at, double radius, float damage, double push) {
        ServerLevel level = player.serverLevel();
        ShowEntity.show(player, ShowEntity.Kind.NOVA, at, EarthForm.flat(player), radius, 0, 24);
        sparks(level, at, (int) (12 * radius), radius * 0.35, 0.6, 0.12);
        for (LivingEntity e : GearForm.around(player, at, radius, Math.max(3, radius * 0.6))) {
            Vec3 away = e.position().subtract(at).multiply(1, 0, 1);
            double far = Math.min(1, away.length() / radius);
            strike(player, e, (float) (damage * (1 - 0.5 * far)), away.lengthSqr() < 1e-4 ? EarthForm.flat(player) : away.normalize(), push, 6);
        }
    }

    // ------------------------------------------------------------------ chaines ardentes

    /** Ses chaines d'or sortent du sol et tiennent jusqu'a trois ennemis devant lui. */
    private static boolean chains(ServerPlayer player, Move move, LivingEntity aimed) {
        ServerLevel level = player.serverLevel();
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        List<LivingEntity> caught = new ArrayList<>();
        if (aimed != null && Moves.canHit(player, aimed)) caught.add(aimed);
        level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(16), e -> e != aimed && Moves.canHit(player, e) && player.hasLineOfSight(e)
                        && e.distanceTo(player) < 16 && e.getBoundingBox().getCenter().subtract(eye).normalize().dot(look) > 0.5)
                .stream().sorted(Comparator.comparingDouble(player::distanceToSqr)).limit(3 - caught.size()).forEach(caught::add);
        if (caught.isEmpty()) return refuse(player, "onepiecemod.phoenix.nobody");
        act(player, CHAINS, CHAINS_TIME, t -> {
            if (t == 1) sound(player, SoundEvents.PHANTOM_SWOOP, 1.6F, 1.5F);
            if (t == CHAINS_AT) for (LivingEntity e : caught) if (e.isAlive()) bind(player, e, 1.3F * Skills.scale(player, move));
            return false;
        });
        return true;
    }

    /** Trois secondes cloue au sol : ni bouger, ni sauter, ni frapper, et les chaines brulent. */
    private static void bind(ServerPlayer player, LivingEntity e, float damage) {
        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, BOUND, 9, true, false, true));
        e.addEffect(new MobEffectInstance(MobEffects.JUMP, BOUND, 200, true, false, false));
        e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, BOUND, 9, true, false, true));
        double size = Mth.clamp(Math.max(e.getBbWidth() / 0.75, e.getBbHeight() / 2.1), 0.7, 3.2);
        ShowEntity.on(player, ShowEntity.Kind.BIND, e, size, BOUND);
        sound(player, e.position(), SoundEvents.CHAIN_PLACE, 1.6F, 0.7F);
        sound(player, e.position(), SoundEvents.FIRECHARGE_USE, 0.7F, 1.2F);
        EarthForm.start(player.serverLevel(), player, (j, t) -> {
            if (!e.isAlive() || t >= BOUND) return true;
            e.setDeltaMovement(0, e.onGround() ? 0 : -0.45, 0);
            e.hurtMarked = true;
            if (t % 10 == 4) {
                strike(player, e, damage, UP, 0, 2);
                sound(player, e.position(), SoundEvents.CHAIN_HIT, 0.7F, 0.8F);
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ tornade de flammes

    /** Un grand battement d'ailes : la tornade part devant lui, suit le terrain, aspire et souleve ceux qu'elle rencontre. */
    private static void twister(ServerPlayer player, Move move) {
        act(player, TWISTER, TWISTER_TIME, t -> {
            if (t == 5) sound(player, SoundEvents.PHANTOM_FLAP, 2F, 0.5F);
            if (t == TWISTER_AT) whirl(player, 1.8F * Skills.scale(player, move));
            return false;
        });
    }

    private static void whirl(ServerPlayer player, float damage) {
        ServerLevel level = player.serverLevel();
        Vec3 way = EarthForm.flat(player);
        Vec3[] at = {floor(level, player.position().add(way.scale(3)))};
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.WHIRL, at[0], way, 1.15, 0, WHIRL + 20);
        sound(player, at[0], SoundEvents.BLAZE_SHOOT, 1.8F, 0.5F);
        EarthForm.start(level, player, (j, t) -> {
            boolean end = t >= WHIRL;
            Vec3 next = at[0].add(way.scale(0.4));
            int y = EarthForm.ground(level, next.x, at[0].y, next.z, 2);
            // le terrain monte trop : elle s'arrete contre la pente
            if (y != EarthForm.NONE || EarthForm.solid(level, net.minecraft.core.BlockPos.containing(next.x, at[0].y + 1, next.z)) == false) {
                at[0] = new Vec3(next.x, at[0].y + Mth.clamp((y == EarthForm.NONE ? at[0].y : y + 1) - at[0].y, -0.5, 0.5), next.z);
                show.at(at[0]);
            }
            for (LivingEntity e : GearForm.around(player, at[0], 5.2, 9)) {
                if (e.getY() < at[0].y - 3) continue;
                Vec3 to = at[0].subtract(e.position()).multiply(1, 0, 1), in = to.lengthSqr() < 0.04 ? Vec3.ZERO : to.normalize(), round = in.cross(UP);
                if (end) e.setDeltaMovement(in.scale(-0.9).add(0, 0.75, 0));
                else e.setDeltaMovement(in.scale(to.length() > 1.8 ? 0.42 : 0.05).add(round.scale(0.38)).add(way.scale(0.36)).add(0, e.getY() < at[0].y + 4 ? 0.3 : 0.02, 0));
                e.hurtMarked = true;
                e.fallDistance = 0;
                if (t % 8 == 3) strike(player, e, damage, UP, 0, 3);
            }
            if (t % 3 == 0) sparks(level, at[0].add(0, 1.5, 0), 3, 1, 1.4, 0.06);
            if (t % 12 == 6) sound(player, at[0], SoundEvents.PHANTOM_FLAP, 1.1F, 0.6F);
            if (t % 16 == 2) sound(player, at[0], SoundEvents.FIRE_AMBIENT, 1.6F, 0.8F);
            return end;
        }).onEnd = () -> show.leave(8);
    }

    // ------------------------------------------------------------------ flammes de vie

    /** Un cercle de flammes bleues au sol, huit secondes : un coeur par seconde pour lui, les autres joueurs et les betes paisibles ; jamais pour un monstre. */
    private static void life(ServerPlayer player, Move move) {
        act(player, LIFE, LIFE_TIME, t -> {
            if (t == LIFE_AT) circle(player, 2 * Skills.scale(player, move));
            return false;
        });
    }

    private static void circle(ServerPlayer player, float heal) {
        ServerLevel level = player.serverLevel();
        Vec3 at = floor(level, player.position());
        ShowEntity show = ShowEntity.show(player, ShowEntity.Kind.LIFE, at, EarthForm.flat(player), CIRCLE, 0, CIRCLE_TIME + 12);
        sound(player, at, SoundEvents.BEACON_ACTIVATE, 1.4F, 1.5F);
        sound(player, at, SoundEvents.FIRECHARGE_USE, 0.8F, 1.3F);
        EarthForm.start(level, player, (j, t) -> {
            if (t % 20 == 10) {
                Predicate<LivingEntity> inside = e -> !(e instanceof Enemy) && !e.isDeadOrDying() && Math.hypot(e.getX() - at.x, e.getZ() - at.z) <= CIRCLE;
                Set<LivingEntity> blessed = new HashSet<>(level.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(CIRCLE + 1, 5, CIRCLE + 1), inside));
                if (inside.test(player) && Math.abs(player.getY() - at.y) < 6) blessed.add(player);
                for (LivingEntity e : blessed) {
                    e.heal(heal);
                    e.clearFire();
                    e.removeEffect(MobEffects.POISON);
                    e.removeEffect(MobEffects.WITHER);
                    level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 5, 0.3, 0.4, 0.3, 0.02);
                    level.sendParticles(ParticleTypes.HEART, e.getX(), e.getY() + e.getBbHeight() + 0.3, e.getZ(), 1, 0.2, 0.1, 0.2, 0);
                }
                sound(player, at, SoundEvents.AMETHYST_BLOCK_CHIME, 1.3F, 1.1F);
            }
            return t >= CIRCLE_TIME;
        }).onEnd = () -> show.leave(12);
    }

    // ------------------------------------------------------------------ renaissance

    /** Deux secondes dans un cocon de plumes ou rien ne l'atteint, puis il renait dans une explosion qui le soigne. */
    private static void rebirth(ServerPlayer player, Move move, boolean saved) {
        ShowEntity.wear(player, ShowEntity.Kind.EGG, 1, 0, EGG_TIME + 20);
        sound(player, SoundEvents.PHANTOM_FLAP, 2F, 0.6F);
        sound(player, SoundEvents.BEACON_POWER_SELECT, 1.2F, 0.6F);
        act(player, EGG, EGG_TIME, t -> {
            player.setDeltaMovement(0, player.getAbilities().flying ? 0 : Math.min(0, player.getDeltaMovement().y), 0);
            player.hurtMarked = true;
            player.fallDistance = 0;
            // son coeur bat de plus en plus vite
            if (t == 6 || t == 16 || t == 24 || t == 31 || t == 36) {
                sound(player, SoundEvents.WARDEN_HEARTBEAT, 2F, 0.9F + t * 0.02F);
                sparks(player.serverLevel(), player.position().add(0, 1.6, 0), 6, 1.3, 1.2, 0.03);
            }
            if (t < EGG_TIME) return false;
            hatch(player, move, saved);
            return true;
        }).onEnd = () -> ShowEntity.drop(player, ShowEntity.Kind.EGG, 3);
    }

    private static void hatch(ServerPlayer player, Move move, boolean saved) {
        Vec3 heart = player.position().add(0, 1.4, 0);
        player.setHealth(saved ? Math.max(player.getHealth(), player.getMaxHealth() / 2) : player.getMaxHealth());
        player.clearFire();
        blast(player, heart, NOVA, 26 * Skills.scale(player, move), 1.5);
        ShowEntity.show(player, ShowEntity.Kind.WINGS, player.position().add(0, 1.5, 0), EarthForm.flat(player), 2.2, 0, 34);
        sound(player, SoundEvents.GENERIC_EXPLODE.value(), 2.4F, 0.7F);
        sound(player, SoundEvents.BLAZE_SHOOT, 2F, 0.5F);
        sound(player, SoundEvents.ENDER_DRAGON_FLAP, 2F, 0.8F);
    }

    /** Il allait mourir : si la renaissance est debloquee et prete, le cocon le prend a la place. Il faudra ensuite l'attendre deux fois plus longtemps. */
    static boolean reborn(ServerPlayer player) {
        Move move = Move.PHOENIXREBIRTH;
        if (!is(player) || Powers.disabled(player) || !Skills.has(player, move) || safe(player)) return false;
        Powers.Session s = Powers.session(player);
        long now = player.serverLevel().getGameTime();
        if (now < s.readyAt[move.ordinal()]) return false;
        int wait = 2 * Skills.cooldown(player, move);
        s.readyAt[move.ordinal()] = now + wait;
        if (!(player instanceof FakePlayer)) PacketDistributor.sendToPlayer(player, new Net.Cooldown(move.ordinal(), wait));
        player.setHealth(1);
        player.clearFire();
        player.removeEffect(MobEffects.POISON);
        player.removeEffect(MobEffects.WITHER);
        player.displayClientMessage(Component.translatable("onepiecemod.phoenix.reborn"), true);
        rebirth(player, move, true);
        return true;
    }

    private PhoenixForm() {}
}
