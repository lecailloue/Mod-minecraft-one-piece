package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.component.FireworkExplosion;
import net.minecraft.world.item.component.Fireworks;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.ItemLike;

import it.unimi.dsi.fastutil.ints.IntList;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/** Les etals de Momijima, et la porte de ceux d'Elyshimasi (BoutiquesEly) : ce que chaque metier vend et achete, en Berrys. Tout se renouvelle chaque matin. Plus on a fait de missions (Quetes), moins on paie. */
public final class Boutiques {
    private static final Set<String> TIENNENT = Set.of("a_boulangere", "a_fermiere", "a_paysan", "a_pecheur", "a_forgeron", "a_archere", "a_mineur", "a_grandmere", "a_epices", "a_couturiere", "a_tavernier", "a_serveuse", "a_cartographe", "a_savant",
            "a_bucheron", "a_charpentier", "a_marchande", "a_vieux_marin", "a_musicien");
    private static final int JOUR = 24000;
    private static final Map<String, MerchantOffers> ETALS = new HashMap<>();
    private static long jour = -1;

    private Boutiques() {}

    public static boolean tient(String metier) { return TIENNENT.contains(metier) || BoutiquesEly.TIENNENT.contains(metier); }

    /** Un etal, pour quelqu'un : ses prix tiennent compte de sa remise. */
    static final class Etal {
        final MerchantOffers offres = new MerchantOffers();
        private final float remise;

        private Etal(float remise) { this.remise = remise; }

        private static Item berrys(int i) { return OnePieceMod.BERRYS.get(i).get(); }

        /** Le prix en deux tas au plus : des pieces et des billets, ou des billets et des liasses. */
        void vend(int prix, ItemStack quoi, int fois) {
            int p = Math.max(1, Math.round(prix * (1 - remise) / 100F));   // en centaines
            ItemCost a, b = null;
            if (p < 10) a = new ItemCost(berrys(0), p);
            else if (p < 640) {
                a = new ItemCost(berrys(1), p / 10);
                if (p % 10 > 0) b = new ItemCost(berrys(0), p % 10);
                if (p >= 100) {
                    a = new ItemCost(berrys(2), p / 100);
                    b = p / 10 % 10 > 0 ? new ItemCost(berrys(1), p / 10 % 10) : null;
                }
            } else a = new ItemCost(berrys(2), Math.min(64, p / 100));
            offres.add(new MerchantOffer(a, Optional.ofNullable(b), quoi, fois, 1, 0));
        }

        void vend(int prix, ItemLike quoi, int n, int fois) { vend(prix, new ItemStack(quoi, n), fois); }

        void bloc(int prix, String nom, int n, int fois) { vend(prix, BuiltInRegistries.ITEM.get(OnePieceMod.id(nom)), n, fois); }

        void achete(ItemLike quoi, int n, int prix, int fois) { offres.add(new MerchantOffer(new ItemCost(quoi, n), prix >= 1000 ? new ItemStack(berrys(1), prix / 1000) : new ItemStack(berrys(0), prix / 100), fois, 1, 0)); }

        void change(int de, int n, int vers, int m) { offres.add(new MerchantOffer(new ItemCost(berrys(de), n), new ItemStack(berrys(vers), m), 64, 0, 0)); }

        void potion(int prix, Holder<Potion> p, Item sorte, int n, int fois) {
            ItemStack s = new ItemStack(sorte, n);
            s.set(DataComponents.POTION_CONTENTS, new PotionContents(p));
            vend(prix, s, fois);
        }
    }

    static MerchantOffers offres(ServerLevel level, String metier, UUID qui, float remise) {
        long now = level.getServer().overworld().getDayTime() / JOUR;
        if (now != jour) {
            jour = now;
            ETALS.clear();
        }
        return ETALS.computeIfAbsent(metier + qui + Math.round(remise * 100), k -> remplis(level, metier, remise));
    }

