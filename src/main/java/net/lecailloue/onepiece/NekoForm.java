package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Le fruit du leopard : trois formes (hybride, bete, eveil) qui changent le corps du joueur, et quelques
 * techniques de Rob Lucci (Rokushiki, queue, morsure, fluide noir). Le dessin du corps est cote client (NekoRender).
 */
public final class NekoForm {
    public static final int HUMAN = 0, HYBRID = 1, BEAST = 2, AWAKE = 3;

    /** Le fruit mange et la forme prise : la forme dessinee et utilisee. */
    public static int form(net.minecraft.world.entity.player.Player player) {
        return Powers.fruit(player) == Fruit.NEKO ? Powers.session(player).form : HUMAN;
    }

    /** Prendre une forme, ou reprendre celle d'homme si on l'a deja. */
    public static void toggle(ServerPlayer player, int wanted) {
        Powers.Session s = Powers.session(player);
        s.form = s.form == wanted ? HUMAN : wanted;
        ServerLevel level = player.serverLevel();
        level.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 30, 0.5, 0.8, 0.5, 0.05);
        if (s.form == AWAKE) {
            level.sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1, player.getZ(), 40, 0.7, 1.0, 0.7, 0.04);
        }
        level.playSound(null, player.blockPosition(), s.form == HUMAN ? SoundEvents.FOX_SNIFF : SoundEvents.OCELOT_HURT,
                SoundSource.PLAYERS, 1.2F, s.form == AWAKE ? 0.5F : s.form == BEAST ? 0.8F : 0.7F);
        Powers.sync(player);
    }

    /** Chaque tick : les bonus de la forme, les techniques en cours, le fluide, la queue qui retient. */
    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off || s.form == HUMAN) {
            s.nekoMove = null;
            s.tekkai = 0;
            s.tailTicks = 0;
        }
        if (s.fluid > 0) {
            s.fluid--;
            if (player.tickCount % 3 == 0) {
                player.serverLevel().sendParticles(ParticleTypes.SQUID_INK, player.getX(), player.getY() + 1.4, player.getZ(), 3, 0.6, 1.0, 0.6, 0.02);
            }
        }
        if (s.tekkai > 0) {
            s.tekkai--;
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 6, 3, true, false, false));
            if (player.tickCount % 4 == 0) {
                player.serverLevel().sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.2, player.getZ(), 3, 0.5, 0.6, 0.5, 0.01);
            }
        }
        if (s.tailTicks > 0) tail(player, s);
        if (s.nekoMove != null) {
            int t = s.nekoTick++;
            switch (s.nekoMove) {
                case NEKOKAMISORI -> kamisori(player, s, t);
                case NEKOOUREN -> ouren(player, s, t);
                case NEKOMADARA -> madara(player, s, t);
                default -> s.nekoMove = null;
            }
        }
        if (off || s.form == HUMAN || player.tickCount % 10 != 0) return;
        switch (s.form) {
            case HYBRID -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 1);
                effect(player, MobEffects.DAMAGE_BOOST, 1);
                effect(player, MobEffects.JUMP, 0);
            }
            case BEAST -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 3);
                effect(player, MobEffects.JUMP, 1);
                effect(player, MobEffects.DAMAGE_BOOST, 0);
            }
            case AWAKE -> {
                effect(player, MobEffects.MOVEMENT_SPEED, 2);
                effect(player, MobEffects.DAMAGE_BOOST, s.fluid > 0 ? 4 : 3);
                effect(player, MobEffects.DAMAGE_RESISTANCE, 1);
                effect(player, MobEffects.JUMP, 1);
                effect(player, MobEffects.SLOW_FALLING, 0);
            }
            default -> { }
        }
    }

    private static void effect(ServerPlayer player, net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> effect, int level) {
        player.addEffect(new MobEffectInstance(effect, 30, level, true, false, false));
    }

    public static void cleanup(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        s.form = HUMAN;
        s.leapTicks = 0;
        s.nekoMove = null;
        s.tekkai = 0;
        s.fluid = 0;
        s.tailTicks = 0;
        s.tailTarget = null;
        s.cutting = false;
    }

    /** La forme qui manque pour cette technique ; null si celle-ci convient. */
    static Move missing(Powers.Session s, Move move) {
        if (move == Move.NEKOHYBRID || move == Move.NEKOBEAST || move == Move.NEKOAWAKE) return null;
        if (move == Move.NEKOFLUID) return s.form == AWAKE ? null : Move.NEKOAWAKE;
        if (beastMove(move)) return s.form == BEAST ? null : Move.NEKOBEAST;
        return s.form == HYBRID || s.form == AWAKE ? null : Move.NEKOHYBRID;
    }

    private static boolean beastMove(Move move) { return move == Move.NEKOBITE || move == Move.NEKOMADARA; }

    /** Les techniques demandent la bonne forme : bete pour la morsure et la rafale, eveil pour le fluide, hybride (ou eveil) pour le reste. */
    public static String refusal(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        int form = s.form;
        if (move == Move.NEKOHYBRID || move == Move.NEKOBEAST || move == Move.NEKOAWAKE) return null;
        if (form == HUMAN) return "onepiecemod.neko.needform";
        if (s.nekoMove != null) return "onepiecemod.neko.busy";
        if (move == Move.NEKOFLUID) return form == AWAKE ? null : "onepiecemod.neko.needawake";
        if (beastMove(move)) return form == BEAST ? null : "onepiecemod.neko.needbeast";
        return form == HYBRID || form == AWAKE ? null : "onepiecemod.neko.needhybrid";
    }

    /** Puissance d'une technique : le niveau de competence, l'eveil (x1,4) et le fluide noir (x1,5). */
    private static float power(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        return Skills.scale(player, move) * (s.form == AWAKE ? 1.4F : 1F) * (s.fluid > 0 ? 1.5F : 1F);
    }

    /** Un coup qui coupe : il compte comme une lame (le caoutchouc le sent) et peut tout traverser d'une salve a l'autre. */
    private static void cut(ServerPlayer player, LivingEntity target, float damage, double push, Vec3 way, boolean rapid) {
        if (!Moves.canHit(player, target)) return;
        Powers.Session s = Powers.session(player);
        s.cutting = true;
        try {
            if (rapid) target.invulnerableTime = 0;
            target.hurt(player.damageSources().playerAttack(player), damage);
        } finally {
            s.cutting = false;
        }
        if (push > 0) {
            target.setDeltaMovement(target.getDeltaMovement().add(way.x * push, 0.2 + push * 0.1, way.z * push));
            target.hurtMarked = true;
        }
    }

    /** Un coup interne : il ignore l'armure et ne repousse pas. */
    private static void inner(ServerPlayer player, LivingEntity target, float damage) {
        if (!Moves.canHit(player, target)) return;
        Powers.Session s = Powers.session(player);
        s.cutting = true;
        try {
            target.invulnerableTime = 0;
            target.hurt(player.damageSources().indirectMagic(player, player), damage);
        } finally {
            s.cutting = false;
        }
    }

    private static Vec3 flat(ServerPlayer player) {
        Vec3 look = player.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0, look.z);
        return flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize();
    }

    /** Le plus proche devant soi, dans un cone (cosinus minimal) et a une portee donnee. */
    private static LivingEntity frontTarget(ServerPlayer player, double range, double minDot) {
        Vec3 way = flat(player);
        LivingEntity best = null;
        double bestDistance = range * range;
        for (LivingEntity target : player.serverLevel().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range, 2, range))) {
            if (!Moves.canHit(player, target)) continue;
            Vec3 to = target.position().subtract(player.position());
            double d = to.horizontalDistanceSqr();
            if (d < 0.01 || d > bestDistance || new Vec3(to.x, 0, to.z).normalize().dot(way) < minDot) continue;
            bestDistance = d;
            best = target;
        }
        return best;
    }

    public static void use(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        switch (move) {
            case NEKOBITE -> bite(player);
            case NEKOBACHI -> bachi(player);
            case NEKOHYOUBI -> hyoubi(player);
            case NEKOGAICHOU -> gaichou(player);
            case NEKOROKUOGAN -> rokuogan(player);
            case NEKOSAIDAI -> saidai(player);
            case NEKOTAIL -> startTail(player);
            case NEKOTEKKAI -> {
                s.tekkai = 60;
                ServerLevel level = player.serverLevel();
                level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.2, player.getZ(), 30, 0.5, 0.7, 0.5, 0.05);
                level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_PLACE, SoundSource.PLAYERS, 0.8F, 1.6F);
            }
            case NEKOFLUID -> {
                s.fluid = 400;
                ServerLevel level = player.serverLevel();
                level.sendParticles(ParticleTypes.SQUID_INK, player.getX(), player.getY() + 1, player.getZ(), 50, 0.7, 1.0, 0.7, 0.08);
                level.playSound(null, player.blockPosition(), SoundEvents.WITHER_AMBIENT, SoundSource.PLAYERS, 1.0F, 0.6F);
            }
            case NEKOKAMISORI, NEKOOUREN, NEKOMADARA -> {
                s.nekoMove = move;
                s.nekoTick = 0;
                s.nekoHit.clear();
                s.nekoVec = flat(player);
            }
            default -> { }
        }
    }

    // ------------------------------------------------------------------ bete

    /** Morsure : un bond sur la proie la plus proche, un coup de crocs, et du poison. */
    private static void bite(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player);
        player.setDeltaMovement(way.x * 0.9, 0.15, way.z * 0.9);
        player.hurtMarked = true;
        LivingEntity target = frontTarget(player, 4.2, 0.55);
        if (target != null) {
            Powers.Session s = Powers.session(player);
            target.invulnerableTime = 0;
            if (Moves.canHit(player, target)) {
                target.hurt(player.damageSources().playerAttack(player), 11F * power(player, Move.NEKOBITE));
                target.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1));
                level.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() * 0.7, target.getZ(), 14, 0.3, 0.3, 0.3, 0.3);
            }
        }
        level.playSound(null, player.blockPosition(), SoundEvents.FOX_BITE, SoundSource.PLAYERS, 1.3F, 0.7F);
    }

    /** Shigan Madara : une salve ultra rapide d'Index Gun devant soi, sous la forme de leopard (3 secondes). */
    private static void madara(ServerPlayer player, Powers.Session s, int t) {
        Vec3 look = player.getLookAngle(), v = player.getDeltaMovement();
        player.setDeltaMovement(v.x * 0.3, v.y, v.z * 0.3);
        player.hurtMarked = true;
        if (t % 2 == 0) {
            ServerLevel level = player.serverLevel();
            Vec3 eye = player.getEyePosition();
            for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.4, 1.8, 4.4))) {
                Vec3 to = target.getBoundingBox().getCenter().subtract(eye);
                if (to.length() > 4.6 || to.normalize().dot(look) < 0.6) continue;
                cut(player, target, 2.0F * power(player, Move.NEKOMADARA), 0.1, look, true);
            }
            Vec3 at = eye.add(look.scale(2.5 + player.getRandom().nextFloat() * 1.5));
            level.sendParticles(ParticleTypes.CRIT, at.x, at.y - 0.3, at.z, 3, 0.4, 0.4, 0.4, 0.1);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 0.5F, 1.8F);
        }
        if (t >= 60) s.nekoMove = null;
    }

    // ------------------------------------------------------------------ doigts

    /** Tobu Shigan Bachi : un Index Gun d'air lance d'un claquement de doigts, qui perce tout sur sa ligne. */
    private static void bachi(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        double range = 28;
        HitResult wall = level.clip(new ClipContext(eye, eye.add(look.scale(range)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (wall.getType() != HitResult.Type.MISS) range = wall.getLocation().distanceTo(eye);
        Vec3 end = eye.add(look.scale(range));
        float damage = 10F * power(player, Move.NEKOBACHI);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, new AABB(eye, end).inflate(1.0))) {
            if (target.getBoundingBox().inflate(0.35).clip(eye, end).isPresent()) cut(player, target, damage, 0.6, look, true);
        }
        for (double d = 1.5; d < range; d += 0.8) {
            Vec3 at = eye.add(look.scale(d));
            level.sendParticles(ParticleTypes.CRIT, at.x, at.y - 0.2, at.z, 1, 0, 0, 0, 0);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.PLAYERS, 1.0F, 1.9F);
    }

    /** Shigan Ouren : cinq Index Gun a la suite sur celui qui est devant. */
    private static void ouren(ServerPlayer player, Powers.Session s, int t) {
        Vec3 way = flat(player);
        if (t % 4 == 0 && t < 20) {
            ServerLevel level = player.serverLevel();
            player.setDeltaMovement(way.x * 0.35, player.getDeltaMovement().y, way.z * 0.35);
            player.hurtMarked = true;
            LivingEntity target = frontTarget(player, 4.6, 0.75);
            if (target != null) {
                cut(player, target, 5F * power(player, Move.NEKOOUREN), 0.15, way, true);
                level.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 10, 0.2, 0.3, 0.2, 0.3);
            }
            Vec3 tip = player.getEyePosition().add(way.scale(2.2)).add(0, -0.4, 0);
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, tip.x, tip.y, tip.z, 1, 0, 0, 0, 0);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 0.8F, 1.5F);
        }
        if (t >= 22) s.nekoMove = null;
    }

    /** Rokushiki Ogi, Rokuogan : un choc interne qui ignore l'armure, sans repousser, sur celui qui est devant. */
    private static void rokuogan(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        LivingEntity target = Moves.aimedTarget(player, 4.5);
        if (target == null) target = frontTarget(player, 4.5, 0.6);
        if (target != null) {
            inner(player, target, 18F * power(player, Move.NEKOROKUOGAN));
            target.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 100, 0));
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 1));
            level.sendParticles(ParticleTypes.ENCHANTED_HIT, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 30, 0.3, 0.4, 0.3, 0.4);
            level.sendParticles(ParticleTypes.EXPLOSION, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 1, 0, 0, 0, 0);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.8F, 1.7F);
    }

    // ------------------------------------------------------------------ jambes

    /** Kamisori : des changements de direction en zigzag, en l'air, qui laissent une marque noire et tranchent au passage. */
    private static void kamisori(ServerPlayer player, Powers.Session s, int t) {
        ServerLevel level = player.serverLevel();
        if (t % 3 == 0 && t < 15) {
            int k = t / 3;
            float sign = k % 2 == 0 ? 1 : -1;
            Vec3 way = s.nekoVec, side = new Vec3(-way.z, 0, way.x);
            Vec3 dir = way.scale(0.9).add(side.scale(0.75 * sign)).normalize();
            player.setDeltaMovement(dir.x * 1.35, k % 2 == 0 ? 0.28 : -0.05, dir.z * 1.35);
            player.hurtMarked = true;
            player.fallDistance = 0;
            level.playSound(null, player.blockPosition(), SoundEvents.PHANTOM_SWOOP, SoundSource.PLAYERS, 1.0F, 1.7F);
        }
        s.invulnerableTicks = Math.max(s.invulnerableTicks, 3);
        float damage = 8F * power(player, Move.NEKOKAMISORI);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(1.2))) {
            if (target == player || !s.nekoHit.add(target.getId())) continue;
            cut(player, target, damage, 0.5, s.nekoVec, false);
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 1, 0, 0, 0, 0);
        }
        level.sendParticles(ParticleTypes.SQUID_INK, player.getX(), player.getY() + 0.9, player.getZ(), 5, 0.15, 0.4, 0.15, 0.0);
        if (t >= 17) s.nekoMove = null;
    }

    /** Rankyaku Hyoubi : un Pied Ouragan circulaire en forme de queue de leopard, qui coupe, assomme et projette en l'air. */
    private static void hyoubi(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player);
        float damage = 9F * power(player, Move.NEKOHYOUBI);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(6.5, 2.5, 6.5))) {
            Vec3 to = target.position().subtract(player.position());
            if (to.lengthSqr() < 0.01 || to.horizontalDistance() > 6.5 || new Vec3(to.x, 0, to.z).normalize().dot(way) < -0.3) continue;
            if (!Moves.canHit(player, target)) continue;
            cut(player, target, damage, 0.3, way, false);
            target.setDeltaMovement(target.getDeltaMovement().x, 1.0, target.getDeltaMovement().z);
            target.hurtMarked = true;
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 4));
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 40, 2));
        }
        // l'arc de la queue : un demi-cercle qui s'enroule
        double base = Math.atan2(way.z, way.x);
        for (int i = 0; i <= 14; i++) {
            double a = base - Math.PI * 0.6 + Math.PI * 1.2 * i / 14.0;
            double r = 2.2 + 3.4 * i / 14.0;
            level.sendParticles(ParticleTypes.SWEEP_ATTACK, player.getX() + Math.cos(a) * r, player.getY() + 0.8 + 0.05 * i, player.getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
            level.sendParticles(ParticleTypes.SQUID_INK, player.getX() + Math.cos(a) * r, player.getY() + 0.8, player.getZ() + Math.sin(a) * r, 2, 0.1, 0.1, 0.1, 0);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.3F, 0.6F);
    }

    /** Rankyaku Gaichou : un grand croissant d'air, large et net, qui fend ce qui est tendre et blesse tout sur 16 blocs. */
    private static void gaichou(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player), side = new Vec3(-way.z, 0, way.x);
        float damage = 15F * power(player, Move.NEKOGAICHOU);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(17, 4, 17))) {
            Vec3 to = target.position().subtract(player.position());
            double forward = to.dot(way);
            if (forward < 0.5 || forward > 16 || Math.abs(to.dot(side)) > 3.6 + target.getBbWidth() || Math.abs(to.y) > 4) continue;
            cut(player, target, damage, 1.0, way, false);
        }
        int broken = 0;
        for (int i = 1; i <= 14 && broken < 140; i++) {
            for (int l = -3; l <= 3; l++) {
                for (int h = 0; h <= 2; h++) {
                    BlockPos pos = BlockPos.containing(player.getX() + way.x * i + side.x * l, player.getY() + h, player.getZ() + way.z * i + side.z * l);
                    BlockState state = level.getBlockState(pos);
                    float hardness = state.isAir() ? -1 : state.getDestroySpeed(level, pos);
                    if (hardness >= 0 && hardness <= 0.8F) {
                        level.destroyBlock(pos, false);
                        broken++;
                    }
                }
            }
        }
        for (int i = 2; i <= 16; i += 2) {
            for (int l = -3; l <= 3; l += 2) {
                double lift = 1.0 + 0.12 * (3 - Math.abs(l));
                Vec3 at = player.position().add(way.scale(i)).add(side.scale(l)).add(0, lift, 0);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK, at.x, at.y, at.z, 1, 0, 0, 0, 0);
            }
        }
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.4F, 0.5F);
    }

    /** Sai Dai Ring, Rokuogan : une onde de choc immense devant soi, qui brise la roche et blesse de l'interieur. */
    private static void saidai(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 way = flat(player), side = new Vec3(-way.z, 0, way.x);
        float damage = 24F * power(player, Move.NEKOSAIDAI);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(13, 4, 13))) {
            Vec3 to = target.position().subtract(player.position());
            double forward = to.dot(way);
            if (forward < 0 || forward > 12 || Math.abs(to.dot(side)) > 1.5 + forward * 0.6 || !Moves.canHit(player, target)) continue;
            inner(player, target, damage);
            target.setDeltaMovement(target.getDeltaMovement().add(way.x * 1.8, 0.5, way.z * 1.8));
            target.hurtMarked = true;
        }
        int broken = 0;
        for (int i = 1; i <= 12 && broken < 320; i++) {
            int spread = (int) Math.min(6, 1 + i * 0.6);
            for (int l = -spread; l <= spread; l++) {
                for (int h = 0; h <= 2; h++) {
                    BlockPos pos = BlockPos.containing(player.getX() + way.x * i + side.x * l, player.getY() + h, player.getZ() + way.z * i + side.z * l);
                    BlockState state = level.getBlockState(pos);
                    float hardness = state.isAir() ? -1 : state.getDestroySpeed(level, pos);
                    if (hardness >= 0 && hardness <= 3.0F) {
                        level.destroyBlock(pos, false);
                        broken++;
                    }
                }
            }
        }
        for (double d = 2; d <= 12; d += 1.7) {
            Vec3 at = player.position().add(way.scale(d));
            double w = 0.6 + d * 0.4;
            level.sendParticles(ParticleTypes.CLOUD, at.x, at.y + 1, at.z, 8, w, 0.6, w, 0.05);
            level.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y + 1, at.z, 1, w * 0.5, 0.3, w * 0.5, 0);
        }
        level.sendParticles(ParticleTypes.SONIC_BOOM, player.getX() + way.x * 2, player.getY() + 1.2, player.getZ() + way.z * 2, 1, 0, 0, 0, 0);
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.8F, 0.6F);
    }

    // ------------------------------------------------------------------ queue et defense

    /** La queue s'enroule autour de l'ennemi le plus proche pour l'immobiliser. */
    private static void startTail(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        LivingEntity target = Moves.aimedTarget(player, 9);
        if (target == null) target = frontTarget(player, 9, 0.3);
        if (target == null) return;
        s.tailTarget = target;
        s.tailTicks = 80;
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.LEASH_KNOT_PLACE, SoundSource.PLAYERS, 1.2F, 0.6F);
    }

    private static void tail(ServerPlayer player, Powers.Session s) {
        LivingEntity target = s.tailTarget;
        s.tailTicks--;
        if (target == null || !target.isAlive() || target.level() != player.level() || target.distanceTo(player) > 14) {
            s.tailTicks = 0;
            s.tailTarget = null;
            return;
        }
        ServerLevel level = player.serverLevel();
        Vec3 hold = player.position().add(flat(player).scale(1.9));
        Vec3 pull = hold.subtract(target.position());
        // la queue ramene l'ennemi devant soi et le serre
        target.setDeltaMovement(pull.x * 0.25, Math.min(0, target.getDeltaMovement().y), pull.z * 0.25);
        target.hurtMarked = true;
        if (s.tailTicks % 5 == 0) {
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 12, 6));
            target.addEffect(new MobEffectInstance(MobEffects.JUMP, 12, 128));
        }
        if (s.tailTicks % 10 == 0) cut(player, target, 2F * power(player, Move.NEKOTAIL), 0, Vec3.ZERO, true);
        Vec3 from = player.position().add(0, 0.8, 0), to = target.position().add(0, target.getBbHeight() * 0.5, 0);
        for (int i = 0; i <= 6; i++) {
            Vec3 at = from.add(to.subtract(from).scale(i / 6.0));
            level.sendParticles(ParticleTypes.SQUID_INK, at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0);
        }
        if (s.tailTicks <= 0) s.tailTarget = null;
    }

    /** Tekkai Utsugi : le choc est absorbe et renvoye, plus fort, a celui qui a frappe. */
    public static void reflect(ServerPlayer owner, LivingEntity striker, float amount) {
        ServerLevel level = owner.serverLevel();
        float back = Math.min(40F, amount * 1.6F * power(owner, Move.NEKOTEKKAI));
        inner(owner, striker, back);
        level.sendParticles(ParticleTypes.EXPLOSION, owner.getX(), owner.getY() + 1.2, owner.getZ(), 1, 0, 0, 0, 0);
        level.sendParticles(ParticleTypes.CRIT, striker.getX(), striker.getY() + striker.getBbHeight() * 0.6, striker.getZ(), 15, 0.3, 0.3, 0.3, 0.3);
        level.playSound(null, owner.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.7F, 1.4F);
    }

    public static Component name(int form) { return Component.translatable("onepiecemod.neko.form." + form); }

    private NekoForm() {}
}
