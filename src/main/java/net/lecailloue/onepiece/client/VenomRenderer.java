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
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Le geant de poison (modele venom_giant, voir tools/venomgiant.py) : un corps gluant, puis sa pellicule transparente et
 * sa brume. Les bras visent un vrai point du monde ; comme ils sont en poison, ils s'etirent s'il est trop loin.
 * L'hydre (modele venom_hydra, voir tools/venomhydra.py) marche pareil : ses cous suivent des courbes jusqu'a la cible.
 * Les autres attaques (boule, eclaboussure, nuage, maree) sont dans VenomBits.
 */
public class VenomRenderer extends EntityRenderer<VenomEntity> {
    private static final float UNIT = 1 / 16F, UPPER = 66, LOWER = 46;
    private static final String[] SIDE = {"_d", "_g"};

    public VenomRenderer(EntityRendererProvider.Context context) { super(context); }

    private static ZoanModel model(VenomEntity entity) { return ZoanModel.of(entity.kindId() == VenomEntity.HYDRA ? "venom_hydra" : "venom_giant"); }

    @Override public ResourceLocation getTextureLocation(VenomEntity entity) { return model(entity).texture; }

    /** Une image du geant : rotation, deplacement et taille propre de chaque os (la taille ne passe pas aux os suivants). */
    static final class Frame {
        final ZoanModel m;
        final Quaternionf[] turn;
        final float[][] move, size;
        /** Os dont on ne dessine que la pellicule (les mains, dans les yeux de leur maitre). */
        final boolean[] film;
        /** Os qu'on ne dessine pas (le corps, quand la camera est dedans) ; les os suivants restent. */
        final boolean[] hide;
        /** Des morceaux en plus, dessines dans le meme repere (le souffle de l'hydre). */
        VenomBits.Swarm extra;
        /** Le haut du monde vu par la camera : ce qui brille est eclaire comme en plein jour, de tous les cotes. */
        final Vector3f bright = new Vector3f(0, 1, 0);

