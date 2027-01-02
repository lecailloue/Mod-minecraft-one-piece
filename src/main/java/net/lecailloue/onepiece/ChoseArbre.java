package net.lecailloue.onepiece;

import net.lecailloue.onepiece.world.PetitPeuple;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Ce que seul le petit peuple de l'arbre vend (world/PetitPeuple) : la feuille d'or qui leur sert de monnaie, la seve, la graine de bond, les spores, le bourgeon de retour, le sifflet de racine. */
public class ChoseArbre extends Item {
    public enum Genre { FEUILLE, SEVE, BOND, SPORES, BOURGEON, SIFFLET }

    private final Genre genre;

    public ChoseArbre(Genre genre, Properties properties) {
        super(properties);
        this.genre = genre;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.peuple.objet." + genre.name().toLowerCase(java.util.Locale.ROOT)).withStyle(ChatFormatting.GRAY)); }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity entity) { return genre == Genre.SEVE ? 32 : genre == Genre.BOND ? 16 : genre == Genre.BOURGEON ? 50 : 0; }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) { return genre == Genre.SEVE ? UseAnim.DRINK : genre == Genre.BOND ? UseAnim.EAT : genre == Genre.BOURGEON ? UseAnim.BOW : UseAnim.NONE; }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        switch (genre) {
            case FEUILLE -> { return InteractionResultHolder.pass(stack); }
            case SEVE, BOND -> { return ItemUtils.startUsingInstantly(level, player, hand); }
            case BOURGEON -> {
                if (level.dimension() != net.lecailloue.onepiece.world.Travel.GRAND_LINE) {
                    if (!level.isClientSide) player.displayClientMessage(Component.translatable("onepiecemod.peuple.loin").withStyle(ChatFormatting.GRAY), true);
                    return InteractionResultHolder.fail(stack);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.AZALEA_LEAVES_PLACE, SoundSource.PLAYERS, 1, 0.7F);
                return ItemUtils.startUsingInstantly(level, player, hand);
            }
            default -> {
                player.getCooldowns().addCooldown(this, genre == Genre.SPORES ? 24 : 2400);
                if (level instanceof ServerLevel server) {
                    if (genre == Genre.SPORES) {
                        souffle(server, player);
                        stack.consume(1, player);
                    } else if (siffle(server, player) > 0) stack.hurtAndBreak(1, player, LivingEntity.getSlotForHand(hand));
                }
                return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
            }
        }
    }

    @Override
    public void onUseTick(Level level, LivingEntity entity, ItemStack stack, int reste) {
        if (genre != Genre.BOURGEON || !(level instanceof ServerLevel server)) return;
        double a = reste * 0.55, r = 0.4 + reste * 0.018;
        for (int i = 0; i < 3; i++) server.sendParticles(ParticleTypes.CHERRY_LEAVES, entity.getX() + Math.cos(a + i * 2.1) * r, entity.getY() + 2.1 - reste * 0.035, entity.getZ() + Math.sin(a + i * 2.1) * r, 1, 0, 0, 0, 0);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (!(level instanceof ServerLevel server)) return stack;
        switch (genre) {
            case SEVE -> {
                List<net.minecraft.core.Holder<MobEffect>> mauvais = new ArrayList<>();
                for (MobEffectInstance e : entity.getActiveEffects()) if (e.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) mauvais.add(e.getEffect());
                mauvais.forEach(entity::removeEffect);
                entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 1));
                entity.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 1800, 1));
                server.sendParticles(ParticleTypes.WAX_ON, entity.getX(), entity.getY() + 1, entity.getZ(), 24, 0.4, 0.6, 0.4, 0.4);
                if (entity instanceof Player p && !p.hasInfiniteMaterials()) {
                    stack.shrink(1);
                    ItemStack vide = new ItemStack(Items.GLASS_BOTTLE);
                    if (stack.isEmpty()) return vide;
                    if (!p.getInventory().add(vide)) p.drop(vide, false);
                }
                return stack;
            }
            case BOND -> {
                entity.addEffect(new MobEffectInstance(MobEffects.JUMP, 900, 3));
                entity.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 900, 0));
                level.playSound(null, entity.blockPosition(), SoundEvents.SLIME_JUMP, SoundSource.PLAYERS, 1, 1.5F);
                stack.consume(1, entity);
            }
            case BOURGEON -> {
                if (entity instanceof ServerPlayer p && PetitPeuple.rentre(server, p)) stack.consume(1, entity);
            }
            default -> { }
        }
        return stack;
    }

    /** Un nuage de spores : tout ce qui est devant s'engourdit. Rend combien. */
    public static int souffle(ServerLevel level, Player player) {
        Vec3 o = player.getEyePosition().add(player.getLookAngle().scale(3.5));
        int n = 0;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(o, o).inflate(4, 3, 4), e -> e != player && e.isAlive() && !(e instanceof Sylvestre s && s.estPaisible()) && !e.isAlliedTo(player))) {
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 180, 4), player);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 180, 2), player);
            n++;
        }
        for (int i = 0; i < 70; i++) {
            Vec3 v = player.getLookAngle().add(level.random.nextGaussian() * 0.35, level.random.nextGaussian() * 0.25, level.random.nextGaussian() * 0.35).scale(0.35);
            level.sendParticles(i % 3 == 0 ? ParticleTypes.WARPED_SPORE : ParticleTypes.SPORE_BLOSSOM_AIR, player.getX() + player.getLookAngle().x + v.x * i * 0.14, player.getEyeY() - 0.3 + v.y * i * 0.14, player.getZ() + player.getLookAngle().z + v.z * i * 0.14, 1, 0.2, 0.2, 0.2, 0);
            if (i % 4 == 0) level.sendParticles(ParticleTypes.EFFECT, o.x, o.y, o.z, 2, 1.8, 1, 1.8, 0);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.PUFFER_FISH_BLOW_OUT, SoundSource.PLAYERS, 1, 0.8F);
        return n;
    }

    /** Deux enfants de l'arbre sortent de terre, et se battent pour qui a siffle. */
    public static int siffle(ServerLevel level, Player player) {
        level.playSound(null, player.blockPosition(), SoundEvents.NOTE_BLOCK_FLUTE.value(), SoundSource.PLAYERS, 2, 1.4F);
        int n = 0;
        for (int i = 0; i < 16 && n < 2; i++) {
            double a = player.getYRot() * Math.PI / 180 + (i % 2 == 0 ? 1 : -1) * (0.9 + i * 0.16);
            BlockPos q = BlockPos.containing(player.getX() - Math.sin(a) * 2.4, player.getY() + 0.5, player.getZ() + Math.cos(a) * 2.4);
            for (int h = 1; h >= -2; h--) {
                BlockPos p = q.above(h);
                if (!level.getBlockState(p).getCollisionShape(level, p).isEmpty() || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty() || level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()) continue;
                Sylvestre.nait(level, Vec3.atBottomCenterOf(p), Sylvestre.REJETON, null, null, 1 + n * 6).ami(player);
                n++;
                break;
            }
        }
        return n;
    }
}
