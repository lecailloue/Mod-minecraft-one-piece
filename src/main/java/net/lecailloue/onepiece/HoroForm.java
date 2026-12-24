package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForgeMod;

/**
 * Le fruit des fantomes (Horo Horo). Un fantome (et un gros) ote toute combativite a l'ennemi deja blesse : il ne peut
 * plus faire de degats au lanceur. Trois fantomes lents rasent le sol, blessent et assomment. Le mode fantome vole et
 * traverse les murs, sans rien subir ni rien infliger. Et la forme geante frappe de plus loin.
 */
public final class HoroForm {
    private static final ResourceLocation FLIGHT = OnePieceMod.id("ghost_flight"), GROW = OnePieceMod.id("horo_giant");
    /** Part de vie sous laquelle le fantome fait effet (petit, gros), et combien de temps il dure. */
    public static final float SMALL_LIMIT = 0.30F, BIG_LIMIT = 0.50F;
    public static final int SMALL_TIME = 300, BIG_TIME = 400, GIANT_TIME = 600, STUN = 30;

    static boolean alive(ServerPlayer player) { return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.HORO; }

    // ------------------------------------------------------------------ chaque tick

    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off) {
            endGhost(player);
            endGiant(player);
            return;
        }
        if (s.phantom) {
            // le client fait de meme : les murs n'arretent plus ce corps
            player.noPhysics = true;
            player.setOnGround(false);
            player.fallDistance = 0;
            if (!player.getAbilities().flying) {
                player.getAbilities().flying = true;
                player.onUpdateAbilities();
            }
            if (player.getRemainingFireTicks() > 0) player.clearFire();
            if (player.level().noCollision(player, player.getBoundingBox())) s.phantomFree = player.position();
            if (player.tickCount % 20 == 0) ShowEntity.keep(player, ShowEntity.Kind.MIST, 1, 72000);
        }
        if (s.giantTicks > 0 && player.tickCount % 20 == 0) ShowEntity.keep(player, ShowEntity.Kind.CLOAK, 1, s.giantTicks + 40);
        if (s.giantTicks > 0 && --s.giantTicks == 0) {
            s.giantTicks = 1;
            endGiant(player);
        }
    }

    public static void cleanup(ServerPlayer player) {
        endGhost(player);
        endGiant(player);
        Powers.session(player).afraid.clear();
    }

    /** Cet attaquant a-t-il perdu toute envie de blesser ce joueur ? */
    public static boolean fears(ServerPlayer player, net.minecraft.world.entity.Entity striker) {
        if (striker == null) return false;
        Long until = Powers.session(player).afraid.get(striker.getUUID());
        return until != null && player.serverLevel().getGameTime() < until;
    }

    /** Rappuyer sur le mode fantome ou la forme geante y met fin. */
    public static boolean release(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (move == Move.HOROGHOST && s.phantom) {
            endGhost(player);
            return true;
        }
        if (move == Move.HOROGIANT && s.giantTicks > 0) {
            endGiant(player);
            return true;
        }
        return false;
    }

    /** En fantome, on ne peut rien lancer d'autre. */
    public static String refusal(ServerPlayer player, Move move) {
        return Powers.session(player).phantom ? "onepiecemod.horo.ghost" : null;
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case HOROSHOT -> { if (target == null) return false; haunt(player, move, target, false); }
            case HOROBIG -> { if (target == null) return false; haunt(player, move, target, true); }
            case HOROTRIO -> trio(player, move);
            case HOROGIANT -> { return giant(player, move); }
            case HOROGHOST -> ghost(player);
            default -> { return false; }
        }
        return true;
    }

    // ------------------------------------------------------------------ le fantome qui ote l'envie de se battre

    /** Le fantome traverse tout jusqu'a la cible ; si elle est assez blessee, elle ne peut plus faire de degats au lanceur. */
    private static void haunt(ServerPlayer player, Move move, LivingEntity target, boolean big) {
        ServerLevel level = player.serverLevel();
        float size = big ? 3.0F : 1.1F;
        // chaque amelioration releve le seuil de 3 %
        float limit = (big ? BIG_LIMIT : SMALL_LIMIT) + Skills.step(Skills.Boost.FEAR) * Skills.level(player, move, Skills.FORCE);
        int time = big ? BIG_TIME : SMALL_TIME;
        Vec3[] at = {player.position().add(EarthForm.flat(player).scale(big ? 1.6 : 0.9)).add(0, big ? 0.6 : 0.9, 0)};
        ShowEntity ghost = ShowEntity.show(player, ShowEntity.Kind.GHOST, at[0], EarthForm.flat(player), size, big ? 1 : 0, 110);
        ShowEntity[] haunting = new ShowEntity[1];
        int[] caught = {-1};
        level.playSound(null, player.blockPosition(), SoundEvents.VEX_AMBIENT, SoundSource.PLAYERS, 1.3F, big ? 0.5F : 1.0F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !target.isAlive()) return true;
            Vec3 aim = target.position().add(0, Math.max(0, target.getBbHeight() * 0.5 - size * 0.4), 0);
            if (caught[0] < 0) {
                if (t > 100) return true;
                Vec3 way = aim.subtract(at[0]);
                double step = big ? 0.55 : 0.75;
                if (way.length() > step + 0.3) {
                    at[0] = at[0].add(way.normalize().scale(step));
                    ghost.at(at[0], way);
                    if (t % 3 == 0) level.sendParticles(ParticleTypes.WHITE_ASH, at[0].x, at[0].y + size * 0.5, at[0].z, 3, size * 0.3, size * 0.3, size * 0.3, 0);
                    return false;
                }
                ghost.discard();
                pop(player, target.position().add(0, target.getBbHeight() * 0.6, 0), big ? 2.0 : 1.0);
                float left = target.getHealth() / target.getMaxHealth();
                level.playSound(null, target.blockPosition(), SoundEvents.VEX_CHARGE, SoundSource.PLAYERS, 1.2F, big ? 0.5F : 0.8F);
                if (left > limit) {
                    player.displayClientMessage(Component.translatable("onepiecemod.horo.strong", target.getDisplayName(), Math.round(left * 100), Math.round(limit * 100)), true);
                    return true;
                }
                caught[0] = t;
                Powers.session(player).afraid.put(target.getUUID(), level.getGameTime() + time);
                if (target instanceof Mob mob) mob.setTarget(null);
                player.displayClientMessage(Component.translatable("onepiecemod.horo.afraid", target.getDisplayName(), time / 20), true);
                // un petit fantome et son nuage noir restent au-dessus de sa tete tant que l'effet dure
                haunting[0] = ShowEntity.on(player, ShowEntity.Kind.HAUNT, target, big ? 0.62 : 0.45, time + 12);
            }
            if (t - caught[0] < time) return false;
            haunting[0].leave(10);
            haunting[0] = null;
            return true;
        }).onEnd = () -> {
            ghost.discard();
            if (haunting[0] != null) haunting[0].leave(6);
        };
    }

    /** Un fantome eclate en lambeaux de drap et en lumiere. */
    private static void pop(ServerPlayer player, Vec3 at, double size) { ShowEntity.show(player, ShowEntity.Kind.POP, at, EarthForm.flat(player), size, 0, 12); }

    // ------------------------------------------------------------------ trois fantomes au ras du sol

    /** Trois fantomes lents partent en eventail au ras du sol : degats, et la cible est assommee une seconde et demie. */
    private static void trio(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3[] at = new Vec3[3], dir = new Vec3[3];
        ShowEntity[] ghosts = new ShowEntity[3];
        for (int i = 0; i < 3; i++) {
            dir[i] = Vec3.directionFromRotation(0, player.getYRot() + (i - 1) * 20);
            at[i] = player.position().add(dir[i].scale(1.1));
            ghosts[i] = ShowEntity.show(player, ShowEntity.Kind.GHOST, at[i], dir[i], 1.25, 0, 90);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.VEX_CHARGE, SoundSource.PLAYERS, 1.2F, 1.2F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 80) return true;
            int left = 0;
            for (int i = 0; i < 3; i++) {
                if (ghosts[i] == null) continue;
                Vec3 next = at[i].add(dir[i].scale(0.24));
                int g = EarthForm.ground(level, next.x, next.y, next.z, 2);
                double y = g == EarthForm.NONE ? next.y : next.y + Math.max(-0.5, Math.min(0.5, g + 1 - next.y));
                at[i] = new Vec3(next.x, y, next.z);
                Vec3 here = at[i];
                LivingEntity hit = level.getEntitiesOfClass(LivingEntity.class, new AABB(here, here.add(0, 1.4, 0)).inflate(0.55, 0.1, 0.55), e -> Moves.canHit(player, e)).stream().findFirst().orElse(null);
                if (hit != null) {
                    ghosts[i].discard();
                    ghosts[i] = null;
                    hit.invulnerableTime = 0;
                    EarthForm.hurt(player, hit, 5F * power, dir[i], 0);
                    stun(level, player, hit);
                    pop(player, here.add(0, 0.8, 0), 1.0);
                    level.playSound(null, hit.blockPosition(), SoundEvents.VEX_HURT, SoundSource.PLAYERS, 1.2F, 0.7F);
                    continue;
                }
                left++;
                ghosts[i].at(here.add(0, 0.05, 0), dir[i]);
                if (t % 6 == i) level.sendParticles(ParticleTypes.WHITE_ASH, here.x, here.y + 0.4, here.z, 2, 0.3, 0.2, 0.3, 0);
            }
            return left == 0;
        }).onEnd = () -> {
            for (ShowEntity ghost : ghosts) if (ghost != null) ghost.leave(8);
        };
    }

    /** Assomme : ni bouger, ni sauter, ni frapper, pendant une seconde et demie. */
    private static void stun(ServerLevel level, ServerPlayer owner, LivingEntity target) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, STUN, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, STUN, 200, true, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, STUN, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, STUN, 9, true, false, false));
        ShowEntity.on(owner, ShowEntity.Kind.STUN, target, 1, STUN);
        EarthForm.start(level, owner, (j, t) -> {
            if (!target.isAlive() || t >= STUN) return true;
            target.setDeltaMovement(0, Math.min(target.getDeltaMovement().y, 0), 0);
            target.hurtMarked = true;
            return false;
        });
    }

    // ------------------------------------------------------------------ geant

    /** Trois fois plus grand pendant trente secondes : les bras portent bien plus loin. */
    private static boolean giant(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        Vec3 p = player.position();
        if (!level.noCollision(player, new AABB(p.x - 0.9, p.y + 0.01, p.z - 0.9, p.x + 0.9, p.y + 5.4, p.z + 0.9))) {
            player.displayClientMessage(Component.translatable("onepiecemod.horo.noroom"), true);
            return false;
        }
        Powers.session(player).giantTicks = GIANT_TIME;
        Powers.modifier(player.getAttribute(Attributes.SCALE), new AttributeModifier(GROW, 2, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        Powers.modifier(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), new AttributeModifier(GROW, 6, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.BLOCK_INTERACTION_RANGE), new AttributeModifier(GROW, 5, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(GROW, 5 * Skills.scale(player, move), AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.STEP_HEIGHT), new AttributeModifier(GROW, 1, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.MOVEMENT_SPEED), new AttributeModifier(GROW, 0.25, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        Powers.modifier(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), new AttributeModifier(GROW, 0.6, AttributeModifier.Operation.ADD_VALUE));
        Powers.modifier(player.getAttribute(Attributes.SAFE_FALL_DISTANCE), new AttributeModifier(GROW, 6, AttributeModifier.Operation.ADD_VALUE));
        ShowEntity.wear(player, ShowEntity.Kind.CLOAK, 1, 0, GIANT_TIME + 40);
        pop(player, p.add(0, 2.6, 0), 2.6);
        level.playSound(null, player.blockPosition(), SoundEvents.EVOKER_PREPARE_SUMMON, SoundSource.PLAYERS, 1.2F, 0.7F);
        return true;
    }

    public static void endGiant(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (s.giantTicks <= 0) return;
        s.giantTicks = 0;
        for (var attribute : java.util.List.of(Attributes.SCALE, Attributes.ENTITY_INTERACTION_RANGE, Attributes.BLOCK_INTERACTION_RANGE, Attributes.ATTACK_DAMAGE,
                Attributes.STEP_HEIGHT, Attributes.MOVEMENT_SPEED, Attributes.KNOCKBACK_RESISTANCE, Attributes.SAFE_FALL_DISTANCE)) {
            Powers.remove(player.getAttribute(attribute), GROW);
        }
        ShowEntity.drop(player, ShowEntity.Kind.CLOAK, 8);
        pop(player, player.position().add(0, 1.6, 0), 2.0);
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.CANDLE_EXTINGUISH, SoundSource.PLAYERS, 1.5F, 0.6F);
    }

    // ------------------------------------------------------------------ mode fantome

    /** On vole et on traverse les murs ; rien ne blesse, mais on ne blesse personne. */
    private static void ghost(ServerPlayer player) {
        endGiant(player);
        Powers.Session s = Powers.session(player);
        ServerLevel level = player.serverLevel();
        s.phantom = true;
        s.phantomFree = player.position();
        player.noPhysics = true;
        Powers.modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
        for (Mob mob : level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(24))) if (mob.getTarget() == player) mob.setTarget(null);
        ShowEntity.wear(player, ShowEntity.Kind.MIST, 1, 0, 72000);
        pop(player, player.position().add(0, 1, 0), 1.1);
        level.playSound(null, player.blockPosition(), SoundEvents.VEX_AMBIENT, SoundSource.PLAYERS, 1.2F, 0.7F);
        Powers.sync(player);
    }

    public static void endGhost(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (!s.phantom) return;
        s.phantom = false;
        player.noPhysics = player.isSpectator();
        Powers.remove(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), FLIGHT);
        if (!player.isCreative() && !player.isSpectator()) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
        player.fallDistance = 0;
        player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 80, 0, true, false, false));
        // on ne reste pas coince dans un mur : la place libre la plus proche, sinon la derniere traversee
        if (!player.level().noCollision(player, player.getBoundingBox())) {
            Vec3 free = freeSpot(player);
            if (free == null) free = s.phantomFree;
            if (player instanceof net.neoforged.neoforge.common.util.FakePlayer) player.moveTo(free.x, free.y, free.z);
            else player.teleportTo(free.x, free.y, free.z);
        }
        ShowEntity.drop(player, ShowEntity.Kind.MIST, 8);
        pop(player, player.position().add(0, 1, 0), 0.9);
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.CANDLE_EXTINGUISH, SoundSource.PLAYERS, 1.5F, 0.9F);
        Powers.sync(player);
    }

    private static Vec3 freeSpot(ServerPlayer player) {
        BlockPos here = player.blockPosition();
        double w = player.getBbWidth() / 2, h = player.getBbHeight();
        Vec3 best = null;
        double near = Double.MAX_VALUE;
        for (BlockPos pos : BlockPos.betweenClosed(here.offset(-5, -5, -5), here.offset(5, 5, 5))) {
            Vec3 at = Vec3.atBottomCenterOf(pos);
            double d = at.distanceToSqr(player.position());
            if (d >= near || !player.level().noCollision(player, new AABB(at.x - w, at.y, at.z - w, at.x + w, at.y + h, at.z + w))) continue;
            near = d;
            best = at;
        }
        return best;
    }

    private HoroForm() {}
}
