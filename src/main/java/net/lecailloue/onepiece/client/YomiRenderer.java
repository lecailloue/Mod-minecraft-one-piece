package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.YomiEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.UUID;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Les flammes d'ame vert pale, le crane, les notes de musique et le corps laisse derriere soi. */
public class YomiRenderer extends EntityRenderer<YomiEntity> {
    private static final int BONE = 0xFFE6FFD2, HOLLOW = 0xFF123D1E;
    private static final int CORE = 0xF0EEFFDC, MIDDLE = 0xB49CFF78, OUTER = 0x803CDC62;

    private static final Mesh CRANIUM = Mesh.ball(0.26F, 0.23F, 0.27F, 12, 0, 0, false).moved(0, 0.06F, -0.02F);
    private static final Mesh CHEEKS = Mesh.ball(0.19F, 0.12F, 0.16F, 10, 0, 0, false).moved(0, -0.07F, 0.09F);
    private static final Mesh SOCKET_LEFT = Mesh.ball(0.085F, 0.072F, 0.05F, 8, 0, 0, false).moved(0.1F, 0.02F, 0.235F);
    private static final Mesh SOCKET_RIGHT = Mesh.ball(0.085F, 0.072F, 0.05F, 8, 0, 0, false).moved(-0.1F, 0.02F, 0.235F);
    private static final Mesh NOSE = Mesh.cone(v(0, -0.045F, 0.26F), v(0, -0.11F, 0.262F), 0.004F, 0.034F, 6, false);
    private static final Mesh JAW = Mesh.tube(new Vector3f[]{v(-0.17F, -0.09F, 0.02F), v(-0.15F, -0.22F, 0.09F), v(-0.09F, -0.27F, 0.19F),
            v(0, -0.285F, 0.22F), v(0.09F, -0.27F, 0.19F), v(0.15F, -0.22F, 0.09F), v(0.17F, -0.09F, 0.02F)},
            new float[]{0.035F, 0.04F, 0.042F, 0.045F, 0.042F, 0.04F, 0.035F}, 8, false);
    private static final Mesh TOOTH_DOWN = Mesh.cone(v(0, 0, 0), v(0, -0.055F, 0), 0.016F, 0.011F, 6, false);
    private static final Mesh TOOTH_UP = Mesh.cone(v(0, 0, 0), v(0, 0.05F, 0), 0.015F, 0.01F, 6, false);
    private static final Mesh NOTE_HEAD = Mesh.ball(0.12F, 0.085F, 0.07F, 8, 0, 0, false);
    private static final Mesh NOTE_STEM = Mesh.cone(v(0.105F, 0.02F, 0), v(0.105F, 0.46F, 0), 0.018F, 0.018F, 6, false);
    private static final Mesh NOTE_FLAG = Mesh.horn(v(0.105F, 0.46F, 0), v(0.3F, 0.38F, 0), v(0.24F, 0.18F, 0), 0.04F, 6);

    private final HumanoidModel<LivingEntity> bones;
    private final PlayerModel<LivingEntity> wide, slim;

