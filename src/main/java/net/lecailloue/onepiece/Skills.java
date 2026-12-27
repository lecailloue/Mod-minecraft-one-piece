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
        tree(Fruit.JIKI, Move.PISTOLS, Move.REPEL, Move.ATTRACT, Move.GIBSON, Move.CORNA, Move.DAMNED, Move.ROTTEN, Move.TITANSTRIKE, Move.TITANWAVE);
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
        tree(Fruit.LUNE, Move.MOONRIFT, Move.MOONSLASH, Move.MOONGROW, Move.MOONPIERCE, Move.MOONBLADES, Move.MOONDASH, Move.MOONFALL, Move.BLOODMOON);
        tree(Fruit.GOMU, Move.GUMPISTOL, Move.GUMROCKET, Move.GUMGATLING, Move.GUMWHIP, Move.GUMTORNADO, Move.GUMGEAR, Move.GUMCATAPULT, Move.GUMRAM, Move.GUMSAW, Move.GUMCLAP, Move.GUMGIANT,
                Move.GUMGEAR3, Move.GUMVOLLEY, Move.GUMCANNON, Move.GUMSTOMP, Move.GUMHUNT, Move.GUMSWEEP, Move.GUMBALLOON,
                Move.GUMSNAKE, Move.GUMLUNGE, Move.GUMBROKEN, Move.GUMFLURRY, Move.GUMSIDES, Move.GUMBLINK, Move.GUMLEAP, Move.GUMRICOCHET);
        tree(Fruit.TSUCHI, Move.EARTHROCK, Move.EARTHWAVE, Move.EARTHCRUSH, Move.EARTHCLAP, Move.EARTHARENA, Move.EARTHLAND, Move.EARTHMAX);
        tree(Fruit.MORI, Move.FORESTROOTS, Move.FORESTVINE, Move.FORESTLEAVES, Move.FORESTBIND, Move.FORESTSEED, Move.FORESTGROVE, Move.FORESTTREE, Move.FORESTOAKS, Move.FORESTSKY);
        tree(Fruit.DOKU, Move.POISONSHOT, Move.POISONCLOUD, Move.POISONPOOL, Move.POISONSKIN, Move.POISONHYDRA, Move.POISONGIANT);
        tree(Fruit.DORU, Move.WAXSHOT, Move.WAXLOCK, Move.WAXWALL, Move.WAXTWINS, Move.WAXARMOR, Move.WAXCAKE);
        tree(Fruit.SUBE, Move.SLIPDASH, Move.SLIPSPIN, Move.SLIPHANDS, Move.SLIPFLOOR, Move.SLIPSKIN, Move.SLIPPUCK);
        tree(Fruit.HORO, Move.HOROSHOT, Move.HOROTRIO, Move.HOROBIG, Move.HOROGIANT, Move.HOROGHOST);
        tree(Fruit.PHOENIX, Move.PHOENIXFORM, Move.PHOENIXFEATHERS, Move.PHOENIXDIVE, Move.PHOENIXCHAINS, Move.PHOENIXTWISTER, Move.PHOENIXLIFE, Move.PHOENIXREBIRTH);
        tree(Fruit.KITSUNE, Move.KITSUNEFORM);
        tree(Fruit.DRAGON, Move.DRAGONFORM, Move.DRAGONBREATH, Move.DRAGONDIVE, Move.DRAGONSTORM);
        tree(Fruit.PTERO, Move.PTEROFORM, Move.PTEROBREATH, Move.PTERODIVE, Move.PTEROBLADES, Move.PTEROGRAB, Move.PTEROEMBERS, Move.PTEROTWISTER, Move.PTEROFLOCK, Move.PTEROVOLCANO);
        tree(Fruit.SOLAR, Move.SOLARFORM, Move.SOLARPALM, Move.SOLARPUNCH, Move.SOLARWAVE, Move.SOLARGUARD);
        tree(Fruit.JURA, Move.JURAFORM, Move.JURABITE, Move.JURATAIL, Move.JURACHARGE, Move.JURACLAW, Move.JURAROAR, Move.JURAQUAKE, Move.JURACAGE, Move.JURAPACK, Move.JURAMETEOR);
        tree(Fruit.NEKO, Move.NEKOHYBRID, Move.NEKOBEAST, Move.NEKOAWAKE, Move.NEKOBITE, Move.NEKOBACHI, Move.NEKOOUREN, Move.NEKOKAMISORI, Move.NEKOHYOUBI, Move.NEKOTAIL, Move.NEKOGAICHOU, Move.NEKOTEKKAI, Move.NEKOMADARA, Move.NEKOROKUOGAN, Move.NEKOFLUID, Move.NEKOSAIDAI);
        tree(Fruit.YUKI, Move.SNOWBALLS, Move.SNOWSTEP, Move.SNOWQUAKE, Move.SNOWMEN, Move.SNOWGEAR, Move.BLIZZARD, Move.SNOWFIELD, Move.WHITEOUT);
    }

    /** Les techniques d'un fruit, de la plus faible a la plus forte. */
    public static List<Move> order(Fruit fruit) {
        List<Move> list = ORDER.get(fruit);
        return list != null ? list : new ArrayList<>(Move.of(fruit));
    }

    /** Les niveaux d'experience que coute la technique de ce rang (le rang 0 est offert). */
    public static int cost(int rank) { return rank <= 0 ? 0 : 2 + 3 * rank; }

    /** Les techniques offertes d'emblee : une seule, sauf le leopard dont les trois formes sont libres. */
    public static int base(Fruit fruit) { return fruit == Fruit.NEKO ? 3 : 1; }

    /** Combien de techniques ce joueur a debloquees pour ce fruit (au moins la premiere). */
    public static int count(Player player, Fruit fruit) {
        if (fruit == Fruit.NONE) return 0;
        int total = order(fruit).size();
        if (FreeRule.on(player)) return total;
        return Math.max(base(fruit), Math.min(total, player.getData(OnePieceMod.SKILLS).getOrDefault(fruit.key, base(fruit))));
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
        Haki.put(map, Haki.MAX);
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

    /** Un compte par fruit (dans l'ordre des fruits), puis la vision du futur, pour le client. */
    public static List<Integer> counts(Player player) {
        List<Integer> counts = new ArrayList<>();
        for (Fruit fruit : Fruit.values()) counts.add(fruit == Fruit.NONE ? 0 : count(player, fruit));
        counts.add(Haki.bought(player));
        return counts;
    }

    public static void send(ServerPlayer player) {
        if (player instanceof FakePlayer) return;
        net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(player, new Net.SkillSync(counts(player)));
        net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(player, new Net.UpgradeSync(upgrades(player)));
    }

    // ---- les ameliorations : 5 niveaux de force et 5 niveaux de recharge par technique

    public static final int MAX_UP = 5;
    /** Chaque niveau de recharge enleve 8 % du temps d'attente. */
    public static final float COOLDOWN_STEP = 0.08F;
    /** Chaque niveau de force ajoute 20 % de degats. */
    public static final float FORCE_STEP = 0.20F;
    /** Une technique lancee influence les degats pendant ce temps (10 s). */
    private static final int FORCE_WINDOW = 200;
    public static final int FORCE = 0, COOLDOWN = 1;

    /** Ce que la branche "force" d'une technique ameliore : les degats par defaut, ou autre chose. */
    public enum Boost { DAMAGE, BALLS, DRAGONS, ENERGY, CAGE, THREAD, HEAL, ZONE, LIFT, METEOR, CUBES, TREES, FEAR }

    private static final Map<Move, Boost> BOOSTS = new EnumMap<>(Move.class);

    static {
        BOOSTS.put(Move.RAIKYU, Boost.BALLS);
        BOOSTS.put(Move.RAIRYU, Boost.DRAGONS);
        BOOSTS.put(Move.MAXIM, Boost.ENERGY);
        BOOSTS.put(Move.BIRDCAGE, Boost.CAGE);
        BOOSTS.put(Move.SWING, Boost.THREAD);
        BOOSTS.put(Move.SEW, Boost.HEAL);
        BOOSTS.put(Move.PHOENIXLIFE, Boost.HEAL);
        BOOSTS.put(Move.JIGOKU, Boost.ZONE);
        BOOSTS.put(Move.MOKO, Boost.ZONE);
        BOOSTS.put(Move.METEOR, Boost.ZONE);
        BOOSTS.put(Move.LIFT, Boost.LIFT);
        BOOSTS.put(Move.GIANT, Boost.METEOR);
        for (Move move : new Move[]{Move.KAISHIN, Move.FISSURE, Move.QUAKE, Move.TILT, Move.BUBBLE}) BOOSTS.put(move, Boost.ZONE);
        for (Move move : new Move[]{Move.MOONBLADES, Move.MOONFALL, Move.BLOODMOON}) BOOSTS.put(move, Boost.ZONE);
        BOOSTS.put(Move.EARTHWAVE, Boost.ZONE);
        BOOSTS.put(Move.EARTHARENA, Boost.ZONE);
        BOOSTS.put(Move.EARTHLAND, Boost.CUBES);
        BOOSTS.put(Move.FORESTOAKS, Boost.TREES);
        BOOSTS.put(Move.FORESTLEAVES, Boost.ZONE);
        BOOSTS.put(Move.FORESTGROVE, Boost.ZONE);
        for (Move move : new Move[]{Move.POISONCLOUD, Move.POISONPOOL, Move.WAXWALL, Move.WAXCAKE, Move.SLIPFLOOR}) BOOSTS.put(move, Boost.ZONE);
        BOOSTS.put(Move.HOROSHOT, Boost.FEAR);
        BOOSTS.put(Move.HOROBIG, Boost.FEAR);
        BOOSTS.put(Move.SNOWBALLS, Boost.BALLS);
        for (Move move : new Move[]{Move.SNOWQUAKE, Move.SNOWFIELD, Move.BLIZZARD, Move.WHITEOUT}) BOOSTS.put(move, Boost.ZONE);
    }

    public static Boost boost(Move move) { return BOOSTS.getOrDefault(move, Boost.DAMAGE); }

    /** Seule l'arche n'a pas de branche de recharge : son amelioration, c'est l'energie. */
    public static boolean hasCooldownBranch(Move move) { return move != Move.MAXIM; }

    /** Les branches de cette technique : se changer en phoenix, en kitsune ou en dragon n'a rien a ameliorer, ni force, ni recharge. */
    public static boolean hasBranch(Move move, int kind) {
        if (move == Move.PHOENIXFORM || move == Move.KITSUNEFORM || move == Move.DRAGONFORM || move == Move.PTEROFORM || move == Move.SOLARFORM || move == Move.SOLARGUARD || move == Move.JURAFORM) return false;
        // une protection ou un desarmement ne fait pas de degats : seule la recharge s'ameliore
        if (kind == FORCE && (move == Move.GUMGEAR || move == Move.GUMGEAR3 || move == Move.GUMSNAKE || move == Move.POISONSKIN || move == Move.WAXARMOR || move == Move.SLIPSKIN || move == Move.SLIPHANDS || move == Move.HOROGHOST || move == Move.ARMOR || move == Move.ROTTEN)) return false;
        return kind != COOLDOWN || hasCooldownBranch(move);
    }

    /** Ce que chaque niveau ajoute : une part (0,15 = 15 %), ou un nombre pour les boules et les dragons. */
    public static float step(Boost boost) {
        return switch (boost) {
            case DAMAGE -> FORCE_STEP;
            case BALLS -> 3F;
            case CUBES, TREES -> 1F;
            case FEAR -> 0.03F;
            case DRAGONS -> 1F;
            case ENERGY -> 0.10F;
            case CAGE, THREAD, ZONE -> 0.15F;
            case HEAL, LIFT -> 0.25F;
            case METEOR -> 0.20F;
        };
    }

    public static boolean isCount(Boost boost) { return boost == Boost.BALLS || boost == Boost.DRAGONS || boost == Boost.CUBES || boost == Boost.TREES; }

    /** Le gain total a ce niveau, ecrit pour l'ecran : un nombre ou un pourcentage. */
    public static String amount(Boost boost, int level) {
        float total = step(boost) * level;
        return isCount(boost) ? String.valueOf(Math.round(total)) : String.valueOf(Math.round(total * 100));
    }

    /** Le facteur d'agrandissement d'une technique (1 sans amelioration). */
    public static float scale(Player player, Move move) { return 1F + step(boost(move)) * level(player, move, FORCE); }

    private static String upKey(Move move, int kind) { return move.name() + (kind == FORCE ? ":f" : ":c"); }

    public static int level(Player player, Move move, int kind) {
        return Math.max(0, Math.min(MAX_UP, player.getData(OnePieceMod.UPGRADES).getOrDefault(upKey(move, kind), 0)));
    }

    public static void setUpgrade(ServerPlayer player, Move move, int kind, int level) {
        Map<String, Integer> map = new HashMap<>(player.getData(OnePieceMod.UPGRADES));
        map.put(upKey(move, kind), level);
        player.setData(OnePieceMod.UPGRADES, map);
        send(player);
    }

    public static void clearUpgrades(ServerPlayer player) {
        player.setData(OnePieceMod.UPGRADES, new HashMap<>());
        send(player);
    }

    /** Les niveaux d'experience que coute le prochain niveau d'amelioration (la technique est au rang donne). */
    public static int upCost(int rank, int level) { return 3 + 2 * level + rank / 2; }

    /** Le temps d'attente d'une technique avec ce niveau de recharge, en ticks. */
    public static int cooldownWith(Move move, int level) {
        return Math.max(1, Math.round(move.cooldown * (1 - COOLDOWN_STEP * level)));
    }

    /** Le corps venimeux, l'hydre, le geant, la maree et le nuage : chaque niveau de recharge les fait aussi durer 10 % de plus. */
    public static final float LAST_STEP = 0.10F;

    public static boolean lasts(Move move) {
        return move == Move.POISONSKIN || move == Move.POISONHYDRA || move == Move.POISONGIANT || move == Move.POISONPOOL || move == Move.POISONCLOUD;
    }

    /** Par combien se multiplie la duree de cette technique. */
    public static float lasting(Player player, Move move) { return lasts(move) ? 1 + LAST_STEP * level(player, move, COOLDOWN) : 1; }

    public static int cooldown(Player player, Move move) { return cooldownWith(move, level(player, move, COOLDOWN)); }

    /** Le multiplicateur de degats de la derniere technique lancee (1 si aucune ne vient d'etre utilisee). */
    public static float force(ServerPlayer player) {
        Powers.Session session = Powers.session(player);
        if (session.lastMove == null || player.serverLevel().getGameTime() - session.lastMoveAt > FORCE_WINDOW) return 1F;
        // seules les techniques dont la force veut dire "plus de degats" les multiplient
        if (boost(session.lastMove) != Boost.DAMAGE) return 1F;
        // le leopard, le caoutchouc et la terre appliquent eux-memes leur force : pas de double comptage
        Fruit own = session.lastMove.fruit;
        if (own == Fruit.NEKO || own == Fruit.GOMU || own == Fruit.TSUCHI || own == Fruit.MORI
                || own == Fruit.PHOENIX || own == Fruit.DOKU || own == Fruit.DORU || own == Fruit.SUBE || own == Fruit.HORO || own == Fruit.DRAGON || own == Fruit.PTERO || own == Fruit.SOLAR || own == Fruit.JURA) return 1F;
        return 1F + FORCE_STEP * level(player, session.lastMove, FORCE);
    }

    public enum Up { UPGRADED, NO_XP, MAX, LOCKED, NO_FRUIT }

    /** Ameliore la force (kind 0) ou la recharge (kind 1) d'une technique du fruit du joueur. */
    public static Up upgrade(ServerPlayer player, Move move, int kind) {
        if (Powers.fruit(player) != move.fruit || move.fruit == Fruit.NONE) return Up.NO_FRUIT;
        if (!hasBranch(move, kind)) return Up.MAX;
        if (!has(player, move)) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.up_locked"), true);
            return Up.LOCKED;
        }
        int level = level(player, move, kind);
        if (level >= MAX_UP) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.max"), true);
            return Up.MAX;
        }
        int price = upCost(order(move.fruit).indexOf(move), level);
        boolean free = player.getAbilities().instabuild;
        if (!free && player.experienceLevel < price) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.no_xp", price), true);
            return Up.NO_XP;
        }
        if (!free) player.giveExperienceLevels(-price);
        setUpgrade(player, move, kind, level + 1);
        player.displayClientMessage(Component.translatable("onepiecemod.skill.upgraded",
                Component.translatable(move.translationKey()), level + 1), true);
        return Up.UPGRADED;
    }

    /** Pour le client : deux niveaux par technique (force puis recharge), dans l'ordre des techniques. */
    public static List<Integer> upgrades(Player player) {
        List<Integer> list = new ArrayList<>();
        for (Move move : Move.values()) {
            list.add(level(player, move, FORCE));
            list.add(level(player, move, COOLDOWN));
        }
        return list;
    }

    private Skills() {}
}
