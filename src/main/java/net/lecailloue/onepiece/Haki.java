package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

import java.util.HashMap;
import java.util.Map;

/**
 * Le haki de l'observation, l'onglet Haki de l'arbre de competences : la vision du futur, cinq niveaux qui se paient en experience et ne dependent
 * d'aucun fruit. Le premier ouvre le Snakeman (SnakeForm) ; dans cette forme, qui voit plus loin que son adversaire esquive tous ses coups directs.
 */
public final class Haki {
    public static final int MAX = 5;
    private static final String KEY = "haki_future";

    /** Jusqu'ou il voit dans le futur : 0 (pas encore) a 5. Avec les fruits libres, au plus loin. */
    public static int future(LivingEntity who) {
        if (!(who instanceof Player player)) return 0;
        return FreeRule.on(player) ? MAX : bought(player);
    }

    /** Ce qu'il a vraiment paye. */
    public static int bought(Player player) { return Math.max(0, Math.min(MAX, player.getData(OnePieceMod.SKILLS).getOrDefault(KEY, 0))); }

    /** Le prix du niveau suivant, en niveaux d'experience. */
    public static int cost(int level) { return 10 + 5 * level; }

    static void put(Map<String, Integer> map, int level) { map.put(KEY, level); }

    public static void set(ServerPlayer player, int level) {
        Map<String, Integer> map = new HashMap<>(player.getData(OnePieceMod.SKILLS));
        put(map, level);
        player.setData(OnePieceMod.SKILLS, map);
        Skills.send(player);
    }

    /** Il paie le niveau suivant ; vrai si c'est fait. */
    static boolean buy(ServerPlayer player) {
        int level = bought(player), price = cost(level);
        if (player.isSpectator() || !player.isAlive()) return false;
        if (level >= MAX) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.max"), true);
            return false;
        }
        boolean free = player.getAbilities().instabuild;
        if (!free && player.experienceLevel < price) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.no_xp", price), true);
            return false;
        }
        if (!free) player.giveExperienceLevels(-price);
        set(player, level + 1);
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1.6F, 0.7F + 0.12F * level);
        player.displayClientMessage(Component.translatable("onepiecemod.haki.future.up", level + 1), true);
        return true;
    }

    private Haki() {}
}
