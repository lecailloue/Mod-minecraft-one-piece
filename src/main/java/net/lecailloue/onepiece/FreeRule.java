package net.lecailloue.onepiece;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;

/**
 * La regle "fruits libres" (/fruit libre, ou /gamerule fruitsLibres) : tant qu'elle est active dans ce monde, celui qui mange un fruit a tout de
 * suite toutes ses techniques, et plus aucune ne demande quoi que ce soit : ni forme deja prise, ni nuit, ni neige, ni Room. Quand une technique a
 * besoin d'une forme, la forme se prend toute seule et la technique part des qu'elle est prete. Rien n'est ecrit sur les joueurs : une fois la
 * regle coupee, chacun retrouve ce qu'il avait debloque.
 */
public final class FreeRule {
    /** Combien de temps, en ticks, une technique attend que sa forme soit prete. */
    private static final int PATIENCE = 160;
    private static GameRules.Key<GameRules.BooleanValue> key;

    /** Au chargement du mod, avant que le moindre monde ne lise ses regles. */
    static void register() {
        key = GameRules.register("fruitsLibres", GameRules.Category.PLAYER, GameRules.BooleanValue.create(false, (server, value) -> server.getPlayerList().getPlayers().forEach(Skills::send)));
    }

    /** Seul le serveur connait la regle : le client, lui, recoit la liste des techniques. */
    public static boolean on(Player player) { return !player.level().isClientSide && player.level().getGameRules().getBoolean(key); }

    static void set(MinecraftServer server, boolean on) { server.getGameRules().getRule(key).set(on, server); }

    static int command(CommandSourceStack source, boolean on) {
        set(source.getServer(), on);
        source.sendSuccess(() -> Component.translatable(on ? "onepiecemod.libre.on" : "onepiecemod.libre.off"), true);
        return 1;
    }

    /** Sans "on" ni "off", la commande change d'avis. */
    static int flip(CommandSourceStack source) { return command(source, !source.getServer().getGameRules().getBoolean(key)); }

    // ------------------------------------------------------------------ prendre la forme a sa place

    /** La forme (ou la Room) qui manque pour lancer cette technique ; null si rien ne manque. */
    static Move missing(ServerPlayer player, Move move) {
        Powers.Session s = Powers.session(player);
        return switch (move.fruit) {
            case GOMU -> GumForm.gearTwo(move) && s.gear == 0 ? Move.GUMGEAR : GearForm.is(move) && (s.gear < 2 || s.snake) ? Move.GUMGEAR3 : SnakeForm.is(move) && !s.snake ? Move.GUMSNAKE : null;
            case NEKO -> NekoForm.missing(s, move);
            case JIKI -> (move == Move.TITANSTRIKE || move == Move.TITANWAVE) && !TitanForm.is(player) ? Move.ROTTEN : null;
            case OPE -> move != Move.ROOM && !OpeEntity.inRoom(player, player.position()) ? Move.ROOM : null;
            case PHOENIX -> beast(s, move, Move.PHOENIXFORM);
            case DRAGON -> beast(s, move, Move.DRAGONFORM);
            case PTERO -> beast(s, move, Move.PTEROFORM);
            case SOLAR -> beast(s, move, Move.SOLARFORM);
            case JURA -> beast(s, move, Move.JURAFORM);
            default -> null;
        };
    }

    private static Move beast(Powers.Session s, Move move, Move form) { return move != form && s.form == 0 ? form : null; }

    /** Prend d'abord cette forme ; la technique suivra d'elle-meme. Faux si elle recharge encore, ou s'il n'y a pas la place de se transformer. */
    static boolean after(ServerPlayer player, Move form, Move move) {
        Powers.Session s = Powers.session(player);
        s.readyAt[form.ordinal()] = 0;
        // une Room restee ailleurs se fermerait au lieu de s'ouvrir ici
        if (form == Move.ROOM && s.room != null) {
            s.room.discard();
            s.room = null;
        }
        if (!Moves.use(player, form)) return false;
        EarthForm.start(player.serverLevel(), player, (job, t) -> {
            // mort, un autre fruit, ou il a deja quitte cette forme : il a change d'avis
            if (t > PATIENCE || player.isRemoved() || !player.isAlive() || Powers.session(player) != s || Powers.fruit(player) != move.fruit || missing(player, move) != null) return true;
            if (!ready(player, s, move, t)) return false;
            Moves.use(player, move);
            return true;
        });
        return true;
    }

    private static boolean ready(ServerPlayer player, Powers.Session s, Move move, int t) {
        return switch (move.fruit) {
            case GOMU -> GumForm.refusal(player, move) == null;
            case NEKO -> t > 4 && NekoForm.refusal(player, move) == null;
            case JIKI -> TitanForm.ready(s);
            case PTERO -> PteroForm.ready(player);
            case SOLAR -> SolarForm.ready(player);
            case JURA -> JuraForm.ready(player);
            // le temps qu'on le voie change, ou que la Room s'ouvre
            case DRAGON, PHOENIX -> t > 10;
            default -> t > 4;
        };
    }

    private FreeRule() {}
}
