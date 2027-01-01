package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** Un maillage de l'atelier (tools/vege/geolier.py) : des os, leurs facettes, et a la fin de chaque os celles qui luisent ; une seule image. */
final class Sculpture {
    /** lueur : combien de facettes, a la fin, eclairent toutes seules. */
    record Os(int parent, float[] o, float[] places, float[] images, float[] normales, int n, int lueur) {}

    private static final Map<String, Sculpture> TOUT = new HashMap<>();
    private static final Map<String, RenderType> MATIERES = new HashMap<>();
    final Os[] os;

    private Sculpture(Os[] os) { this.os = os; }

    static Sculpture lis(String nom) {
        return TOUT.computeIfAbsent(nom, cle -> {
            try (var in = new DataInputStream(new BufferedInputStream(Sculpture.class.getResourceAsStream("/assets/onepiecemod/maillages/" + nom + ".bin"), 1 << 16))) {
                Os[] os = new Os[in.readByte()];
                for (int i = 0; i < os.length; i++) {
                    int parent = in.readByte();
                    float[] o = {in.readFloat(), in.readFloat(), in.readFloat()};
                    int n = in.readUnsignedShort(), lueur = in.readUnsignedShort();
                    float[] places = new float[n * 12], images = new float[n * 8], normales = new float[n * 3];
                    for (int q = 0; q < n; q++) {
                        for (int v = 0; v < 4; v++) {
                            for (int k = 0; k < 3; k++) places[q * 12 + v * 3 + k] = in.readShort() / 256F;
                            for (int k = 0; k < 2; k++) images[q * 8 + v * 2 + k] = in.readUnsignedShort() / 65535F;
                        }
                        for (int k = 0; k < 3; k++) normales[q * 3 + k] = in.readByte() / 127F;
                    }
                    os[i] = new Os(parent, o, places, images, normales, n, lueur);
                }
                return new Sculpture(os);
            } catch (IOException | NullPointerException e) {
                throw new IllegalStateException("maillages/" + nom + ".bin illisible", e);
            }
        });
    }

    static ResourceLocation image(String nom) { return OnePieceMod.id("textures/entity/" + nom + ".png"); }

    /** L'image de ce nom, avec ses reductions. */
    static RenderType matiere(String nom) {
        return MATIERES.computeIfAbsent(nom, cle -> {
            ResourceLocation image = image(nom);
            Minecraft.getInstance().getTextureManager().register(image, new TextureReduite(image));
            return RenderType.entityCutoutNoCull(image);
        });
    }

    /** Dessine un os a cette place ; n : la normale de l'ecran (vers le ciel : les flancs restent clairs) ; face : on saute ce qui nous tourne le dos. */
    static void dessine(Os o, Matrix4f a, Matrix3f r, Matrix3f n, VertexConsumer out, int light, int overlay, int couleur, boolean face) { dessine(o, a, r, n, out, light, overlay, couleur, face, 0.35F, false); }

    /** ciel : combien chaque facette se tourne vers le haut, pour rester claire ; vif : ce qui luit ne prend aucune ombre. */
    static void dessine(Os o, Matrix4f a, Matrix3f r, Matrix3f n, VertexConsumer out, int light, int overlay, int couleur, boolean face, float ciel, boolean vif) {
        float hx = n.m10() * ciel, hy = n.m11() * ciel, hz = n.m12() * ciel;
        float a0 = a.m00(), a1 = a.m01(), a2 = a.m02(), b0 = a.m10(), b1 = a.m11(), b2 = a.m12(), c0 = a.m20(), c1 = a.m21(), c2 = a.m22(), d0 = a.m30(), d1 = a.m31(), d2 = a.m32();
        float[] v = o.places, u = o.images, w = o.normales;
        for (int q = 0; q < o.n; q++) {
            float x = w[q * 3], y = w[q * 3 + 1], z = w[q * 3 + 2], nx = r.m00() * x + r.m10() * y + r.m20() * z, ny = r.m01() * x + r.m11() * y + r.m21() * z, nz = r.m02() * x + r.m12() * y + r.m22() * z;
            int k = q * 12, lu = q >= o.n - o.lueur ? 0xF000F0 : light;
            float px = a0 * v[k] + b0 * v[k + 1] + c0 * v[k + 2] + d0, py = a1 * v[k] + b1 * v[k + 1] + c1 * v[k + 2] + d1, pz = a2 * v[k] + b2 * v[k + 1] + c2 * v[k + 2] + d2;
            if (face && nx * px + ny * py + nz * pz > 0.004F) continue;
            if (vif && lu == 0xF000F0) nx = ny = nz = 0;
            nx += hx;
            ny += hy;
            nz += hz;
            float l = Mth.invSqrt(nx * nx + ny * ny + nz * nz);
            nx *= l;
            ny *= l;
            nz *= l;
            out.addVertex(px, py, pz, couleur, u[q * 8], u[q * 8 + 1], overlay, lu, nx, ny, nz);
            for (int c = 1; c < 4; c++) {
                k += 3;
                out.addVertex(a0 * v[k] + b0 * v[k + 1] + c0 * v[k + 2] + d0, a1 * v[k] + b1 * v[k + 1] + c1 * v[k + 2] + d1, a2 * v[k] + b2 * v[k + 1] + c2 * v[k + 2] + d2, couleur, u[q * 8 + c * 2], u[q * 8 + c * 2 + 1], overlay, lu, nx, ny, nz);
            }
        }
    }
}
