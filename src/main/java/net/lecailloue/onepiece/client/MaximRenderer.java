package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.MaximEntity;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.ElementModels.*;
import static net.lecailloue.onepiece.client.Mesh.v;

/** L'arche d'or volante, 100 blocs de long. Le pont est a la hauteur 0, la proue vers +z. */
public class MaximRenderer extends EntityRenderer<MaximEntity> {
    private static final ResourceLocation GOLD = OnePieceMod.id("textures/entity/gold_hull.png");
    private static final ResourceLocation PLANKS = OnePieceMod.id("textures/entity/gold_deck.png");
    private static final int PALE = 0xFFFFF29C, BRIGHT_GOLD = 0xFFFFDC50, DEEP = 0xFFF2AC24, DARK = 0xFFBC7A14, CLOTH = 0xFFF4F0E0;

    private record Part(Mesh mesh, ResourceLocation texture, int color) {}

    private static final List<Part> SHIP = ship();
    private static final Mesh BLADE = Mesh.leaf(v(0.4F, 0, 0), v(3.5F, 0, 0.9F), v(7, 0, 0.2F), 0.9F, v(0, 1, 0), 0.15F);
    private static final Mesh HUB = Mesh.ball(0.9F, 0.7F, 0.9F, 8, 0, 0, false);
    private static final Mesh OAR = Mesh.leaf(v(0, 0, 0), v(4, -0.6F, 0), v(8, -2.4F, 0), 0.75F, v(0, 1, 0), 0.18F);
    // une aile dressee contre le flanc, qui part vers l'arriere
    private static final Vector3f[] BONE = Mesh.curve(v(0, 0, 0), v(3, 15, -2), v(5, 15, -24), 12);
    private static final Mesh SPAR = Mesh.tube(BONE, Mesh.taper(13, 1.1F, 0.25F), 8, false);
    private static final List<Mesh> FEATHERS = feathers();
    private static final Mesh RING = Mesh.torus(1, 0.07F, 56, 8);
    private static final Mesh BALL = Mesh.ball(1, 1, 1, 12, 0, 0, false);

    public MaximRenderer(EntityRendererProvider.Context context) { super(context); }

    /** Les plumes d'une aile : larges, serrees, de plus en plus longues vers le bout. */
    private static List<Mesh> feathers() {
        List<Mesh> parts = new ArrayList<>();
        for (int i = 2; i <= 12; i++) {
            float length = 5 + i * 0.75F;
            Vector3f root = BONE[i];
            // decalees d'un cheveu l'une de l'autre pour ne pas se confondre
            float x = root.x + i * 0.06F;
            parts.add(Mesh.leaf(v(x, root.y, root.z), v(x + 0.4F, root.y - length * 0.65F, root.z - length * 0.25F),
                    v(x + 0.8F, root.y - length * 0.8F, root.z - length * 0.8F), 1.8F, v(1, 0, 0), 0.15F));
        }
        return parts;
    }

    // ------------------------------------------------------------------ le navire

    /** Une section de la coque : le pont en haut, un flanc arrondi et la quille. */
    private static Vector3f[] section(float z) {
        int around = 28;
        float wide = (float) MaximEntity.halfWidth(z);
        float t = Math.abs(z) / MaximEntity.HALF_LENGTH;
        float depth = 10 - 7.5F * t * t * t;
        Vector3f[] ring = new Vector3f[around];
        for (int k = 0; k < around; k++) {
            float a = k * Mth.TWO_PI / around;
            float c = Mth.cos(a), s = Mth.sin(a);
            if (s >= -0.001F) ring[k] = v(c * wide, -0.02F - 0.25F * (1 - s), z);
            else ring[k] = v(Math.signum(c) * (float) Math.pow(Math.abs(c), 0.7) * wide, s * depth - 0.27F, z);
        }
        return ring;
    }

    private static Vector3f hullPoint(float z, float side, float down) {
        float wide = (float) MaximEntity.halfWidth(z);
        float t = Math.abs(z) / MaximEntity.HALF_LENGTH;
        float depth = 10 - 7.5F * t * t * t;
        float a = down * Mth.HALF_PI;
        return v(side * (float) Math.pow(Mth.cos(a), 0.7) * wide, -Mth.sin(a) * depth - 0.27F, z);
    }

