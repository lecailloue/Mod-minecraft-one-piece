package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.ColosseMine;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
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
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * Le coeur d'or. Le colosse de la mine dort dans la grande caverne, la poitrine creuse ; son coeur, casse en trois, est cache dans le labyrinthe, sur trois autels (AutelCoeur). On lui rend les morceaux d'un clic : au troisieme,
 * il s'eveille. S'il n'y a plus personne, il se rendort avec son coeur, et il suffit de le toucher. Vaincu, il ne revient pas avant un jour.
 * Les autels sont places par tools/ile23/labyrinthe.py ; dans un monde d'avant, ils se posent quand on approche. Le colosse n'est jamais enregistre avec le monde : c'est d'ici qu'il vient.
 */
public final class CoeurMine extends SavedData {
    private static final String NAME = "onepiece_coeur_mine";
    private static final int UN_JOUR = 24000, TOUT = 7;
    /** Les autels (les cotes du monstre, le sanctuaire, le coeur de la montagne), et de quel cote ils regardent. */
    private static final BlockPos[] AUTELS = {ici(-240, 58, -290), ici(-396, 37, -336), ici(-346, 18, -344)};
    private static final Direction[] COTES = {Direction.SOUTH, Direction.SOUTH, Direction.EAST};
    /** La ou il dort, et le milieu de sa caverne. */
    private static final Vec3 COUCHE = new Vec3(Town.AX - 370.5, 79, Town.AZ - 384.5), CENTRE = new Vec3(Town.AX - 371.5, 79, Town.AZ - 375.5);
    private static final double RAYON = 14;

    /** Les morceaux qu'on lui a rendus (un bit chacun). */
    private int morceaux;
    private long revient;
    private final Set<UUID> vus = new HashSet<>();

    private static BlockPos ici(int x, int y, int z) { return new BlockPos(x + Town.AX, y, z + Town.AZ); }

    static void init() {
        NeoForge.EVENT_BUS.addListener(CoeurMine::onLevel);
        NeoForge.EVENT_BUS.addListener(CoeurMine::onCommands);
    }

