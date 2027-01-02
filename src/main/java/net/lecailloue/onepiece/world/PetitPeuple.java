package net.lecailloue.onepiece.world;

import net.lecailloue.onepiece.ChoseArbre;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Sylvestre;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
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
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.MerchantMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Ce qu'on fait chez le petit peuple de l'arbre colossal. Quatre d'entre eux tiennent boutique : le glaneur echange ce qu'on lui rapporte contre des feuilles d'or, leur monnaie ; le colporteur, la vieille souche et la biche ne vendent
 * que contre elles, et certaines choses ne se trouvent que chez eux. Le farceur joue a cache-cache : trois petits se cachent dans l'arbre, il faut les trouver a temps. Et l'on peut fouiller les cocons de feuilles, une fois par jour.
 * C'est CoeurArbre qui les fait vivre ; ils se cachent quand le vieil arbre s'eveille. Les modeles : tools/vege/petit_peuple.py.
 */
public final class PetitPeuple {
    public static final int GLANEUR = 1, COLPORTEUR = 2, VIEILLE = 3, BICHE = 4, FARCEUR = 5, CACHE = 6;
    private static final String[] NOMS = {"", "glaneur", "colporteur", "vieille", "biche", "farceur", "cache"};
    private static final int[] GENRES = {0, Sylvestre.REJETON, Sylvestre.REJETON, Sylvestre.SOUCHE, Sylvestre.BICHE, Sylvestre.REJETON, Sylvestre.REJETON};
    /** La ou ils se tiennent, autour du tertre et a la galerie. */
    private static final int[][] PLACES = {null, {9, 1, 12}, {-11, 11, -7}, {-13, 1, -4}, {8, 1, -9}, {-3, 1, 12}};
    /** Ou se cachent les petits : en bas derriere les racines, a la galerie, chez les livres, au nid. Ne servent que celles qui sont libres. */
    private static final int[][] CACHETTES = {{-14, 1, 8}, {14, 1, -6}, {-5, 1, -14}, {14, 1, 9}, {-13, 1, -10}, {2, 1, 14}, {-10, 1, 12}, {13, 1, 2}, {-15, 1, 2}, {-9, 11, -4}, {3, 11, 11}, {14, 11, 3}, {-7, 11, 9}, {10, 11, 8}, {-10, 11, 3}, {-3, 19, -5}, {9, 19, 3}, {-6, 19, 2}, {-3, 47, -2}, {-5, 47, 3}};
    private static final int DUREE = 2400, ENTRE = 6000, JOUR = 24000, COMBIEN = 3;
    private static final DustParticleOptions SEVE = new DustParticleOptions(new Vector3f(1F, 0.74F, 0.16F), 1.1F);

    private static final Map<Integer, Long> BOUDE = new HashMap<>();
    private static final Map<Integer, MerchantOffers> ETALS = new HashMap<>();
    private static final Map<UUID, Long> JOUE = new HashMap<>(), DIT = new HashMap<>();
    private static long jour = -1;
    private static Partie partie;

    private static final class Partie {
        UUID qui;
        final List<Sylvestre> petits = new ArrayList<>();
        int t = -60, trouves;
    }

    private PetitPeuple() { }

    static void init() { NeoForge.EVENT_BUS.addListener(PetitPeuple::onCocon); }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.peuple." + cle, quoi); }

    private static boolean libre(ServerLevel level, BlockPos p) {
        return level.getBlockState(p).getCollisionShape(level, p).isEmpty() && level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty() && !level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()
                && level.getFluidState(p).isEmpty();
    }

    /** Rien ne pend a la hauteur de sa tete : ni feuilles, ni guirlandes. */
    private static boolean degage(ServerLevel level, BlockPos p) { return level.getBlockState(p.above()).isAir() && level.getBlockState(p.above(2)).isAir(); }

    // ------------------------------------------------------------------ ils sont la

