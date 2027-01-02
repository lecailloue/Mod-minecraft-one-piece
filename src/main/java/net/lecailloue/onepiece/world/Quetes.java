package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.Habitant;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Pirate;
import net.lecailloue.onepiece.QueteNet;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.FireworkRocketEntity;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

/**
 * Les missions de Momijima (l'ile 2.3). Un habitant les propose, un autre parfois les finit ; l'histoire mene aux quatre boss, le reste fait vivre l'ile. Les textes sont dans tools/quetes.py (onepiecemod.quete.*), les
 * fenetres dans client/DialogueScreen, JournalScreen et QueteClient, ce que les gens vendent dans Boutiques.
 * <p>
 * Ce qu'on retient d'un joueur (OnePieceMod.QUETES), cle par cle : "id" l'etape ou il en est (autant que d'etapes : il n'a plus qu'a revenir ; -1 : finie), "id#n" ce qu'il a deja fait de l'etape (un compte, ou un bit par endroit),
 * "id#j" le jour ou il l'a faite (celles qui reviennent chaque matin), "id#t" la seconde ou il sera trop tard, "id#l" la plage tiree au sort, "@suivi" le rang de celle que montre la fleche.
 */
public final class Quetes {
    public enum Genre { PARLE, VA, TUE, APPORTE }

    /** Ce qu'on demande d'apporter, ou ce qu'on donne. */
    public record Objet(Supplier<? extends Item> quoi, int n) {
        public ItemStack pile() { return new ItemStack(quoi.get(), n); }
    }

    /** quoi : des metiers (PARLE), des lieux (VA), une creature ou "pirate" puis son lieu (TUE). */
    public record Etape(Genre genre, List<String> quoi, int n, List<Objet> objets) {
        public int combien() { return genre == Genre.TUE ? n : genre == Genre.APPORTE ? 1 : quoi.size(); }
    }

    public record Quete(String id, String donneur, String rend, List<String> avant, boolean jour, int temps, int berrys, List<Objet> gain, List<Etape> etapes) {
        public MutableComponent titre() { return Component.translatable("onepiecemod.quete." + id); }

        public boolean histoire() { return HISTOIRE.contains(id); }
    }

    private static final List<String> HISTOIRE = List.of("bienvenue", "prisonnier", "or", "roi", "arbre", "heros");
    /** Les plages ou debarquent les pirates recherches : une par jour. */
    private static final List<String> PLAGES = List.of("plage_est", "crique_nord", "plage_ouest", "arche");

    private static Etape parle(String... qui) { return new Etape(Genre.PARLE, List.of(qui), 1, List.of()); }

    private static Etape va(String... ou) { return new Etape(Genre.VA, List.of(ou), 1, List.of()); }

    private static Etape tue(String qui, int n, String ou) { return new Etape(Genre.TUE, List.of(qui, ou), n, List.of()); }

    private static Etape apporte(Objet... quoi) { return new Etape(Genre.APPORTE, List.of(), 1, List.of(quoi)); }

    private static Objet de(Item quoi, int n) { return new Objet(() -> quoi, n); }

    private static Quete quete(String id, String donneur, String rend, String avant, boolean jour, int temps, int berrys, List<Objet> gain, Etape... etapes) {
        return new Quete(id, donneur, rend == null ? donneur : rend, avant.isEmpty() ? List.of() : List.of(avant.split(" ")), jour, temps, berrys, gain, List.of(etapes));
    }

