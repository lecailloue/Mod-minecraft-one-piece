package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.SnowSoldier;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/** Monet : le soldat de neige, et l'arme, le bouclier et l'armure de neige. Tout est fait de blocs de neige et de glace. */
final class SnowModels {
    private static final BlockState SNOW = Blocks.SNOW_BLOCK.defaultBlockState();
    private static final BlockState ICE = Blocks.BLUE_ICE.defaultBlockState();
    private static final BlockState PACKED = Blocks.PACKED_ICE.defaultBlockState();
    private static final BlockState COAL = Blocks.COAL_BLOCK.defaultBlockState();
    private static final BlockState SCARF = Blocks.LIGHT_BLUE_WOOL.defaultBlockState();
    private static final BlockState NOSE = Blocks.ORANGE_CONCRETE.defaultBlockState();

    private static void box(PoseStack pose, MultiBufferSource buffers, int light, BlockState state, float x, float y, float z, float w, float h, float d) {
        Boxes.draw(pose, buffers, light, state, x, y, z, w, h, d);
    }

    /** L'epee de glace, dans le repere d'un bras en bout de main : la lame va le long de +y. */
    private static void blade(PoseStack pose, MultiBufferSource buffers, int light) {
        box(pose, buffers, light, ICE, 0, 0.95F, 0, 0.07F, 1.5F, 0.2F);
        box(pose, buffers, light, PACKED, 0, 1.78F, 0, 0.05F, 0.2F, 0.12F);
        box(pose, buffers, light, SNOW, 0, 0.14F, 0, 0.1F, 0.08F, 0.46F);
        box(pose, buffers, light, PACKED, 0, -0.06F, 0, 0.09F, 0.28F, 0.09F);
    }

