package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.HalfTransparentBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RailBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** Les blocs des villes de l'ile 0 (onepiece_ville.json, ecrit par tools/ile0_blocs.py) : tuiles, chaume, crepis, volets, etendards, ailes de moulin... */
public final class TownBlocks {
    static final DeferredRegister<BlockEntityType<?>> ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, OnePieceMod.MODID);
    private static final List<DeferredBlock<Block>> MOYEUX = new ArrayList<>();
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MillBlock.Entity>> MILL = ENTITIES.register("moulin",
            () -> BlockEntityType.Builder.of(MillBlock.Entity::new, MOYEUX.stream().map(DeferredBlock::get).toArray(Block[]::new)).build(null));

    /** Les coffres des anciens (Coffre), decrits dans onepiece_nature.json. */
    static final java.util.List<DeferredBlock<Block>> COFFRES = new ArrayList<>();
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<Coffre.Entity>> COFFRE = ENTITIES.register("coffre",
            () -> BlockEntityType.Builder.of(Coffre.Entity::new, COFFRES.stream().map(DeferredBlock::get).toArray(Block[]::new)).build(null));

    private static SoundType sound(String name) {
        return switch (name) {
            case "wood" -> SoundType.WOOD;
            case "wool" -> SoundType.WOOL;
            case "grass" -> SoundType.GRASS;
            case "moss" -> SoundType.MOSS;
            case "sand" -> SoundType.SAND;
            case "gravel" -> SoundType.GRAVEL;
            case "rooted_dirt" -> SoundType.ROOTED_DIRT;
            case "vine" -> SoundType.VINE;
            case "glass" -> SoundType.GLASS;
            default -> SoundType.STONE;
        };
    }

    static void register(Consumer<DeferredItem<?>> tab) {
        try (var in = TownBlocks.class.getResourceAsStream("/onepiece_ville.json")) {
            for (var element : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                var o = element.getAsJsonObject();
                String name = o.get("name").getAsString(), kind = o.get("kind").getAsString();
                float hard = o.get("hard").getAsFloat();
                SoundType sound = sound(o.get("sound").getAsString());
                int light = o.get("light").getAsInt();
                boolean stone = sound == SoundType.STONE, solid = o.get("solid").getAsBoolean();
                JsonArray boxes = o.getAsJsonArray("boxes");
                Supplier<BlockBehaviour.Properties> base = () -> {
                    BlockBehaviour.Properties p = BlockBehaviour.Properties.of().strength(hard, stone ? 6 : hard).sound(sound).lightLevel(state -> light);
                    return stone ? p.requiresCorrectToolForDrops() : p.ignitedByLava();
                };
                JsonArray flammes = o.getAsJsonArray("flammes");
                Supplier<Block> make = flammes != null ? () -> new PetitFeu(kind.equals("meuble_mur") ? base.get().noOcclusion().noCollission() : base.get().noOcclusion(), boxes, flammes) : switch (kind) {
                    case "panneau" -> () -> new Facing(solid ? base.get().noOcclusion() : base.get().noOcclusion().noCollission(), boxes);
                    case "enseigne", "tenture", "meuble_mur", "draperie" -> () -> new Facing(base.get().noOcclusion().noCollission(), boxes);
                    case "vitre", "verriere", "jardiniere", "meuble", "planche" -> () -> new Facing(base.get().noOcclusion(), boxes);
                    case "face" -> () -> new Facing(base.get(), boxes);
                    case "plante" -> () -> new Shaped(BlockBehaviour.Properties.of().instabreak().sound(sound).noOcclusion().noCollission().offsetType(BlockBehaviour.OffsetType.XZ), boxes);
                    case "table", "tabouret", "tonneau", "sac" -> () -> new Shaped(base.get().noOcclusion(), boxes);
                    case "feu" -> () -> {
                        BlockBehaviour.Properties p = base.get().noOcclusion().lightLevel(state -> state.getValue(Feu.LIT) ? light : 0);
                        return new Feu(o.has("mur") || name.equals("feu_ancien") ? p.noCollission() : p, boxes, false);
                    };
                    case "squelette" -> () -> new Squelette(BlockBehaviour.Properties.of().strength(hard).sound(SoundType.BONE_BLOCK).noOcclusion().noCollission(), boxes);
                    case "crochet" -> () -> new Crochet(BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.CHAIN).noOcclusion().noCollission(), boxes);
                    case "coussin" -> () -> new CoussinCouronne(BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.STONE).noOcclusion().lightLevel(state -> state.getValue(CoussinCouronne.LIT) ? light : 0).pushReaction(PushReaction.BLOCK), boxes);
                    case "nid" -> () -> new NidGland(BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.WOOD).noOcclusion().lightLevel(state -> state.getValue(NidGland.LIT) ? light : 0).pushReaction(PushReaction.BLOCK), boxes);
                    case "autel_coeur" -> () -> new AutelCoeur(BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.STONE).noOcclusion().lightLevel(state -> state.getValue(AutelCoeur.LIT) ? light : 0).pushReaction(PushReaction.BLOCK), boxes);
                    case "serrure" -> () -> new Serrure(BlockBehaviour.Properties.of().strength(-1, 3600000).noLootTable().sound(SoundType.METAL).noOcclusion().lightLevel(state -> light).pushReaction(PushReaction.BLOCK), boxes);
                    case "porte" -> () -> new DoorBlock(BlockSetType.DARK_OAK, base.get().noOcclusion().pushReaction(PushReaction.DESTROY));
                    case "tronc" -> () -> new RotatedPillarBlock(base.get());
                    case "moulin" -> () -> new MillBlock(base.get());
                    case "rail" -> () -> new RailBlock(BlockBehaviour.Properties.of().strength(hard).sound(SoundType.METAL).noCollission().noOcclusion());
                    case "feuilles" -> o.has("serre") ? () -> new Feuillage(base.get().noOcclusion().isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false)
                            .isViewBlocking((s, l, p) -> false)) : () -> new LeavesBlock(base.get().noOcclusion().randomTicks().isValidSpawn((s, l, p, t) -> false).isSuffocating((s, l, p) -> false)
                            .isViewBlocking((s, l, p) -> false));
                    default -> o.has("clair") ? () -> new Cristal(base.get().noOcclusion()) : () -> new Block(base.get());
                };
                DeferredBlock<Block> block = OnePieceMod.BLOCKS.register(name, make);
                if (kind.equals("moulin")) MOYEUX.add(block);
                if (o.has("cache")) continue;   // les morceaux d'une grande baie : sans objet dans l'inventaire
                tab.accept(kind.equals("porte") ? OnePieceMod.ITEMS.registerItem(name, p -> new DoubleHighBlockItem(block.get(), p)) : OnePieceMod.ITEMS.registerSimpleBlockItem(block));
                if (kind.equals("plein")) {
                    tab.accept(OnePieceMod.ITEMS.registerSimpleBlockItem(OnePieceMod.BLOCKS.register(name + "_escalier", () -> new StairBlock(block.get().defaultBlockState(), o.has("clair") ? base.get().noOcclusion() : base.get()))));
                    tab.accept(OnePieceMod.ITEMS.registerSimpleBlockItem(OnePieceMod.BLOCKS.register(name + "_dalle", () -> o.has("clair") ? new CristalDalle(base.get().noOcclusion()) : new SlabBlock(base.get()))));
                }
            }
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_ville.json illisible", e);
        }
    }

    /** La forme decrite en seiziemes, tournee : r quarts de tour depuis le nord. */
    static VoxelShape shape(JsonArray boxes, int r) {
        VoxelShape all = Shapes.empty();
        for (var b : boxes) {
            JsonArray q = b.getAsJsonArray();
            double[] v = new double[6];
            for (int i = 0; i < 6; i++) v[i] = q.get(i).getAsDouble();
            for (int i = 0; i < r; i++) v = new double[] {16 - v[5], v[1], v[0], 16 - v[2], v[4], v[3]};
            all = Shapes.or(all, Block.box(v[0], v[1], v[2], v[3], v[4], v[5]));
        }
        return all;
    }

    /** Le cristal voisin couvre-t-il toute la face de ce cote ? Alors on ne la dessine pas : on verrait des carreaux a l'interieur du cristal. */
    private static boolean colle(BlockState voisin, Direction cote) {
        if (voisin.getBlock() instanceof Cristal) return true;
        if (!(voisin.getBlock() instanceof CristalDalle)) return false;
        SlabType type = voisin.getValue(SlabBlock.TYPE);
        return type == SlabType.DOUBLE || type == SlabType.BOTTOM && cote == Direction.UP || type == SlabType.TOP && cote == Direction.DOWN;
    }

    /** Un cristal des grottes : on voit un peu au travers. */
    static final class Cristal extends HalfTransparentBlock {
        Cristal(Properties properties) { super(properties); }

        @Override
        protected MapCodec<? extends HalfTransparentBlock> codec() { return simpleCodec(Cristal::new); }

        @Override
        protected boolean skipRendering(BlockState state, BlockState voisin, Direction cote) { return colle(voisin, cote); }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    static final class CristalDalle extends SlabBlock {
        CristalDalle(Properties properties) { super(properties); }

        @Override
        protected boolean skipRendering(BlockState state, BlockState voisin, Direction cote) {
            return colle(voisin, cote) || cote.getAxis().isHorizontal() && voisin.getBlock() instanceof CristalDalle && voisin.getValue(TYPE) == state.getValue(TYPE);
        }
    }

    /** Un feuillage plein, comme sur les images de l'ile d'Automne : entre deux feuillages, rien n'est dessine ; il ne fane jamais. */
    static final class Feuillage extends LeavesBlock {
        Feuillage(Properties properties) { super(properties); }

        @Override
        protected boolean skipRendering(BlockState state, BlockState voisin, Direction cote) { return voisin.getBlock() instanceof Feuillage; }

        @Override
        protected boolean isRandomlyTicking(BlockState state) { return false; }
    }

    /** Un bloc a forme fixe : table, tabouret. */
    static final class Shaped extends Block {
        private final VoxelShape shape;

        Shaped(Properties properties, JsonArray boxes) {
            super(properties);
            shape = shape(boxes, 0);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return shape; }
    }

    /** Un bloc tourne vers le joueur : volet, fenetre, etendard, lierre, jardiniere, etagere. */
    static class Facing extends HorizontalDirectionalBlock {
        private final List<VoxelShape> shapes = new ArrayList<>();
        private final JsonArray boxes;

        Facing(Properties properties, JsonArray boxes) {
            super(properties);
            this.boxes = boxes;
            for (int i = 0; i < 4; i++) shapes.add(shape(boxes, i));
            registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH));
        }

        @Override
        protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Facing(p, boxes)); }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(FACING); }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return shapes.get((state.getValue(FACING).get2DDataValue() + 2) % 4);
        }
    }

    /** Un mort de la prison ou du vieux chateau : il deborde de son bloc, on marche dessus sans s'y cogner, et il ne se fait pas d'ombre a lui-meme. */
    static final class Squelette extends Facing {
        /** Il git sur le vieux tapis rouge : on le voit dessous. */
        static final net.minecraft.world.level.block.state.properties.BooleanProperty TAPIS = net.minecraft.world.level.block.state.properties.BooleanProperty.create("tapis");
        private final JsonArray boites;

        Squelette(Properties properties, JsonArray boites) {
            super(properties, boites);
            this.boites = boites;
            registerDefaultState(defaultBlockState().setValue(TAPIS, false));
        }

        @Override
        protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new Squelette(p, boites)); }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(TAPIS);
        }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    /** Un petit feu : sa flamme est dans le modele ; ici, sa fumee, ses etincelles, et son crepitement. */
    static final class PetitFeu extends Facing {
        private final JsonArray boites, flammes;

        PetitFeu(Properties properties, JsonArray boites, JsonArray flammes) {
            super(properties, boites);
            this.boites = boites;
            this.flammes = flammes;
        }

        @Override
        protected MapCodec<? extends HorizontalDirectionalBlock> codec() { return simpleCodec(p -> new PetitFeu(p, boites, flammes)); }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            if (random.nextInt(60) == 0) level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, 0.25F, 0.8F + random.nextFloat() * 0.4F, false);
            if (random.nextInt(4) != 0) return;
            JsonArray f = flammes.get(random.nextInt(flammes.size())).getAsJsonArray();
            double x = f.get(0).getAsDouble() - 0.5, z = f.get(2).getAsDouble() - 0.5, large = f.get(3).getAsDouble() * 0.2;
            for (int i = (state.getValue(FACING).get2DDataValue() + 2) % 4; i > 0; i--) {
                double t = x;
                x = -z;
                z = t;
            }
            level.addParticle(random.nextInt(3) == 0 ? ParticleTypes.SMALL_FLAME : ParticleTypes.SMOKE, pos.getX() + 0.5 + x + random.nextGaussian() * large * 0.6, pos.getY() + f.get(1).getAsDouble() + 0.25 + random.nextFloat() * large * 2,
                    pos.getZ() + 0.5 + z + random.nextGaussian() * large * 0.6, 0, 0.015, 0);
        }
    }

    private TownBlocks() {}
}