    /** Il ouvre son etal a ce joueur. */
    static void ouvre(ServerLevel level, String metier, ServerPlayer p) {
        PetitPeuple.ouvre(p, net.minecraft.network.chat.Component.translatable("onepiecemod.habitant." + metier), offres(level, metier, p.getUUID(), Quetes.remise(p, metier)));
    }

    private static MerchantOffers remplis(ServerLevel level, String metier, float remise) {
        Etal e = new Etal(remise);
        if (BoutiquesEly.TIENNENT.contains(metier)) {
            BoutiquesEly.remplis(e, level, metier, jour);
            return e.offres;
        }
        switch (metier) {
            case "a_boulangere" -> {
                e.vend(600, OnePieceMod.MOMIJI_MANJU.get(), 4, 8);
                e.vend(300, Items.BREAD, 4, 12);
                e.vend(300, Items.COOKIE, 8, 12);
                e.vend(500, Items.PUMPKIN_PIE, 3, 8);
                e.vend(900, Items.CAKE, 1, 4);
                e.achete(Items.WHEAT, 16, 200, 8);
                e.achete(Items.EGG, 8, 200, 6);
            }
            case "a_fermiere" -> {
                e.vend(200, Items.APPLE, 6, 12);
                e.vend(300, Items.HONEY_BOTTLE, 2, 8);
                e.vend(200, Items.EGG, 6, 8);
                e.vend(400, Items.PUMPKIN, 4, 8);
                e.bloc(500, "automne_rouge", 8, 8);
                e.bloc(500, "automne_jaune", 8, 8);
                e.bloc(300, "automne_dahlia", 3, 8);
                e.bloc(300, "automne_aster", 3, 8);
                e.achete(Items.APPLE, 12, 200, 6);
                e.achete(Items.PUMPKIN, 6, 200, 6);
            }
            case "a_paysan" -> {
                e.vend(200, Items.WHEAT_SEEDS, 12, 12);
                e.vend(300, Items.CARROT, 8, 8);
                e.vend(300, Items.POTATO, 8, 8);
                e.vend(400, Items.BONE_MEAL, 12, 8);
                e.vend(700, Items.HAY_BLOCK, 4, 6);
                e.vend(900, Items.IRON_HOE, 1, 3);
                e.achete(Items.WHEAT, 20, 300, 8);
                e.achete(Items.BEETROOT, 16, 300, 6);
                e.achete(Items.ROTTEN_FLESH, 16, 200, 4);
            }
            case "a_pecheur" -> {
                e.vend(400, Items.COOKED_SALMON, 4, 12);
                e.vend(300, Items.COOKED_COD, 4, 12);
                e.vend(600, Items.FISHING_ROD, 1, 3);
                e.vend(1200, Items.TROPICAL_FISH_BUCKET, 1, 3);
                e.vend(6000, Items.NAUTILUS_SHELL, 1, 2);
                e.achete(Items.COD, 8, 300, 8);
                e.achete(Items.SALMON, 6, 300, 8);
                e.achete(Items.PUFFERFISH, 1, 400, 4);
                e.achete(Items.INK_SAC, 6, 300, 4);
            }
            case "a_forgeron" -> {
                e.vend(1500, Items.IRON_SWORD, 1, 3);
                e.vend(1500, Items.IRON_PICKAXE, 1, 3);
                e.vend(1400, Items.IRON_AXE, 1, 3);
                e.vend(1200, Items.SHIELD, 1, 3);
                e.vend(1800, Items.IRON_HELMET, 1, 2);
                e.vend(2800, Items.IRON_CHESTPLATE, 1, 2);
                e.vend(2400, Items.IRON_LEGGINGS, 1, 2);
                e.vend(1500, Items.IRON_BOOTS, 1, 2);
                e.vend(13000, Items.DIAMOND_SWORD, 1, 1);
                e.vend(15000, Items.DIAMOND_PICKAXE, 1, 1);
                e.vend(5000, Items.ANVIL, 1, 1);
                e.achete(Items.IRON_INGOT, 8, 700, 8);
                e.achete(Items.COAL, 16, 300, 8);
            }
            case "a_archere" -> {
                e.vend(300, Items.ARROW, 16, 12);
                e.vend(900, Items.SPECTRAL_ARROW, 8, 6);
                e.vend(1200, Items.BOW, 1, 3);
                e.vend(2000, Items.CROSSBOW, 1, 2);
                e.potion(900, Potions.SLOWNESS, Items.TIPPED_ARROW, 6, 4);
                e.potion(1000, Potions.POISON, Items.TIPPED_ARROW, 6, 4);
                e.achete(Items.FEATHER, 12, 300, 6);
                e.achete(Items.STRING, 12, 300, 6);
                e.achete(Items.LEATHER, 6, 400, 6);
            }
            case "a_mineur" -> {
                e.vend(200, Items.TORCH, 16, 16);
                e.vend(400, Items.RAIL, 16, 6);
                e.vend(300, Items.LADDER, 12, 8);
                e.vend(1800, Items.TNT, 2, 4);
                e.bloc(900, "lingots", 1, 2);
                e.vend(16000, Items.DIAMOND, 3, 1);
                e.achete(Items.RAW_IRON, 12, 700, 8);
                e.achete(Items.GOLD_INGOT, 4, 900, 8);
                e.achete(Items.DIAMOND, 1, 3000, 4);
                e.achete(Items.EMERALD, 2, 1000, 6);
            }
            case "a_grandmere" -> {
                e.potion(1000, Potions.STRONG_HEALING, Items.POTION, 1, 6);
                e.potion(1400, Potions.REGENERATION, Items.POTION, 1, 4);
                e.potion(1200, Potions.LONG_FIRE_RESISTANCE, Items.POTION, 1, 4);
                e.potion(800, Potions.LONG_NIGHT_VISION, Items.POTION, 1, 4);
                e.potion(1200, Potions.LONG_WATER_BREATHING, Items.POTION, 1, 4);
                e.potion(1600, Potions.STRONG_STRENGTH, Items.POTION, 1, 3);
                e.vend(300, Items.MILK_BUCKET, 1, 4);
                e.achete(Items.SWEET_BERRIES, 16, 200, 6);
                e.achete(Items.BROWN_MUSHROOM, 10, 300, 6);
            }
            case "a_epices" -> {
                e.vend(200, Items.SUGAR, 8, 12);
                e.vend(300, Items.COCOA_BEANS, 6, 8);
                e.vend(600, Items.GLOWSTONE_DUST, 6, 6);
                e.vend(900, Items.NETHER_WART, 4, 6);
                e.vend(1600, Items.BLAZE_POWDER, 2, 4);
                e.vend(4000, Items.GHAST_TEAR, 1, 2);
                e.vend(700, fusee(true), 8);
                e.achete(Items.DRIED_KELP, 16, 200, 6);
                e.achete(Items.GUNPOWDER, 6, 400, 6);
            }
            case "a_couturiere" -> {
                e.vend(400, Items.RED_WOOL, 8, 8);
                e.vend(400, Items.WHITE_WOOL, 8, 8);
                e.bloc(700, "fanions_automne", 4, 8);
                e.bloc(500, "linge_automne", 2, 6);
                e.bloc(900, "tapis_fort_c", 4, 8);
                e.bloc(900, "tapis_fort_b", 4, 8);
                e.bloc(1200, "etendard_rouge", 1, 6);
                e.bloc(600, "etendard_rouge_bas", 1, 6);
                e.vend(1000, Items.LEATHER_CHESTPLATE, 1, 2);
                e.achete(Items.WHITE_WOOL, 8, 300, 8);
                e.achete(Items.STRING, 12, 300, 6);
            }
            case "a_tavernier", "a_serveuse" -> {
                e.vend(500, OnePieceMod.CIDRE_MOMIJI.get(), 1, 12);
                e.vend(600, Items.COOKED_BEEF, 4, 8);
                e.vend(500, Items.COOKED_CHICKEN, 4, 8);
                e.vend(400, Items.MUSHROOM_STEW, 1, 6);
                e.vend(500, Items.RABBIT_STEW, 1, 6);
                // l'aubergiste rend la monnaie a tout le bourg
                e.change(0, 10, 1, 1);
                e.change(1, 1, 0, 10);
                e.change(1, 10, 2, 1);
                e.change(2, 1, 1, 10);
            }
            case "a_cartographe" -> {
                e.vend(200, Items.MAP, 1, 8);
                e.vend(800, Items.COMPASS, 1, 3);
                e.vend(1200, Items.CLOCK, 1, 3);
                e.vend(1600, Items.SPYGLASS, 1, 2);
                e.vend(1500, Items.ENDER_PEARL, 1, 6);
                e.bloc(1500, "globe_fort", 1, 3);
                e.achete(Items.PAPER, 16, 300, 6);
            }
            case "a_savant" -> {
                e.vend(400, Items.BOOK, 3, 8);
                e.vend(1400, Items.EXPERIENCE_BOTTLE, 4, 8);
                e.vend(1200, Items.BOOKSHELF, 2, 6);
                List<Map.Entry<ResourceKey<Enchantment>, Integer>> livres = List.of(Map.entry(Enchantments.SHARPNESS, 4), Map.entry(Enchantments.PROTECTION, 4), Map.entry(Enchantments.EFFICIENCY, 4), Map.entry(Enchantments.UNBREAKING, 3),
                        Map.entry(Enchantments.FORTUNE, 3), Map.entry(Enchantments.LOOTING, 3), Map.entry(Enchantments.POWER, 4), Map.entry(Enchantments.FEATHER_FALLING, 4), Map.entry(Enchantments.SILK_TOUCH, 1), Map.entry(Enchantments.RESPIRATION, 3));
                for (int i = 0; i < 3; i++) {
                    var l = livres.get((int) Math.floorMod(jour * 3 + i, (long) livres.size()));
                    e.vend(9000, EnchantedBookItem.createForEnchantment(new EnchantmentInstance(level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(l.getKey()), l.getValue())), 1);
                }
                e.bloc(600, "tas_livres", 2, 6);
                e.achete(Items.BOOK, 4, 400, 6);
            }
            case "a_bucheron" -> {
                e.vend(400, Items.SPRUCE_LOG, 16, 12);
                e.bloc(600, "automne_log", 16, 12);
                e.vend(300, Items.CHARCOAL, 12, 8);
                e.vend(900, Items.STONE_AXE, 1, 3);
                e.vend(400, Items.CAMPFIRE, 1, 6);
                e.achete(Items.SPRUCE_LOG, 32, 400, 8);
                e.achete(Items.OAK_LOG, 32, 400, 8);
            }
            case "a_charpentier" -> {
                e.vend(400, Items.SPRUCE_PLANKS, 32, 12);
                e.vend(500, Items.CHEST, 2, 6);
                e.vend(600, Items.BARREL, 2, 6);
                e.vend(700, Items.SPRUCE_BOAT, 1, 3);
                e.bloc(500, "tonneau_fort", 1, 6);
                e.bloc(500, "caisse_fort", 1, 6);
                e.bloc(500, "chaise_fort", 2, 6);
                e.achete(Items.SPRUCE_LOG, 32, 500, 6);
            }
            case "a_marchande" -> {
                e.vend(3000, Items.SADDLE, 1, 2);
                e.vend(1500, Items.NAME_TAG, 1, 3);
                e.vend(400, Items.LEAD, 2, 6);
                e.vend(3500, Items.GOLDEN_APPLE, 1, 3);
                e.vend(9000, Items.ENDER_CHEST, 1, 1);
                e.bloc(500, "jardiniere_automne", 1, 6);
                e.bloc(500, "tonneau_automne", 1, 6);
                e.bloc(900, "globe_fort", 1, 3);
                e.vend(45000, Items.TOTEM_OF_UNDYING, 1, 1);
                e.achete(Items.EMERALD, 2, 1000, 8);
                e.achete(Items.AMETHYST_SHARD, 8, 400, 6);
            }
            case "a_vieux_marin" -> {
                e.vend(500, Items.SEA_PICKLE, 3, 6);
                e.vend(2500, Items.TURTLE_SCUTE, 1, 4);
                e.vend(800, Items.PRISMARINE_CRYSTALS, 4, 6);
                e.vend(18000, Items.HEART_OF_THE_SEA, 1, 1);
                e.vend(28000, Items.TRIDENT, 1, 1);
                e.achete(Items.NAUTILUS_SHELL, 1, 2000, 4);
                e.achete(Items.KELP, 32, 200, 6);
            }
            case "a_musicien" -> {
                e.vend(600, Items.NOTE_BLOCK, 1, 6);
                e.vend(4000, Items.JUKEBOX, 1, 2);
                e.vend(3000, (jour & 1) == 0 ? Items.MUSIC_DISC_WAIT : Items.MUSIC_DISC_CAT, 1, 1);
                e.vend(3000, (jour & 1) == 0 ? Items.MUSIC_DISC_FAR : Items.MUSIC_DISC_STRAD, 1, 1);
                e.vend(900, Items.GOAT_HORN, 1, 2);
            }
            default -> { }
        }
        return e.offres;
    }

