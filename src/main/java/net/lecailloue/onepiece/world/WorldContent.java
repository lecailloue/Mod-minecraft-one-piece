package net.lecailloue.onepiece.world;

import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.core.BlockPos;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.TallGrassBlock;
import net.minecraft.world.level.block.FlowerBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.TallFlowerBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Supplier;

/** Tout ce que Grand Line ajoute au jeu : sols, arbres, fleurs, livre et generateur. */
public final class WorldContent {
    private static final DeferredRegister<MapCodec<? extends DensityFunction>> DENSITIES =
            DeferredRegister.create(Registries.DENSITY_FUNCTION_TYPE, OnePieceMod.MODID);
    private static final DeferredRegister<MapCodec<? extends BiomeSource>> BIOME_SOURCES =
            DeferredRegister.create(Registries.BIOME_SOURCE, OnePieceMod.MODID);
    private static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, OnePieceMod.MODID);

    /** Les quatre blocs d'une ile. */
    public record IslandBlocks(DeferredBlock<Block> soil, DeferredBlock<Block> log, DeferredBlock<Block> leaves,
                               DeferredBlock<Block> flower) {}

    public static final List<IslandBlocks> BLOCKS = new ArrayList<>();
    private static final List<DeferredItem<?>> TAB_ITEMS = new ArrayList<>();

    public static final Supplier<AttachmentType<Boolean>> GOT_BOOK = OnePieceMod.ATTACHMENTS.register("got_book",
            () -> AttachmentType.builder(() -> false).serialize(Codec.BOOL).copyOnDeath().build());

    public static final DeferredItem<Item> BOOK = OnePieceMod.ITEMS.register("adventure_book",
            () -> new AdventureBook(new Item.Properties().stacksTo(1).rarity(Rarity.RARE).fireResistant()));

    /** Le livre des boss : en creatif seulement. */
    public static final DeferredItem<Item> LIVRE_BOSS = OnePieceMod.ITEMS.register("livre_boss", () -> new LivreBoss(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC).fireResistant()));

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = OnePieceMod.TABS.register("islands",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.onepiecemod.islands"))
                    .icon(() -> new ItemStack(BOOK.get()))
                    .displayItems((params, out) -> {
                        out.accept(BOOK.get());
                        out.accept(LIVRE_BOSS.get());
                        for (DeferredItem<?> item : TAB_ITEMS) out.accept(item.get());
                    })
                    .build());

    static {
        DENSITIES.register("islands", () -> IslandDensity.CODEC);
        BIOME_SOURCES.register("grand_line", () -> IslandBiomeSource.CODEC);
        FEATURES.register("island_tree", IslandTree::new);
        FEATURES.register("crater", CraterLava::new);
        for (Islands.Island island : Islands.ALL) register(island);
        for (ForestDecor.Kind kind : ForestDecor.Kind.values()) {
            FEATURES.register("foret_" + kind.name().toLowerCase(Locale.ROOT), () -> new ForestDecor(kind));
        }
        registerForestBlocks();
        FEATURES.register("decor", Decor::new);
        FEATURES.register("sucreries", Sweets::new);
        for (Terrain.Sea sea : Terrain.Sea.values()) {
            String[] keys = {"ocean", "kelp_dore", "kelp_sombre", "recif", "haut_fond", "herbiers", "sable", "icebergs", "volcans_marins"};
            FEATURES.register("mer_" + keys[sea.ordinal()], () -> new SeaFlora(sea));
        }
        FEATURES.register("mer_ilot", MicroIsle::new);
        FEATURES.register("epaves", Shipwrecks::new);
        FEATURES.register("temples", Temples::new);
        FEATURES.register("villes", Town::new);
        FEATURES.register("volcans_sous_marins", SeaVolcano::new);
        FEATURES.register("champs_de_glace", IceField::new);
        // la lave du fond des mers : elle luit et brule les pieds, mais l'eau ne l'eteint pas
        for (String name : List.of("mer_lave", "mer_croute")) {
            DeferredBlock<Block> lava = OnePieceMod.BLOCKS.register(name, () -> new net.minecraft.world.level.block.MagmaBlock(BlockBehaviour.Properties.of().strength(1.5F, 6F)
                    .sound(SoundType.BASALT).requiresCorrectToolForDrops().lightLevel(state -> name.equals("mer_lave") ? 15 : 7).isValidSpawn((state, level, pos, type) -> false)));
            TAB_ITEMS.add(OnePieceMod.ITEMS.registerSimpleBlockItem(lava));
        }
        FEATURES.register("tonneaux", Cargo::new);
        FEATURES.register("squelettes_mer", () -> new GiantBones(false));
        FEATURES.register("squelettes_terre", () -> new GiantBones(true));
        registerDecorBlocks();
        TownBlocks.register(TAB_ITEMS::add);
        Nature.register(TAB_ITEMS::add);
    }

    private static SoundType sound(String name) {
        return switch (name) {
            case "sand" -> SoundType.SAND;
            case "snow" -> SoundType.SNOW;
            case "stone" -> SoundType.STONE;
            default -> SoundType.GRASS;
        };
    }

    private static void register(Islands.Island island) {
        String key = island.key();
        DeferredBlock<Block> soil = OnePieceMod.BLOCKS.register(key + "_soil", () -> new Block(BlockBehaviour.Properties.of()
                .strength(island.sound().equals("stone") ? 1.5F : 0.6F).sound(sound(island.sound()))));
        DeferredBlock<Block> log = OnePieceMod.BLOCKS.register(key + "_log", () -> new RotatedPillarBlock(
                BlockBehaviour.Properties.of().strength(2F).sound(SoundType.WOOD).ignitedByLava()));
        DeferredBlock<Block> leaves = leaves(key + "_leaves", island.leafLight());
        for (String extra : island.extraLeaves()) TAB_ITEMS.add(OnePieceMod.ITEMS.registerSimpleBlockItem(leaves(extra, island.leafLight())));
        DeferredBlock<Block> flower = OnePieceMod.BLOCKS.register(key + "_flower", () -> new FlowerBlock(MobEffects.GLOWING, 5F,
                BlockBehaviour.Properties.ofFullCopy(Blocks.POPPY).lightLevel(state -> island.flowerLight())));
        BLOCKS.add(new IslandBlocks(soil, log, leaves, flower));
        for (DeferredBlock<Block> block : List.of(soil, log, leaves, flower)) {
            TAB_ITEMS.add(OnePieceMod.ITEMS.registerSimpleBlockItem(block));
        }
    }

    /** Les troncs, feuillages, fleurs et tapis des forets reprises du mod Terre du Milieu. */
    private static void registerForestBlocks() {
        try (var in = WorldContent.class.getResourceAsStream("/onepiece_forests.json")) {
            for (var entry : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                String name = entry.getAsJsonObject().get("name").getAsString();
                String kind = entry.getAsJsonObject().get("kind").getAsString();
                DeferredBlock<Block> block = switch (kind) {
                    case "leaves" -> leaves(name, 0);
                    case "log" -> OnePieceMod.BLOCKS.register(name, () -> new RotatedPillarBlock(
                            BlockBehaviour.Properties.ofFullCopy(Blocks.SPRUCE_LOG)));
                    case "litter" -> OnePieceMod.BLOCKS.register(name, () -> new CarpetBlock(
                            BlockBehaviour.Properties.ofFullCopy(Blocks.MOSS_CARPET).noOcclusion()));
                    case "flower" -> OnePieceMod.BLOCKS.register(name, () -> new FlowerBlock(MobEffects.GLOWING, 5F,
                            BlockBehaviour.Properties.ofFullCopy(Blocks.DANDELION)));
                    default -> OnePieceMod.BLOCKS.register(name, () -> new TallGrassBlock(
                            BlockBehaviour.Properties.ofFullCopy(Blocks.SHORT_GRASS)));
                };
                TAB_ITEMS.add(OnePieceMod.ITEMS.registerSimpleBlockItem(block));
            }
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_forests.json illisible", e);
        }
    }

    /** Les centaines de blocs de decor, decrits dans onepiece_decor.json. */
    private static void registerDecorBlocks() {
        Map<String, DeferredBlock<Block>> done = new HashMap<>();
        for (var element : Decor.file().getAsJsonArray("blocks")) {
            var o = element.getAsJsonObject();
            String name = o.get("name").getAsString();
            int light = o.get("light").getAsInt();
            DeferredBlock<Block> block = switch (o.get("kind").getAsString()) {
                case "leaves" -> leaves(name, light);
                case "soil" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(0.6F).sound(SoundType.GRASS)));
                case "seaplant" -> OnePieceMod.BLOCKS.register(name, () -> new SeaPlantBlock(
                        BlockBehaviour.Properties.of().noCollission().instabreak().noOcclusion().sound(SoundType.WET_GRASS)
                                .lightLevel(state -> light)));
                case "coral" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(1F, 3F).sound(SoundType.CORAL_BLOCK)));
                case "seasoil" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(0.5F).sound(SoundType.SAND)));
                case "reefrock" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(1.5F, 6F).sound(SoundType.STONE)));
                case "rock", "cube" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(1.5F, 6F).sound(SoundType.STONE).requiresCorrectToolForDrops()
                                .lightLevel(state -> light)));
                // les sucreries geantes : du sucre dur qui se ramasse a la main, et de la gelatine translucide
                case "candy" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(0.8F, 3F).sound(SoundType.WART_BLOCK)));
                case "gelee" -> OnePieceMod.BLOCKS.register(name, () -> new TransparentBlock(
                        BlockBehaviour.Properties.of().strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion()
                                .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false)));
                case "slab" -> OnePieceMod.BLOCKS.register(name, () -> new SlabBlock(
                        BlockBehaviour.Properties.of().strength(1.5F, 6F).sound(SoundType.STONE).requiresCorrectToolForDrops()));
                case "log" -> OnePieceMod.BLOCKS.register(name, () -> new RotatedPillarBlock(
                        BlockBehaviour.Properties.of().strength(2F).sound(SoundType.WOOD).ignitedByLava()));
                // un tronc fin, comme une canne de bambou
                case "pole" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().strength(1.5F).sound(SoundType.BAMBOO_WOOD).ignitedByLava().noOcclusion()) {
                    @Override
                    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
                        return Block.box(4, 0, 4, 12, 16, 12);
                    }
                });
                case "carpet" -> OnePieceMod.BLOCKS.register(name, () -> new CarpetBlock(
                        BlockBehaviour.Properties.ofFullCopy(Blocks.MOSS_CARPET).noOcclusion()));
                case "flower" -> OnePieceMod.BLOCKS.register(name, () -> new FlowerBlock(MobEffects.GLOWING, 5F,
                        BlockBehaviour.Properties.ofFullCopy(Blocks.DANDELION).lightLevel(state -> light)));
                case "tall" -> OnePieceMod.BLOCKS.register(name, () -> new TallFlowerBlock(
                        BlockBehaviour.Properties.ofFullCopy(Blocks.ROSE_BUSH).lightLevel(state -> light)));
                case "vine" -> OnePieceMod.BLOCKS.register(name, () -> new Block(
                        BlockBehaviour.Properties.of().noCollission().instabreak().noOcclusion().replaceable()
                                .sound(SoundType.GRASS).lightLevel(state -> light)));
                default -> OnePieceMod.BLOCKS.register(name, () -> new TallGrassBlock(
                        BlockBehaviour.Properties.ofFullCopy(Blocks.SHORT_GRASS).lightLevel(state -> light)));
            };
            done.put(name, block);
            TAB_ITEMS.add(OnePieceMod.ITEMS.registerSimpleBlockItem(block));
        }
    }

    private static DeferredBlock<Block> leaves(String name, int light) {
        return OnePieceMod.BLOCKS.register(name, () -> new LeavesBlock(
                BlockBehaviour.Properties.of().strength(0.2F).randomTicks().sound(SoundType.GRASS).noOcclusion()
                        .isValidSpawn((state, level, pos, type) -> false).isSuffocating((state, level, pos) -> false)
                        .isViewBlocking((state, level, pos) -> false).lightLevel(state -> light)));
    }

    /** A appeler pendant la construction du mod. */
    public static void init(IEventBus modBus) {
        DENSITIES.register(modBus);
        BIOME_SOURCES.register(modBus);
        FEATURES.register(modBus);
        TownBlocks.ENTITIES.register(modBus);
        Travel.init();
        SeaMonsters.init();
        StormLair.init();
        FeuxSacres.init();
        Sibylles.init();
        Offrande.init();
        Parvis.init();
        Cachots.init();
        Morts.init();
        Labyrinthe.init();
        Retouches.init();
        CoeurMine.init();
        TroneRoi.init();
        CoeurArbre.init();
        LivreBoss.init();
        Habitants.init();
        Quetes.init();
        SeaLife.init();
        Volieres.init();
        SeaBorder.init();
    }

    private WorldContent() {}
}
