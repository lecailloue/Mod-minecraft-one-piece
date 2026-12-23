package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les modeles 3D du Bisu Bisu no Mi : biscuits dores, soldats, armure et epee bretzel. Tous font face a +z. */
final class BisuModels {
    static final ResourceLocation BISCUIT = OnePieceMod.id("textures/entity/biscuit.png");
    private static final int DARK = 0xFF5A3214, SALT = 0xFFFFF4DC;

    /** Un biscuit rond au bord festonne, avec un bourrelet, de face vers +z. Rayon 1, epaisseur 1. */
    private static final Mesh COOKIE = cookie();
    private static final Mesh DOT = Mesh.ball(0.07F, 0.07F, 0.09F, 6, 0, 0, false);
    private static final Mesh GRAIN = Mesh.ball(0.028F, 0.028F, 0.028F, 4, 0, 0, true);
    private static final Mesh SLIT = Mesh.tube(new Vector3f[]{v(-0.21F, 0, 0.2F), v(-0.1F, 0, 0.285F), v(0, 0, 0.305F),
            v(0.1F, 0, 0.285F), v(0.21F, 0, 0.2F)}, new float[]{0.02F, 0.045F, 0.048F, 0.045F, 0.02F}, 8, false);
    private static final Mesh HELM = Mesh.ball(0.31F, 0.32F, 0.3F, 10, 0, 0, false);
    /** Une gaufrette : un cylindre a anneaux, de 0 vers le bas jusqu'a -1. */
    private static final Mesh WAFER = wafer();
    private static final Mesh SPIKE = Mesh.cone(v(0, 0, 0), v(0, 0.17F, 0), 0.07F, 0.004F, 6, true);
    private static final Mesh[] BRAID = {braid(0), braid(Mth.PI)};
    private static final Mesh LOOP = Mesh.tube(new Vector3f[]{v(0, 0, 0.34F), v(0.2F, 0, 0.3F), v(0.3F, 0, 0.12F), v(0.2F, 0, -0.04F),
            v(0, 0, 0.1F), v(-0.2F, 0, -0.04F), v(-0.3F, 0, 0.12F), v(-0.2F, 0, 0.3F), v(0, 0, 0.34F)},
            new float[]{0.055F, 0.06F, 0.06F, 0.06F, 0.06F, 0.06F, 0.06F, 0.06F, 0.055F}, 8, false);
    private static final Mesh GRIP = Mesh.cone(v(0, 0, -0.34F), v(0, 0, 0.14F), 0.055F, 0.055F, 8, false);
    private static final Mesh POINT = Mesh.cone(v(0, 0, 1.72F), v(0, 0, 2.05F), 0.12F, 0.003F, 8, false);

    private static Mesh cookie() {
        float[][] profile = {{0, -0.5F}, {0.86F, -0.5F}, {1, -0.24F}, {1, 0.2F}, {0.9F, 0.5F}, {0.76F, 0.58F}, {0.64F, 0.36F}, {0, 0.42F}};
        int around = 64;
        Vector3f[][] rings = new Vector3f[profile.length][around];
        for (int i = 0; i < profile.length; i++) {
            for (int k = 0; k < around; k++) {
                float a = k * Mth.TWO_PI / around;
                float r = profile[i][0] * (profile[i][0] > 0.8F ? 1 + 0.07F * Math.abs(Mth.sin(8 * a)) : 1);
                rings[i][k] = v(Mth.cos(a) * r, Mth.sin(a) * r, profile[i][1]);
            }
        }
        return Mesh.loft(rings, false, 3, 2);
    }

    private static Mesh wafer() {
        int rows = 24, around = 20;
        Vector3f[][] rings = new Vector3f[rows + 3][around];
        for (int i = 0; i <= rows; i++) {
            float t = i / (float) rows;
            float r = 1 + 0.12F * Math.abs(Mth.sin(t * Mth.PI * 4));
            for (int k = 0; k < around; k++) {
                float a = -k * Mth.TWO_PI / around;
                rings[i + 1][k] = v(Mth.cos(a) * r, t - 1, Mth.sin(a) * r);
            }
        }
        for (int k = 0; k < around; k++) {
            rings[0][k] = v(0, -1, 0);
            rings[rows + 2][k] = v(0, 0, 0);
        }
        return Mesh.loft(rings, false, 2, 2);
    }

    /** Un des deux brins torsades de l'epee bretzel. */
    private static Mesh braid(float start) {
        int steps = 48;
        Vector3f[] path = new Vector3f[steps + 1];
        float[] radius = new float[steps + 1];
        for (int i = 0; i <= steps; i++) {
            float t = i / (float) steps;
            float a = start + t * 5 * Mth.TWO_PI / 2;
            float turn = 0.085F * (1 - 0.6F * t * t);
            path[i] = v(Mth.cos(a) * turn, Mth.sin(a) * turn, 0.3F + 1.5F * t);
            radius[i] = 0.09F * (1 - 0.45F * t);
        }
        return Mesh.tube(path, radius, 9, false);
    }

    private static void baked(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int light) {
        Shapes.solid(mesh, pose, buffers, BISCUIT, light);
    }

