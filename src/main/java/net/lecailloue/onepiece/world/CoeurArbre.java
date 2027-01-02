package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Sylvestre;
import net.lecailloue.onepiece.VieilArbre;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Le coeur de l'arbre colossal, sur l'ile d'automne. Tout en haut, dans son nid, pousse un gland d'or (NidGland) ; on le plante dans le tertre, au milieu du creux : la terre tremble, les racines luisent, et le vieil arbre en sort
 * (VieilArbre). S'il n'y a plus personne, il redevient graine. Vaincu, il ne repousse pas avant un jour. Ni lui ni le petit peuple paisible qui vit la (Sylvestre) ne sont enregistres avec le monde : c'est d'ici qu'ils viennent.
 * Le lieu est bati par tools/ile23/arbre.py.
 */
public final class CoeurArbre extends SavedData {
    private static final String NAME = "onepiece_coeur_arbre";
    private static final int UN_JOUR = 24000, ATTENTE = 64, VOISINS = 7;
    private static final BlockPos TERTRE = ici(0, 1, 0), NID = ici(-6, 47, 0);
    static final Vec3 CENTRE = Vec3.atBottomCenterOf(TERTRE);
    private static final double RAYON = 12;
    private static final DustParticleOptions SEVE = new DustParticleOptions(new Vector3f(1F, 0.74F, 0.16F), 1.6F), FEUILLES = new DustParticleOptions(new Vector3f(0.86F, 0.13F, 0.20F), 1.5F);
    /** La ou vivent ceux du petit peuple : en bas, a la galerie, chez les livres, au nid. */
    static final int[][] CHEZ = {{10, 1, 8}, {-10, 1, 9}, {-11, 1, -6}, {9, 1, -9}, {-10, 11, 3}, {3, 11, 11}, {-6, 19, 2}, {-3, 47, -2}};

    private long revient;
    private int vient = -1;
    private final Set<UUID> vus = new HashSet<>();
    /** Les cocons de feuilles deja fouilles, et le jour. */
    private final java.util.Map<Long, Long> cocons = new java.util.HashMap<>();

    static BlockPos ici(int a, int y, int b) { return new BlockPos(444 + a + Town.AX, 87 + y, -132 + b + Town.AZ); }

    static void init() {
        NeoForge.EVENT_BUS.addListener(CoeurArbre::onLevel);
        NeoForge.EVENT_BUS.addListener(CoeurArbre::onClic);
        NeoForge.EVENT_BUS.addListener(CoeurArbre::onCommands);
        PetitPeuple.init();
    }

