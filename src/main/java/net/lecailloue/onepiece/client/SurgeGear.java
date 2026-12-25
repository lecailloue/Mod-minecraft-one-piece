package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.entity.layers.CustomHeadLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.armortrim.ArmorTrim;
import net.minecraft.world.level.block.AbstractSkullBlock;
import net.neoforged.neoforge.client.ClientHooks;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import org.joml.Quaternionf;

import java.util.List;

/** L'equipement sur un corps souple : l'armure plie avec lui, et ce qu'il tient reste dans ses mains. Le repere est celui du corps, en pixels. */
final class SurgeGear {
    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET, EquipmentSlot.HEAD};

    /** crystal : ses avant-bras et le bas de ses jambes sont de cristal, l'armure s'arrete au-dessus. */
    static void draw(AbstractClientPlayer player, SuppleBody body, int parts, boolean crystal, PoseStack pose, MultiBufferSource buffers, int light) {
        for (EquipmentSlot slot : ARMOR) if (!crystal || slot != EquipmentSlot.FEET) armor(player, slot, body, parts, crystal ? SuppleBody.COVERED : 12, pose.last(), buffers, light);
        ItemStack head = player.getItemBySlot(EquipmentSlot.HEAD);
        boolean skull = head.getItem() instanceof BlockItem block && block.getBlock() instanceof AbstractSkullBlock;
        if (!head.isEmpty() && !skull && !(head.getItem() instanceof ArmorItem worn && worn.getEquipmentSlot() == EquipmentSlot.HEAD)) {
            pose.pushPose();
            hold(body, SuppleBody.HEAD, 0, pose);
            CustomHeadLayer.translateToHead(pose, false);
            Minecraft.getInstance().gameRenderer.itemInHandRenderer.renderItem(player, head, ItemDisplayContext.HEAD, false, pose, buffers, light);
            pose.popPose();
        }
        for (int side = 0; side < 2; side++) {
            boolean left = side == 1;
            ItemStack held = left == (player.getMainArm() == HumanoidArm.LEFT) ? player.getMainHandItem() : player.getOffhandItem();
            if (held.isEmpty() || (parts >> SuppleBody.RIGHT_ARM + side & 1) == 0) continue;
            pose.pushPose();
            hold(body, SuppleBody.RIGHT_ARM + side, 12, pose);
            // le jeu tient les objets au bout du bras, dix pixels sous l'epaule
            pose.translate(0, -10 / 16F, 0);
            pose.mulPose(Axis.XP.rotationDegrees(-90));
            pose.mulPose(Axis.YP.rotationDegrees(180));
            pose.translate((left ? -1 : 1) / 16F, 0.125F, -0.625F);
            Minecraft.getInstance().gameRenderer.itemInHandRenderer.renderItem(player, held, left ? ItemDisplayContext.THIRD_PERSON_LEFT_HAND : ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, left, pose, buffers, light);
            pose.popPose();
        }
    }

    /** Le repere de cette rangee, comme le jeu le veut pour ses modeles : en blocs, la tete en bas. */
    private static void hold(SuppleBody body, int part, int row, PoseStack pose) {
        float[] p = body.at[part][row], q = body.turned[part][row];
        pose.translate(p[0], p[1], p[2]);
        pose.mulPose(new Quaternionf(q[0], q[1], q[2], q[3]));
        pose.scale(-16, -16, 16);
    }

    private static void armor(AbstractClientPlayer player, EquipmentSlot slot, SuppleBody body, int parts, int to, PoseStack.Pose at, MultiBufferSource buffers, int light) {
        ItemStack stack = player.getItemBySlot(slot);
        // les armures du mod ont leur propre modele, rigide
        if (!(stack.getItem() instanceof ArmorItem item) || item.getEquipmentSlot() != slot || BuiltInRegistries.ITEM.getKey(item).getNamespace().equals(OnePieceMod.MODID)) return;
        boolean inner = slot == EquipmentSlot.LEGS;
        IClientItemExtensions look = IClientItemExtensions.of(stack);
        List<ArmorMaterial.Layer> layers = item.getMaterial().value().layers();
        int dye = look.getDefaultDyeColor(stack);
        for (int i = 0; i < layers.size(); i++) {
            int tint = look.getArmorLayerTintColor(stack, player, layers.get(i), i, dye);
            if (tint != 0) plates(slot, body, parts, to, at, buffers.getBuffer(RenderType.armorCutoutNoCull(ClientHooks.getArmorTexture(player, stack, layers.get(i), inner, slot))), tint, light);
        }
        ArmorTrim trim = stack.get(DataComponents.TRIM);
        if (trim != null) {
            TextureAtlasSprite sprite = Minecraft.getInstance().getModelManager().getAtlas(Sheets.ARMOR_TRIMS_SHEET).getSprite(inner ? trim.innerTexture(item.getMaterial()) : trim.outerTexture(item.getMaterial()));
            plates(slot, body, parts, to, at, sprite.wrap(buffers.getBuffer(Sheets.armorTrimsSheet(trim.pattern().value().decal()))), -1, light);
        }
        if (stack.hasFoil()) plates(slot, body, parts, to, at, buffers.getBuffer(RenderType.armorEntityGlint()), -1, light);
    }

    /** Les memes morceaux que le jeu, a la meme distance de la peau. */
    private static void plates(EquipmentSlot slot, SuppleBody body, int parts, int to, PoseStack.Pose at, VertexConsumer out, int color, int light) {
        SuppleBody.Sink sink = (p, uv, nx, ny, nz) -> {
            for (int i = 0; i < 4; i++) out.addVertex(at, p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).setColor(color).setUv(uv[i * 2], uv[i * 2 + 1]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(at, nx, ny, nz);
        };
        for (int part = 0; part < SuppleBody.PARTS; part++) {
            if ((parts >> part & 1) == 0) continue;
            boolean arm = part == SuppleBody.RIGHT_ARM || part == SuppleBody.LEFT_ARM, leg = part == SuppleBody.RIGHT_LEG || part == SuppleBody.LEFT_LEG;
            switch (slot) {
                case HEAD -> {
                    if (part != SuppleBody.HEAD) continue;
                    body.plate(part, 0, 0, 1, 0, 12, sink);
                    body.plate(part, 32, 0, 1.5F, 0, 12, sink);
                }
                case CHEST -> {
                    if (arm || part == SuppleBody.TORSO) body.plate(part, 1, 0, arm ? to : 12, sink);
                }
                case LEGS -> {
                    if (leg || part == SuppleBody.TORSO) body.plate(part, leg ? 0.4F : 0.5F, 0, leg ? to : 12, sink);
                }
                default -> {
                    if (leg) body.plate(part, 0.9F, 0, 12, sink);
                }
            }
        }
    }

    private SurgeGear() {}
}