    private static void plain(Mesh mesh, PoseStack pose, MultiBufferSource buffers, int light, int argb) {
        Shapes.tinted(mesh, pose, buffers, Shapes.PLAIN, light, argb);
    }

    /** Un biscuit de ce rayon et de cette epaisseur, perce de trous. */
    static void biscuit(PoseStack pose, MultiBufferSource buffers, int light, float x, float y, float z, float radius, float thickness) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.pushPose();
        pose.scale(radius, radius, thickness);
        baked(COOKIE, pose, buffers, light);
        pose.popPose();
        for (int i = 0; i < 7; i++) {
            float a = i * Mth.TWO_PI / 6;
            float r = i == 6 ? 0 : 0.36F * radius;
            pose.pushPose();
            pose.translate(Mth.cos(a) * r, Mth.sin(a) * r, thickness * 0.4F);
            pose.scale(radius * 1.2F, radius * 1.2F, thickness * 0.8F);
            plain(DOT, pose, buffers, light, DARK);
            pose.popPose();
        }
        pose.popPose();
    }

    private static void stick(PoseStack pose, MultiBufferSource buffers, int light, float radius, float length) {
        pose.pushPose();
        pose.scale(radius, length, radius);
        baked(WAFER, pose, buffers, light);
        pose.popPose();
    }

    /** L'epee bretzel : poignee a la base, lame torsadee vers +z. */
    static void pretzel(PoseStack pose, MultiBufferSource buffers, int light) {
        baked(GRIP, pose, buffers, light);
        baked(LOOP, pose, buffers, light);
        for (Mesh strand : BRAID) baked(strand, pose, buffers, light);
        baked(POINT, pose, buffers, light);
        for (int i = 0; i < 22; i++) {
            float t = i / 22F, a = i * 2.4F;
            pose.pushPose();
            pose.translate(Mth.cos(a) * (0.15F - 0.07F * t), Mth.sin(a) * (0.15F - 0.07F * t), 0.35F + 1.4F * t);
            plain(GRAIN, pose, buffers, light, SALT);
            pose.popPose();
        }
    }

    /**
     * Le soldat : une armure creuse de biscuits, plus grande qu'un homme.
     *
     * @param step   position du pas
     * @param stride ampleur du pas (0 a l'arret)
     * @param strike avancement du coup d'epee (0 a 1)
     */
    static void soldier(PoseStack pose, MultiBufferSource buffers, int light, float step, float stride, float strike, float age) {
        float swing = Mth.sin(step * 0.7F) * Math.min(1, stride) * 38;
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.23F, 1.1F, 0);
            pose.mulPose(Axis.XP.rotationDegrees(side * swing));
            stick(pose, buffers, light, 0.15F, 0.98F);
            // le genou et le pied
            biscuit(pose, buffers, light, 0, -0.52F, 0.13F, 0.17F, 0.1F);
            pose.translate(0, -1.0F, 0.08F);
            pose.mulPose(Axis.XP.rotationDegrees(-90));
            biscuit(pose, buffers, light, 0, 0, 0.02F, 0.24F, 0.17F);
            pose.popPose();
        }
        pose.pushPose();
        pose.translate(0, 0.03F * Mth.sin(age * 0.1F), 0);
        // le bassin, la poitrine et le dos
        pose.pushPose();
        pose.translate(0, 1.13F, 0);
        pose.mulPose(Axis.XP.rotationDegrees(-90));
        biscuit(pose, buffers, light, 0, 0, 0, 0.38F, 0.2F);
        pose.popPose();
        pose.pushPose();
        pose.translate(0, 1.33F, 0);
        pose.translate(0, 0.28F, 0);
        stick(pose, buffers, light, 0.26F, 0.5F);
        pose.popPose();
        biscuit(pose, buffers, light, 0, 1.7F, 0.17F, 0.55F, 0.24F);
        pose.pushPose();
        pose.translate(0, 1.7F, -0.17F);
        pose.mulPose(Axis.YP.rotationDegrees(180));
        biscuit(pose, buffers, light, 0, 0, 0, 0.53F, 0.22F);
        pose.popPose();
        // le casque : une boule cuite, une fente sombre et une crete de pointes
        pose.pushPose();
        pose.translate(0, 2.38F, 0);
        baked(HELM, pose, buffers, light);
        plain(SLIT, pose, buffers, light, 0xFF1C0E06);
        for (int i = 0; i < 5; i++) {
            float a = (i - 2) * 26;
            pose.pushPose();
            pose.mulPose(Axis.XP.rotationDegrees(a));
            pose.translate(0, 0.28F, 0);
            baked(SPIKE, pose, buffers, light);
            pose.popPose();
        }
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.31F, -0.02F, 0);
            pose.mulPose(Axis.YP.rotationDegrees(side * 90));
            biscuit(pose, buffers, light, 0, 0, 0, 0.15F, 0.1F);
            pose.popPose();
        }
        pose.popPose();
        for (int side = -1; side <= 1; side += 2) {
            boolean sword = side < 0;
            float raise = sword ? -38 - 120 * Mth.sin(Mth.sqrt(strike) * Mth.PI) : -20;
            pose.pushPose();
            pose.translate(side * 0.66F, 1.98F, 0);
            // l'epauliere, posee a plat
            pose.pushPose();
            pose.mulPose(Axis.ZP.rotationDegrees(-side * 24));
            pose.mulPose(Axis.XP.rotationDegrees(-90));
            biscuit(pose, buffers, light, 0, 0, 0.05F, 0.3F, 0.22F);
            pose.popPose();
            pose.mulPose(Axis.ZP.rotationDegrees(side * 9));
            pose.mulPose(Axis.XP.rotationDegrees(raise - side * swing * 0.5F));
            stick(pose, buffers, light, 0.12F, 0.78F);
            pose.translate(0, -0.84F, 0);
            biscuit(pose, buffers, light, side * 0.04F, 0, 0, 0.18F, 0.3F);
            if (sword) {
                pose.mulPose(Axis.XP.rotationDegrees(38));
                pretzel(pose, buffers, light);
            } else {
                pose.mulPose(Axis.XP.rotationDegrees(20));
                // le bouclier : un grand biscuit
                biscuit(pose, buffers, light, 0.08F, 0.12F, 0.2F, 0.5F, 0.14F);
            }
            pose.popPose();
        }
        pose.popPose();
    }

    /** Le gantelet, dans le repere d'un bras du joueur (y vers le bas). */
    static void gauntlet(PoseStack pose, MultiBufferSource buffers, int light, boolean right) {
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.44F, 0);
        pose.mulPose(Axis.XP.rotationDegrees(180));
        stick(pose, buffers, light, 0.16F, 0.22F);
        for (int side = 0; side < 4; side++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(side * 90));
            biscuit(pose, buffers, light, 0, -0.11F, 0.16F, 0.13F, 0.07F);
            pose.popPose();
        }
        pose.popPose();
    }

    static void onto(PoseStack pose, ModelPart part) {
        pose.pushPose();
        part.translateAndRotate(pose);
        pose.mulPose(Axis.XP.rotationDegrees(180));
    }

    /** L'armure de biscuit portee par le joueur, qui suit tous ses gestes. */
    static final class Armor extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Armor(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing,
                           float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            if (player.isInvisible() || !ClientState.has(player.getId(), ClientState.BISCUIT)) return;
            PlayerModel<AbstractClientPlayer> model = getParentModel();
            if (ClientState.fruit(player.getId()) == net.lecailloue.onepiece.Fruit.DORU) {
                WaxArmor.draw(pose, buffers, light, model);
                return;
            }
            onto(pose, model.body);
            // plastron et dossiere
            biscuit(pose, buffers, light, 0, -0.33F, 0.19F, 0.36F, 0.14F);
            pose.pushPose();
            pose.translate(0, -0.33F, -0.19F);
            pose.mulPose(Axis.YP.rotationDegrees(180));
            biscuit(pose, buffers, light, 0, 0, 0, 0.36F, 0.14F);
            pose.popPose();
            pose.popPose();
            onto(pose, model.head);
            // le casque laisse le visage a decouvert
            pose.pushPose();
            pose.translate(0, 0.5F, 0);
            pose.mulPose(Axis.XP.rotationDegrees(-90));
            biscuit(pose, buffers, light, 0, 0, 0.04F, 0.35F, 0.16F);
            pose.popPose();
            for (int side = -1; side <= 1; side += 2) {
                pose.pushPose();
                pose.translate(side * 0.3F, 0.27F, 0);
                pose.mulPose(Axis.YP.rotationDegrees(side * 90));
                biscuit(pose, buffers, light, 0, 0, 0, 0.22F, 0.1F);
                pose.popPose();
            }
            for (int i = 0; i < 4; i++) {
                pose.pushPose();
                pose.translate(0, 0.56F, 0.21F - i * 0.14F);
                baked(SPIKE, pose, buffers, light);
                pose.popPose();
            }
            pose.popPose();
            for (boolean right : new boolean[]{true, false}) {
                ModelPart arm = right ? model.rightArm : model.leftArm;
                float side = right ? -1 : 1;
                onto(pose, arm);
                pose.pushPose();
                pose.translate(side * 0.1F, 0.14F, 0);
                pose.mulPose(Axis.ZP.rotationDegrees(-side * 20));
                pose.mulPose(Axis.XP.rotationDegrees(-90));
                biscuit(pose, buffers, light, 0, 0, 0, 0.25F, 0.16F);
                pose.popPose();
                pose.popPose();
                pose.pushPose();
                arm.translateAndRotate(pose);
                gauntlet(pose, buffers, light, right);
                pose.popPose();
                ModelPart leg = right ? model.rightLeg : model.leftLeg;
                onto(pose, leg);
                pose.translate(0, -0.42F, 0);
                stick(pose, buffers, light, 0.15F, 0.32F);
                biscuit(pose, buffers, light, 0, 0, 0.15F, 0.14F, 0.08F);
                pose.popPose();
            }
        }
    }

    private BisuModels() {}
}