    /** Chaque seconde, tant que l'arbre est calme et que quelqu'un est la : chacun a sa place. */
    static void veille(ServerLevel level, List<Sylvestre> eux) {
        for (int m = GLANEUR; m <= FARCEUR; m++) {
            final int metier = m;
            BlockPos q = place(m);
            Sylvestre lui = eux.stream().filter(s -> s.metier() == metier).findFirst().orElse(null);
            if (lui == null) {
                if (level.getGameTime() > BOUDE.getOrDefault(m, 0L) && !(m == FARCEUR && partie != null) && level.getNearestPlayer(q.getX() + 0.5, q.getY(), q.getZ() + 0.5, 2, false) == null) installe(level, m);
            } else {
                level.sendParticles(SEVE, lui.getX(), lui.getY() + lui.getBbHeight() + 0.5, lui.getZ(), 2, 0.3, 0.2, 0.3, 0);
                BlockPos la = lui.getRestrictCenter();
                if (lui.geste() == Sylvestre.DEBOUT && lui.position().distanceToSqr(Vec3.atBottomCenterOf(la)) > 2) lui.teleportTo(la.getX() + 0.5, la.getY(), la.getZ() + 0.5);
            }
        }
    }

    private static BlockPos place(int m) { return CoeurArbre.ici(PLACES[m][0], PLACES[m][1], PLACES[m][2]); }

    public static Sylvestre installe(ServerLevel level, int m) {
        BlockPos q = place(m);
        Sylvestre s = CoeurArbre.voisin(level, q, GENRES[m]);
        s.metier(m);
        s.setCustomName(texte(NOMS[m]).withStyle(ChatFormatting.GOLD));   // son nom, quand on le regarde
        s.refreshDimensions();
        recherche:
        if (!level.noCollision(s) || !degage(level, q)) for (int c = 1; c <= 3; c++) for (BlockPos p : BlockPos.betweenClosed(q.offset(-c, 0, -c), q.offset(c, 0, c))) {   // un peu a l'etroit : il se pousse
            if (!libre(level, p) || !degage(level, p) || !level.noCollision(s, s.getBoundingBox().move(Vec3.atBottomCenterOf(p).subtract(s.position())))) continue;
            q = p.immutable();
            s.moveTo(q.getX() + 0.5, q.getY(), q.getZ() + 0.5);
            s.restrictTo(q, 9);
            break recherche;
        }
        float yaw = (float) Math.toDegrees(Math.atan2(-(CoeurArbre.CENTRE.x - q.getX()), CoeurArbre.CENTRE.z - q.getZ()));
        s.setYRot(yaw);
        s.yBodyRot = s.yHeadRot = yaw;
        return s;
    }

    /** On l'a frappe : il ne revient pas avant une minute. */
    public static void boude(Sylvestre s) { BOUDE.put(s.metier(), s.level().getGameTime() + 1200); }

    // ------------------------------------------------------------------ on leur parle

    public static void parle(ServerLevel level, Sylvestre s, Player player) {
        int m = s.metier();
        if (m == CACHE) {
            if (partie != null && player.getUUID().equals(partie.qui)) trouve(level, s, player);
            return;
        }
        if (m == FARCEUR) {
            joue(level, s, player);
            return;
        }
        dit(level, player, m, NOMS[m] + "." + level.random.nextInt(3));
        level.playSound(null, s.blockPosition(), m == VIEILLE ? SoundEvents.WOOD_STEP : m == BICHE ? SoundEvents.GOAT_AMBIENT : SoundEvents.FOX_AMBIENT, SoundSource.NEUTRAL, 1, m == VIEILLE ? 0.5F : 1.6F);
        MerchantOffers offres = offres(level, m);
        ouvre(player, texte(NOMS[m]), offres);
    }

    /** L'etal d'un marchand qui n'est pas un villageois (les habitants s'en servent aussi : Boutiques). */
    static void ouvre(Player player, Component nom, MerchantOffers offres) {
        Etal etal = new Etal(offres, player);
        player.openMenu(new SimpleMenuProvider((id, inventory, who) -> new MerchantMenu(id, inventory, etal) {
            /** Quand on prend tout d'un coup, le jeu fait parler le marchand comme un villageois : pas ici. */
            @Override
            public ItemStack quickMoveStack(Player p, int slot) {
                etal.muet = true;
                try {
                    return super.quickMoveStack(p, slot);
                } finally {
                    etal.muet = false;
                }
            }
        }, nom)).ifPresent(id -> player.sendMerchantOffers(id, offres, 1, 0, false, false));
    }