    public YomiRenderer(EntityRendererProvider.Context context) {
        super(context);
        bones = new HumanoidModel<>(context.bakeLayer(ModelLayers.SKELETON));
        wide = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER), false);
        slim = new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 3.1F) * 43758.547F); }

    /** Une langue de feu : fine au depart, renflee, puis pointue, qui ondule. */
    private static void flame(PoseStack pose, MultiBufferSource buffers, Vector3f from, Vector3f to, float width, float phase, int argb) {
        Vector3f along = new Vector3f(to).sub(from);
        float length = along.length();
        if (length < 0.02F) return;
        Vector3f side = Math.abs(along.y) > 0.8F * length ? v(1, 0, 0) : v(0, 1, 0);
        side.sub(new Vector3f(along).mul(side.dot(along) / along.lengthSquared())).normalize();
        Vector3f other = new Vector3f(along).cross(side).normalize();
        int points = 11;
        Vector3f[] path = new Vector3f[points];
        float[] radius = new float[points];
        for (int i = 0; i < points; i++) {
            float t = i / (float) (points - 1);
            float wave = 0.13F * length * t;
            path[i] = new Vector3f(from).lerp(to, t)
                    .add(new Vector3f(side).mul(Mth.sin(t * 7 - phase) * wave))
                    .add(new Vector3f(other).mul(Mth.cos(t * 5.3F - phase * 1.3F) * wave * 0.6F));
            radius[i] = width * (t < 0.25F ? 0.45F + t * 2.2F : (1 - t) / 0.75F);
        }
        Shapes.shine(Mesh.tube(path, radius, 7, false), pose, buffers, argb);
    }

    /** Le crane, de face vers +z. "open" ouvre la machoire. */
    private static void skull(PoseStack pose, MultiBufferSource buffers, float open) {
        Shapes.tinted(CRANIUM, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, BONE);
        Shapes.tinted(CHEEKS, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, BONE);
        for (Mesh hollow : new Mesh[]{SOCKET_LEFT, SOCKET_RIGHT, NOSE}) {
            Shapes.tinted(hollow, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, HOLLOW);
        }
        for (int i = -3; i <= 3; i++) {
            pose.pushPose();
            pose.translate(i * 0.036F, -0.155F, 0.235F - Math.abs(i) * 0.01F);
            Shapes.tinted(TOOTH_DOWN, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, BONE);
            pose.popPose();
        }
        pose.pushPose();
        pose.translate(0, -open, 0);
        Shapes.tinted(JAW, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, BONE);
        for (int i = -2; i <= 2; i++) {
            pose.pushPose();
            pose.translate(i * 0.038F, -0.265F, 0.215F - Math.abs(i) * 0.01F);
            Shapes.tinted(TOOTH_UP, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, BONE);
            pose.popPose();
        }
        pose.popPose();
    }

    @Override
    public void render(YomiEntity soul, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = soul.tickCount + partialTick;
        Vec3 here = soul.getPosition(partialTick);
        pose.pushPose();
        switch (soul.kind()) {
            case HITODAMA -> hitodama(soul, pose, buffers, age);
            case SLASH -> slash(soul, pose, buffers, age);
            case LULLABY -> lullaby(pose, buffers, age);
            case PARADE -> parade(soul, here, pose, buffers, age);
            case GHOST -> ghost(soul, here, partialTick, pose, buffers, age);
            case BODY -> body(soul, pose, buffers, light);
            case REVIVE -> revive(soul, pose, buffers, age);
        }
        pose.popPose();
        super.render(soul, yaw, partialTick, pose, buffers, light);
    }

    private static void hitodama(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        Vec3 way = Vec3.directionFromRotation(soul.getXRot(), soul.getYRot());
        Vector3f back = v((float) -way.x, (float) -way.y, (float) -way.z);
        pose.translate(0, 0.4F, 0);
        for (int i = 0; i < 4; i++) {
            float a = i * Mth.HALF_PI + age * 0.3F;
            Vector3f spread = v(Mth.cos(a) * 0.14F, Mth.sin(a) * 0.14F + 0.12F, 0);
            Vector3f tail = new Vector3f(back).mul(0.8F + 0.25F * Mth.sin(age * 0.7F + i)).add(spread).add(0, 0.3F, 0);
            flame(pose, buffers, new Vector3f(spread).mul(0.3F), tail, i == 0 ? 0.2F : 0.13F,
                    age * 0.9F + i * 2, i == 0 ? MIDDLE : OUTER);
        }
        GuraRenderer.glowBall(buffers, pose, 0.19F, CORE, 0x885CF07A);
    }

    /** Une trainee glacee, puis les coupures qui eclatent d'un coup. */
    private static void slash(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        Vec3 way = Vec3.directionFromRotation(0, soul.getYRot());
        Vector3f forward = v((float) way.x, 0, (float) way.z);
        Vector3f side = v(-forward.z, 0, forward.x);
        float reach = soul.value();
        float fade = Mth.clamp(1 - age / (YomiEntity.SLASH_DELAY + 10), 0, 1);
        if (reach > 0.5F && fade > 0) {
            var glow = Shapes.glow(buffers);
            for (int i = 0; i < 4; i++) {
                Vector3f off = new Vector3f(side).mul((chance(i) - 0.5F) * 1.1F).add(0, (chance(i + 8) - 0.5F) * 0.8F, 0);
                Vector3f from = new Vector3f(off).add(new Vector3f(forward).mul(chance(i + 3) * 1.5F));
                Vector3f to = new Vector3f(forward).mul(reach * (0.75F + 0.25F * chance(i + 5))).add(off);
                Shapes.stroke(glow, pose.last(), from, to, (i == 0 ? 0.34F : 0.1F) * fade, i == 0 ? 0xE0E4FBFF : 0xC078D2FF);
            }
        }
        float cut = age - YomiEntity.SLASH_DELAY;
        if (cut >= 0 && cut < 10) {
            var glow = Shapes.glow(buffers);
            float size = 1.3F * Mth.clamp(cut / 2 + 0.4F, 0, 1);
            float width = 0.3F * (1 - cut / 10);
            for (int i = 0; i < 3; i++) {
                Vector3f middle = new Vector3f(forward).mul(Math.max(0.8F, reach * (0.35F + i * 0.32F)));
                for (int d = -1; d <= 1; d += 2) {
                    Vector3f arm = new Vector3f(side).mul(size).add(0, size * d, 0);
                    Shapes.stroke(glow, pose.last(), new Vector3f(middle).sub(arm), new Vector3f(middle).add(arm), width, 0xF0DDF8FF);
                }
            }
        }
    }

    private static void note(PoseStack pose, MultiBufferSource buffers, int argb) {
        pose.pushPose();
        pose.mulPose(Axis.ZP.rotationDegrees(18));
        Shapes.tinted(NOTE_HEAD, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, argb);
        pose.popPose();
        Shapes.tinted(NOTE_STEM, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, argb);
        Shapes.tinted(NOTE_FLAG, pose, buffers, Shapes.PLAIN, LightTexture.FULL_BRIGHT, argb);
    }

    /** Des notes qui s'eloignent en tournant. */
    private void lullaby(PoseStack pose, MultiBufferSource buffers, float age) {
        float facing = 180 - entityRenderDispatcher.camera.getYRot();
        for (int i = 0; i < 18; i++) {
            float born = i * 3.2F;
            float t = (age - born) / 45F;
            if (t <= 0 || t >= 1) continue;
            float angle = i * 2.4F + age * 0.04F;
            float r = 0.8F + t * 7.5F;
            pose.pushPose();
            pose.translate(Mth.cos(angle) * r, 1.0F + 0.5F * Mth.sin(age * 0.2F + i) + t * 1.2F, Mth.sin(angle) * r);
            pose.mulPose(Axis.YP.rotationDegrees(facing));
            float size = 1.3F * Math.min(1, t * 6) * Math.min(1, (1 - t) * 4);
            pose.scale(size, size, size);
            note(pose, buffers, i % 3 == 0 ? 0xFFF4FFF0 : i % 3 == 1 ? 0xFF5BE07A : 0xFF2FBF8A);
            pose.popPose();
        }
    }

    /** L'ame geante : un crane hurlant, deux longs bras et un brasier vert. */
    private static void parade(YomiEntity soul, Vec3 here, PoseStack pose, MultiBufferSource buffers, float age) {
        Vec3 way = Vec3.directionFromRotation(0, soul.getYRot());
        // elle se dresse devant son maitre et regarde celui qui la voit
        pose.translate(way.x * 6, 0, way.z * 6);
        Vec3 camera = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        float toViewer = (float) Mth.atan2(camera.x - (here.x + way.x * 6), camera.z - (here.z + way.z * 6));
        pose.mulPose(Axis.YP.rotation(toViewer));
        float grow = Mth.clamp(age / 15F, 0, 1);
        grow = grow * grow * (3 - 2 * grow);
        float leave = Mth.clamp((YomiEntity.PARADE_TIME - age) / 10F, 0, 1);
        float size = (0.25F + 0.75F * grow) * leave;
        pose.scale(size, size, size);
        // le corps : des flammes qui montent jusqu'au crane
        for (int i = 0; i < 16; i++) {
            float a = i * 2.4F;
            float r = 0.3F + 1.1F * chance(i);
            Vector3f from = v(Mth.cos(a) * r, 0.1F, Mth.sin(a) * r * 0.5F - 0.5F);
            Vector3f to = v(Mth.cos(a) * r * 0.7F, 2.8F + 2.2F * chance(i + 20), -0.6F);
            flame(pose, buffers, from, to, 0.4F, age * 0.5F + i, i % 4 == 0 ? MIDDLE : OUTER);
        }
        // derriere le crane, de grandes pointes de feu
        for (int i = 0; i < 11; i++) {
            float x = (i - 5) * 0.34F;
            float lift = 2.0F - Math.abs(i - 5) * 0.12F + 0.9F * chance(i + 40);
            Vector3f from = v(x * 0.8F, 4.6F - Math.abs(i - 5) * 0.16F, -0.8F);
            Vector3f to = v(x * 2.1F, 5.0F + lift, -1.0F);
            flame(pose, buffers, from, to, 0.34F, age * 0.6F + i * 1.7F, i % 2 == 0 ? MIDDLE : OUTER);
        }
        for (int hand = -1; hand <= 1; hand += 2) {
            float sway = 0.3F * Mth.sin(age * 0.15F + hand);
            Vector3f shoulder = v(hand * 0.8F, 3.4F, -0.5F);
            Vector3f elbow = v(hand * 3.0F, 3.1F + sway, -0.2F);
            Vector3f wrist = v(hand * 4.2F, 4.9F - sway, 0.6F);
            Vector3f[] path = Mesh.curve(shoulder, elbow, wrist, 14);
            Shapes.shine(Mesh.tube(path, Mesh.taper(path.length, 0.42F, 0.2F), 9, false), pose, buffers, MIDDLE);
            Shapes.shine(Mesh.tube(path, Mesh.taper(path.length, 0.2F, 0.1F), 8, false), pose, buffers, CORE);
            for (int f = 0; f < 4; f++) {
                float spread = (f - 1.5F) * 0.5F;
                Vector3f knuckle = new Vector3f(wrist).add(hand * (0.55F - Math.abs(spread) * 0.2F), 0.45F + spread * 0.7F, 0.25F);
                Vector3f tip = new Vector3f(knuckle).add(hand * 0.45F, spread * 0.5F - 0.5F, 0.55F);
                Shapes.shine(Mesh.horn(wrist, knuckle, tip, 0.14F, 7), pose, buffers, 0xE0B8FF96);
            }
            for (int i = 0; i < 6; i++) {
                Vector3f from = path[2 + i * 2];
                Vector3f to = new Vector3f(from).add(hand * 0.3F, 0.9F + 0.6F * chance(i + 60), -0.2F);
                flame(pose, buffers, from, to, 0.2F, age * 0.7F + i, OUTER);
            }
        }
        pose.translate(0, 4.2F, 0);
        pose.scale(4.6F, 4.6F, 4.6F);
        skull(pose, buffers, 0.09F + 0.035F * Mth.sin(age * 0.5F));
    }

    /** L'ame sortie : le crane dans son nuage, relie au corps par un long filet. */
    private static void ghost(YomiEntity soul, Vec3 here, float partialTick, PoseStack pose, MultiBufferSource buffers, float age) {
        Minecraft mc = Minecraft.getInstance();
        boolean inside = mc.player != null && soul.ownerId() == mc.player.getId() && mc.options.getCameraType().isFirstPerson()
                && mc.getCameraEntity() == mc.player;
        Vec3 at = inside ? mc.player.getPosition(partialTick) : here;
        pose.translate(at.x - here.x, at.y - here.y, at.z - here.z);
        Vector3f anchor = v((float) (soul.anchor().x - at.x), (float) (soul.anchor().y + 0.3 - at.y), (float) (soul.anchor().z - at.z));
        Vector3f neck = v(0, inside ? 0.6F : 1.1F, 0);
        Vector3f along = new Vector3f(neck).sub(anchor);
        float length = along.length();
        if (length > 0.6F) {
            Vector3f side = new Vector3f(along).cross(0, 1, 0);
            if (side.lengthSquared() < 1.0E-4F) side.set(1, 0, 0);
            side.normalize();
            // vu de l'interieur, le filet s'arrete avant les yeux
            float end = inside ? Math.max(0, 1 - 1.6F / length) : 1;
            int steps = Mth.clamp((int) (length * 5), 8, 120);
            Vector3f[] path = new Vector3f[steps + 1];
            float[] radius = new float[steps + 1];
            for (int i = 0; i <= steps; i++) {
                float t = end * i / steps;
                float wave = 0.35F * Mth.sin(Mth.PI * t) * Math.min(1, length / 3);
                path[i] = new Vector3f(anchor).lerp(neck, t)
                        .add(new Vector3f(side).mul(Mth.sin(t * length * 2.2F - age * 0.25F) * wave))
                        .add(0, Mth.cos(t * length * 1.7F - age * 0.2F) * wave * 0.5F, 0);
                radius[i] = 0.05F + 0.11F * t * t;
            }
            if (end > 0) Shapes.shine(Mesh.tube(path, radius, 8, false), pose, buffers, MIDDLE);
        }
        if (inside) return;
        pose.translate(0, 1.55F, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-soul.getYRot()));
        pose.translate(0, 0.06F * Mth.sin(age * 0.15F), 0);
        pose.pushPose();
        pose.scale(1.5F, 1.5F, 1.5F);
        skull(pose, buffers, 0.02F + 0.015F * Mth.sin(age * 0.3F));
        pose.popPose();
        for (int i = 0; i < 12; i++) {
            float a = i * Mth.TWO_PI / 12;
            Vector3f from = v(Mth.cos(a) * 0.35F, Mth.sin(a) * 0.32F - 0.05F, -0.2F);
            Vector3f to = v(Mth.cos(a) * 0.68F, Mth.sin(a) * 0.55F + 0.25F, -0.35F);
            flame(pose, buffers, from, to, 0.14F, age * 0.4F + i * 1.9F, i % 2 == 0 ? MIDDLE : OUTER);
        }
        pose.translate(0, 0, -0.15F);
        GuraRenderer.glowBall(buffers, pose, 0.34F, 0x605CF07A, 0x3040DC64);
    }

    /** Le corps reste allonge la ou l'ame l'a quitte. */
    private void body(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.mulPose(Axis.YP.rotationDegrees(180 - soul.getYRot()));
        pose.translate(0, 0.14F, -0.9F);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        pose.scale(-0.9375F, -0.9375F, 0.9375F);
        pose.translate(0, -1.501F, 0);
        HumanoidModel<LivingEntity> model;
        ResourceLocation texture;
        if (ClientState.has(soul.ownerId(), ClientState.SKELETON)) {
            model = bones;
            texture = SkeletonBody.TEXTURE;
        } else {
            UUID who = soul.who();
            var connection = Minecraft.getInstance().getConnection();
            PlayerInfo info = who == null || connection == null ? null : connection.getPlayerInfo(who);
            PlayerSkin skin = info != null ? info.getSkin() : DefaultPlayerSkin.get(who == null ? new UUID(0, 0) : who);
            model = skin.model() == PlayerSkin.Model.SLIM ? slim : wide;
            texture = skin.texture();
        }
        model.young = false;
        model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityTranslucent(texture)), light, OverlayTexture.NO_OVERLAY);
    }

    /** L'ame revient : un tourbillon de flammes et le crane qui s'eleve. */
    private static void revive(YomiEntity soul, PoseStack pose, MultiBufferSource buffers, float age) {
        float t = Mth.clamp(age / YomiEntity.REVIVE_TIME, 0, 1);
        float fade = Math.min(1, (1 - t) * 3);
        if (fade <= 0) return;
        for (int i = 0; i < 14; i++) {
            float a = i * Mth.TWO_PI / 14 + age * 0.18F;
            float r = 0.85F - 0.3F * t;
            Vector3f from = v(Mth.cos(a) * r, 0.05F, Mth.sin(a) * r);
            Vector3f to = v(Mth.cos(a + 0.7F) * r * 0.7F, (1.6F + 1.6F * chance(i)) * fade, Mth.sin(a + 0.7F) * r * 0.7F);
            flame(pose, buffers, from, to, 0.22F, age * 0.6F + i, i % 3 == 0 ? MIDDLE : OUTER);
        }
        Entity owner = soul.level().getEntity(soul.ownerId());
        pose.translate(0, 2.3F + t * 1.6F, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-(owner instanceof LivingEntity living ? living.yBodyRot : soul.getYRot()) + age * 9));
        float size = 1.6F * fade;
        pose.scale(size, size, size);
        skull(pose, buffers, 0.05F);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(YomiEntity soul) { return TextureAtlas.LOCATION_BLOCKS; }
}