    public static final List<Quete> TOUTES = List.of(
            // l'histoire
            quete("bienvenue", "a_ancien", null, "", false, 0, 1500, List.of(new Objet(OnePieceMod.MOMIJI_MANJU, 4)), parle("a_capitaine", "a_forgeron", "a_tavernier")),
            quete("prisonnier", "a_capitaine", null, "bienvenue", false, 0, 12000, List.of(de(Items.GOLDEN_APPLE, 2)), va("prison"), tue("geolier", 1, "prison_arene")),
            quete("or", "a_mineur", null, "bienvenue", false, 0, 15000, List.of(de(Items.DIAMOND, 4)), va("mine_or"), tue("colosse_mine", 1, "mine_caverne")),
            quete("roi", "a_guerriere", null, "prisonnier", false, 0, 18000, List.of(de(Items.GOLDEN_APPLE, 3)), va("chateau_cour"), tue("roi_dechu", 1, "chateau_trone")),
            quete("arbre", "a_grandmere", null, "or", false, 0, 20000, List.of(new Objet(OnePieceMod.FEUILLE_OR, 12), new Objet(OnePieceMod.SEVE_OR, 3)), va("arbre_creux"), tue("vieil_arbre", 1, "arbre_creux")),
            quete("heros", "a_ancien", null, "prisonnier or roi arbre", false, 0, 50000, List.of(new Objet(OnePieceMod.INSIGNE_MOMIJIMA, 1)), parle("a_capitaine", "a_mineur", "a_guerriere", "a_grandmere")),
            // un coup de main
            quete("fournee", "a_boulangere", null, "", false, 0, 1500, List.of(new Objet(OnePieceMod.MOMIJI_MANJU, 6)), apporte(de(Items.WHEAT, 16), de(Items.EGG, 4), de(Items.SUGAR, 4))),
            quete("pommes", "a_fermiere", null, "", false, 0, 1000, List.of(de(Items.HONEY_BOTTLE, 3)), apporte(de(Items.APPLE, 12))),
            quete("filet", "a_pecheur", null, "", false, 0, 1500, List.of(de(Items.NAUTILUS_SHELL, 1)), apporte(de(Items.COD, 6), de(Items.SALMON, 4))),
            quete("hache", "a_bucheron", null, "", false, 0, 1800, List.of(de(Items.SPRUCE_LOG, 32)), apporte(de(Items.IRON_INGOT, 6), de(Items.LEATHER, 4))),
            quete("couture", "a_couturiere", null, "", false, 0, 1800, List.of(new Objet(() -> net.minecraft.core.registries.BuiltInRegistries.ITEM.get(OnePieceMod.id("etendard_rouge")), 2)), apporte(de(Items.WHITE_WOOL, 12), de(Items.RED_DYE, 4))),
            quete("epices", "a_epices", null, "", false, 0, 2000, List.of(de(Items.FIREWORK_ROCKET, 12)), apporte(de(Items.SWEET_BERRIES, 12), de(Items.BROWN_MUSHROOM, 8), de(Items.DRIED_KELP, 6))),
            quete("forge", "a_forgeron", null, "bienvenue", false, 0, 3000, List.of(de(Items.DIAMOND, 2)), apporte(de(Items.IRON_INGOT, 16), de(Items.COAL, 16))),
            quete("quille", "a_charpentier", null, "", false, 0, 2000, List.of(de(Items.SPRUCE_CHEST_BOAT, 1)), apporte(de(Items.SPRUCE_LOG, 32), de(Items.STRING, 8))),
            quete("cave", "a_tavernier", null, "bienvenue", false, 0, 2000, List.of(new Objet(OnePieceMod.CIDRE_MOMIJI, 6)), apporte(de(Items.APPLE, 8), de(Items.HONEY_BOTTLE, 3), de(Items.SUGAR, 6))),
            quete("chopes", "a_serveuse", null, "", false, 900, 2000, List.of(new Objet(OnePieceMod.CIDRE_MOMIJI, 2)), parle("a_garde", "a_marin", "a_musicien", "a_bucheron")),
            quete("melodie", "a_musicien", null, "", false, 0, 2000, List.of(de(Items.MUSIC_DISC_RELIC, 1)), parle("a_ancien", "a_grandmere", "a_vieux_marin")),
            quete("colis", "a_marchande", null, "", false, 0, 2500, List.of(de(Items.EMERALD, 3)), va("ferme", "moulin_vent", "vignoble")),
            quete("pipe", "a_vieux_marin", null, "", false, 0, 2000, List.of(de(Items.NAUTILUS_SHELL, 2)), va("plage_est", "plage_ouest")),
            quete("carte", "a_cartographe", null, "", false, 0, 6000, List.of(de(Items.SPYGLASS, 1), de(Items.ENDER_PEARL, 4)), va("grotte_mer", "arche", "grande_chute", "vigie", "crique_nord", "lac_automne")),
            quete("page", "a_savant", null, "bienvenue", false, 0, 8000, List.of(de(Items.ENCHANTED_BOOK, 1)), va("chateau_crypte", "prison_puits", "labyrinthe_sanctuaire", "arbre_galerie")),
            // des pirates
            quete("nuisibles", "a_paysan", null, "bienvenue", false, 0, 3000, List.of(de(Items.HAY_BLOCK, 8)), tue("pirate", 4, "ferme")),
            quete("cible", "a_archere", null, "bienvenue", false, 0, 3000, List.of(de(Items.SPECTRAL_ARROW, 32)), tue("pirate", 4, "pavillon_chasse")),
            quete("caisses", "a_marin", null, "bienvenue", false, 0, 3500, List.of(de(Items.GOLDEN_APPLE, 1)), va("chantier_automne"), tue("pirate", 3, "plage_ouest")),
            // et ce qui revient chaque matin
            quete("primes", "a_capitaine", null, "bienvenue", true, 0, 4000, List.of(), tue("pirate", 6, "@")),
            quete("ronde", "a_garde", null, "", true, 0, 1200, List.of(de(Items.BREAD, 4)), va("porte", "pont_fort", "scierie", "marche_fort")),
            quete("pli", "a_messager", "a_vieux_marin", "", true, 300, 1000, List.of(de(Items.PAPER, 4)), parle("a_vieux_marin")));

    private static final int JOUR = 24000, FINIE = -1, PRES = 46;
    /** Les pirates debarques pour quelqu'un, et pour quoi. */
    private static final Map<String, List<Pirate>> DEBARQUES = new HashMap<>();
    /** Les fusees a venir : quand, et d'ou. */
    private record Feu(ServerLevel level, long quand, Vec3 ou) {}

    private static final List<Feu> FEUX = new ArrayList<>();

