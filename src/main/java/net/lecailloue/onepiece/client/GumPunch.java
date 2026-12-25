package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.PartEntity;
import net.lecailloue.onepiece.Powers;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/**
 * Les simples coups de poing de la premiere forme du caoutchouc, a mains nues : le bras du joueur devient un bras souple en 3D, avec des doigts,
 * qui s'etire jusqu'a ce qu'il vise puis revient. Dans les autres formes, c'est SurgeBody, ColosseBody ou BastionShow. L'impact : GearShow.
 */
final class GumPunch {
    private static final int TIME = 7;
    private static final float NEAR = 0.05F;
    private static final Map<Integer, GumPunch> ALL = new HashMap<>();
    private int clock, struck;
    /** Jusqu'ou il part, en blocs depuis ses yeux ; et ou en etait le coup d'avant quand celui-ci est parti. */
    private float far, from;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ALL.clear();
            return;
        }
        if (mc.isPaused()) return;
        ALL.values().forEach(p -> p.clock++);
        ALL.values().removeIf(p -> p.clock - p.struck > TIME + 1);
        for (AbstractClientPlayer player : mc.level.players()) {
            int id = player.getId();
            if (ClientState.fruit(id) != Fruit.GOMU) continue;
            if (ClientState.gum(id) != 0 || ClientState.gear(id) != 0 || SurgeBody.shown(player) || !player.getMainHandItem().isEmpty() || Powers.disabled(player)) {
                ALL.remove(id);
                continue;
            }
            GumPunch p = ALL.get(id);
            if (!player.swinging || player.swingTime > 0 || player.swingingArm != InteractionHand.MAIN_HAND || p != null && p.clock - p.struck < 2) continue;
            if (p == null) ALL.put(id, p = new GumPunch());
            else p.from = p.go(0);
            p.struck = p.clock;
            p.far = SurgeBody.aimed(player, 4.5F, 2.4F);
        }
    }

    /** Ou en est le poing : 0, contre lui ; 1, au bout. Un nouveau coup repart de la ou etait le precedent. */
    private float go(float partialTick) {
        float t = clock - struck + partialTick;
        return t >= TIME ? 0 : Math.max(SuppleBody.smooth(t / 1.8F) * SuppleBody.smooth((TIME - t) / 4), from * (1 - t / 1.4F));
    }

    private static int side(AbstractClientPlayer player) { return player.getMainArm() == HumanoidArm.RIGHT ? 0 : 1; }

    /** Le bras du modele ordinaire a cacher, ou null. */
    static PartEntity.Limb arm(AbstractClientPlayer player) {
        GumPunch p = ALL.get(player.getId());
        return p == null || p.go(0) <= NEAR && p.go(1) <= NEAR ? null : side(player) == 0 ? PartEntity.Limb.RIGHT_ARM : PartEntity.Limb.LEFT_ARM;
    }

    /** Le repere est a ses pieds, sans rotation. */
    static void draw(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        GumPunch p = ALL.get(player.getId());
        if (p == null || arm(player) == null) return;
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), go = p.go(partialTick), k = SurgeBody.PIXEL * player.getScale(), x = side(player) == 0 ? 1 : -1;
        Vec3 look = player.getViewVector(partialTick);
        Vector3f root = new Vector3f(5.4F * x, player.isCrouching() ? 18.6F : 21.8F, 0).mul(k).rotateY((180 - yaw) * Mth.DEG_TO_RAD), tip = player.getEyePosition(partialTick).subtract(player.getPosition(partialTick)).add(look.scale(p.far)).toVector3f();
        // au depart et au retour, il pend le long du corps
        Vector3f near = look.scale(0.62 * player.getScale()).toVector3f().lerp(new Vector3f(0, -0.62F * player.getScale(), 0), 1 - SuppleBody.smooth(go * 4)).add(root);
        SurgeBody.rubber(player, side(player), root, near.lerp(tip, go), Mth.lerp(go, 1, 1.7F), null, pose, buffers, light);
    }

    /** Par ses propres yeux : dessine dans le monde, il entre par le bas de l'image. */
    static void eyes(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.player == null || mc.level == null || mc.getCameraEntity() != mc.player || !mc.options.getCameraType().isFirstPerson()
                || mc.options.hideGui || mc.player.isInvisible() || arm(mc.player) == null) return;
        GumPunch p = ALL.get(mc.player.getId());
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true), go = p.go(partial);
        Vec3 camera = event.getCamera().getPosition(), look = mc.player.getViewVector(partial);
        Vector3f root = SnakeArm.corner(mc.player, side(mc.player), partial).subtract(camera).toVector3f(), tip = mc.player.getEyePosition(partial).subtract(camera).add(look.scale(p.far)).toVector3f();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        SurgeBody.rubber(mc.player, side(mc.player), root, look.scale(0.7).toVector3f().add(root).lerp(tip, go), Mth.lerp(go, 1, 1.7F), null, event.getPoseStack(), buffers, LevelRenderer.getLightColor(mc.level, BlockPos.containing(mc.player.getEyePosition())));
        buffers.endLastBatch();
    }
}
