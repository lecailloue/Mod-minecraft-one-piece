package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static net.lecailloue.onepiece.client.Mesh.v;

/**
 * Le modele 3D de l'ame : un crane sculpte (orbites creuses, arcades, nez, pommettes), ses deux machoires et ses
 * dents, et le corps de flamme qui l'enveloppe. Le visage regarde vers +z.
 */
final class SoulModel {
    /** La peau du crane, peinte par tools/resources.py avec les memes formules pour les creux. */
    private static final ResourceLocation SKIN = OnePieceMod.id("textures/entity/soul_skull.png");
    private static final int BONE = 0xFFE8FFD6, TOOTH = 0xFFF4FFE8;

    private static final Mesh SKULL = sculpt(64, 96);
    /** La machoire du bas : {x, y, z, demi-hauteur, demi-epaisseur}, d'une joue a l'autre. */
    private static final Mesh JAW = band(new float[][]{{-0.188F, -0.055F, -0.005F, 0.042F, 0.022F},
            {-0.186F, -0.16F, 0.01F, 0.036F, 0.024F}, {-0.165F, -0.245F, 0.06F, 0.046F, 0.027F},
            {-0.125F, -0.283F, 0.15F, 0.040F, 0.027F}, {-0.068F, -0.298F, 0.205F, 0.050F, 0.030F},
            {0, -0.303F, 0.222F, 0.056F, 0.031F}});
    private static final Mesh GUM = band(new float[][]{{-0.140F, -0.150F, 0.060F, 0.030F, 0.022F},
            {-0.122F, -0.168F, 0.135F, 0.032F, 0.024F}, {-0.078F, -0.176F, 0.192F, 0.034F, 0.026F},
            {0, -0.176F, 0.214F, 0.036F, 0.027F}});
    private static final List<Mesh> UPPER_TEETH = new ArrayList<>(), LOWER_TEETH = new ArrayList<>();
    private static final Mesh PUPIL = Mesh.ball(0.021F, 0.021F, 0.021F, 8, 0, 0, false);

    static {
        for (int i = -4; i < 4; i++) {
            float x = (i + 0.5F) * 0.031F;
            float z = 0.232F - 3.2F * x * x;
            // les canines sont un peu plus longues
            UPPER_TEETH.add(tooth(x, -0.196F, z, Math.abs(i + 0.5F) == 2.5F ? -0.064F : -0.050F, 0.0145F));
            LOWER_TEETH.add(tooth(x, -0.262F, z - 0.004F, 0.044F, 0.0138F));
        }
    }

    private static float smooth(float a, float b, float x) {
        float k = Mth.clamp((x - a) / (b - a), 0, 1);
        return k * k * (3 - 2 * k);
    }

    private static float bump(float x, float y, float z, float cx, float cy, float cz, float spread) {
        float dx = x - cx, dy = y - cy, dz = z - cz;
        return (float) Math.exp(-(dx * dx + dy * dy + dz * dz) / spread);
    }

