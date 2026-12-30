package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Le monde fendu de la Sibylle : clic droit, une vague part autour de soi, eteint les flammes, et l'eau devient une amie (respirer, nager vite, voir). */
public class OrbeSibylle extends Item {
    private static final int REPOS = 400, DUREE = 1200;

    public OrbeSibylle(Properties properties) { super(properties.stacksTo(1)); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        player.getCooldowns().addCooldown(this, REPOS);
        if (level instanceof ServerLevel server) {
            level.playSound(null, player.blockPosition(), SoundEvents.CONDUIT_ACTIVATE, SoundSource.PLAYERS, 1.4F, 1.1F);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_SPLASH_HIGH_SPEED, SoundSource.PLAYERS, 1.2F, 0.7F);
            for (int r = 1; r <= 6; r++) for (int i = 0; i < r * 9; i++) {
                double a = i * Mth.TWO_PI / (r * 9), x = player.getX() + Math.cos(a) * r, z = player.getZ() + Math.sin(a) * r;
                server.sendParticles(ParticleTypes.SPLASH, x, player.getY() + 0.2, z, 3, 0.15, 0.1, 0.15, 0.2);
                if (i % 5 == 0) server.sendParticles(ParticleTypes.GLOW, x, player.getY() + 0.4, z, 1, 0.1, 0.2, 0.1, 0.05);
            }
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(6, 2.5, 6), e -> Moves.canHit(player, e))) {
                Vec3 to = e.position().subtract(player.position()).multiply(1, 0, 1);
                if (to.length() > 6.5 || !e.hurt(level.damageSources().indirectMagic(player, player), 7)) continue;
                Vec3 way = to.normalize();
                double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
                e.setDeltaMovement(e.getDeltaMovement().add(way.x * 1.2 * held, 0.45 * held, way.z * 1.2 * held));
                e.hurtMarked = true;
            }
            player.clearFire();
            player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, DUREE, 0, false, false, true));
            player.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE, DUREE, 0, false, false, true));
            player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, DUREE, 0, false, false, true));
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.orbe_sibylle.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
}