    /** Une phrase, pas plus d'une toutes les quinze secondes. */
    private static void dit(ServerLevel level, Player player, int m, String cle) {
        if (level.getGameTime() < DIT.getOrDefault(player.getUUID(), 0L)) return;
        DIT.put(player.getUUID(), level.getGameTime() + 300);
        player.displayClientMessage(texte("dit", texte(NOMS[m]).withStyle(ChatFormatting.GOLD), texte(cle).withStyle(ChatFormatting.WHITE)), false);
    }

    private static void contre(MerchantOffers o, ItemLike quoi, int n, int feuilles, int fois) { o.add(new MerchantOffer(new ItemCost(quoi, n), new ItemStack(OnePieceMod.FEUILLE_OR.get(), feuilles), fois, 1, 0)); }

    private static void vend(MerchantOffers o, int feuilles, ItemLike quoi, int n, int fois) { o.add(new MerchantOffer(new ItemCost(OnePieceMod.FEUILLE_OR.get(), feuilles), new ItemStack(quoi, n), fois, 1, 0)); }

    private static void meuble(MerchantOffers o, int feuilles, String nom, int n) { vend(o, feuilles, BuiltInRegistries.ITEM.get(OnePieceMod.id(nom)), n, 8); }

    /** Ce qu'il a aujourd'hui : tout se renouvelle chaque matin, et le glaneur change d'envies. */
    static MerchantOffers offres(ServerLevel level, int m) {
        long now = level.getServer().overworld().getDayTime() / JOUR;
        if (now != jour) {
            jour = now;
            ETALS.clear();
        }
        return ETALS.computeIfAbsent(m, k -> {
            MerchantOffers o = new MerchantOffers();
            switch (m) {
                case GLANEUR -> {
                    List<Object[]> envies = new ArrayList<>(List.of(new Object[] {Items.GLOW_BERRIES, 12}, new Object[] {Items.SWEET_BERRIES, 16}, new Object[] {Items.HONEYCOMB, 6}, new Object[] {Items.HONEY_BOTTLE, 2}, new Object[] {Items.PUMPKIN, 6},
                            new Object[] {Items.WHEAT, 20}, new Object[] {Items.APPLE, 8}, new Object[] {Items.BROWN_MUSHROOM, 10}, new Object[] {Items.MOSS_BLOCK, 12}, new Object[] {Items.BONE_MEAL, 20}, new Object[] {Items.BEETROOT, 16}, new Object[] {Items.FEATHER, 12}));
                    Collections.shuffle(envies, new java.util.Random(now * 7919));
                    for (int i = 0; i < 5; i++) contre(o, (ItemLike) envies.get(i)[0], (int) envies.get(i)[1], 1, 8);
                    contre(o, OnePieceMod.BERRYS.get(0).get(), 10, 1, 6);
                    contre(o, OnePieceMod.BERRYS.get(1).get(), 1, 1, 6);
                    contre(o, Items.SPORE_BLOSSOM, 1, 3, 2);
                    vend(o, 1, Items.GLOW_BERRIES, 8, 8);
                    vend(o, 1, Items.HONEY_BOTTLE, 2, 8);
                }
                case COLPORTEUR -> {
                    vend(o, 3, OnePieceMod.SEVE_OR.get(), 1, 8);
                    vend(o, 2, OnePieceMod.GRAINE_BOND.get(), 2, 8);
                    vend(o, 2, OnePieceMod.SPORES_DORMANTES.get(), 3, 8);
                    vend(o, 4, OnePieceMod.BOURGEON_RETOUR.get(), 1, 6);
                    vend(o, 14, OnePieceMod.SIFFLET_RACINE.get(), 1, 2);
                }
                case VIEILLE -> {
                    for (String l : "champi_ambre 1 4,champi_mural_ambre 1 4,grand_champi_ambre 1 2,guirlande_glands 1 4,balustrade_racine 1 6,tabouret_champi 1 2,table_souche 1 1,panier_glands 1 2,jarre_seve 2 1,cocon_feuilles 2 1,lit_feuilles 2 1,hamac_feuilles 2 1,etagere_fioles_seve 2 1,rouleaux_ecorce 2 1,chaudron_seve 3 1,metier_feuilles 3 1,carillon_bois 2 1,pousse_endormie 2 1,maison_champi 3 1,maison_gland 3 1,maison_souche 3 1,bois_coeur 2 16,totem_ancetre 6 1".split(",")) {
                        String[] q = l.split(" ");
                        meuble(o, Integer.parseInt(q[1]), q[0], Integer.parseInt(q[2]));
                    }
                }
                default -> {
                    contre(o, Items.POPPY, 12, 1, 6);
                    contre(o, Items.SUNFLOWER, 6, 1, 6);
                    contre(o, Items.GOLDEN_CARROT, 2, 1, 6);
                    vend(o, 2, Items.EXPERIENCE_BOTTLE, 4, 8);
                    vend(o, 3, Items.GOLDEN_APPLE, 1, 6);
                    vend(o, 4, Items.ENDER_PEARL, 2, 4);
                    vend(o, 5, Items.NAME_TAG, 1, 3);
                    vend(o, 8, Items.SADDLE, 1, 2);
                    vend(o, 24, Items.ENCHANTED_GOLDEN_APPLE, 1, 1);
                    vend(o, 32, Items.TOTEM_OF_UNDYING, 1, 1);
                }
            }
            return o;
        });
    }

