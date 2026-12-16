package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/** Magnetisme : reconnaitre le metal, l'attirer, le repousser. */
public final class Magnet {

    public static boolean isMetal(ItemStack stack) {
        if (stack.isEmpty()) return false;
        String name = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
        if (name.startsWith("golden_apple") || name.startsWith("enchanted_golden") || name.equals("golden_carrot")) return false;
        for (String metal : new String[]{"iron", "gold", "netherite", "chainmail", "copper", "anvil", "bucket", "shears", "chain", "kairoseki"}) {
            if (name.contains(metal)) return true;
        }
        return false;
    }

    public static boolean isMetal(LivingEntity entity) {
        if (entity instanceof IronGolem) return true;
        for (EquipmentSlot slot : EquipmentSlot.values()) if (isMetal(entity.getItemBySlot(slot))) return true;
        return false;
    }

    private static void pull(Entity entity, Vec3 to, double strength) {
        Vec3 way = to.subtract(entity.position());
        if (way.length() < 1) return;
        entity.setDeltaMovement(way.normalize().scale(Math.min(strength, way.length() * 0.25)).add(0, 0.2, 0));
        entity.hurtMarked = true;
    }

    /** Passif : les objets en metal viennent tout seuls. */
    public static void collect(ServerPlayer player) {
        for (ItemEntity item : player.level().getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(6),
                i -> !i.hasPickUpDelay() && isMetal(i.getItem()))) {
            pull(item, player.position().add(0, 0.5, 0), 0.4);
        }
    }

    /** Attire les ennemis qui portent du metal et leur arrache leur arme. */
    public static void attract(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(16))) {
            if (!Moves.canHit(player, target) || !isMetal(target)) continue;
            ItemStack weapon = target.getMainHandItem();
            if (target instanceof Mob && isMetal(weapon)) {
                ItemEntity item = target.spawnAtLocation(weapon.copy(), 1.0F);
                target.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
                if (item != null) pull(item, player.position(), 1.2);
            }
            pull(target, player.position(), 1.4);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, target.getX(), target.getY() + 1, target.getZ(), 15, 0.3, 0.5, 0.3, 0.1);
        }
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(16), i -> isMetal(i.getItem()))) {
            pull(item, player.position(), 1.2);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_POWER_SELECT, SoundSource.PLAYERS, 1F, 1.5F);
    }

    /** Onde magnetique : repousse les ennemis et renvoie les projectiles. */
    public static void repel(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(8))) {
            if (!Moves.canHit(player, target) || target.distanceTo(player) > 8) continue;
            Vec3 away = target.position().subtract(player.position()).multiply(1, 0, 1).normalize();
            target.hurt(level.damageSources().mobProjectile(player, player), isMetal(target) ? 9 : 5);
            target.setDeltaMovement(away.x * 1.6, 0.6, away.z * 1.6);
            target.hurtMarked = true;
        }
        for (Projectile projectile : level.getEntitiesOfClass(Projectile.class, player.getBoundingBox().inflate(8))) {
            Vec3 away = projectile.position().subtract(player.getEyePosition()).normalize();
            projectile.setDeltaMovement(away.scale(1.5));
            projectile.hurtMarked = true;
        }
        for (int i = 0; i < 36; i++) {
            double angle = i * Math.PI / 18;
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, player.getX() + Math.cos(angle) * 3, player.getY() + 1,
                    player.getZ() + Math.sin(angle) * 3, 3, 0.1, 0.3, 0.1, 0.3);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THUNDER.value(), SoundSource.PLAYERS, 0.6F, 1.8F);
    }

    private Magnet() {}
}
