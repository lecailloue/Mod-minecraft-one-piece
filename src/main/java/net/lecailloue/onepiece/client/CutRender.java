package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.PartEntity;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.PlayerModelPart;

import java.util.EnumSet;

/** Le corps est tranche, les morceaux s'ecartent puis se recollent. */
public final class CutRender {
    /** Torse coupe en deux moities, avec les memes zones du skin que le torse entier. */
    private static final ModelPart TORSO = torso();

    private static ModelPart torso() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("top", CubeListBuilder.create().texOffs(16, 16).addBox(-4, 0, -2, 8, 6, 4), PartPose.ZERO);
        root.addOrReplaceChild("bottom", CubeListBuilder.create().texOffs(16, 22).addBox(-4, 6, -2, 8, 6, 4), PartPose.ZERO);
        CubeDeformation over = new CubeDeformation(0.25F);
        root.addOrReplaceChild("top_jacket", CubeListBuilder.create().texOffs(16, 32).addBox(-4, 0, -2, 8, 6, 4, over), PartPose.ZERO);
        root.addOrReplaceChild("bottom_jacket", CubeListBuilder.create().texOffs(16, 38).addBox(-4, 6, -2, 8, 6, 4, over), PartPose.ZERO);
        return LayerDefinition.create(mesh, 64, 64).bakeRoot();
    }

    /** Ecartement des morceaux : 0 = colle, 1 = ecarte au maximum. */
    private static float spread(float age) {
        float t = Mth.clamp(age / ClientState.SPLIT_TICKS, 0, 1);
        if (t < 0.2F) return 1 - (1 - t / 0.2F) * (1 - t / 0.2F);
        if (t < 0.6F) return 1;
        float back = (t - 0.6F) / 0.4F;
        return 1 - back * back;
    }

    public static void draw(AbstractClientPlayer player, int cut, float age, float partialTick, EnumSet<PartEntity.Limb> away,
                            boolean floating, PoseStack pose, MultiBufferSource buffers, int light) {
        PlayerSkin skin = Limbs.skin(player);
        PlayerModel<LivingEntity> model = Limbs.model(skin);
        if (model == null) return;
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucent(skin.texture()));
        float s = spread(age);
        // les morceaux flottent un peu tant qu'ils sont separes
        float bob = Mth.sin(age * 0.5F) * 0.04F * s;

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot)));
        pose.scale(-0.9375F, -0.9375F, 0.9375F);
        pose.translate(0, -1.501F, 0);

        boolean all = cut == ClientState.CUT_SCATTER;
        boolean waist = cut == ClientState.CUT_WAIST;
        boolean neck = cut == ClientState.CUT_NECK;
        boolean arm = cut == ClientState.CUT_ARM;

        // tout ce qui est au-dessus de la coupe a la taille part ensemble
        pose.pushPose();
        if (waist) move(pose, 0.45F * s, -0.22F * s + bob, 0, 0, 0.375F, 22 * s);
        if (all) move(pose, 0, -0.3F * s + bob, 0, 0, 0.2F, 12 * s);

        pose.pushPose();
        if (neck) {
            move(pose, 0.2F * s, -0.6F * s + bob, 0, 0, -0.25F, 35 * s);
            turn(pose, -0.25F, 360 * s);
        }
        if (all) move(pose, 0.1F * s, -0.45F * s - bob, 0, 0, -0.25F, -25 * s);
        part(pose, consumer, light, model.head);
        if (player.isModelPartShown(PlayerModelPart.HAT)) part(pose, consumer, light, model.hat);
        pose.popPose();

        if (!away.contains(PartEntity.Limb.TORSO)) {
            part(pose, consumer, light, TORSO.getChild("top"));
            if (player.isModelPartShown(PlayerModelPart.JACKET)) part(pose, consumer, light, TORSO.getChild("top_jacket"));
        }

        if (!away.contains(PartEntity.Limb.RIGHT_ARM)) {
            pose.pushPose();
            if (arm) move(pose, -0.6F * s, 0.15F * s + bob, 0, -0.31F, 0.25F, 75 * s);
            if (all) move(pose, -0.55F * s, bob, 0, -0.31F, 0.25F, 55 * s);
            part(pose, consumer, light, model.rightArm);
            if (player.isModelPartShown(PlayerModelPart.RIGHT_SLEEVE)) part(pose, consumer, light, model.rightSleeve);
            pose.popPose();
        }
        if (!away.contains(PartEntity.Limb.LEFT_ARM)) {
            pose.pushPose();
            if (all) move(pose, 0.55F * s, -bob, 0, 0.31F, 0.25F, -55 * s);
            part(pose, consumer, light, model.leftArm);
            if (player.isModelPartShown(PlayerModelPart.LEFT_SLEEVE)) part(pose, consumer, light, model.leftSleeve);
            pose.popPose();
        }
        pose.popPose();

        // le bas du corps reste debout
        if (!away.contains(PartEntity.Limb.TORSO)) {
            pose.pushPose();
            if (all) move(pose, 0, -0.08F * s, 0, 0, 0.56F, -8 * s);
            part(pose, consumer, light, TORSO.getChild("bottom"));
            if (player.isModelPartShown(PlayerModelPart.JACKET)) part(pose, consumer, light, TORSO.getChild("bottom_jacket"));
            pose.popPose();
        }
        if (!floating && !away.contains(PartEntity.Limb.RIGHT_LEG)) {
            pose.pushPose();
            if (all) move(pose, -0.3F * s, 0, 0, -0.12F, 0.75F, 14 * s);
            part(pose, consumer, light, model.rightLeg);
            if (player.isModelPartShown(PlayerModelPart.RIGHT_PANTS_LEG)) part(pose, consumer, light, model.rightPants);
            pose.popPose();
        }
        if (!floating && !away.contains(PartEntity.Limb.LEFT_LEG)) {
            pose.pushPose();
            if (all) move(pose, 0.3F * s, 0, 0, 0.12F, 0.75F, -14 * s);
            part(pose, consumer, light, model.leftLeg);
            if (player.isModelPartShown(PlayerModelPart.LEFT_PANTS_LEG)) part(pose, consumer, light, model.leftPants);
            pose.popPose();
        }
        pose.popPose();
    }

    /** Decale un morceau et le fait pivoter autour du point (pivotX, pivotY). En espace modele, y va vers le bas. */
    private static void move(PoseStack pose, float x, float y, float z, float pivotX, float pivotY, float degrees) {
        pose.translate(x + pivotX, y + pivotY, z);
        pose.mulPose(Axis.ZP.rotationDegrees(degrees));
        pose.translate(-pivotX, -pivotY, 0);
    }

    private static void turn(PoseStack pose, float pivotY, float degrees) {
        pose.translate(0, pivotY, 0);
        pose.mulPose(Axis.YP.rotationDegrees(degrees));
        pose.translate(0, -pivotY, 0);
    }

    private static void part(PoseStack pose, VertexConsumer consumer, int light, ModelPart part) {
        PartPose before = part.storePose();
        part.resetPose();
        part.visible = true;
        part.render(pose, consumer, light, OverlayTexture.NO_OVERLAY);
        part.loadPose(before);
    }

    private CutRender() {}
}