    /** Un etal ouvert par quelqu'un. */
    private static final class Etal implements Merchant {
        private final MerchantOffers offres;
        private Player client;
        private boolean muet;

        Etal(MerchantOffers offres, Player client) {
            this.offres = offres;
            this.client = client;
        }

        @Override public void setTradingPlayer(Player player) { client = player; }

        @Override public Player getTradingPlayer() { return client; }

        @Override public MerchantOffers getOffers() { return offres; }

        @Override public void overrideOffers(MerchantOffers other) { }

        @Override public void notifyTrade(MerchantOffer offer) { offer.increaseUses(); }

        @Override public void notifyTradeUpdated(ItemStack stack) { }

        @Override public int getVillagerXp() { return 0; }

        @Override public void overrideXp(int xp) { }

        @Override public boolean showProgressBar() { return false; }

        @Override public SoundEvent getNotifyTradeSound() { return SoundEvents.AMETHYST_BLOCK_CHIME; }

        @Override public boolean isClientSide() { return muet; }
    }

    // ------------------------------------------------------------------ cache-cache

    private static void titre(Player player, String cle, ChatFormatting couleur, Object... quoi) {
        if (!(player instanceof ServerPlayer p)) return;
        p.connection.send(new ClientboundSetTitlesAnimationPacket(6, 44, 14));
        p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub", quoi).withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, couleur)));
    }

    private static void joue(ServerLevel level, Sylvestre s, Player player) {
        if (partie != null) return;
        long reste = JOUE.getOrDefault(player.getUUID(), 0L) - level.getGameTime();
        if (reste > 0) {
            player.displayClientMessage(texte("dit", texte("farceur").withStyle(ChatFormatting.GOLD), texte("farceur.fatigue", reste / 1200 + 1).withStyle(ChatFormatting.WHITE)), false);
            return;
        }
        partie = new Partie();
        partie.qui = player.getUUID();
        titre(player, "jeu", ChatFormatting.GOLD, COMBIEN, DUREE / 1200);
        level.playSound(null, s.blockPosition(), SoundEvents.FOX_SCREECH, SoundSource.NEUTRAL, 1, 1.7F);
        s.retourne();
    }

    /** Trois cachettes libres, loin les unes des autres et loin de qui compte. */
    private static List<BlockPos> cachettes(ServerLevel level, Vec3 loin, RandomSource random) {
        List<BlockPos> L = new ArrayList<>();
        for (int[] q : CACHETTES) {
            BlockPos p = CoeurArbre.ici(q[0], q[1], q[2]);
            if (libre(level, p)) L.add(p);
        }
        for (int i = L.size() - 1; i > 0; i--) Collections.swap(L, i, random.nextInt(i + 1));
        List<BlockPos> bon = new ArrayList<>();
        for (BlockPos p : L) if (bon.size() < COMBIEN && p.getCenter().distanceToSqr(loin) > 9 * 9 && bon.stream().allMatch(b -> b.distSqr(p) > 7 * 7)) bon.add(p);
        return bon;
    }

