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
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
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
    public static final DeferredRegister<net.minecraft.core.particles.ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MODID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS = DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, MODID);

    /** La vapeur blanche du fruit de caoutchouc (client/SteamPuff). */
    public static final Supplier<net.minecraft.core.particles.SimpleParticleType> STEAM = PARTICLES.register("steam", () -> new net.minecraft.core.particles.SimpleParticleType(true));

    /** L'ecume du sillage des voiliers (client/ShipWake). */
    public static final Supplier<net.minecraft.core.particles.SimpleParticleType> FOAM = PARTICLES.register("ecume", () -> new net.minecraft.core.particles.SimpleParticleType(true));
    /** La brume du Corbeau. */
    public static final Supplier<net.minecraft.core.particles.SimpleParticleType> MIST = PARTICLES.register("brume", () -> new net.minecraft.core.particles.SimpleParticleType(true));

    /** Ce qui vole sur Elyshimasi : petales, feuilles, lucioles, brume (client/Ambiance). */
    public static final Supplier<net.minecraft.core.particles.SimpleParticleType> AMBIANCE = PARTICLES.register("ambiance", () -> new net.minecraft.core.particles.SimpleParticleType(false));
    /** Les bruits d'Elyshimasi, en boucle (tools/sons.py). */
    public static final DeferredRegister<net.minecraft.sounds.SoundEvent> SONS = DeferredRegister.create(Registries.SOUND_EVENT, MODID);
    public static final Supplier<net.minecraft.sounds.SoundEvent> SON_VENT = son("vent"), SON_BAMBOU = son("bambous"), SON_CHUTE = son("chute"), SON_VAGUES = son("vagues"), SON_GRILLONS = son("grillons");

    private static Supplier<net.minecraft.sounds.SoundEvent> son(String nom) { return SONS.register("ambiance." + nom, () -> net.minecraft.sounds.SoundEvent.createVariableRangeEvent(id("ambiance." + nom))); }

    /** La couchette du voilier ou ce joueur renait : "bateau numero". */
    public static final Supplier<AttachmentType<String>> SHIP_BED = ATTACHMENTS.register("ship_bed",
            () -> AttachmentType.builder(() -> "").serialize(Codec.STRING).copyOnDeath().build());
    /** Sa place a bord quand il a quitte la partie, ou quand il renait : "bateau x y z". */
    public static final Supplier<AttachmentType<String>> SHIP_PLACE = ATTACHMENTS.register("ship_place",
            () -> AttachmentType.builder(() -> "").serialize(Codec.STRING).copyOnDeath().build());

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

    public static final DeferredItem<Item> HANA_FRUIT = ITEMS.register("hana_hana_fruit",
            () -> new DevilFruitItem(Fruit.HANA, fruitProperties()));
    public static final DeferredItem<Item> JIKI_FRUIT = ITEMS.register("jiki_jiki_fruit",
            () -> new DevilFruitItem(Fruit.JIKI, fruitProperties()));

    /** Blocs sans objet, pour dessiner la ferraille et le tir de Kidd. */
    public static final DeferredBlock<Block> SCRAP_BLOCK = BLOCKS.registerSimpleBlock("scrap_block",
            BlockBehaviour.Properties.of().strength(2F).sound(SoundType.METAL));
    public static final DeferredBlock<Block> SCRAP_DARK_BLOCK = BLOCKS.registerSimpleBlock("scrap_dark_block",
            BlockBehaviour.Properties.of().strength(2F).sound(SoundType.METAL));
    public static final DeferredBlock<Block> BEAM_BLOCK = BLOCKS.registerSimpleBlock("magnet_beam_block",
            BlockBehaviour.Properties.of().strength(2F).sound(SoundType.METAL));

    public static final DeferredItem<Item> YAMI_FRUIT = ITEMS.register("yami_yami_fruit",
            () -> new DevilFruitItem(Fruit.YAMI, fruitProperties()));

    public static final DeferredItem<Item> SUPA_FRUIT = ITEMS.register("supa_supa_fruit",
            () -> new DevilFruitItem(Fruit.SUPA, fruitProperties()));
    public static final DeferredBlock<Block> BLADE_BLOCK = BLOCKS.registerSimpleBlock("blade_block",
            BlockBehaviour.Properties.of().strength(2F));
    public static final DeferredBlock<Block> BLADE_EDGE_BLOCK = BLOCKS.registerSimpleBlock("blade_edge_block",
            BlockBehaviour.Properties.of().strength(2F));

    public static final DeferredItem<Item> ZUSHI_FRUIT = ITEMS.register("zushi_zushi_fruit",
            () -> new DevilFruitItem(Fruit.ZUSHI, fruitProperties()));

    public static final DeferredItem<Item> SORU_FRUIT = ITEMS.register("soru_soru_fruit",
            () -> new DevilFruitItem(Fruit.SORU, fruitProperties()));

    public static final DeferredItem<Item> GURA_FRUIT = ITEMS.register("gura_gura_fruit",
            () -> new DevilFruitItem(Fruit.GURA, fruitProperties()));

    public static final DeferredItem<Item> ITO_FRUIT = ITEMS.register("ito_ito_fruit",
            () -> new DevilFruitItem(Fruit.ITO, fruitProperties()));

    public static final DeferredItem<Item> YOMI_FRUIT = ITEMS.register("yomi_yomi_fruit",
            () -> new DevilFruitItem(Fruit.YOMI, fruitProperties()));

    public static final DeferredItem<Item> BISU_FRUIT = ITEMS.register("bisu_bisu_fruit",
            () -> new DevilFruitItem(Fruit.BISU, fruitProperties()));

    public static final DeferredItem<Item> MERA_FRUIT = ITEMS.register("mera_mera_fruit",
            () -> new DevilFruitItem(Fruit.MERA, fruitProperties()));
    public static final DeferredItem<Item> HIE_FRUIT = ITEMS.register("hie_hie_fruit",
            () -> new DevilFruitItem(Fruit.HIE, fruitProperties()));
    public static final DeferredItem<Item> MAGU_FRUIT = ITEMS.register("magu_magu_fruit",
            () -> new DevilFruitItem(Fruit.MAGU, fruitProperties()));

    public static final DeferredItem<Item> GORO_FRUIT = ITEMS.register("goro_goro_fruit",
            () -> new DevilFruitItem(Fruit.GORO, fruitProperties()));
    public static final DeferredItem<Item> PIKA_FRUIT = ITEMS.register("pika_pika_fruit",
            () -> new DevilFruitItem(Fruit.PIKA, fruitProperties()));

    public static final DeferredItem<Item> OPE_FRUIT = ITEMS.register("ope_ope_fruit",
            () -> new DevilFruitItem(Fruit.OPE, fruitProperties()));
    public static final DeferredItem<Item> SUNA_FRUIT = ITEMS.register("suna_suna_fruit",
            () -> new DevilFruitItem(Fruit.SUNA, fruitProperties()));
    public static final DeferredItem<Item> YUKI_FRUIT = ITEMS.register("yuki_yuki_fruit",
            () -> new DevilFruitItem(Fruit.YUKI, fruitProperties()));
    public static final DeferredItem<Item> LUNE_FRUIT = ITEMS.register("tsuki_tsuki_fruit",
            () -> new DevilFruitItem(Fruit.LUNE, fruitProperties()));
    public static final DeferredItem<Item> NEKO_FRUIT = ITEMS.register("neko_neko_fruit",
            () -> new DevilFruitItem(Fruit.NEKO, fruitProperties()));
    public static final DeferredItem<Item> GOMU_FRUIT = ITEMS.register("gomu_gomu_fruit",
            () -> new DevilFruitItem(Fruit.GOMU, fruitProperties()));
    public static final DeferredItem<Item> MORI_FRUIT = ITEMS.register("mori_mori_fruit",
            () -> new DevilFruitItem(Fruit.MORI, fruitProperties()));
    public static final DeferredItem<Item> TSUCHI_FRUIT = ITEMS.register("tsuchi_tsuchi_fruit",
            () -> new DevilFruitItem(Fruit.TSUCHI, fruitProperties()));
    public static final DeferredItem<Item> PHOENIX_FRUIT = ITEMS.register("phoenix_phoenix_fruit",
            () -> new DevilFruitItem(Fruit.PHOENIX, fruitProperties()));
    public static final DeferredItem<Item> KITSUNE_FRUIT = ITEMS.register("kitsune_kitsune_fruit",
            () -> new DevilFruitItem(Fruit.KITSUNE, fruitProperties()));
    public static final DeferredItem<Item> DOKU_FRUIT = ITEMS.register("doku_doku_fruit",
            () -> new DevilFruitItem(Fruit.DOKU, fruitProperties()));
    public static final DeferredItem<Item> DORU_FRUIT = ITEMS.register("doru_doru_fruit",
            () -> new DevilFruitItem(Fruit.DORU, fruitProperties()));
    public static final DeferredItem<Item> SUBE_FRUIT = ITEMS.register("sube_sube_fruit",
            () -> new DevilFruitItem(Fruit.SUBE, fruitProperties()));
    public static final DeferredItem<Item> HORO_FRUIT = ITEMS.register("horo_horo_fruit",
            () -> new DevilFruitItem(Fruit.HORO, fruitProperties()));
    public static final DeferredItem<Item> DRAGON_FRUIT = ITEMS.register("dragon_dragon_fruit",
            () -> new DevilFruitItem(Fruit.DRAGON, fruitProperties()));
    public static final DeferredItem<Item> PTERO_FRUIT = ITEMS.register("ptero_ptero_fruit",
            () -> new DevilFruitItem(Fruit.PTERO, fruitProperties()));
    public static final DeferredItem<Item> SOLAR_FRUIT = ITEMS.register("solar_solar_fruit",
            () -> new DevilFruitItem(Fruit.SOLAR, fruitProperties()));
    public static final DeferredItem<Item> JURA_FRUIT = ITEMS.register("jura_jura_fruit",
            () -> new DevilFruitItem(Fruit.JURA, fruitProperties()));
    /** L'epee en croissant de lune de l'utilisateur du fruit de la Lune. */
    public static final DeferredItem<Item> MOON_SWORD = ITEMS.register("moon_sword", () -> new MoonSword(
            new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant().stacksTo(1)));

    /** Revenu d'entre les morts : le joueur est un squelette jusqu'a sa vraie mort. */
    public static final Supplier<AttachmentType<Boolean>> SKELETON = ATTACHMENTS.register("skeleton",
            () -> AttachmentType.builder(() -> false).serialize(Codec.BOOL).build());
    /** L'arbre de competences : le nombre de techniques debloquees, fruit par fruit. */
    public static final Supplier<AttachmentType<java.util.Map<String, Integer>>> SKILLS = ATTACHMENTS.register("skills",
            () -> AttachmentType.<java.util.Map<String, Integer>>builder(() -> new java.util.HashMap<>())
                    .serialize(Codec.unboundedMap(Codec.STRING, Codec.INT)).copyOnDeath().build());
    /** Les missions de Momijima : ou en est chacune (world/Quetes). */
    public static final Supplier<AttachmentType<java.util.Map<String, Integer>>> QUETES = ATTACHMENTS.register("quetes",
            () -> AttachmentType.<java.util.Map<String, Integer>>builder(() -> new java.util.HashMap<>())
                    .serialize(Codec.unboundedMap(Codec.STRING, Codec.INT)).copyOnDeath().build());
    /** Les ameliorations de chaque technique : "NOM:f" (force) et "NOM:c" (recharge), de 0 a 5. */
    public static final Supplier<AttachmentType<java.util.Map<String, Integer>>> UPGRADES = ATTACHMENTS.register("upgrades",
            () -> AttachmentType.<java.util.Map<String, Integer>>builder(() -> new java.util.HashMap<>())
                    .serialize(Codec.unboundedMap(Codec.STRING, Codec.INT)).copyOnDeath().build());
    /** Moment (temps du monde) a partir duquel on peut de nouveau revenir d'entre les morts. */
    public static final Supplier<AttachmentType<Long>> REVIVE_AT = ATTACHMENTS.register("revive_at",
            () -> AttachmentType.builder(() -> 0L).serialize(Codec.LONG).copyOnDeath().build());
    /** Ame sortie du corps : "x y z mode", pour retrouver son corps meme apres un plantage. */
    public static final Supplier<AttachmentType<String>> SOUL_AWAY = ATTACHMENTS.register("soul_away",
            () -> AttachmentType.builder(() -> "").serialize(Codec.STRING).build());

    /** Blocs sans objet, pour dessiner les tenebres. */
    public static final DeferredBlock<Block> DARK_BLOCK = BLOCKS.registerSimpleBlock("dark_block",
            BlockBehaviour.Properties.of().strength(2F));
    public static final DeferredBlock<Block> DARK_GLOW_BLOCK = BLOCKS.registerSimpleBlock("dark_glow_block",
            BlockBehaviour.Properties.of().strength(2F));

    /** Le pont invisible de l'arche d'Ener : indestructible, sans objet et sans butin. */
    public static final DeferredBlock<Block> MAXIM_DECK = BLOCKS.register("maxim_deck", () -> new MaximDeckBlock(
            BlockBehaviour.Properties.of().strength(-1F, 3_600_000F).noLootTable().noOcclusion()
                    .isValidSpawn((state, level, pos, type) -> false).isSuffocating((state, level, pos) -> false)
                    .isViewBlocking((state, level, pos) -> false)));

    /** La lumiere invisible qui suit le phoenix : voir EmberLight. */
    public static final DeferredBlock<Block> PHOENIX_LIGHT = BLOCKS.register("phoenix_light", () -> new EmberLight(
            BlockBehaviour.Properties.of().replaceable().noCollission().instabreak().noLootTable().noOcclusion().noTerrainParticles()
                    .lightLevel(state -> 15).pushReaction(net.minecraft.world.level.material.PushReaction.DESTROY)
                    .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false)));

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

    /** Le golem croustillant : boss de l'ile des bonbons, ou invoque par le fruit du biscuit. */
    public static final DeferredHolder<EntityType<?>, EntityType<BiscuitGolem>> BISCUIT_GOLEM = ENTITIES.register("biscuit_golem",
            () -> EntityType.Builder.<BiscuitGolem>of(BiscuitGolem::new, MobCategory.MONSTER).sized(2.6F, 5).eyeHeight(4.3F).clientTrackingRange(10).updateInterval(2).build("biscuit_golem"));
    public static final DeferredItem<Item> BISCUIT_GOLEM_EGG = ITEMS.register("biscuit_golem_spawn_egg",
            () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(BISCUIT_GOLEM, 0xDEA24C, 0x7C2430, new Item.Properties()));

    /** Les sept monstres marins geants, un type d'entite chacun. */
    public static final java.util.Map<SeaMonster.Kind, DeferredHolder<EntityType<?>, EntityType<SeaMonster>>> SEA = new java.util.EnumMap<>(SeaMonster.Kind.class);

    static {
        for (SeaMonster.Kind kind : SeaMonster.Kind.values()) {
            SEA.put(kind, ENTITIES.register(kind.id, () -> EntityType.Builder.<SeaMonster>of((type, level) -> new SeaMonster(type, level, kind), MobCategory.MISC)
                    .sized(SeaMonster.WIDTH, SeaMonster.HEIGHT).clientTrackingRange(16).updateInterval(2).fireImmune().noSave().build(kind.id)));
        }
    }

    /** Les onze animaux de mer de taille normale. */
    public static final java.util.Map<SeaFish.Kind, DeferredHolder<EntityType<?>, EntityType<SeaFish>>> FISH = new java.util.EnumMap<>(SeaFish.Kind.class);
    public static final java.util.Map<SeaFish.Kind, DeferredItem<Item>> FISH_EGGS = new java.util.EnumMap<>(SeaFish.Kind.class);
    private static final int[][] FISH_COLOURS = {{0x20407A, 0xDDE4EA}, {0xCE5646, 0xF4B2A0}, {0x6C8CB0, 0xE4EAF0}, {0x42603A, 0xC4BC76}, {0x92744E, 0xEEE8DC},
            {0x8CA070, 0xE2DCBA}, {0xAC3224, 0xE88E5A}, {0xF47016, 0xF6F6F0}, {0x606C78, 0xEEF0EE}, {0xB09240, 0x5C4A28}, {0x221C2E, 0xC45470}, {0x9CFFB4, 0x3C9A66}, {0xB8FFC8, 0x4AC87A}, {0x70FFA0, 0x2A8A5A}, {0xC83C28, 0xF08C64}, {0xD27850, 0x8A4A2A}, {0xC8A860, 0x5A4A2A},
            {0x1E2A44, 0xE8EEF4}, {0x607048, 0xD83C28}, {0xF0B428, 0x8A5A18}, {0xE8602A, 0xF0C090}, {0x8A96A2, 0xD8DEE4}, {0x3A2E2C, 0x8AFFF0}, {0xF0D232, 0x2846A0}, {0x1E5ADC, 0xF4DC28}};

    static {
        for (SeaFish.Kind kind : SeaFish.Kind.values()) {
            FISH.put(kind, ENTITIES.register(kind.id, () -> EntityType.Builder.<SeaFish>of((type, level) -> new SeaFish(type, level, kind),
                    kind.small ? MobCategory.WATER_AMBIENT : MobCategory.WATER_CREATURE).sized(kind.width, kind.height).clientTrackingRange(8).build(kind.id)));
            int[] colours = FISH_COLOURS[kind.ordinal()];
            FISH_EGGS.put(kind, ITEMS.register(kind.id + "_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(FISH.get(kind), colours[0], colours[1], new Item.Properties())));
        }
    }

    /** Les oiseaux et les papillons des iles dessinees, et leurs oeufs. */
    public static final java.util.Map<Oiseau.Kind, DeferredHolder<EntityType<?>, EntityType<Oiseau>>> OISEAUX = new java.util.EnumMap<>(Oiseau.Kind.class);
    public static final java.util.Map<Oiseau.Kind, DeferredItem<Item>> OISEAUX_EGGS = new java.util.EnumMap<>(Oiseau.Kind.class);

    static {
        int[][] c = {{0xF4F3EE, 0x969EAA}, {0xF4F3EE, 0xCE2C24}, {0x1E2A58, 0xB04628}, {0xE88022, 0x24262E}};
        for (Oiseau.Kind kind : Oiseau.Kind.values()) {
            OISEAUX.put(kind, ENTITIES.register(kind.id, () -> EntityType.Builder.<Oiseau>of((type, level) -> new Oiseau(type, level, kind), MobCategory.AMBIENT)
                    .sized(kind.width, kind.height).clientTrackingRange(6).updateInterval(2).build(kind.id)));
            OISEAUX_EGGS.put(kind, ITEMS.register(kind.id + "_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(OISEAUX.get(kind), c[kind.ordinal()][0], c[kind.ordinal()][1], new Item.Properties())));
        }
    }

    private static final int[][] EGG_COLOURS = {{0xE8E2CF, 0x2A2F3A}, {0x7FA6C8, 0xE0E8F0}, {0xD9B3C4, 0xB02A4A}, {0x88C6B8, 0xF1E6A8}, {0x5E7F3A, 0xD6B84A}, {0x5B6F8A, 0x2B3340}, {0xBFE6F5, 0x4A90C2}, {0x9A3A5A, 0xE8B8C0}};
    /** Un oeuf d'apparition par monstre marin. */
    public static final java.util.Map<SeaMonster.Kind, DeferredItem<Item>> SEA_EGGS = new java.util.EnumMap<>(SeaMonster.Kind.class);

    static {
        for (SeaMonster.Kind kind : SeaMonster.Kind.values()) {
            int[] colours = EGG_COLOURS[kind.ordinal()];
            SEA_EGGS.put(kind, ITEMS.register(kind.id + "_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(SEA.get(kind), colours[0], colours[1], new Item.Properties())));
        }
    }

    /** Le dragon des tempetes, son oeuf et ses deux butins. */
    public static final DeferredHolder<EntityType<?>, EntityType<StormDragon>> STORM_DRAGON = ENTITIES.register("storm_dragon",
            () -> EntityType.Builder.<StormDragon>of(StormDragon::new, MobCategory.MONSTER)
                    .sized(StormDragon.WIDTH, StormDragon.HEIGHT).clientTrackingRange(14).updateInterval(1).fireImmune().build("storm_dragon"));
    public static final DeferredItem<Item> STORM_DRAGON_EGG = ITEMS.register("storm_dragon_spawn_egg",
            () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(STORM_DRAGON, 0x2C86DC, 0xE0AC48, new Item.Properties()));
    /** Le gardien du dernier roi (world/FeuxSacres), son sabre, et les Berrys : la monnaie du monde, en trois valeurs. */
    public static final DeferredHolder<EntityType<?>, EntityType<GardienRoi>> GARDIEN = ENTITIES.register("gardien_roi",
            () -> EntityType.Builder.<GardienRoi>of(GardienRoi::new, MobCategory.MONSTER).sized(2.2F, 5.9F).eyeHeight(5.2F).clientTrackingRange(10).updateInterval(2).build("gardien_roi"));
    public static final DeferredItem<Item> GARDIEN_EGG = ITEMS.register("gardien_roi_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(GARDIEN, 0xD9CDB8, 0x2C625C, new Item.Properties()));
    public static final DeferredItem<Item> TRIDENT_GARDIEN = ITEMS.register("trident_gardien", () -> new TridentGardien(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** La Sibylle engloutie (world/Sibylles) et son orbe. */
    public static final DeferredHolder<EntityType<?>, EntityType<Sibylle>> SIBYLLE = ENTITIES.register("sibylle",
            () -> EntityType.Builder.<Sibylle>of(Sibylle::new, MobCategory.MONSTER).sized(2, 5.4F).eyeHeight(5).clientTrackingRange(10).updateInterval(1).build("sibylle"));
    public static final DeferredItem<Item> SIBYLLE_EGG = ITEMS.register("sibylle_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(SIBYLLE, 0x3B3D73, 0x4AE3D4, new Item.Properties()));
    public static final DeferredItem<Item> ORBE_SIBYLLE = ITEMS.register("orbe_sibylle", () -> new OrbeSibylle(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** Le colosse du dieu endormi (world/Offrande) et son poing. */
    public static final DeferredHolder<EntityType<?>, EntityType<ColosseDieu>> COLOSSE = ENTITIES.register("colosse_dieu",
            () -> EntityType.Builder.<ColosseDieu>of(ColosseDieu::new, MobCategory.MONSTER).sized(3.2F, 7.2F).eyeHeight(6.8F).clientTrackingRange(12).updateInterval(1).build("colosse_dieu"));
    public static final DeferredItem<Item> COLOSSE_EGG = ITEMS.register("colosse_dieu_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(COLOSSE, 0xD8C4B0, 0xB04C3E, new Item.Properties()));
    public static final DeferredItem<Item> GANTELET = ITEMS.register("gantelet_colosse", () -> new GanteletColosse(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** Les habitants de la cite d'Elyshimasi (world/Habitants) : une seule creature, trente-six metiers. */
    public static final DeferredHolder<EntityType<?>, EntityType<Habitant>> HABITANT = ENTITIES.register("habitant",
            () -> EntityType.Builder.<Habitant>of(Habitant::new, MobCategory.MISC).sized(0.65F, 1.9F).eyeHeight(1.62F).clientTrackingRange(8).updateInterval(3).build("habitant"));
    public static final DeferredItem<Item> HABITANT_EGG = ITEMS.register("habitant_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(HABITANT, 0x3F5B62, 0xF0D2B0, new Item.Properties()));
    /** Les pirates sans pavillon que les missions de Momijima font debarquer (world/Quetes). */
    public static final DeferredHolder<EntityType<?>, EntityType<Pirate>> PIRATE = ENTITIES.register("pirate",
            () -> EntityType.Builder.<Pirate>of(Pirate::new, MobCategory.MISC).sized(0.65F, 1.9F).eyeHeight(1.62F).clientTrackingRange(8).updateInterval(3).build("pirate"));
    /** Ce que les missions font chercher, et que seul le chercheur voit. */
    public static final DeferredHolder<EntityType<?>, EntityType<Trouvaille>> TROUVAILLE = ENTITIES.register("trouvaille",
            () -> EntityType.Builder.<Trouvaille>of(Trouvaille::new, MobCategory.MISC).sized(0.5F, 0.6F).clientTrackingRange(5).updateInterval(40).noSummon().fireImmune().build("trouvaille"));
    public static final DeferredItem<Item> PIRATE_EGG = ITEMS.register("pirate_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(PIRATE, 0x42383E, 0xB0322E, new Item.Properties()));
    /** L'homme pegase du parvis du vent (world/Parvis), son feu, et une plume de son aile montee en lame. */
    public static final DeferredHolder<EntityType<?>, EntityType<HommePegase>> PEGASE = ENTITIES.register("homme_pegase",
            () -> EntityType.Builder.<HommePegase>of(HommePegase::new, MobCategory.MONSTER).sized(1.5F, 3.7F).eyeHeight(3.4F).clientTrackingRange(12).updateInterval(1).fireImmune().build("homme_pegase"));
    public static final DeferredHolder<EntityType<?>, EntityType<FeuPegase>> FEU_PEGASE = ENTITIES.register("feu_pegase",
            () -> EntityType.Builder.<FeuPegase>of(FeuPegase::new, MobCategory.MISC).sized(1.1F, 1.1F).clientTrackingRange(8).updateInterval(2).fireImmune().build("feu_pegase"));
    public static final DeferredItem<Item> PEGASE_EGG = ITEMS.register("homme_pegase_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(PEGASE, 0x2E2A36, 0x2CBC7C, new Item.Properties()));
    public static final DeferredItem<Item> LAME_PEGASE = ITEMS.register("lame_pegase", () -> new LamePegase(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** Le geolier des cachots oublies (world/Cachots), ses trois clefs, et son boulet, qu'on peut brandir a son tour. */
    public static final DeferredHolder<EntityType<?>, EntityType<Geolier>> GEOLIER = ENTITIES.register("geolier",
            () -> EntityType.Builder.<Geolier>of(Geolier::new, MobCategory.MONSTER).sized(2.2F, 5.1F).eyeHeight(4.5F).clientTrackingRange(12).updateInterval(1).fireImmune().build("geolier"));
    public static final DeferredHolder<EntityType<?>, EntityType<BouletVole>> BOULET_VOLE = ENTITIES.register("boulet_vole",
            () -> EntityType.Builder.<BouletVole>of(BouletVole::new, MobCategory.MISC).sized(0.9F, 0.9F).clientTrackingRange(8).updateInterval(1).fireImmune().build("boulet_vole"));
    public static final DeferredItem<Item> GEOLIER_EGG = ITEMS.register("geolier_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(GEOLIER, 0xA01824, 0x544850, new Item.Properties()));
    public static final DeferredItem<Item> CLEF_CACHOT = ITEMS.registerSimpleItem("clef_cachot", new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.UNCOMMON));
    public static final DeferredItem<Item> BOULET_GEOLIER = ITEMS.register("boulet_geolier", () -> new BouletGeolier(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** Le colosse de la mine d'or, ce qu'il arrache a la pierre, et sa pioche, a la taille d'une main. */
    public static final DeferredHolder<EntityType<?>, EntityType<ColosseMine>> COLOSSE_MINE = ENTITIES.register("colosse_mine",
            () -> EntityType.Builder.<ColosseMine>of(ColosseMine::new, MobCategory.MONSTER).sized(3.0F, 6.5F).eyeHeight(6F).clientTrackingRange(12).updateInterval(1).fireImmune().build("colosse_mine"));
    public static final DeferredHolder<EntityType<?>, EntityType<EclatMine>> ECLAT_MINE = ENTITIES.register("eclat_mine",
            () -> EntityType.Builder.<EclatMine>of(EclatMine::new, MobCategory.MISC).sized(1.5F, 1.5F).clientTrackingRange(8).updateInterval(1).fireImmune().build("eclat_mine"));
    public static final DeferredItem<Item> COLOSSE_MINE_EGG = ITEMS.register("colosse_mine_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(COLOSSE_MINE, 0x70565B, 0xF0A818, new Item.Properties()));
    public static final DeferredItem<Item> PIOCHE_COLOSSE = ITEMS.register("pioche_colosse", () -> new PiocheColosse(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    /** Le roi dechu, la foudre de son epee, son epee et sa couronne (world/TroneRoi). */
    public static final DeferredHolder<EntityType<?>, EntityType<RoiDechu>> ROI_DECHU = ENTITIES.register("roi_dechu",
            () -> EntityType.Builder.<RoiDechu>of(RoiDechu::new, MobCategory.MONSTER).sized(1.9F, 5.2F).eyeHeight(4.7F).clientTrackingRange(12).updateInterval(1).fireImmune().build("roi_dechu"));
    public static final DeferredHolder<EntityType<?>, EntityType<EclatRoi>> ECLAT_ROI = ENTITIES.register("eclat_roi",
            () -> EntityType.Builder.<EclatRoi>of(EclatRoi::new, MobCategory.MISC).sized(1.2F, 1.4F).clientTrackingRange(8).updateInterval(2).fireImmune().build("eclat_roi"));
    public static final DeferredItem<Item> ROI_DECHU_EGG = ITEMS.register("roi_dechu_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(ROI_DECHU, 0xB81C2C, 0xE8A030, new Item.Properties()));
    public static final DeferredItem<Item> EPEE_ROI = ITEMS.register("epee_roi", () -> new EpeeRoi(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant()));
    public static final DeferredItem<Item> COURONNE_ROI = ITEMS.register("couronne_roi", () -> new CouronneRoi(new Item.Properties().rarity(net.minecraft.world.item.Rarity.RARE).fireResistant()));
    /** Le vieil arbre, ses racines et ses feuilles, ses enfants, son baton et le gland d'or (world/CoeurArbre). */
    public static final DeferredHolder<EntityType<?>, EntityType<VieilArbre>> VIEIL_ARBRE = ENTITIES.register("vieil_arbre",
            () -> EntityType.Builder.<VieilArbre>of(VieilArbre::new, MobCategory.MONSTER).sized(2.3F, 6.3F).eyeHeight(5.8F).clientTrackingRange(12).updateInterval(1).build("vieil_arbre"));
    public static final DeferredHolder<EntityType<?>, EntityType<EclatArbre>> ECLAT_ARBRE = ENTITIES.register("eclat_arbre",
            () -> EntityType.Builder.<EclatArbre>of(EclatArbre::new, MobCategory.MISC).sized(0.9F, 0.6F).clientTrackingRange(8).updateInterval(1).fireImmune().build("eclat_arbre"));
    public static final DeferredHolder<EntityType<?>, EntityType<Sylvestre>> SYLVESTRE = ENTITIES.register("sylvestre",
            () -> EntityType.Builder.<Sylvestre>of(Sylvestre::new, MobCategory.MONSTER).sized(0.75F, 1.25F).eyeHeight(0.95F).clientTrackingRange(8).build("sylvestre"));
    public static final DeferredItem<Item> VIEIL_ARBRE_EGG = ITEMS.register("vieil_arbre_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(VIEIL_ARBRE, 0x5A3422, 0xC82838, new Item.Properties()));
    public static final DeferredItem<Item> SYLVESTRE_EGG = ITEMS.register("sylvestre_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(SYLVESTRE, 0x8A5438, 0xF0A830, new Item.Properties()));
    public static final DeferredItem<Item> BATON_ARBRE = ITEMS.register("baton_arbre", () -> new BatonArbre(new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC)));
    public static final DeferredItem<Item> GLAND_OR = ITEMS.register("gland_or", () -> new GlandOr(new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.RARE).fireResistant()));
    /** Ce que seul le petit peuple de l'arbre vend (world/PetitPeuple) : sa monnaie, puis ses remedes et ses tours. */
    public static final DeferredItem<Item> FEUILLE_OR = ITEMS.register("feuille_or", () -> new ChoseArbre(ChoseArbre.Genre.FEUILLE, new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    /** Les specialites de Momijima : le gateau d'erable de la boulangere, le cidre de l'auberge, l'insigne du heros (world/Quetes, world/Boutiques). */
    public static final DeferredItem<Item> MOMIJI_MANJU = ITEMS.register("momiji_manju", () -> new ObjetIle(new Item.Properties().food(new net.minecraft.world.food.FoodProperties.Builder().nutrition(6).saturationModifier(0.8F).alwaysEdible()
            .effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED, 1200, 0), 1).build()), false));
    public static final DeferredItem<Item> CIDRE_MOMIJI = ITEMS.register("cidre_momiji", () -> new ObjetIle(new Item.Properties().stacksTo(16).food(new net.minecraft.world.food.FoodProperties.Builder().nutrition(2).saturationModifier(0.4F).alwaysEdible()
            .effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.REGENERATION, 160, 0), 1).effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE, 900, 0), 1)
            .usingConvertsTo(net.minecraft.world.item.Items.GLASS_BOTTLE).build()), true));
    /** Celles d'Elyshimasi : les dango du cuisinier, le the des Bambous, le nectar qui fait respirer sous l'eau, le medaillon de la paix. */
    public static final DeferredItem<Item> DANGO_CERISIER = ITEMS.register("dango_cerisier", () -> new ObjetIle(new Item.Properties().food(new net.minecraft.world.food.FoodProperties.Builder().nutrition(6).saturationModifier(0.8F).alwaysEdible()
            .effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DIG_SPEED, 1800, 0), 1).build()), false));
    public static final DeferredItem<Item> THE_BAMBOU = ITEMS.register("the_bambou", () -> new ObjetIle(new Item.Properties().stacksTo(16).food(new net.minecraft.world.food.FoodProperties.Builder().nutrition(1).saturationModifier(0.4F).alwaysEdible()
            .effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.ABSORPTION, 2400, 1), 1).build()), true));
    public static final DeferredItem<Item> NECTAR_GLYCINE = ITEMS.register("nectar_glycine", () -> new ObjetIle(new Item.Properties().stacksTo(16).food(new net.minecraft.world.food.FoodProperties.Builder().nutrition(2).saturationModifier(0.3F).alwaysEdible()
            .effect(() -> new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WATER_BREATHING, 3600, 0), 1).usingConvertsTo(net.minecraft.world.item.Items.GLASS_BOTTLE).build()), true));
    public static final DeferredItem<Item> MEDAILLON_ELYSHIMASI = ITEMS.register("medaillon_elyshimasi", () -> new ObjetIle(new Item.Properties().stacksTo(1).rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant(), false));
    public static final DeferredItem<Item> INSIGNE_MOMIJIMA = ITEMS.register("insigne_momijima", () -> new ObjetIle(new Item.Properties().stacksTo(1).rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant(), false));
    public static final DeferredItem<Item> SEVE_OR = ITEMS.register("seve_or", () -> new ChoseArbre(ChoseArbre.Genre.SEVE, new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final DeferredItem<Item> GRAINE_BOND = ITEMS.register("graine_bond", () -> new ChoseArbre(ChoseArbre.Genre.BOND, new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final DeferredItem<Item> SPORES_DORMANTES = ITEMS.register("spores_dormantes", () -> new ChoseArbre(ChoseArbre.Genre.SPORES, new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final DeferredItem<Item> BOURGEON_RETOUR = ITEMS.register("bourgeon_retour", () -> new ChoseArbre(ChoseArbre.Genre.BOURGEON, new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.RARE)));
    public static final DeferredItem<Item> SIFFLET_RACINE = ITEMS.register("sifflet_racine", () -> new ChoseArbre(ChoseArbre.Genre.SIFFLET, new Item.Properties().durability(20).rarity(net.minecraft.world.item.Rarity.RARE)));
    /** Son coeur, casse en trois (world/CoeurMine) : le cote gauche, le cote droit, la pointe. */
    public static final java.util.List<DeferredItem<Item>> COEUR_OR = java.util.stream.Stream.of("coeur_or_gauche", "coeur_or_droit", "coeur_or_pointe").map(n -> ITEMS.<Item>registerItem(n, p -> new Item(p) {
        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, java.util.List<Component> lines, net.minecraft.world.item.TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.coeur.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
    }, new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.RARE).fireResistant())).toList();
    public static final java.util.List<DeferredItem<Item>> BERRYS = java.util.List.of(ITEMS.registerSimpleItem("berry_100"), ITEMS.registerSimpleItem("berry_1000"),
            ITEMS.registerSimpleItem("berry_10000", new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final DeferredItem<Item> AZURE_SCALE = ITEMS.registerSimpleItem("azure_scale", new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON).fireResistant());
    public static final DeferredItem<Item> STORM_HEART = ITEMS.registerSimpleItem("storm_heart", new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC).stacksTo(16).fireResistant());

    /** Le voilier : on marche a bord, on le barre, on y dort (paquet "ship"). */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> SHIP = ENTITIES.register("voilier",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "voilier"), MobCategory.MISC)
                    .sized(5.5F, 4.5F).clientTrackingRange(20).updateInterval(1).fireImmune().build("voilier"));
    public static final DeferredItem<Item> SHIP_ITEM = ITEMS.register("voilier",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON), SHIP, "onepiecemod.bateau.place", 20));
    /** Le grand navire : soixante-quatre blocs de long, sept etages. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> GREAT_SHIP = ENTITIES.register("navire",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "navire"), MobCategory.MISC)
                    .sized(16, 18).clientTrackingRange(24).updateInterval(1).fireImmune().build("navire"));
    public static final DeferredItem<Item> GREAT_SHIP_ITEM = ITEMS.register("navire",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC).fireResistant(), GREAT_SHIP, "onepiecemod.bateau.place_profonde", 70));
    /** L'Hirondelle : trente blocs de long, une ancre, un canot, une longue-vue et une table des cartes. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> SWALLOW = ENTITIES.register("hirondelle",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "hirondelle"), MobCategory.MISC)
                    .sized(9, 9).clientTrackingRange(22).updateInterval(1).fireImmune().build("hirondelle"));
    public static final DeferredItem<Item> SWALLOW_ITEM = ITEMS.register("hirondelle",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE), SWALLOW, "onepiecemod.bateau.place", 45));
    /** Le Crabe Rouge : un restaurant flottant, avec sa terrasse qui se replie et ses pinces. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> CRAB = ENTITIES.register("crabe",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "crabe"), MobCategory.MISC)
                    .sized(12, 10).clientTrackingRange(22).updateInterval(1).fireImmune().build("crabe"));
    public static final DeferredItem<Item> CRAB_ITEM = ITEMS.register("crabe",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE), CRAB, "onepiecemod.bateau.place", 50));
    /** La Tortue d'Ambre : un marche flottant, avec sa grue et ses etals. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> TURTLE = ENTITIES.register("tortue",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "tortue"), MobCategory.MISC)
                    .sized(12, 12).clientTrackingRange(22).updateInterval(1).fireImmune().build("tortue"));
    public static final DeferredItem<Item> TURTLE_ITEM = ITEMS.register("tortue",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE), TURTLE, "onepiecemod.bateau.place_profonde", 55));
    /** La Raie d'Orage : elle explore les fonds avec ses deux capsules de plongee. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> RAY = ENTITIES.register("raie",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "raie"), MobCategory.MISC)
                    .sized(13, 14).clientTrackingRange(24).updateInterval(1).fireImmune().build("raie"));
    public static final DeferredItem<Item> RAY_ITEM = ITEMS.register("raie",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE), RAY, "onepiecemod.bateau.place_profonde", 65));
    /** Le Corbeau des Brumes : une bibliotheque ou l'on enchante, des vitrines, et la brume qui le cache. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> RAVEN = ENTITIES.register("corbeau",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "corbeau"), MobCategory.MISC)
                    .sized(13, 16).clientTrackingRange(24).updateInterval(1).fireImmune().build("corbeau"));
    public static final DeferredItem<Item> RAVEN_ITEM = ITEMS.register("corbeau",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC), RAVEN, "onepiecemod.bateau.place_profonde", 72));
    /** L'Ecarlate : vingt-deux canons, sept etages, et un dragon a la proue. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> SCARLET = ENTITIES.register("ecarlate",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "ecarlate"), MobCategory.MISC)
                    .sized(16, 20).clientTrackingRange(24).updateInterval(1).fireImmune().build("ecarlate"));
    public static final DeferredItem<Item> SCARLET_ITEM = ITEMS.register("ecarlate",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC), SCARLET, "onepiecemod.bateau.place_profonde", 74));
    /** Le Radeau du Naufrage : quelques troncs, une voile rapiecee et un feu de camp. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> RAFT = ENTITIES.register("radeau",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "radeau"), MobCategory.MISC)
                    .sized(4.5F, 2.5F).clientTrackingRange(20).updateInterval(1).fireImmune().build("radeau"));
    public static final DeferredItem<Item> RAFT_ITEM = ITEMS.register("radeau",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.COMMON), RAFT, "onepiecemod.bateau.place", 13));
    /** La Loutre : une barque de peche, avec sa canne. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> OTTER = ENTITIES.register("loutre",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "loutre"), MobCategory.MISC)
                    .sized(4.2F, 3).clientTrackingRange(20).updateInterval(1).fireImmune().build("loutre"));
    public static final DeferredItem<Item> OTTER_ITEM = ITEMS.register("loutre",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON), OTTER, "onepiecemod.bateau.place", 15));
    /** La Cocotte : une marmite a vapeur, son fourneau et son nid. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> HEN = ENTITIES.register("cocotte",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "cocotte"), MobCategory.MISC)
                    .sized(4.6F, 3.4F).clientTrackingRange(20).updateInterval(1).fireImmune().build("cocotte"));
    public static final DeferredItem<Item> HEN_ITEM = ITEMS.register("cocotte",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON), HEN, "onepiecemod.bateau.place", 14));
    /** L'Espadon : un petit voilier de course, qui charge l'epee en avant. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.ShipEntity>> SWORDFISH = ENTITIES.register("espadon",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.ShipEntity>of((type, level) -> new net.lecailloue.onepiece.ship.ShipEntity(type, level, "espadon"), MobCategory.MISC)
                    .sized(4, 3).clientTrackingRange(20).updateInterval(1).fireImmune().build("espadon"));
    public static final DeferredItem<Item> SWORDFISH_ITEM = ITEMS.register("espadon",
            () -> new net.lecailloue.onepiece.ship.ShipItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON), SWORDFISH, "onepiecemod.bateau.place", 19));
    /** Une capsule de plongee de la Raie d'Orage, et un boulet de l'Ecarlate. */
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.Capsule>> CAPSULE = ENTITIES.register("capsule",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.Capsule>of(net.lecailloue.onepiece.ship.Capsule::new, MobCategory.MISC)
                    .sized(2.3F, 2.4F).clientTrackingRange(12).updateInterval(2).fireImmune().build("capsule"));
    public static final DeferredHolder<EntityType<?>, EntityType<net.lecailloue.onepiece.ship.Cannonball>> CANNONBALL = ENTITIES.register("boulet",
            () -> EntityType.Builder.<net.lecailloue.onepiece.ship.Cannonball>of(net.lecailloue.onepiece.ship.Cannonball::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(12).updateInterval(1).noSave().fireImmune().build("boulet"));

    public static final DeferredHolder<EntityType<?>, EntityType<PartEntity>> PART = ENTITIES.register("part",
            () -> EntityType.Builder.<PartEntity>of(PartEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("part"));

    public static final DeferredHolder<EntityType<?>, EntityType<GumEntity>> GUM = ENTITIES.register("gum",
            () -> EntityType.Builder.<GumEntity>of(GumEntity::new, MobCategory.MISC)
                    .sized(0.4F, 0.4F).clientTrackingRange(10).updateInterval(1).noSave().noSummon().build("gum"));

    public static final DeferredHolder<EntityType<?>, EntityType<MochiEntity>> MOCHI = ENTITIES.register("mochi",
            () -> EntityType.Builder.<MochiEntity>of(MochiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("mochi"));

    public static final DeferredHolder<EntityType<?>, EntityType<HanaEntity>> HANA = ENTITIES.register("hana",
            () -> EntityType.Builder.<HanaEntity>of(HanaEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("hana"));

    public static final DeferredHolder<EntityType<?>, EntityType<JikiEntity>> JIKI = ENTITIES.register("jiki",
            () -> EntityType.Builder.<JikiEntity>of(JikiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("jiki"));

    public static final DeferredHolder<EntityType<?>, EntityType<YamiEntity>> YAMI = ENTITIES.register("yami",
            () -> EntityType.Builder.<YamiEntity>of(YamiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("yami"));

    public static final DeferredHolder<EntityType<?>, EntityType<SupaEntity>> SUPA = ENTITIES.register("supa",
            () -> EntityType.Builder.<SupaEntity>of(SupaEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("supa"));

    public static final DeferredHolder<EntityType<?>, EntityType<ZushiEntity>> ZUSHI = ENTITIES.register("zushi",
            () -> EntityType.Builder.<ZushiEntity>of(ZushiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("zushi"));

    public static final DeferredHolder<EntityType<?>, EntityType<SoruEntity>> SORU = ENTITIES.register("soru",
            () -> EntityType.Builder.<SoruEntity>of(SoruEntity::new, MobCategory.MISC)
                    .sized(0.9F, 0.9F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("soru"));

    public static final DeferredHolder<EntityType<?>, EntityType<GuraEntity>> GURA = ENTITIES.register("gura",
            () -> EntityType.Builder.<GuraEntity>of(GuraEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("gura"));

    public static final DeferredHolder<EntityType<?>, EntityType<ItoEntity>> ITO = ENTITIES.register("ito",
            () -> EntityType.Builder.<ItoEntity>of(ItoEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("ito"));

    public static final DeferredHolder<EntityType<?>, EntityType<YomiEntity>> YOMI = ENTITIES.register("yomi",
            () -> EntityType.Builder.<YomiEntity>of(YomiEntity::new, MobCategory.MISC)
                    .sized(0.8F, 0.8F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("yomi"));

    public static final DeferredHolder<EntityType<?>, EntityType<BisuEntity>> BISU = ENTITIES.register("bisu",
            () -> EntityType.Builder.<BisuEntity>of(BisuEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("bisu"));

    public static final DeferredHolder<EntityType<?>, EntityType<MeraEntity>> MERA = ENTITIES.register("mera",
            () -> EntityType.Builder.<MeraEntity>of(MeraEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("mera"));

    public static final DeferredHolder<EntityType<?>, EntityType<HieEntity>> HIE = ENTITIES.register("hie",
            () -> EntityType.Builder.<HieEntity>of(HieEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("hie"));

    public static final DeferredHolder<EntityType<?>, EntityType<MaguEntity>> MAGU = ENTITIES.register("magu",
            () -> EntityType.Builder.<MaguEntity>of(MaguEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("magu"));

    public static final DeferredHolder<EntityType<?>, EntityType<GoroEntity>> GORO = ENTITIES.register("goro",
            () -> EntityType.Builder.<GoroEntity>of(GoroEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("goro"));

    public static final DeferredHolder<EntityType<?>, EntityType<MaximEntity>> MAXIM = ENTITIES.register("maxim",
            () -> EntityType.Builder.<MaximEntity>of(MaximEntity::new, MobCategory.MISC)
                    .sized(2F, 2F).clientTrackingRange(16).updateInterval(2).noSave().noSummon().build("maxim"));

    public static final DeferredHolder<EntityType<?>, EntityType<PikaEntity>> PIKA = ENTITIES.register("pika",
            () -> EntityType.Builder.<PikaEntity>of(PikaEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("pika"));

    public static final DeferredHolder<EntityType<?>, EntityType<OpeEntity>> OPE = ENTITIES.register("ope",
            () -> EntityType.Builder.<OpeEntity>of(OpeEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("ope"));

    public static final DeferredHolder<EntityType<?>, EntityType<SunaEntity>> SUNA = ENTITIES.register("suna",
            () -> EntityType.Builder.<SunaEntity>of(SunaEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("suna"));

    public static final DeferredHolder<EntityType<?>, EntityType<VenomEntity>> VENOM = ENTITIES.register("venom",
            () -> EntityType.Builder.<VenomEntity>of(VenomEntity::new, MobCategory.MISC)
                    .sized(0.8F, 0.8F).clientTrackingRange(10).updateInterval(1).noSave().noSummon().build("venom"));

    public static final DeferredHolder<EntityType<?>, EntityType<WaxEntity>> WAX = ENTITIES.register("wax",
            () -> EntityType.Builder.<WaxEntity>of(WaxEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(10).updateInterval(1).noSave().noSummon().build("wax"));

    public static final DeferredHolder<EntityType<?>, EntityType<ShowEntity>> SHOW = ENTITIES.register("show",
            () -> EntityType.Builder.<ShowEntity>of(ShowEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(12).updateInterval(1).noSave().noSummon().build("show"));

    public static final DeferredHolder<EntityType<?>, EntityType<YukiEntity>> YUKI = ENTITIES.register("yuki",
            () -> EntityType.Builder.<YukiEntity>of(YukiEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(8).updateInterval(1).noSave().noSummon().build("yuki"));

    public static final DeferredHolder<EntityType<?>, EntityType<LunaEntity>> LUNA = ENTITIES.register("luna",
            () -> EntityType.Builder.<LunaEntity>of(LunaEntity::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F).clientTrackingRange(16).updateInterval(1).noSave().noSummon().build("luna"));

    public static final DeferredHolder<EntityType<?>, EntityType<SnowSoldier>> SNOWMAN = ENTITIES.register("snow_soldier",
            () -> EntityType.Builder.<SnowSoldier>of(SnowSoldier::new, MobCategory.MISC)
                    .sized(0.8F, 2.2F).clientTrackingRange(8).noSave().noSummon().build("snow_soldier"));

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.onepiecemod"))
            .icon(() -> new ItemStack(BARA_FRUIT.get()))
            .displayItems((params, out) -> {
                out.accept(BARA_FRUIT.get());
                out.accept(MOCHI_FRUIT.get());
                out.accept(HANA_FRUIT.get());
                out.accept(JIKI_FRUIT.get());
                out.accept(YAMI_FRUIT.get());
                out.accept(SUPA_FRUIT.get());
                out.accept(ZUSHI_FRUIT.get());
                out.accept(SORU_FRUIT.get());
                out.accept(GURA_FRUIT.get());
                out.accept(ITO_FRUIT.get());
                out.accept(YOMI_FRUIT.get());
                out.accept(BISU_FRUIT.get());
                out.accept(MERA_FRUIT.get());
                out.accept(HIE_FRUIT.get());
                out.accept(MAGU_FRUIT.get());
                out.accept(GORO_FRUIT.get());
                out.accept(PIKA_FRUIT.get());
                out.accept(OPE_FRUIT.get());
                out.accept(SUNA_FRUIT.get());
                out.accept(YUKI_FRUIT.get());
                out.accept(LUNE_FRUIT.get());
                out.accept(NEKO_FRUIT.get());
                out.accept(GOMU_FRUIT.get());
                out.accept(TSUCHI_FRUIT.get());
                out.accept(MORI_FRUIT.get());
                out.accept(PHOENIX_FRUIT.get());
                out.accept(KITSUNE_FRUIT.get());
                out.accept(DOKU_FRUIT.get());
                out.accept(DORU_FRUIT.get());
                out.accept(SUBE_FRUIT.get());
                out.accept(HORO_FRUIT.get());
                out.accept(DRAGON_FRUIT.get());
                out.accept(PTERO_FRUIT.get());
                out.accept(SOLAR_FRUIT.get());
                out.accept(JURA_FRUIT.get());
                out.accept(SHIP_ITEM.get());
                out.accept(GREAT_SHIP_ITEM.get());
                out.accept(SWALLOW_ITEM.get());
                out.accept(CRAB_ITEM.get());
                out.accept(TURTLE_ITEM.get());
                out.accept(RAY_ITEM.get());
                out.accept(RAVEN_ITEM.get());
                out.accept(SCARLET_ITEM.get());
                for (DeferredItem<Item> small : java.util.List.of(RAFT_ITEM, OTTER_ITEM, HEN_ITEM, SWORDFISH_ITEM)) out.accept(small.get());
                out.accept(MOON_SWORD.get());
                out.accept(KAIROSEKI_ITEM.get());
                out.accept(TRIDENT_GARDIEN.get());
                out.accept(ORBE_SIBYLLE.get());
                out.accept(GANTELET.get());
                out.accept(LAME_PEGASE.get());
                out.accept(BOULET_GEOLIER.get());
                out.accept(PIOCHE_COLOSSE.get());
                out.accept(EPEE_ROI.get());
                out.accept(BATON_ARBRE.get());
                out.accept(GLAND_OR.get());
                for (var chose : java.util.List.of(FEUILLE_OR, SEVE_OR, GRAINE_BOND, SPORES_DORMANTES, BOURGEON_RETOUR, SIFFLET_RACINE)) out.accept(chose.get());
                for (var chose : java.util.List.of(MOMIJI_MANJU, CIDRE_MOMIJI, INSIGNE_MOMIJIMA, DANGO_CERISIER, THE_BAMBOU, NECTAR_GLYCINE, MEDAILLON_ELYSHIMASI)) out.accept(chose.get());
                out.accept(COURONNE_ROI.get());
                out.accept(CLEF_CACHOT.get());
                COEUR_OR.forEach(morceau -> out.accept(morceau.get()));
                BERRYS.forEach(berry -> out.accept(berry.get()));
                out.accept(AZURE_SCALE.get());
                out.accept(STORM_HEART.get());
                out.accept(STORM_DRAGON_EGG.get());
                for (var gear : BiscuitGear.all()) out.accept(gear.get());
                out.accept(BISCUIT_GOLEM_EGG.get());
                out.accept(GARDIEN_EGG.get());
                out.accept(SIBYLLE_EGG.get());
                out.accept(COLOSSE_EGG.get());
                out.accept(PEGASE_EGG.get());
                out.accept(GEOLIER_EGG.get());
                out.accept(COLOSSE_MINE_EGG.get());
                out.accept(ROI_DECHU_EGG.get());
                out.accept(VIEIL_ARBRE_EGG.get());
                out.accept(SYLVESTRE_EGG.get());
                out.accept(HABITANT_EGG.get());
                out.accept(PIRATE_EGG.get());
                for (SeaMonster.Kind kind : SeaMonster.Kind.values()) out.accept(SEA_EGGS.get(kind).get());
                for (SeaFish.Kind kind : SeaFish.Kind.values()) out.accept(FISH_EGGS.get(kind).get());
                for (Oiseau.Kind kind : Oiseau.Kind.values()) out.accept(OISEAUX_EGGS.get(kind).get());
            })
            .build());

    public OnePieceMod(IEventBus modBus) {
        net.lecailloue.onepiece.world.WorldContent.init(modBus);
        BiscuitGear.init(modBus);
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        PARTICLES.register(modBus);
        SONS.register(modBus);
        TABS.register(modBus);
        ATTACHMENTS.register(modBus);
        modBus.addListener(Net::register);
        modBus.addListener((net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent e) -> e.enqueueWork(FreeRule::register));
        modBus.addListener((net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent e) -> {
            for (SeaFish.Kind kind : SeaFish.Kind.values()) {
                e.register(FISH.get(kind).get(), net.minecraft.world.entity.SpawnPlacementTypes.IN_WATER, net.minecraft.world.level.levelgen.Heightmap.Types.OCEAN_FLOOR,
                        (type, level, reason, pos, random) -> pos.getY() < level.getSeaLevel() && level.getFluidState(pos).is(net.minecraft.tags.FluidTags.WATER),
                        net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent.Operation.OR);
            }
        });
        modBus.addListener((EntityAttributeCreationEvent e) -> {
            e.put(BISCUIT_GOLEM.get(), BiscuitGolem.createAttributes().build());
            e.put(GARDIEN.get(), GardienRoi.createAttributes().build());
            e.put(SIBYLLE.get(), Sibylle.createAttributes().build());
            e.put(COLOSSE.get(), ColosseDieu.createAttributes().build());
            e.put(PEGASE.get(), HommePegase.createAttributes().build());
            e.put(GEOLIER.get(), Geolier.createAttributes().build());
            e.put(COLOSSE_MINE.get(), ColosseMine.createAttributes().build());
            e.put(ROI_DECHU.get(), RoiDechu.createAttributes().build());
            e.put(VIEIL_ARBRE.get(), VieilArbre.createAttributes().build());
            e.put(SYLVESTRE.get(), Sylvestre.createAttributes().build());
            e.put(HABITANT.get(), Habitant.createAttributes().build());
            e.put(PIRATE.get(), Pirate.createAttributes().build());
            e.put(SNOWMAN.get(), SnowSoldier.createAttributes().build());
            e.put(STORM_DRAGON.get(), StormDragon.createAttributes().build());
            for (SeaMonster.Kind kind : SeaMonster.Kind.values()) e.put(SEA.get(kind).get(), SeaMonster.createAttributes(kind).build());
            for (SeaFish.Kind kind : SeaFish.Kind.values()) e.put(FISH.get(kind).get(), SeaFish.createAttributes(kind).build());
            for (Oiseau.Kind kind : Oiseau.Kind.values()) e.put(OISEAUX.get(kind).get(), Oiseau.createAttributes(kind).build());
        });
        Powers.init();
        net.lecailloue.onepiece.ship.ShipEvents.init();
        if (System.getProperty("onepiece.selftest") != null) SelfTest.init();
        if (FMLEnvironment.dist == Dist.CLIENT) net.lecailloue.onepiece.client.ClientSetup.init(modBus);
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }
}
