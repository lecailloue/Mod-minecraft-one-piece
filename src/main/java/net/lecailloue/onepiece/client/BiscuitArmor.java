package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Quaternionf;

/**
 * L'armure croustillante portee (modele biscuit_armor) : chaque piece suit le membre du porteur, joueur, support ou monstre.
 * La cape et le tabard ont leurs animations de Blockbench : au repos, en marche, en course.
 */
final class BiscuitArmor extends Model {
    private HumanoidModel<?> worn;
    private EquipmentSlot slot;
    private float[][] turn, move, size;

    BiscuitArmor() { super(RenderType::armorCutoutNoCull); }

    private static ZoanModel model() { return ZoanModel.of("biscuit_armor"); }

    /** Prepare la piece de cette partie du corps, juste avant qu'elle soit dessinee. */
    BiscuitArmor on(LivingEntity wearer, EquipmentSlot slot, HumanoidModel<?> worn) {
        this.worn = worn;
        this.slot = slot;
        ZoanModel m = model();
        int n = m.name.length;
        turn = new float[n][3];
        move = new float[n][3];
        size = new float[n][3];
        if (slot != EquipmentSlot.CHEST) return this;
        float partial = Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true), time = (wearer.tickCount + partial) / 20F;
        float speed = wearer.walkAnimation.speed(partial), go = Mth.clamp(speed * 2.2F, 0, 1), run = Mth.clamp((speed - 0.75F) * 4, 0, 1);
        m.anims.get("idle").apply(time, 1 - go, turn, move, size);
        m.anims.get("walk").apply(time, go * (1 - run), turn, move, size);
        m.anims.get("run").apply(time, go * run, turn, move, size);
        return this;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer consumer, int light, int overlay, int color) {
        switch (slot) {
            case HEAD -> part(worn.head, "armorHead", pose, consumer, light, overlay, color);
            case CHEST -> {
                part(worn.body, "armorBody", pose, consumer, light, overlay, color);
                part(worn.rightArm, "armorRightArm", pose, consumer, light, overlay, color);
                part(worn.leftArm, "armorLeftArm", pose, consumer, light, overlay, color);
            }
            case LEGS -> {
                part(worn.rightLeg, "armorRightLeg", pose, consumer, light, overlay, color);
                part(worn.leftLeg, "armorLeftLeg", pose, consumer, light, overlay, color);
            }
            case FEET -> {
                part(worn.rightLeg, "armorRightBoot", pose, consumer, light, overlay, color);
                part(worn.leftLeg, "armorLeftBoot", pose, consumer, light, overlay, color);
            }
            default -> { }
        }
    }

    /** Du membre du jeu (y vers le bas, droite en -x) au repere de Blockbench (y vers le haut, droite en +x) : un demi-tour. */
    private void part(ModelPart limb, String name, PoseStack pose, VertexConsumer consumer, int light, int overlay, int color) {
        ZoanModel m = model();
        int i = m.bone(name);
        pose.pushPose();
        limb.translateAndRotate(pose);
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        pose.translate(-m.pivot[i][0], -m.pivot[i][1], -m.pivot[i][2]);
        bone(m, i, pose, consumer, light, overlay, color);
        pose.popPose();
    }

    private void bone(ZoanModel m, int i, PoseStack pose, VertexConsumer consumer, int light, int overlay, int color) {
        float[] o = m.pivot[i], r = m.rest[i];
        pose.pushPose();
        pose.translate(o[0] + move[i][0], o[1] + move[i][1], o[2] + move[i][2]);
        Quaternionf q = ZoanModel.euler(r[0] + turn[i][0], r[1] + turn[i][1], r[2] + turn[i][2]);
        pose.mulPose(q);
        pose.translate(-o[0], -o[1], -o[2]);
        emit(m.solid[i], pose.last(), consumer, light, overlay, color);
        emit(m.glow[i], pose.last(), consumer, LightTexture.FULL_BRIGHT, overlay, color);
        for (int child : m.children[i]) bone(m, child, pose, consumer, light, overlay, color);
        pose.popPose();
    }

    private static void emit(float[] v, PoseStack.Pose at, VertexConsumer consumer, int light, int overlay, int color) {
        for (int i = 0; i < v.length; i += ZoanModel.STRIDE) {
            consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(color).setUv(v[i + 3], v[i + 4]).setOverlay(overlay).setLight(light).setNormal(at, v[i + 5], v[i + 6], v[i + 7]);
        }
    }
}