    static void tick(ServerLevel level) { if (partie != null) tour(level, level.getPlayerByUUID(partie.qui)); }

    private static void tour(ServerLevel level, Player p) {
        Partie j = partie;
        if (p == null || !p.isAlive() || !p.position().closerThan(CoeurArbre.CENTRE.add(0, 20, 0), 60) || CoeurArbre.lui(level) != null) {
            arrete(level);
            return;
        }
        j.t++;
        if (j.t < 0) {
            if (j.t % 20 == 0) {
                p.displayClientMessage(texte("compte", -j.t / 20).withStyle(ChatFormatting.YELLOW), true);
                level.playSound(null, p.blockPosition(), SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.PLAYERS, 1, 1);
            }
            return;
        }
        if (j.t == 0) {
            for (BlockPos q : cachettes(level, p.position(), level.random)) {
                Sylvestre s = CoeurArbre.voisin(level, q, Sylvestre.REJETON);
                s.metier(CACHE);
                j.petits.add(s);
            }
            level.playSound(null, p.blockPosition(), SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.PLAYERS, 1, 1.4F);
            return;
        }
        j.petits.removeIf(s -> !s.isAlive() || s.isRemoved());
        if (j.t > 30 && j.t % 5 == 0) for (Sylvestre s : List.copyOf(j.petits)) if (s.distanceToSqr(p) < 3.2 * 3.2 && s.hasLineOfSight(p)) trouve(level, s, p);
        if (partie == null) return;
        if (j.t % 100 == 60) for (Sylvestre s : j.petits) {   // il ne peut pas s'empecher de rire
            level.playSound(null, s.getX(), s.getY(), s.getZ(), SoundEvents.ALLAY_AMBIENT_WITHOUT_ITEM, SoundSource.NEUTRAL, 1.5F, 1.7F);
            level.sendParticles(SEVE, s.getX(), s.getY() + 1, s.getZ(), 6, 0.25, 0.3, 0.25, 0);
        }
        int reste = DUREE - j.t;
        if (j.t % 20 == 0) p.displayClientMessage(texte("reste", COMBIEN - j.trouves, reste / 1200, String.format("%02d", reste / 20 % 60)).withStyle(reste < 400 ? ChatFormatting.RED : ChatFormatting.YELLOW), true);
        if (reste <= 0) {
            titre(p, "perdu", ChatFormatting.GRAY);
            level.playSound(null, p.blockPosition(), SoundEvents.FOX_SCREECH, SoundSource.NEUTRAL, 1, 1.8F);
            JOUE.put(j.qui, level.getGameTime() + ENTRE / 3);
            arrete(level);
        } else if (j.petits.isEmpty() && j.trouves < COMBIEN) arrete(level);
    }

