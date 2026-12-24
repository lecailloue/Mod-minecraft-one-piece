package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.IntConsumer;

/**
 * Le Titan magnetique du fruit de Kidd : la ferraille s'assemble autour du joueur, qui le pilote depuis son dos. Il flotte au ras du
 * sol, frappe le sol du poing et lance trois ondes magnetiques ; au clic gauche, il donne un coup de poing, un bras puis l'autre. Le dessin
 * est cote client (MagnetTitan).
 */
public final class TitanForm {
    /** Ce que les clients savent (les deux bits de la forme) : a pied, Titan, Titan qui frappe, Titan qui lance ses ondes. */
    public static final int NONE = 0, TITAN = 1, STRIKE = 2, WAVE = 3;
    /** L'assemblage est joue une fois et demie plus vite ; les attaques, a leur vitesse. */
    public static final float ASSEMBLY_SPEED = 1.5F;
    public static final int TIME = 600, ASSEMBLY = 46, STRIKE_TIME = 40, HIT_AT = 16, WAVE_TIME = 56, RING = 21;
    /** Le depart de chacun des trois anneaux, en ticks. */
    private static final int[] RINGS = {18, 22, 27};
    private static final double RADIUS = 6.5;
    /** Un coup de poing : il touche au bout de PUNCH_HIT ticks, dure PUNCH_TIME, et le bras d'apres part au bout de PUNCH. */
    public static final int PUNCH = 10, PUNCH_HIT = 4, PUNCH_TIME = 12;
    /** Jusqu'ou va le poing, a partir du torse, et ce que vise le pilote, a partir de ses yeux. */
    private static final double PUNCH_REACH = 6, PUNCH_AIM = 8;
    private static final ResourceLocation BODY = OnePieceMod.id("titan_body");

    public static boolean is(Player player) { return Powers.fruit(player) == Fruit.JIKI && Powers.session(player).titanTicks > 0; }

    private record Gift(Holder<Attribute> attribute, double amount, AttributeModifier.Operation how) {}

    private static List<Gift> gifts() {
        AttributeModifier.Operation add = AttributeModifier.Operation.ADD_VALUE;
        return List.of(new Gift(Attributes.SCALE, 2, AttributeModifier.Operation.ADD_MULTIPLIED_BASE), new Gift(Attributes.ARMOR, 14, add), new Gift(Attributes.ATTACK_DAMAGE, 8, add),
                new Gift(Attributes.KNOCKBACK_RESISTANCE, 1, add), new Gift(Attributes.ENTITY_INTERACTION_RANGE, 5, add), new Gift(Attributes.BLOCK_INTERACTION_RANGE, 4, add), new Gift(Attributes.STEP_HEIGHT, 1.4, add));
    }

    private static boolean refuse(ServerPlayer player, String why) {
        player.displayClientMessage(Component.translatable(why), true);
        return false;
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        player.serverLevel().playSound(null, player.getX(), player.getY() + 1.5, player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
    }

    /** La ferraille du voisinage vole et s'assemble. */
    public static boolean start(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Vec3 p = player.position();
        if (!level.noCollision(player, new AABB(p.x - 0.9, p.y + 0.01, p.z - 0.9, p.x + 0.9, p.y + 5.4, p.z + 0.9))) return refuse(player, "onepiecemod.titan.noroom");
        Powers.Session s = Powers.session(player);
        s.titanTicks = TIME;
        s.form = TITAN;
        s.titanPunch = 1000;
        s.titanAim = -1;
        for (Gift gift : gifts()) Powers.modifier(player.getAttribute(gift.attribute), new AttributeModifier(BODY, gift.amount, gift.how));
        sound(player, SoundEvents.BEACON_ACTIVATE, 1.5F, 1.4F);
        EarthForm.start(level, player, (job, t) -> {
            if (player.isRemoved() || !is(player)) return true;
            if (t % 6 == 2) sound(player, SoundEvents.ANVIL_PLACE, 0.5F, 0.6F + t * 0.012F);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, player.getX(), player.getY() + 2.5, player.getZ(), 6, 2, 1.6, 2, 0.15);
            return t >= ASSEMBLY - 10;
        });
        Powers.sync(player);
        return true;
    }