    /** Une fusee de la fete : des feuilles rouges et or dans le ciel de Momijima, des fleurs roses et turquoise dans celui d'Elyshimasi. */
    static ItemStack fusee(boolean momiji) {
        ItemStack s = new ItemStack(Items.FIREWORK_ROCKET, 4);
        s.set(DataComponents.FIREWORKS, new Fireworks(1, List.of(new FireworkExplosion(FireworkExplosion.Shape.STAR, momiji ? IntList.of(0xE2432E, 0xF0A83C) : IntList.of(0xF48CB0, 0xFFE2EC), IntList.of(momiji ? 0xFFE27A : 0xFFFFFF), true, true), new FireworkExplosion(FireworkExplosion.Shape.LARGE_BALL, momiji ? IntList.of(0xC8302E, 0xF6C04A) : IntList.of(0x3FC6C0, 0xF6C04A), IntList.of(momiji ? 0x8E1E28 : 0xF48CB0), false, true))));
        return s;
    }

    /** Ce que vaut cette pile, si c'est de l'argent. */
    private static int berrys(ItemStack s) {
        for (int i = 0, v = 100; i < 3; i++, v *= 10) if (s.is(OnePieceMod.BERRYS.get(i).get())) return v * s.getCount();
        return 0;
    }

    /** Pour les essais : un etal vide, un objet qui n'existe pas. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        // personne ne rachete plus cher qu'un autre ne vend, meme avec la plus forte remise
        Map<Item, Double> bas = new HashMap<>(), haut = new HashMap<>();
        List<String> tous = new java.util.ArrayList<>(TIENNENT);
        tous.addAll(BoutiquesEly.TIENNENT);
        for (String m : tous) for (MerchantOffer f : remplis(level, m, 0.25F)) {
            int paie = berrys(f.getBaseCostA()) + berrys(f.getCostB()), touche = berrys(f.getResult());
            if (paie > 0 && touche == 0) bas.merge(f.getResult().getItem(), paie / (double) f.getResult().getCount(), Math::min);
            if (paie == 0 && touche > 0) haut.merge(f.getBaseCostA().getItem(), touche / (double) f.getBaseCostA().getCount(), Math::max);
        }
        haut.forEach((quoi, n) -> { if (bas.getOrDefault(quoi, 1e9) < n) mal.append(quoi).append(" se revend ").append(n).append(" pour ").append(bas.get(quoi)).append(" ; "); });
        for (String m : tous) {
            MerchantOffers o = remplis(level, m, 0.1F);
            if (o.size() < 5) mal.append(m).append(" n'a que ").append(o.size()).append(" echanges ; ");
            for (MerchantOffer f : o) if (f.getResult().isEmpty() || f.getCostA().isEmpty() || f.getCostA().getCount() > 64) mal.append(m).append(" : ").append(f.getCostA()).append(" -> ").append(f.getResult()).append(" ; ");
        }
        return mal.toString();
    }
}
