package net.lecailloue.onepiece.ship;

import java.util.List;
import java.util.Locale;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;

/**
 * Ce qu'on paie, en niveaux d'experience, pour ameliorer un bateau (l'onglet Bateau de l'arbre de competences) : de meilleures voiles, et de plus grands
 * coffres. Les niveaux appartiennent au bateau : demonte, il les garde dans son objet.
 */
public final class ShipRefit {
    public static final int SPEED = 0, HOLD = 1;
    /** Vingt-cinq blocs par seconde : aucun bateau ne va plus vite, meme ameliore. */
    public static final double TOP = 1.25;
    /** Jusqu'a combien de blocs de la coque on peut l'ameliorer sans etre a bord. */
    public static final double NEAR = 24;
    private static final String[] KEYS = {"Voiles", "Cale"};
    private static final List<MenuType<ChestMenu>> MENUS = List.of(MenuType.GENERIC_9x3, MenuType.GENERIC_9x4, MenuType.GENERIC_9x5, MenuType.GENERIC_9x6);

    /** Le dernier niveau de cette amelioration ; zero quand ce bateau n'a plus rien a y gagner. */
    public static int max(ShipPlan plan, int what) { return what == HOLD ? MENUS.size() - 1 : plan.cruise < TOP ? 5 : 0; }

    /** Son allure a ce niveau : chaque niveau comble quinze centiemes de ce qui lui manque pour aller a vingt-cinq. Les lents y gagnent le plus, et aucun ne rattrape un autre. */
    public static double cruise(ShipPlan plan, int level) { return plan.cruise + (TOP - plan.cruise) * 0.15 * level; }

    /** Combien de cases a chacun de ses coffres. */
    public static int room(int level) { return 9 * (3 + level); }

    /** Le prix du niveau suivant, en niveaux d'experience : agrandir quatre-vingt-neuf coffres coute plus cher que d'en agrandir un. */
    public static int cost(ShipPlan plan, int what, int level) { return what == SPEED ? 5 + 3 * level : 6 + 4 * level + plan.chests.length / 6; }

    /** Une allure en noeuds, comme sur le panneau : un noeud vaut un bloc par seconde. */
    public static String knots(double cruise) {
        String text = String.format(Locale.ROOT, "%.1f", cruise * 20);
        return text.endsWith(".0") ? text.substring(0, text.length() - 2) : text;
    }

    static ChestMenu menu(int level, int id, net.minecraft.world.entity.player.Inventory inventory, net.minecraft.world.Container chest) { return new ChestMenu(MENUS.get(level), id, inventory, chest, 3 + level); }

    /** Assez pres de ce bateau pour l'ameliorer. */
    public static boolean near(net.minecraft.world.entity.Entity who, ShipEntity ship) { return !ship.isRemoved() && who.level() == ship.level() && who.distanceToSqr(ship) < Mth.square(ship.plan.reach + NEAR); }

    /** Il paie le niveau suivant ; rend vrai si c'est fait. */
    static boolean buy(ServerPlayer player, ShipEntity ship, int what) {
        if (what != SPEED && what != HOLD || player.isSpectator() || !player.isAlive() || !near(player, ship)) return false;
        int level = ship.refit(what);
        if (level >= max(ship.plan, what)) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.max"), true);
            return false;
        }
        int price = cost(ship.plan, what, level);
        boolean free = player.getAbilities().instabuild;
        if (!free && player.experienceLevel < price) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.no_xp", price), true);
            return false;
        }
        if (!free) player.giveExperienceLevels(-price);
        ship.refit(what, level + 1);
        ship.level().playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.SMITHING_TABLE_USE, net.minecraft.sounds.SoundSource.PLAYERS, 1, what == SPEED ? 1.1F : 0.8F);
        player.displayClientMessage(what == SPEED ? Component.translatable("onepiecemod.bateau.plus_vite", knots(ship.cruise())) : Component.translatable("onepiecemod.bateau.plus_grand", room(level + 1)), true);
        return true;
    }

    // ------------------------------------------------------------------ dans l'objet

    /** Le niveau de cette amelioration, sur un bateau plie dans la poche. */
    public static int of(ItemStack stack, int what) {
        CustomData data = stack.get(DataComponents.CUSTOM_DATA);
        return data == null ? 0 : Mth.clamp(data.copyTag().getInt(KEYS[what]), 0, 15);
    }

    static void write(CompoundTag tag, ShipEntity ship) { for (int i = 0; i < KEYS.length; i++) if (ship.refit(i) > 0) tag.putInt(KEYS[i], ship.refit(i)); }

    static void read(CompoundTag tag, ShipEntity ship) { for (int i = 0; i < KEYS.length; i++) ship.refit(i, tag.getInt(KEYS[i])); }

    /** Le bateau redevient un objet, avec ses ameliorations. */
    static ItemStack pack(ShipEntity ship, ItemStack stack) {
        CompoundTag tag = new CompoundTag();
        write(tag, ship);
        if (!tag.isEmpty()) stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        return stack;
    }

    static void unpack(ItemStack stack, ShipEntity ship) { for (int i = 0; i < KEYS.length; i++) ship.refit(i, of(stack, i)); }

    private ShipRefit() {}
}