    private static CoeurMine of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(CoeurMine::new, CoeurMine::load, null), NAME); }

    private static CoeurMine load(CompoundTag tag, HolderLookup.Provider registries) {
        CoeurMine c = new CoeurMine();
        c.morceaux = tag.getInt("Morceaux") & TOUT;
        c.revient = tag.getLong("Revient");
        return c;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("Morceaux", morceaux);
        tag.putLong("Revient", revient);
        return tag;
    }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.coeur." + cle, quoi); }

    private static void titre(ServerPlayer p, String cle, ChatFormatting couleur) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 54, 20));
        p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, couleur)));
    }

    private static void titre(ServerLevel level, String cle, ChatFormatting couleur) { for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 50)) titre(p, cle, couleur); }

    // ------------------------------------------------------------------ le colosse endormi

    private static void onLevel(LevelTickEvent.Post event) {
        if (event.getLevel() instanceof ServerLevel level && level.dimension() == Travel.GRAND_LINE && level.getGameTime() % 20 == 11) of(level).veille(level);
    }

    /** Une fois par seconde, pour ceux qui sont dans la mine ou dessous. */
    private void veille(ServerLevel level) {
        boolean pres = false, dessus = false;
        for (ServerPlayer p : level.players()) {
            if (!p.position().closerThan(CENTRE, 190)) continue;
            for (int i = 0; i < 3; i++) if (p.blockPosition().closerThan(AUTELS[i], 60)) {
                autel(level, i);
                BlockState s = level.getBlockState(AUTELS[i]);
                if (level.getGameTime() % 60 == 11 && s.getBlock() instanceof AutelCoeur && s.getValue(AutelCoeur.LIT) && p.blockPosition().closerThan(AUTELS[i], 26))
                    level.playSound(null, AUTELS[i], SoundEvents.WARDEN_HEARTBEAT, SoundSource.BLOCKS, 1.7F, 0.8F);   // on l'entend battre, tout pres
            }
            pres |= p.position().closerThan(CENTRE, 90);
            dessus |= p.position().closerThan(COUCHE, 24);
        }
        if (!pres || !level.isPositionEntityTicking(BlockPos.containing(COUCHE))) return;
        ColosseMine g = colosse(level);
        if (g == null && level.getGameTime() >= revient && (revient == 0 || !dessus)) g = couche(level);
        if (g == null || g.geste() != ColosseMine.DORT) return;
        for (ServerPlayer p : level.players()) if (p.position().closerThan(COUCHE, 15) && p.hasLineOfSight(g) && vus.add(p.getUUID())) titre(p, morceaux == TOUT ? "entier" : "endormi", ChatFormatting.GOLD);
    }

    private ColosseMine couche(ServerLevel level) {
        ColosseMine g = OnePieceMod.COLOSSE_MINE.get().create(level);
        g.endort(COUCHE, 0, morceaux);   // le regard vers le sud, d'ou l'on vient
        level.addFreshEntity(g);
        return g;
    }

    private static ColosseMine colosse(ServerLevel level) {
        var l = level.getEntitiesOfClass(ColosseMine.class, new AABB(CENTRE, CENTRE).inflate(48, 30, 48), g -> !g.isRemoved() && g.deLaMine);
        return l.isEmpty() ? null : l.getFirst();
    }

    private static int compte(int bits) { return Integer.bitCount(bits & TOUT); }

    /** On touche le colosse endormi, avec ou sans un morceau de son coeur dans la main. */
    public static void touche(ServerLevel level, ColosseMine g, Player player, ItemStack main) {
        CoeurMine c = of(level);
        int quel = -1;
        for (int i = 0; i < 3; i++) if (main.is(OnePieceMod.COEUR_OR.get(i).get())) quel = i;
        if (level.getDifficulty() == Difficulty.PEACEFUL && (quel >= 0 || c.morceaux == TOUT)) {
            player.displayClientMessage(texte("paisible").withStyle(ChatFormatting.RED), true);
            return;
        }
        if (c.morceaux == TOUT) {
            c.eveille(level, g);
            return;
        }
        if (quel < 0) {
            player.displayClientMessage(texte("attend", compte(c.morceaux)).withStyle(ChatFormatting.GOLD), false);
            for (int i = 0; i < 3; i++) if ((c.morceaux >> i & 1) == 0) player.displayClientMessage(texte("indice." + i).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC), false);
            return;
        }
        if ((c.morceaux >> quel & 1) != 0) {
            player.displayClientMessage(texte("deja").withStyle(ChatFormatting.GRAY), true);
            return;
        }
        main.consume(1, player);
        c.rend(level, g, quel);
    }

    private void rend(ServerLevel level, ColosseMine g, int quel) {
        morceaux |= 1 << quel;
        setDirty();
        g.coeur(morceaux);
        if (morceaux == TOUT) {
            eveille(level, g);
            return;
        }
        for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 30)) p.displayClientMessage(texte("rendu", compte(morceaux)).withStyle(ChatFormatting.GOLD), true);
    }

    private void eveille(ServerLevel level, ColosseMine g) {
        g.arrive(CENTRE, RAYON);
        titre(level, "bat", ChatFormatting.GOLD);
    }

    /** Il rugit : son nom s'affiche. */
    public static void nomme(ServerLevel level) { titre(level, "vient", ChatFormatting.GOLD); }

    /** A la moitie de sa vie. */
    public static void embrase(ServerLevel level) { titre(level, "embrase", ChatFormatting.RED); }

    /** Il n'y a plus personne : il retourne a sa place, et garde son coeur. Il suffira de le toucher. */
    public static void rendort(ServerLevel level) { of(level).vus.clear(); }

    public static void tombe(ServerLevel level) {
        CoeurMine c = of(level);
        c.revient = level.getGameTime() + UN_JOUR;
        c.morceaux = 0;
        c.vus.clear();
        c.setDirty();
        titre(level, "vaincu", ChatFormatting.GOLD);
    }

    // ------------------------------------------------------------------ les autels

    /** L'autel, s'il manque (les mondes d'avant) ; il ne prend la place que d'une plante ou de quelques cailloux. */
    private static void autel(ServerLevel level, int i) {
        BlockPos p = AUTELS[i];
        if (!level.isLoaded(p)) return;
        BlockState s = level.getBlockState(p);
        if (s.getBlock() instanceof AutelCoeur || !s.getCollisionShape(level, p).isEmpty() && !s.canBeReplaced() || !level.getBlockState(p.below()).isFaceSturdy(level, p.below(), Direction.UP) || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty()) return;
        level.setBlock(p, BuiltInRegistries.BLOCK.get(OnePieceMod.id("autel_coeur")).defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, COTES[i]).setValue(AutelCoeur.MORCEAU, i), 3);
    }

    // ------------------------------------------------------------------ la commande /colosse_mine, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("colosse_mine").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"endormir", "eveiller", "morceaux"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    String quoi = StringArgumentType.getString(context, "quoi");
                    if (quoi.equals("morceaux")) {
                        for (int i = 0; i < 3; i++) if (context.getSource().getPlayer() != null) context.getSource().getPlayer().getInventory().add(new ItemStack(OnePieceMod.COEUR_OR.get(i).get()));
                    } else {
                        charge(level);
                        ColosseMine la = colosse(level);
                        if (la != null) la.discard();
                        CoeurMine c = of(level);
                        c.revient = 0;
                        c.morceaux = quoi.equals("eveiller") ? TOUT : 0;
                        c.setDirty();
                        la = c.couche(level);
                        if (c.morceaux == TOUT) c.eveille(level, la);
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) {
        for (BlockPos p : new BlockPos[] {BlockPos.containing(CENTRE), BlockPos.containing(COUCHE), AUTELS[0], AUTELS[1], AUTELS[2]}) for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) level.getChunk((p.getX() >> 4) + i, (p.getZ() >> 4) + j);
    }

    /** Pour les photos : il dort, avec ces morceaux-la. */
    public static ColosseMine montre(ServerLevel level, int bits) {
        ColosseMine g = colosse(level);
        if (g != null) g.discard();
        of(level).morceaux = bits;
        return of(level).couche(level);
    }

    /** Pour les essais (WorldTest) : les trois autels, le colosse endormi, son coeur rendu, et tout ce qui suit. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level, Player player) {
        charge(level);
        StringBuilder mal = new StringBuilder();
        CoeurMine c = of(level);
        c.revient = 0;
        c.morceaux = 0;
        for (int i = 0; i < 3; i++) {
            BlockState s = level.getBlockState(AUTELS[i]);
            if (!(s.getBlock() instanceof AutelCoeur) || s.getValue(AutelCoeur.MORCEAU) != i || s.getValue(HorizontalDirectionalBlock.FACING) != COTES[i]) mal.append("autel ").append(i).append(" : ").append(s).append(" ; ");
            level.removeBlock(AUTELS[i], false);   // dans un monde d'avant, il se pose tout seul
            autel(level, i);
            s = level.getBlockState(AUTELS[i]);
            if (!(s.getBlock() instanceof AutelCoeur) || !s.getValue(AutelCoeur.LIT)) mal.append("l'autel ").append(i).append(" ne se repose pas ; ");
            else {
                AutelCoeur.prend(level, AUTELS[i], s);
                if (level.getBlockState(AUTELS[i]).getValue(AutelCoeur.LIT)) mal.append("le morceau ").append(i).append(" reste la ; ");
                level.setBlock(AUTELS[i], s, 3);
            }
        }
        BlockPos o = BlockPos.containing(COUCHE);
        for (int i = -2; i <= 2; i++) for (int k = -2; k <= 2; k++) for (int y = -1; y < 6; y++) {
            BlockPos q = o.offset(i, y, k);
            if (level.getBlockState(q).getCollisionShape(level, q).isEmpty() == y < 0) mal.append("sa couche : ").append(q).append(" ").append(level.getBlockState(q)).append(" ; ");
        }
        ColosseMine la = colosse(level);
        if (la != null) la.discard();
        ColosseMine g = c.couche(level);
        if (g.geste() != ColosseMine.DORT) mal.append("il ne dort pas ; ");
        if (g.hurt(level.damageSources().playerAttack(player), 50)) mal.append("on le blesse dans son sommeil ; ");
        touche(level, g, player, ItemStack.EMPTY);
        if (c.morceaux != 0 || g.geste() != ColosseMine.DORT) mal.append("il s'eveille sans son coeur ; ");
        for (int i = 2; i >= 0; i--) {
            ItemStack s = new ItemStack(OnePieceMod.COEUR_OR.get(i).get(), 2);
            touche(level, g, player, s);
            touche(level, g, player, i == 0 ? ItemStack.EMPTY : s);   // le meme, encore : rien
            if (s.getCount() != (player.hasInfiniteMaterials() ? 2 : 1)) mal.append("le morceau ").append(i).append(" : il en reste ").append(s.getCount()).append(" ; ");
            if (i > 0 && (compte(c.morceaux) != 3 - i || g.geste() != ColosseMine.DORT)) mal.append("apres ").append(3 - i).append(" : ").append(c.morceaux).append(" ; ");
        }
        if (g.geste() != ColosseMine.ARRIVE) mal.append("trois morceaux, et il dort encore ; ");
        rendort(level);
        g.discard();
        g = c.couche(level);
        touche(level, g, player, ItemStack.EMPTY);
        if (g.geste() != ColosseMine.ARRIVE) mal.append("son coeur est entier, et il ne s'eveille pas ; ");
        tombe(level);
        g.discard();
        if (c.morceaux != 0 || c.revient <= level.getGameTime()) mal.append("vaincu, il revient trop tot ; ");
        c.revient = 0;
        return mal.toString();
    }
}
