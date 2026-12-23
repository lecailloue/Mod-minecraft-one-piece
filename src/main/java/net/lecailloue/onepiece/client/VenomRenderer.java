package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.VenomEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le geant de poison (modele venom_giant, voir tools/venomgiant.py) : un corps gluant, puis sa pellicule transparente et
 * sa brume. Les bras visent un vrai point du monde ; comme ils sont en poison, ils s'etirent s'il est trop loin.
 */
public class VenomRenderer extends EntityRenderer<VenomEntity> {
    private static final float UNIT = 1 / 16F, UPPER = 66, LOWER = 46;
    private static final String[] SIDE = {"_d", "_g"};

    public VenomRenderer(EntityRendererProvider.Context context) { super(context); }

    private static ZoanModel model() { return ZoanModel.of("venom_giant"); }

    @Override public ResourceLocation getTextureLocation(VenomEntity entity) { return model().texture; }

    /** Une image du geant : rotation, deplacement et taille propre de chaque os (la taille ne passe pas aux os suivants). */
    private static final class Frame {
        final ZoanModel m;
        final Quaternionf[] turn;
        final float[][] move, size;
        /** Os dont on ne dessine que la pellicule (les mains, dans les yeux de leur maitre). */
        final boolean[] film;

        Frame(ZoanModel m) {
            this.m = m;
            int n = m.name.length;
            turn = new Quaternionf[n];
            move = new float[n][3];
            size = new float[n][];
            film = new boolean[n];
            for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0], m.rest[i][1], m.rest[i][2]);
        }

        void spin(String bone, float x, float y, float z) {
            int i = m.bone(bone);
            if (i >= 0) turn[i].mul(ZoanModel.euler(x, y, z));
        }

        void draw(int i, PoseStack pose, VertexConsumer consumer, boolean veil, int light) {
            if (film[i] && !veil) return;
            pose.pushPose();
            float[] o = m.pivot[i], d = move[i], k = size[i];
            pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
            pose.mulPose(turn[i]);
            float[] mesh = veil ? m.veil[i] : m.solid[i];
            if (mesh.length > 0) {
                pose.pushPose();
                if (k != null) pose.scale(k[0], k[1], k[2]);
                pose.translate(-o[0], -o[1], -o[2]);
                ZoanRender.emit(mesh, pose.last(), consumer, OverlayTexture.NO_OVERLAY, light);
                pose.popPose();
            }
            pose.translate(-o[0], -o[1], -o[2]);
            for (int child : m.children[i]) draw(child, pose, consumer, veil, light);
            pose.popPose();
        }
    }

    private static float smooth(float k) {
        k = Mth.clamp(k, 0, 1);
        return k * k * (3 - 2 * k);
    }

    /** Monte de 0 a 1 en "in" ticks, reste, puis redescend sur les "out" derniers ticks. */
    private static float bell(float t, float length, float in, float out) {
        return t < 0 || t > length ? 0 : smooth(t / in) * smooth((length - t) / out);
    }

    @Override
    public void render(VenomEntity giant, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanModel m = model();
        // le poison luit un peu dans le noir
        int glow = LightTexture.pack(Math.max(LightTexture.block(light), 9), LightTexture.sky(light));
        float t = giant.tickCount + partialTick;
        Frame f = new Frame(m);
        pose.pushPose();
        if (giant.kindId() == VenomEntity.BLOB) {
            float w = 1 + 0.12F * Mth.sin(t * 0.9F), u = UNIT * 1.7F * Math.min(1, (t + 1) / 3F);
            pose.mulPose(new Quaternionf().rotationYXZ(t * 0.35F, t * 0.5F, 0));
            pose.scale(u * w, u / w, u * w);
            both(f, m.bone("boule"), pose, buffers, glow);
            pose.popPose();
            return;
        }
        float turn = Mth.rotLerp(partialTick, giant.yRotO, giant.getYRot());
        Quaternionf facing = Axis.YP.rotationDegrees(180F - turn);
        Vec3 at = giant.getPosition(partialTick);
        // il sort d'une flaque, et y retombe a la fin
        float grow = Math.max(0.02F, smooth((t + 1) / 16F) * smooth((VenomEntity.LIFE - t) / 12F));
        animate(giant, f, t, facing, at);
        // en premiere personne, la main qui frappe laisse voir la cible
        var game = net.minecraft.client.Minecraft.getInstance();
        if (game.options.getCameraType().isFirstPerson() && game.getCameraEntity() != null && game.getCameraEntity().getId() == giant.ownerId()) {
            for (int s = 0; s < 2; s++) {
                float b = t - giant.armStart[s];
                f.film[m.bone("main" + SIDE[s])] = giant.armAct[s] == VenomEntity.SLAM && b > 6 && b < 22;
            }
        }
        pose.mulPose(facing);
        float wide = UNIT * (0.55F + 0.45F * grow);
        pose.scale(wide, UNIT * grow, wide);
        both(f, m.bone("geant"), pose, buffers, glow);
        pose.popPose();
    }

    private static void both(Frame f, int root, PoseStack pose, MultiBufferSource buffers, int light) {
        f.draw(root, pose, buffers.getBuffer(RenderType.entityCutoutNoCull(f.m.texture)), false, light);
        f.draw(root, pose, buffers.getBuffer(RenderType.entityTranslucent(f.m.texture)), true, light);
    }

    // ------------------------------------------------------------------ animation

    private static void animate(VenomEntity giant, Frame f, float t, Quaternionf facing, Vec3 at) {
        ZoanModel m = f.m;
        float mist = bell(t - giant.mistStart, VenomEntity.MIST_TIME, 7, 9), rush = bell(t - giant.chargeStart, VenomEntity.CHARGE_TIME, 5, 6);
        Vector3f[] goal = new Vector3f[2];
        float[] beat = new float[2];
        float lean = 0, twist = 0, look = 0;
        for (int s = 0; s < 2; s++) {
            beat[s] = t - giant.armStart[s];
            goal[s] = local(giant.armGoal[s], at, facing);
            boolean slam = giant.armAct[s] == VenomEntity.SLAM;
            float b = beat[s], peak = slam ? 52 : 20;
            if (b < 0 || b > 28) continue;
            float bow = b < 6 ? -9 * smooth(b / 6) : b < 10 ? Mth.lerp(smooth((b - 6) / 4), -9, peak) : b < 14 ? peak : peak * (1 - smooth((b - 14) / 14));
            lean += bow;
            twist += (s == 0 ? 1 : -1) * bow * 0.22F;
            float aim = (float) Math.toDegrees(Mth.atan2(goal[s].x, -goal[s].z));
            look -= Mth.clamp(aim, -35, 35) * bell(b, 28, 5, 9);
        }
        lean = Mth.clamp(lean, -14, 56) * (1 - rush) + rush * 34 - mist * 13;
        f.spin("corps", -lean, twist + 1.5F * Mth.sin(t * 0.031F), 1.5F * Mth.sin(t * 0.05F));
        float breath = 1 + 0.012F * Mth.sin(t * 0.11F);
        f.size[m.bone("corps")] = new float[]{breath, 1, breath};
        f.spin("tete", lean * 0.62F + 26 * mist + 2.5F * Mth.sin(t * 0.07F), Mth.clamp(look, -40, 40), 2 * Mth.sin(t * 0.043F));
        f.spin("machoire", -5 - 4 * Mth.sin(t * 0.13F) - 24 * mist - 20 * rush, 0, 0);

        for (int s = 0; s < 2; s++) arm(giant, f, s, t, beat[s], goal[s], mist, rush);

        float flap = 6 * Mth.sin(t * 0.12F) + 20 * mist + 14 * rush, tip = 7 * Mth.sin(t * 0.12F - 0.9F) + 10 * mist;
        for (int s = 0; s < 2; s++) {
            float way = s == 0 ? 1 : -1;
            f.spin("aile" + SIDE[s], 0, way * 0.25F * -flap, way * flap);
            f.spin("aile_bout" + SIDE[s], 0, 0, way * tip);
        }
        smoke(f, t, rush);
        fog(f, t, mist);
    }

    /** La largeur d'une bouffee selon sa hauteur dans la colonne (la meme que dans tools/venomgiant.py). */
    private static float puff(float u) { return Math.min(1, 0.45F + u * 2.6F) * (1 - 0.72F * u); }

    /** La fumee de la bouche : chaque bouffee monte le long de la colonne, ondule, s'efface en haut et repart de la bouche. */
    private static void smoke(Frame f, float t, float rush) {
        ZoanModel m = f.m;
        int n = 0;
        while (m.bone("fumee_" + (n + 1)) >= 0) n++;
        if (n < 2) return;
        int first = m.bone("fumee_1"), body = m.bone("corps"), head = m.bone("tete");
        // la colonne reste droite meme quand la tete se penche
        Quaternionf rest = ZoanModel.euler(m.rest[body][0], m.rest[body][1], m.rest[body][2]).mul(ZoanModel.euler(m.rest[head][0], m.rest[head][1], m.rest[head][2]));
        Quaternionf undo = new Quaternionf(f.turn[body]).mul(f.turn[head]).conjugate().mul(rest);
        float[] mouth = m.pivot[first];
        for (int i = 0; i < n; i++) {
            float mine = (i + 0.5F) / n, u = (mine + t * 0.011F) % 1, x = u * n - 0.5F;
            int k = Mth.clamp(Mth.floor(x), 0, n - 2), bone = m.bone("fumee_" + (i + 1));
            float[] a = m.pivot[m.bone("fumee_" + (k + 1))], b = m.pivot[m.bone("fumee_" + (k + 2))], own = m.pivot[bone];
            Vector3f way = new Vector3f(a[0] + (b[0] - a[0]) * (x - k) - mouth[0], a[1] + (b[1] - a[1]) * (x - k) - mouth[1], a[2] + (b[2] - a[2]) * (x - k) - mouth[2]);
            way.add(12 * u * Mth.sin(t * 0.09F - u * 6), 0, 9 * u * Mth.sin(t * 0.07F - u * 5) + 70 * rush * u);
            undo.transform(way);
            f.move[bone][0] = mouth[0] + way.x - own[0];
            f.move[bone][1] = mouth[1] + way.y - own[1];
            f.move[bone][2] = mouth[2] + way.z - own[2];
            float size = Math.max(0.001F, puff(u) / puff(mine) * smooth(u * 9) * smooth((1 - u) * 6));
            f.size[bone] = new float[]{size, size, size};
            f.turn[bone].rotateY((float) Math.toRadians(t * 2.2F + i * 40));
        }
    }

    /** La brume du sol : chaque nuage sort du pied du geant, gonfle, s'ecarte en tournant et se dissipe. */
    private static void fog(Frame f, float t, float mist) {
        ZoanModel m = f.m;
        for (int i = 1; ; i++) {
            int bone = m.bone("brume_" + i);
            if (bone < 0) return;
            float[] o = m.pivot[bone];
            float u = (i * 0.618F + t * 0.009F) % 1, out = 0.72F + u * (1 + 0.5F * mist), turn = (u - 0.5F) * 0.5F, c = Mth.cos(turn), s = Mth.sin(turn);
            f.move[bone][0] = (o[0] * c + o[2] * s) * out - o[0];
            f.move[bone][1] = 4 * u * Mth.sin(t * 0.06F + i * 1.7F);
            f.move[bone][2] = (-o[0] * s + o[2] * c) * out - o[2];
            float w = Math.max(0.001F, (float) Math.pow(Math.max(0, Mth.sin(Mth.PI * u)), 0.6) * (1.15F + 0.5F * mist));
            f.size[bone] = new float[]{w, w * (1 - 0.35F * u), w};
            f.turn[bone].rotateY((float) Math.toRadians((i % 2 == 0 ? -1 : 1) * t * 0.7F));
        }
    }

    /** Un point du monde dans le repere du modele. */
    private static Vector3f local(Vec3 world, Vec3 at, Quaternionf facing) {
        Vector3f v = new Vector3f((float) (world.x - at.x), (float) (world.y - at.y), (float) (world.z - at.z));
        return new Quaternionf(facing).conjugate().transform(v).div(UNIT);
    }

    private static Quaternionf down(Vector3f way) { return new Quaternionf().rotationTo(0, -1, 0, way.x, way.y, way.z); }

    private static void arm(VenomEntity giant, Frame f, int s, float t, float b, Vector3f goal, float mist, float rush) {
        ZoanModel m = f.m;
        int up = m.bone("bras" + SIDE[s]), low = m.bone("avant_bras" + SIDE[s]), hand = m.bone("main" + SIDE[s]), body = m.bone("corps");
        float out = s == 0 ? 1 : -1;
        // au repos, les bras se balancent et les doigts se referment un peu
        f.turn[up].mul(ZoanModel.euler(3 * Mth.sin(t * 0.06F + s * 1.3F), 0, out * 2 * Mth.sin(t * 0.045F + s)));
        f.turn[low].mul(ZoanModel.euler(4 * Mth.sin(t * 0.06F + s * 1.3F - 0.7F), 0, 0));
        for (int i = 1; i <= 5; i++) f.spin("griffe" + i + SIDE[s], (i == 5 ? -1 : 1) * 6 * Mth.sin(t * 0.09F + i * 0.7F + s), 0, 0);

        Vector3f pivot = new Vector3f(m.pivot[body][0], m.pivot[body][1], m.pivot[body][2]);
        Vector3f root = new Vector3f(m.pivot[up][0], m.pivot[up][1], m.pivot[up][2]);
        Vector3f shoulder = f.turn[body].transform(new Vector3f(root).sub(pivot)).add(pivot);
        Vector3f to;
        Vector3f palm = null;
        float weight, flat = 0;
        if (rush > 0.01F) {
            to = new Vector3f(shoulder).add(out * 26, -34 + 14 * Mth.sin(t * 0.8F + s * 2), -104);
            weight = rush;
        } else if (b >= 0 && b < 28 && giant.armAct[s] != 0) {
            boolean slam = giant.armAct[s] == VenomEntity.SLAM;
            Vector3f way = new Vector3f(goal).sub(shoulder).mul(1, 0, 1);
            if (way.lengthSquared() < 1) way.set(0, 0, -1);
            way.normalize();
            Vector3f high = slam ? new Vector3f(shoulder).add(way.x * 34, 98, way.z * 34) : new Vector3f(shoulder).add(out * 24 - way.x * 40, 84, -way.z * 40);
            Vector3f end = slam ? new Vector3f(goal).add(-way.x * 32, 20, -way.z * 32) : new Vector3f(shoulder).add(way.x * 112, -14, way.z * 112);
            float strike = Mth.clamp((b - 6) / (slam ? 4F : 3F), 0, 1);
            to = high.lerp(end, strike * strike);
            // le poing avance d'abord, puis tombe
            if (slam) to.add(way.x * 46 * Mth.sin(strike * Mth.PI), 22 * Mth.sin(strike * Mth.PI), way.z * 46 * Mth.sin(strike * Mth.PI));
            weight = b < 6 ? smooth(b / 5.5F) : b < 14 ? 1 : 1 - smooth((b - 14) / 13);
            if (slam) {
                palm = new Vector3f(way.x, -0.22F, way.z).normalize();
                flat = smooth((b - 7.5F) / 2.5F);
            }
        } else if (mist > 0.01F) {
            to = new Vector3f(shoulder).add(out * 104, 22, -26);
            weight = mist;
        } else return;

        // tout se calcule dans le repere du corps, penche ou non
        Quaternionf back = new Quaternionf(f.turn[body]).conjugate();
        Vector3f aim = back.transform(new Vector3f(to).sub(pivot)).add(pivot).sub(root);
        float reach = Math.max(1, aim.length()), stretch = Math.max(1, reach / (UPPER + LOWER) * 1.01F), a = UPPER * stretch, c = LOWER * stretch;
        aim.div(reach);
        float cos = Mth.clamp((a * a + reach * reach - c * c) / (2 * a * reach), -1, 1), sin = Mth.sqrt(1 - cos * cos);
        Vector3f pole = new Vector3f(out, 0.7F, 0.2F);
        pole.sub(new Vector3f(aim).mul(pole.dot(aim))).normalize();
        Vector3f first = new Vector3f(aim).mul(cos).add(new Vector3f(pole).mul(sin)).normalize();
        Vector3f second = new Vector3f(aim).mul(reach).sub(new Vector3f(first).mul(a)).normalize();
        Quaternionf q1 = down(first), q2 = down(second);
        f.turn[up].slerp(q1, weight);
        f.turn[low].slerp(new Quaternionf(q1).conjugate().mul(q2), weight);
        Quaternionf wrist = new Quaternionf();
        if (palm != null) wrist.slerp(new Quaternionf(q2).conjugate().mul(down(back.transform(palm))), flat);
        f.turn[hand].slerp(wrist, weight);
        float longer = 1 + (stretch - 1) * weight, thin = 1 / Mth.sqrt(longer);
        if (longer > 1.001F) {
            f.size[up] = new float[]{0.5F + 0.5F * thin, longer, 0.5F + 0.5F * thin};
            f.size[low] = f.size[up];
            f.move[low][1] = -UPPER * (longer - 1);
            f.move[hand][1] = -LOWER * (longer - 1);
        }
    }
}
