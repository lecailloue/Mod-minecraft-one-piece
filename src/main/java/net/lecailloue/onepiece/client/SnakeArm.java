package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ShowEntity;
import net.lecailloue.onepiece.SnakeForm;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * Les bras de la Fulgurance elastique : un long tube de cristal a huit pans qui suit tout le chemin du poing, avec un noeud a chaque virage, et
 * au bout un gros poing. Il part de l'epaule du joueur ; un poing de la rafale n'a qu'un bout de bras derriere lui. L'image : tools/fulgur.py.
 */
final class SnakeArm {
    static final ResourceLocation SHEET = OnePieceMod.id("textures/entity/fulgur.png");
    private static final BastionBody HANDS = new BastionBody(new BastionBody.Pose());
    /** Les rayons a l'epaule et au poing, la taille du poing, et la longueur du bout de bras d'un poing de la rafale, en blocs. */
    private static final float THIN = 0.15F, THICK = 0.33F, FIST = 1.6F, TAIL = 5;
    /** Un bras qui rebondit partout : on n'en garde que le dernier bout, tendu depuis l'epaule. */
    private static final float WEB = 130;

    static void draw(ShowEntity show, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean free = (show.aux() & SnakeForm.FREE) != 0, eyes = ZoanShot.eyes(show);
        int side = show.aux() & SnakeForm.LEFT;
        float reach = Mth.lerp(partialTick, show.lengthO, show.length);
        if (show.path.size() < 2 || reach < 0.1F) return;
        Vec3 me = new Vec3(Mth.lerp(partialTick, show.xOld, show.getX()), Mth.lerp(partialTick, show.yOld, show.getY()), Mth.lerp(partialTick, show.zOld, show.getZ()));
        List<Vector3f> line = line(show.path, me, reach, free ? Math.max(0, reach - TAIL) : (show.aux() & SnakeForm.WEB) != 0 ? Math.max(0, reach - WEB) : 0);
        if (line.size() < 2) return;
        AbstractClientPlayer owner = !free && ShowRenderer.owner(show) instanceof AbstractClientPlayer player && SurgeBody.shown(player) ? player : null;
        if (owner != null && eyes) line.set(0, local(corner(owner, side, partialTick), me));
        else if (owner != null) {
            line.set(0, SurgeBody.joint(owner, side, partialTick).add((float) (Mth.lerp(partialTick, owner.xOld, owner.getX()) - me.x), (float) (Mth.lerp(partialTick, owner.yOld, owner.getY()) - me.y),
                    (float) (Mth.lerp(partialTick, owner.zOld, owner.getZ()) - me.z)));
            shoulder(owner, side, line, pose, buffers, light);
        }
        // tout pres des yeux, il commence petit
        float size = left * (eyes ? Mth.clamp(reach / 7, 0.3F, 1) : Mth.clamp(0.45F + reach / 5, 0.45F, 1)) * (free ? 0.72F : 1);
        show(line, side, size, free, free ? 4 : 9, left * (eyes ? 0.5F : 1), show.tickCount + partialTick, pose, buffers, light);
    }

    /** Le poing qu'un simple clic envoie (SurgeBody) : de "root", l'epaule ou le bas de l'image, a "tip", dans le repere courant. */
    static void punch(AbstractClientPlayer owner, int side, Vector3f root, Vector3f tip, float size, boolean eyes, float time, PoseStack pose, MultiBufferSource buffers, int light) {
        List<Vector3f> line = new ArrayList<>(List.of(root, tip));
        if (!eyes) shoulder(owner, side, line, pose, buffers, light);
        show(line, side, size, false, 5, eyes ? 0.5F : 1, time, pose, buffers, light);
    }

    /** Par ses propres yeux, un bras entre par le bas de l'image, du bon cote. */
    static Vec3 corner(AbstractClientPlayer owner, int side, float partialTick) {
        Vec3 look = owner.getViewVector(partialTick), up = owner.getUpVector(partialTick);
        return owner.getEyePosition(partialTick).add(look.scale(0.15)).add(up.scale(-0.5)).add(look.cross(up).scale(side == 0 ? 0.55 : -0.55));
    }

