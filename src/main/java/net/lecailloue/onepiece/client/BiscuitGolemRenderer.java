package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.BiscuitGolem;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;

/** Le golem croustillant : ses cinq animations de Blockbench, fondues l'une dans l'autre ; ses pas suivent le chemin parcouru. */
public class BiscuitGolemRenderer extends EntityRenderer<BiscuitGolem> {
    /** Les vitesses (blocs par seconde) pour lesquelles les pieds ne glissent pas. */
    private static final float WALK = 1.24F, RUN = 4.85F;

    public BiscuitGolemRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 1.6F;
    }

    private static ZoanModel model() { return ZoanModel.of("biscuit_golem"); }

    @Override public ResourceLocation getTextureLocation(BiscuitGolem golem) { return model().texture; }

    @Override
    public void render(BiscuitGolem golem, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanModel m = model();
        int n = m.name.length;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        float t = golem.tickCount + partialTick, since = t - golem.actionStart;
        boolean strike = golem.action == BiscuitGolem.STRIKE, act = strike || golem.action == BiscuitGolem.PARRY;
        float w = act ? VenomBits.smooth(since / 3) * VenomBits.smooth(((strike ? BiscuitGolem.STRIKE_TIME : BiscuitGolem.PARRY_TIME) - since) / 5) : 0;
        float dash = Mth.lerp(partialTick, golem.dashO, golem.dash) * (1 - w), go = Mth.lerp(partialTick, golem.paceO, golem.pace), left = (1 - w) * (1 - dash);
        float tall = golem.getScale(), way = Mth.lerp(partialTick, golem.walkedO, golem.walked) / tall;
        m.anims.get("idle").apply(t / 20F, left * (1 - go), r, move, size);
        m.anims.get("walk").apply(way / WALK, left * go, r, move, size);
        m.anims.get("charge").apply(way / RUN, dash, r, move, size);
        if (w > 0) m.anims.get(strike ? "multi_strike" : "parry").apply(since / 20F, w, r, move, size);

        float yaw = Mth.rotLerp(partialTick, golem.yBodyRotO, golem.yBodyRot);
        int head = m.bone("head");
        r[head][0] -= Mth.clamp(Mth.lerp(partialTick, golem.xRotO, golem.getXRot()), -35, 35) * left;
        r[head][1] -= Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, golem.yHeadRotO, golem.yHeadRot) - yaw), -50, 50) * left;
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        // vaincu, il s'effondre et s'enfonce
        if (golem.deathTime > 0) {
            float down = VenomBits.smooth((golem.deathTime + partialTick) / 20F);
            pose.translate(0, -2.6 * down, 0);
            pose.mulPose(Axis.XP.rotationDegrees(-38 * down));
        }
        pose.scale(tall / 16F, tall / 16F, tall / 16F);
        // une armee, ca pese : de loin, le modele est allege
        float[][] plain = entityRenderDispatcher.distanceToSqr(golem) > (tall < 1 ? 100 : 600) ? m.coarse : m.solid;
        var consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture));
        for (int i = 0; i < n; i++) if (m.parent[i] < 0) ZoanRender.bone(m, plain, i, turn, move, size, pose, consumer, LivingEntityRenderer.getOverlayCoords(golem, 0), light);
        pose.popPose();
        super.render(golem, entityYaw, partialTick, pose, buffers, light);
    }
}