    private Quetes() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener(Quetes::onLevel);
        NeoForge.EVENT_BUS.addListener(Quetes::onMort);
        NeoForge.EVENT_BUS.addListener(Quetes::onCommands);
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> envoie(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent e) -> envoie(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerChangedDimensionEvent e) -> envoie(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.server.ServerStoppedEvent e) -> {
            DEBARQUES.clear();
            FEUX.clear();
        });
    }

    // ------------------------------------------------------------------ ce qu'on lit des deux cotes

    public static Quete quete(String id) {
        for (Quete q : TOUTES) if (q.id.equals(id)) return q;
        return null;
    }

    public static boolean encours(Map<String, Integer> m, Quete q) { return m.getOrDefault(q.id, FINIE) >= 0; }

    public static boolean finie(Map<String, Integer> m, Quete q) { return m.getOrDefault(q.id, 0) == FINIE; }

    public static boolean libre(Map<String, Integer> m, Quete q, long jour) {
        if (m.containsKey(q.id) || q.jour && m.getOrDefault(q.id + "#j", -1) == (int) jour) return false;
        for (String a : q.avant) if (m.getOrDefault(a, 0) != FINIE) return false;
        return true;
    }

    /** L'etape en cours ; null si tout est fait, ou si la mission n'est pas prise. */
    public static Etape etape(Map<String, Integer> m, Quete q) {
        int e = m.getOrDefault(q.id, FINIE);
        return e < 0 || e >= q.etapes.size() ? null : q.etapes.get(e);
    }

    /** Il n'y a plus qu'a revenir voir celui qui attend. */
    public static boolean prete(Map<String, Integer> m, Quete q, Player p) {
        if (!encours(m, q)) return false;
        Etape e = etape(m, q);
        if (e == null) return true;
        if (e.genre != Genre.APPORTE) return false;
        for (Objet o : e.objets) if (p.getInventory().countItem(o.quoi.get()) < o.n) return false;
        return true;
    }

    /** Ce que ce metier a a nous dire : 0 rien, 1 une mission en cours, 2 une a prendre, 3 une a finir, ou il attend qu'on lui parle. */
    public static int marque(Map<String, Integer> m, String metier, Player p, long jour) {
        int mieux = 0;
        for (Quete q : TOUTES) {
            if (encours(m, q)) {
                Etape e = etape(m, q);
                if (q.rend.equals(metier) && prete(m, q, p) || e != null && e.genre == Genre.PARLE && e.quoi.contains(metier) && (fait(m, q) >> e.quoi.indexOf(metier) & 1) == 0) return 3;
                if (q.donneur.equals(metier)) mieux = Math.max(mieux, 1);
            } else if (q.donneur.equals(metier) && libre(m, q, jour)) mieux = 2;
        }
        return mieux;
    }

    public static int fait(Map<String, Integer> m, Quete q) { return m.getOrDefault(q.id + "#n", 0); }

    /** Combien de fait dans l'etape en cours : des endroits vus, des gens salues, des pirates battus. */
    public static int compte(Map<String, Integer> m, Quete q) {
        Etape e = etape(m, q);
        return e == null ? 0 : e.genre == Genre.TUE ? Math.min(e.n, fait(m, q)) : Integer.bitCount(fait(m, q));
    }

    /** Le lieu d'un combat ; "@" est la plage du jour ou l'on a pris la mission. */
    private static String lieu(Map<String, Integer> m, Quete q, String ou) { return ou.equals("@") ? PLAGES.get(Math.floorMod(m.getOrDefault(q.id + "#l", 0), PLAGES.size())) : ou; }

    public static Vec3 place(String lieu) {
        Elyshimasi.Lieu l = Automne.lieu(lieu);
        return l == null ? null : new Vec3(Town.AX + l.x() + 0.5, l.y(), Town.AZ + l.z() + 0.5);
    }

    private static double rayon(String lieu) {
        Elyshimasi.Lieu l = Automne.lieu(lieu);
        return l == null ? 0 : l.rayon() == 0 ? 15 : Math.max(14, Math.min(28, l.rayon() * 0.6));
    }

    /** Ou aller maintenant pour cette mission, vu d'ici : le plus proche de ce qui reste ; null si rien ne l'indique. */
    public static Vec3 cible(Level level, Map<String, Integer> m, Quete q, Player p) {
        Etape e = etape(m, q);
        if (prete(m, q, p)) return quelquun(level, q.rend, p.position());
        if (e == null || e.genre == Genre.APPORTE) return null;
        if (e.genre == Genre.TUE) {
            if (e.quoi.get(0).equals("pirate")) {
                Vec3 ici = null;
                for (Pirate x : level.getEntitiesOfClass(Pirate.class, p.getBoundingBox().inflate(48), LivingEntity::isAlive)) if (ici == null || x.position().distanceToSqr(p.position()) < ici.distanceToSqr(p.position())) ici = x.position();
                if (ici != null) return ici;
            }
            return place(lieu(m, q, e.quoi.get(1)));
        }
        Vec3 mieux = null;
        for (int i = 0; i < e.quoi.size(); i++) {
            if ((fait(m, q) >> i & 1) != 0) continue;
            Vec3 la = e.genre == Genre.VA ? place(e.quoi.get(i)) : quelquun(level, e.quoi.get(i), p.position());
            if (la != null && (mieux == null || la.distanceToSqr(p.position()) < mieux.distanceToSqr(p.position()))) mieux = la;
        }
        return mieux;
    }

    /** Le plus proche qui fasse ce metier : on le voit, ou l'on sait ou est son poste. */
    private static Vec3 quelquun(Level level, String metier, Vec3 ici) {
        Vec3 mieux = null;
        for (Habitant h : level.getEntitiesOfClass(Habitant.class, new AABB(ici, ici).inflate(56), x -> x.nom().equals(metier) && x.isAlive())) if (mieux == null || h.position().distanceToSqr(ici) < mieux.distanceToSqr(ici)) mieux = h.position();
        if (mieux != null) return mieux;
        int rang = Habitant.rang(metier);
        for (Habitants.Poste p : Habitants.postes()) if (p.metier() == rang) {
            Vec3 la = Vec3.atBottomCenterOf(p.ici());
            if (mieux == null || la.distanceToSqr(ici) < mieux.distanceToSqr(ici)) mieux = la;
        }
        return mieux;
    }

    public static int finies(Map<String, Integer> m) {
        int n = 0;
        for (Quete q : TOUTES) if (finie(m, q) || m.containsKey(q.id + "#f")) n++;
        return n;
    }

    /** Ce qu'on enleve aux prix, en pour cent : un peu par mission finie, et dix de plus pour le heros. */
    public static int remise(Map<String, Integer> m) { return Math.min(15, finies(m)) + (m.getOrDefault("heros", 0) == FINIE ? 10 : 0); }

    static float remise(Player p) { return remise(p.getData(OnePieceMod.QUETES)) / 100F; }

    // ------------------------------------------------------------------ parler

    private static long jour(Level level) { return level.getDayTime() / JOUR; }

    private static void change(ServerPlayer p, Map<String, Integer> m) {
        p.setData(OnePieceMod.QUETES, m);
        envoie(p);
    }

    private static Map<String, Integer> etats(Player p) { return new HashMap<>(p.getData(OnePieceMod.QUETES)); }

    private static void envoie(Player p) {
        if (p instanceof ServerPlayer s && !(p instanceof FakePlayer) && s.connection != null) PacketDistributor.sendToPlayer(s, new QueteNet.Suivi(etats(p)));
    }

    /** Un joueur s'adresse a un habitant. Vrai s'il a mieux a dire que sa phrase du jour : sa fenetre s'ouvre. */
    public static boolean parle(Habitant h, ServerPlayer p, int phrase) {
        String metier = h.nom();
        if (!metier.startsWith("a_")) return false;
        if (p.isSecondaryUseActive() && Boutiques.tient(metier)) {   // accroupi : droit a l'etal
            Boutiques.ouvre(p.serverLevel(), metier, p);
            return true;
        }
        Map<String, Integer> m = etats(p);
        String dit = null;
        for (Quete q : TOUTES) {
            Etape e = etape(m, q);
            int i = e == null || e.genre != Genre.PARLE ? -1 : e.quoi.indexOf(metier);
            if (i < 0 || (fait(m, q) >> i & 1) != 0) continue;
            dit = "onepiecemod.quete." + q.id + ".parle." + metier;
            m.put(q.id + "#n", fait(m, q) | 1 << i);
            avance(p, m, q);
            change(p, m);
            break;
        }
        List<String> missions = missions(m, metier, p);
        if (dit == null && missions.isEmpty() && !Boutiques.tient(metier)) return false;
        envoie(p, new QueteNet.Dialogue(h.getId(), dit == null ? "onepiecemod.habitant." + metier + "." + phrase : dit, Boutiques.tient(metier), missions, ""));
        return true;
    }

    private static void envoie(ServerPlayer p, QueteNet.Dialogue d) { if (!(p instanceof FakePlayer)) PacketDistributor.sendToPlayer(p, d); }

    /** "id:fin" on peut la lui rendre, "id:prend" il la propose, "id:cours" il attend. */
    private static List<String> missions(Map<String, Integer> m, String metier, Player p) {
        List<String> l = new ArrayList<>(), apres = new ArrayList<>();
        for (Quete q : TOUTES) {
            if (q.rend.equals(metier) && prete(m, q, p)) l.add(q.id + ":fin");
            else if (q.donneur.equals(metier) && libre(m, q, jour(p.level()))) l.add(q.id + ":prend");
            else if (q.donneur.equals(metier) && encours(m, q)) apres.add(q.id + ":cours");
        }
        l.addAll(apres);
        return l.size() > 4 ? l.subList(0, 4) : l;
    }

    /** Sa reponse (QueteNet.Choix). */
    public static void choisit(ServerPlayer p, int entite, String geste, String mission) {
        Map<String, Integer> m = etats(p);
        Quete q = quete(mission);
        if (geste.equals("suit") && q != null && encours(m, q)) {
            m.put("@suivi", TOUTES.indexOf(q));
            change(p, m);
            return;
        }
        if (geste.equals("laisse") && q != null && encours(m, q)) {
            oublie(p, m, q);
            change(p, m);
            return;
        }
        if (!(p.level().getEntity(entite) instanceof Habitant h) || !h.isAlive() || h.distanceToSqr(p) > 100) return;
        h.ecoute(p);
        if (geste.equals("boutique") && Boutiques.tient(h.nom())) Boutiques.ouvre(p.serverLevel(), h.nom(), p);
        else if (geste.equals("prend") && q != null && q.donneur.equals(h.nom()) && libre(m, q, jour(p.level()))) prend(p, m, q);
        else if (geste.equals("fin") && q != null && q.rend.equals(h.nom()) && prete(m, q, p)) {
            finit(p, m, q, h.position().add(0, 1.2, 0));
            envoie(p, new QueteNet.Dialogue(h.getId(), "onepiecemod.quete." + q.id + ".fin", Boutiques.tient(h.nom()), missions(etats(p), h.nom(), p), q.id));
        }
    }

    // ------------------------------------------------------------------ le fil d'une mission

    private static void oublie(Player p, Map<String, Integer> m, Quete q) {
        for (String k : List.of("", "#n", "#t", "#l")) m.remove(q.id + k);
        renvoie(p, q);
        suis(m, null);
    }

    private static void renvoie(Player p, Quete q) {
        List<Pirate> eux = DEBARQUES.remove(p.getUUID() + q.id);
        if (eux != null) eux.forEach(x -> { if (x.isAlive()) x.discard(); });
    }

    /** La fleche montre celle-ci ; ou, si la sienne est finie, la premiere de celles qui courent. */
    private static void suis(Map<String, Integer> m, Quete q) {
        if (q != null) m.put("@suivi", TOUTES.indexOf(q));
        else if (!encours(m, TOUTES.get(Math.floorMod(m.getOrDefault("@suivi", 0), TOUTES.size())))) {
            m.remove("@suivi");
            for (Quete x : TOUTES) if (encours(m, x)) {
                m.put("@suivi", TOUTES.indexOf(x));
                return;
            }
        }
    }

    private static void prend(ServerPlayer p, Map<String, Integer> m, Quete q) {
        if (m.isEmpty()) p.sendSystemMessage(Component.translatable("onepiecemod.quete.note", Component.keybind("key.onepiecemod.journal")).withStyle(ChatFormatting.YELLOW));
        m.put(q.id, 0);
        m.remove(q.id + "#n");
        if (q.temps > 0) m.put(q.id + "#t", (int) (p.level().getGameTime() / 20) + q.temps);
        for (Etape e : q.etapes) if (e.quoi.contains("@")) m.put(q.id + "#l", (int) Math.floorMod(jour(p.level()), (long) PLAGES.size()));
        suis(m, q);
        change(p, m);
        titre(p, Component.translatable("onepiecemod.quete.nouvelle"), q.titre(), ChatFormatting.GOLD);
        son(p, SoundEvents.BOOK_PAGE_TURN, 1);
        son(p, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.2F);
    }

    /** L'etape en cours est peut-etre finie : on passe a la suivante. */
    private static void avance(ServerPlayer p, Map<String, Integer> m, Quete q) {
        Etape e = etape(m, q);
        if (e == null || e.genre == Genre.APPORTE) return;
        int fait = compte(m, q);
        if (fait < e.combien()) {
            p.displayClientMessage(q.titre().withStyle(ChatFormatting.GOLD).append(Component.literal("   " + fait + " / " + e.combien()).withStyle(ChatFormatting.WHITE)), true);
            son(p, SoundEvents.EXPERIENCE_ORB_PICKUP, 1);
            return;
        }
        m.put(q.id, m.get(q.id) + 1);
        m.remove(q.id + "#n");
        if (etape(m, q) == null) m.remove(q.id + "#t");
        p.displayClientMessage(Component.translatable("onepiecemod.quete.etape").withStyle(ChatFormatting.GOLD), true);
        son(p, SoundEvents.NOTE_BLOCK_CHIME.value(), 1);
        son(p, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.5F);
    }

    private static void finit(ServerPlayer p, Map<String, Integer> m, Quete q, Vec3 ici) {
        Etape e = etape(m, q);
        if (e != null) for (Objet o : e.objets) {
            int reste = o.n;
            p.getInventory().clearOrCountMatchingItems(s -> s.is(o.quoi.get()), reste, p.inventoryMenu.getCraftSlots());
        }
        for (String k : List.of("", "#n", "#t", "#l")) m.remove(q.id + k);
        if (q.jour) {
            m.put(q.id + "#j", (int) jour(p.level()));
            m.merge(q.id + "#f", 1, Integer::sum);
        } else m.put(q.id, FINIE);
        renvoie(p, q);
        suis(m, null);
        change(p, m);
        for (ItemStack s : gains(p.serverLevel(), q)) donne(p, ici, s);
        p.giveExperiencePoints(q.histoire() ? 120 : 30);
        boolean heros = q.id.equals("heros");
        titre(p, Component.translatable(heros ? "onepiecemod.quete.heros_titre" : "onepiecemod.quete.faite"), q.titre(), heros ? ChatFormatting.RED : ChatFormatting.GOLD);
        son(p, heros ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, 1);
        if (heros) for (int i = 0; i < 26; i++) FEUX.add(new Feu(p.serverLevel(), p.level().getGameTime() + 10 + i * 9L, p.position().add(p.getRandom().nextGaussian() * 9, 2, p.getRandom().nextGaussian() * 9)));
    }

    /** Tout ce que donne une mission, l'argent d'abord. */
    static List<ItemStack> gains(ServerLevel level, Quete q) {
        List<ItemStack> l = new ArrayList<>();
        int b = q.berrys / 100;
        int[] n = {b % 10, b / 10 % 10, b / 100};
        for (int i = 2; i >= 0; i--) if (n[i] > 0) l.add(new ItemStack(OnePieceMod.BERRYS.get(i).get(), n[i]));
        for (Objet o : q.gain) {
            if (o.quoi.get() == Items.ENCHANTED_BOOK) l.add(EnchantedBookItem.createForEnchantment(new EnchantmentInstance(level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(Enchantments.MENDING), 1)));
            else if (o.quoi.get() == Items.FIREWORK_ROCKET) l.add(Boutiques.fusee().copyWithCount(o.n));
            else l.add(o.pile());
        }
        return l;
    }

    private static void donne(ServerPlayer p, Vec3 ici, ItemStack quoi) {
        ItemEntity e = new ItemEntity(p.level(), ici.x, ici.y, ici.z, quoi, (p.getX() - ici.x) * 0.06, 0.2, (p.getZ() - ici.z) * 0.06);
        e.setTarget(p.getUUID());
        e.setNoPickUpDelay();
        p.level().addFreshEntity(e);
    }

    private static void titre(ServerPlayer p, Component haut, Component bas, ChatFormatting couleur) {
        if (p instanceof FakePlayer) return;
        p.connection.send(new ClientboundSetTitlesAnimationPacket(6, 46, 14));
        p.connection.send(new ClientboundSetSubtitleTextPacket(bas.copy().withStyle(ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(haut.copy().withStyle(ChatFormatting.BOLD, couleur)));
    }

    private static void son(ServerPlayer p, SoundEvent s, float ton) { if (!(p instanceof FakePlayer)) p.playNotifySound(s, SoundSource.PLAYERS, 0.7F, ton); }

    // ------------------------------------------------------------------ dans le monde

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Travel.GRAND_LINE) return;
        FEUX.removeIf(f -> {
            if (f.level != level || f.quand > level.getGameTime()) return f.level != level;
            level.addFreshEntity(new FireworkRocketEntity(level, f.ou.x, f.ou.y, f.ou.z, Boutiques.fusee()));
            return true;
        });
        if (level.getGameTime() % 20 == 11) for (ServerPlayer p : List.copyOf(level.players())) if (!p.isSpectator()) tour(level, p);
    }

    /** Une fois par seconde : est-il arrive, est-il trop tard, des pirates l'attendent-ils ? */
    static void tour(ServerLevel level, ServerPlayer p) {
        if (p.getData(OnePieceMod.QUETES).isEmpty()) return;
        Map<String, Integer> m = etats(p), avant = Map.copyOf(m);
        for (Quete q : TOUTES) {
            if (!encours(m, q)) continue;
            if (m.containsKey(q.id + "#t") && m.get(q.id + "#t") < level.getGameTime() / 20) {
                oublie(p, m, q);
                p.displayClientMessage(Component.translatable("onepiecemod.quete.rate", q.titre()).withStyle(ChatFormatting.RED), false);
                son(p, SoundEvents.VILLAGER_NO, 0.9F);
                continue;
            }
            Etape e = etape(m, q);
            if (e == null) continue;
            if (e.genre == Genre.VA) for (int i = 0; i < e.quoi.size(); i++) {
                Vec3 la = place(e.quoi.get(i));
                if ((fait(m, q) >> i & 1) != 0 || Math.abs(la.y - p.getY()) > 16 || Math.hypot(la.x - p.getX(), la.z - p.getZ()) > rayon(e.quoi.get(i))) continue;
                m.put(q.id + "#n", fait(m, q) | 1 << i);
                level.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, p.getX(), p.getY() + 1, p.getZ(), 14, 0.6, 0.7, 0.6, 0);
                avance(p, m, q);
                break;
            }
            else if (e.genre == Genre.TUE && e.quoi.get(0).equals("pirate")) debarquent(level, p, m, q, e);
        }
        if (!m.equals(avant)) change(p, m);
    }

    /** Les pirates de sa mission surgissent quand il approche : quatre au plus a la fois, la releve quand il n'en reste plus. */
    private static void debarquent(ServerLevel level, ServerPlayer p, Map<String, Integer> m, Quete q, Etape e) {
        Vec3 la = place(lieu(m, q, e.quoi.get(1)));
        if (Math.hypot(la.x - p.getX(), la.z - p.getZ()) > PRES || Math.abs(la.y - p.getY()) > 30) return;
        List<Pirate> eux = DEBARQUES.computeIfAbsent(p.getUUID() + q.id, k -> new ArrayList<>());
        eux.removeIf(x -> !x.isAlive());
        int reste = e.n - fait(m, q);
        if (!eux.isEmpty() || reste <= 0) return;
        for (int i = 0; i < Math.min(4, reste); i++) {
            Pirate x = surgit(level, la, p, i == 0 && reste < 4 ? Pirate.BRUTE : level.random.nextInt(2));
            if (x == null) continue;
            x.cherche = p.getUUID();
            x.mission = q.id;
            eux.add(x);
        }
        if (!eux.isEmpty()) {
            p.displayClientMessage(Component.translatable("onepiecemod.quete.surgissent").withStyle(ChatFormatting.RED, ChatFormatting.BOLD), true);
            son(p, SoundEvents.RAID_HORN.value(), 1.2F);
        }
    }

    private static Pirate surgit(ServerLevel level, Vec3 la, Player p, int genre) {
        Pirate x = OnePieceMod.PIRATE.get().create(level);
        if (x == null) return null;
        x.genre(genre);
        for (int i = 0; i < 90; i++) {
            double a = level.random.nextDouble() * Math.PI * 2, r = i > 80 ? 1 : 3 + level.random.nextDouble() * (6 + i * 0.1);
            BlockPos b = BlockPos.containing(la.x + Math.cos(a) * r, la.y + 4, la.z + Math.sin(a) * r);
            if (!level.isLoaded(b)) continue;
            for (int k = 0; k < 11; k++, b = b.below()) {
                if (!level.getBlockState(b.below()).isFaceSturdy(level, b.below(), net.minecraft.core.Direction.UP) || !level.getFluidState(b).isEmpty()) continue;
                x.moveTo(b.getX() + 0.5, b.getY(), b.getZ() + 0.5, level.random.nextFloat() * 360, 0);
                if (!level.noCollision(x) || level.containsAnyLiquid(x.getBoundingBox()) || i < 60 && x.distanceToSqr(p) < 49) continue;
                x.finalizeSpawn(level, level.getCurrentDifficultyAt(b), MobSpawnType.EVENT, null);
                x.restrictTo(BlockPos.containing(la), 26);
                level.addFreshEntity(x);
                level.sendParticles(net.minecraft.core.particles.ParticleTypes.POOF, x.getX(), x.getY() + 1, x.getZ(), 10, 0.3, 0.6, 0.3, 0.02);
                return x;
            }
        }
        x.discard();
        return null;
    }

    private static void onMort(LivingDeathEvent event) {
        LivingEntity mort = event.getEntity();
        if (!(mort.level() instanceof ServerLevel level) || mort instanceof Player) return;
        String qui = mort instanceof Pirate ? "pirate" : EntityType.getKey(mort.getType()).getPath();
        for (ServerPlayer p : List.copyOf(level.players())) if (p.distanceToSqr(mort) < 64 * 64) compteMort(p, mort, qui);
    }

    /** Un boss compte meme si l'on n'est pas passe par la porte ; un pirate, pour celui qui le cherchait ou pour qui le frappe. */
    static void compteMort(ServerPlayer p, LivingEntity mort, String qui) {
        Map<String, Integer> m = etats(p), avant = Map.copyOf(m);
        for (Quete q : TOUTES) {
            if (!encours(m, q)) continue;
            for (int i = m.get(q.id); i < q.etapes.size(); i++) {
                Etape e = q.etapes.get(i);
                if (e.genre != Genre.TUE || !e.quoi.get(0).equals(qui)) continue;
                if (mort instanceof Pirate x && (i != m.get(q.id) || !x.mission.equals(q.id) || !x.pour(p, q.id) && mort.getKillCredit() != p)) continue;
                if (i != m.get(q.id)) {
                    m.put(q.id, i);
                    m.remove(q.id + "#n");
                }
                m.merge(q.id + "#n", 1, Integer::sum);
                avance(p, m, q);
                break;
            }
        }
        if (!m.equals(avant)) change(p, m);
    }

    // ------------------------------------------------------------------ la commande /quete, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("quete").requires(s -> s.hasPermission(2)).then(Commands.argument("geste", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(List.of("prend", "avance", "finit", "oublie"), b)).then(Commands.argument("mission", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(java.util.stream.Stream.concat(java.util.stream.Stream.of("tout"), TOUTES.stream().map(Quete::id)), b)).executes(c -> {
                            ServerPlayer p = c.getSource().getPlayerOrException();
                            String geste = StringArgumentType.getString(c, "geste"), id = StringArgumentType.getString(c, "mission");
                            if (id.equals("tout") && geste.equals("oublie")) {
                                TOUTES.forEach(q -> renvoie(p, q));
                                change(p, new HashMap<>());
                                return 1;
                            }
                            Quete q = quete(id);
                            return q != null && geste(p, geste, q) ? 1 : 0;
                        }))));
    }

    /** prend : meme si son heure n'est pas venue ; avance : l'etape en cours est faite ; finit : comme si on la rendait. */
    static boolean geste(ServerPlayer p, String geste, Quete q) {
        Map<String, Integer> m = etats(p);
        if (geste.equals("prend")) prend(p, m, q);
        else if (geste.equals("oublie")) {
            oublie(p, m, q);
            change(p, m);
        } else if (geste.equals("avance") && etape(m, q) != null && etape(m, q).genre != Genre.APPORTE) {
            Etape e = etape(m, q);
            m.put(q.id + "#n", e.genre == Genre.TUE ? e.n : (1 << e.combien()) - 1);
            avance(p, m, q);
            change(p, m);
        } else if (geste.equals("finit")) finit(p, m, q, p.position().add(0, 1, 0));
        else return false;
        return true;
    }

    /** Pour les essais : chaque mission a son monde, ses lieux, ses gens, ses recompenses ; puis l'une d'elles d'un bout a l'autre. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level, ServerPlayer p) {
        StringBuilder mal = new StringBuilder(Boutiques.essai(level));
        java.util.Set<String> metiers = new java.util.HashSet<>();
        for (Habitants.Poste h : Habitants.postes()) if (h.metier() >= 0) metiers.add(Habitant.METIERS[h.metier()]);
        for (Quete q : TOUTES) {
            for (String a : q.avant) if (quete(a) == null) mal.append(q.id).append(" attend ").append(a).append(" ; ");
            if (!metiers.contains(q.donneur) || !metiers.contains(q.rend)) mal.append(q.id).append(" : personne ne la donne ; ");
            for (ItemStack s : gains(level, q)) if (s.isEmpty() || s.getCount() > s.getMaxStackSize()) mal.append(q.id).append(" donne ").append(s).append(" ; ");
            for (int i = 0; i < q.etapes.size(); i++) {
                Etape e = q.etapes.get(i);
                if (e.genre == Genre.APPORTE && i != q.etapes.size() - 1) mal.append(q.id).append(" : on apporte a la fin ; ");
                if (e.genre == Genre.PARLE) for (String s : e.quoi) if (!metiers.contains(s)) mal.append(q.id).append(" : pas de ").append(s).append(" ; ");
                if (e.genre == Genre.VA) for (String s : e.quoi) if (place(s) == null) mal.append(q.id).append(" : pas de ").append(s).append(" ; ");
                if (e.genre != Genre.TUE) continue;
                if (!e.quoi.get(0).equals("pirate") && !net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.containsKey(OnePieceMod.id(e.quoi.get(0)))) mal.append(q.id).append(" : pas de ").append(e.quoi.get(0)).append(" ; ");
                for (String ou : e.quoi.get(1).equals("@") ? PLAGES : List.of(e.quoi.get(1))) {
                    Vec3 la = place(ou);
                    if (la == null) {
                        mal.append(q.id).append(" : pas de ").append(ou).append(" ; ");
                        continue;
                    }
                    if (!e.quoi.get(0).equals("pirate")) continue;
                    for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) level.getChunk(BlockPos.containing(la).offset(x * 16, 0, z * 16));
                    p.setPos(la.x, la.y + 20, la.z);
                    for (int g = 0; g < 3; g++) {
                        Pirate x = surgit(level, la, p, g);
                        if (x == null) mal.append(q.id).append(" : aucun pirate ne tient a ").append(ou).append(" ; ");
                        else x.discard();
                    }
                }
            }
        }
        // d'un bout a l'autre : prendre, aller, battre, rendre
        p.setData(OnePieceMod.QUETES, new HashMap<>());
        if (libre(etats(p), quete("nuisibles"), 0)) mal.append("nuisibles avant l'heure ; ");
        geste(p, "finit", quete("bienvenue"));
        if (!libre(etats(p), quete("caisses"), 0) || marque(etats(p), "a_marin", p, 0) != 2) mal.append("caisses n'est pas proposee ; ");
        Quete c = quete("caisses");
        geste(p, "prend", c);
        Vec3 la = place("chantier_automne");
        p.setPos(la.x + 3, la.y, la.z);
        tour(level, p);
        if (etats(p).get("caisses") != 1) mal.append("le chantier ne compte pas ; ");
        la = place("plage_ouest");
        p.setPos(la.x + 12, la.y, la.z);
        tour(level, p);
        List<Pirate> eux = List.copyOf(DEBARQUES.getOrDefault(p.getUUID() + "caisses", List.of()));
        if (eux.size() != 3) mal.append(eux.size()).append(" pirates debarquent, pas 3 ; ");
        for (Pirate x : eux) {
            compteMort(p, x, "pirate");
            x.discard();
        }
        if (!prete(etats(p), c, p) || marque(etats(p), "a_marin", p, 0) != 3) mal.append("caisses ne se finit pas : ").append(etats(p)).append(" ; ");
        geste(p, "finit", c);
        if (!finie(etats(p), c) || remise(etats(p)) != 2) mal.append("caisses n'est pas finie ; ");
        // apporter : on prend bien ce qu'il faut, et rien de plus
        Quete f = quete("fournee");
        geste(p, "prend", f);
        p.getInventory().clearContent();
        for (Objet o : f.etapes.get(0).objets) p.getInventory().add(new ItemStack(o.quoi.get(), o.n + 2));
        if (!prete(etats(p), f, p)) mal.append("fournee n'est pas prete ; ");
        geste(p, "finit", f);
        for (Objet o : f.etapes.get(0).objets) if (p.getInventory().countItem(o.quoi.get()) != 2) mal.append("fournee prend mal ").append(o.quoi.get()).append(" ; ");
        // un boss compte, meme sans etre passe par la porte
        Quete b = quete("prisonnier");
        geste(p, "prend", b);
        LivingEntity g = OnePieceMod.GEOLIER.get().create(level);
        compteMort(p, g, "geolier");
        if (!prete(etats(p), b, p)) mal.append("le geolier ne compte pas ; ");
        g.discard();
        // trop tard
        geste(p, "prend", quete("pli"));
        Map<String, Integer> m = etats(p);
        m.put("pli#t", -5);
        p.setData(OnePieceMod.QUETES, m);
        tour(level, p);
        if (etats(p).containsKey("pli")) mal.append("le pli n'expire pas ; ");
        p.getInventory().clearContent();
        p.setData(OnePieceMod.QUETES, new HashMap<>());
        for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, p.getBoundingBox().inflate(6))) e.discard();
        return mal.toString();
    }
}
