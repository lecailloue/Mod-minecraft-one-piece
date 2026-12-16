package net.lecailloue.onepiece;

import com.mojang.logging.LogUtils;
import com.mojang.serialization.Codec;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;
import org.slf4j.Logger;

import java.util.function.Supplier;

@Mod(OnePieceMod.MODID)
public class OnePieceMod {
    public static final String MODID = "onepiecemod";
    public static final Logger LOGGER = LogUtils.getLogger();

    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MODID);
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MODID);
    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, MODID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS = DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, MODID);

    /** Fruit mange par le joueur (cle de {@link Fruit}). Conserve apres la mort. */
    public static final Supplier<AttachmentType<String>> FRUIT = ATTACHMENTS.register("fruit",
            () -> AttachmentType.builder(() -> "").serialize(Codec.STRING).copyOnDeath().build());

    /** Ancienne sauvegarde de la version 0.1 (Bara Bara uniquement). */
    public static final Supplier<AttachmentType<Boolean>> BARA = ATTACHMENTS.register("bara",
            () -> AttachmentType.builder(() -> false).serialize(Codec.BOOL).copyOnDeath().build());

    public static final DeferredItem<Item> BARA_FRUIT = ITEMS.register("bara_bara_fruit",
            () -> new DevilFruitItem(Fruit.BARA, fruitProperties()));

    public static final DeferredItem<Item> MOCHI_FRUIT = ITEMS.register("mochi_mochi_fruit",
            () -> new DevilFruitItem(Fruit.MOCHI, fruitProperties()));

    private static Item.Properties fruitProperties() {
        return new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)
                .food(new FoodProperties.Builder().nutrition(2).saturationModifier(0.2F).alwaysEdible().build());
    }

    /** Blocs sans objet, utilises pour dessiner les formes de mochi. */
    public static final DeferredBlock<Block> MOCHI_BLOCK = BLOCKS.registerSimpleBlock("mochi_block",
            BlockBehaviour.Properties.of().strength(0.6F).sound(SoundType.SLIME_BLOCK));
    public static final DeferredBlock<Block> MOCHI_HAKI_BLOCK = BLOCKS.registerSimpleBlock("mochi_haki_block",
            BlockBehaviour.Properties.of().strength(0.6F).sound(SoundType.SLIME_BLOCK));

    public static final DeferredBlock<Block> KAIROSEKI = BLOCKS.registerSimpleBlock("kairoseki_block",
            BlockBehaviour.Properties.of().strength(4.0F, 8.0F).requiresCorrectToolForDrops().sound(SoundType.STONE));
    public static final DeferredItem<?> KAIROSEKI_ITEM = ITEMS.registerSimpleBlockItem(KAIROSEKI);

    public static final DeferredHolder<EntityType<?>, EntityType<PartEntity>> PART = ENTITIES.register("part",
            () -> EntityType.Builder.<PartEntity>of(PartEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("part"));

    public static final DeferredHolder<EntityType<?>, EntityType<MochiEntity>> MOCHI = ENTITIES.register("mochi",
            () -> EntityType.Builder.<MochiEntity>of(MochiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("mochi"));

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.onepiecemod"))
            .icon(() -> new ItemStack(BARA_FRUIT.get()))
            .displayItems((params, out) -> {
                out.accept(BARA_FRUIT.get());
                out.accept(MOCHI_FRUIT.get());
                out.accept(KAIROSEKI_ITEM.get());
            })
            .build());

    public OnePieceMod(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        TABS.register(modBus);
        ATTACHMENTS.register(modBus);
        modBus.addListener(Net::register);
        Powers.init();
        if (System.getProperty("onepiece.selftest") != null) SelfTest.init();
        if (FMLEnvironment.dist == Dist.CLIENT) net.lecailloue.onepiece.client.ClientSetup.init(modBus);
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }
}