    /** Le Titan se disloque : fin du temps, technique repassee, eau, fruit perdu ou deconnexion. */
    public static void end(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        AttributeInstance scale = player.getAttribute(Attributes.SCALE);
        if (s.titanTicks <= 0 && (scale == null || !scale.hasModifier(BODY))) return;
        s.titanTicks = 0;
        s.form = NONE;
        for (Gift gift : gifts()) Powers.remove(player.getAttribute(gift.attribute), BODY);
        player.fallDistance = 0;
        player.serverLevel().sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.IRON_BLOCK.defaultBlockState()), player.getX(), player.getY() + 2.4, player.getZ(), 140, 2, 1.4, 2, 0.15);
        sound(player, SoundEvents.ANVIL_DESTROY, 0.8F, 0.6F);
        Powers.sync(player);
    }

    static void tick(ServerPlayer player, Powers.Session s) {
        if (s.titanTicks <= 0) return;
        if (--s.titanTicks == 0) {
            s.titanTicks = 1;
            end(player);
            return;
        }
        // il flotte : il ne tombe jamais vite
        if (s.titanTicks % 10 == 0) player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 30, 0, true, false, false));
        player.fallDistance = 0;

        if (++s.titanPunch == PUNCH_HIT && s.form == TITAN) hit(player, s);
    }

    /** Assemble, et libre de ses bras. */
    private static boolean ready(Powers.Session s) { return s.form == TITAN && s.titanTicks > 0 && s.titanTicks <= TIME - ASSEMBLY; }

    /** Le pilote a frappe a la main : c'est le Titan qui donne le coup de poing. Le client tient le rythme ; le reseau peut serrer deux coups de quelques ticks. */
    static void punch(ServerPlayer player, boolean left) {
        Powers.Session s = Powers.session(player);
        if (!is(player) || !ready(s) || s.titanPunch < PUNCH - 3) return;
        s.titanPunch = 0;
        sound(player, SoundEvents.IRON_GOLEM_ATTACK, 1.1F, 0.65F);
        if (!(player instanceof FakePlayer)) PacketDistributor.sendToPlayersTrackingEntity(player, new Net.GearPose(player.getId(), left ? 1 : 2));
    }

    /** Ce que la main du pilote allait toucher, c'est le poing du Titan qui le touche, quand il arrive. */
    static void attack(AttackEntityEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !is(player) || !(event.getTarget() instanceof LivingEntity target) || !Moves.canHit(player, target)) return;
        Powers.Session s = Powers.session(player);
        if (!ready(s)) return;
        event.setCanceled(true);
        s.titanAim = target.getId();
    }

    /** Le poing part du torse vers ce que regarde le pilote ; il est assez gros pour toucher aussi ce qu'il frole. */
    private static void hit(ServerPlayer player, Powers.Session s) {
        ServerLevel level = player.serverLevel();
        Vec3 eye = player.getEyePosition(), chest = player.position().add(0, player.getScale() * 1.07, 0);
        BlockHitResult seen = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(PUNCH_AIM)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        Vec3 way = seen.getLocation().subtract(chest), fist = way.length() > PUNCH_REACH ? chest.add(way.normalize().scale(PUNCH_REACH)) : chest.add(way);
        Set<LivingEntity> struck = new HashSet<>(level.getEntitiesOfClass(LivingEntity.class, new AABB(chest, fist).inflate(3), e -> {
            AABB wide = e.getBoundingBox().inflate(1.3, 1.8, 1.3);
            return Moves.canHit(player, e) && (wide.contains(chest) || wide.clip(chest, fist).isPresent());
        }));
        // celui que le pilote visait, meme un peu plus loin
        if (level.getEntity(s.titanAim) instanceof LivingEntity aimed && Moves.canHit(player, aimed) && aimed.distanceTo(player) < 12) struck.add(aimed);
        s.titanAim = -1;
        float damage = (float) player.getAttributeValue(Attributes.ATTACK_DAMAGE);
        for (LivingEntity e : struck) hurt(player, e, damage, player.position(), 0.7);

        Vec3 at = way.length() > 4.2 ? chest.add(way.normalize().scale(4.2)) : fist;
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, struck.isEmpty() ? 8 : 24, 0.5, 0.5, 0.5, 0.3);
        BlockState wall = level.getBlockState(seen.getBlockPos());
        boolean ground = seen.getType() == HitResult.Type.BLOCK && way.length() <= PUNCH_REACH && !wall.isAir();
        if (ground) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, wall), fist.x, fist.y, fist.z, 30, 0.6, 0.4, 0.6, 0.15);
        if (struck.isEmpty() && !ground) return;
        level.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 16, 0.6, 0.6, 0.6, 0.4);
        sound(player, SoundEvents.ANVIL_LAND, struck.isEmpty() ? 0.35F : 0.6F, 1.15F + player.getRandom().nextFloat() * 0.15F);
        if (!struck.isEmpty()) player.causeFoodExhaustion(0.1F);
    }

    public static boolean use(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        if (!is(player)) return refuse(player, "onepiecemod.titan.needform");
        if (s.form != TITAN || s.titanTicks > TIME - ASSEMBLY) return refuse(player, "onepiecemod.neko.busy");
        if (move == Move.TITANSTRIKE) strike(player, move);
        else wave(player, move);
        return true;
    }

    /** Joue une attaque jusqu'au bout ; perdre le Titan l'arrete. */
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

    private static List<LivingEntity> near(ServerPlayer player, Vec3 at, double radius) {
        return player.serverLevel().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius + 1, 3, radius + 1),
                e -> Moves.canHit(player, e) && e.position().subtract(at).horizontalDistance() <= radius + e.getBbWidth() / 2);
    }

    /** Le metal qu'on porte se retourne contre soi. */
    private static void hurt(ServerPlayer player, LivingEntity e, float damage, Vec3 from, double push) {
        Vec3 away = e.position().subtract(from).multiply(1, 0, 1);
        e.invulnerableTime = 0;
        EarthForm.hurt(player, e, damage * (Magnet.isMetal(e) ? 1.4F : 1), away.lengthSqr() < 0.01 ? Vec3.directionFromRotation(0, player.getYRot()) : away.normalize(), push);
    }

    /** Le poing droit s'ecrase au sol, trois blocs et demi devant. */
    private static void strike(ServerPlayer player, Move move) {
        float damage = 18 * Skills.scale(player, move);
        sound(player, SoundEvents.RAVAGER_ATTACK, 1.2F, 0.5F);
        act(player, STRIKE, STRIKE_TIME, t -> {
            if (t != HIT_AT) return;
            ServerLevel level = player.serverLevel();
            Vec3 at = player.position().add(Vec3.directionFromRotation(0, player.getYRot()).scale(3.5));
            BlockState ground = level.getBlockState(BlockPos.containing(at.x, at.y - 0.5, at.z));
            if (!ground.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), at.x, at.y + 0.3, at.z, 90, 1.6, 0.3, 1.6, 0.3);
            level.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y + 0.8, at.z, 4, 1.2, 0.3, 1.2, 0);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y + 0.6, at.z, 40, 1.8, 0.4, 1.8, 0.4);
            sound(player, SoundEvents.ANVIL_LAND, 1.4F, 0.5F);
            sound(player, SoundEvents.GENERIC_EXPLODE.value(), 1.2F, 0.8F);
            for (LivingEntity e : near(player, at, 3.4)) hurt(player, e, damage, player.position(), 1);
        });
    }

    /** Trois anneaux magnetiques partent du sol : chacun blesse et repousse quand il passe ; les projectiles repartent. */
    private static void wave(ServerPlayer player, Move move) {
        float damage = 6 * Skills.scale(player, move);
        List<Set<Integer>> hit = List.of(new HashSet<>(), new HashSet<>(), new HashSet<>());
        sound(player, SoundEvents.BEACON_POWER_SELECT, 1.5F, 0.6F);
        act(player, WAVE, WAVE_TIME, t -> {
            for (int i = 0; i < RINGS.length; i++) {
                int b = t - RINGS[i];
                if (b < 0 || b > RING) continue;
                if (b == 0) sound(player, SoundEvents.TRIDENT_THUNDER.value(), 0.7F, 1.3F + i * 0.2F);
                for (LivingEntity e : near(player, player.position(), 0.8 + RADIUS * b / RING)) if (hit.get(i).add(e.getId())) hurt(player, e, damage, player.position(), 0.9);
            }
            if (t < RINGS[0] || t > RINGS[2] + 10) return;
            for (Projectile projectile : player.serverLevel().getEntitiesOfClass(Projectile.class, player.getBoundingBox().inflate(6), p -> p.getOwner() != player)) {
                projectile.setDeltaMovement(projectile.position().subtract(player.position().add(0, 2.5, 0)).normalize().scale(1.5));
                projectile.hurtMarked = true;
            }
        });
    }

    private TitanForm() {}
}
