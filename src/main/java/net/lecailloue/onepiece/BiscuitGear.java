package net.lecailloue.onepiece;

import net.minecraft.Util;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ShieldItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.SimpleTier;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.EnumMap;
import java.util.List;

/**
 * L'armure croustillante, l'epee et le bouclier de biscuit : le fruit du biscuit les cree (et les remet a neuf), et les
 * fragments du golem permettent de les fabriquer. Le modele porte est cote client (BiscuitArmor).
 */
public final class BiscuitGear {
    private static final DeferredRegister<ArmorMaterial> MATERIALS = DeferredRegister.create(Registries.ARMOR_MATERIAL, OnePieceMod.MODID);
    private static final ResourceLocation SKIN = OnePieceMod.id("textures/entity/zoan_biscuit_armor.png");

    public static final DeferredItem<Item> FRAGMENT = OnePieceMod.ITEMS.register("fragment_croustillant",
            () -> new Item(new Item.Properties().food(new FoodProperties.Builder().nutrition(4).saturationModifier(0.4F).build())));

    private static final DeferredHolder<ArmorMaterial, ArmorMaterial> CRUNCHY = MATERIALS.register("biscuit", () -> new ArmorMaterial(
            Util.make(new EnumMap<>(ArmorItem.Type.class), m -> {
                m.put(ArmorItem.Type.HELMET, 4);
                m.put(ArmorItem.Type.CHESTPLATE, 9);
                m.put(ArmorItem.Type.LEGGINGS, 7);
                m.put(ArmorItem.Type.BOOTS, 3);
                m.put(ArmorItem.Type.BODY, 11);
            }), 12, SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(FRAGMENT.get()), List.of(new ArmorMaterial.Layer(OnePieceMod.id("biscuit"))), 3, 0.1F));

    /** Une piece : toutes partagent la texture du modele 3D. */
    private static final class Piece extends ArmorItem {
        Piece(Type type) { super(CRUNCHY, type, new Item.Properties().durability(type.getDurability(34)).rarity(Rarity.RARE)); }

        @Override
        public ResourceLocation getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, ArmorMaterial.Layer layer, boolean inner) { return SKIN; }
    }

    public static final DeferredItem<Item> HELMET = OnePieceMod.ITEMS.register("casque_croustillant", () -> new Piece(ArmorItem.Type.HELMET));
    public static final DeferredItem<Item> CHEST = OnePieceMod.ITEMS.register("plastron_croustillant", () -> new Piece(ArmorItem.Type.CHESTPLATE));
    public static final DeferredItem<Item> LEGS = OnePieceMod.ITEMS.register("jambieres_croustillantes", () -> new Piece(ArmorItem.Type.LEGGINGS));
    public static final DeferredItem<Item> BOOTS = OnePieceMod.ITEMS.register("bottes_croustillantes", () -> new Piece(ArmorItem.Type.BOOTS));

    private static Tier tier(int uses, float bonus) { return new SimpleTier(BlockTags.INCORRECT_FOR_DIAMOND_TOOL, uses, 7, bonus, 14, () -> Ingredient.of(FRAGMENT.get())); }

    private static Item sword(Tier tier, Rarity rarity) { return new SwordItem(tier, new Item.Properties().rarity(rarity).attributes(SwordItem.createAttributes(tier, 3, -2.4F))); }

    public static final DeferredItem<Item> SWORD = OnePieceMod.ITEMS.register("epee_croustillante", () -> sword(tier(900, 3.5F), Rarity.RARE));
    /** Butin du golem : la plus forte des deux lames. */
    public static final DeferredItem<Item> GOLEM_BLADE = OnePieceMod.ITEMS.register("lame_du_golem", () -> sword(tier(2000, 6), Rarity.EPIC));
    public static final DeferredItem<Item> SHIELD = OnePieceMod.ITEMS.register("bouclier_biscuit", () -> new ShieldItem(new Item.Properties().durability(700).rarity(Rarity.RARE)) {
        @Override public boolean isValidRepairItem(ItemStack shield, ItemStack with) { return with.is(FRAGMENT.get()); }
    });

    static void init(IEventBus bus) { MATERIALS.register(bus); }

    /** Tout ce que le fruit sait faire, dans l'ordre du creatif. */
    public static List<DeferredItem<Item>> all() { return List.of(HELMET, CHEST, LEGS, BOOTS, SWORD, SHIELD, FRAGMENT, GOLEM_BLADE); }

    /** L'exemplaire que le joueur a deja (remis a neuf), sinon un tout neuf. */
    private static ItemStack mine(ServerPlayer player, Item item) {
        Inventory bag = player.getInventory();
        for (int i = 0; i < bag.getContainerSize(); i++) {
            ItemStack stack = bag.getItem(i);
            if (!stack.is(item)) continue;
            bag.setItem(i, ItemStack.EMPTY);
            stack.setDamageValue(0);
            return stack;
        }
        return new ItemStack(item);
    }

    /** L'armure se forme sur le joueur, avec l'epee et le bouclier ; ce qu'il portait va dans son sac. */
    public static void equip(ServerPlayer player) {
        EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET, EquipmentSlot.OFFHAND};
        List<DeferredItem<Item>> pieces = List.of(HELMET, CHEST, LEGS, BOOTS, SHIELD);
        for (int i = 0; i < slots.length; i++) {
            ItemStack made = mine(player, pieces.get(i).get()), worn = player.getItemBySlot(slots[i]);
            player.setItemSlot(slots[i], made);
            if (!worn.isEmpty()) player.getInventory().placeItemBackInInventory(worn);
        }
        ItemStack sword = mine(player, SWORD.get());
        if (player.getMainHandItem().isEmpty()) player.setItemSlot(EquipmentSlot.MAINHAND, sword);
        else player.getInventory().placeItemBackInInventory(sword);
        player.serverLevel().sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(FRAGMENT.get())), player.getX(), player.getY() + 1, player.getZ(), 60, 0.5, 0.8, 0.5, 0.08);
        player.level().playSound(null, player.blockPosition(), SoundEvents.ROOTED_DIRT_PLACE, SoundSource.PLAYERS, 1.5F, 0.8F);
    }

    private BiscuitGear() {}
}