    /** Le point du crane dans la direction (x, y, z). */
    private static Vector3f point(float x, float y, float z) {
        float orbit = 0;
        if (z > 0) {
            for (int side = -1; side <= 1; side += 2) {
                Vector3f centre = v(side * 0.40F, -0.06F, 0.91F).normalize();
                Vector3f right = v(centre.z, 0, -centre.x).normalize();
                Vector3f up = new Vector3f(centre).cross(right);
                Vector3f off = v(x, y, z).sub(centre);
                float a = off.x * right.x + off.z * right.z;
                // penchees : un regard qui menace
                float b = off.dot(up) - side * 0.35F * a;
                float e = Mth.sqrt((a / 0.29F) * (a / 0.29F) + (b / (b > 0 ? 0.19F : 0.25F)) * (b / (b > 0 ? 0.19F : 0.25F)));
                orbit = Math.max(orbit, smooth(1.15F, 0.6F, e));
            }
        }
        float nose = 0;
        if (z > 0) {
            float b = y + 0.40F;
            float half = 0.105F * (0.13F - b) / 0.22F;
            nose = smooth(-0.015F, 0.02F, half - Math.abs(x)) * smooth(-0.10F, -0.06F, b) * smooth(0.13F, 0.09F, b);
            nose *= 1 - 0.6F * smooth(0.02F, 0, Math.abs(x)) * smooth(-0.02F, -0.07F, b);
        }
        float r = 1;
        for (int side = -1; side <= 1; side += 2) {
            r += 0.19F * bump(x, y, z, side * 0.78F, -0.33F, 0.53F, 0.035F);
            r -= 0.09F * bump(x, y, z, side * 0.93F, 0.02F, 0.36F, 0.06F);
            r -= 0.22F * bump(x, y, z, side * 0.56F, -0.66F, 0.50F, 0.05F);
        }
        if (z > 0) {
            float brow = (y - 0.17F - 0.10F * Math.abs(x)) / 0.09F;
            r += 0.085F * (float) Math.exp(-brow * brow - Math.pow(x / 0.62F, 4)) * Math.min(1, z * 2);
            float mouth = (x / 0.34F) * (x / 0.34F) + ((y + 0.68F) / 0.15F) * ((y + 0.68F) / 0.15F);
            r += 0.09F * (float) Math.exp(-mouth);
        }
        float low = Math.max(0, -y);
        float px = x * 0.248F * (1 - 0.40F * (float) Math.pow(low, 1.7)) * r;
        float py = y * (y > 0 ? 0.285F : 0.27F) * r;
        float pz = z * (z > 0 ? 0.28F : 0.305F) * r;
        pz -= 0.115F * orbit + 0.055F * nose;
        // le dessous est plat : la s'accrochent les dents
        if (py < -0.19F) py = -0.19F + (py + 0.19F) * 0.12F;
        return v(px, py, pz);
    }

    private static Mesh sculpt(int rows, int around) {
        Vector3f[][] rings = new Vector3f[rows + 1][around];
        for (int i = 0; i <= rows; i++) {
            float lat = -Mth.HALF_PI + Mth.PI * i / rows;
            for (int k = 0; k < around; k++) {
                float lon = -k * Mth.TWO_PI / around;
                rings[i][k] = point(Mth.cos(lat) * Mth.cos(lon), Mth.sin(lat), Mth.cos(lat) * Mth.sin(lon));
            }
        }
        return Mesh.loft(rings, false, 1, 1);
    }

