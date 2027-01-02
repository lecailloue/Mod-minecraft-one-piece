package net.lecailloue.onepiece.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Arbres;
import net.lecailloue.onepiece.world.Nature;
import net.lecailloue.onepiece.world.Nature.Branche;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Vec3i;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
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
 * Le dessin des plantes d'Elyshimasi. Trois sortes de modeles :
 * « arbre », les morceaux des arbres sculptes (tools/vege/sculpte.py) ;
 * « maille », des facettes sculptees d'avance par tools/vege (fleurs, bouquets, fougeres, rochers) ;
 * « branche », calcule sur place comme dans tools/vege/vege.cpp : le bois est taille dans une grille de petits cubes, et les faces d'un meme plan sont reunies en rectangles.
 */
public final class Vegetation {
    private static final int TEINTE = 1, LUEUR = 2, DOUBLE = 4;

    static void register(IEventBus modBus) {
        modBus.addListener((ModelEvent.RegisterGeometryLoaders e) -> {
            IGeometryLoader<Maille> maille = (json, context) -> new Maille(json.get("maille").getAsString(), json.has("bas") ? -.5F : json.has("haut") ? .0625F : 0);
            IGeometryLoader<Feuillage> feuillage = (json, context) -> new Feuillage(json.get("cases").getAsInt(), json.has("axe") ? json.get("axe").getAsString() : "", json.has("style") ? json.get("pepites").getAsInt() : -1,
                    json.has("relief") ? json.get("relief").getAsFloat() : 1.0F, json.has("pierres") ? context.deserialize(json.get("pierres"), int[][].class) : null, json.has("ombre") ? json.get("ombre").getAsFloat() : 1);
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "feuillage"), feuillage);
            IGeometryLoader<Continu> continu = (json, context) -> new Continu(json.get("cases").getAsInt());
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "continu"), continu);
            IGeometryLoader<Cailloux> cailloux = (json, context) -> {
                List<net.minecraft.client.renderer.block.model.BlockElement> l = new java.util.ArrayList<>();
                for (var e1 : json.getAsJsonArray("elements")) l.add(context.deserialize(e1, net.minecraft.client.renderer.block.model.BlockElement.class));
                return new Cailloux(l, json.getAsJsonArray("cailloux"));
            };
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "cailloux"), cailloux);
            IGeometryLoader<Rouille> rouille = (json, context) -> {
                List<net.minecraft.client.renderer.block.model.BlockElement> l = new java.util.ArrayList<>();
                for (var e1 : json.getAsJsonArray("elements")) l.add(context.deserialize(e1, net.minecraft.client.renderer.block.model.BlockElement.class));
                return new Rouille(l, List.of(json.get("famille").getAsString().split(" ")));
            };
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "rouille"), rouille);
            IGeometryLoader<Vague> vague = (json, context) -> new Vague();
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "ecume"), vague);
            IGeometryLoader<Bois> bois = (json, context) -> new Bois(json.get("essence").getAsInt());
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "maille"), maille);
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "branche"), bois);
            IGeometryLoader<Sculpture> arbre = (json, context) -> {
                JsonArray n = json.getAsJsonArray("nuance");
                return new Sculpture(new float[] {n.get(0).getAsFloat(), n.get(1).getAsFloat(), n.get(2).getAsFloat()}, json.get("tons").getAsInt());
            };
            e.register(ResourceLocation.fromNamespaceAndPath(OnePieceMod.MODID, "arbre"), arbre);
        });
        modBus.addListener((RegisterColorHandlersEvent.Block e) -> Nature.TOUT.values().forEach(f -> {
            JsonObject o = f.json();
            if (!o.has("teintes")) return;
            JsonArray t = o.getAsJsonArray("teintes");
            float[][] c = new float[t.size()][3];
            for (int i = 0; i < c.length; i++) for (int k = 0; k < 3; k++) c[i][k] = t.get(i).getAsJsonArray().get(k).getAsFloat();
            float grain = o.get("grain").getAsFloat();
            boolean feuillage = o.get("genre").getAsString().equals("feuillage"), arbre = o.get("genre").getAsString().equals("arbre");
            e.register((state, level, pos, i) -> teinte(c, grain, feuillage, arbre, level, pos), f.block().get());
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

    private static int teinte(float[][] c, float grain, boolean feuillage, boolean arbre, BlockAndTintGetter level, BlockPos pos) {
        float n = .3F, ombre = 1;
        if (level != null && pos != null) {
            float x = pos.getX(), y = pos.getY(), z = pos.getZ();
            n = bruit(x / grain + y / (grain * 2), z / grain - y / (grain * 2), 1);
            if (!arbre) n = n * .62F + bruit(x / 2.3F + y * .7F, z / 2.3F - y * .4F, 2) * .38F;
            n = Math.clamp((n - .5F) * 1.5F + .5F, 0, .999F);
            if (feuillage) for (int i = 1; i < 4; i++) if (level.getBlockState(pos.above(i)).getBlock() instanceof Nature.Feuillage) ombre -= .085F;
        }
        n *= c.length - 1;
        int i = (int) n, rgb = 255;
        for (int k = 0; k < 3; k++) rgb = rgb << 8 | Math.clamp(Math.round((c[i][k] * (1 - n + i) + c[Math.min(i + 1, c.length - 1)][k] * (n - i)) * ombre), 0, 255);
        return rgb;
    }

    // ------------------------------------------------------------------ les facettes sculptees
    private record Maille(String nom, float monte) implements IUnbakedGeometry<Maille> {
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
                        a[0] = v.x + .5F; a[1] = v.y + .5F + monte; a[2] = v.z + .5F;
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

    // ------------------------------------------------------------------ le marbre : une grande image de n x n blocs, ses veines passent d'un bloc a l'autre
    private record Continu(int n) implements IUnbakedGeometry<Continu> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            TextureAtlasSprite s = sprites.apply(context.getMaterial("all"));
            BakedQuad[][] faces = new BakedQuad[6][n * n];
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            for (Direction d : Direction.values()) {
                Vec3i a = d.getNormal(), r = DROITE[d.ordinal()], h = HAUT[d.ordinal()];
                for (int i = 0; i < n * n; i++) {
                    q.setSprite(s);
                    q.setDirection(d);
                    q.setShade(true);
                    q.setHasAmbientOcclusion(true);
                    q.setTintIndex(-1);
                    for (int k = 0; k < 4; k++) {
                        // en haut a gauche d'abord, puis vers le bas : l'ordre du jeu. Il pose l'ombre des coins dans cet ordre-la, sans regarder ou sont les points
                        int u = k > 1 ? 1 : 0, v = k == 0 || k == 3 ? 1 : 0;
                        float x = .5F + a.getX() * .5F + r.getX() * (u - .5F) + h.getX() * (v - .5F), y = .5F + a.getY() * .5F + r.getY() * (u - .5F) + h.getY() * (v - .5F),
                                z = .5F + a.getZ() * .5F + r.getZ() * (u - .5F) + h.getZ() * (v - .5F);
                        q.addVertex(x, y, z).setColor(255, 255, 255, 255).setUv(s.getU((i % n + u) / (float) n), s.getV(1 - (i / n + v) / (float) n)).setNormal(a.getX(), a.getY(), a.getZ());
                    }
                    faces[d.ordinal()][i] = q.bakeQuad();
                }
            }
            return new ContinuModel(sprites.apply(context.getMaterial("particle")), faces, n, context.getTransforms());
        }
    }

    /** Le cote droit et le haut de chaque face, vue de dehors (bas, haut, nord, sud, ouest, est). */
    private static final Vec3i[] DROITE = {new Vec3i(1, 0, 0), new Vec3i(1, 0, 0), new Vec3i(-1, 0, 0), new Vec3i(1, 0, 0), new Vec3i(0, 0, 1), new Vec3i(0, 0, -1)},
            HAUT = {new Vec3i(0, 0, 1), new Vec3i(0, 0, -1), new Vec3i(0, 1, 0), new Vec3i(0, 1, 0), new Vec3i(0, 1, 0), new Vec3i(0, 1, 0)};
    private static final ModelProperty<BlockPos> PLACE = new ModelProperty<>();
    private static final ModelProperty<Integer> PLATES = new ModelProperty<>();

    private record ContinuModel(TextureAtlasSprite grain, BakedQuad[][] faces, int n, ItemTransforms poses) implements IDynamicBakedModel {
        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) { return ModelData.builder().with(PLACE, pos.immutable()).build(); }

        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            if (side == null) return List.of();
            BlockPos p = data.get(PLACE);
            int i = 0;
            if (p != null) {
                Vec3i r = DROITE[side.ordinal()], h = HAUT[side.ordinal()];
                i = Math.floorMod(p.getX() * h.getX() + p.getY() * h.getY() + p.getZ() * h.getZ(), n) * n + Math.floorMod(p.getX() * r.getX() + p.getY() * r.getY() + p.getZ() * r.getZ(), n);
            }
            return List.of(faces[side.ordinal()][i]);
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return ChunkRenderTypeSet.of(RenderType.solid()); }

        @Override
        public boolean useAmbientOcclusion() { return true; }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return grain; }

        @Override
        public ItemTransforms getTransforms() { return poses; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ les feuillages de l'ile d'Automne : une grande image continue, et des touffes qui passent d'un bloc a l'autre ; avec un axe, c'est l'ecorce du colosse et ses plis dans le sens du bois ; roche >= 0 : la paroi de roc continue, ses dalles en relief, et ce nombre de pepites d'or
    private record Feuillage(int n, String axe, int roche, float relief, int[][] pierres, float ombre) implements IUnbakedGeometry<Feuillage> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            TextureAtlasSprite debout = sprites.apply(context.getMaterial("all")), couche = axe.isEmpty() ? debout : sprites.apply(context.getMaterial("couche"));
            java.util.Random hasard = new java.util.Random(2303);
            List<List<List<BakedQuad>>> faces = new java.util.ArrayList<>();
            for (Direction d : Direction.values()) {
                Vec3i a = d.getNormal(), r = DROITE[d.ordinal()], h = HAUT[d.ordinal()];
                List<List<BakedQuad>> filons = roche > 0 ? filons(context, sprites, d, a, r, h) : null;
                boolean enTravers = !axe.isEmpty() && (axe.equals("x") ? r.getX() : axe.equals("y") ? r.getY() : r.getZ()) != 0, enLong = !axe.isEmpty() && !enTravers && (axe.equals("x") ? h.getX() : axe.equals("y") ? h.getY() : h.getZ()) != 0;
                TextureAtlasSprite s = enTravers ? couche : debout;
                List<List<BakedQuad>> cases = new java.util.ArrayList<>();
                for (int i = 0; i < n * n; i++) {
                    List<BakedQuad> l = new java.util.ArrayList<>();
                    float cu = i % n, cv = i / n;
                    if (pierres != null && d.getAxis().getName().equals(axe)) {   // le bout d'une poutre
                        cases.add(List.of(quad(sprites.apply(context.getMaterial("bout")), d, a, r, h, 0, 1, 0, 1, 0, 0, 0, n, n)));
                        continue;
                    }
                    l.add(quad(s, d, a, r, h, 0, 1, 0, 1, 0, cu, cv, 1, 1));
                    if (pierres != null) {
                        if (!axe.isEmpty() || d.getAxis().isHorizontal()) mur(l, s, d, a, r, h, cu, cv, enTravers);
                        cases.add(List.copyOf(l));
                        continue;
                    }
                    if (roche >= 0) {
                        paroi(l, hasard, s, d, a, r, h, cu, cv);
                        if (filons != null) l.addAll(filons.get(i));
                        cases.add(List.copyOf(l));
                        continue;
                    }
                    int touffes = !axe.isEmpty() ? 1 + hasard.nextInt(2) : d == Direction.DOWN ? hasard.nextInt(2) : hasard.nextInt(5) == 0 ? 2 : 1;
                    for (int t = 0; t < touffes; t++) {   // une touffe : un petit bloc de feuilles plus ou moins haut, pose n'importe ou, meme a cheval sur le bord
                        float mu = hasard.nextFloat(), mv = hasard.nextFloat(), lu = 0.17F + 0.15F * hasard.nextFloat(), lv = 0.17F + 0.15F * hasard.nextFloat(), e = 0.09F + 0.16F * hasard.nextFloat();
                        if (enTravers || enLong) {   // un pli de l'ecorce : etroit et long
                            float long_ = 0.36F + 0.40F * hasard.nextFloat(), fin = 0.07F + 0.10F * hasard.nextFloat();
                            lu = enTravers ? long_ : fin;
                            lv = enTravers ? fin : long_;
                            e = (0.05F + 0.10F * hasard.nextFloat()) * relief;
                        } else if (!axe.isEmpty()) e *= 0.5F * relief;
                        float u0 = mu - lu, u1 = mu + lu, v0 = mv - lv, v1 = mv + lv, tu = (n - 1) * hasard.nextFloat(), tv = (n - 1) * hasard.nextFloat();
                        l.add(quad(s, d, a, r, h, u0, u1, v0, v1, e, tu, tv, u1 - u0, v1 - v0));
                        if (u0 < 0 || u1 > 1 || v0 < 0 || v1 > 1) l.add(dessous(s, d.getOpposite(), a, r, h, u0, u1, v0, v1, tu, tv));   // elle deborde : on peut la voir par-dessous
                        for (int c = 0; c < 4; c++) {
                            Vec3i cote = c < 2 ? r : h;
                            int sens = c % 2 == 0 ? 1 : -1;
                            Vec3i norme = new Vec3i(cote.getX() * sens, cote.getY() * sens, cote.getZ() * sens);
                            float bord = c < 2 ? sens > 0 ? u1 : u0 : sens > 0 ? v1 : v0, m0 = c < 2 ? v0 : u0, m1 = c < 2 ? v1 : u1;
                            l.add(flanc(s, norme, a, r, h, c < 2, bord, m0, m1, e, tu, tv));
                        }
                    }
                    cases.add(List.copyOf(l));
                }
                faces.add(cases);
            }
            return new FeuillageModel(sprites.apply(context.getMaterial("particle")), faces, n, context.getTransforms(), pierres != null && pierres.length > 0);
        }

        /** De combien de feuillets une pierre sort, selon son cran. */
        private static final int[] FEUILLETS = {0, 1, 2, 4, 6, 8};

        /**
         * Les pierres qui sortent du mur. Chacune est une pile de feuillets, un cinquantieme de bloc entre deux, tous tournes comme le mur : de cote, leurs bords font le flanc de la pierre, un peu plus sombre. De vrais flancs
         * seraient noirs, car le jeu leur donne la lumiere de l'interieur du bloc. Une pierre qui passe d'un bloc a l'autre est coupee au bord.
         */
        private void mur(List<BakedQuad> l, TextureAtlasSprite s, Direction d, Vec3i a, Vec3i r, Vec3i h, float cu, float cv, boolean couchee) {
            for (int[] o : pierres) {
                int[] p = couchee ? new int[] {o[1], o[0], o[3], o[2], o[4]} : o;   // l'image couchee est la meme, ligne pour colonne
                float u0 = Math.max(0, p[0] / 32F - cu), u1 = Math.min(1, p[2] / 32F - cu), v0 = Math.max(0, n - p[3] / 32F - cv), v1 = Math.min(1, n - p[1] / 32F - cv);
                if (u1 - u0 < 0.05F || v1 - v0 < 0.05F) continue;
                int f = FEUILLETS[p[4]];
                for (int i = 1; i <= f; i++) l.add(quad(s, d, a, r, h, u0, u1, v0, v1, i * 0.02F, cu + u0, cv + v0, u1 - u0, v1 - v0, i == f ? 1 : 0.76F + 0.16F * i / f));
            }
        }

        /** De petites dalles de roche en relief, peintes du meme morceau d'image que la paroi, jamais au-dela du bloc (elles depasseraient des aretes). */
        private void paroi(List<BakedQuad> l, java.util.Random hasard, TextureAtlasSprite s, Direction d, Vec3i a, Vec3i r, Vec3i h, float cu, float cv) {
            int sort = hasard.nextInt(20), dalles = sort < 10 ? 0 : sort < 17 ? 1 : 2;
            for (int t = 0; t < dalles; t++) {
                float lu = 0.16F + 0.62F * hasard.nextFloat(), lv = 0.12F + 0.50F * hasard.nextFloat(), u = 0.02F + (0.96F - lu) * hasard.nextFloat(), v = 0.02F + (0.96F - lv) * hasard.nextFloat(), e = relief * (0.018F + 0.06F * hasard.nextFloat());
                int f = Math.max(1, Math.round(e / 0.018F));   // des feuillets, comme pour les pierres des murs : pas de flancs noirs
                for (int i = 1; i <= f; i++) l.add(quad(s, d, a, r, h, u, u + lu, v, v + lv, i * 0.018F, cu + u, cv + v, lu, lv, i == f ? 1 : 0.84F));
            }
        }

        /**
         * L'or dans la roche : des filons qui serpentent sur les n blocs de l'image, et passent donc d'un bloc d'or a son voisin. Le long du filon, la roche est teintee (des plaques a peine en relief), et les pepites sortent, grosses au
         * milieu, menues aux bouts. Rend ce que porte chaque case. Le dessin est le meme pour les quatre roches aux pepites ; les plus pauvres en gardent seulement moins.
         */
        private List<List<BakedQuad>> filons(IGeometryBakingContext context, Function<Material, TextureAtlasSprite> sprites, Direction d, Vec3i a, Vec3i r, Vec3i h) {
            TextureAtlasSprite or = sprites.apply(context.getMaterial("or")), gangue = sprites.apply(context.getMaterial("gangue"));
            List<List<BakedQuad>> cases = new java.util.ArrayList<>();
            for (int i = 0; i < n * n; i++) cases.add(new java.util.ArrayList<>());
            java.util.Random g = new java.util.Random(2303 + d.ordinal());
            Vector3f x = new Vector3f(r.getX(), r.getY(), r.getZ()), y = new Vector3f(a.getX(), a.getY(), a.getZ()), z = new Vector3f(h.getX(), h.getY(), h.getZ());
            float garde = 0.62F + 0.03F * roche;
            int rang = 0;
            for (int f = 0; f < 30; f++) {
                double u = n * g.nextDouble(), v = n * g.nextDouble(), cap = Math.PI * 2 * g.nextDouble(), phase = Math.PI * 2 * g.nextDouble();
                float large = 0.06F + 0.08F * g.nextFloat();
                int pas = 34 + g.nextInt(26);
                for (int t = 0; t < pas; t++) {
                    double p = 0.16 + 0.10 * g.nextDouble();
                    cap += 0.26 * g.nextGaussian();
                    u += Math.cos(cap) * p;
                    v += Math.sin(cap) * p;
                    float bout = (float) Math.sqrt(Math.sin(Math.PI * (t + 0.5) / pas)), ray = large * bout * (0.72F + 0.42F * (float) Math.sin(t * 0.35 + phase)) + 0.018F;
                    java.util.Random q = new java.util.Random(f * 1000L + t);
                    boolean la = g.nextFloat() < garde;
                    if (t % 2 == 0 && la) plaque(cases, gangue, q, d, x, y, z, u, v, ray * 1.9F + 0.08F, 0.006F + 0.0011F * (rang++ % 9));
                    if (la) pepite(cases, or, q, x, y, z, u + (0.03 + ray * 0.5) * q.nextGaussian(), v + (0.03 + ray * 0.5) * q.nextGaussian(), ray * (0.8F + 0.45F * q.nextFloat()));
                    if (q.nextFloat() < 0.5F && g.nextFloat() < garde) pepite(cases, or, q, x, y, z, u + 0.15 * q.nextGaussian(), v + 0.15 * q.nextGaussian(), 0.02F + 0.022F * q.nextFloat());
                }
            }
            return cases;
        }

        private Vector3f surFace(Vector3f x, Vector3f y, Vector3f z, float u, float v, float w) {
            return new Vector3f(0.5F, 0.5F, 0.5F).add(new Vector3f(x).mul(u - 0.5F)).add(new Vector3f(y).mul(0.5F + w)).add(new Vector3f(z).mul(v - 0.5F));
        }

        private void pepite(List<List<BakedQuad>> cases, TextureAtlasSprite s, java.util.Random q, Vector3f x, Vector3f y, Vector3f z, double u, double v, float ray) {
            int cu = Math.floorMod(Mth.floor(u), n), cv = Math.floorMod(Mth.floor(v), n);
            float lu = Math.clamp((float) (u - Math.floor(u)), ray, 1 - ray), lv = Math.clamp((float) (v - Math.floor(v)), ray, 1 - ray);   // jamais a cheval sur une arete : on verrait dessous
            caillou(cases.get(cv * n + cu), s, q, surFace(x, y, z, lu, lv, -0.004F), x, y, z, ray * (0.85F + 0.3F * q.nextFloat()), ray * (0.75F + 0.7F * q.nextFloat()), ray * (0.75F + 0.25F * q.nextFloat()), 0);
        }

        /** Une tache de roche doree, a plat : un polygone de huit cotes inegaux, coupe aux bords du bloc. */
        private void plaque(List<List<BakedQuad>> cases, TextureAtlasSprite s, java.util.Random q, Direction d, Vector3f x, Vector3f y, Vector3f z, double u, double v, float ray, float w) {
            int cu = Math.floorMod(Mth.floor(u), n), cv = Math.floorMod(Mth.floor(v), n);
            float lu = (float) (u - Math.floor(u)), lv = (float) (v - Math.floor(v)), ton = 0.80F + 0.2F * q.nextFloat(), du = q.nextFloat() * 0.4F, dv = q.nextFloat() * 0.4F;
            float[] pu = new float[8], pv = new float[8];
            for (int i = 0; i < 8; i++) {
                double t = Math.PI * 2 * (i + 0.5 * q.nextDouble()) / 8;
                float e = ray * (0.55F + 0.65F * q.nextFloat());
                pu[i] = Math.clamp(lu + (float) Math.cos(t) * e, 0, 1);
                pv[i] = Math.clamp(lv + (float) Math.sin(t) * e, 0, 1);
            }
            for (int i = 1; i < 7; i += 2) {
                int[] k = {0, i, i + 1, Math.min(i + 2, 7)};
                Vector3f[] p = new Vector3f[4];
                float[] uv = new float[8];
                for (int j = 0; j < 4; j++) {
                    p[j] = surFace(x, y, z, pu[k[j]], pv[k[j]], w);
                    uv[j * 2] = Math.clamp(du + (pu[k[j]] - lu + 0.3F), 0, 1);
                    uv[j * 2 + 1] = Math.clamp(dv + (pv[k[j]] - lv + 0.3F), 0, 1);
                }
                facette(cases.get(cv * n + cu), s, d, p, uv, surFace(x, y, z, lu, lv, -1), ton, 0, true);
            }
        }

        private static void debut(QuadBakingVertexConsumer q, TextureAtlasSprite s, Direction d) {
            q.setSprite(s);
            q.setDirection(d);
            q.setShade(true);
            q.setHasAmbientOcclusion(true);
            q.setTintIndex(-1);
        }

        private void point(QuadBakingVertexConsumer q, TextureAtlasSprite s, Vec3i a, Vec3i r, Vec3i h, float u, float v, float w, float iu, float iv, Vec3i norme) { point(q, s, a, r, h, u, v, w, iu, iv, norme, 1); }

        private void point(QuadBakingVertexConsumer q, TextureAtlasSprite s, Vec3i a, Vec3i r, Vec3i h, float u, float v, float w, float iu, float iv, Vec3i norme, float k) {
            int c = Math.round(255 * ombre * k);
            q.addVertex(.5F + a.getX() * (.5F + w) + r.getX() * (u - .5F) + h.getX() * (v - .5F), .5F + a.getY() * (.5F + w) + r.getY() * (u - .5F) + h.getY() * (v - .5F),
                    .5F + a.getZ() * (.5F + w) + r.getZ() * (u - .5F) + h.getZ() * (v - .5F)).setColor(c, c, c, 255).setUv(s.getU(Math.clamp(iu / n, 0, 1)), s.getV(Math.clamp(1 - iv / n, 0, 1))).setNormal(norme.getX(), norme.getY(), norme.getZ());
        }

        /** Un carre pose a la hauteur w au-dessus de la face ; (iu, iv) : le coin de l'image, en blocs. Les points dans l'ordre du jeu : haut gauche, bas gauche, bas droit, haut droit. */
        private BakedQuad quad(TextureAtlasSprite s, Direction d, Vec3i a, Vec3i r, Vec3i h, float u0, float u1, float v0, float v1, float w, float iu, float iv, float du, float dv) { return quad(s, d, a, r, h, u0, u1, v0, v1, w, iu, iv, du, dv, 1); }

        private BakedQuad quad(TextureAtlasSprite s, Direction d, Vec3i a, Vec3i r, Vec3i h, float u0, float u1, float v0, float v1, float w, float iu, float iv, float du, float dv, float ton) {
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            debut(q, s, d);
            for (int k = 0; k < 4; k++) {
                int u = k > 1 ? 1 : 0, v = k == 0 || k == 3 ? 1 : 0;
                point(q, s, a, r, h, u == 1 ? u1 : u0, v == 1 ? v1 : v0, w, iu + u * du, iv + v * dv, a, ton);
            }
            return q.bakeQuad();
        }

        private BakedQuad dessous(TextureAtlasSprite s, Direction d, Vec3i a, Vec3i r, Vec3i h, float u0, float u1, float v0, float v1, float iu, float iv) {
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            debut(q, s, d);
            for (int k = 0; k < 4; k++) {
                int u = k > 1 ? 0 : 1, v = k == 0 || k == 3 ? 1 : 0;
                point(q, s, a, r, h, u == 1 ? u1 : u0, v == 1 ? v1 : v0, .002F, iu + u * (u1 - u0), iv + v * (v1 - v0), d.getNormal());
            }
            return q.bakeQuad();
        }

        /** Un flanc de touffe, de la face jusqu'a la hauteur e. */
        private BakedQuad flanc(TextureAtlasSprite s, Vec3i norme, Vec3i a, Vec3i r, Vec3i h, boolean enU, float bord, float m0, float m1, float e, float iu, float iv) {
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            debut(q, s, Direction.getNearest(norme.getX(), norme.getY(), norme.getZ()));
            // vu de dehors, le haut est du cote de a ; la droite est a x norme
            Vec3i droite = a.cross(norme), le = enU ? h : r;
            boolean direct = droite.getX() * le.getX() + droite.getY() * le.getY() + droite.getZ() * le.getZ() > 0;
            for (int k = 0; k < 4; k++) {
                int u = k > 1 ? 1 : 0, v = k == 0 || k == 3 ? 1 : 0;
                float m = (u == 1) == direct ? m1 : m0;
                point(q, s, a, r, h, enU ? bord : m, enU ? m : bord, v == 1 ? e : 0, iu + u * (m1 - m0), iv + v * e, norme);
            }
            return q.bakeQuad();
        }
    }

    private record FeuillageModel(TextureAtlasSprite grain, List<List<List<BakedQuad>>> faces, int n, ItemTransforms poses, boolean mur) implements IDynamicBakedModel {
        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) {
            if (!mur) return ModelData.builder().with(PLACE, pos.immutable()).build();
            int plates = 0;   // la ou quelque chose est accroche ou pousse contre le mur (banniere, lierre, flamme), les pierres ne sortent pas : elles passeraient au travers
            for (Direction d : Direction.values()) if (!level.getBlockState(pos.relative(d)).isAir()) plates |= 1 << d.ordinal();
            return ModelData.builder().with(PLACE, pos.immutable()).with(PLATES, plates).build();
        }

        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            if (side == null) return List.of();
            BlockPos p = data.get(PLACE);
            int i = 0;
            if (p != null) {
                Vec3i r = DROITE[side.ordinal()], h = HAUT[side.ordinal()];
                i = Math.floorMod(p.getX() * h.getX() + p.getY() * h.getY() + p.getZ() * h.getZ(), n) * n + Math.floorMod(p.getX() * r.getX() + p.getY() * r.getY() + p.getZ() * r.getZ(), n);
            }
            List<BakedQuad> l = faces.get(side.ordinal()).get(i);
            Integer plates = mur ? data.get(PLATES) : null;
            return plates != null && (plates >> side.ordinal() & 1) != 0 ? l.subList(0, 1) : l;
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return ChunkRenderTypeSet.of(RenderType.solid()); }

        @Override
        public boolean useAmbientOcclusion() { return true; }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return grain; }

        @Override
        public ItemTransforms getTransforms() { return poses; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ les cailloux : de petits rochers a facettes, tous differents
    private static final Vector3f JOUR = new Vector3f(0.36F, 0.82F, 0.44F);

    /** Ce que renvoie chaque rang de facettes d'un metal poli (tools/ile23_minerai.py, poli) : le plein jour, l'or, l'ambre, l'ombre. Un metal brille meme ou il fait noir. */
    private static final int[] ECLAT = {15, 13, 11, 10};

    /** Un caillou pose en c, qui monte de haut le long de y ; rx et rz, ses demi-largeurs. Des facettes inegales, chacune d'une seule teinte, comme taillees. metal : -1 pour de la pierre, sinon de combien il est plus sombre. */
    private static void caillou(List<BakedQuad> l, TextureAtlasSprite s, java.util.Random h, Vector3f c, Vector3f x, Vector3f y, Vector3f z, float rx, float haut, float rz, float metal) {
        boolean menu = Math.max(rx, rz) < 0.055F;
        int cotes = menu ? 5 : 6 + h.nextInt(2);
        float[][] anneaux = menu ? new float[][] {{0, 1}, {0.80F, 0.64F}} : new float[][] {{0, 0.94F}, {0.46F, 1.04F}, {0.90F, 0.58F}};
        double tour = Math.PI * 2 * h.nextDouble();
        float[] angle = new float[cotes], rayon = new float[cotes];
        for (int i = 0; i < cotes; i++) {
            angle[i] = (float) (tour + Math.PI * 2 * (i + 0.55 * (h.nextDouble() - 0.5)) / cotes);
            rayon[i] = 0.80F + 0.36F * h.nextFloat();
        }
        Vector3f[][] p = new Vector3f[anneaux.length][cotes];
        for (int k = 0; k < anneaux.length; k++)
            for (int i = 0; i < cotes; i++) {
                float e = anneaux[k][1] * rayon[i] * (0.93F + 0.14F * h.nextFloat()), w = haut * (anneaux[k][0] + (k > 0 ? 0.20F * (h.nextFloat() - 0.5F) : 0));
                p[k][i] = new Vector3f(c).add(new Vector3f(x).mul((float) Math.cos(angle[i]) * rx * e)).add(new Vector3f(y).mul(w)).add(new Vector3f(z).mul((float) Math.sin(angle[i]) * rz * e));
            }
        Vector3f coeur = new Vector3f(c).add(new Vector3f(y).mul(haut * 0.35F));
        for (int k = 0; k + 1 < anneaux.length; k++) for (int i = 0; i < cotes; i++) pan(l, s, h, new Vector3f[] {p[k][i], p[k][(i + 1) % cotes], p[k + 1][(i + 1) % cotes], p[k + 1][i]}, coeur, metal);
        Vector3f[] toit = p[anneaux.length - 1];
        for (int i = 1; i < cotes - 1; i += 2) pan(l, s, h, new Vector3f[] {toit[0], toit[i], toit[i + 1], toit[Math.min(i + 2, cotes - 1)]}, coeur, metal);
    }

    private static void pan(List<BakedQuad> l, TextureAtlasSprite s, java.util.Random h, Vector3f[] p, Vector3f coeur, float metal) {
        Vector3f m = normale(p);
        if (m.dot(new Vector3f(p[0]).add(p[2]).mul(0.5F).sub(coeur)) < 0) m.negate();
        if (metal >= 0) {   // un metal ne s'eclaire pas comme une pierre : il passe d'un coup du reflet clair au presque noir
            float t = m.dot(JOUR) - metal + 0.24F * (h.nextFloat() - 0.5F);
            int rang = h.nextInt(8) == 0 ? h.nextInt(4) : t > 0.76F ? 0 : t > 0.40F ? 1 : t > 0 ? 1 + h.nextInt(2) : 2 + h.nextInt(2);
            tuile(l, s, p, coeur, rang, h.nextInt(4), h.nextBoolean());
            return;
        }
        float ton = Math.clamp(0.66F + 0.34F * m.dot(JOUR) + 0.08F * (h.nextFloat() - 0.5F), 0.40F, 1), u = 0.04F + 0.55F * h.nextFloat(), v = 0.04F + 0.55F * h.nextFloat(), a = Math.min(0.36F, p[0].distance(p[1])), b = Math.min(0.36F, p[1].distance(p[2]));
        facette(l, s, null, p, new float[] {u, v, u + a, v, u + a, v + b, u, v + b}, coeur, ton, 0, false);
    }

    /** Une facette de metal poli, prise dans la planche : son arete claire est du cote des deux derniers points. */
    private static void tuile(List<BakedQuad> l, TextureAtlasSprite s, Vector3f[] p, Vector3f coeur, int rang, int col, boolean retourne) {
        float u0 = (col + 0.03F) / 4, u1 = (col + 0.97F) / 4, v0 = (rang + 0.03F) / 4, v1 = (rang + 0.97F) / 4, a = retourne ? u1 : u0, b = retourne ? u0 : u1;
        facette(l, s, null, p, new float[] {a, v1, b, v1, b, v0, a, v0}, coeur, 1, ECLAT[rang], false);
    }

    /** Un lingot : ses flancs penchent, une arete claire court tout autour du dessus, qui porte son poincon. */
    private static void lingot(List<BakedQuad> l, TextureAtlasSprite s, TextureAtlasSprite dessus, java.util.Random h, float cx, float y, float cz, float rx, float haut, float rz) {
        float ep = Math.min(rx, rz), pente = ep * 0.24F, vif = ep * 0.14F;
        float[][] n = {{y, 0}, {y + haut - vif, pente}, {y + haut, pente + vif}};
        Vector3f[][] p = new Vector3f[3][];
        for (int k = 0; k < 3; k++) {
            float a = rx - n[k][1], b = rz - n[k][1];
            p[k] = new Vector3f[] {new Vector3f(cx - a, n[k][0], cz + b), new Vector3f(cx + a, n[k][0], cz + b), new Vector3f(cx + a, n[k][0], cz - b), new Vector3f(cx - a, n[k][0], cz - b)};
        }
        Vector3f coeur = new Vector3f(cx, y + haut * 0.4F, cz);
        for (int i = 0; i < 4; i++) {
            int j = (i + 1) % 4;
            tuile(l, s, new Vector3f[] {p[0][i], p[0][j], p[1][j], p[1][i]}, coeur, i == 2 ? 3 : i == 3 ? 2 + h.nextInt(2) : 1 + h.nextInt(2), h.nextInt(4), h.nextBoolean());
            tuile(l, s, new Vector3f[] {p[1][i], p[1][j], p[2][j], p[2][i]}, coeur, 0, h.nextInt(4), h.nextBoolean());
        }
        facette(l, dessus, null, p[2], rx >= rz ? new float[] {0, 1, 1, 1, 1, 0, 0, 0} : new float[] {0, 0, 0, 1, 1, 1, 1, 0}, coeur, 1, 13, false);
    }

    private static Vector3f normale(Vector3f[] p) {
        Vector3f m = new Vector3f(p[2]).sub(p[0]).cross(new Vector3f(p[3]).sub(p[1]));
        return m.lengthSquared() < 1e-12F ? new Vector3f(0, 1, 0) : m.normalize();
    }

    /** Quatre points a la suite ; on les retourne s'il le faut pour qu'ils regardent a l'oppose du coeur. d : le cote du bloc dont la facette prend la lumiere, ou null pour le plus proche. */
    private static void facette(List<BakedQuad> l, TextureAtlasSprite s, Direction d, Vector3f[] p, float[] uv, Vector3f coeur, float ton, int lueur, boolean occulte) {
        Vector3f m = normale(p);
        boolean tourne = m.dot(new Vector3f(p[0]).add(p[2]).mul(0.5F).sub(coeur)) < 0;
        if (tourne) m.negate();
        QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
        q.setSprite(s);
        q.setDirection(d != null ? d : Direction.getNearest(m.x, m.y, m.z));
        q.setShade(occulte);
        q.setHasAmbientOcclusion(occulte);
        q.setTintIndex(-1);
        int c = Math.round(255 * ton);
        for (int i = 0; i < 4; i++) {
            int j = tourne ? 3 - i : i;
            q.addVertex(p[j].x, p[j].y, p[j].z).setColor(c, c, c, 255).setUv(s.getU(Math.clamp(uv[j * 2], 0, 1)), s.getV(Math.clamp(uv[j * 2 + 1], 0, 1))).setNormal(m.x, m.y, m.z);
        }
        BakedQuad b = q.bakeQuad();
        if (lueur > 0) for (int k = 0; k < 4; k++) b.getVertices()[k * 8 + 6] = net.minecraft.client.renderer.LightTexture.pack(lueur, 0);
        l.add(b);
    }

    /** Un meuble et ses cailloux : une caisse, un wagonnet, un seau pleins de minerai. */
    private record Cailloux(List<net.minecraft.client.renderer.block.model.BlockElement> elements, JsonArray pierres) implements IUnbakedGeometry<Cailloux> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            List<BakedQuad> l = new java.util.ArrayList<>();
            java.util.Random h = new java.util.Random(pierres.size() * 977L + 23);
            Vector3f x = new Vector3f(1, 0, 0), y = new Vector3f(0, 1, 0), z = new Vector3f(0, 0, 1);
            for (var e : pierres) {
                JsonArray q = e.getAsJsonArray();
                float[] v = new float[6];
                for (int i = 0; i < 6; i++) v[i] = q.get(i + 1).getAsFloat() / 16;
                String m = q.get(0).getAsString();
                TextureAtlasSprite s = sprites.apply(context.getMaterial(m));
                if (m.startsWith("L")) lingot(l, s, sprites.apply(context.getMaterial("D" + m.substring(1))), h, v[0], v[1], v[2], v[3], v[4], v[5]);
                else caillou(l, s, h, new Vector3f(v[0], v[1], v[2]), x, y, z, v[3], v[4], v[5], m.equals("Ob") || m.equals("Ab") ? 0 : m.equals("Oa") ? 0.22F : -1);
            }
            net.neoforged.neoforge.client.model.QuadTransformers.applying(state.getRotation().blockCenterToCorner()).processInPlace(l);
            return new CaillouxModel(new net.neoforged.neoforge.client.model.ElementsModel(elements).bake(context, baker, sprites, state, overrides), List.copyOf(l));
        }
    }

    private record CaillouxModel(BakedModel meuble, List<BakedQuad> pierres) implements IDynamicBakedModel {
        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            List<BakedQuad> l = meuble.getQuads(state, side, rand, ModelData.EMPTY, type);
            if (side != null) return l;
            List<BakedQuad> r = new java.util.ArrayList<>(l);
            r.addAll(pierres);
            return r;
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return meuble.getRenderTypes(state, rand, ModelData.EMPTY); }

        @Override
        public boolean useAmbientOcclusion() { return meuble.useAmbientOcclusion(); }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return meuble.getParticleIcon(ModelData.EMPTY); }

        @Override
        public ItemTransforms getTransforms() { return meuble.getTransforms(); }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ le vieux fer : gris en haut, rouille en bas, d'un seul degrade sur toute la hauteur de la grille ou de la chaine
    private record Rouille(List<net.minecraft.client.renderer.block.model.BlockElement> elements, List<String> famille) implements IUnbakedGeometry<Rouille> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            return new RouilleModel(new net.neoforged.neoforge.client.model.ElementsModel(elements).bake(context, baker, sprites, state, overrides), famille);
        }
    }

    /** Ou l'on est dans la grille : combien de barreaux dessous, combien en tout. */
    private record Hauteur(BlockPos pos, int dessous, int tout) {}

    private static final ModelProperty<Hauteur> HAUTEUR = new ModelProperty<>();

    private record RouilleModel(BakedModel fer, List<String> famille) implements IDynamicBakedModel {
        /** De haut en bas : le fer gris, le fer pique, la rouille, la rouille sombre du pied. */
        private static final float[][] TEINTES = {{0, 126, 124, 128}, {0.40F, 124, 117, 115}, {0.78F, 128, 98, 80}, {1, 110, 74, 56}};
        private static final int MAX = 12;

        private boolean pareil(BlockState s) {
            ResourceLocation n = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock());
            return n.getNamespace().equals(OnePieceMod.MODID) && famille.stream().anyMatch(n.getPath()::startsWith);
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) {
            int b = 0, h = 0;
            while (b < MAX && pareil(level.getBlockState(pos.below(b + 1)))) b++;
            while (h < MAX && pareil(level.getBlockState(pos.above(h + 1)))) h++;
            return ModelData.builder().with(HAUTEUR, new Hauteur(pos.immutable(), b, b + h + 1)).build();
        }

        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            List<BakedQuad> l = fer.getQuads(state, side, rand, ModelData.EMPTY, type);
            if (l.isEmpty()) return l;
            Hauteur ou = data.get(HAUTEUR);
            if (ou == null) ou = new Hauteur(BlockPos.ZERO, 0, 1);
            List<BakedQuad> r = new java.util.ArrayList<>(l.size());
            for (BakedQuad q : l) r.add(q.getSprite().contents().name().getPath().endsWith("fer_use") ? teint(q, ou) : q);
            return r;
        }

        private static BakedQuad teint(BakedQuad q, Hauteur ou) {
            int[] v = q.getVertices().clone();
            int pas = v.length / 4;
            for (int i = 0; i < 4; i++) {
                float x = Float.intBitsToFloat(v[i * pas]) + ou.pos.getX(), y = Float.intBitsToFloat(v[i * pas + 1]), z = Float.intBitsToFloat(v[i * pas + 2]) + ou.pos.getZ();
                // elle ne monte pas partout aussi haut : une houle lente, qui passe d'un bloc a l'autre sans couture
                double houle = 0.09 * Math.sin(x * 0.9 + z * 0.7) + 0.05 * Math.sin(x * 2.3 - z * 1.9 + 1);
                v[i * pas + 3] = couleur((float) Math.clamp(1 - (ou.dessous + y) / ou.tout + houle, 0, 1));
            }
            return new BakedQuad(v, q.getTintIndex(), q.getDirection(), q.getSprite(), q.isShade(), q.hasAmbientOcclusion());
        }

        private static int couleur(float t) {
            int k = 1;
            while (k < TEINTES.length - 1 && t > TEINTES[k][0]) k++;
            float[] a = TEINTES[k - 1], b = TEINTES[k];
            float f = (t - a[0]) / (b[0] - a[0]);
            int c = 0xFF;
            for (int i = 3; i > 0; i--) c = c << 8 | Math.min(255, Math.round((a[i] + (b[i] - a[i]) * f) * 1.16F));   // l'image est un peu sous le blanc
            return c;
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return fer.getRenderTypes(state, rand, ModelData.EMPTY); }

        @Override
        public boolean useAmbientOcclusion() { return fer.useAmbientOcclusion(); }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return fer.getParticleIcon(ModelData.EMPTY); }

        @Override
        public ItemTransforms getTransforms() { return fer.getTransforms(); }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ l'ecume : une seule facette a fleur d'eau, dont l'image suit la distance au rivage
    private record Vague() implements IUnbakedGeometry<Vague> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            return new VagueModel(sprites.apply(context.getMaterial("all")));
        }
    }

    private record VagueModel(TextureAtlasSprite s) implements IDynamicBakedModel {
        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) { return ModelData.builder().with(PLACE, pos.immutable()).build(); }

        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            if (side != null || state == null || !state.hasProperty(Nature.Ecume.A)) return List.of();
            int[] v = {state.getValue(Nature.Ecume.A), state.getValue(Nature.Ecume.B), state.getValue(Nature.Ecume.C), state.getValue(Nature.Ecume.D)};   // (0,0) (0,1) (1,1) (1,0)
            BlockPos p = data.get(PLACE);
            boolean enZ = Math.abs(v[2] + v[3] - v[0] - v[1]) > Math.abs(v[1] + v[2] - v[0] - v[3]);   // la greve court du nord au sud
            int case_ = p == null ? 0 : Math.floorMod(enZ ? p.getZ() : p.getX(), 4);
            float y = state.getValue(Nature.Ecume.SABLE) ? .015F : -.06F;
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            q.setSprite(s);
            q.setDirection(Direction.UP);
            q.setShade(false);
            q.setHasAmbientOcclusion(false);
            q.setTintIndex(-1);
            for (int i = 0; i < 4; i++) {
                int x = i > 1 ? 1 : 0, z = i == 1 || i == 2 ? 1 : 0;
                q.addVertex(x, y, z).setColor(255, 255, 255, 255).setUv(s.getU((case_ + (enZ ? z : x)) / 4F), s.getV(v[i] / 8F)).setNormal(0, 1, 0);
            }
            return List.of(q.bakeQuad());
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return ChunkRenderTypeSet.of(RenderType.cutout()); }

        @Override
        public boolean useAmbientOcclusion() { return false; }

        @Override
        public boolean isGui3d() { return false; }

        @Override
        public boolean usesBlockLight() { return false; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return s; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ les arbres sculptes : chaque morceau a ses faces toutes faites (world/Arbres)
    private record Sculpture(float[] nuance, int tons) implements IUnbakedGeometry<Sculpture> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            TextureAtlasSprite[] tex = new TextureAtlasSprite[4];
            for (int i = 0; i < 4; i++) tex[i] = sprites.apply(context.getMaterial("m" + i));
            int[][] bois = new int[6][tons + 1], feuille = new int[6][tons + 1];   // rgb d'avance : l'ombre d'un feuillage se charge de couleur au lieu de griser
            for (int d = 0; d < 6; d++) for (int t = 0; t <= tons; t++) {
                int g = Math.clamp(Math.round(255F * t / tons * OMBRE[d]), 0, 255);
                bois[d][t] = g << 16 | g << 8 | g;
                for (float k : nuance) feuille[d][t] = feuille[d][t] << 8 | Math.clamp(Math.round(255 * (float) Math.pow((float) t / tons * OMBRE_FEUILLE[d], k)), 0, 255);
            }
            return new ArbreModel(tex, bois, feuille);
        }
    }

    private static final float[] OMBRE_FEUILLE = {.70F, .70F, .56F, 1, .85F, .85F};
    /** Un quart de tour envoie -x sur -z, +x sur +z, -z sur +x, +z sur -x. */
    private static final int[] TOURNE = {4, 5, 2, 3, 1, 0};

    private record ArbreModel(TextureAtlasSprite[] tex, int[][] bois, int[][] feuille) implements IDynamicBakedModel {
        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource rand, ModelData data, RenderType type) {
            if (side != null || state == null || !(state.getBlock() instanceof Arbres.Bloc bloc)) return List.of();
            Arbres.Morceau m = bloc.morceau(state);
            if (m == null) return List.of();
            byte[] f = m.faces();
            int tour = bloc.tour(state), graine = state.hashCode();
            List<BakedQuad> out = new ArrayList<>(f.length / 3);
            QuadBakingVertexConsumer q = new QuadBakingVertexConsumer();
            for (int i = 0; i < f.length; i += 3) {
                if (type != null && (type == RenderType.cutoutMipped()) != ((f[i + 2] >> 4 & 1) == 1)) continue;   // feuilles (1) et fleurs (3) : des images trouees
                int d = f[i] & 7, ax = d >> 1, c = f[i + 2] >> 4 & 3, face = d;
                float plan = (f[i] >> 3 & 7) / 4F, u0 = (f[i + 1] & 3) / 4F, u1 = u0 + ((f[i + 1] >> 2 & 3) + 1) / 4F, v0 = (f[i + 1] >> 4 & 3) / 4F, v1 = v0 + ((f[i + 1] >> 6 & 3) + 1) / 4F;
                for (int t = 0; t < tour; t++) face = TOURNE[face];
                int rgb = (c == 1 ? feuille : bois)[face][f[i + 2] & 15];
                boolean inverse = d == 1 || d == 3 || d == 4, retourne = (i / 3 + graine & 1) == 0;
                TextureAtlasSprite s = tex[c];
                Vec3i n = SENS[face].getNormal();
                q.setSprite(s);
                q.setShade(false);
                q.setHasAmbientOcclusion(false);
                q.setTintIndex(c == 1 ? 0 : -1);
                q.setDirection(SENS[face]);
                for (int k = 0; k < 4; k++) {
                    int e = inverse ? 3 - k : k;
                    float u = e == 1 || e == 2 ? u1 : u0, v = e > 1 ? v1 : v0, x = ax == 0 ? plan : u, y = ax == 1 ? plan : v, z = ax == 0 ? u : ax == 1 ? v : plan;
                    for (int t = 0; t < tour; t++) {
                        float a = 1 - z;
                        z = x;
                        x = a;
                    }
                    q.addVertex(x, y, z).setColor(rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255, 255).setUv(s.getU(retourne ? 1 - u : u), s.getV(1 - v)).setNormal(n.getX(), n.getY(), n.getZ());
                }
                out.add(q.bakeQuad());
            }
            return out;
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource rand, ModelData data) { return ChunkRenderTypeSet.of(RenderType.solid(), RenderType.cutoutMipped()); }

        @Override
        public boolean useAmbientOcclusion() { return false; }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return tex[0]; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }

    // ------------------------------------------------------------------ le bois pose case par case (racines, troncs tombes, bambous), en petits cubes
    private record Bois(int essence) implements IUnbakedGeometry<Bois> {
        @Override
        public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides overrides) {
            return new Calcule(essence, sprites.apply(context.getMaterial("bois")));
        }
    }

    private static final ModelProperty<List<BakedQuad>> FACETTES = new ModelProperty<>();

    /** essence : 1 cerisier, 2 olivier, 3 pin, 4 cypres, 5 erable, 6 figuier, 7 bambou. */
    private record Calcule(int essence, TextureAtlasSprite sprite) implements IDynamicBakedModel {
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

    private static final int[][] COTE = {{-1, 0, 0}, {1, 0, 0}, {0, -1, 0}, {0, 1, 0}, {0, 0, -1}, {0, 0, 1}};
    private static final Direction[] SENS = {Direction.WEST, Direction.EAST, Direction.DOWN, Direction.UP, Direction.NORTH, Direction.SOUTH};
    private static final float[] OMBRE = {.6F, .6F, .5F, 1, .8F, .8F};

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
            h = (h ^ h >>> 16) * 0x85EBCA6B;
            h = (h ^ h >>> 13) * 0xC2B2AE35;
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

        /** Un hasard par petit cube : m cubes par bloc, (a, b, c) compte depuis cette case. */
        private float alea(int m, int a, int b, int c, int k) {
            int h = (o.getX() * m + a + k * 31) * 374761393 + (o.getY() * m + b - k * 17) * 668265263 + (o.getZ() * m + c + k * 7) * 1274126177;
            h = (h ^ h >>> 16) * 0x85EBCA6B;
            h = (h ^ h >>> 13) * 0xC2B2AE35;
            return ((h ^ h >>> 16) >>> 8 & 1023) / 1023F;
        }

        private boolean plein(int x, int y, int z) { return at(x, y, z).canOcclude(); }

        /** Un rectangle face au cote d, dans le plan donne ; u : z pour l'axe x, x sinon ; v : z pour l'axe y, y sinon. L'image colle au bloc. */
        private void rect(int d, float plan, float u0, float u1, float v0, float v1, float r, float g, float b) {
            pan(d, plan, u0, u1, v0, v1, u0 - Mth.floor(u0 + 1e-4F), u1 - Mth.floor(u0 + 1e-4F), v0 - Mth.floor(v0 + 1e-4F), v1 - Mth.floor(v0 + 1e-4F), r, g, b);
        }

        private void pan(int d, float plan, float u0, float u1, float v0, float v1, float s0, float s1, float t0, float t1, float r, float g, float b) {
            int ax = d >> 1;
            float k = OMBRE[d] * 255;
            // u ^ v regarde vers -x, -y, +z : on inverse le tour pour les autres cotes
            boolean inverse = d == 1 || d == 3 || d == 4;
            cuisson.setSprite(sprite);
            cuisson.setShade(false);
            cuisson.setHasAmbientOcclusion(false);
            cuisson.setTintIndex(-1);
            cuisson.setDirection(SENS[d]);
            for (int i = 0; i < 4; i++) {
                int q = inverse ? 3 - i : i;
                boolean h = q == 1 || q == 2, w = q > 1;
                float u = h ? u1 : u0, v = w ? v1 : v0, s = h ? s1 : s0, t = w ? t1 : t0;
                if (ax == 0) cuisson.addVertex(plan, v, u);
                else if (ax == 1) cuisson.addVertex(u, plan, v);
                else cuisson.addVertex(u, v, plan);
                cuisson.setColor(ton(r * k), ton(g * k), ton(b * k), 255).setUv(sprite.getU(s), sprite.getV(1 - t)).setNormal(COTE[d][0], COTE[d][1], COTE[d][2]);
            }
            out.add(cuisson.bakeQuad());
        }

        private static int ton(float v) { return Math.clamp(Math.round(v), 0, 255); }

        List<BakedQuad> dessine() {
            if (essence == 7) canne();
            else bois();
            return out;
        }

        // ---------------------------------------------------------- le bois
        /** Le trajet d'une case a sa voisine : quatre points au plus, avec leur grosseur, et la boite qui les contient. */
        private final class Seg {
            final Vector3f[] p = new Vector3f[4];
            final float[] r = new float[4];
            final float pas;
            int n;
            final Vector3f b0, b1;

            Seg(int x, int y, int z) {
                Noeud s = noeud(x, y, z);
                pas = s.rayon >= 5 ? .5F : .25F;
                int k = s.parent;
                Vector3f c0, a0;
                float r0;
                if (k != 13 && branche(at(x + dx(k), y + dy(k), z + dz(k)))) {
                    Noeud q = noeud(x + dx(k), y + dy(k), z + dz(k));
                    c0 = q.p;
                    if (q.fils != null && q.fils[0] == x && q.fils[1] == y && q.fils[2] == z) {
                        a0 = q.axe;
                        r0 = q.r;
                    } else {
                        a0 = unit(new Vector3f(s.p).sub(q.p));
                        r0 = Math.min(q.r, s.r * 1.3F);
                    }
                } else {
                    c0 = new Vector3f(s.p).sub(0, 1, 0);
                    a0 = new Vector3f(0, 1, 0);
                    r0 = s.r * 1.15F;
                }
                float l = s.p.distance(c0);
                for (int i = 0; i < 3; i++) {
                    float t = i * .5F, t2 = t * t, t3 = t2 * t;
                    p[n] = new Vector3f(c0).mul(2 * t3 - 3 * t2 + 1).add(new Vector3f(a0).mul(l * (t3 - 2 * t2 + t))).add(new Vector3f(s.p).mul(3 * t2 - 2 * t3)).add(new Vector3f(s.axe).mul(l * (t3 - t2)));
                    r[n++] = r0 + (s.r - r0) * t;
                }
                if (s.fils == null) {
                    Vector3f d = unit(new Vector3f(s.p).sub(c0));
                    p[n] = plein(x, y - 1, z) ? new Vector3f(s.p).add(d.x * .6F, -.5F, d.z * .6F) : new Vector3f(d).mul(.5F).add(s.p);
                    r[n++] = s.r * .6F;
                }
                float m = 0;
                b0 = new Vector3f(p[0]);
                b1 = new Vector3f(p[0]);
                for (int i = 0; i < n; i++) {
                    m = Math.max(m, r[i]);
                    b0.min(p[i]);
                    b1.max(p[i]);
                }
                m = Math.max(m * 1.12F, pas * .72F);
                b0.sub(m, m, m);
                b1.add(m, m, m);
            }

            /** Le petit cube de cette branche qui contient ce point est-il du bois ? */
            boolean dedans(float x, float y, float z) {
                int a = Mth.floor(x / pas + 1e-3F), b = Mth.floor(y / pas + 1e-3F), c = Mth.floor(z / pas + 1e-3F);
                float ox = (a + .5F) * pas, oy = (b + .5F) * pas, oz = (c + .5F) * pas;
                if (ox < b0.x || oy < b0.y || oz < b0.z || ox > b1.x || oy > b1.y || oz > b1.z) return false;
                float bruit = 1 + .20F * (alea(pas > .3F ? 2 : 4, a, b, c, 9) - .5F);
                for (int i = 0; i + 1 < n; i++) {
                    float dx = p[i + 1].x - p[i].x, dy = p[i + 1].y - p[i].y, dz = p[i + 1].z - p[i].z, wx = ox - p[i].x, wy = oy - p[i].y, wz = oz - p[i].z;
                    float l = dx * dx + dy * dy + dz * dz, t = l < 1e-9F ? 0 : Math.clamp((wx * dx + wy * dy + wz * dz) / l, 0, 1);
                    float ex = wx - dx * t, ey = wy - dy * t, ez = wz - dz * t, k = Math.max((r[i] + (r[i + 1] - r[i]) * t) * bruit, pas * .62F);
                    if (ex * ex + ey * ey + ez * ez <= k * k) return true;
                }
                return false;
            }
        }

        private void bois() {
            BlockState ici = at(0, 0, 0);
            int k = ici.getValue(Branche.PARENT);
            Seg g = new Seg(0, 0, 0), pere = k != 13 && branche(at(dx(k), dy(k), dz(k))) ? new Seg(dx(k), dy(k), dz(k)) : null;
            List<Seg> fils = new ArrayList<>();
            for (int i = 0; i < 27; i++) {
                if (i == 13) continue;
                BlockState s = at(dx(i), dy(i), dz(i));
                if (branche(s) && s.getValue(Branche.PARENT) == 26 - i && (s.getValue(Branche.RAYON) >= 5 ? .5F : .25F) >= g.pas) fils.add(new Seg(dx(i), dy(i), dz(i)));
            }
            float q = g.pas;
            int m = q > .3F ? 2 : 4, a0 = Mth.floor(g.b0.x / q), b0 = Mth.floor(g.b0.y / q), c0 = Mth.floor(g.b0.z / q);
            int na = Mth.floor(g.b1.x / q) - a0 + 1, nb = Mth.floor(g.b1.y / q) - b0 + 1, nc = Mth.floor(g.b1.z / q) - c0 + 1;
            byte[] s = new byte[(na + 2) * (nb + 2) * (nc + 2)];   // 0 vide, 1 a dessiner, 2 cache
            for (int a = -1; a <= na; a++) for (int b = -1; b <= nb; b++) for (int c = -1; c <= nc; c++) {
                float x = (a + a0 + .5F) * q, y = (b + b0 + .5F) * q, z = (c + c0 + .5F) * q;
                byte e = 0;
                if (pere != null && pere.dedans(x, y, z)) e = 2;
                else if (g.dedans(x, y, z)) e = (byte) (plein(Mth.floor(x), Mth.floor(y), Mth.floor(z)) ? 2 : 1);
                else for (Seg f : fils) if (f.dedans(x, y, z)) {
                    e = 2;
                    break;
                }
                s[((a + 1) * (nb + 2) + b + 1) * (nc + 2) + c + 1] = e;
            }
            boolean[] vu = new boolean[na * nb * nc];
            for (int d = 0; d < 6; d++) {
                int ax = d >> 1, saut = (COTE[d][0] * (nb + 2) + COTE[d][1]) * (nc + 2) + COTE[d][2];
                for (int a = 0; a < na; a++) for (int b = 0; b < nb; b++) for (int c = 0; c < nc; c++) {
                    int i = ((a + 1) * (nb + 2) + b + 1) * (nc + 2) + c + 1;
                    vu[(a * nb + b) * nc + c] = s[i] == 1 && s[i + saut] == 0;
                }
                int pu = ax == 0 ? 1 : nb * nc, pv = ax == 1 ? 1 : nc;
                for (int a = 0; a < na; a++) for (int b = 0; b < nb; b++) for (int c = 0; c < nc; c++) {
                    int i = (a * nb + b) * nc + c;
                    if (!vu[i]) continue;
                    int u = ax == 0 ? c + c0 : a + a0, v = ax == 1 ? c + c0 : b + b0, fu = ax == 0 ? nc + c0 : na + a0, fv = ax == 1 ? nc + c0 : nb + b0, l = 1, h = 1;
                    fu = Math.min(fu, (Math.floorDiv(u, m) + 1) * m);
                    fv = Math.min(fv, (Math.floorDiv(v, m) + 1) * m);
                    while (u + l < fu && vu[i + pu * l]) l++;
                    haut:
                    while (v + h < fv) {
                        for (int w = 0; w < l; w++) if (!vu[i + pu * w + pv * h]) break haut;
                        h++;
                    }
                    for (int w = 0; w < l; w++) for (int e = 0; e < h; e++) vu[i + pu * w + pv * e] = false;
                    float t = .84F + .24F * alea(m, a + a0, b + b0, c + c0, 11);
                    boolean mousse = d == 3 && m == 2 && essence <= 3 && alea(m, a + a0, b + b0, c + c0, 13) < .45F;
                    int plan = (ax == 0 ? a + a0 : ax == 1 ? b + b0 : c + c0) + (d & 1);
                    rect(d, plan * q, u * q, (u + l) * q, v * q, (v + h) * q, mousse ? t * .74F : t, mousse ? t * 1.08F : t, mousse ? t * .56F : t);
                }
            }
        }

        /** Un chaume de bambou : un fut carre et droit, un anneau en haut de chaque case. */
        private void canne() {
            Noeud s = noeud(0, 0, 0);
            float w = (s.r > .2F ? .375F : s.r > .12F ? .25F : .1875F) / 2, t = .92F + .14F * alea(0, 0, 0, 6);
            float x = Mth.floor((.5F + .44F * (alea(1, 0, -o.getY(), 0, 5) - .5F)) * 16) / 16F, z = Mth.floor((.5F + .44F * (alea(1, 0, -o.getY(), 0, 6) - .5F)) * 16) / 16F;
            boite(x, z, w, 0, 1, t, .5F - w, .5F + w, 0, 1, s.fils == null);
            boite(x, z, w + .03125F, .893F, .987F, 1, .3F, .7F, .9375F, 1, true);
        }

        private void boite(float x, float z, float w, float y0, float y1, float t, float s0, float s1, float t0, float t1, boolean bouts) {
            for (int d = 0; d < 6; d++) {
                int ax = d >> 1;
                if (ax == 1) {
                    if (bouts) pan(d, d == 3 ? y1 : y0, x - w, x + w, z - w, z + w, s0, s1, .94F, 1, t, t, t);
                } else pan(d, (ax == 0 ? x : z) + ((d & 1) == 0 ? -w : w), (ax == 0 ? z : x) - w, (ax == 0 ? z : x) + w, y0, y1, s0, s1, t0, t1, t, t, t);
            }
        }
    }

    private Vegetation() {}
}
