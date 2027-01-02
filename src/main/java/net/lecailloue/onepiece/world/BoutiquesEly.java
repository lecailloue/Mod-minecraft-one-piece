package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import net.minecraft.world.item.enchantment.Enchantments;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Les etals d'Elyshimasi : vingt-cinq metiers. Ce qu'ils ont de plus que ceux de Momijima, c'est le decor de leur cite : mosaiques, amphores, bonsais, coussins, bustes. */
final class BoutiquesEly {
    static final Set<String> TIENNENT = Set.of("paysan", "fleuriste", "apiculteur", "boulangere", "cuisinier", "theiere", "pecheur", "poissonniere", "menuisier", "epiciere", "vigneron", "herboriste", "forgeron", "armuriere", "charpentier", "sculptrice",
            "potier", "tisserande", "horloger", "teinturiere", "papetier", "verrier", "mosaiste", "marchand", "astronome");

    private BoutiquesEly() {}

    static void remplis(Boutiques.Etal e, ServerLevel level, String metier, long jour) {
        switch (metier) {
            case "paysan" -> {
                e.vend(200, Items.APPLE, 6, 12);
                e.vend(300, Items.CARROT, 8, 8);
                e.vend(300, Items.MELON_SLICE, 12, 8);
                e.vend(200, Items.WHEAT_SEEDS, 12, 8);
                e.bloc(500, "caisse_legume", 1, 6);
                e.bloc(500, "caisse_pomme", 1, 6);
                e.achete(Items.WHEAT, 20, 300, 8);
                e.achete(Items.CARROT, 24, 300, 6);
                e.achete(Items.POTATO, 24, 300, 6);
            }
            case "fleuriste" -> {
                e.vend(300, Items.PINK_PETALS, 8, 12);
                e.vend(300, Items.ALLIUM, 4, 8);
                e.vend(300, Items.PINK_TULIP, 4, 8);
                e.vend(400, Items.PEONY, 4, 8);
                e.vend(600, Items.CHERRY_SAPLING, 2, 6);
                e.bloc(400, "pot_fleuri", 2, 8);
                e.bloc(600, "jardiniere_rose", 1, 8);
                e.bloc(900, "vase_cerisier", 1, 6);
                e.bloc(500, "vase_lilas", 1, 6);
                e.achete(Items.BONE_MEAL, 16, 300, 6);
                e.achete(Items.SUNFLOWER, 6, 200, 6);
            }
            case "apiculteur" -> {
                e.vend(300, Items.HONEY_BOTTLE, 2, 10);
                e.vend(500, Items.HONEYCOMB, 4, 8);
                e.vend(1200, Items.BEEHIVE, 1, 3);
                e.vend(400, Items.CANDLE, 4, 8);
                e.vend(900, Items.SHEARS, 1, 3);
                e.achete(Items.HONEYCOMB, 6, 400, 6);
                e.achete(Items.GLASS_BOTTLE, 12, 200, 6);
            }
            case "boulangere" -> {
                e.vend(300, Items.BREAD, 4, 12);
                e.vend(600, OnePieceMod.DANGO_CERISIER.get(), 4, 8);
                e.vend(300, Items.COOKIE, 8, 12);
                e.vend(900, Items.CAKE, 1, 4);
                e.bloc(500, "caisse_pain", 1, 6);
                e.achete(Items.WHEAT, 16, 200, 8);
                e.achete(Items.SUGAR, 12, 200, 6);
            }
            case "cuisinier" -> {
                e.vend(600, OnePieceMod.DANGO_CERISIER.get(), 4, 12);
                e.vend(400, Items.COOKED_SALMON, 4, 12);
                e.vend(500, Items.COOKED_CHICKEN, 4, 8);
                e.vend(600, Items.COOKED_BEEF, 4, 8);
                e.vend(1500, Items.GOLDEN_CARROT, 8, 4);
                e.vend(400, Items.SUSPICIOUS_STEW, 1, 4);
                e.achete(Items.BROWN_MUSHROOM, 10, 300, 6);
                e.achete(Items.KELP, 32, 200, 6);
            }
            case "theiere" -> {
                e.vend(500, OnePieceMod.THE_BAMBOU.get(), 1, 12);
                e.vend(200, Items.BAMBOO, 16, 8);
                e.bloc(600, "theiere", 1, 6);
                e.bloc(900, "table_basse_the", 1, 6);
                e.bloc(500, "coussin", 2, 8);
                e.bloc(500, "coussin_rose", 2, 8);
                e.bloc(900, "fontaine_bambou", 1, 4);
                e.achete(Items.SUGAR, 12, 200, 6);
                e.achete(Items.SWEET_BERRIES, 16, 200, 6);
            }
            case "pecheur" -> {
                e.vend(600, Items.FISHING_ROD, 1, 3);
                e.vend(300, Items.COOKED_COD, 4, 12);
                e.vend(900, Items.LILY_PAD, 6, 6);
                e.vend(6000, Items.NAUTILUS_SHELL, 1, 2);
                e.bloc(700, "cannes_tonneau", 1, 4);
                e.achete(Items.COD, 8, 300, 8);
                e.achete(Items.SALMON, 6, 300, 8);
                e.achete(Items.STRING, 12, 300, 6);
            }
            case "poissonniere" -> {
                e.vend(300, Items.COD, 4, 12);
                e.vend(300, Items.SALMON, 4, 12);
                e.vend(1200, Items.TROPICAL_FISH_BUCKET, 1, 3);
                e.vend(1500, Items.AXOLOTL_BUCKET, 1, 2);
                e.bloc(600, "caisse_poisson", 1, 6);
                e.bloc(900, "etal_poissons", 1, 4);
                e.achete(Items.TROPICAL_FISH, 2, 300, 6);
                e.achete(Items.PUFFERFISH, 1, 400, 4);
                e.achete(Items.INK_SAC, 6, 300, 4);
            }
            case "menuisier" -> {
                e.bloc(600, "ely_door", 1, 8);
                e.bloc(500, "chaise_turquoise", 2, 8);
                e.bloc(500, "chaise", 2, 8);
                e.bloc(600, "table_bois", 1, 8);
                e.bloc(500, "banc_bois", 1, 8);
                e.bloc(700, "etagere_pots", 1, 6);
                e.vend(500, Items.CHEST, 2, 6);
                e.achete(Items.CHERRY_LOG, 32, 500, 6);
                e.achete(Items.SPRUCE_LOG, 32, 400, 6);
            }
            case "epiciere" -> {
                e.vend(300, Items.COCOA_BEANS, 6, 8);
                e.vend(200, Items.SUGAR, 8, 8);
                e.vend(600, Items.REDSTONE, 12, 8);
                e.vend(900, Items.GUNPOWDER, 8, 6);
                e.vend(900, Items.NETHER_WART, 4, 6);
                e.vend(1600, Items.BLAZE_POWDER, 2, 4);
                e.vend(700, Boutiques.fusee(false), 8);
                e.achete(Items.DRIED_KELP, 16, 200, 6);
                e.achete(Items.SPIDER_EYE, 8, 300, 6);
            }
            case "vigneron" -> {
                e.vend(1200, OnePieceMod.NECTAR_GLYCINE.get(), 1, 8);
                e.vend(400, Items.GLOW_BERRIES, 8, 8);
                e.vend(300, Items.SWEET_BERRIES, 8, 8);
                e.bloc(700, "amphore", 1, 8);
                e.bloc(700, "jarre", 1, 8);
                e.bloc(1600, "trio_amphores", 1, 4);
                e.bloc(500, "tonneau_ferre", 1, 6);
                e.achete(Items.GLOW_BERRIES, 12, 300, 6);
                e.achete(Items.GLASS_BOTTLE, 12, 200, 6);
            }
            case "herboriste" -> {
                e.potion(1000, Potions.STRONG_HEALING, Items.POTION, 1, 6);
                e.potion(1200, Potions.LONG_WATER_BREATHING, Items.POTION, 1, 8);
                e.potion(1400, Potions.REGENERATION, Items.POTION, 1, 4);
                e.potion(1000, Potions.LONG_SWIFTNESS, Items.POTION, 1, 4);
                e.potion(800, Potions.LONG_NIGHT_VISION, Items.POTION, 1, 4);
                e.potion(1000, Potions.LONG_SLOW_FALLING, Items.POTION, 1, 4);
                e.bloc(700, "etagere_potions", 1, 4);
                e.achete(Items.ALLIUM, 8, 200, 6);
                e.achete(Items.RED_MUSHROOM, 10, 300, 6);
            }
            case "forgeron" -> {
                e.vend(1500, Items.IRON_PICKAXE, 1, 3);
                e.vend(1400, Items.IRON_AXE, 1, 3);
                e.vend(900, Items.IRON_SHOVEL, 1, 3);
                e.vend(900, Items.BUCKET, 1, 6);
                e.vend(600, Items.FLINT_AND_STEEL, 1, 6);
                e.vend(15000, Items.DIAMOND_PICKAXE, 1, 1);
                e.vend(5000, Items.ANVIL, 1, 1);
                e.bloc(1200, "brasero", 1, 6);
                e.achete(Items.IRON_INGOT, 8, 700, 8);
                e.achete(Items.COAL, 16, 300, 8);
            }
            case "armuriere" -> {
                e.vend(1500, Items.IRON_SWORD, 1, 3);
                e.vend(1200, Items.SHIELD, 1, 3);
                e.vend(1800, Items.IRON_HELMET, 1, 2);
                e.vend(2800, Items.IRON_CHESTPLATE, 1, 2);
                e.vend(2400, Items.IRON_LEGGINGS, 1, 2);
                e.vend(1500, Items.IRON_BOOTS, 1, 2);
                e.vend(13000, Items.DIAMOND_SWORD, 1, 1);
                e.vend(18000, Items.DIAMOND_HELMET, 1, 1);
                e.vend(2500, Items.ARMOR_STAND, 1, 3);
                e.achete(Items.LEATHER, 6, 400, 6);
                e.achete(Items.GOLD_INGOT, 4, 900, 6);
            }
            case "charpentier" -> {
                e.vend(500, Items.CHERRY_LOG, 16, 12);
                e.vend(400, Items.CHERRY_PLANKS, 32, 8);
                e.vend(500, Items.SCAFFOLDING, 16, 8);
                e.vend(300, Items.LADDER, 12, 8);
                e.vend(700, Items.CHERRY_BOAT, 1, 3);
                e.bloc(500, "caisse_croix", 1, 6);
                e.achete(Items.BAMBOO, 48, 300, 6);
                e.achete(Items.STRING, 12, 300, 6);
            }
            case "sculptrice" -> {
                e.vend(700, Items.QUARTZ_BLOCK, 8, 8);
                e.vend(700, Items.QUARTZ_PILLAR, 8, 8);
                e.bloc(700, "marbre", 16, 8);
                e.bloc(3000, "buste", 1, 3);
                e.bloc(3500, "statue_assise", 1, 3);
                e.bloc(900, "banc_pierre", 1, 6);
                e.bloc(2500, "fontaine_jet", 1, 3);
                e.achete(Items.QUARTZ, 16, 200, 6);
                e.achete(Items.CALCITE, 32, 300, 6);
            }
            case "potier" -> {
                e.vend(400, Items.TERRACOTTA, 16, 8);
                e.vend(500, Items.FLOWER_POT, 6, 8);
                e.vend(900, Items.DECORATED_POT, 1, 6);
                e.bloc(700, "amphore", 1, 8);
                e.bloc(700, "jarre", 1, 8);
                e.bloc(700, "poteries", 1, 8);
                e.achete(Items.CLAY_BALL, 24, 300, 8);
                e.achete(Items.BRICK, 16, 300, 6);
            }
            case "tisserande" -> {
                e.vend(400, Items.WHITE_WOOL, 8, 8);
                e.vend(400, Items.PINK_WOOL, 8, 8);
                e.bloc(700, "tapis_turquoise", 4, 8);
                e.bloc(700, "tapis_rose", 4, 8);
                e.bloc(600, "rideau_turquoise", 2, 8);
                e.bloc(600, "rideau_rose", 2, 8);
                e.bloc(500, "coussin_rose", 2, 8);
                e.achete(Items.WHITE_WOOL, 8, 300, 8);
                e.achete(Items.STRING, 12, 300, 6);
            }
            case "horloger" -> {
                e.vend(1200, Items.CLOCK, 1, 4);
                e.vend(800, Items.COMPASS, 1, 4);
                e.vend(3000, Items.RECOVERY_COMPASS, 1, 1);
                e.vend(600, Items.REPEATER, 2, 6);
                e.vend(700, Items.DAYLIGHT_DETECTOR, 1, 4);
                e.bloc(800, "carillon", 1, 6);
                e.achete(Items.REDSTONE, 16, 300, 6);
                e.achete(Items.GOLD_INGOT, 4, 900, 6);
            }
            case "teinturiere" -> {
                e.vend(200, Items.BLUE_DYE, 4, 8);
                e.vend(200, Items.PINK_DYE, 4, 8);
                e.vend(200, Items.RED_DYE, 4, 8);
                e.vend(200, Items.CYAN_DYE, 4, 8);
                e.vend(200, Items.PURPLE_DYE, 4, 8);
                e.vend(200, Items.YELLOW_DYE, 4, 8);
                e.vend(500, Items.CYAN_WOOL, 8, 8);
                e.achete(Items.LAPIS_LAZULI, 12, 400, 6);
                e.achete(Items.CORNFLOWER, 10, 200, 6);
            }
            case "papetier" -> {
                e.vend(400, Items.PAPER, 12, 12);
                e.vend(400, Items.BOOK, 2, 8);
                e.vend(700, Items.WRITABLE_BOOK, 1, 4);
                e.vend(200, Items.MAP, 1, 8);
                e.bloc(600, "pile_livres", 1, 8);
                e.bloc(500, "livre_ouvert", 1, 6);
                e.bloc(1200, "etagere_livres", 1, 6);
                List<Map.Entry<ResourceKey<Enchantment>, Integer>> livres = List.of(Map.entry(Enchantments.SMITE, 4), Map.entry(Enchantments.AQUA_AFFINITY, 1), Map.entry(Enchantments.DEPTH_STRIDER, 3), Map.entry(Enchantments.INFINITY, 1), Map.entry(Enchantments.FIRE_ASPECT, 2),
                        Map.entry(Enchantments.LUCK_OF_THE_SEA, 3), Map.entry(Enchantments.THORNS, 3), Map.entry(Enchantments.LOYALTY, 3));
                for (int i = 0; i < 2; i++) {
                    var l = livres.get((int) Math.floorMod(jour * 2 + i, (long) livres.size()));
                    e.vend(8000, EnchantedBookItem.createForEnchantment(new EnchantmentInstance(level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(l.getKey()), l.getValue())), 1);
                }
                e.achete(Items.SUGAR_CANE, 24, 300, 8);
                e.achete(Items.FEATHER, 12, 300, 6);
            }
            case "verrier" -> {
                e.vend(400, Items.GLASS, 16, 12);
                e.vend(500, Items.CYAN_STAINED_GLASS, 16, 8);
                e.vend(500, Items.PINK_STAINED_GLASS, 16, 8);
                e.vend(500, Items.GREEN_STAINED_GLASS, 16, 8);
                e.vend(300, Items.GLASS_BOTTLE, 6, 8);
                e.bloc(900, "vitrail", 2, 8);
                e.bloc(900, "vitre_15", 4, 8);
                e.achete(Items.SAND, 32, 300, 8);
                e.achete(Items.AMETHYST_SHARD, 8, 400, 6);
            }
            case "mosaiste" -> {
                e.bloc(600, "mosaique_turquoise", 8, 12);
                e.bloc(600, "mosaique_creme", 8, 12);
                e.bloc(600, "mosaique_rose", 8, 12);
                e.vend(600, Items.CYAN_GLAZED_TERRACOTTA, 8, 8);
                e.vend(600, Items.PINK_GLAZED_TERRACOTTA, 8, 8);
                e.vend(700, Items.PRISMARINE_BRICKS, 8, 8);
                e.achete(Items.PRISMARINE_SHARD, 12, 300, 6);
                e.achete(Items.TERRACOTTA, 32, 300, 6);
            }
            case "marchand" -> {
                e.vend(3500, Items.GOLDEN_APPLE, 1, 3);
                e.vend(3000, Items.SADDLE, 1, 2);
                e.vend(1500, Items.NAME_TAG, 1, 3);
                e.vend(9000, Items.ENDER_CHEST, 1, 1);
                e.vend(45000, Items.TOTEM_OF_UNDYING, 1, 1);
                e.bloc(1500, "globe", 1, 3);
                e.achete(Items.EMERALD, 2, 1000, 8);
                e.achete(Items.DIAMOND, 1, 3000, 4);
                // le marchand rend la monnaie a toute la cite
                e.change(0, 10, 1, 1);
                e.change(1, 1, 0, 10);
                e.change(1, 10, 2, 1);
                e.change(2, 1, 1, 10);
            }
            case "astronome" -> {
                e.vend(1600, Items.SPYGLASS, 1, 2);
                e.vend(1500, Items.ENDER_PEARL, 1, 6);
                e.vend(1400, Items.EXPERIENCE_BOTTLE, 4, 8);
                e.vend(900, Items.GLOWSTONE, 4, 8);
                e.vend(12000, Items.END_CRYSTAL, 1, 1);
                e.vend(800, Items.AMETHYST_SHARD, 8, 6);
                e.achete(Items.PHANTOM_MEMBRANE, 2, 600, 6);
                e.achete(Items.GLOWSTONE_DUST, 12, 400, 6);
            }
            default -> { }
        }
    }
}
