package net.lecailloue.onepiece.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Nature;
import net.lecailloue.onepiece.world.Nature.Branche;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.ChunkRenderTypeSet;
import net.neoforged.neoforge.client.RenderTypeGroup;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import net.neoforged.neoforge.client.model.IDynamicBakedModel;
import net.neoforged.neoforge.client.model.IModelBuilder;
import net.neoforged.neoforge.client.model.data.ModelData;
import net.neoforged.neoforge.client.model.data.ModelProperty;
import net.neoforged.neoforge.client.model.geometry.IGeometryBakingContext;
import net.neoforged.neoforge.client.model.geometry.IGeometryLoader;
import net.neoforged.neoforge.client.model.geometry.IUnbakedGeometry;
import net.neoforged.neoforge.client.model.pipeline.QuadBakingVertexConsumer;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * Le dessin des plantes d'Elyshimasi. Deux sortes de modeles :
 * « maille », des facettes sculptees d'avance par tools/vege (fleurs, bouquets, fougeres, rochers) ;
 * « branche », un bois rond calcule sur place, qui relie en courbe chaque case a sa voisine (la meme geometrie que tools/vege/vege.cpp).
 */
public final class Vegetation {
    private static final int TEINTE = 1, LUEUR = 2, DOUBLE = 4;