    private static List<Part> ship() {
        List<Part> parts = new ArrayList<>();
        int slices = 48;
        Vector3f[][] rings = new Vector3f[slices + 1][];
        for (int i = 0; i <= slices; i++) rings[i] = section(-MaximEntity.HALF_LENGTH + i * 2F * MaximEntity.HALF_LENGTH / slices);
        parts.add(new Part(Mesh.loft(rings, false, 8, 24), GOLD, BRIGHT_GOLD));
        // le plancher du pont
        Vector3f[][] floor = new Vector3f[slices + 1][2];
        for (int i = 0; i <= slices; i++) {
            float z = -MaximEntity.HALF_LENGTH + i * 2F * MaximEntity.HALF_LENGTH / slices;
            float wide = (float) MaximEntity.halfWidth(z) - 0.2F;
            floor[i][0] = v(-wide, 0.03F, z);
            floor[i][1] = v(wide, 0.03F, z);
        }
        parts.add(new Part(Mesh.loft(floor, true, 6, 30), PLANKS, 0xFFFFFFFF));
        // la poupe fermee
        parts.add(new Part(Mesh.ball((float) MaximEntity.halfWidth(-MaximEntity.HALF_LENGTH), 2, 1.2F, 10, 0, 0, false)
                .moved(0, -1.6F, -MaximEntity.HALF_LENGTH + 0.2F), GOLD, DEEP));
        // les bandes en relief le long des flancs
        float[] downs = {0.02F, 0.3F, 0.62F};
        for (float side : new float[]{-1, 1}) {
            for (int band = 0; band < downs.length; band++) {
                Vector3f[] path = new Vector3f[41];
                float[] radius = new float[41];
                for (int i = 0; i <= 40; i++) {
                    path[i] = hullPoint(-49 + i * 2.45F, side, downs[band]).add(side * 0.12F, 0, 0);
                    radius[i] = band == 0 ? 0.55F : 0.3F;
                }
                parts.add(new Part(Mesh.tube(path, radius, 8, false), GOLD, band == 1 ? DARK : PALE));
            }
            // le bastingage : une lisse qui remonte aux deux bouts, et ses balustres
            Vector3f[] rail = new Vector3f[41];
            float[] thick = new float[41];
            for (int i = 0; i <= 40; i++) {
                float z = -49 + i * 2.45F, t = Math.abs(z) / 50;
                rail[i] = v(side * (float) MaximEntity.halfWidth(z), 1.5F + 4.5F * t * t * t * t, z);
                thick[i] = 0.3F;
                if (i % 2 == 0) {
                    Vector3f foot = v(rail[i].x, 0, z);
                    parts.add(new Part(Mesh.cone(foot, rail[i], 0.28F, 0.18F, 7, false), GOLD, DEEP));
                    parts.add(new Part(Mesh.ball(0.42F, 0.42F, 0.42F, 6, 0, 0, false).moved(rail[i].x, rail[i].y + 0.35F, z), GOLD, PALE));
                }
            }
            parts.add(new Part(Mesh.tube(rail, thick, 8, false), GOLD, PALE));
            // les hublots
            for (int i = 0; i < 13; i++) {
                float z = -36 + i * 6;
                Vector3f at = hullPoint(z, side, 0.45F);
                parts.add(new Part(Mesh.ball(0.35F, 0.95F, 0.95F, 8, 0, 0, false).moved(at.x, at.y, z), GOLD, DARK));
                parts.add(new Part(Mesh.ball(0.45F, 0.55F, 0.55F, 8, 0, 0, false).moved(at.x + side * 0.05F, at.y, z), GOLD, 0xFF9CE0FF));
            }
        }
        // la quille
        Vector3f[] keel = new Vector3f[31];
        float[] keelRadius = new float[31];
        for (int i = 0; i <= 30; i++) {
            float z = -48 + i * 3.2F;
            keel[i] = hullPoint(z, 0, 1);
            keelRadius[i] = 0.7F;
        }
        parts.add(new Part(Mesh.tube(keel, keelRadius, 8, false), GOLD, DARK));
        // la proue : un grand col recourbe termine par une boule, et deux volutes
        parts.add(new Part(Mesh.tube(Mesh.curve(v(0, -3, 45), v(0, 2, 60), v(0, 15, 51), 16), Mesh.taper(17, 2.1F, 0.55F), 10, false),
                GOLD, BRIGHT_GOLD));
        parts.add(new Part(Mesh.ball(1.5F, 1.5F, 1.5F, 10, 0, 0, false).moved(0, 15.6F, 50.6F), GOLD, PALE));
        for (float side : new float[]{-1, 1}) {
            parts.add(new Part(Mesh.horn(v(side * 2, 0, 46), v(side * 8, 3, 51), v(side * 5, 8, 43), 1.1F, 8), GOLD, PALE));
            parts.add(new Part(Mesh.horn(v(side * 8, 0, -46), v(side * 11, 7, -54), v(side * 6, 15, -50), 1.4F, 8), GOLD, PALE));
        }
        // le chateau de poupe : trois etages, des colonnes et un dome
        float[][] floors = {{8, 4.5F, 0}, {6, 4, 4.5F}, {4, 3.5F, 8.5F}};
        for (float[] f : floors) {
            float half = f[0], high = f[1], base = f[2];
            parts.add(new Part(Mesh.tube(new Vector3f[]{v(0, base, -38), v(0, base + high, -38)}, new float[]{half, half * 0.93F}, 8, true),
                    GOLD, BRIGHT_GOLD));
            parts.add(new Part(Mesh.tube(new Vector3f[]{v(0, base + high - 0.3F, -38), v(0, base + high + 0.4F, -38)},
                    new float[]{half * 1.14F, half * 1.14F}, 8, true), GOLD, PALE));
            for (int i = 0; i < 8; i++) {
                float a = (i + 0.5F) * Mth.TWO_PI / 8;
                float x = Mth.cos(a) * half * 1.02F, z = -38 + Mth.sin(a) * half * 1.02F;
                parts.add(new Part(Mesh.cone(v(x, base, z), v(x, base + high, z), 0.35F, 0.35F, 7, false), GOLD, DEEP));
                float b = i * Mth.TWO_PI / 8;
                float wx = Mth.cos(b) * half * 0.9F, wz = -38 + Mth.sin(b) * half * 0.9F;
                parts.add(new Part(Mesh.ball(0.55F, 0.9F, 0.55F, 7, 0, 0, false).moved(wx, base + high * 0.55F, wz), GOLD, 0xFF9CE0FF));
            }
        }
        parts.add(new Part(Mesh.ball(3.2F, 3.4F, 3.2F, 12, 0, 0, false).moved(0, 12.2F, -38), GOLD, PALE));
        parts.add(new Part(Mesh.horn(v(0, 15, -38), v(0, 18, -38), v(0, 22, -38), 0.7F, 8), GOLD, BRIGHT_GOLD));
        // les trois mats, leurs vergues et leurs voiles
        for (float[] mast : new float[][]{{26, 30}, {-18, 34}, {38, 20}}) {
            float z = mast[0], high = mast[1];
            parts.add(new Part(Mesh.cone(v(0, 0, z), v(0, high, z), 0.9F, 0.45F, 10, false), GOLD, DEEP));
            for (float at : new float[]{0.45F, 0.8F}) {
                float span = (at < 0.6F ? 9 : 6) * Math.min(1, high / 30 + 0.2F);
                parts.add(new Part(Mesh.cone(v(-span, high * at, z), v(span, high * at, z), 0.28F, 0.28F, 7, false), GOLD, PALE));
            }
            // une voile gonflee entre les deux vergues
            float low = high * 0.45F, top = high * 0.8F;
            Vector3f[][] sail = new Vector3f[7][9];
            for (int i = 0; i <= 6; i++) {
                float v1 = i / 6F;
                float span = Mth.lerp(v1, 8.6F, 5.8F) * Math.min(1, high / 30 + 0.2F);
                for (int k = 0; k <= 8; k++) {
                    float u = k / 8F * 2 - 1;
                    sail[i][k] = v(u * span, Mth.lerp(v1, low, top), z + 2.6F * (1 - u * u) * Mth.sin(Mth.PI * (0.15F + 0.7F * v1)));
                }
            }
            parts.add(new Part(Mesh.loft(sail, false, 1, 1), Shapes.PLAIN, CLOTH));
            parts.add(new Part(Mesh.ball(0.8F, 0.8F, 0.8F, 8, 0, 0, false).moved(0, high + 0.6F, z), GOLD, PALE));
        }
        // le socle du coeur d'energie et ses quatre pylones
        parts.add(new Part(Mesh.tube(new Vector3f[]{v(0, 0, 4), v(0, 1.4F, 4), v(0, 2.2F, 4)}, new float[]{6, 5.2F, 3}, 12, true),
                GOLD, DEEP));
        for (int i = 0; i < 4; i++) {
            float a = (i + 0.5F) * Mth.HALF_PI;
            Vector3f foot = v(Mth.cos(a) * 7, 0, 4 + Mth.sin(a) * 7);
            Vector3f bend = v(Mth.cos(a) * 9, 11, 4 + Mth.sin(a) * 9);
            Vector3f tip = v(Mth.cos(a) * 3, 15, 4 + Mth.sin(a) * 3);
            parts.add(new Part(Mesh.horn(foot, bend, tip, 0.85F, 8), GOLD, BRIGHT_GOLD));
        }
        return parts;
    }

