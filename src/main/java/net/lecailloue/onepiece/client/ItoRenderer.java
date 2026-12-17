package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.ItoEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les fils de Doflamingo : de fins rubans roses et blancs, toujours tournes vers la camera. */
public class ItoRenderer extends EntityRenderer<ItoEntity> {
    /** Tous les fils sont roses et blancs : coeur blanc borde de rose, ou coeur rose borde de rose fonce. */
    private static final int SILK = 0xFFFFFFFF, SHADE = 0xFFFF6FB5, PINK = 0xFFFF6FB5, DEEP = 0xFFC92F7C;
    private static final Mesh BEAD = Mesh.ball(0.09F, 0.09F, 0.09F, 6, 0, 0, false);
    private static final Mesh NEEDLE = Mesh.cone(v(0, 0, -0.28F), v(0, 0, 0.28F), 0.028F, 0.003F, 8, false);
    private static final Mesh EYE = Mesh.torus(0.045F, 0.016F, 10, 6);

    public ItoRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 7.3F) * 43758.547F); }

    private static Vector3f to(Vec3 point, Vec3 here) {
        return v((float) (point.x - here.x), (float) (point.y - here.y), (float) (point.z - here.z));
    }

    /** Un ruban le long du chemin, large face a la camera. "back" l'eloigne legerement. */
    private static void ribbon(VertexConsumer consumer, PoseStack.Pose pose, Vector3f[] path, float width, int argb,
                               Vector3f eye, float back) {
        int last = path.length - 1;
        Vector3f[] side = new Vector3f[path.length];
        Vector3f[] at = new Vector3f[path.length];
        for (int i = 0; i <= last; i++) {
            Vector3f along = new Vector3f(path[Math.min(last, i + 1)]).sub(path[Math.max(0, i - 1)]);
            Vector3f view = new Vector3f(path[i]).sub(eye);
            side[i] = along.cross(view, new Vector3f());
            if (side[i].lengthSquared() < 1.0E-10F) side[i].set(1, 0, 0);
            side[i].normalize(width / 2);
            at[i] = view.lengthSquared() < 1.0E-6F ? path[i] : new Vector3f(path[i]).add(view.normalize(back));
        }
        for (int i = 0; i < last; i++) {
            for (Vector3f c : new Vector3f[]{new Vector3f(at[i]).add(side[i]), new Vector3f(at[i]).sub(side[i]),
                    new Vector3f(at[i + 1]).sub(side[i + 1]), new Vector3f(at[i + 1]).add(side[i + 1])}) {
                Shapes.vertex(consumer, pose, c.x, c.y, c.z, argb, 0.5F, 0.5F, LightTexture.FULL_BRIGHT, 0, 1, 0);
            }
        }
    }

    /** Un fil : un coeur clair et un bord plus sombre pour rester visible sur le ciel. */
    static void silk(MultiBufferSource buffers, PoseStack pose, Vector3f[] path, float width, int colour, int shade, Vector3f eye) {
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(Shapes.PLAIN));
        ribbon(consumer, pose.last(), path, width * 2, shade, eye, 0.012F);
        ribbon(consumer, pose.last(), path, width, colour, eye, 0);
    }

    private static void silk(MultiBufferSource buffers, PoseStack pose, Vector3f[] path, float width, Vector3f eye) {
        silk(buffers, pose, path, width, SILK, SHADE, eye);
    }

    /** Un fil sur deux blanc, l'autre rose. */
    private static void silk(MultiBufferSource buffers, PoseStack pose, Vector3f[] path, float width, Vector3f eye, int index) {
        boolean white = index % 2 == 0;
        silk(buffers, pose, path, width, white ? SILK : PINK, white ? SHADE : DEEP, eye);
    }

    private static Vector3f[] line(Vector3f a, Vector3f b, int steps) {
        Vector3f[] path = new Vector3f[steps + 1];
        for (int i = 0; i <= steps; i++) path[i] = new Vector3f(a).lerp(b, i / (float) steps);
        return path;
    }

    /** La main qui tient les fils. */
    static Vec3 hand(Entity owner, float partialTick) {
        Minecraft mc = Minecraft.getInstance();
        float yaw = owner instanceof LivingEntity living ? Mth.rotLerp(partialTick, living.yBodyRotO, living.yBodyRot) : owner.getYRot();
        Vec3 forward = Vec3.directionFromRotation(0, yaw);
        Vec3 right = Vec3.directionFromRotation(0, yaw + 90);
        if (owner == mc.player && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == owner) {
            Vec3 look = owner.getViewVector(partialTick);
            return owner.getEyePosition(partialTick).add(look.scale(0.7)).add(right.scale(0.34)).add(0, -0.28, 0);
        }
        return owner.getPosition(partialTick).add(right.scale(0.36)).add(forward.scale(0.55)).add(0, 1.3, 0);
    }

    @Override
    public void render(ItoEntity string, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = string.tickCount + partialTick;
        Vec3 here = string.getPosition(partialTick);
        Entity owner = string.level().getEntity(string.ownerId());
        Vector3f eye = to(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition(), here);
        Vec3 way = Vec3.directionFromRotation(string.getXRot(), string.getYRot());
        Vector3f forward = v((float) way.x, (float) way.y, (float) way.z);
        pose.pushPose();
        switch (string.kind()) {
            case BULLET -> {
                // cachee tant qu'elle n'est pas partie
                if (string.position().distanceToSqr(string.xo, string.yo, string.zo) < 0.01) break;
                silk(buffers, pose, line(new Vector3f(forward).mul(-1.8F), v(0, 0, 0), 4), 0.05F, eye);
                Shapes.tinted(BEAD, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, SILK);
            }
            case CLAW -> claw(pose, buffers, forward, age, eye);
            case WHIP -> whip(string, pose, buffers, forward, age, eye, partialTick);
            case PARASITE -> {
                Entity puppet = string.level().getEntity(string.aux());
                if (owner != null && puppet != null) parasite(pose, buffers, here, hand(owner, partialTick),
                        puppet, partialTick, age, eye);
            }
            case SEW -> sew(string, pose, buffers, age, eye);
            case CAGE -> cage(string, pose, buffers, age, eye);
            case SWING -> {
                if (owner == null) break;
                Vector3f hand = to(hand(owner, partialTick), here);
                Vector3f anchor = to(string.anchor(), here);
                // le fil part de la main et file vers son attache
                float shot = Mth.clamp(age / 3F, 0, 1);
                Vector3f end = new Vector3f(hand).lerp(anchor, shot);
                silk(buffers, pose, line(hand, end, 24), 0.045F, eye);
                if (shot >= 1) {
                    for (int i = 0; i < 7; i++) {
                        Vector3f ray = v(chance(i) - 0.5F, chance(i + 9) - 0.5F, chance(i + 17) - 0.5F).normalize(0.9F);
                        silk(buffers, pose, line(anchor, ray.add(anchor), 2), 0.03F, eye, i);
                    }
                }
            }
        }
        pose.popPose();
        super.render(string, yaw, partialTick, pose, buffers, light);
    }

    /** Cinq fils courbes balayent de la droite vers la gauche. */
    private static void claw(PoseStack pose, MultiBufferSource buffers, Vector3f forward, float age, Vector3f eye) {
        if (age > ItoEntity.CLAW_SWEEP + 4) return;
        Vector3f side = new Vector3f(forward).cross(0, 1, 0).normalize();
        Vector3f up = new Vector3f(side).cross(forward).normalize();
        float t = Mth.clamp(age / ItoEntity.CLAW_SWEEP, 0, 1);
        float sweep = Mth.lerp(t, 1.0F, -1.0F);
        float reach = ItoEntity.CLAW_REACH * Mth.clamp(age / 3F, 0.2F, 1);
        for (int k = 0; k < 5; k++) {
            Vector3f[] path = new Vector3f[17];
            for (int i = 0; i <= 16; i++) {
                float s = i / 16F;
                float angle = sweep + (1 - s) * (1 - s) * 0.9F;
                float r = reach * s * (1 - (k % 2) * 0.06F);
                path[i] = new Vector3f(forward).mul(Mth.cos(angle) * r).add(new Vector3f(side).mul(Mth.sin(angle) * r))
                        .add(new Vector3f(up).mul((k - 2) * 0.55F * s));
            }
            silk(buffers, pose, path, 0.07F, eye, k);
        }
    }

    /** La lance : trois gros fils tresses, blanc, rose pale et rose vif. */
    private void whip(ItoEntity string, PoseStack pose, MultiBufferSource buffers, Vector3f forward, float age, Vector3f eye,
                      float partialTick) {
        boolean burst = string.aux() == 1;
        float length = burst ? string.value() : Math.min(ItoEntity.WHIP_RANGE, string.value() + partialTick * ItoEntity.WHIP_SPEED);
        if (length < 0.5F) return;
        Vector3f side = new Vector3f(forward).cross(0, 1, 0).normalize();
        Vector3f up = new Vector3f(side).cross(forward).normalize();
        if (!burst) {
            int steps = Math.max(4, Mth.ceil(length * 3));
            for (int k = 0; k < 3; k++) {
                Vector3f[] path = new Vector3f[steps + 1];
                float[] radius = new float[steps + 1];
                for (int i = 0; i <= steps; i++) {
                    float s = length * i / steps;
                    float a = s * 1.7F - age * 0.9F + k * Mth.TWO_PI / 3;
                    float r = 0.17F * Math.min(1, s) * (1 - 0.7F * i / (float) steps);
                    path[i] = new Vector3f(forward).mul(s).add(new Vector3f(side).mul(Mth.cos(a) * r))
                            .add(new Vector3f(up).mul(Mth.sin(a) * r));
                    radius[i] = 0.1F * (1 - 0.85F * (float) Math.pow(i / (float) steps, 6));
                }
                Shapes.tinted(Mesh.tube(path, radius, 8, false), pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT,
                        k == 0 ? SILK : k == 1 ? 0xFFFFB3D9 : PINK);
            }
            pose.pushPose();
            pose.translate(forward.x * length, forward.y * length, forward.z * length);
            GuraRenderer.glowBall(buffers, pose, 0.45F, 0xFFFFE6F2, 0x88FF4FA0);
            pose.popPose();
        } else {
            pose.translate(forward.x * length, forward.y * length, forward.z * length);
            // l'eclatement : des fils roses et blancs dans toutes les directions
            for (int i = 0; i < 26; i++) {
                Vector3f ray = v(chance(i) - 0.5F, chance(i + 31) - 0.5F, chance(i + 57) - 0.5F).normalize(2 + 2.5F * chance(i + 3));
                silk(buffers, pose, line(new Vector3f(ray).mul(0.25F), ray, 3), 0.06F,
                        new Vector3f(eye).sub(new Vector3f(forward).mul(length)), i);
            }
        }
    }

    /** La marionnette : un fil par doigt jusqu'a sa tete, ses mains et ses pieds, et d'autres venus d'en haut. */
    private static void parasite(PoseStack pose, MultiBufferSource buffers, Vec3 here, Vec3 hand, Entity puppet,
                                 float partialTick, float age, Vector3f eye) {
        Vec3 base = puppet.getPosition(partialTick);
        float h = puppet.getBbHeight(), w = puppet.getBbWidth() * 0.6F;
        float yaw = puppet instanceof LivingEntity living ? living.yBodyRot : puppet.getYRot();
        Vec3 right = Vec3.directionFromRotation(0, yaw + 90);
        Vec3[] ends = {base.add(0, h + 0.05, 0), base.add(right.scale(w)).add(0, h * 0.55, 0),
                base.add(right.scale(-w)).add(0, h * 0.55, 0), base.add(right.scale(w * 0.4)).add(0, 0.1, 0),
                base.add(right.scale(-w * 0.4)).add(0, 0.1, 0)};
        Vector3f start = to(hand, here);
        for (int i = 0; i < ends.length; i++) {
            Vector3f from = new Vector3f(start).add((i - 2) * 0.05F, (i % 2) * 0.05F, 0);
            Vector3f end = to(ends[i], here);
            Vector3f bend = new Vector3f(from).add(end).mul(0.5F).add(0, 0.25F + 0.1F * Mth.sin(age * 0.5F + i * 2), 0);
            silk(buffers, pose, Mesh.curve(from, bend, end, 14), 0.022F, eye, i);
            silk(buffers, pose, line(to(ends[i], here), to(ends[i].add((i - 2) * 0.35, 3.5, 0), here), 6), 0.018F, eye, i);
        }
    }

    /** L'aiguille tourne autour du corps en tirant son fil, et les points apparaissent sur la poitrine. */
    private static void sew(ItoEntity string, PoseStack pose, MultiBufferSource buffers, float age, Vector3f eye) {
        int tail = 26;
        Vector3f[] path = new Vector3f[tail];
        for (int i = 0; i < tail; i++) {
            float t = age - (tail - 1 - i) * 0.55F;
            float a = t * 0.55F;
            float r = 0.55F + 0.1F * Mth.sin(t * 0.9F);
            path[i] = v(Mth.cos(a) * r, 1.05F + 0.5F * Mth.sin(t * 0.17F) + 0.12F * Mth.sin(t * 1.3F), Mth.sin(a) * r);
        }
        silk(buffers, pose, path, 0.028F, SILK, PINK, eye);
        Vector3f tip = path[tail - 1];
        Vector3f aim = new Vector3f(tip).sub(path[tail - 2]).normalize();
        pose.pushPose();
        pose.translate(tip.x + aim.x * 0.28F, tip.y + aim.y * 0.28F, tip.z + aim.z * 0.28F);
        pose.mulPose(new org.joml.Quaternionf().rotationTo(new Vector3f(0, 0, 1), aim));
        Shapes.tinted(NEEDLE, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, 0xFFD8E0EC);
        pose.translate(0, 0, -0.3F);
        Shapes.tinted(EYE, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, 0xFF9AA6BC);
        pose.popPose();
        // les points de couture, devant et derriere le torse
        Vec3 way = Vec3.directionFromRotation(0, string.getYRot());
        Vector3f front = v((float) way.x, 0, (float) way.z);
        Vector3f side = v(-front.z, 0, front.x);
        for (int face = -1; face <= 1; face += 2) {
            Vector3f previous = null;
            for (int i = 0; i < Math.min(5, (int) (age / 8) + 1); i++) {
                Vector3f middle = new Vector3f(front).mul(face * 0.17F).add(0, 1.32F - i * 0.13F, 0)
                        .add(new Vector3f(side).mul((i % 2 == 0 ? -0.07F : 0.07F)));
                for (int d = -1; d <= 1; d += 2) {
                    Vector3f a = new Vector3f(middle).add(new Vector3f(side).mul(-0.07F)).add(0, -0.06F * d, 0);
                    Vector3f b = new Vector3f(middle).add(new Vector3f(side).mul(0.07F)).add(0, 0.06F * d, 0);
                    silk(buffers, pose, line(a, b, 1), 0.022F, PINK, DEEP, eye);
                }
                if (previous != null) silk(buffers, pose, line(previous, middle, 1), 0.012F, eye);
                previous = middle;
            }
        }
    }

    /** La cage a oiseaux : des fils qui montent d'un sommet commun et retombent tout autour. */
    private static void cage(ItoEntity string, PoseStack pose, MultiBufferSource buffers, float age, Vector3f eye) {
        float radius = string.value();
        float grow = Mth.clamp(age / ItoEntity.CAGE_GROW, 0, 1);
        int meridians = 36, steps = 20;
        for (int m = 0; m < meridians; m++) {
            float theta = m * Mth.TWO_PI / meridians;
            Vector3f[] path = new Vector3f[steps + 1];
            for (int i = 0; i <= steps; i++) {
                // du sommet vers le sol, puis un peu sous la terre
                float phi = Mth.HALF_PI - (Mth.HALF_PI + 0.08F) * grow * i / steps;
                float shiver = 1 + 0.006F * Mth.sin(age * 0.4F + m * 2.1F + i);
                path[i] = v(Mth.cos(theta) * Mth.cos(phi) * radius * shiver, Mth.sin(phi) * radius,
                        Mth.sin(theta) * Mth.cos(phi) * radius * shiver);
            }
            silk(buffers, pose, path, m % 3 == 0 ? 0.18F : 0.11F, eye, m);
        }
        if (grow < 1) return;
        int level = 0;
        for (float phi : new float[]{0.32F, 0.75F, 1.12F}) {
            Vector3f[] ring = new Vector3f[meridians + 1];
            for (int m = 0; m <= meridians; m++) {
                float theta = m * Mth.TWO_PI / meridians + age * 0.004F;
                float sag = m % 2 == 0 ? 0 : 0.03F;
                ring[m] = v(Mth.cos(theta) * Mth.cos(phi - sag) * radius, Mth.sin(phi - sag) * radius,
                        Mth.sin(theta) * Mth.cos(phi - sag) * radius);
            }
            silk(buffers, pose, ring, 0.06F, eye, ++level);
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(ItoEntity string) { return TextureAtlas.LOCATION_BLOCKS; }
}
