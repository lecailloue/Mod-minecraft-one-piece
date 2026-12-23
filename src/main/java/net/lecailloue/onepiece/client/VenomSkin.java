package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.PoisonForm;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.util.Mth;

/**
 * Le corps venimeux : la matiere du geant coule sur le joueur et suit tous ses gestes, avec des cornes, de petites ailes,
 * des griffes et la meme pellicule transparente (modele venom_skin, voir tools/venomskin.py).
 */
final class VenomSkin {
    private static final String[] LIMBS = {"corps", "tete", "bras_d", "bras_g", "jambe_d", "jambe_g"};

    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (player.isInvisible() || !ClientState.venom(player.getId())) return;
            PlayerModel<AbstractClientPlayer> body = getParentModel();
            ModelPart[] parts = {body.body, body.head, body.rightArm, body.leftArm, body.rightLeg, body.leftLeg};
            float t = player.tickCount + partialTick, flow = flow(player.getId(), partialTick);
            light = LightTexture.pack(Math.max(LightTexture.block(light), 9), LightTexture.sky(light));
            VenomRenderer.Frame f = new VenomRenderer.Frame(ZoanModel.of("venom_skin"));
            // les ailes battent, plus vite et plus grand quand on tombe
            float fall = Mth.clamp((float) -player.getDeltaMovement().y * 1.6F, 0, 1), flap = (9 + 16 * fall) * Mth.sin(t * (0.16F + 0.5F * fall)) + 14 * fall;
            f.spin("aile_d", 0, -0.4F * flap, flap);
            f.spin("aile_g", 0, 0.4F * flap, -flap);
            for (int pass = 0; pass < 2; pass++) {
                var consumer = buffers.getBuffer(pass == 0 ? RenderType.entityCutoutNoCull(f.m.texture) : RenderType.entityTranslucent(f.m.texture));
                for (int i = 0; i < LIMBS.length; i++) {
                    if (!parts[i].visible) continue;
                    pose.pushPose();
                    onto(f, LIMBS[i], parts[i], pose, flow);
                    f.draw(f.m.bone(LIMBS[i]), pose, consumer, pass == 1, light);
                    pose.popPose();
                }
            }
            // des bouffees montent du corps, une flaque suit les pieds
            VenomBits.Swarm s = VenomBits.bits();
            for (int i = 0; i < 9; i++) {
                float u = (i * 0.618F + t * 0.017F) % 1, a = i * 2.399F + t * 0.03F, r = 6.5F + 2 * u;
                VenomBits.puff(s, i, Mth.cos(a) * r, 3 + 32 * u, Mth.sin(a) * r, i * 40 + t * 2, 0.27F * flow * Mth.sin(Mth.PI * u) * (0.7F + 0.6F * VenomBits.random(i, 1)));
            }
            if (player.onGround()) VenomBits.puddle(s, t, flow);
            pose.pushPose();
            pose.translate(0, 1.501F, 0);
            pose.mulPose(Axis.ZP.rotationDegrees(180));
            pose.scale(VenomBits.UNIT, VenomBits.UNIT, VenomBits.UNIT);
            s.draw(pose, buffers, light);
            pose.popPose();
        }
    }

    /** Le poison coule le long des membres au debut, et remonte a la fin. */
    private static float flow(int playerId, float partialTick) {
        float age = ClientState.venomAge(playerId) + partialTick;
        int leaving = ClientState.venomLeaving(playerId);
        return Math.max(0.06F, VenomBits.smooth((age + 1) / 11) * (leaving > 0 ? VenomBits.smooth((10 - leaving - partialTick) / 10) : 1));
    }

    /** Du membre du joueur (y vers le bas, en blocs) au modele (y vers le haut, avant = -Z, en pixels), pivot sur pivot. */
    private static void onto(VenomRenderer.Frame f, String bone, ModelPart part, PoseStack pose, float flow) {
        if (part != null) part.translateAndRotate(pose);
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.scale(VenomBits.UNIT, VenomBits.UNIT * flow, VenomBits.UNIT);
        float[] o = f.m.pivot[f.m.bone(bone)];
        pose.translate(-o[0], -o[1], -o[2]);
    }

    /** Le bras couvert de poison a la premiere personne ; le repere est deja celui du bras. */
    static void arm(PoseStack pose, MultiBufferSource buffers, int light, boolean right, int playerId, float partialTick) {
        VenomRenderer.Frame f = new VenomRenderer.Frame(ZoanModel.of("venom_skin"));
        String bone = right ? "bras_d" : "bras_g";
        pose.pushPose();
        onto(f, bone, null, pose, flow(playerId, partialTick));
        VenomRenderer.both(f, f.m.bone(bone), pose, buffers, LightTexture.pack(Math.max(LightTexture.block(light), 9), LightTexture.sky(light)));
        pose.popPose();
    }

    private VenomSkin() {}
}