        Frame(ZoanModel m) {
            this.m = m;
            int n = m.name.length;
            turn = new Quaternionf[n];
            move = new float[n][3];
            size = new float[n][];
            film = new boolean[n];
            hide = new boolean[n];
            for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0], m.rest[i][1], m.rest[i][2]);
        }

        void spin(String bone, float x, float y, float z) {
            int i = m.bone(bone);
            if (i >= 0) turn[i].mul(ZoanModel.euler(x, y, z));
        }

        void film(String bone) {
            int i = m.bone(bone);
            if (i >= 0) film[i] = true;
        }

        void draw(int i, PoseStack pose, VertexConsumer consumer, boolean veil, int light) {
            if (film[i] && !veil) return;
            pose.pushPose();
            float[] o = m.pivot[i], d = move[i], k = size[i];
            pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
            pose.mulPose(turn[i]);
            float[] mesh = veil ? m.veil[i] : m.solid[i];
            if (mesh.length > 0 && !hide[i]) {
                pose.pushPose();
                if (k != null) pose.scale(k[0], k[1], k[2]);
                pose.translate(-o[0], -o[1], -o[2]);
                ZoanRender.emit(mesh, pose.last(), consumer, OverlayTexture.NO_OVERLAY, light);
                if (!veil) shine(m.glow[i], pose.last(), consumer);
                pose.popPose();
            }
            pose.translate(-o[0], -o[1], -o[2]);
            for (int child : m.children[i]) draw(child, pose, consumer, veil, light);
            pose.popPose();
        }

        private void shine(float[] v, PoseStack.Pose at, VertexConsumer consumer) {
            for (int i = 0; i < v.length; i += ZoanModel.STRIDE) {
                consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(255, 255, 255, 255).setUv(v[i + 3], v[i + 4])
                        .setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT).setNormal(bright.x, bright.y, bright.z);
            }
        }
    }

    private static float smooth(float k) { return VenomBits.smooth(k); }

    /** Monte de 0 a 1 en "in" ticks, reste, puis redescend sur les "out" derniers ticks. */
    private static float bell(float t, float length, float in, float out) {
        return t < 0 || t > length ? 0 : smooth(t / in) * smooth((length - t) / out);
    }

    @Override
    public void render(VenomEntity giant, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        // le poison luit un peu dans le noir
        int glow = LightTexture.pack(Math.max(LightTexture.block(light), 9), LightTexture.sky(light));
        float t = giant.tickCount + partialTick;
        Vec3 eye = net.minecraft.client.Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        switch (giant.kindId()) {
            case VenomEntity.BLOB -> VenomBits.ball(giant, t, partialTick, eye, pose, buffers, glow);
            case VenomEntity.SPLASH -> VenomBits.splash(giant, t, pose, buffers, glow);
            case VenomEntity.POOL -> VenomBits.pool(giant, t, giant.position(), eye, pose, buffers, glow);
            case VenomEntity.CLOUD -> VenomBits.cloud(giant, t, giant.position(), Axis.YP.rotationDegrees(180F - giant.getYRot()), eye, pose, buffers, glow);
            default -> colossus(giant, t, partialTick, pose, buffers, glow);
        }
    }

    /** Le geant ou l'hydre. */
    private static void colossus(VenomEntity giant, float t, float partialTick, PoseStack pose, MultiBufferSource buffers, int glow) {
        ZoanModel m = model(giant);
        Frame f = new Frame(m);
        pose.last().transformNormal(0, 1, 0, f.bright);
        pose.pushPose();
        float turn = Mth.rotLerp(partialTick, giant.yRotO, giant.getYRot());
        Quaternionf facing = Axis.YP.rotationDegrees(180F - turn);
        Vec3 at = giant.getPosition(partialTick);
        // il sort d'une flaque, et y retombe a la fin
        boolean hydra = giant.kindId() == VenomEntity.HYDRA;
        float grow = Math.max(0.02F, smooth((t + 1) / 16F) * smooth(((hydra ? VenomEntity.HYDRA_LIFE : VenomEntity.LIFE) - t) / 12F));
        if (hydra) hydra(giant, f, t, facing, at, partialTick);
        else animate(giant, f, t, facing, at);
        see(giant, f, t, at, hydra);
        pose.mulPose(facing);
        float wide = UNIT * (0.55F + 0.45F * grow);
        pose.scale(wide, UNIT * grow, wide);
        both(f, m.bone(hydra ? "hydre" : "geant"), pose, buffers, glow);
        pose.popPose();
    }

    /** Ce qui generait la vue devient transparent ou disparait : la main ou la gueule qui frappe tout pres, le corps quand la camera est dedans. */
    private static void see(VenomEntity giant, Frame f, float t, Vec3 at, boolean hydra) {
        var game = net.minecraft.client.Minecraft.getInstance();
        boolean mine = game.getCameraEntity() != null && game.getCameraEntity().getId() == giant.ownerId();
        Vec3 eye = game.gameRenderer.getMainCamera().getPosition();
        if (mine && game.options.getCameraType().isFirstPerson()) {
            for (int s = 0; s < 3; s++) {
                float b = t - giant.armStart[s];
                if (b < 6 || b > 22) continue;
                if (giant.armAct[s] == VenomEntity.SLAM) f.film("main" + SIDE[s]);
                if (giant.armAct[s] == VenomEntity.BITE && giant.armGoal[s].distanceTo(eye) < 9) {
                    f.film("tete" + s);
                    for (int i = 8; i < SEGMENTS; i++) f.film("cou" + s + "_" + i);
                }
            }
        }
        double near = mine ? 7.8 : 4.6, dx = eye.x - at.x, dz = eye.z - at.z, high = eye.y - at.y;
        if (dx * dx + dz * dz > near * near || high < -3 || high > (hydra ? 8 : 20)) return;
        for (int i = 0; i < f.hide.length; i++) {
            String n = f.m.name[i];
            f.hide[i] = n.equals("geant") || n.equals("corps") || n.equals("tete") || n.equals("machoire") || n.equals("socle") || n.startsWith("fumee") || n.startsWith("brume");
        }
    }

    static void both(Frame f, int root, PoseStack pose, MultiBufferSource buffers, int light) {
        f.draw(root, pose, buffers.getBuffer(RenderType.entityCutoutNoCull(f.m.texture)), false, light);
        f.draw(root, pose, buffers.getBuffer(RenderType.entityTranslucent(f.m.texture)), true, light);
        if (f.extra != null) f.extra.draw(pose, buffers, light);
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
    static void smoke(Frame f, float t, float rush) {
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

    // ------------------------------------------------------------------ hydre (memes courbes que tools/venomhydra.py)

    static final int TAIL = 9;
    private static final int HEADS = 3, SEGMENTS = 13;
    private static final float[][] BASE = {{0, 58, -4}, {36, 46, 2}, {-36, 46, 2}}, FIRST = {{-46, 166, 60}, {128, 112, 34}, {-118, 128, 40}},
            SECOND = {{44, 300, 54}, {104, 290, 40}, {-122, 276, 34}}, LAST = {{4, 232, -58}, {136, 166, -62}, {-134, 176, -62}};
    private static final float[] YAW = {0, 28, -28};

    private static Vector3f vec(float[] v) { return new Vector3f(v[0], v[1], v[2]); }

    private static Vector3f bezier(Vector3f a, Vector3f b, Vector3f c, Vector3f d, float u) {
        float k = 1 - u;
        return new Vector3f(a).mul(k * k * k).add(new Vector3f(b).mul(3 * k * k * u)).add(new Vector3f(c).mul(3 * k * u * u)).add(new Vector3f(d).mul(u * u * u));
    }

    private static Quaternionf frame(Vector3f right, Vector3f up) {
        return new Quaternionf().setFromNormalized(new Matrix3f(right, up, new Vector3f(right).cross(up)));
    }

    /** Un morceau de tube : son repere (Y suit le tube, -Z le ventre) et sa longueur. */
    record Segment(Quaternionf turn, float length) {}

    /** Les reperes le long de ces points ; "end" est la droite de la tete, rejointe peu a peu. */
    static Segment[] along(Vector3f[] points, Vector3f end) {
        int n = points.length - 1;
        Vector3f[] way = new Vector3f[n], right = new Vector3f[n];
        for (int i = 0; i < n; i++) way[i] = new Vector3f(points[i + 1]).sub(points[i]).normalize();
        Vector3f r = Math.abs(way[0].x) < 0.9F ? new Vector3f(1, 0, 0) : new Vector3f(0, 0, 1);
        for (int i = 0; i < n; i++) {
            if (i > 0) new Quaternionf().rotationTo(way[i - 1], way[i]).transform(r);
            r.sub(new Vector3f(way[i]).mul(r.dot(way[i]))).normalize();
            right[i] = new Vector3f(r);
        }
        float twist = 0;
        if (end != null) {
            Vector3f t = way[n - 1], e = new Vector3f(end).sub(new Vector3f(t).mul(end.dot(t))).normalize();
            twist = (float) Mth.atan2(t.dot(new Vector3f(right[n - 1]).cross(e)), right[n - 1].dot(e));
        }
        Segment[] out = new Segment[n];
        for (int i = 0; i < n; i++) {
            Vector3f q = new Quaternionf().rotationAxis(twist * smooth((i + 1F) / n), way[i]).transform(new Vector3f(right[i]));
            out[i] = new Segment(frame(q, way[i]), points[i].distance(points[i + 1]));
        }
        return out;
    }

    /** La longueur au repos d'un morceau de queue de l'hydre. */
    static float tailLength(ZoanModel m, int i) {
        float[] a = m.pivot[m.bone("queue0_" + Math.min(i, TAIL - 2))], b = m.pivot[m.bone("queue0_" + Math.min(i + 1, TAIL - 1))];
        return new Vector3f(b[0] - a[0], b[1] - a[1], b[2] - a[2]).length();
    }

    /** Pose les os d'un tube le long de ces points, en les etirant s'il le faut. */
    private static void tube(Frame f, String name, Vector3f[] points, Vector3f end) {
        ZoanModel m = f.m;
        Segment[] parts = along(points, end);
        for (int i = 0; i < parts.length; i++) {
            int bone = m.bone(name + i);
            if (bone < 0) continue;
            place(f, bone, points[i], parts[i].turn());
            // la longueur au repos : jusqu'a l'os suivant du modele
            int next = m.bone(name + (i + 1)), before = m.bone(name + (i - 1));
            if (next < 0 && end != null) next = m.bone("tete" + name.charAt(3));
            float[] a = m.pivot[next >= 0 ? bone : before], b = m.pivot[next >= 0 ? next : bone];
            float longer = parts[i].length() / new Vector3f(b[0] - a[0], b[1] - a[1], b[2] - a[2]).length();
            float thin = longer > 1 ? 0.45F + 0.55F / Mth.sqrt(longer) : 1;
            f.size[bone] = new float[]{thin, longer, thin};
        }
    }

    private static void place(Frame f, int bone, Vector3f at, Quaternionf turn) {
        float[] o = f.m.pivot[bone];
        f.move[bone][0] = at.x - o[0];
        f.move[bone][1] = at.y - o[1];
        f.move[bone][2] = at.z - o[2];
        f.turn[bone].set(turn);
    }

    private static void hydra(VenomEntity giant, Frame f, float t, Quaternionf facing, Vec3 at, float partialTick) {
        ZoanModel m = f.m;
        Vector3f blown = local(giant.breathOld.lerp(giant.breathGoal, partialTick), at, facing);
        for (int q = 0; q < HEADS; q++) {
            Vector3f root = vec(BASE[q]), first = vec(FIRST[q]);
            Vector3f second = vec(SECOND[q]).add(10 * Mth.sin(t * 0.04F + q * 1.7F), 0, 8 * Mth.sin(t * 0.035F + q));
            Vector3f joint = vec(LAST[q]).add(9 * Mth.sin(t * 0.045F + q * 2.1F), 7 * Mth.sin(t * 0.06F + q * 1.3F), 6 * Mth.sin(t * 0.05F + q));
            float yaw = (float) Math.toRadians(YAW[q] + 6 * Mth.sin(t * 0.037F + q)), pitch = (float) Math.toRadians(-9 + 4 * Mth.sin(t * 0.052F + q * 1.9F));
            Vector3f way = new Vector3f(Mth.sin(yaw) * Mth.cos(pitch), Mth.sin(pitch), -Mth.cos(yaw) * Mth.cos(pitch));
            float jaw = -30 - 7 * Mth.sin(t * 0.09F + q * 2);
            float b = t - giant.armStart[q], s = t - giant.breathStart - q * 1.5F;
            boolean spit = giant.armAct[q] == VenomEntity.SPIT;
            if (b >= 0 && b <= 22 && giant.armAct[q] == VenomEntity.BITE) {
                Vector3f goal = local(giant.armGoal[q], at, facing), aim = new Vector3f(goal).sub(joint).normalize();
                Vector3f back = new Vector3f(joint).sub(new Vector3f(aim).mul(34)).add(0, 30, 0), hit = new Vector3f(goal).sub(new Vector3f(aim).mul(64));
                float k = Mth.clamp((b - 6) / 4, 0, 1), e = b < 14 ? smooth(b / 6) : 1 - smooth((b - 14) / 8);
                joint.lerp(back.lerp(hit, k * k), e);
                way.lerp(aim, Math.min(1, e * 1.2F)).normalize();
                float reach = joint.distance(root);
                Vector3f arch = new Vector3f(joint).sub(new Vector3f(way).mul(50 + 0.22F * reach)).add(0, 26 + 0.10F * reach, 0);
                second.lerp(arch, e * Math.max(k, 0.25F));
                float shut = smooth((b - 9) / 2.5F);
                jaw += b < 14 ? e * (-26 * (1 - shut) + 30 * shut) : 0;
            } else if (spit && b >= 0 && b <= 22 || s >= 0 && s <= VenomEntity.BREATH_TIME) {
                boolean now = spit && b >= 0 && b <= 22;
                float c = now ? b : s, length = now ? 22 : VenomEntity.BREATH_TIME, e = smooth(c / (now ? 5 : 8)) * smooth((length - c) / 8);
                Vector3f goal = now ? local(giant.armGoal[q], at, facing) : blown;
                boolean open = c >= (now ? 6 : 8);
                joint.add(0, 16 * e * (open ? 0.4F : 1), 18 * e * (open ? 0.4F : 1));
                way.lerp(new Vector3f(goal).sub(joint).normalize(), e).normalize();
                jaw += e * (open ? -34 : 14);
            }
            Vector3f right = new Vector3f(way).cross(0, 1, 0).normalize();
            Vector3f[] points = new Vector3f[SEGMENTS + 1];
            for (int i = 0; i <= SEGMENTS; i++) {
                float u = i / (float) SEGMENTS, wave = i == 0 || i == SEGMENTS ? 0 : 5 * Mth.sin(Mth.PI * u) * Mth.sin(t * 0.11F - i * 0.55F + q);
                points[i] = bezier(root, first, second, joint, u).add(wave, 0.6F * wave, 0);
            }
            tube(f, "cou" + q + "_", points, right);
            place(f, m.bone("tete" + q), joint, frame(right, new Vector3f(right).cross(way)));
            f.turn[m.bone("machoire" + q)].set(ZoanModel.euler(jaw, 0, 0));
            if (s > 7 && s < 34) jet(f, new Vector3f(way).mul(72).add(joint).add(0, -6, 0), blown, t, s, q);
        }
        for (int q = 0; q < 2; q++) {
            float side = q == 0 ? 1 : -1, heading = (float) Math.toRadians(-14);
            Vector3f[] points = new Vector3f[TAIL + 1];
            points[0] = new Vector3f(side * 52, 13, 14);
            for (int i = 0; i < TAIL; i++) {
                heading += (float) Math.toRadians(15 + i * 2.6F + 6 * Mth.sin(t * 0.06F - i * 0.5F + q * 2));
                float u = (i + 1F) / TAIL, step = 27 - 1.2F * i;
                float y = (q == 0 ? 22 : 64) * Mth.sin(Mth.PI * Math.min(1, u * 1.12F)) * (u < 0.9F ? 1 : 0.8F) + 10 + 4 * Mth.sin(t * 0.08F - i * 0.6F);
                points[i + 1] = new Vector3f(points[i].x + side * Mth.cos(heading) * step, y, points[i].z - Mth.sin(heading) * step);
            }
            tube(f, "queue" + q + "_", points, null);
        }
        for (int i = 0; i < m.name.length; i++) if (m.name[i].startsWith("flamme")) {
            f.turn[i].mul(ZoanModel.euler(11 * Mth.sin(t * 0.16F + i * 1.3F), 0, 8 * Mth.sin(t * 0.13F + i * 0.9F)));
        }
        fog(f, t, 0);
    }

    /** Le souffle : des boules et des bouffees filent de la gueule a la cible et grossissent en route. */
    private static void jet(Frame f, Vector3f mouth, Vector3f goal, float t, float s, int head) {
        if (f.extra == null) f.extra = VenomBits.bits();
        float first = (s - 7) / 6, last = (s - 27) / 6;
        for (int i = 0; i < 18; i++) {
            float u = (i / 18F + t * 0.075F + head * 0.02F) % 1;
            if (u > first || u < last) continue;
            float wide = 9 * u, a = i * 2.399F + t * 0.25F, x = mouth.x + (goal.x - mouth.x) * u + wide * Mth.cos(a), z = mouth.z + (goal.z - mouth.z) * u + wide * 0.6F * Mth.sin(a * 1.3F);
            float y = mouth.y + (goal.y - mouth.y) * u + wide * Mth.sin(a) + 10 * u * (1 - u);
            if (i % 3 == 0) VenomBits.ball(f.extra, x, y, z, t + i, 0.45F + 0.65F * u);
            else VenomBits.puff(f.extra, i, x, y, z, a * 40, 0.7F + 1.5F * u);
        }
    }
}
