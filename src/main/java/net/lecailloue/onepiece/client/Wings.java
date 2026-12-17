package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.PartEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Cien Fleur Wing : deux ailes faites de bras. On vole comme avec des elytres ; les ailes battent lentement en
 * planant, et fort quand on grimpe. La touche de saut donne un coup d'aile.
 */
public final class Wings {
    /** Par joueur : {position du battement, position au tick d'avant}. */
    private static final Map<AbstractClientPlayer, float[]> BEATS = new WeakHashMap<>();
    private static final float SLOW = 0.22F, FAST = 0.75F;
    public static final double TOP_SPEED = 1.5;

    static void tick(PlayerTickEvent.Pre event) {
        if (!(event.getEntity() instanceof AbstractClientPlayer player) || !ClientState.has(player.getId(), ClientState.WING)) return;
        Minecraft mc = Minecraft.getInstance();
        boolean push = false;
        if (player == mc.player) {
            LocalPlayer local = mc.player;
            push = mc.screen == null && mc.options.keyJump.isDown() && !local.isInWater();
            if (push && local.onGround()) {
                // un grand battement pour decoller
                Vec3 v = local.getDeltaMovement();
                local.setDeltaMovement(v.x, 1.0, v.z);
                local.hasImpulse = true;
            } else if (push && local.isFallFlying()) {
                // chaque battement pousse dans la direction du regard et fait monter
                Vec3 v = local.getDeltaMovement().add(local.getLookAngle().scale(0.06)).add(0, 0.045, 0);
                if (v.length() > TOP_SPEED) v = v.scale(TOP_SPEED / v.length());
                local.setDeltaMovement(v);
            }
        }
        float[] beat = BEATS.computeIfAbsent(player, p -> new float[2]);
        boolean strong = push || player.getY() - player.yo > 0.08 || !player.isFallFlying() && !player.onGround();
        float before = beat[0];
        beat[1] = before;
        beat[0] = before + (strong ? FAST : SLOW);
        // le bruit de l'aile qui descend
        if (!player.onGround() && Mth.floor(beat[0] / Mth.TWO_PI) != Mth.floor(before / Mth.TWO_PI)) {
            player.level().playLocalSound(player.getX(), player.getY(), player.getZ(), SoundEvents.ENDER_DRAGON_FLAP,
                    player.getSoundSource(), strong ? 0.35F : 0.15F, 1.6F, false);
        }
    }

    /** Un bras tendu d'un point a un autre, dans le repere du dos (x : envergure, y : vers les pieds, z : vers l'arriere). */
    private static void arm(PlayerSkin skin, PoseStack pose, MultiBufferSource buffers, int light, Vector3f from, Vector3f to) {
        Vector3f along = new Vector3f(to).sub(from);
        float length = along.length();
        pose.pushPose();
        pose.translate((from.x + to.x) / 2, (from.y + to.y) / 2, (from.z + to.z) / 2);
        pose.mulPose(new Quaternionf().rotationTo(new Vector3f(0, -1, 0), along.normalize()));
        pose.scale(1, length / 0.75F, 1);
        Limbs.draw(PartEntity.Limb.RIGHT_ARM, skin, pose, buffers, light);
        pose.popPose();
    }

    private static void wing(PlayerSkin skin, PoseStack pose, MultiBufferSource buffers, int light, int side, float beat, float spread) {
        pose.pushPose();
        pose.translate(side * 0.14F, 0.18F, 0.2F);
        // le battement : l'aile monte et descend hors du plan du dos, la pointe avec un temps de retard
        pose.mulPose(Axis.YP.rotation(-side * (0.15F + spread * Mth.sin(beat))));
        Vector3f elbow = new Vector3f(side * 0.85F, -0.3F, 0);
        arm(skin, pose, buffers, light, new Vector3f(), elbow);
        for (int i = 0; i < 4; i++) {
            float t = (i + 0.5F) / 4;
            Vector3f root = new Vector3f(elbow).mul(t).add(0, 0, 0.02F * (i % 2));
            arm(skin, pose, buffers, light, root, new Vector3f(root).add(side * (0.08F + 0.3F * t), 0.62F + 0.22F * t, 0.03F));
        }
        pose.translate(elbow.x, elbow.y, elbow.z);
        pose.mulPose(Axis.YP.rotation(-side * spread * 0.8F * Mth.sin(beat - 1.1F)));
        Vector3f tip = new Vector3f(side * 0.95F, 0.12F, 0);
        arm(skin, pose, buffers, light, new Vector3f(), tip);
        for (int i = 0; i < 5; i++) {
            float t = i / 4F;
            Vector3f root = new Vector3f(tip).mul(t).add(0, 0, 0.02F * (i % 2));
            // les grandes plumes du bout s'ecartent en eventail
            arm(skin, pose, buffers, light, root,
                    new Vector3f(root).add(side * (0.3F + 0.45F * t * t), 0.95F - 0.6F * t * t, 0.03F));
        }
        pose.popPose();
    }

    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (player.isInvisible() || !ClientState.has(player.getId(), ClientState.WING)) return;
            float[] beat = BEATS.get(player);
            float phase = beat == null ? 0 : Mth.lerp(partialTick, beat[1], beat[0]);
            // posees, les ailes remuent a peine
            float spread = player.onGround() ? 0.18F : 0.65F;
            PlayerSkin skin = Limbs.skin(player);
            pose.pushPose();
            getParentModel().body.translateAndRotate(pose);
            for (int side = -1; side <= 1; side += 2) wing(skin, pose, buffers, light, side, phase, spread);
            pose.popPose();
        }
    }

    private Wings() {}
}