    /** L'epee de neige tenue a la main (meme repere que l'epee de lumiere). */
    static void sword(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean firstPerson) {
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.56F, 0);
        if (firstPerson) {
            pose.mulPose(Axis.XP.rotationDegrees(-60));
            pose.mulPose(Axis.ZP.rotationDegrees(right ? 12 : -12));
            pose.scale(0.55F, 0.55F, 0.55F);
        } else {
            pose.mulPose(Axis.XP.rotationDegrees(-112));
        }
        blade(pose, buffers, light);
        pose.popPose();
    }

    // ---------------------------------------------------------------- le soldat

    static void soldier(PoseStack pose, MultiBufferSource buffers, int light, float walk, float speed, float attack, float age, int gear) {
        float swing = Mth.cos(walk * 0.6662F) * 1.1F * Math.min(1, speed * 1.5F);
        // les jambes
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.2F, 0.72F, 0);
            pose.mulPose(Axis.XP.rotation(side * swing));
            box(pose, buffers, light, SNOW, 0, -0.36F, 0, 0.34F, 0.72F, 0.36F);
            if ((gear & SnowSoldier.ARMOR) != 0) box(pose, buffers, light, ICE, 0, -0.62F, 0, 0.4F, 0.2F, 0.42F);
            pose.popPose();
        }
        // le corps et la tete
        box(pose, buffers, light, SNOW, 0, 1.13F, 0, 0.8F, 0.82F, 0.46F);
        box(pose, buffers, light, SNOW, 0, 1.83F, 0, 0.6F, 0.58F, 0.58F);
        box(pose, buffers, light, COAL, -0.15F, 1.9F, 0.295F, 0.1F, 0.1F, 0.04F);
        box(pose, buffers, light, COAL, 0.15F, 1.9F, 0.295F, 0.1F, 0.1F, 0.04F);
        for (int i = -1; i <= 1; i++) box(pose, buffers, light, COAL, i * 0.12F, 1.7F + (i == 0 ? -0.03F : 0), 0.295F, 0.06F, 0.06F, 0.04F);
        box(pose, buffers, light, NOSE, 0, 1.82F, 0.4F, 0.07F, 0.07F, 0.22F);
        // l'echarpe flotte
        box(pose, buffers, light, SCARF, 0, 1.55F, 0, 0.7F, 0.12F, 0.52F);
        pose.pushPose();
        pose.translate(0.22F, 1.5F, 0.27F);
        pose.mulPose(Axis.XP.rotation(0.25F + 0.2F * Mth.sin(age * 0.15F + walk)));
        box(pose, buffers, light, SCARF, 0, -0.22F, 0, 0.14F, 0.44F, 0.05F);
        pose.popPose();
        // les bras : celui de droite frappe
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.56F, 1.46F, 0);
            float rot = -side * swing * 0.8F;
            if (side < 0) rot -= Mth.sin(attack * Mth.PI) * 1.9F + ((gear & SnowSoldier.SWORD) != 0 ? 0.6F : 0);
            pose.mulPose(Axis.XP.rotation(rot));
            box(pose, buffers, light, SNOW, 0, -0.36F, 0, 0.26F, 0.74F, 0.28F);
            if ((gear & SnowSoldier.ARMOR) != 0) box(pose, buffers, light, ICE, side * 0.03F, 0.02F, 0, 0.38F, 0.16F, 0.4F);
            if (side < 0 && (gear & SnowSoldier.SWORD) != 0) {
                pose.pushPose();
                pose.translate(0, -0.72F, 0);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                pose.scale(0.9F, 0.9F, 0.9F);
                blade(pose, buffers, light);
                pose.popPose();
            }
            if (side > 0 && (gear & SnowSoldier.SHIELD) != 0) shield(pose, buffers, light, 0.1F, -0.4F, 0.24F);
            pose.popPose();
        }
        if ((gear & SnowSoldier.ARMOR) != 0) {
            box(pose, buffers, light, ICE, 0, 1.17F, 0.25F, 0.86F, 0.62F, 0.07F);
            box(pose, buffers, light, ICE, 0, 1.17F, -0.25F, 0.86F, 0.62F, 0.07F);
            box(pose, buffers, light, PACKED, 0, 0.78F, 0, 0.84F, 0.08F, 0.5F);
            box(pose, buffers, light, ICE, 0, 2.15F, 0, 0.68F, 0.12F, 0.66F);
            box(pose, buffers, light, ICE, -0.33F, 1.95F, 0, 0.06F, 0.32F, 0.46F);
            box(pose, buffers, light, ICE, 0.33F, 1.95F, 0, 0.06F, 0.32F, 0.46F);
            box(pose, buffers, light, PACKED, 0, 2.27F, 0, 0.08F, 0.16F, 0.36F);
        }
    }

    /** Un bouclier plat : bord de glace, face de neige tassee, bosse au milieu. Il fait face a +z. */
    private static void shield(PoseStack pose, MultiBufferSource buffers, int light, float x, float y, float z) {
        box(pose, buffers, light, ICE, x, y, z, 0.66F, 0.86F, 0.06F);
        box(pose, buffers, light, SNOW, x, y, z + 0.04F, 0.54F, 0.74F, 0.05F);
        box(pose, buffers, light, PACKED, x, y, z + 0.09F, 0.2F, 0.2F, 0.07F);
    }

    // ---------------------------------------------------------------- sur le joueur

    private static void onto(PoseStack pose, ModelPart part) {
        pose.pushPose();
        part.translateAndRotate(pose);
        pose.mulPose(Axis.XP.rotationDegrees(180));
    }

    /** L'arme, le bouclier et l'armure de neige portes par le joueur. */
    static final class GearLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        GearLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            int id = player.getId();
            if (player.isInvisible() || ClientState.has(id, ClientState.SNOW_MELD)) return;
            PlayerModel<AbstractClientPlayer> model = getParentModel();
            boolean right = player.getMainArm() == HumanoidArm.RIGHT;
            if (ClientState.has(id, ClientState.SNOW_SWORD)) {
                pose.pushPose();
                (right ? model.rightArm : model.leftArm).translateAndRotate(pose);
                sword(pose, buffers, light, right, false);
                pose.popPose();
            }
            if (ClientState.has(id, ClientState.SNOW_SHIELD)) {
                onto(pose, right ? model.leftArm : model.rightArm);
                shield(pose, buffers, light, right ? 0.1F : -0.1F, -0.4F, 0.2F);
                pose.popPose();
            }
            if (!ClientState.has(id, ClientState.SNOW_ARMOR)) return;
            onto(pose, model.body);
            box(pose, buffers, light, ICE, 0, -0.36F, 0.15F, 0.58F, 0.6F, 0.06F);
            box(pose, buffers, light, ICE, 0, -0.36F, -0.15F, 0.58F, 0.6F, 0.06F);
            box(pose, buffers, light, PACKED, 0, -0.7F, 0, 0.56F, 0.08F, 0.32F);
            pose.popPose();
            onto(pose, model.head);
            box(pose, buffers, light, ICE, 0, 0.5F, 0, 0.58F, 0.12F, 0.58F);
            box(pose, buffers, light, ICE, -0.28F, 0.28F, 0, 0.06F, 0.36F, 0.44F);
            box(pose, buffers, light, ICE, 0.28F, 0.28F, 0, 0.06F, 0.36F, 0.44F);
            box(pose, buffers, light, PACKED, 0, 0.6F, 0, 0.08F, 0.14F, 0.34F);
            pose.popPose();
            for (ModelPart arm : new ModelPart[]{model.rightArm, model.leftArm}) {
                onto(pose, arm);
                box(pose, buffers, light, ICE, 0, 0.02F, 0, 0.36F, 0.14F, 0.36F);
                box(pose, buffers, light, PACKED, 0, -0.6F, 0, 0.3F, 0.2F, 0.3F);
                pose.popPose();
            }
            for (ModelPart leg : new ModelPart[]{model.rightLeg, model.leftLeg}) {
                onto(pose, leg);
                box(pose, buffers, light, ICE, 0, -0.66F, 0, 0.3F, 0.18F, 0.3F);
                pose.popPose();
            }
        }
    }

    private SnowModels() {}
}
