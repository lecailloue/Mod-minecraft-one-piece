package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;


/**
 * Le fruit de caoutchouc. Passif : seules les lames blessent, et manger soigne. Premiere forme : cinq techniques
 * avec des membres qui s'etirent ; deuxieme forme (apres les avoir toutes essayees) : plus rapide et cinq
 * techniques plus lourdes ; la troisieme est dans GearForm. Tout est pilote ici, par machine a etats ; les membres sont des GumEntity.
 */
public final class GumForm {
    private static final String USED = "onepiecemod_gum_used";
    private static final int R_ARM = 0, L_ARM = 1, R_LEG = 2, L_LEG = 3;
    private static final PartEntity.Limb[] LIMBS = {PartEntity.Limb.RIGHT_ARM, PartEntity.Limb.LEFT_ARM, PartEntity.Limb.RIGHT_LEG, PartEntity.Limb.LEFT_LEG};

    public static void register() {
        NeoForge.EVENT_BUS.addListener((LivingIncomingDamageEvent event) -> {
            // le coup de grace apres le poing geant : plus d'attaque pendant dix secondes
            if (event.getSource().getEntity() instanceof ServerPlayer attacker && Powers.fruit(attacker) == Fruit.GOMU
                    && Powers.session(attacker).noAttack > 0) event.setCanceled(true);
            // gonfle comme un ballon, il frappe moins fort
            else if (event.getSource().getEntity() instanceof ServerPlayer big && Powers.fruit(big) == Fruit.GOMU && Powers.session(big).big > 0) event.setAmount(event.getAmount() * GearForm.BIG_FORCE);
        });
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.HIGH, SnakeForm::foresee);
        NeoForge.EVENT_BUS.addListener(GearForm::deflect);
        NeoForge.EVENT_BUS.addListener(GumForm::punch);
        // manger soigne
        NeoForge.EVENT_BUS.addListener((LivingEntityUseItemEvent.Finish event) -> {
            if (event.getEntity() instanceof ServerPlayer player && Powers.fruit(player) == Fruit.GOMU) {
                var food = event.getItem().getFoodProperties(player);
                if (food != null && food.nutrition() > 0) {
                    player.heal(food.nutrition());
                    player.serverLevel().sendParticles(ParticleTypes.HEART, player.getX(), player.getY() + 1.6, player.getZ(), 3, 0.3, 0.2, 0.3, 0);
                }
            }
        });
    }

    // ------------------------------------------------------------------ regles

    public static boolean gearTwo(Move move) {
        return move == Move.GUMCATAPULT || move == Move.GUMRAM || move == Move.GUMSAW || move == Move.GUMCLAP || move == Move.GUMGIANT;
    }

    private static boolean channel(Move move) { return move == Move.GUMCATAPULT || move == Move.GUMSAW || move == Move.GUMCLAP; }

    private static int bit(Move move) {
        return switch (move) {
            case GUMPISTOL -> 1; case GUMROCKET -> 2; case GUMGATLING -> 4; case GUMWHIP -> 8; case GUMTORNADO -> 16;
            default -> 0;
        };
    }

    public static final int ALL_USED = 31;

    public static int used(ServerPlayer player) { return player.getPersistentData().getInt(USED); }

    public static void setUsed(ServerPlayer player, int mask) { player.getPersistentData().putInt(USED, mask); }

    /** Pourquoi cette technique est refusee (cle de texte), ou null. */
    public static String refusal(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (s.noAttack > 0) return "onepiecemod.gum.stunned";
        if (s.gumMove != null || s.gearMove != null) return "onepiecemod.gum.busy";
        if (move == Move.GUMGEAR) return s.gear == 0 && !FreeRule.on(player) && (used(player) & ALL_USED) != ALL_USED ? "onepiecemod.gum.needused" : null;
        if (gearTwo(move) && s.gear == 0) return "onepiecemod.gum.needgear";
        return GearForm.refusal(player, s, move);
    }

    /** Relancer une technique qu'on maintient la lance ou l'arrete. Vrai si c'etait le cas. */
    public static boolean release(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (GearForm.release(player, move)) return true;
        if (s.gumMove != move || !channel(move)) return false;
        if (move == Move.GUMSAW) finish(player, s);
        else if (!s.gumFire) fire(player, s);
        return true;
    }

    public static void start(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        setUsed(player, used(player) | bit(move));
        if (move == Move.GUMGEAR) {
            if (s.gear == 2) GearForm.leave(player, 0);
            else s.gear = s.gear == 0 ? 1 : 0;
            ServerLevel level = player.serverLevel();
            if (s.gear == 0) level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.2, player.getZ(), 16, 0.35, 0.35, 0.35, 0.05);
            level.playSound(null, player.blockPosition(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.PLAYERS, 1F, s.gear == 1 ? 0.7F : 1.3F);
            if (s.gear == 1) {
                level.playSound(null, player.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.7F, 0.6F);
                GearForm.tell(player, "onepiecemod.gum.dash");
            }
            Powers.sync(player);
            return;
        }
        s.gumMove = move;
        s.gumTick = 0;
        s.gumFire = false;
        s.gumCharge = 0;
        s.gumTarget = null;
        s.gumHit.clear();
        s.gumVec = Vec3.directionFromRotation(0, player.getYRot());
        s.gumYaw = player.getYRot();
        switch (move) {
            case GUMROCKET -> beginRocket(player, s);
            case GUMRAM -> {
                s.gumTarget = nearest(player, 20);
            }
            case GUMGIANT -> {
                Vec3 way = flat(player);
                player.setDeltaMovement(way.x * 0.25, 1.25, way.z * 0.25);
                player.hurtMarked = true;
            }
            default -> { }
        }
    }

    public static void cleanup(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        GearForm.cleanup(player);
        s.noAttack = 0;
        finish(player, s);
        dropLimbs(s, 0);
    }

    private static void finish(ServerPlayer player, Powers.Session s) {
        s.gumMove = null;
        s.gumFire = false;
        s.gumTarget = null;
        Powers.sync(player);
    }

    // ------------------------------------------------------------------ chaque tick

    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        s.limbMask = s.snakeArms;
        if (s.noAttack > 0) {
            s.noAttack--;
            player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 5, 9, true, false, false));
        }
        if (off && s.gumMove != null) finish(player, s);
        GearForm.tick(player, s, off);
        GearForm.arms(player, s, off);
        if (s.gear > 0 && !off) {
            if (player.tickCount % 10 == 0) {
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 30, s.snake ? SnakeForm.SPEED : 2, true, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED, 30, s.snake ? SnakeForm.HASTE : 2, true, false, false));
            }
        }
        rush(player, s, off);
        if (s.gumMove != null) {
            int t = s.gumTick++;
            switch (s.gumMove) {
                case GUMPISTOL -> pistol(player, s, t);
                case GUMROCKET -> rocket(player, s, t);
                case GUMGATLING -> gatling(player, s, t);
                case GUMWHIP -> whip(player, s, t);
                case GUMTORNADO -> tornado(player, s, t);
                case GUMCATAPULT -> catapult(player, s, t);
                case GUMRAM -> ram(player, s, t);
                case GUMSAW -> saw(player, s, t);
                case GUMCLAP -> clap(player, s, t);
                case GUMGIANT -> giant(player, s, t);
                default -> finish(player, s);
            }
        }
        dropLimbs(s, s.limbMask);
        int flags = s.limbMask | (s.gumMove == Move.GUMSAW ? 16 : 0) | (s.gear > 0 ? 32 : 0) | GearForm.look(s) << 6 | (s.snake ? 256 : 0);
        if (flags != s.gumFlags) {
            s.gumFlags = flags;
            Powers.sync(player);
        }
    }

    // ------------------------------------------------------------------ aides

    private static Vec3 flat(ServerPlayer player) {
        Vec3 look = player.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0, look.z);
        return flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize();
    }

    private static Vec3 right(ServerPlayer player) { return Vec3.directionFromRotation(0, player.getYRot() + 90); }

    private static Vec3 shoulder(ServerPlayer player, int idx) {
        double side = idx == R_ARM || idx == R_LEG ? 0.32 : -0.32;
        return player.position().add(right(player).scale(side)).add(0, idx < 2 ? 1.4 : 0.75, 0);
    }

    private static void limb(ServerPlayer player, Powers.Session s, int idx, Vec3 dir, float length, float thick) {
        GumEntity gum = s.limbs[idx];
        if (gum == null || gum.isRemoved()) {
            gum = GumEntity.create(player, LIMBS[idx]);
            s.limbs[idx] = gum;
        }
        gum.aim(shoulder(player, idx), dir, length, thick);
        s.limbMask |= 1 << idx;
    }

    private static void dropLimbs(Powers.Session s, int keep) {
        for (int i = 0; i < 4; i++) {
            if ((keep & (1 << i)) == 0 && s.limbs[i] != null) {
                s.limbs[i].discard();
                s.limbs[i] = null;
            }
        }
    }

    private static LivingEntity nearest(ServerPlayer player, double range) {
        LivingEntity best = null;
        double bestDistance = range * range;
        for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range))) {
            if (!Moves.canHit(player, target)) continue;
            double d = target.distanceToSqr(player);
            if (d < bestDistance) {
                bestDistance = d;
                best = target;
            }
        }
        return best;
    }

    private static LivingEntity onRay(ServerPlayer player, Vec3 from, Vec3 dir, double range, double radius) {
        LivingEntity best = null;
        double bestT = range + 1;
        AABB box = new AABB(from, from.add(dir.scale(range))).inflate(radius + 1);
        for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, box)) {
            if (!Moves.canHit(player, target)) continue;
            Vec3 v = target.getBoundingBox().getCenter().subtract(from);
            double t = v.dot(dir);
            if (t < 0 || t > range + target.getBbWidth()) continue;
            double perpendicular = v.subtract(dir.scale(t)).length();
            if (perpendicular <= radius + target.getBbWidth() * 0.5 + target.getBbHeight() * 0.25 && t < bestT) {
                bestT = t;
                best = target;
            }
        }
        return best;
    }

    static void hurt(ServerPlayer player, LivingEntity target, float damage, double push, Vec3 way, boolean rapid) {
        if (!Moves.canHit(player, target)) return;
        if (rapid) target.invulnerableTime = 0;
        target.hurt(player.damageSources().playerAttack(player), damage);
        target.setDeltaMovement(target.getDeltaMovement().add(way.x * push, 0.2 + push * 0.12, way.z * push));
        target.hurtMarked = true;
    }

    /** Un coup qui se voit : l'impact en 3D de la forme ou il est, devant l'ennemi. */
    private static void hit(ServerPlayer player, LivingEntity target, float damage, double push, Vec3 way, boolean rapid, double size) {
        if (!Moves.canHit(player, target)) return;
        GearForm.blow(player, GearForm.near(target, player.getEyePosition()), way, size);
        hurt(player, target, damage, push, way, rapid);
    }

    /** Un simple coup de poing a mains nues, dans n'importe quelle forme : le meme impact, plus gros si le coup est bien charge. */
    private static void punch(AttackEntityEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || Powers.fruit(player) != Fruit.GOMU) return;
        Powers.Session s = Powers.session(player);
        boolean off = Powers.disabled(player);
        // les degats se lisent juste apres : l'objet qu'il tient a pu changer depuis le dernier tick
        GearForm.arms(player, s, off);
        if (off || !(event.getTarget() instanceof LivingEntity e) || !player.getMainHandItem().isEmpty() || !Moves.canHit(player, e)) return;
        double size = switch (GearForm.style(s)) {
            case GearForm.STAR -> 0.55;
            case GearForm.JET, GearForm.RED -> 0.62;
            default -> 1.15;
        };
        // la ou il vise
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle(), at = e.getBoundingBox().clip(eye, eye.add(look.scale(16))).orElse(GearForm.near(e, eye));
        GearForm.blow(player, at, look, size * (0.6 + 0.4 * player.getAttackStrengthScale(0.5F)));
        player.serverLevel().playSound(null, e.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 0.9F, s.gear == 0 ? 1.3F : 1F);
        player.serverLevel().playSound(null, e.blockPosition(), SoundEvents.SLIME_ATTACK, SoundSource.PLAYERS, 0.7F, 1.4F - 0.25F * s.gear);
    }

    /** Des bouffees de vapeur blanche (client/SteamPuff). */
    private static void steam(ServerLevel level, Vec3 at, int many, double wide, double high) { level.sendParticles(OnePieceMod.STEAM.get(), at.x, at.y, at.z, many, wide, high, wide, 0.03); }

    /** Chaque forme frappe un quart plus fort que la precedente. */
    static float power(ServerPlayer player, Move move) { return Skills.scale(player, move) * (1F + 0.25F * Powers.session(player).gear); }

    static void boost(ServerPlayer player, Vec3 velocity) {
        player.setDeltaMovement(velocity);
        player.hurtMarked = true;
        player.fallDistance = 0;
    }

    // ------------------------------------------------------------------ premiere forme

    /** Pistolet : le bras file tout droit sur cinq blocs. */
    private static void pistol(ServerPlayer player, Powers.Session s, int t) {
        Vec3 look = player.getLookAngle();
        float length = t <= 3 ? 5F * (t + 1) / 4F : t == 4 ? 5F : 5F * Math.max(0, 8 - t) / 4F;
        limb(player, s, R_ARM, look, Math.max(0.6F, length), 1F);
        if (t == 3) {
            LivingEntity target = onRay(player, shoulder(player, R_ARM), look, 5.4, 0.5);
            if (target != null) hit(player, target, 6F * power(player, Move.GUMPISTOL), 0.9, look, false, 0.85);
            player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1F, 0.6F);
        }
        if (t >= 9) finish(player, s);
    }

    private static void beginRocket(ServerPlayer player, Powers.Session s) {
        s.gumTarget = nearest(player, 18);
        Vec3 eye = player.getEyePosition();
        if (s.gumTarget != null) {
            s.gumPoint = s.gumTarget.getBoundingBox().getCenter();
            return;
        }
        Vec3 look = player.getLookAngle();
        // le sol devant, un peu plus bas que le regard
        Vec3 aim = new Vec3(look.x, Math.min(look.y, -0.25), look.z).normalize();
        HitResult hit = player.level().clip(new ClipContext(eye, eye.add(aim.scale(14)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        s.gumPoint = hit.getType() != HitResult.Type.MISS ? hit.getLocation() : player.position().add(flat(player).scale(9));
    }

    /** Fusee : les deux bras s'accrochent a l'ennemi ou au sol, et on est projete. */
    private static void rocket(ServerPlayer player, Powers.Session s, int t) {
        if (s.gumTarget != null && s.gumTarget.isAlive()) s.gumPoint = s.gumTarget.getBoundingBox().getCenter();
        Vec3 from = player.position().add(0, 1.2, 0);
        Vec3 to = s.gumPoint.subtract(from);
        double distance = to.length();
        Vec3 dir = distance < 1.0E-3 ? player.getLookAngle() : to.normalize();
        float length = (float) Math.min(26, t < 4 ? distance * (t + 1) / 4 : distance);
        limb(player, s, R_ARM, s.gumPoint.subtract(shoulder(player, R_ARM)), Math.max(0.6F, length), 1F);
        limb(player, s, L_ARM, s.gumPoint.subtract(shoulder(player, L_ARM)), Math.max(0.6F, length), 1F);
        if (t < 4) return;
        if (s.gumTarget != null) {
            boost(player, dir.scale(2.3).add(0, 0.12, 0));
            if (distance < 2.4 || t > 30) {
                if (distance < 2.8) hit(player, s.gumTarget, 8F * power(player, Move.GUMROCKET), 1.1, dir, false, 1.1);
                finish(player, s);
            }
        } else {
            if (t == 4) {
                Vec3 way = flat(player);
                boost(player, new Vec3(way.x * 3.1, 0.85, way.z * 3.1));
            }
            if (t >= 14 || distance > 26) finish(player, s);
        }
    }

    /** Rafale : une pluie de coups de poing pendant trois secondes. */
    private static void gatling(ServerPlayer player, Powers.Session s, int t) {
        Vec3 look = player.getLookAngle();
        Vec3 right = right(player);
        Vec3 wobble = right.scale(Math.sin(t * 1.9) * 0.18).add(0, Math.cos(t * 2.3) * 0.12, 0);
        int active = (t / 2) % 2 == 0 ? R_ARM : L_ARM;
        limb(player, s, active, look.add(wobble), 3.6F, 1F);
        limb(player, s, 1 - active, look.subtract(wobble), 1.2F, 1F);
        Vec3 v = player.getDeltaMovement();
        player.setDeltaMovement(v.x * 0.3, v.y, v.z * 0.3);
        player.hurtMarked = true;
        if (t % 2 == 0) {
            Vec3 from = player.getEyePosition();
            for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.4, 1.6, 4.4))) {
                Vec3 to = target.getBoundingBox().getCenter().subtract(from);
                if (to.length() > 4.6 || to.normalize().dot(look) < 0.65) continue;
                hit(player, target, 1.6F * power(player, Move.GUMGATLING), 0.15, look, true, 0.36 + 0.14 * player.getRandom().nextDouble());
            }
            player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 0.6F, 1.4F);
        }
        if (t >= 60) finish(player, s);
    }

    /** Fouet : un coup de pied horizontal qui balaye, puis un coup vertical qui est toujours un critique. */
    private static void whip(ServerPlayer player, Powers.Session s, int t) {
        float yaw = s.gumYaw;
        if (t < 10) {
            float angle = -70F + 140F * t / 9F;
            Vec3 dir = Vec3.directionFromRotation(0, yaw + angle);
            limb(player, s, R_LEG, dir, 5F, 1F);
            for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(5.6, 1.5, 5.6))) {
                Vec3 to = target.position().subtract(player.position());
                if (to.lengthSqr() < 0.01 || to.horizontalDistance() > 5.8 || to.normalize().dot(dir) < 0.8 || s.gumHit.contains(target.getId())) continue;
                s.gumHit.add(target.getId());
                hit(player, target, 7F * power(player, Move.GUMWHIP), 1.0, dir, false, 0.75);
            }
            if (t == 0) player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1F, 0.8F);
        } else {
            int u = t - 10;
            // le talon s'arrete sur le sol, devant lui
            float pitch = -85F + 94F * Math.min(1F, u / 6F);
            Vec3 dir = Vec3.directionFromRotation(pitch, yaw);
            limb(player, s, R_LEG, dir, 5F, 1F);
            if (u == 6) {
                Vec3 tip = shoulder(player, R_LEG).add(dir.scale(4.6));
                ServerLevel level = player.serverLevel();
                for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, new AABB(tip, tip).inflate(2.6, 2.2, 2.6))) {
                    hurt(player, target, 9F * 1.5F * power(player, Move.GUMWHIP), 0.8, flat(player), false);
                }
                GearForm.blow(player, tip, new Vec3(0, -1, 0), 1.3);
                steam(level, tip, 8, 0.8, 0.1);
                level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.PLAYERS, 1.2F, 0.7F);
            }
        }
        if (t >= 19) finish(player, s);
    }

    /** Tornade : on tourne sur soi, les bras tendus, et tout ce qui est autour est frappe. */
    private static void tornado(ServerPlayer player, Powers.Session s, int t) {
        float yaw = s.gumYaw + t * 28F;
        limb(player, s, R_ARM, Vec3.directionFromRotation(0, yaw), 5F, 1F);
        limb(player, s, L_ARM, Vec3.directionFromRotation(0, yaw + 180), 5F, 1F);
        if (t % 4 == 0) {
            ServerLevel level = player.serverLevel();
            for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(5.6, 2, 5.6))) {
                Vec3 away = target.position().subtract(player.position());
                if (away.horizontalDistance() > 5.8) continue;
                Vec3 way = away.lengthSqr() < 0.01 ? new Vec3(0, 0, 1) : new Vec3(away.x, 0, away.z).normalize();
                hit(player, target, 3.5F * power(player, Move.GUMTORNADO), 0.9, way, true, 0.5);
            }
            // l'air tourne avec lui
            ShowEntity.show(player, ShowEntity.Kind.RING, player.position().add(0, 1.1, 0), flat(player), 2.6, GearForm.PINK, 10);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.8F, 1.1F);
        }
        if (t >= 60) finish(player, s);
    }

    // ------------------------------------------------------------------ deuxieme forme

    /** Le dash : cinq ticks de pointe, puis presque une seconde d'attente. */
    public static final int DASH = 5, DASH_WAIT = 16;
    private static final double DASH_SPEED = 1.7;

    /** Le dash, dans une direction par rapport a son regard : 0 devant, 1 a gauche, 2 derriere, 3 a droite. Faux s'il ne part pas. */
    public static boolean dash(ServerPlayer player, int way) {
        Powers.Session s = Powers.session(player);
        if (way < 0 || way > 3 || Powers.fruit(player) != Fruit.GOMU || !SnakeForm.swift(s) || s.gumMove != null || s.gearMove != null || s.dashWait > 0
                || Powers.disabled(player) || player.isPassenger() || player.isSpectator() || player.isFallFlying() || player.isSleeping() || !player.isAlive()) return false;
        s.dash = DASH;
        s.dashWait = s.snake ? SnakeForm.DASH_WAIT : DASH_WAIT;
        // au sol il y reste, en l'air il garde sa hauteur
        s.dashWay = Vec3.directionFromRotation(0, player.getYRot() - 90 * way).scale(DASH_SPEED).add(0, player.onGround() ? -0.12 : 0.04, 0);
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.9F, 1.7F);
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.35F, 1.5F);
        return true;
    }

    private static void rush(ServerPlayer player, Powers.Session s, boolean off) {
        if (s.dashWait > 0) s.dashWait--;
        if (s.dash == 0) return;
        if (off || !SnakeForm.swift(s) || s.gumMove != null || player.horizontalCollision) {
            s.dash = 0;
            return;
        }
        s.dash--;
        boost(player, s.dash > 0 ? s.dashWay : s.dashWay.scale(0.27));
    }

    private static void fire(ServerPlayer player, Powers.Session s) {
        s.gumFire = true;
        s.gumCharge = Math.min(100, s.gumTick);
        s.gumTick = 0;
        s.gumVec = player.getLookAngle();
    }

    /** Catapulte : le bras part en arriere, et revient d'autant plus fort et plus loin qu'on a charge. */
    private static void catapult(ServerPlayer player, Powers.Session s, int t) {
        if (!s.gumFire) {
            float c = Math.min(1F, t / 100F);
            limb(player, s, R_ARM, player.getLookAngle().scale(-1), 1F + 7F * c, 1F);
            if (t % 10 == 0) steam(player.serverLevel(), player.position().add(0, 1.3, 0), 1 + (int) (3 * c), 0.25, 0.2);
            if (t >= 100) fire(player, s);
            return;
        }
        float c = s.gumCharge / 100F;
        float range = 6F + 14F * c;
        Vec3 dir = s.gumVec;
        float length = t < 5 ? 1F + (range - 1F) * (t + 1) / 5F : t < 7 ? range : range * Math.max(0.1F, (10 - t) / 3F);
        limb(player, s, R_ARM, dir, length, 1F);
        if (t == 3) {
            LivingEntity target = onRay(player, shoulder(player, R_ARM), dir, range, 0.8);
            if (target != null) {
                boolean crit = c >= 0.99F || player.getRandom().nextFloat() < c;
                float damage = (6F + 16F * c) * power(player, Move.GUMCATAPULT) * (crit ? 1.5F : 1F);
                hit(player, target, damage, 1.2 + c * 1.5, dir, false, 0.9 + 0.7 * c + (crit ? 0.3 : 0));
            }
            player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.6F, 1.6F);
        }
        if (t >= 10) finish(player, s);
    }

    /** Belier : on file sur l'ennemi le plus proche la tete la premiere. */
    private static void ram(ServerPlayer player, Powers.Session s, int t) {
        Vec3 dir = s.gumTarget != null && s.gumTarget.isAlive()
                ? s.gumTarget.getBoundingBox().getCenter().subtract(player.position().add(0, 1, 0)).normalize() : player.getLookAngle();
        boost(player, dir.scale(2.7));
        steam(player.serverLevel(), player.position().add(0, 0.9, 0), 2, 0.2, 0.3);
        for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(0.9))) {
            if (!Moves.canHit(player, target)) continue;
            hit(player, target, 10F * power(player, Move.GUMRAM), 1.6, dir, false, 1.3);
            finish(player, s);
            return;
        }
        if (t >= 16 || player.horizontalCollision) finish(player, s);
    }

    /** Scie : les bras sont lances de chaque cote et on file en tournant, de plus en plus fort. */
    private static void saw(ServerPlayer player, Powers.Session s, int t) {
        Vec3 right = right(player);
        limb(player, s, R_ARM, right, 6.5F, 1F);
        limb(player, s, L_ARM, right.scale(-1), 6.5F, 1F);
        Vec3 way = flat(player);
        Vec3 v = player.getDeltaMovement();
        player.setDeltaMovement(way.x * 0.55, v.y, way.z * 0.55);
        player.hurtMarked = true;
        if (t % 4 == 0) {
            ServerLevel level = player.serverLevel();
            float damage = (2F + t * 0.05F) * power(player, Move.GUMSAW);
            for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(7.4, 2, 7.4))) {
                Vec3 to = target.position().subtract(player.position());
                if (Math.abs(to.dot(way)) > 2.6 || Math.abs(to.dot(right)) > 7.4) continue;
                hit(player, target, damage, 0.5, way, true, 0.5);
            }
            for (int side = -1; side <= 1; side += 2) {
                Vec3 p = player.position().add(right.scale(side * 5.5));
                if (t % 8 == 0) GearForm.blow(player, p.add(0, 0.4, 0), way, 0.6);
                steam(level, p.add(0, 0.3, 0), 1, 0.4, 0.1);
            }
        }
        if (t >= 200) finish(player, s);
    }

    /** Claque : les bras grossissent, puis se referment et l'onde de choc balaye tout devant. */
    private static void clap(ServerPlayer player, Powers.Session s, int t) {
        if (!s.gumFire) {
            float c = Math.min(1F, t / 100F);
            float yaw = player.getYRot();
            limb(player, s, R_ARM, Vec3.directionFromRotation(0, yaw - 70), 1.5F + 2.5F * c, 1F + 2.5F * c);
            limb(player, s, L_ARM, Vec3.directionFromRotation(0, yaw + 70), 1.5F + 2.5F * c, 1F + 2.5F * c);
            if (t >= 100) fire(player, s);
            return;
        }
        float c = s.gumCharge / 100F;
        float yaw = s.gumYaw;
        float spread = 70F * Math.max(0F, 1F - (t + 1) / 5F);
        float length = 4F + 2F * c;
        limb(player, s, R_ARM, Vec3.directionFromRotation(0, yaw - spread), length, 1F + 2.5F * c);
        limb(player, s, L_ARM, Vec3.directionFromRotation(0, yaw + spread), length, 1F + 2.5F * c);
        if (t == 5) {
            ServerLevel level = player.serverLevel();
            Vec3 way = s.gumVec.multiply(1, 0, 1).normalize();
            Vec3 side = new Vec3(-way.z, 0, way.x);
            double range = 10 + 10 * c;
            float damage = (8F + 12F * c) * power(player, Move.GUMCLAP);
            for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range + 2, 4, range + 2))) {
                Vec3 to = target.position().subtract(player.position());
                double forward = to.dot(way);
                if (forward < 0 || forward > range || Math.abs(to.dot(side)) > 2 + forward * 0.35) continue;
                hit(player, target, damage, 2.2 + c, way, false, 0.9);
            }
            // l'onde de choc : des impacts de plus en plus larges, jusqu'au bout
            for (double d = 3; d <= range; d += 3.4) {
                Vec3 p = player.position().add(way.scale(d)).add(0, 1.2, 0);
                GearForm.blow(player, p, way, 1.3 + d * 0.11);
                steam(level, p, 4, 0.2 + d * 0.12, 0.5);
            }
            level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.2F, 1.2F);
        }
        if (t >= 9) finish(player, s);
    }

    /** Poing geant : un grand saut, le bras gonfle jusqu'a vingt blocs et s'ecrase sur le sol visé. */
    private static void giant(ServerPlayer player, Powers.Session s, int t) {
        ServerLevel level = player.serverLevel();
        if (t < 15) return;
        if (t == 15) {
            Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
            HitResult hit = level.clip(new ClipContext(eye, eye.add(look.scale(24)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
            s.gumPoint = hit.getLocation();
            if (hit.getType() == HitResult.Type.MISS) {
                // il vise le ciel : le poing retombe sur le sol, quatorze blocs devant
                Vec3 above = player.position().add(flat(player).scale(14));
                HitResult ground = level.clip(new ClipContext(above, above.add(0, -40, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
                s.gumPoint = ground.getType() != HitResult.Type.MISS ? ground.getLocation() : above;
            }
        }
        Vec3 from = shoulder(player, R_ARM);
        Vec3 to = s.gumPoint.subtract(from);
        double reach = Mth.clamp(to.length(), 6, 21);
        Vec3 dir = to.lengthSqr() < 1.0E-3 ? player.getLookAngle() : to.normalize();
        if (t < 40) {
            float u = (t - 15) / 24F;
            float length = (float) Math.pow(reach, Math.min(1F, u));
            limb(player, s, R_ARM, dir, Math.max(1F, length), length * 3.2F);
            // en l'air, on flotte le temps que le bras gonfle
            Vec3 v = player.getDeltaMovement();
            player.setDeltaMovement(v.x * 0.2, Math.max(v.y, 0.0) * 0.3 + 0.02, v.z * 0.2);
            player.hurtMarked = true;
            player.fallDistance = 0;
            return;
        }
        if (t == 40) {
            BlockPos center = BlockPos.containing(s.gumPoint);
            crater(level, center, 15, 8);
            float damage = 22F * power(player, Move.GUMGIANT);
            for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, new AABB(s.gumPoint, s.gumPoint).inflate(15, 8, 15))) {
                Vec3 away = target.position().subtract(s.gumPoint);
                if (away.horizontalDistance() > 15) continue;
                hurt(player, target, damage, 1.8, away.lengthSqr() < 0.01 ? new Vec3(0, 0, 1) : new Vec3(away.x, 0, away.z).normalize(), false);
            }
            ShowEntity.show(player, ShowEntity.Kind.LAND, s.gumPoint.add(0, 0.3, 0), flat(player), 14, 0, 22);
            GearForm.blow(player, s.gumPoint.add(0, 1.5, 0), new Vec3(0, -1, 0), 5);
            steam(level, s.gumPoint.add(0, 1, 0), 60, 6, 1);
            level.playSound(null, BlockPos.containing(s.gumPoint), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 2F, 0.5F);
            // l'effort coute huit points de vie, on revient a la premiere forme et on ne peut plus attaquer
            if (FreeRule.on(player)) GearForm.leave(player, 1);
            else {
                player.setHealth(Math.max(1F, player.getHealth() - 8F));
                GearForm.leave(player, 0);
                s.noAttack = 200;
            }
            Powers.sync(player);
        }
        float shrink = Math.max(0.1F, 1F - (t - 40) / 8F);
        float length = (float) reach * shrink;
        limb(player, s, R_ARM, dir, Math.max(1F, length), length * 3.2F);
        if (t >= 48) finish(player, s);
    }

    /** Un cratere en cuvette : tout part, sauf la roche indestructible. */
    public static int crater(ServerLevel level, BlockPos center, int radius, int depth) {
        int removed = 0;
        var air = Blocks.AIR.defaultBlockState();
        for (int dx = -radius; dx <= radius; dx++) {
            for (int dz = -radius; dz <= radius; dz++) {
                double r = Math.sqrt(dx * dx + dz * dz);
                if (r > radius) continue;
                // au bord, ce qui reste reagit : l'eau coule, les plantes et les feuilles sans appui disparaissent
                int flags = r > radius - 1.5 ? 3 : 2 | 16, bowl = (int) Math.round(depth * (1 - (r / radius) * (r / radius)));
                // le haut des arbres part avec le reste
                for (int dy = 5; dy < 34; dy++) {
                    BlockPos up = center.offset(dx, dy, dz);
                    var tall = level.getBlockState(up);
                    if (tall.is(net.minecraft.tags.BlockTags.LOGS) || tall.is(net.minecraft.tags.BlockTags.LEAVES)) level.setBlock(up, air, flags);
                    else if (tall.blocksMotion()) break;
                }
                for (int dy = 4; dy >= -bowl; dy--) {
                    BlockPos pos = center.offset(dx, dy, dz);
                    var state = level.getBlockState(pos);
                    if (state.isAir() || state.getDestroySpeed(level, pos) < 0) continue;
                    level.setBlock(pos, air, flags);
                    removed++;
                }
            }
        }
        return removed;
    }

    public static boolean blade(net.minecraft.world.damagesource.DamageSource source) { return source.is(DamageTypeTags.BYPASSES_INVULNERABILITY); }

    public static Component gearName(int gear) { return Component.translatable("onepiecemod.gum.gear." + gear); }

    private GumForm() {}
}
