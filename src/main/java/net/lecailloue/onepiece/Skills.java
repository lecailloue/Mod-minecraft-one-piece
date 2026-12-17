package net.lecailloue.onepiece;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.common.util.FakePlayer;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * L'arbre de competences de chaque fruit. On ne dispose d'abord que de la premiere technique ; les autres se
 * debloquent avec des niveaux d'experience, une par une, de la plus faible a la plus forte.
 */
public final class Skills {
    private static final Map<Fruit, List<Move>> ORDER = new EnumMap<>(Fruit.class);

    private static void tree(Fruit fruit, Move... moves) { ORDER.put(fruit, List.of(moves)); }

    static {
        tree(Fruit.BARA, Move.HO, Move.CAR, Move.FLOAT, Move.DODGE, Move.SENBEI, Move.CRAWL, Move.DISARM, Move.CIRCUS, Move.FESTIVAL);
        tree(Fruit.MOCHI, Move.TSUKI, Move.KAKU, Move.YAKI, Move.YANAGI, Move.NAGARE, Move.ZANGIRI, Move.DONUTS, Move.BODY);
        tree(Fruit.HANA, Move.DOS, Move.SLAP, Move.CLUTCH, Move.OJOS, Move.CIEN, Move.WING, Move.GIGANTE);
        tree(Fruit.JIKI, Move.PISTOLS, Move.REPEL, Move.ATTRACT, Move.GIBSON, Move.CORNA, Move.DAMNED, Move.ROTTEN);
        tree(Fruit.YAMI, Move.DARK_FIST, Move.KUROUZU, Move.LIBERATION, Move.ABSORB, Move.BLACK_HOLE);
        tree(Fruit.SUPA, Move.SPAR_CLAW, Move.ATOMIC_SPAR, Move.ATOMIC_SPURT, Move.SPIRAL_HOLLOW, Move.SPIDER, Move.DAISY);
        tree(Fruit.ZUSHI, Move.ROCK, Move.MOKO, Move.JIGOKU, Move.LIFT, Move.METEOR, Move.GIANT);
        tree(Fruit.SORU, Move.PROMETHEUS, Move.RECALL, Move.ZEUS, Move.NAPOLEON, Move.GUARDIAN);
        tree(Fruit.GURA, Move.KAISHIN, Move.FISSURE, Move.BUBBLE, Move.QUAKE, Move.TILT);
        tree(Fruit.ITO, Move.TAMAITO, Move.SWING, Move.GOSHIKI, Move.OVERHEAT, Move.PARASITE, Move.SEW, Move.BIRDCAGE);
        tree(Fruit.YOMI, Move.HITODAMA, Move.SLASH, Move.SOUL, Move.LULLABY, Move.PARADE);
        tree(Fruit.BISU, Move.DISCS, Move.PRETZEL, Move.SOLDIER, Move.ARMOR, Move.ARMY, Move.SNACK);
        tree(Fruit.MERA, Move.HIGAN, Move.HIKEN, Move.HOTARUBI, Move.HIBASHIRA, Move.ENTEI);
        tree(Fruit.HIE, Move.PARTISAN, Move.PHEASANT, Move.ICE_TIME, Move.ICE_AGE);
        tree(Fruit.MAGU, Move.MEIGO, Move.DAIFUNKA, Move.INUGAMI, Move.RYUSEI);
        tree(Fruit.GORO, Move.KARI, Move.RAIKYU, Move.HODEN, Move.RAIUN, Move.RAIRYU, Move.RAIGO, Move.MAMARAGAN, Move.MAXIM);
        tree(Fruit.PIKA, Move.LASER, Move.MURAKUMO, Move.YATA, Move.LIGHT_KICK, Move.YASAKANI);
        tree(Fruit.OPE, Move.ROOM, Move.SHAMBLES, Move.AMPUTATE, Move.TAKT, Move.GAMMA_KNIFE, Move.MES);
        tree(Fruit.SUNA, Move.SPADA, Move.GROUND_DEATH, Move.GRANDE_ESPADA, Move.SABLES, Move.GIRASOLE);
    }

    /** Les techniques d'un fruit, de la plus faible a la plus forte. */
    public static List<Move> order(Fruit fruit) {
        List<Move> list = ORDER.get(fruit);
        return list != null ? list : new ArrayList<>(Move.of(fruit));
    }

    /** Les niveaux d'experience que coute la technique de ce rang (le rang 0 est offert). */
    public static int cost(int rank) { return rank <= 0 ? 0 : 2 + 3 * rank; }

    /** Combien de techniques ce joueur a debloquees pour ce fruit (au moins la premiere). */
    public static int count(Player player, Fruit fruit) {
        if (fruit == Fruit.NONE) return 0;
        int total = order(fruit).size();
        return Math.max(1, Math.min(total, player.getData(OnePieceMod.SKILLS).getOrDefault(fruit.key, 1)));
    }

    public static boolean has(Player player, Move move) {
        return order(move.fruit).indexOf(move) < count(player, move.fruit);
    }

    public static void set(ServerPlayer player, Fruit fruit, int count) {
        Map<String, Integer> map = new HashMap<>(player.getData(OnePieceMod.SKILLS));
        map.put(fruit.key, count);
        player.setData(OnePieceMod.SKILLS, map);
        send(player);
    }

    /** Tout debloquer (pour les tests et pour le mode createur d'un serveur de jeu). */
    public static void unlockAll(ServerPlayer player) {
        Map<String, Integer> map = new HashMap<>();
        for (Fruit fruit : Fruit.values()) if (fruit != Fruit.NONE) map.put(fruit.key, order(fruit).size());
        player.setData(OnePieceMod.SKILLS, map);
        send(player);
    }

    public enum Result { UNLOCKED, NO_XP, DONE, NO_FRUIT }

    /** Debloque la technique suivante du fruit du joueur, si ses niveaux le permettent. */
    public static Result unlockNext(ServerPlayer player) {
        Fruit fruit = Powers.fruit(player);
        if (fruit == Fruit.NONE) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.nofruit"), true);
            return Result.NO_FRUIT;
        }
        List<Move> order = order(fruit);
        int have = count(player, fruit);
        if (have >= order.size()) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.done"), true);
            return Result.DONE;
        }
        int price = cost(have);
        boolean free = player.getAbilities().instabuild;
        if (!free && player.experienceLevel < price) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.no_xp", price), true);
            return Result.NO_XP;
        }
        if (!free) player.giveExperienceLevels(-price);
        set(player, fruit, have + 1);
        player.displayClientMessage(Component.translatable("onepiecemod.skill.unlocked",
                Component.translatable(order.get(have).translationKey())), true);
        return Result.UNLOCKED;
    }

    /** Un compte par fruit (dans l'ordre des fruits), pour le client. */
    public static List<Integer> counts(Player player) {
        List<Integer> counts = new ArrayList<>();
        for (Fruit fruit : Fruit.values()) counts.add(fruit == Fruit.NONE ? 0 : count(player, fruit));
        return counts;
    }

    public static void send(ServerPlayer player) {
        if (player instanceof FakePlayer) return;
        net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(player, new Net.SkillSync(counts(player)));
    }

    private Skills() {}
}