    static void register(IEventBus modBus) {
        modBus.addListener((ModelEvent.RegisterGeometryLoaders e) -> {
            IGeometryLoader<Maille> maille = (json, context) -> new Maille(json.get("maille").getAsString());
            IGeometryLoader<Bois> bois = (json, context) -> new Bois(json.get("essence").getAsInt());
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "maille"), maille);
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "branche"), bois);
        });
        modBus.addListener((RegisterColorHandlersEvent.Block e) -> Nature.TOUT.values().forEach(f -> {
            JsonObject o = f.json();
            if (!o.has("teintes")) return;
            JsonArray t = o.getAsJsonArray("teintes");
            float[][] c = new float[t.size()][3];
            for (int i = 0; i < c.length; i++) for (int k = 0; k < 3; k++) c[i][k] = t.get(i).getAsJsonArray().get(k).getAsFloat();
            float grain = o.get("grain").getAsFloat();
            boolean feuillage = o.get("genre").getAsString().equals("feuillage");
            e.register((state, level, pos, i) -> teinte(c, grain, feuillage, level, pos), f.block().get());
        }));
    }

    // ------------------------------------------------------------------ les couleurs : elles glissent d'un arbre a l'autre, et s'assombrissent sous la couronne
    private static float hasard(int i, int k, int g) {
        int v = i * 374761393 + k * 668265263 + g * 1274126177;
        v = (v ^ v >>> 13) * 1103515245;
        return ((v ^ v >>> 16) & 1023) / 1023F;
    }

    private static float bruit(float x, float z, int g) {
        int i = (int) Math.floor(x), k = (int) Math.floor(z);
        float a = x - i, b = z - k;
        a = a * a * (3 - 2 * a);
        b = b * b * (3 - 2 * b);
        return (hasard(i, k, g) * (1 - a) + hasard(i + 1, k, g) * a) * (1 - b) + (hasard(i, k + 1, g) * (1 - a) + hasard(i + 1, k + 1, g) * a) * b;
    }

    private static int teinte(float[][] c, float grain, boolean feuillage, BlockAndTintGetter level, BlockPos pos) {
        float n = .3F, ombre = 1;
        if (level != null && pos != null) {
            float x = pos.getX(), y = pos.getY(), z = pos.getZ();
            n = bruit(x / grain + y / (grain * 2), z / grain - y / (grain * 2), 1) * .62F + bruit(x / 2.3F + y * .7F, z / 2.3F - y * .4F, 2) * .38F;
            n = Math.clamp((n - .5F) * 1.5F + .5F, 0, .999F);
            if (feuillage) for (int i = 1; i < 4; i++) if (level.getBlockState(pos.above(i)).getBlock() instanceof Nature.Feuillage) ombre -= .085F;
        }
        n *= c.length - 1;
        int i = (int) n, rgb = 255;
        for (int k = 0; k < 3; k++) rgb = rgb << 8 | Math.clamp(Math.round((c[i][k] * (1 - n + i) + c[Math.min(i + 1, c.length - 1)][k] * (n - i)) * ombre), 0, 255);
        return rgb;
    }

    // ------------------------------------------------------------------ les facettes sculptees
    private record Maille(String nom) implements IUnbakedGeometry<Maille> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            var hint = context.getRenderTypeHint();
            IModelBuilder<?> builder = IModelBuilder.of(false, context.useBlockLight(), context.isGui3d(), context.getTransforms(), overrides,
                    sprites.apply(context.getMaterial("particle")), hint == null ? RenderTypeGroup.EMPTY : context.getRenderType(hint));
            Matrix4f tour = new Matrix4f(state.getRotation().getMatrix());
            QuadBakingVertexConsumer out = new QuadBakingVertexConsumer();
            try (var file = Vegetation.class.getResourceAsStream("/assets/onepiecemod/maillages/" + nom + ".bin"); var in = new DataInputStream(new BufferedInputStream(file))) {
                in.readInt();
                TextureAtlasSprite[] tex = new TextureAtlasSprite[in.readInt()];
                for (int i = 0; i < tex.length; i++) tex[i] = sprites.apply(context.getMaterial("t" + i));
                float[][] p = new float[4][11];
                Vector3f v = new Vector3f();
                for (int q = in.readInt(); q > 0; q--) {
                    TextureAtlasSprite s = tex[in.readUnsignedByte()];
                    int flags = in.readUnsignedByte();
                    float nx = 0, ny = 0, nz = 0;
                    for (float[] a : p) {
                        v.set(in.readShort() / 1024F - .5F, in.readShort() / 1024F - .5F, in.readShort() / 1024F - .5F);
                        tour.transformPosition(v);
                        a[0] = v.x + .5F; a[1] = v.y + .5F; a[2] = v.z + .5F;
                        a[3] = in.readUnsignedShort() / 4096F; a[4] = in.readUnsignedShort() / 4096F;
                        a[5] = in.readUnsignedByte(); a[6] = in.readUnsignedByte(); a[7] = in.readUnsignedByte();
                        v.set(in.readByte() / 127F, in.readByte() / 127F, in.readByte() / 127F);
                        tour.transformDirection(v);
                        nx += a[8] = v.x; ny += a[9] = v.y; nz += a[10] = v.z;
                    }
                    Direction face = Direction.getNearest(nx, ny, nz);
                    for (int cote = 0; cote < ((flags & DOUBLE) != 0 ? 2 : 1); cote++) {
                        out.setSprite(s);
                        out.setDirection(face);
                        out.setShade(false);
                        out.setHasAmbientOcclusion(false);
                        out.setTintIndex((flags & TEINTE) != 0 ? 0 : -1);
                        for (int i = 0; i < 4; i++) {
                            float[] a = p[cote == 0 ? i : 3 - i];
                            out.addVertex(a[0], a[1], a[2]).setColor((int) a[5], (int) a[6], (int) a[7], 255).setUv(s.getU(a[3]), s.getV(a[4])).setNormal(a[8], a[9], a[10]);
                            if ((flags & LUEUR) != 0) out.setUv2(240, 240);
                        }
                        builder.addUnculledFace(out.bakeQuad());
                    }
                }
            } catch (IOException e) {
                throw new UncheckedIOException(nom, e);
            }
            return builder.build();
        }
    }

    // ------------------------------------------------------------------ le bois rond
    private record Bois(int essence) implements IUnbakedGeometry<Bois> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            return new BoisModel(essence, sprites.apply(context.getMaterial("bois")));
        }
    }

    private static final ModelProperty<List<BakedQuad>> FACETTES = new ModelProperty<>();
    /** Les facettes autour d'une branche, selon sa grosseur ; les cannelures d'un gros tronc, selon l'essence (1 cerisier, 2 olivier, 3 pin, 4 cypres, 5 erable, 6 figuier, 7 bambou). */
    private static final int[] RONDEUR = {4, 4, 5, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16};
    private static final float[] COTES = {0, .10F, .24F, .10F, .10F, .05F, .06F, 0};

    private record BoisModel(int essence, TextureAtlasSprite sprite) implements IDynamicBakedModel {
        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            List<BakedQuad> l = side == null ? data.get(FACETTES) : null;
            return l == null ? List.of() : l;
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) {
            return ModelData.of(FACETTES, new Trait(level, pos, essence, sprite).dessine());
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return ChunkRenderTypeSet.of(RenderType.solid()); }

        @Override
        public boolean useAmbientOcclusion() { return false; }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return sprite; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    private static int dx(int k) { return k % 3 - 1; }
    private static int dy(int k) { return k / 9 - 1; }
    private static int dz(int k) { return k / 3 % 3 - 1; }

    /** Un point du bois : sa place, son axe (du pied vers le bout), son rayon, la case ou il continue. */
    private static final class Noeud {
        Vector3f p, axe;
        float r;
        int parent, rayon;
        int[] fils;
    }

    /** Le calcul d'une case de branche. Toutes les places sont relatives a cette case. */
    private static final class Trait {
        private final BlockAndTintGetter level;
        private final BlockPos o;
        private final int essence;
        private final TextureAtlasSprite sprite;
        private final BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        private final List<BakedQuad> out = new ArrayList<>();
        private final QuadBakingVertexConsumer cuisson = new QuadBakingVertexConsumer();

        Trait(BlockAndTintGetter level, BlockPos o, int essence, TextureAtlasSprite sprite) {
            this.level = level;
            this.o = o;
            this.essence = essence;
            this.sprite = sprite;
        }

        private BlockState at(int x, int y, int z) { return level.getBlockState(m.set(o.getX() + x, o.getY() + y, o.getZ() + z)); }

        private static boolean branche(BlockState s) { return s.getBlock() instanceof Branche; }

        private float alea(int x, int y, int z, int k) {
            int a = o.getX() + x + k * 31, b = o.getY() + y - k * 17, c = o.getZ() + z + k * 7;
            int h = a * 374761393 + b * 668265263 + c * 1274126177;
            h = (h ^ h >>> 13) * 1103515245;
            return ((h ^ h >>> 16) >>> 8 & 1023) / 1023F;
        }

        private Vector3f brut(int x, int y, int z, int rayon) {
            float j = essence == 7 ? .05F : rayon < 4 ? .17F : .11F;
            return new Vector3f(x + .5F + (alea(x, y, z, 1) - .5F) * 2 * j, y + .5F + (alea(x, y, z, 2) - .5F) * 2 * j, z + .5F + (alea(x, y, z, 3) - .5F) * 2 * j);
        }

        /** La plus grosse des branches qui partent d'ici. */
        private int[] fils(int x, int y, int z) {
            int best = -1;
            int[] f = null;
            for (int k = 0; k < 27; k++) {
                if (k == 13) continue;
                BlockState s = at(x + dx(k), y + dy(k), z + dz(k));
                if (branche(s) && s.getValue(Branche.PARENT) == 26 - k && s.getValue(Branche.RAYON) > best) {
                    best = s.getValue(Branche.RAYON);
                    f = new int[] {x + dx(k), y + dy(k), z + dz(k), best};
                }
            }
            return f;
        }

        /** La place d'une case, tiree vers le milieu de ses voisines : les marches deviennent une courbe. */
        private Vector3f lisse(int x, int y, int z) {
            BlockState s = at(x, y, z);
            int p = s.getValue(Branche.PARENT), r = s.getValue(Branche.RAYON);
            Vector3f v = brut(x, y, z, r);
            if (p != 13) {
                BlockState a = at(x + dx(p), y + dy(p), z + dz(p));
                int[] f = branche(a) ? fils(x, y, z) : null;
                if (f != null) v.mul(.46F).add(brut(x + dx(p), y + dy(p), z + dz(p), a.getValue(Branche.RAYON)).add(brut(f[0], f[1], f[2], f[3])).mul(.27F));
                if (r < 9 && at(x, y - 1, z).canOcclude()) v.y = y + Math.min(.5F, Nature.RAYONS[r] * .55F);
            }
            return v;
        }

        private Noeud noeud(int x, int y, int z) {
            Noeud n = new Noeud();
            BlockState s = at(x, y, z);
            n.parent = s.getValue(Branche.PARENT);
            n.rayon = s.getValue(Branche.RAYON);
            n.p = lisse(x, y, z);
            n.fils = fils(x, y, z);
            int k = n.parent;
            boolean tient = k != 13 && branche(at(x + dx(k), y + dy(k), z + dz(k)));
            Vector3f av = tient ? lisse(x + dx(k), y + dy(k), z + dz(k)) : new Vector3f(n.p).sub(0, 1, 0);
            Vector3f ap = n.fils != null ? lisse(n.fils[0], n.fils[1], n.fils[2]) : new Vector3f(n.p).sub(av).mul(.6F).add(n.p);
            n.axe = unit(ap.sub(av));
            n.r = Nature.RAYONS[n.rayon] * (essence == 7 ? 1 : .9F + .2F * alea(x, y, z, 4));
            return n;
        }

        private static Vector3f unit(Vector3f v) {
            float l = v.length();
            return l < 1e-6F ? v.set(0, 1, 0) : v.mul(1 / l);
        }

        private Vector3f[][] anneau(Vector3f c, Vector3f axe, float r, int n, float tour) {
            Vector3f ref = Math.abs(axe.x) < .8F ? new Vector3f(1, 0, 0) : new Vector3f(0, 0, 1);
            Vector3f u = unit(ref.sub(new Vector3f(axe).mul(axe.dot(ref)))), w = new Vector3f(axe).cross(u);
            Vector3f[][] a = new Vector3f[2][n];
            for (int i = 0; i < n; i++) {
                float t = i * 6.2831853F / n, k = 1;
                if (r > .2F && COTES[essence] > 0) {
                    float q = r > .55F ? 5 : 4;
                    k += COTES[essence] * ((float) Math.sin(q * t + tour) + .5F * (float) Math.sin((q + 3) * t - tour * 1.7F));
                }
                Vector3f d = new Vector3f(u).mul((float) Math.cos(t)).add(new Vector3f(w).mul((float) Math.sin(t)));
                a[1][i] = d;
                a[0][i] = new Vector3f(d).mul(r * k).add(c);
            }
            return a;
        }

        private void sommet(Vector3f p, Vector3f n, float u, float v, float teint, boolean mousse) {
            float y = n.y * n.y, s = (y * (n.y > 0 ? 1 : .52F) + n.x * n.x * .64F + n.z * n.z * .8F) * teint * 255;
            boolean g = mousse && n.y > .55F;
            cuisson.addVertex(p.x, p.y, p.z).setColor(ton(s * (g ? .78F : 1)), ton(s * (g ? 1.06F : 1)), ton(s * (g ? .66F : 1)), 255).setUv(sprite.getU(u), sprite.getV(v)).setNormal(n.x, n.y, n.z);
        }

        private static int ton(float v) { return Math.clamp(Math.round(v), 0, 255); }

        private void bande(Vector3f[][] a, Vector3f[][] b, float l, float h, float teint) {
            int n = a[0].length, s = 0;
            float best = 1e9F, tour = 0;
            for (int k = 0; k < n; k++) {
                float q = a[1][0].distanceSquared(b[1][k]);
                if (q < best) {
                    best = q;
                    s = k;
                }
                tour += a[0][k].distance(a[0][(k + 1) % n]);
            }
            boolean canne = essence == 7, mousse = essence >= 1 && essence <= 3 && h > .45F;
            int rep = Math.max(1, (int) (tour / .9F + .5F));
            float w = (float) rep / n;
            l = Math.min(1, l);
            float v0 = canne ? 0 : (1 - l) * h, v1 = canne ? 1 : v0 + l;
            for (int i = 0; i < n; i++) {
                int j = (i + 1) % n, c = (i + s) % n, d = (j + s) % n;
                float u = i * w;
                u -= (float) Math.floor(u + 1e-4F);
                if (u + w > 1) u = 1 - w;
                cuisson.setSprite(sprite);
                cuisson.setShade(false);
                cuisson.setHasAmbientOcclusion(false);
                cuisson.setTintIndex(-1);
                cuisson.setDirection(Direction.getNearest(a[1][i].x + a[1][j].x, a[1][i].y + a[1][j].y, a[1][i].z + a[1][j].z));
                sommet(a[0][i], a[1][i], u, 1 - v0, teint, mousse);
                sommet(a[0][j], a[1][j], u + w, 1 - v0, teint, mousse);
                sommet(b[0][d], b[1][d], u + w, 1 - v1, teint, mousse);
                sommet(b[0][c], b[1][c], u, 1 - v1, teint, mousse);
                out.add(cuisson.bakeQuad());
            }
        }

        List<BakedQuad> dessine() {
            Noeud s = noeud(0, 0, 0);
            int n = RONDEUR[s.rayon], k = s.parent, py = 0;
            float h = alea(0, 0, 0, 5), teint = .93F + .14F * alea(0, 0, 0, 6), torsion = essence == 2 ? .9F : .35F, r0;
            boolean canne = essence == 7;
            Vector3f c0, a0;
            if (k != 13 && branche(at(dx(k), dy(k), dz(k)))) {
                Noeud p = noeud(dx(k), dy(k), dz(k));
                py = dy(k);
                c0 = p.p;
                if (p.fils != null && p.fils[0] == 0 && p.fils[1] == 0 && p.fils[2] == 0) {
                    a0 = p.axe;
                    r0 = p.r;
                } else {
                    a0 = unit(new Vector3f(s.p).sub(p.p));
                    r0 = Math.min(p.r, s.r * 1.3F);
                }
            } else {
                c0 = new Vector3f(s.p).sub(0, 1.1F, 0);
                a0 = new Vector3f(0, 1, 0);
                r0 = s.r * (canne ? 1 : 1.25F);
            }
            float l = s.p.distance(c0), oy = o.getY();
            int pas = canne ? 1 : s.r > .14F ? 2 : 1;
            Vector3f[][] a = anneau(c0, a0, r0, n, (oy + py) * torsion);
            for (int i = 1; i <= pas; i++) {
                float t = (float) i / pas, t2 = t * t, t3 = t2 * t;
                Vector3f c = new Vector3f(c0).mul(2 * t3 - 3 * t2 + 1).add(new Vector3f(a0).mul(l * (t3 - 2 * t2 + t))).add(new Vector3f(s.p).mul(3 * t2 - 2 * t3)).add(new Vector3f(s.axe).mul(l * (t3 - t2)));
                Vector3f axe = i == pas ? s.axe : unit(new Vector3f(a0).mul(1 - t).add(new Vector3f(s.axe).mul(t)));
                Vector3f[][] b = anneau(c, axe, r0 + (s.r - r0) * t, n, (oy + py * (1 - t)) * torsion);
                bande(a, b, l / pas, h, teint);
                a = b;
            }
            if (s.fils == null && !canne) {
                Vector3f d = unit(new Vector3f(s.p).sub(c0));
                Vector3f c = at(0, -1, 0).canOcclude() ? new Vector3f(s.p).add(d.x * .7F, -.55F, d.z * .7F) : new Vector3f(d).mul(.55F).add(s.p);
                bande(a, anneau(c, unit(new Vector3f(c).sub(s.p)), s.r * .35F, n, 0), .6F, h, teint);
            }
            return out;
        }
    }

    private Vegetation() {}
}
