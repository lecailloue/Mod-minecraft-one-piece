package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;

/**
 * Le voilier du createur du mod, avec ses propres animations : au mouillage et en route, melangees selon la vitesse, et par-dessus les voiles qu'on
 * hisse, la porte, la trappe, les coffres et la roue. Chaque coin de face a sa part de ciel et la lumiere des lanternes (tools/voilier.py).
 */
final class ShipRenderer extends EntityRenderer<ShipEntity> {
    private static final String[] LIDS = {"door", "hatch", "chest_1", "chest_2", "chest_3", "chest_4", "chest_5"};
    private static final String[] SAILS = {"grande_voile", "voile_artimon"};

    ShipRenderer(EntityRendererProvider.Context context) { super(context); }

    static ZoanModel model() { return ZoanModel.of("voilier"); }

    @Override
    public ResourceLocation getTextureLocation(ShipEntity ship) { return model().texture; }

    @Override
    public void render(ShipEntity ship, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanModel m = model();
        ShipShow show = ShipClient.show(ship);
        if (!Glow.shadow()) show.drawn = ShipClient.image;
        int n = m.name.length;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3], furl = new float[n][3];
        for (int i = 0; i < n; i++) for (int a = 0; a < 3; a++) size[i][a] = furl[i][a] = 1;
        float time = (show.clock + partial) / 20F, way = Mth.lerp(partial, show.wayO, show.way);
        m.anims.get("float").apply(time, 1 - way, r, move, size);
        m.anims.get("sail").apply(time, way, r, move, size);
        for (int i = 0; i < LIDS.length; i++) {
            float at = Mth.lerp(partial, show.lidO[i], show.lid[i]);
            if (at <= 0) continue;
            ZoanModel.Anim anim = m.anims.get(LIDS[i] + (show.opening[i] ? "_open" : "_close"));
            anim.apply((show.opening[i] ? at : 1 - at) * anim.length, 1, r, move, size);
        }
        // les voiles se replient ou se gonflent par-dessus leur propre mouvement
        float cloth = Mth.lerp(partial, show.clothO, show.cloth);
        if (cloth < 1) {
            ZoanModel.Anim anim = m.anims.get(show.hoisting ? "sails_unfurl" : "sails_furl");
            anim.apply((show.hoisting ? cloth : 1 - cloth) * anim.length, 1, new float[n][3], new float[n][3], furl);
            for (String sail : SAILS) {
                int i = m.bone(sail);
                for (int a = 0; a < 3; a++) size[i][a] *= furl[i][a];
            }
        }
        r[m.bone("barre")][2] -= 135 * Mth.lerp(partial, show.wheelO, show.wheel);
        r[m.bone("coque")][2] += Mth.lerp(partial, show.heelO, show.heel);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);

        int sky = LightTexture.sky(light), torch = LightTexture.block(light);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(partial, ship.yRotO, ship.getYRot())));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture));
        for (int i = 0; i < n; i++) if (m.parent[i] < 0) bone(m, i, turn, move, size, pose, out, sky, torch);
        pose.popPose();
        super.render(ship, yaw, partial, pose, buffers, light);
    }

    private static void bone(ZoanModel m, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, VertexConsumer out, int sky, int torch) {
        float[] o = m.pivot[i], d = move[i], k = size[i];
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        PoseStack.Pose at = pose.last();
        float[] v = m.solid[i];
        byte[] shade = m.shade[i];
        for (int p = 0, c = 0; p < v.length; p += ZoanModel.STRIDE, c++) {
            int s = shade[c] & 255, lamp = Math.max(torch, Math.min(14, s >> 4)), day = (sky * (s & 15) + 7) / 15;
            out.addVertex(at, v[p], v[p + 1], v[p + 2]).setColor(255, 255, 255, 255).setUv(v[p + 3], v[p + 4]).setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(LightTexture.pack(lamp, day)).setNormal(at, v[p + 5], v[p + 6], v[p + 7]);
        }
        // le verre des lanternes
        ZoanRender.shine(m.glow[i], at, out, OverlayTexture.NO_OVERLAY);
        for (int child : m.children[i]) bone(m, child, turn, move, size, pose, out, sky, torch);
        pose.popPose();
    }
}