    /** Le bras part de sa vraie epaule (le premier point), avec le haut du bras de son skin ; le cristal commence apres. */
    private static void shoulder(AbstractClientPlayer owner, int side, List<Vector3f> line, PoseStack pose, MultiBufferSource buffers, int light) {
        Vector3f root = line.get(0), way = new Vector3f(line.get(1)).sub(root);
        if (way.lengthSquared() < 0.01F) return;
        way.normalize();
        SurgeBody.sleeve(owner, side, root, way, pose, buffers, light);
        line.set(0, new Vector3f(way).mul(0.19F * owner.getScale()).add(root));
    }

    private static void show(List<Vector3f> line, int side, float size, boolean free, int streaks, float fade, float time, PoseStack pose, MultiBufferSource buffers, int light) {
        PoseStack.Pose at = pose.last();
        paint(line, side, size, free, at, buffers.getBuffer(RenderType.entityCutoutNoCull(SHEET)), light, false);
        if (Glow.shadow()) return;
        paint(line, side, size, free, at, buffers.getBuffer(Glow.veil(SHEET)), Glow.light(), true);
        lines(line, side, streaks, fade, at, buffers.getBuffer(Glow.veil(SurgeFx.SHEET)), time);
    }

    /** Le chemin, par rapport a "me", de "from" a "to" blocs de son debut ; les points d'une meme ligne droite n'en font qu'un. */
    private static List<Vector3f> line(List<Vec3> path, Vec3 me, float to, float from) {
        List<Vector3f> line = new ArrayList<>();
        double done = 0;
        for (int i = 1; i < path.size() && done < to; i++) {
            Vec3 a = path.get(i - 1), b = path.get(i);
            double long_ = a.distanceTo(b), end = done + long_;
            if (end > from && long_ > 1e-4) {
                if (line.isEmpty()) line.add(local(a.lerp(b, Math.max(0, (from - done) / long_)), me));
                Vector3f next = local(a.lerp(b, Math.min(1, (to - done) / long_)), me);
                int n = line.size();
                if (n > 1 && straight(line.get(n - 2), line.get(n - 1), next)) line.set(n - 1, next);
                else line.add(next);
            }
            done = end;
        }
        return line;
    }

    private static Vector3f local(Vec3 p, Vec3 me) { return new Vector3f((float) (p.x - me.x), (float) (p.y - me.y), (float) (p.z - me.z)); }

    private static boolean straight(Vector3f a, Vector3f b, Vector3f c) {
        Vector3f x = new Vector3f(b).sub(a), y = new Vector3f(c).sub(b);
        return x.lengthSquared() < 1e-5F || y.lengthSquared() < 1e-5F || x.normalize().dot(y.normalize()) > 0.995F;
    }

    // ------------------------------------------------------------------ dessiner

