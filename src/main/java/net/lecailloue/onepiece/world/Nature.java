package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** La nature d'Elyshimasi (onepiece_nature.json, ecrit par tools/vege/ecrire.py) : arbres sculptes (Arbres), branches, feuillages, plantes et rochers. Le dessin est dans client/Vegetation. */
public final class Nature {
    /** Un bloc et sa fiche : genre, teintes... */
    public record Fiche(DeferredBlock<Block> block, JsonObject json) {}

    public static final Map<String, Fiche> TOUT = new LinkedHashMap<>();

    /** Les grosseurs de branche, en blocs. */
    public static final float[] RAYONS = {.055F, .08F, .115F, .16F, .23F, .32F, .44F, .60F, .80F, 1.05F, 1.35F, 1.75F, 2.25F, 2.9F};

    static void register(Consumer<DeferredItem<?>> tab) {
        try (var in = Nature.class.getResourceAsStream("/onepiece_nature.json")) {
            for (var element : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                JsonObject o = element.getAsJsonObject();
                String name = o.get("name").getAsString(), genre = o.get("genre").getAsString();
                Supplier<BlockBehaviour.Properties> mou = () -> BlockBehaviour.Properties.of().sound(SoundType.GRASS).noOcclusion().ignitedByLava()
                        .isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false);
                Supplier<Block> make = switch (genre) {
                    case "branche" -> () -> new Branche(mou.get().sound(SoundType.WOOD).strength(1.2F));
                    case "arbre" -> () -> Arbres.Bloc.cree(o.get("pierre").getAsBoolean() ? BlockBehaviour.Properties.of().sound(SoundType.STONE).strength(3, 8).noOcclusion().noLootTable()
                            : mou.get().sound(o.get("bruit").getAsBoolean() ? SoundType.CHERRY_WOOD : SoundType.WOOD).strength(1.2F).noLootTable(), o);
                    case "corps" -> () -> new Corps(mou.get().sound(SoundType.WOOD).strength(1.2F).noLootTable());
                    case "feuillage" -> () -> new Feuillage(mou.get().sound(SoundType.CHERRY_LEAVES).strength(.2F));
                    case "mur" -> () -> new TownBlocks.Facing(mou.get().instabreak().noCollission(), o.getAsJsonArray("boite"));
                    case "ecume" -> () -> new Ecume(BlockBehaviour.Properties.of().noCollission().noOcclusion().replaceable().instabreak().noLootTable().sound(SoundType.POWDER_SNOW).pushReaction(PushReaction.DESTROY));
                    case "feu" -> () -> new Feu(BlockBehaviour.Properties.of().sound(SoundType.LANTERN).strength(-1, 3600000).noLootTable().noOcclusion().lightLevel(b -> b.getValue(Feu.LIT) ? o.get("lum").getAsInt() : 0)
                            .isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false), o.getAsJsonArray("boite"), true);
                    case "vent" -> () -> new Feu(BlockBehaviour.Properties.of().sound(SoundType.LANTERN).strength(-1, 3600000).noLootTable().noOcclusion().lightLevel(b -> b.getValue(Feu.LIT) ? o.get("lum").getAsInt() : 0)
                            .isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false), o.getAsJsonArray("boite"), true, true);
                    case "rite" -> () -> new Rite(BlockBehaviour.Properties.of().sound(name.startsWith("perle") ? SoundType.AMETHYST : SoundType.LANTERN).strength(-1, 3600000).noLootTable().noOcclusion().lightLevel(b -> b.getValue(Rite.LIT) ? o.get("lum").getAsInt() : 0)
                            .isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false), o.getAsJsonArray("boite"), name.startsWith("perle"));
                    case "coffre" -> () -> {
                        boolean roi = name.equals("coffre_roi");
                        BlockBehaviour.Properties p = BlockBehaviour.Properties.of().sound(roi ? SoundType.STONE : SoundType.WOOD).noOcclusion().lightLevel(b -> o.get("lum").getAsInt())
                                .isValidSpawn((s, l, q, t) -> false).isSuffocating((s, l, q) -> false).isViewBlocking((s, l, q) -> false);
                        return new Coffre(roi ? p.strength(-1, 3600000).noLootTable() : p.strength(2.5F, 6), o.getAsJsonArray("boite"), roi);
                    };
                    case "sculpt" -> () -> new Sculpt((o.has("scelle") ? BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.STONE).noOcclusion().pushReaction(PushReaction.BLOCK) : o.has("cases") ? BlockBehaviour.Properties.of().strength(2, 6) : BlockBehaviour.Properties.of().strength(2, 6).noLootTable()).sound(SoundType.STONE).noOcclusion().lightLevel(b -> o.get("lum").getAsInt())
                            .isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false), o);
                    case "pierre" -> () -> Plante.cree(BlockBehaviour.Properties.of().sound(SoundType.STONE).strength(1.5F, 6).noOcclusion(), o);
                    case "herbe" -> () -> Plante.cree(mou.get().instabreak().noCollission().offsetType(BlockBehaviour.OffsetType.XZ), o);
                    default -> () -> Plante.cree(mou.get().instabreak().noCollission(), o);
                };
                DeferredBlock<Block> block = OnePieceMod.BLOCKS.register(name, make);
                TOUT.put(name, new Fiche(block, o));
                if (genre.equals("coffre")) TownBlocks.COFFRES.add(block);
                if (!genre.equals("corps") && !genre.equals("ecume") && !genre.equals("arbre") && (!genre.equals("sculpt") || o.has("cases"))) tab.accept(OnePieceMod.ITEMS.registerSimpleBlockItem(block));
            }
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_nature.json illisible", e);
        }
    }

    /** Une plante a fleurs : les papillons s'y posent. */
    public static boolean fleurie(BlockState state) {
        if (state.is(net.minecraft.tags.BlockTags.FLOWERS)) return true;
        return state.getBlock() instanceof Plante && FLEURS.contains(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath());
    }

    private static final java.util.Set<String> FLEURS = java.util.Set.of("lavande_ely", "lavande_jeune", "marguerites_ely", "boutons_or", "coquelicots", "lys_ely", "campanules", "oeillets", "genet_ely", "thym",
            "azalee_ely", "azalee_pale", "camelia", "laurier_rose", "romarin");

    /** Une case de branche : elle tient a sa voisine « parent » (une des 26, 13 = le pied) et mesure RAYONS[rayon]. Le dessin relie les cases par un bois rond et courbe. */
    public static final class Branche extends Block {
        public static final IntegerProperty PARENT = IntegerProperty.create("parent", 0, 26), RAYON = IntegerProperty.create("rayon", 0, 13);
        private static final VoxelShape[] SHAPES = new VoxelShape[14];

        static {
            for (int i = 0; i < 14; i++) {
                double r = Math.min(8, Math.max(2, RAYONS[i] * 16));
                SHAPES[i] = Block.box(8 - r, 8 - r, 8 - r, 8 + r, 8 + r, 8 + r);
            }
        }

        Branche(Properties properties) {
            super(properties);
            registerDefaultState(defaultBlockState().setValue(PARENT, 13).setValue(RAYON, 4));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(PARENT, RAYON); }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            Direction d = context.getClickedFace().getOpposite();
            return defaultBlockState().setValue(PARENT, (d.getStepY() + 1) * 9 + (d.getStepZ() + 1) * 3 + d.getStepX() + 1);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return SHAPES[state.getValue(RAYON)]; }

        @Override
        protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return state.getValue(RAYON) < 4 ? Shapes.empty() : SHAPES[state.getValue(RAYON)];
        }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    /** L'interieur d'un gros tronc : rien a voir, mais on ne passe pas. */
    static final class Corps extends Block {
        Corps(Properties properties) { super(properties); }

        @Override
        protected RenderShape getRenderShape(BlockState state) { return RenderShape.INVISIBLE; }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    /** L'ecume au bord de la mer : la distance au rivage aux quatre coins de la case, de 0 (sur le sable) a 8 (au large). La vague est dans l'image. */
    public static final class Ecume extends Block {
        public static final IntegerProperty A = IntegerProperty.create("a", 0, 8), B = IntegerProperty.create("b", 0, 8), C = IntegerProperty.create("c", 0, 8), D = IntegerProperty.create("d", 0, 8);
        public static final BooleanProperty SABLE = BooleanProperty.create("sable");

        Ecume(Properties properties) {
            super(properties);
            registerDefaultState(defaultBlockState().setValue(A, 4).setValue(B, 4).setValue(C, 4).setValue(D, 4).setValue(SABLE, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(A, B, C, D, SABLE); }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return Shapes.empty(); }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    /** Une case d'une statue ou d'une fontaine : la case du pied pose toutes les autres, et casser une case retire l'ensemble. */
    static final class Sculpt extends TownBlocks.Facing {
        private final JsonObject json;

        Sculpt(Properties properties, JsonObject json) {
            super(properties, json.getAsJsonArray("boite"));
            this.json = json;
        }

        /** La porte du roi dit ce qu'elle attend. */
        @Override
        protected net.minecraft.world.InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, net.minecraft.world.phys.BlockHitResult hit) {
            if (!json.has("scelle")) return net.minecraft.world.InteractionResult.PASS;
            if (level instanceof net.minecraft.server.level.ServerLevel server) player.displayClientMessage(FeuxSacres.compte(server), true);
            return net.minecraft.world.InteractionResult.sidedSuccess(level.isClientSide);
        }

        /** Les autres cases, tournees comme la sculpture. */
        private void cases(BlockPos pos, BlockState state, BiConsumer<BlockPos, BlockState> f) {
            JsonArray c = json.getAsJsonArray("case");
            Direction face = state.getValue(FACING);
            BlockPos pied = pos.subtract(tourne(c, face));
            for (var e : TOUT.get(json.get("sculpture").getAsString()).json.getAsJsonArray("cases")) {
                JsonArray a = e.getAsJsonArray();
                Block b = TOUT.get(a.get(3).getAsString()).block.get();
                BlockPos p = pied.offset(tourne(a, face));
                if (!p.equals(pos)) f.accept(p, b.defaultBlockState().hasProperty(FACING) ? b.defaultBlockState().setValue(FACING, face) : b.defaultBlockState());
            }
        }

        private static BlockPos tourne(JsonArray a, Direction face) {
            int x = a.get(0).getAsInt(), z = a.get(2).getAsInt();
            for (int i = (face.get2DDataValue() + 2) % 4; i > 0; i--) {
                int t = x;
                x = -z;
                z = t;
            }
            return new BlockPos(x, a.get(1).getAsInt(), z);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            BlockState state = super.getStateForPlacement(context);
            boolean[] libre = {true};
            cases(context.getClickedPos(), state, (p, s) -> libre[0] &= context.getLevel().getBlockState(p).canBeReplaced());
            return libre[0] ? state : null;
        }

        @Override
        public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
            if (!level.isClientSide) cases(pos, state, level::setBlockAndUpdate);
        }

        @Override
        public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
            if (!level.isClientSide) cases(pos, state, (p, s) -> {
                if (level.getBlockState(p).equals(s)) level.setBlock(p, Blocks.AIR.defaultBlockState(), 3);
            });
            return super.playerWillDestroy(level, pos, state, player);
        }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    /** Un bouquet de feuilles ou de fleurs au bout d'un rameau : il ne fane pas et fait un peu d'ombre. */
    public static final class Feuillage extends Block {
        Feuillage(Properties properties) { super(properties); }

        @Override
        protected int getLightBlock(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }
    }

    /** Une plante, un rocher, un nenuphar : une boite simple autour du modele. « bas » : posee sur une dalle, le dessin descend d'un demi-bloc. */
    static class Plante extends Block {
        protected final VoxelShape shape;

        Plante(Properties properties, JsonArray b) {
            super(properties);
            shape = Block.box(b.get(0).getAsDouble(), b.get(1).getAsDouble(), b.get(2).getAsDouble(), b.get(3).getAsDouble(), b.get(4).getAsDouble(), b.get(5).getAsDouble());
        }

        static Plante cree(Properties properties, JsonObject o) {
            return o.has("bas") && o.get("bas").getAsBoolean() ? new Basse(properties, o.getAsJsonArray("boite")) : new Plante(properties, o.getAsJsonArray("boite"));
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return shape; }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    static final class Basse extends Plante {
        public static final BooleanProperty BAS = BooleanProperty.create("bas");
        private final VoxelShape dessous;

        Basse(Properties properties, JsonArray b) {
            super(properties, b);
            dessous = shape.move(0, -.5, 0);
            registerDefaultState(defaultBlockState().setValue(BAS, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(BAS); }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            BlockState sol = context.getLevel().getBlockState(context.getClickedPos().below());
            return defaultBlockState().setValue(BAS, sol.getBlock() instanceof SlabBlock && sol.getValue(SlabBlock.TYPE) == SlabType.BOTTOM);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return state.getValue(BAS) ? dessous : shape; }
    }

    private Nature() {}
}
