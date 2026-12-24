package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.Set;

/**
 * Le fruit de la glisse : rien n'accroche sur cette peau. Passif : une attaque sur trois glisse dessus, et on file plus
 * vite en courant. Six techniques : glissade, toupie, mains glissantes, sol lustre, peau parfaite et palet.
 */
public final class SlipForm {
    private static final DustParticleOptions SHINE = new DustParticleOptions(new Vector3f(1.0F, 0.72F, 0.86F), 1.2F);
    private static final BlockState FLOOR = Blocks.BLUE_ICE.defaultBlockState();
    /** La part des attaques qui glissent sans rien faire. */
    public static final float SLIP_CHANCE = 0.33F;

    static boolean alive(ServerPlayer player) { return player.isAlive() && !player.isRemoved() && Powers.fruit(player) == Fruit.SUBE; }

    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (off) {
            if (s.slipTicks > 0) ShowEntity.drop(player, ShowEntity.Kind.PEARL, 6);
            s.slipTicks = 0;
            return;
        }
        if (player.isSprinting() && player.tickCount % 5 == 0) {
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 12, 0, true, false, false));
            player.serverLevel().sendParticles(SHINE, player.getX(), player.getY() + 0.05, player.getZ(), 2, 0.2, 0, 0.2, 0);
        }
        if (s.slipTicks > 0) {
            if (--s.slipTicks == 0) ShowEntity.drop(player, ShowEntity.Kind.PEARL, 6);
            else if (player.tickCount % 20 == 0) ShowEntity.keep(player, ShowEntity.Kind.PEARL, 1, s.slipTicks + 10);
        }
    }

    public static boolean use(ServerPlayer player, Move move, LivingEntity target) {
        switch (move) {
            case SLIPDASH -> dash(player, move);
            case SLIPSPIN -> spin(player, move);
            case SLIPHANDS -> { if (target == null) return false; hands(player, target); }
            case SLIPFLOOR -> floor(player, move);
            case SLIPSKIN -> {
                Powers.session(player).slipTicks = 160;
                ShowEntity.wear(player, ShowEntity.Kind.PEARL, 1, 0, 170);
                PoisonForm.sound(player, SoundEvents.AMETHYST_BLOCK_CHIME, 2F, 1.3F);
            }
            case SLIPPUCK -> { if (target == null) return false; puck(player, move, target); }
            default -> { return false; }
        }
        return true;
    }

    /** On file droit devant en glissant sur le sol ; ceux qu'on touche sont fauches. */
    private static void dash(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 dir = EarthForm.flat(player);
        Set<Integer> hit = new HashSet<>();
        PoisonForm.sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 1F, 1.8F);
        ShowEntity.wear(player, ShowEntity.Kind.SLIDE, 1, 0, 26);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 16) {
                ShowEntity.drop(player, ShowEntity.Kind.SLIDE, 6);
                return true;
            }
            double speed = 1.5 * (1 - t / 22.0);
            player.setDeltaMovement(dir.x * speed, Math.min(player.getDeltaMovement().y, 0.05), dir.z * speed);
            player.hurtMarked = true;
            player.fallDistance = 0;
            level.sendParticles(SHINE, player.getX(), player.getY() + 0.1, player.getZ(), 2, 0.4, 0.05, 0.4, 0);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(1.1, 0.4, 1.1), x -> Moves.canHit(player, x))) {
                if (!hit.add(e.getId())) continue;
                EarthForm.hurt(player, e, 6F * power, dir, 1.0);
                e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 2));
            }
            return false;
        });
    }

    /** On tourne sur soi-meme : tout ce qui touche la peau part en glissant dans tous les sens. */
    private static void spin(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        ShowEntity.wear(player, ShowEntity.Kind.SPIN, 4.2, 0, 26);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 18) {
                ShowEntity.drop(player, ShowEntity.Kind.SPIN, 5);
                return true;
            }
            if (t % 5 == 1) {
                level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.9F, 1.4F + t * 0.03F);
                for (LivingEntity e : PoisonForm.near(player, player.position(), 4.2)) {
                    Vec3 way = e.position().subtract(player.position()).multiply(1, 0, 1);
                    e.invulnerableTime = 0;
                    EarthForm.hurt(player, e, 3F * power, way.lengthSqr() < 1e-4 ? EarthForm.flat(player) : way.normalize(), t > 14 ? 1.8 : 0.1);
                }
            }
            return false;
        });
    }

    /** Ce que la cible tient lui glisse des mains, et ses coups ne valent plus rien. */
    private static void hands(ServerPlayer player, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        for (EquipmentSlot slot : new EquipmentSlot[]{EquipmentSlot.MAINHAND, EquipmentSlot.OFFHAND}) {
            ItemStack held = target.getItemBySlot(slot);
            if (held.isEmpty()) continue;
            ItemStack dropped = held.copy();
            target.setItemSlot(slot, ItemStack.EMPTY);
            var item = target.spawnAtLocation(dropped, 0.8F);
            if (item != null) {
                item.setPickUpDelay(60);
                Vec3 way = target.position().subtract(player.position()).multiply(1, 0, 1);
                if (way.lengthSqr() > 1e-4) item.setDeltaMovement(way.normalize().scale(0.45).add(0, 0.25, 0));
            }
        }
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 160, 2));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 160, 2));
        ShowEntity.on(player, ShowEntity.Kind.SOAP, target, 1, 20);
        level.playSound(null, target.blockPosition(), SoundEvents.HONEY_BLOCK_SLIDE, SoundSource.PLAYERS, 1.8F, 1.7F);
    }

    /** Le sol vise devient lisse comme un miroir dix secondes ; les ennemis y perdent l'equilibre. */
    private static void floor(ServerPlayer player, Move move) {
        ServerLevel level = player.serverLevel();
        double radius = 5 * Skills.scale(player, move);
        Vec3 at = PoisonForm.aim(player, 18);
        int reach = Mth.ceil(radius);
        ShowEntity.show(player, ShowEntity.Kind.FLOOR, at, EarthForm.flat(player), radius, 0, 200);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.AMETHYST_BLOCK_PLACE, SoundSource.PLAYERS, 1.8F, 1.4F);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || t >= 200) return true;
            if (t < 10) {
                double from = radius * t / 10, to = radius * (t + 1) / 10;
                for (int x = -reach; x <= reach; x++) for (int z = -reach; z <= reach; z++) {
                    double d = Math.sqrt(x * x + z * z);
                    if (d < from || d >= to) continue;
                    int g = EarthForm.ground(level, at.x + x, at.y, at.z + z, 2);
                    if (g == EarthForm.NONE || Math.abs(g + 1 - at.y) > 3) continue;
                    BlockPos pos = new BlockPos(Mth.floor(at.x + x), g, Mth.floor(at.z + z));
                    if (level.getBlockState(pos).isCollisionShapeFullBlock(level, pos)) EarthForm.place(level, pos, FLOOR, 200 - t);
                }
            }
            if (t % 12 == 6) for (LivingEntity e : PoisonForm.near(player, at, radius)) {
                double a = level.random.nextDouble() * Math.PI * 2;
                e.setDeltaMovement(e.getDeltaMovement().add(Math.cos(a) * 0.55, 0.12, Math.sin(a) * 0.55));
                e.hurtMarked = true;
                e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 24, 2));
                e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 24, 1));
            }
            return false;
        });
    }

    /** La cible file comme un palet : trois secondes sans s'arreter, elle rebondit sur les murs et percute les autres. */
    private static void puck(ServerPlayer player, Move move, LivingEntity target) {
        ServerLevel level = player.serverLevel();
        float power = Skills.scale(player, move);
        Vec3 way = target.position().subtract(player.position()).multiply(1, 0, 1);
        Vec3[] dir = {way.lengthSqr() < 1e-4 ? EarthForm.flat(player) : way.normalize()};
        int[] rest = {0}, bounces = {0};
        EarthForm.hurt(player, target, 5F * power, Vec3.ZERO, 0);
        PoisonForm.sound(player, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.5F, 1.5F);
        Vec3[] last = {target.position()};
        ShowEntity puck = ShowEntity.on(player, ShowEntity.Kind.PUCK, target, 1, 70);
        EarthForm.start(level, player, (j, t) -> {
            if (!alive(player) || !target.isAlive() || t >= 60) return true;
            Vec3 here = target.position();
            double speed = 1.15 * (1 - t / 90.0);
            // bloque contre un mur : on repart dans l'autre sens
            Vec3 moved = here.subtract(last[0]);
            if (t > 2 && rest[0] <= 0 && bounces[0] < 5 && (target.horizontalCollision || moved.dot(dir[0]) < speed * 0.25)) {
                boolean alongX = Math.abs(moved.x) < Math.abs(dir[0].x) * speed * 0.4, alongZ = Math.abs(moved.z) < Math.abs(dir[0].z) * speed * 0.4;
                dir[0] = new Vec3(alongX || !alongZ ? -dir[0].x : dir[0].x, 0, alongZ || !alongX ? -dir[0].z : dir[0].z);
                rest[0] = 5;
                bounces[0]++;
                target.invulnerableTime = 0;
                EarthForm.hurt(player, target, 4F * power, Vec3.ZERO, 0);
                ShowEntity.show(player, ShowEntity.Kind.BUMP, here.add(0, target.getBbHeight() * 0.5, 0), dir[0], 1, 0, 9);
                level.playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1.2F, 0.8F);
            }
            rest[0]--;
            last[0] = here;
            target.setDeltaMovement(dir[0].x * speed, Math.min(target.getDeltaMovement().y, 0), dir[0].z * speed);
            target.hurtMarked = true;
            puck.at(here, dir[0]);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(0.5), x -> x != target && Moves.canHit(player, x))) {
                if (e.invulnerableTime > 0) continue;
                EarthForm.hurt(player, e, 5F * power, dir[0], 0.9);
            }
            return false;
        }).onEnd = () -> puck.leave(5);
    }

    private SlipForm() {}
}