    private static CoeurArbre of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(CoeurArbre::new, CoeurArbre::load, null), NAME); }

    private static CoeurArbre load(CompoundTag tag, HolderLookup.Provider registries) {
        CoeurArbre c = new CoeurArbre();
        c.revient = tag.getLong("Revient");
        long[] ou = tag.getLongArray("Cocons"), quand = tag.getLongArray("CoconsVides");
        for (int i = 0; i < Math.min(ou.length, quand.length); i++) c.cocons.put(ou[i], quand[i]);
        return c;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Revient", revient);
        List<Long> ou = List.copyOf(cocons.keySet());
        tag.putLongArray("Cocons", ou);
        tag.putLongArray("CoconsVides", ou.stream().map(cocons::get).toList());
        return tag;
    }

    /** On fouille ce cocon ; rend faux s'il l'a deja ete aujourd'hui. */
    static boolean fouille(ServerLevel level, BlockPos p) {
        CoeurArbre c = of(level);
        long jour = level.getGameTime();
        if (jour - c.cocons.getOrDefault(p.asLong(), -UN_JOUR - 1L) < UN_JOUR) return false;
        c.cocons.put(p.asLong(), jour);
        c.setDirty();
        return true;
    }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.arbre." + cle, quoi); }

    private static void titre(ServerPlayer p, String cle, ChatFormatting couleur) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 54, 20));
        p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, couleur)));
    }

    private static void titre(ServerLevel level, String cle, ChatFormatting couleur) { for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 50)) titre(p, cle, couleur); }

    // ------------------------------------------------------------------ cueillir, planter

    /** On a pris le gland d'or : trois rejetons sortent du nid, furieux. */
    static void cueille(ServerLevel level, BlockPos nid, Player player) {
        if (level.getDifficulty() == Difficulty.PEACEFUL || player.isCreative()) return;
        for (Sylvestre s : level.getEntitiesOfClass(Sylvestre.class, new AABB(nid).inflate(14), Sylvestre::estPaisible)) s.sefache(player);
        int n = 0;
        for (int i = 0; i < 24 && n < 3; i++) {
            double a = i * 2.4, r = 2.6 + i * 0.2;
            BlockPos p = nid.offset((int) Math.round(Math.cos(a) * r), 0, (int) Math.round(Math.sin(a) * r));
            if (!level.getBlockState(p).getCollisionShape(level, p).isEmpty() || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty() || level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()) continue;
            Sylvestre.nait(level, Vec3.atBottomCenterOf(p), Sylvestre.REJETON, null, player, 12 + n * 9);
            n++;
        }
    }

    private static void onClic(PlayerInteractEvent.RightClickBlock event) {
        if (event.getLevel().dimension() != Travel.GRAND_LINE || !event.getItemStack().is(OnePieceMod.GLAND_OR.get()) || Math.abs(event.getPos().getY() - TERTRE.getY()) > 2 || event.getPos().getCenter().subtract(CENTRE).horizontalDistance() > 2.9) return;
        if (event.getLevel() instanceof ServerLevel level && plante(level, event.getEntity())) event.getItemStack().consume(1, event.getEntity());
        event.setCanceled(true);
        event.setCancellationResult(net.minecraft.world.InteractionResult.sidedSuccess(event.getLevel().isClientSide));
    }

    /** On plante le gland. Rend vrai s'il germe. */
    private static boolean plante(ServerLevel level, Player player) {
        CoeurArbre c = of(level);
        if (c.vient >= 0 || lui(level) != null) return false;
        String non = level.getGameTime() < c.revient ? "dort" : level.getDifficulty() == Difficulty.PEACEFUL ? "paisible" : null;
        if (non != null) {
            player.displayClientMessage(texte(non).withStyle(ChatFormatting.GRAY), false);
            return false;
        }
        c.vient = 0;
        titre(level, "plante", ChatFormatting.GOLD);
        level.playSound(null, TERTRE, SoundEvents.ROOTED_DIRT_PLACE, SoundSource.BLOCKS, 2, 0.6F);
        level.playSound(null, TERTRE, SoundEvents.BEACON_ACTIVATE, SoundSource.HOSTILE, 2, 0.5F);
        PetitPeuple.arrete(level);
        for (Sylvestre s : voisins(level)) s.retourne();   // le petit peuple se cache
        return true;
    }

    // ------------------------------------------------------------------ lui, et les siens

    private static void onLevel(LevelTickEvent.Post event) { if (event.getLevel() instanceof ServerLevel level && level.dimension() == Travel.GRAND_LINE) of(level).tick(level); }

    private void tick(ServerLevel level) {
        PetitPeuple.tick(level);
        if (level.getGameTime() % 20 == 7) veille(level);
        if (level.getGameTime() % 9 == 2) lucioles(level);
        if (vient < 0) return;
        if (vient % 8 == 0) level.playSound(null, CENTRE.x, CENTRE.y, CENTRE.z, SoundEvents.WARDEN_HEARTBEAT, SoundSource.HOSTILE, 4, 0.5F + vient * 0.008F);
        if (vient % 13 == 5) level.playSound(null, CENTRE.x, CENTRE.y, CENTRE.z, SoundEvents.ROOTED_DIRT_BREAK, SoundSource.HOSTILE, 3, 0.5F);
        if (vient % 2 == 0) for (int i = 0; i < 10; i++) {   // la seve revient vers le tertre, le long des racines
            double a = i * 0.628 + 0.4, r = 15 * (1 - (vient % 32) / 32.0) + 0.5;
            level.sendParticles(SEVE, CENTRE.x + Math.cos(a) * r, CENTRE.y + 0.15, CENTRE.z + Math.sin(a) * r, 1, 0.15, 0.05, 0.15, 0);
            if (i < 3) level.sendParticles(FEUILLES, CENTRE.x + level.random.nextGaussian() * 4, CENTRE.y + 7, CENTRE.z + level.random.nextGaussian() * 4, 1, 0, 0, 0, 0);
        }
        if (++vient < ATTENTE) return;
        vient = -1;
        if (!level.isPositionEntityTicking(TERTRE) || lui(level) != null) return;
        Player p = level.getNearestPlayer(CENTRE.x, CENTRE.y, CENTRE.z, 40, false);
        pousse(level, p == null ? 0 : (float) Math.toDegrees(Math.atan2(-(p.getX() - CENTRE.x), p.getZ() - CENTRE.z)));
    }

    private static VieilArbre pousse(ServerLevel level, float yaw) {
        VieilArbre g = OnePieceMod.VIEIL_ARBRE.get().create(level);
        g.arrive(CENTRE, RAYON, yaw);
        level.addFreshEntity(g);
        return g;
    }

    /** Le petit peuple paisible : quelques-uns se promenent, tant que quelqu'un est la pour les voir. */
    private void veille(ServerLevel level) {
        boolean pres = false, loin = true;
        for (ServerPlayer p : level.players()) {
            pres |= p.position().closerThan(CENTRE.add(0, 20, 0), 52);
            loin &= !p.position().closerThan(CENTRE.add(0, 20, 0), 90);
        }
        List<Sylvestre> eux = voisins(level);
        if (loin || lui(level) != null || vient >= 0) {
            if (loin) for (Sylvestre s : eux) s.discard();
            return;
        }
        if (!pres || !level.isPositionEntityTicking(TERTRE)) return;
        for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 15) && vus.add(p.getUUID())) titre(p, level.getGameTime() < revient ? "repos" : "creux", ChatFormatting.GOLD);
        PetitPeuple.veille(level, eux);
        eux = eux.stream().filter(s -> s.metier() == 0).toList();
        if (eux.size() >= VOISINS) return;
        int k = level.random.nextInt(CHEZ.length);
        BlockPos q = ici(CHEZ[k][0], CHEZ[k][1], CHEZ[k][2]);
        List<Sylvestre> la = eux;
        if (level.getNearestPlayer(q.getX(), q.getY(), q.getZ(), 5, false) != null || la.stream().filter(s -> s.blockPosition().closerThan(q, 9)).count() > 1) return;
        voisin(level, q, la.stream().noneMatch(s -> s.genre() == Sylvestre.BICHE) && CHEZ[k][1] == 1 ? Sylvestre.BICHE : Sylvestre.REJETON);
    }

    static Sylvestre voisin(ServerLevel level, BlockPos q, int genre) {
        Sylvestre s = Sylvestre.nait(level, Vec3.atBottomCenterOf(q), genre, null, null, 0);
        s.duCoeur = true;
        s.paisible(true);
        s.restrictTo(q, 9);
        return s;
    }

    static List<Sylvestre> voisins(ServerLevel level) { return level.getEntitiesOfClass(Sylvestre.class, new AABB(CENTRE, CENTRE).inflate(40, 60, 40), s -> s.isAlive() && s.duCoeur); }

    /** Des poussieres d'or qui flottent, des feuilles qui tombent de la-haut. */
    private static void lucioles(ServerLevel level) {
        for (ServerPlayer p : level.players()) {
            Vec3 d = p.position().subtract(CENTRE);
            if (d.horizontalDistance() > 21 || d.y < -3 || d.y > 56) continue;
            for (int i = 0; i < 3; i++) level.sendParticles(p, ParticleTypes.SMALL_FLAME, false, p.getX() + level.random.nextGaussian() * 7, p.getY() + 1 + level.random.nextDouble() * 5, p.getZ() + level.random.nextGaussian() * 7, 0, level.random.nextGaussian(), 0.3, level.random.nextGaussian(), 0.012);
            level.sendParticles(p, FEUILLES, false, CENTRE.x + 2 + level.random.nextGaussian() * 2, Math.min(p.getY() + 6, CENTRE.y + 50), CENTRE.z + 2 + level.random.nextGaussian() * 2, 1, 0, 0, 0, 0);
        }
    }

    static VieilArbre lui(ServerLevel level) {
        var l = level.getEntitiesOfClass(VieilArbre.class, new AABB(CENTRE, CENTRE).inflate(60, 40, 60), g -> !g.isRemoved() && g.duCoeur);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Il se deplie : son nom s'affiche. */
    public static void nomme(ServerLevel level) { titre(level, "vient", ChatFormatting.GOLD); }

    /** A la moitie de sa vie. */
    public static void enrage(ServerLevel level) { titre(level, "colere", ChatFormatting.RED); }

    /** Il n'y a plus personne : il laisse son gland sur le tertre. */
    public static void rendort(ServerLevel level) {
        of(level).vus.clear();
        var e = new net.minecraft.world.entity.item.ItemEntity(level, CENTRE.x, CENTRE.y + 0.6, CENTRE.z, new ItemStack(OnePieceMod.GLAND_OR.get()));
        e.setDeltaMovement(Vec3.ZERO);
        level.addFreshEntity(e);
    }

    public static void tombe(ServerLevel level) {
        CoeurArbre c = of(level);
        c.revient = level.getGameTime() + UN_JOUR;
        c.vus.clear();
        c.setDirty();
        titre(level, "vaincu", ChatFormatting.GOLD);
    }

    // ------------------------------------------------------------------ la commande /vieil_arbre, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("vieil_arbre").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"appeler", "renvoyer", "gland"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    String quoi = StringArgumentType.getString(context, "quoi");
                    if (quoi.equals("gland")) {
                        if (context.getSource().getPlayer() != null) context.getSource().getPlayer().getInventory().add(new ItemStack(OnePieceMod.GLAND_OR.get()));
                    } else {
                        remet(level);
                        if (quoi.equals("appeler")) pousse(level, 90);
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) { for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) level.getChunk((TERTRE.getX() >> 4) + i, (TERTRE.getZ() >> 4) + j); }

    /** Le lieu, sans lui, pret a servir. */
    private static void remet(ServerLevel level) {
        charge(level);
        VieilArbre la = lui(level);
        if (la != null) la.discard();
        CoeurArbre c = of(level);
        c.revient = 0;
        c.vient = -1;
        c.setDirty();
    }

    /** Pour les photos : il se tient la, deja debout. */
    public static VieilArbre montre(ServerLevel level, float yaw) {
        remet(level);
        VieilArbre g = pousse(level, yaw);
        g.lance(VieilArbre.DEBOUT);
        return g;
    }

    /** Pour les photos : l'un des siens. */
    public static Sylvestre montre(ServerLevel level, int genre, int a, int y, int b) { return voisin(level, ici(a, y, b), genre); }

    /** Pour les essais (WorldTest) : le nid, le gland, le tertre, et celui qui en sort. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level, Player player) {
        remet(level);
        StringBuilder mal = new StringBuilder();
        BlockState nid = level.getBlockState(NID);
        if (!(nid.getBlock() instanceof NidGland) || !nid.getValue(NidGland.LIT)) mal.append("le nid : ").append(nid).append(" ; ");
        if (!net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(level.getBlockState(TERTRE).getBlock()).getPath().equals("tertre_gland")) mal.append("le tertre : ").append(level.getBlockState(TERTRE)).append(" ; ");
        for (int i = -4; i <= 4; i++) for (int k = -4; k <= 4; k++) for (int y = 0; y < 9; y++) {
            BlockPos q = TERTRE.offset(i, y, k);
            if (!level.getBlockState(q).getCollisionShape(level, q).isEmpty()) mal.append("le milieu : ").append(q).append(" ").append(level.getBlockState(q)).append(" ; ");
        }
        for (int[] q : CHEZ) {
            BlockPos p = ici(q[0], q[1], q[2]);
            if (!level.getBlockState(p).getCollisionShape(level, p).isEmpty() || level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()) mal.append("chez eux : ").append(p).append(" ").append(level.getBlockState(p)).append(" sur ").append(level.getBlockState(p.below())).append(" ; ");
        }
        cueille(level, NID, player);
        List<Sylvestre> eux = level.getEntitiesOfClass(Sylvestre.class, new AABB(NID).inflate(10), s -> !s.duCoeur);
        if (!player.isCreative() && level.getDifficulty() != Difficulty.PEACEFUL && eux.size() != 3) mal.append("le nid ne reveille que ").append(eux.size()).append(" rejetons ; ");
        for (Sylvestre s : eux) s.discard();
        CoeurArbre c = of(level);
        if (!plante(level, player) || c.vient != 0) mal.append("le gland ne germe pas ; ");
        if (plante(level, player)) mal.append("il germe deux fois ; ");
        c.vient = -1;
        VieilArbre g = pousse(level, 0);
        if (lui(level) != g || g.geste() != VieilArbre.ARRIVE) mal.append("il ne pousse pas ; ");
        g.discard();
        tombe(level);
        if (plante(level, player)) mal.append("vaincu, il revient trop tot ; ");
        c.revient = 0;
        return mal.append(PetitPeuple.essai(level, player)).toString();
    }
}