    private static void paint(List<Vector3f> line, int side, float size, boolean free, PoseStack.Pose at, VertexConsumer out, int light, boolean edges) {
        float all = 0, done = 0;
        for (int i = 1; i < line.size(); i++) all += line.get(i).distance(line.get(i - 1));
        Vector3f before = null;
        for (int i = 1; i < line.size(); i++) {
            Vector3f a = line.get(i - 1), b = line.get(i), way = new Vector3f(b).sub(a);
            float far = way.length();
            if (far < 1e-3F) continue;
            way.div(far);
            if (before != null) knot(a, before, way, radius(done, all, size, free) * 1.28F, at, out, light, edges);
            int cells = Math.max(1, Math.round(far / 0.9F));
            for (int k = 0; k < cells; k++) {
                float t0 = far * k / cells, t1 = far * (k + 1) / cells;
                tube(new Vector3f(way).mul(t0).add(a), new Vector3f(way).mul(t1).add(a), way, radius(done + t0, all, size, free), radius(done + t1, all, size, free), at, out, light, edges);
            }
            done += far;
            before = way;
        }
        if (before == null) return;
        // le poing : les doigts vers l'avant, la paume vers le sol
        Vector3f tip = line.get(line.size() - 1), up = Math.abs(before.y) > 0.95F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0), z = new Vector3f(before).mul(-before.dot(up)).add(up).normalize(), x = new Vector3f(before).cross(z);
        float k = FIST * size, back = 0.62F * k;
        float[] q = SuppleBody.basis(new float[]{x.x, x.y, x.z}, new float[]{before.x, before.y, before.z}, new float[]{z.x, z.y, z.z});
        float[] o = {(tip.x - before.x * back) * 16, (tip.y - before.y * back) * 16, (tip.z - before.z * back) * 16};
        HANDS.fist(o, q, side, k, edges, 0, false, (p, uv, nx, ny, nz) -> {
            for (int i = 0; i < 4; i++) put(out, at, p[i * 3] / 16, p[i * 3 + 1] / 16, p[i * 3 + 2] / 16, uv[i * 2], uv[i * 2 + 1], nx, ny, nz, light, edges);
        });
    }

    /** Il s'epaissit de l'epaule au poing ; derriere un poing de la rafale, il s'effile. */
    private static float radius(float done, float all, float size, boolean free) {
        float t = all < 0.01F ? 1 : done / all;
        return free ? THICK * size * SuppleBody.smooth(t) : Mth.lerp(SuppleBody.smooth(t), Math.min(THIN, THICK * size), THICK * size);
    }

    private static Vector3f[] axes(Vector3f way) {
        Vector3f u = new Vector3f(way).cross(Math.abs(way.y) > 0.95F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0)).normalize();
        return new Vector3f[]{u, new Vector3f(way).cross(u)};
    }

    /** Un troncon a huit pans, de a vers b ; chaque pan est une facette de cristal. */
    private static void tube(Vector3f a, Vector3f b, Vector3f way, float ra, float rb, PoseStack.Pose at, VertexConsumer out, int light, boolean edges) {
        Vector3f[] axes = axes(way);
        float u0 = 88 / 128F, u1 = 100 / 128F, v0 = edges ? 24 / 64F : 0, v1 = v0 + 12 / 64F;
        for (int i = 0; i < 8; i++) {
            Vector3f p = around(axes, i), q = around(axes, i + 1), n = new Vector3f(p).add(q).normalize();
            put(out, at, b.x + p.x * rb, b.y + p.y * rb, b.z + p.z * rb, u0, v0, n.x, n.y, n.z, light, edges);
            put(out, at, a.x + p.x * ra, a.y + p.y * ra, a.z + p.z * ra, u0, v1, n.x, n.y, n.z, light, edges);
            put(out, at, a.x + q.x * ra, a.y + q.y * ra, a.z + q.z * ra, u1, v1, n.x, n.y, n.z, light, edges);
            put(out, at, b.x + q.x * rb, b.y + q.y * rb, b.z + q.z * rb, u1, v0, n.x, n.y, n.z, light, edges);
        }
    }

    private static Vector3f around(Vector3f[] axes, int i) {
        float a = Mth.PI / 4 * (i + 0.5F);
        return new Vector3f(axes[0]).mul(Mth.cos(a)).add(new Vector3f(axes[1]).mul(Mth.sin(a)));
    }

    /** Un virage : un bloc de cristal pose de travers entre les deux troncons. */
    private static void knot(Vector3f c, Vector3f before, Vector3f after, float r, PoseStack.Pose at, VertexConsumer out, int light, boolean edges) {
        Vector3f z = new Vector3f(before).cross(after), y = new Vector3f(before).add(after);
        if (z.lengthSquared() < 1e-4F || y.lengthSquared() < 1e-4F) return;
        z.normalize();
        y.normalize();
        Vector3f x = new Vector3f(y).cross(z);
        Vector3f[] axes = {x, y, z};
        for (int f = 0; f < 6; f++) {
            Vector3f n = new Vector3f(axes[f / 2]).mul(f % 2 == 0 ? 1 : -1), u = axes[(f / 2 + 1) % 3], v = new Vector3f(n).cross(u);
            float u0 = (64 + f % 2 * 12) / 128F, v0 = (f / 2 % 2 * 12 + (edges ? 24 : 0)) / 64F;
            for (int k = 0; k < 4; k++) {
                // dans le sens contraire des aiguilles d'une montre, vu de dehors
                float s = k == 1 || k == 2 ? 1 : -1, t = k > 1 ? 1 : -1;
                put(out, at, c.x + (n.x + u.x * s + v.x * t) * r, c.y + (n.y + u.y * s + v.y * t) * r, c.z + (n.z + u.z * s + v.z * t) * r, u0 + (s > 0 ? 12 / 128F : 0), v0 + (t > 0 ? 12 / 64F : 0), n.x, n.y, n.z, light, edges);
            }
        }
    }

    /** Des traits blancs qui filent le long du dernier troncon. */
    private static void lines(List<Vector3f> line, int seed, int many, float fade, PoseStack.Pose at, VertexConsumer out, float time) {
        Vector3f tip = line.get(line.size() - 1), way = new Vector3f(tip).sub(line.get(line.size() - 2));
        float far = way.length();
        if (far < 0.5F) return;
        way.div(far);
        Vector3f[] axes = axes(way);
        Vector3f eye = net.minecraft.client.Minecraft.getInstance().getEntityRenderDispatcher().cameraOrientation().transform(new Vector3f(0, 0, 1)), side = new Vector3f(way).cross(eye);
        if (side.lengthSquared() < 1e-3F) return;
        side.normalize(0.026F);
        for (int i = 0; i < many; i++) {
            float a = hash(i * 3.7F + seed * 11), b = hash(i * 9.1F + 2), c = hash(i * 5.3F + 4), run = (time * (0.14F + 0.1F * c) + a) % 1, off = 0.34F + 0.42F * b, turn = i * 2.4F + a;
            float from = Math.min(far, 0.4F + 3.4F * run), to = Math.min(far, from + 0.9F + 1.6F * c);
            Vector3f p = new Vector3f(axes[0]).mul(Mth.cos(turn) * off).add(new Vector3f(axes[1]).mul(Mth.sin(turn) * off)).add(tip), q = new Vector3f(way).mul(-to).add(p);
            p.add(new Vector3f(way).mul(-from));
            int bright = FastColor.ARGB32.color((int) (190 * fade * Math.min(1, run * 5) * (1 - run)), 255, 236, 238), clear = FastColor.ARGB32.color(0, 255, 236, 238);
            streak(out, at, p, side, 1, bright);
            streak(out, at, p, side, -1, bright);
            streak(out, at, q, side, -1, clear);
            streak(out, at, q, side, 1, clear);
        }
    }

    private static void streak(VertexConsumer out, PoseStack.Pose at, Vector3f p, Vector3f side, int sign, int color) {
        out.addVertex(at, p.x + side.x * sign, p.y + side.y * sign, p.z + side.z * sign).setColor(color).setUv(SurgeFx.WHITE_U, SurgeFx.WHITE_V).setOverlay(OverlayTexture.NO_OVERLAY).setLight(Glow.light()).setNormal(at, 0, 1, 0);
    }

    private static float hash(float n) {
        float s = Mth.sin(n * 127.1F + 311.7F) * 43758.547F;
        return s - Mth.floor(s);
    }

    /** Les aretes sont un voile qui brille, le reste est eclaire comme tout le monde. */
    private static void put(VertexConsumer out, PoseStack.Pose at, float x, float y, float z, float u, float v, float nx, float ny, float nz, int light, boolean edges) {
        out.addVertex(at, x, y, z).setColor(edges ? 0xB4FFFFFF : -1).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(at, edges ? 0 : nx, edges ? 1 : ny, edges ? 0 : nz);
    }

    private SnakeArm() {}
}
