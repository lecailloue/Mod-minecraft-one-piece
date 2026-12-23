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
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForgeMod;

/**
 * Le fruit des fantomes (Horo Horo). Un fantome (et un gros) ote toute combativite a l'ennemi deja blesse : il ne peut
 * plus faire de degats au lanceur. Trois fantomes lents rasent le sol, blessent et assomment. Le mode fantome vole et
 * traverse les murs, sans rien subir ni rien infliger. Et la forme geante frappe de plus loin.
 */
public final class HoroForm {
    private static final BlockState WHITE = Blocks.WHITE_CONCRETE.defaultBlockState(), VEIL = Blocks.WHITE_STAINED_GLASS.defaultBlockState(),
            BLACK = Blocks.BLACK_CONCRETE.defaultBlockState();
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
            if (player.tickCount % 6 == 0) player.serverLevel().sendParticles(ParticleTypes.WHITE_ASH, player.getX(), player.getY() + 0.9, player.getZ(), 6, 0.4, 0.6, 0.4, 0);
        }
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

    // ------------------------------------------------------------------ dessin d'un fantome

    static final int PIECES = 10;

    /** Un petit drap blanc qui flotte : deux yeux noirs, une bouche ronde, deux bras tendus et une traine. */
    private static void figure(EarthForm.Job j, Display.BlockDisplay[] p, int i, Vec3 at, Vec3 dir, float s, int t) {
        Vec3 d = new Vec3(dir.x, 0, dir.z);
        d = d.lengthSqr() < 1e-5 ? new Vec3(0, 0, 1) : d.normalize();
        Vec3 side = new Vec3(-d.z, 0, d.x);
        float yaw = (float) Math.atan2(d.x, d.z);
        at = at.add(0, Math.sin(t * 0.3 + i) * 0.08 * s, 0);
        p[i] = j.block(p[i], WHITE, at.add(0, 0.25 * s, 0), 0.72F * s, 0.62F * s, 0.62F * s, yaw);
        p[i + 1] = j.block(p[i + 1], WHITE, at.add(0, 0.86 * s, 0), 0.54F * s, 0.17F * s, 0.46F * s, yaw);
        p[i + 2] = j.block(p[i + 2], VEIL, at.add(0, 0.17 * s, 0), 0.88F * s, 0.96F * s, 0.78F * s, yaw);
        Vec3 back = d.scale(-1).add(0, -0.25 + 0.2 * Math.sin(t * 0.35 + i), 0).normalize();
        Vec3 waist = at.add(0, 0.42 * s, 0).add(d.scale(-0.2 * s));
        p[i + 3] = j.dir(p[i + 3], WHITE, waist, back, 0.5F * s, 0.42F * s, 0.5F * s);
        Vec3 end = back.add(side.scale(0.5 * Math.sin(t * 0.4 + i))).normalize();
        p[i + 4] = j.dir(p[i + 4], WHITE, waist.add(back.scale(0.45 * s)), end, 0.3F * s, 0.24F * s, 0.5F * s);
        Vec3 face = at.add(d.scale(0.40 * s));
        for (int k = 0; k < 2; k++) {
            Vec3 out = side.scale(k == 0 ? 1 : -1);
            p[i + 5 + k] = j.block(p[i + 5 + k], BLACK, face.add(out.scale(0.17 * s)).add(0, 0.58 * s, 0), 0.14F * s, 0.21F * s, 0.05F * s, yaw);
            p[i + 7 + k] = j.dir(p[i + 7 + k], WHITE, at.add(out.scale(0.36 * s)).add(0, 0.5 * s, 0), d.add(out.scale(0.35)).add(0, 0.15 * Math.sin(t * 0.5 + k * 2), 0), 0.17F * s, 0.17F * s, 0.42F * s);
        }
        p[i + 9] = j.block(p[i + 9], BLACK, face.add(0, 0.32 * s, 0), 0.2F * s, 0.17F * s, 0.05F * s, yaw);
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
        Display.BlockDisplay[] parts = new Display.BlockDisplay[PIECES];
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
                    figure(j, parts, 0, at[0], way, size * Math.min(1, (t + 2) / 6F), t);
                    if (t % 2 == 0) level.sendParticles(ParticleTypes.WHITE_ASH, at[0].x, at[0].y + size * 0.5, at[0].z, 4, size * 0.3, size * 0.3, size * 0.3, 0);
                    return false;
                }
                float left = target.getHealth() / target.getMaxHealth();
                level.sendParticles(ParticleTypes.SOUL, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 14, 0.4, 0.5, 0.4, 0.03);
                level.playSound(null, target.blockPosition(), SoundEvents.VEX_CHARGE, SoundSource.PLAYERS, 1.2F, big ? 0.5F : 0.8F);
                if (left > limit) {
                    player.displayClientMessage(Component.translatable("onepiecemod.horo.strong", target.getDisplayName(), Math.round(left * 100), Math.round(limit * 100)), true);
                    return true;
                }
                caught[0] = t;
                Powers.session(player).afraid.put(target.getUUID(), level.getGameTime() + time);
                if (target instanceof Mob mob) mob.setTarget(null);
                player.displayClientMessage(Component.translatable("onepiecemod.horo.afraid", target.getDisplayName(), time / 20), true);
            }
            // un petit fantome tourne au-dessus de sa tete tant que l'effet dure
            int age = t - caught[0];
            if (age >= time) return true;
            double a = age * 0.12;
            Vec3 over = target.position().add(Math.cos(a) * 0.45, target.getBbHeight() + 0.25, Math.sin(a) * 0.45);
            figure(j, parts, 0, over, new Vec3(-Math.sin(a), 0, Math.cos(a)), big ? 0.7F : 0.5F, t);
            if (age % 20 == 0) level.sendParticles(ParticleTypes.SOUL, over.x, over.y, over.z, 1, 0.1, 0.1, 0.1, 0.01);
            return false;
        });
    }

    // ------------------------------------------------------------------ trois fantomes au ras du sol

    /** Trois fantomes lents partent en eventail au ras du sol : degats, et la cible est assommee une seconde et demie. */
    private static void trio(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3[] at = new Vec3[3], dir = new Vec3[3];
        boolean[] gone = new boolean[3];
        Display.BlockDisplay[] parts = new Display.BlockDisplay[3 * PIECES];
        for (int i = 0; i < 3; i++) {
            dir[i] = Vec3.directionFromRotation(0, player.getYRot() + (i - 1) * 20);
            at[i] = player.position().add(dir[i].scale(1.1));
        }
        level.playSound(null, player.blockPosition(), SoundEvents.VEX_CHARGE, SoundSource.PLAYERS, 1.2F, 1.2F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 80) return true;
            int left = 0;
            for (int i = 0; i < 3; i++) {
                if (gone[i]) continue;
                Vec3 next = at[i].add(dir[i].scale(0.24));
                int g = EarthForm.ground(level, next.x, next.y, next.z, 2);
                double y = g == EarthForm.NONE ? next.y : next.y + Math.max(-0.5, Math.min(0.5, g + 1 - next.y));
                at[i] = new Vec3(next.x, y, next.z);
                Vec3 here = at[i];
                LivingEntity hit = level.getEntitiesOfClass(LivingEntity.class, new AABB(here, here.add(0, 1.4, 0)).inflate(0.55, 0.1, 0.55), e -> Moves.canHit(player, e)).stream().findFirst().orElse(null);
                if (hit != null) {
                    gone[i] = true;
                    hit.invulnerableTime = 0;
                    EarthForm.hurt(player, hit, 5F * power, dir[i], 0);
                    stun(level, player, hit);
                    level.sendParticles(ParticleTypes.CLOUD, here.x, here.y + 0.7, here.z, 14, 0.4, 0.4, 0.4, 0.03);
                    level.playSound(null, hit.blockPosition(), SoundEvents.VEX_HURT, SoundSource.PLAYERS, 1.2F, 0.7F);
                    for (int k = 0; k < PIECES; k++) j.drop(parts[i * PIECES + k]);
                    continue;
                }
                left++;
                figure(j, parts, i * PIECES, here.add(0, -0.1, 0), dir[i], 1.25F * Math.min(1, (t + 2) / 6F), t + i * 9);
                if (t % 4 == i) level.sendParticles(ParticleTypes.WHITE_ASH, here.x, here.y + 0.4, here.z, 3, 0.3, 0.2, 0.3, 0);
            }
            return left == 0;
        });
    }

    /** Assomme : ni bouger, ni sauter, ni frapper, pendant une seconde et demie. */
    private static void stun(ServerLevel level, ServerPlayer owner, LivingEntity target) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, STUN, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.JUMP, STUN, 200, true, false, false));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, STUN, 9, true, false, true));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, STUN, 9, true, false, false));
        EarthForm.start(level, owner, (j, t) -> {
            if (!target.isAlive() || t >= STUN) return true;
            target.setDeltaMovement(0, Math.min(target.getDeltaMovement().y, 0), 0);
            target.hurtMarked = true;
            double a = t * 0.5;
            for (int i = 0; i < 2; i++) level.sendParticles(ParticleTypes.ENCHANTED_HIT, target.getX() + Math.cos(a + i * Math.PI) * 0.5, target.getY() + target.getBbHeight() + 0.25, target.getZ() + Math.sin(a + i * Math.PI) * 0.5, 1, 0, 0, 0, 0);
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
        level.sendParticles(ParticleTypes.CLOUD, p.x, p.y + 2, p.z, 60, 1.0, 1.8, 1.0, 0.04);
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
        player.serverLevel().sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.5, player.getZ(), 40, 0.8, 1.2, 0.8, 0.04);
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
        level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1, player.getZ(), 30, 0.4, 0.7, 0.4, 0.04);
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
        player.serverLevel().sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1, player.getZ(), 20, 0.4, 0.7, 0.4, 0.04);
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