    @Override
    public void render(MaximEntity ark, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = ark.tickCount + partialTick;
        float energy = ark.energy() / (float) MaximEntity.FULL;
        float fired = ark.firing() > 0 ? age - ark.firing() : -1;
        float appear = Mth.clamp(age / 20, 0.05F, 1);
        if (fired > MaximEntity.BEAM) appear *= Mth.clamp(1 - (fired - MaximEntity.BEAM) / MaximEntity.LEAVE, 0.02F, 1);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-ark.getYRot()));
        pose.scale(appear, appear, appear);
        for (Part part : SHIP) Shapes.gleam(part.mesh(), pose, buffers, part.texture(), light, part.color());
        moving(pose, buffers, age, light);
        core(pose, buffers, age, energy, ark.getId());
        if (fired >= 0) beams(pose, buffers, age, fired, ark.getId());
        pose.popPose();
        super.render(ark, yaw, partialTick, pose, buffers, light);
    }

    /** Les helices, les rames qui battent et les grandes ailes. */
    private static void moving(PoseStack pose, MultiBufferSource buffers, float age, int light) {
        for (float[] at : new float[][]{{0, 32.5F, 26}, {0, 36.5F, -18}, {0, 22.5F, 38}, {-9, 7, -26}, {9, 7, -26}}) {
            pose.pushPose();
            pose.translate(at[0], at[1], at[2]);
            if (at[0] != 0) Shapes.gleam(Mesh.cone(v(0, -7, 0), v(0, 0, 0), 0.4F, 0.4F, 7, false), pose, buffers, GOLD, light, DEEP);
            pose.mulPose(Axis.YP.rotationDegrees(age * 34 + at[2] * 3));
            Shapes.gleam(HUB, pose, buffers, GOLD, light, PALE);
            for (int i = 0; i < 4; i++) {
                Shapes.gleam(BLADE, pose, buffers, GOLD, light, BRIGHT_GOLD);
                pose.mulPose(Axis.YP.rotationDegrees(90));
            }
            pose.popPose();
        }
        for (int side = -1; side <= 1; side += 2) {
            for (int i = 0; i < 11; i++) {
                float z = -30 + i * 6;
                pose.pushPose();
                pose.translate(side * ((float) MaximEntity.halfWidth(z) - 0.8F), -5, z);
                if (side < 0) pose.mulPose(Axis.YP.rotationDegrees(180));
                pose.mulPose(Axis.ZP.rotationDegrees(Mth.sin(age * 0.18F - i * 0.5F) * 16));
                pose.mulPose(Axis.YP.rotationDegrees(Mth.cos(age * 0.18F - i * 0.5F) * 18 * side));
                Shapes.gleam(OAR, pose, buffers, GOLD, light, DEEP);
                pose.popPose();
            }
            // une grande aile de plumes de chaque cote
            pose.pushPose();
            pose.translate(side * 11.8F, -1, 10);
            if (side < 0) pose.scale(-1, 1, 1);
            pose.mulPose(Axis.ZP.rotationDegrees(-6 - Mth.sin(age * 0.07F) * 8));
            Shapes.gleam(SPAR, pose, buffers, GOLD, light, PALE);
            for (int i = 0; i < FEATHERS.size(); i++) {
                Shapes.gleam(FEATHERS.get(i), pose, buffers, Shapes.PLAIN, light, i % 2 == 0 ? 0xFFFFF6D0 : 0xFFF8D870);
            }
            pose.popPose();
        }
    }

    /** Le coeur d'energie : il grossit et crepite a mesure qu'on le charge. */
    private static void core(PoseStack pose, MultiBufferSource buffers, float age, float energy, int id) {
        int seed = id * 31 + (int) (age / 2) * 101;
        float size = 1.8F + 2.2F * energy + 0.15F * Mth.sin(age * 0.3F);
        pose.pushPose();
        pose.translate(0, MaximEntity.CORE_HEIGHT, 4);
        orb(pose, buffers, 0, 0, 0, size * 0.55F, fade(0xFFFFFFFF, 0.5F + energy * 0.5F));
        orb(pose, buffers, 0, 0, 0, size * 0.8F, 0x9090E0FF);
        orb(pose, buffers, 0, 0, 0, size, 0x503878FF);
        for (int i = 0; i < 3; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(i * 60 + age * (3 + 6 * energy)));
            pose.mulPose(Axis.XP.rotationDegrees(25 + i * 60 + age * (2 + 4 * energy)));
            float s = 5 + i * 0.8F;
            pose.scale(s, s, s);
            Shapes.gleam(RING, pose, buffers, GOLD, LightTexture.FULL_BRIGHT, i == 1 ? PALE : BRIGHT_GOLD);
            pose.popPose();
        }
        int arcs = 2 + (int) (energy * 12);
        for (int i = 0; i < arcs; i++) {
            Vector3f to = around(i, arcs).rotateY(age * 0.09F).mul(size + 2 + 5 * energy);
            GoroRenderer.lightning(pose, buffers, v(0, 0, 0), to, 0.08F + 0.12F * energy, seed + i * 97, 1.1F, 0.6F + 0.4F * energy);
        }
        pose.popPose();
    }

    /** La decharge : des colonnes de foudre sous toute la coque et sur le pont. */
    private static void beams(PoseStack pose, MultiBufferSource buffers, float age, float fired, int id) {
        if (fired > MaximEntity.BEAM) return;
        float power = Mth.clamp(fired / 4, 0, 1) * Mth.clamp((MaximEntity.BEAM - fired) / 12, 0, 1);
        int seed = id * 31 + (int) (age / 2) * 101;
        for (int i = 0; i < 9; i++) {
            float z = -40 + i * 10;
            for (int side = -1; side <= 1; side++) {
                float x = side * (float) MaximEntity.halfWidth(z) * 0.65F;
                pose.pushPose();
                pose.translate(x, -62, z);
                float wide = (1.6F + 0.5F * Mth.sin(age * 1.7F + i + side)) * power;
                pose.scale(wide, 58, wide);
                Shapes.bright(COLUMN, pose, buffers, fade(0x702070FF, power));
                pose.scale(0.45F, 1, 0.45F);
                Shapes.bright(COLUMN, pose, buffers, fade(0xE0E0F8FF, power));
                pose.popPose();
                if ((i + side + (seed & 3)) % 3 == 0) {
                    GoroRenderer.lightning(pose, buffers, v(x, -3, z), v(x + (hash(seed + i) - 0.5F) * 10, -40,
                            z + (hash(seed + i + side) - 0.5F) * 10), 0.3F, seed + i * 13 + side, 2.5F, power);
                    GoroRenderer.lightning(pose, buffers, v(0, MaximEntity.CORE_HEIGHT, 4), v(x, 0.3F, z), 0.22F,
                            seed + i * 29 + side, 1.8F, power);
                }
            }
        }
        orb(pose, buffers, 0, MaximEntity.CORE_HEIGHT, 4, 7 + 14 * Mth.clamp(fired / 20, 0, 1), fade(0x60D0F4FF, power));
    }

    @Override
    public ResourceLocation getTextureLocation(MaximEntity ark) { return Shapes.PLAIN; }
}