    private static void trouve(ServerLevel level, Sylvestre s, Player player) {
        Partie j = partie;
        if (j == null || !j.petits.remove(s)) return;
        j.trouves++;
        donne(level, s.position().add(0, 0.8, 0), player, new ItemStack(OnePieceMod.FEUILLE_OR.get()));
        level.playSound(null, s.blockPosition(), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, 1.4F, 0.9F + j.trouves * 0.2F);
        level.sendParticles(ParticleTypes.HEART, s.getX(), s.getY() + 1.2, s.getZ(), 5, 0.3, 0.2, 0.3, 0);
        s.retourne();
        if (j.trouves < COMBIEN) {
            player.displayClientMessage(texte("trouve", j.trouves, COMBIEN).withStyle(ChatFormatting.GOLD), true);
            return;
        }
        boolean vite = j.t < DUREE / 2;
        donne(level, player.position().add(0, 1, 0), player, new ItemStack(OnePieceMod.FEUILLE_OR.get(), vite ? 4 : 2));
        titre(player, "gagne", ChatFormatting.GOLD, vite ? 7 : 5);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1, 1.4F);
        JOUE.put(j.qui, level.getGameTime() + ENTRE);
        arrete(level);
    }

    private static void donne(ServerLevel level, Vec3 o, Player player, ItemStack quoi) {
        ItemEntity e = new ItemEntity(level, o.x, o.y, o.z, quoi, 0, 0.2, 0);
        e.setTarget(player.getUUID());
        e.setNoPickUpDelay();
        level.addFreshEntity(e);
    }

    /** La partie finit, ou s'interrompt. */
    static void arrete(ServerLevel level) {
        if (partie == null) return;
        for (Sylvestre s : partie.petits) s.retourne();
        partie = null;
        BOUDE.put(FARCEUR, level.getGameTime() + 60);
    }

    // ------------------------------------------------------------------ les cocons, et le retour

    private static void onCocon(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() != InteractionHand.MAIN_HAND || event.getLevel().dimension() != Travel.GRAND_LINE || event.getEntity().isSecondaryUseActive() || event.getPos().getCenter().subtract(CoeurArbre.CENTRE).horizontalDistance() > 26
                || !BuiltInRegistries.BLOCK.getKey(event.getLevel().getBlockState(event.getPos()).getBlock()).getPath().equals("cocon_feuilles")) return;
        if (event.getLevel() instanceof ServerLevel level) cocon(level, event.getPos(), event.getEntity());
        event.setCanceled(true);
        event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
    }

    /** On glisse la main dans un cocon : une petite surprise, une fois par jour et par cocon. */
    static boolean cocon(ServerLevel level, BlockPos p, Player player) {
        if (!CoeurArbre.fouille(level, p)) {
            player.displayClientMessage(texte("cocon.vide").withStyle(ChatFormatting.GRAY), true);
            level.playSound(null, p, SoundEvents.AZALEA_LEAVES_HIT, SoundSource.BLOCKS, 1, 0.8F);
            return false;
        }
        RandomSource r = level.random;
        List<ItemStack> L = new ArrayList<>();
        L.add(switch (r.nextInt(6)) {
            case 0 -> new ItemStack(Items.STRING, 2 + r.nextInt(3));
            case 1 -> new ItemStack(Items.HONEYCOMB, 1 + r.nextInt(3));
            case 2 -> new ItemStack(Items.GLOW_BERRIES, 3 + r.nextInt(4));
            case 3 -> new ItemStack(Items.BONE_MEAL, 3 + r.nextInt(5));
            case 4 -> new ItemStack(Items.AMETHYST_SHARD, 1 + r.nextInt(2));
            default -> new ItemStack(OnePieceMod.BERRYS.get(0).get(), 2 + r.nextInt(4));
        });
        if (r.nextInt(5) < 3) L.add(new ItemStack(OnePieceMod.FEUILLE_OR.get()));
        if (r.nextInt(12) == 0) L.add(new ItemStack(OnePieceMod.GRAINE_BOND.get()));
        Vec3 o = p.getCenter().add(player.getEyePosition().subtract(p.getCenter()).normalize().scale(0.7));
        for (ItemStack s : L) donne(level, o, player, s);
        level.playSound(null, p, SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.BLOCKS, 1.2F, 1.2F);
        level.playSound(null, p, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1, 1.4F);
        level.sendParticles(ParticleTypes.CHERRY_LEAVES, o.x, o.y, o.z, 12, 0.3, 0.3, 0.3, 0.02);
        return true;
    }

    /** Le bourgeon de retour : on se retrouve dans le creux, devant la porte. */
    public static boolean rentre(ServerLevel level, ServerPlayer p) {
        BlockPos q = CoeurArbre.ici(0, 1, 11);
        level.getChunk(q);
        if (!libre(level, q)) return false;
        level.playSound(null, p.blockPosition(), SoundEvents.CHORUS_FRUIT_TELEPORT, SoundSource.PLAYERS, 1, 1.3F);
        p.stopRiding();
        p.teleportTo(level, q.getX() + 0.5, q.getY(), q.getZ() + 0.5, 180, 0);
        level.sendParticles(ParticleTypes.CHERRY_LEAVES, p.getX(), p.getY() + 1, p.getZ(), 40, 0.5, 0.8, 0.5, 0.02);
        level.playSound(null, q, SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.PLAYERS, 1.4F, 0.8F);
        return true;
    }

    /** Pour les photos : les petits, a cette place. */
    public static Sylvestre montre(ServerLevel level, int m, double x, double y, double z, float yaw) {
        Sylvestre s = Sylvestre.nait(level, new Vec3(x, y, z), GENRES[m], null, null, 0);
        s.duCoeur = true;
        s.paisible(true);
        s.metier(m);
        s.lance(Sylvestre.DEBOUT);
        s.setYRot(yaw);
        s.yBodyRot = s.yHeadRot = yaw;
        return s;
    }

    /** Pour les essais (WorldTest). Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level, Player player) {
        StringBuilder mal = new StringBuilder();
        BOUDE.clear();
        for (int m = GLANEUR; m <= FARCEUR; m++) {
            BlockPos q = place(m);
            if (!libre(level, q)) mal.append("la place du ").append(NOMS[m]).append(" : ").append(q).append(" ").append(level.getBlockState(q)).append(" ; ");
            Sylvestre s = installe(level, m);
            if (!level.noCollision(s)) mal.append("le ").append(NOMS[m]).append(" est coince ; ");
            if (!degage(level, s.blockPosition())) mal.append("le ").append(NOMS[m]).append(" a des feuilles dans les yeux ; ");
            s.discard();
            if (m == FARCEUR) continue;
            MerchantOffers o = offres(level, m);
            if (o.size() < 5 || o.stream().anyMatch(f -> f.getResult().isEmpty() || f.getCostA().isEmpty())) mal.append("les echanges du ").append(NOMS[m]).append(" : ").append(o.size()).append(" ; ");
        }
        int n = 0;
        for (int[] q : CACHETTES) if (libre(level, CoeurArbre.ici(q[0], q[1], q[2]))) n++;
        if (n < 9) mal.append("seulement ").append(n).append(" cachettes ; ");
        for (int i = 0; i < 20; i++) if (cachettes(level, CoeurArbre.CENTRE.add(0, 0, 11), level.random).size() != COMBIEN) {
            mal.append("il manque des cachettes ; ");
            break;
        }
        if (!libre(level, CoeurArbre.ici(0, 1, 11))) mal.append("le retour : ").append(level.getBlockState(CoeurArbre.ici(0, 1, 11))).append(" ; ");
        BlockPos p = null;
        for (BlockPos q : BlockPos.betweenClosed(CoeurArbre.ici(-20, 0, -20), CoeurArbre.ici(20, 24, 20))) if (BuiltInRegistries.BLOCK.getKey(level.getBlockState(q).getBlock()).getPath().equals("cocon_feuilles")) {
            p = q.immutable();
            break;
        }
        if (p == null) mal.append("aucun cocon ; ");
        else if (!cocon(level, p, player) || cocon(level, p, player)) mal.append("le cocon se fouille mal ; ");
        // la partie : on les trouve tous les trois
        Sylvestre s = installe(level, FARCEUR);
        JOUE.clear();
        joue(level, s, player);
        if (partie == null) return mal.append("il ne joue pas ; ").toString();
        partie.t = -1;
        Vec3 avant = player.position();
        player.setPos(CoeurArbre.CENTRE.add(0, 0, 11));
        tour(level, player);
        int petits = partie == null ? -1 : partie.petits.size();
        if (petits != COMBIEN) mal.append("petits caches : ").append(petits).append(" ; ");
        else for (Sylvestre q : List.copyOf(partie.petits)) trouve(level, q, player);
        if (partie != null) mal.append("la partie ne finit pas ; ");
        player.setPos(avant);
        arrete(level);
        for (Sylvestre q : CoeurArbre.voisins(level)) q.discard();
        for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, new net.minecraft.world.phys.AABB(CoeurArbre.CENTRE, CoeurArbre.CENTRE).inflate(40, 60, 40), e -> e.getItem().getItem() instanceof ChoseArbre)) e.discard();
        JOUE.clear();
        return mal.toString();
    }
}