    /** Un os en arc, donne pour la moitie gauche et le milieu ; l'autre moitie est son reflet. */
    private static Mesh band(float[][] half) {
        int count = half.length * 2 - 1, sides = 14;
        float[][] all = new float[count][];
        for (int i = 0; i < half.length; i++) {
            all[i] = half[i];
            all[count - 1 - i] = new float[]{-half[i][0], half[i][1], half[i][2], half[i][3], half[i][4]};
        }
        // des points intermediaires pour un arc sans angles
        int steps = (count - 1) * 4;
        float[][] fine = new float[steps + 1][5];
        for (int s = 0; s <= steps; s++) {
            float t = s / 4F;
            int i = Math.min(count - 2, (int) t);
            float f = t - i;
            for (int c = 0; c < 5; c++) {
                float a = all[Math.max(0, i - 1)][c], b = all[i][c], d = all[i + 1][c], e = all[Math.min(count - 1, i + 2)][c];
                fine[s][c] = 0.5F * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f * f * f);
            }
        }
        Vector3f[][] rings = new Vector3f[steps + 3][sides];
        for (int s = 0; s <= steps; s++) {
            float[] p = fine[s], before = fine[Math.max(0, s - 1)], after = fine[Math.min(steps, s + 1)];
            Vector3f along = v(after[0] - before[0], after[1] - before[1], after[2] - before[2]).normalize();
            Vector3f up = v(0, 1, 0).sub(new Vector3f(along).mul(along.y)).normalize();
            Vector3f side = new Vector3f(along).cross(up);
            for (int k = 0; k < sides; k++) {
                float angle = k * Mth.TWO_PI / sides;
                rings[s + 1][k] = v(p[0], p[1], p[2]).add(new Vector3f(up).mul(Mth.cos(angle) * p[3]))
                        .add(new Vector3f(side).mul(Mth.sin(angle) * p[4]));
            }
        }
        for (int k = 0; k < sides; k++) {
            rings[0][k] = v(fine[0][0], fine[0][1], fine[0][2]);
            rings[steps + 2][k] = v(fine[steps][0], fine[steps][1], fine[steps][2]);
        }
        return Mesh.loft(rings, false, 1, 1);
    }

    /** Une dent aux bords arrondis, de la gencive vers sa pointe. */
    private static Mesh tooth(float x, float y, float z, float length, float width) {
        float[][] profile = {{0, 0}, {0.02F, 1}, {0.65F, 0.95F}, {0.93F, 0.6F}, {1, 0}};
        int sides = 8;
        Vector3f[][] rings = new Vector3f[profile.length][sides];
        float turn = -Math.signum(length);
        for (int i = 0; i < profile.length; i++) {
            float r = profile[i][1] * width;
            for (int k = 0; k < sides; k++) {
                float a = k * Mth.TWO_PI / sides;
                rings[i][k] = v(x + Mth.cos(a) * r, y + length * profile[i][0], z + turn * Mth.sin(a) * r * 0.8F);
            }
        }
        return Mesh.loft(rings, false, 1, 1);
    }

    /** Le crane entier. "open" ouvre la machoire. */
    static void skull(PoseStack pose, MultiBufferSource buffers, float open) {
        int full = LightTexture.FULL_BRIGHT;
        Shapes.tinted(SKULL, pose, buffers, SKIN, full, 0xFFFFFFFF);
        Shapes.tinted(GUM, pose, buffers, Shapes.PLAIN, full, BONE);
        for (Mesh tooth : UPPER_TEETH) Shapes.tinted(tooth, pose, buffers, Shapes.PLAIN, full, TOOTH);
        pose.pushPose();
        pose.translate(0, -open, 0);
        Shapes.tinted(JAW, pose, buffers, Shapes.PLAIN, full, BONE);
        for (Mesh tooth : LOWER_TEETH) Shapes.tinted(tooth, pose, buffers, Shapes.PLAIN, full, TOOTH);
        pose.popPose();
        // deux lueurs au fond des orbites
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.100F, -0.017F, 0.168F);
            Shapes.tinted(PUPIL, pose, buffers, Shapes.PLAIN, full, 0xFFC8FF8C);
            pose.scale(1.9F, 1.9F, 1.9F);
            Shapes.shine(PUPIL, pose, buffers, 0x705CF07A);
            pose.popPose();
        }
    }

    /** Le corps de flamme, derriere le crane : une goutte qui monte en pointes et s'effile vers le bas. */
    private static Mesh flame(float phase, float scale) {
        float[][] profile = {{0, 0}, {0.14F, 0.04F}, {0.30F, 0.14F}, {0.45F, 0.31F}, {0.56F, 0.34F}, {0.68F, 0.26F},
                {0.80F, 0.15F}, {0.91F, 0.07F}, {1, 0}};
        int rows = 36, around = 72;
        Vector3f[][] rings = new Vector3f[rows + 1][around];
        for (int i = 0; i <= rows; i++) {
            float t = i / (float) rows;
            int seg = 0;
            while (seg < profile.length - 2 && t > profile[seg + 1][0]) seg++;
            float base = Mth.lerp((t - profile[seg][0]) / (profile[seg + 1][0] - profile[seg][0]), profile[seg][1], profile[seg + 1][1]);
            float wild = smooth(0.38F, 0.60F, t) * smooth(1.0F, 0.75F, t);
            for (int k = 0; k < around; k++) {
                float angle = k * Mth.TWO_PI / around;
                float lick = (float) Math.pow(Math.max(0, Mth.sin(5 * angle + 2 * Mth.sin(4 * t + phase) + phase)), 4);
                float r = base * (1 + 0.45F * wild * lick) * (1 + 0.05F * Mth.sin(5 * angle + 9 * t - 2 * phase)) * scale;
                float y = (-0.90F + 1.80F * t + 0.34F * wild * lick) * scale;
                float z = -Mth.sin(angle) * r;
                // aplatie devant : elle ne cache pas le visage
                if (z > 0) z *= 0.12F;
                float x = Mth.cos(angle) * r + 0.13F * Mth.sin(6 * t - phase) * (1 - t)
                        + 0.16F * Mth.sin(5 * t - phase) * smooth(0.6F, 1.0F, t);
                rings[i][k] = v(x, y, z - 0.13F);
            }
        }
        return Mesh.loft(rings, false, 1, 1);
    }

    static void shroud(PoseStack pose, MultiBufferSource buffers, float age) {
        Shapes.shine(flame(age * 0.22F, 1.0F), pose, buffers, 0x8C24C45C);
        Shapes.shine(flame(age * 0.31F + 1.9F, 0.8F), pose, buffers, 0x8C9CFF78);
    }

    private SoulModel() {}
}
