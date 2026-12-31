package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Le poing du colosse : lourd, il projette ce qu'il frappe ; clic droit, une faille court droit devant et fait sauter ce qui s'y trouve. */
public class GanteletColosse extends Item {
    private static final int REPOS = 110, LONG = 12;

    public GanteletColosse(Properties properties) {
        super(properties.stacksTo(1).attributes(ItemAttributeModifiers.builder()
                .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_ID, 11, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_ID, -2.9, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_KNOCKBACK, new AttributeModifier(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "gantelet_colosse"), 1.6, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.KNOCKBACK_RESISTANCE, new AttributeModifier(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "gantelet_colosse_appui"), 0.4, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND).build()));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND || !player.onGround()) return InteractionResultHolder.pass(stack);
        player.getCooldowns().addCooldown(this, REPOS);
        if (level instanceof ServerLevel server) {
            level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.8F, 0.8F);
            level.playSound(null, player.blockPosition(), SoundEvents.DEEPSLATE_BREAK, SoundSource.PLAYERS, 2, 0.5F);
            Vec3 way = Vec3.directionFromRotation(0, player.getYRot());
            Set<Integer> pris = new HashSet<>();
            double y = player.getY();
            for (int i = 1; i <= LONG; i++) {
                Vec3 p = player.position().add(way.scale(i));
                BlockPos.MutableBlockPos q = BlockPos.containing(p.x, y + 1.2, p.z).mutable();
                int n = 0;
                while (n++ < 5 && level.getBlockState(q).getCollisionShape(level, q).isEmpty()) q.move(0, -1, 0);
                if (n == 1) break;   // un mur
                if (n > 5) continue;
                y = q.getY() + 1;
                BlockState sol = level.getBlockState(q);
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sol.isAir() || i % 3 == 0 ? Blocks.CALCITE.defaultBlockState() : sol), p.x, y + 0.2, p.z, 22, 0.4, 0.3 + i * 0.03, 0.4, 0.2);
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(p.x, y, p.z, p.x, y + 2, p.z).inflate(1.3, 0.4, 1.3), e -> Moves.canHit(player, e))) {
                    if (!pris.add(e.getId()) || !e.hurt(level.damageSources().playerAttack(player), 10)) continue;
                    double held = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
                    e.setDeltaMovement(e.getDeltaMovement().add(way.x * 0.3 * held, 0.85 * held, way.z * 0.3 * held));
                    e.hurtMarked = true;
                }
            }
            if (player instanceof ServerPlayer p) p.swing(hand, true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.gantelet_colosse.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
}
