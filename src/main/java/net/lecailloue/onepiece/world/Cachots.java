package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.Geolier;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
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
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Les cachots oublies, sur l'ile d'automne, et leur geolier. Trois clefs pendent dans la prison (un cachot du couloir, la galerie du milieu, le fond du puits) ; on les tourne dans la grande serrure, sur l'estrade de l'arene :
 * la cloche sonne, la herse tombe, et le geolier arrive (Geolier). Vaincu, il ne revient pas avant un jour ; s'il n'y a plus personne, la herse se leve et la serrure rend les clefs.
 * Les endroits viennent de tools/ile23/repaires.py (prison). Dans un monde cree avant eux, la serrure et les crochets se posent quand on approche.
 */
public final class Cachots extends SavedData {
    private static final String NAME = "onepiece_cachots";
    private static final int UN_JOUR = 24000, ATTENTE = 90;
    private static final BlockPos SERRURE = ici(-315, 76, -235), HERSE = ici(-316, 71, -196);
    /** Les trois crochets, et de quel cote ils regardent. */
    private static final BlockPos[] CROCHETS = {ici(-304, 86, -150), ici(-293, 79, -176), ici(-339, 72, -186)};
    private static final Direction[] COTES = {Direction.WEST, Direction.WEST, Direction.EAST};
    private static final Vec3 CENTRE = new Vec3(Town.AX - 315, 71, Town.AZ - 218);
    private static final double RAYON = 13;

    /** Le compte a rebours quand les trois clefs ont tourne (-1 : rien), et celui qui rouvre tout. */
    private int vient = -1, ouvre = -1;
    private long revient;
    /** Les barreaux qui ne sont la que pour un moment (la cage), et quand ils s'en vont. */
    private final Map<BlockPos, Long> barreaux = new HashMap<>();
    private Geolier venu;

    private static BlockPos ici(int x, int y, int z) { return new BlockPos(x + Town.AX, y, z + Town.AZ); }

    static void init() {
        NeoForge.EVENT_BUS.addListener(Cachots::onLevel);
        NeoForge.EVENT_BUS.addListener(Cachots::onCommands);
    }

    private static Cachots of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(Cachots::new, Cachots::load, null), NAME); }

    private static Cachots load(CompoundTag tag, HolderLookup.Provider registries) {
        Cachots c = new Cachots();
        c.revient = tag.getLong("Revient");
        for (long p : tag.getLongArray("Barreaux")) c.barreaux.put(BlockPos.of(p), 0L);
        return c;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Revient", revient);
        tag.putLongArray("Barreaux", barreaux.keySet().stream().mapToLong(BlockPos::asLong).toArray());
        return tag;
    }

    private static boolean grandLine(ServerLevel level) { return level.dimension() == Travel.GRAND_LINE; }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.geolier." + cle, quoi); }

    private static void titre(ServerLevel level, String cle, ChatFormatting couleur) {
        for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 46)) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 54, 20));
            p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
            p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, couleur)));
        }
    }

    private static Block bloc(String nom) { return BuiltInRegistries.BLOCK.get(OnePieceMod.id(nom)); }

    // ------------------------------------------------------------------ la serrure

    /** Ce que dit la serrure quand on la touche sans clef. */
    static MutableComponent attend(ServerLevel level, BlockState state) {
        if (!grandLine(level)) return texte("muette").withStyle(ChatFormatting.GRAY);
        if (geolier(level) != null || of(level).vient >= 0) return texte("deja").withStyle(ChatFormatting.RED);
        if (level.getGameTime() < of(level).revient) return texte("dort").withStyle(ChatFormatting.GRAY);
        BlockState s = level.getBlockState(SERRURE);
        return texte("attend", s.getBlock() instanceof Serrure ? s.getValue(Serrure.CLEFS) : 0).withStyle(ChatFormatting.GOLD);
    }

    /** On tourne une clef dans la serrure. Rend vrai si elle y reste. */
    static boolean tourne(ServerLevel level, BlockPos pos, Player player) {
        BlockState s = level.getBlockState(pos);
        if (!(s.getBlock() instanceof Serrure)) return false;
        int n = s.getValue(Serrure.CLEFS);
        Cachots c = of(level);
        boolean vraie = grandLine(level) && pos.equals(SERRURE);
        String non = !vraie ? "muette" : geolier(level) != null || c.vient >= 0 ? "deja" : level.getDifficulty() == Difficulty.PEACEFUL ? "paisible" : level.getGameTime() < c.revient ? "dort" : n >= 3 ? "deja" : null;
        if (non != null) {
            level.playSound(null, pos, SoundEvents.CHAIN_HIT, SoundSource.BLOCKS, 1, 0.6F);
            if (player != null) player.displayClientMessage(texte(non).withStyle(ChatFormatting.RED), true);
            return false;
        }
        level.setBlock(pos, s.setValue(Serrure.CLEFS, n + 1), 3);
        double x = pos.getX(), y = pos.getY() + 0.8, z = pos.getZ() + 1;
        level.playSound(null, pos, SoundEvents.IRON_TRAPDOOR_OPEN, SoundSource.BLOCKS, 1.6F, 0.6F);
        level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.6F, 0.5F + n * 0.1F);
        level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 3, 0.5F);
        level.sendParticles(ParticleTypes.WAX_ON, x, y, z, 16, 0.6, 0.3, 0.1, 0.4);
        c.ouvre = -1;
        if (n + 1 < 3) {
            for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 30)) p.displayClientMessage(texte("tourne", n + 1).withStyle(ChatFormatting.GOLD), true);
        } else {
            c.vient = 0;
            titre(level, "ouvre", ChatFormatting.GOLD);
        }
        return true;
    }

    private static void clefs(ServerLevel level, int n) {
        BlockState s = level.getBlockState(SERRURE);
        if (s.getBlock() instanceof Serrure && s.getValue(Serrure.CLEFS) != n) level.setBlock(SERRURE, s.setValue(Serrure.CLEFS, n), 3);
    }

    // ------------------------------------------------------------------ la herse, a l'entree de l'arene

    /** Elle tombe rang par rang, ou se leve : toute la largeur du passage, la ou il n'y a rien. */
    private static void herse(ServerLevel level, boolean ferme, int haut, int bas) {
        BlockState barreau = bloc("grille_prison").defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, Direction.NORTH);
        for (int y = bas; y <= haut; y++) for (int x = -3; x <= 3; x++) {
            BlockPos p = HERSE.offset(x, y, 0);
            BlockState s = level.getBlockState(p);
            if (ferme ? s.isAir() : s.is(barreau.getBlock())) level.setBlock(p, ferme ? barreau : Blocks.AIR.defaultBlockState(), 3);
        }
    }

    // ------------------------------------------------------------------ la cage

    /** Des barreaux autour de ce bloc, hauts de trois, pour ce temps-la ; d'un cote, une porte de deux. */
    public static void enferme(ServerLevel level, BlockPos pos, int ticks, RandomSource random) {
        Cachots c = of(level);
        Direction porte = Direction.from2DDataValue(random.nextInt(4));
        for (int i = 0; i < 4; i++) {
            Direction d = Direction.from2DDataValue(i);
            for (int y = d == porte ? 2 : 0; y < 3; y++) {
                BlockPos p = pos.relative(d).above(y);
                if (!level.getBlockState(p).canBeReplaced()) continue;
                level.setBlock(p, bloc("grille_prison").defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, d), 3);
                c.barreaux.put(p, level.getGameTime() + ticks);
                level.sendParticles(ParticleTypes.CRIT, p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, 4, 0.3, 0.3, 0.3, 0.1);
            }
        }
        c.setDirty();
        level.playSound(null, pos, SoundEvents.IRON_DOOR_CLOSE, SoundSource.HOSTILE, 2.4F, 0.5F);
        level.playSound(null, pos, SoundEvents.CHAIN_PLACE, SoundSource.HOSTILE, 2.4F, 0.6F);
    }

    /** Tous les barreaux de passage volent en eclats. */
    public static void brise(ServerLevel level) { of(level).retire(level, Long.MAX_VALUE); }

    private void retire(ServerLevel level, long maintenant) {
        if (barreaux.isEmpty()) return;
        for (var it = barreaux.entrySet().iterator(); it.hasNext(); ) {
            var e = it.next();
            BlockPos p = e.getKey();
            if (e.getValue() > maintenant || !level.isLoaded(p)) continue;
            if (level.getBlockState(p).is(bloc("grille_prison"))) level.destroyBlock(p, false);
            it.remove();
            setDirty();
        }
    }

    // ------------------------------------------------------------------ il arrive

    private static void onLevel(LevelTickEvent.Post event) { if (event.getLevel() instanceof ServerLevel level) of(level).tick(level); }

    private void tick(ServerLevel level) {
        retire(level, level.getGameTime());
        if (!grandLine(level)) return;
        if (level.getGameTime() % 40 == 7 && level.players().stream().anyMatch(p -> p.position().closerThan(CENTRE, 130))) {
            pose(level);
            if (vient < 0 && ouvre < 0 && geolier(level) == null) {   // un combat interrompu (le monde s'est ferme) : tout se rouvre
                herse(level, false, 7, 0);
                BlockState s = level.getBlockState(SERRURE);
                if (s.getBlock() instanceof Serrure && s.getValue(Serrure.CLEFS) == 3) clefs(level, 0);
            }
        }
        if (ouvre >= 0 && --ouvre < 0) {
            herse(level, false, 7, 0);
            clefs(level, 0);
            level.playSound(null, HERSE, SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 3, 0.5F);
            level.playSound(null, HERSE, SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 3, 0.5F);
        }
        if (vient < 0) return;
        vient++;
        if (vient % 26 == 1) {
            level.playSound(null, CENTRE.x, CENTRE.y + 8, CENTRE.z, SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 5, 0.5F);
            level.playSound(null, CENTRE.x, CENTRE.y + 8, CENTRE.z, SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 2, 0.5F);
        }
        if (vient >= 22 && vient < 22 + 8 * 3 && (vient - 22) % 3 == 0) {   // la herse descend, rang par rang
            int y = 7 - (vient - 22) / 3;
            herse(level, true, y, y);
            level.playSound(null, HERSE, y == 0 ? SoundEvents.ANVIL_LAND : SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 2, y == 0 ? 0.5F : 0.6F);
        }
        if (vient > 40 && vient % 3 == 0) {   // de la poussiere tombe de la voute : quelque chose marche la-haut
            level.sendParticles(ParticleTypes.WHITE_ASH, CENTRE.x, CENTRE.y + 10, CENTRE.z, 20, 5, 5, 5, 0);
            level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, CENTRE.x, CENTRE.y + 18, CENTRE.z, 2, 2, 0.5, 2, 0.01);
        }
        if (vient == 48 || vient == 62 || vient == 76) level.playSound(null, CENTRE.x, CENTRE.y + 16, CENTRE.z, SoundEvents.RAVAGER_STEP, SoundSource.HOSTILE, 4, 0.4F);
        if (vient < ATTENTE) return;
        vient = -1;
        if (level.isLoaded(SERRURE) && geolier(level) == null) venu = appelle(level);
    }

    private static Geolier appelle(ServerLevel level) {
        Geolier g = OnePieceMod.GEOLIER.get().create(level);
        g.arrive(CENTRE, RAYON, 180);   // le regard vers l'estrade, ou l'on a tourne les clefs
        level.addFreshEntity(g);
        return g;
    }

    private static Geolier geolier(ServerLevel level) {
        var l = level.getEntitiesOfClass(Geolier.class, new AABB(CENTRE, CENTRE).inflate(40, 30, 40), g -> !g.isRemoved() && g.desCachots);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Il rugit : son nom s'affiche. */
    public static void nomme(ServerLevel level, Geolier g) { if (g.desCachots) titre(level, "vient", ChatFormatting.DARK_RED); }

    /** A la moitie de sa vie. */
    public static void rougit(ServerLevel level) { titre(level, "rougit", ChatFormatting.RED); }

    /** Il n'y a plus personne : la herse se leve, la serrure rend les clefs aux crochets. */
    public static void dort(ServerLevel level) {
        of(level).ouvre = 1;
        brise(level);
        level.playSound(null, CENTRE.x, CENTRE.y, CENTRE.z, SoundEvents.IRON_DOOR_CLOSE, SoundSource.HOSTILE, 3, 0.5F);
        for (int i = 0; i < 3; i++) crochet(level, i);
    }

    public static void tombe(ServerLevel level) {
        Cachots c = of(level);
        c.revient = level.getGameTime() + UN_JOUR;
        c.ouvre = 120;
        c.setDirty();
        titre(level, "vaincu", ChatFormatting.GOLD);
    }

    // ------------------------------------------------------------------ ce qui doit etre en place

    private static void crochet(ServerLevel level, int i) {
        if (!level.isLoaded(CROCHETS[i])) return;
        BlockState s = level.getBlockState(CROCHETS[i]);
        if (s.getBlock() instanceof Crochet && !s.getValue(Crochet.LIT)) level.setBlock(CROCHETS[i], s.setValue(Crochet.LIT, true), 3);
    }

    /** La serrure et les crochets, s'ils manquent (les mondes d'avant). */
    private static void pose(ServerLevel level) {
        Direction sud = Direction.SOUTH;
        if (level.isLoaded(SERRURE) && !(level.getBlockState(SERRURE).getBlock() instanceof Serrure) && level.getBlockState(SERRURE.below()).is(bloc("dallage_fort"))) {
            BlockState s = bloc("serrure_geolier").defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, sud);
            level.setBlock(SERRURE.west(), Blocks.AIR.defaultBlockState(), 2);
            level.setBlock(SERRURE, s, 3);
        }
        for (int i = 0; i < 3; i++) {
            BlockPos p = CROCHETS[i];
            if (level.isLoaded(p) && level.getBlockState(p).isAir() && !level.getBlockState(p.relative(COTES[i].getOpposite())).isAir())
                level.setBlock(p, bloc("crochet_clef").defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, COTES[i]), 3);
        }
    }

    // ------------------------------------------------------------------ la commande /geolier, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("geolier").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"appeler", "renvoyer"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    charge(level);
                    pose(level);
                    Cachots c = of(level);
                    c.revient = 0;
                    c.setDirty();
                    Geolier la = geolier(level);
                    if (StringArgumentType.getString(context, "quoi").equals("renvoyer")) {
                        if (la != null) la.discard();
                        c.vient = -1;
                        dort(level);
                    } else if (la == null && c.vient < 0) {
                        c.ouvre = -1;
                        clefs(level, 3);
                        c.vient = 0;
                        titre(level, "ouvre", ChatFormatting.GOLD);
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) {
        for (BlockPos p : new BlockPos[] {SERRURE, HERSE, BlockPos.containing(CENTRE), CROCHETS[0], CROCHETS[1], CROCHETS[2]}) for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) level.getChunk((p.getX() >> 4) + i, (p.getZ() >> 4) + j);
    }

    /** Pour les photos : il est la. */
    public static Geolier montre(ServerLevel level) {
        Geolier g = geolier(level);
        return g != null ? g : appelle(level);
    }

    /** Pour les essais (WorldTest) : les trois clefs, la herse, sa venue, et tout qui se rouvre. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        charge(level);
        StringBuilder mal = new StringBuilder();
        Cachots c = of(level);
        c.revient = 0;
        if (!(level.getBlockState(SERRURE).getBlock() instanceof Serrure) || !(level.getBlockState(SERRURE.west()).getBlock() instanceof Serrure)) mal.append("pas de serrure : ").append(level.getBlockState(SERRURE)).append(" ").append(level.getBlockState(SERRURE.west())).append(" ; ");
        for (int i = 0; i < 3; i++) {
            BlockState s = level.getBlockState(CROCHETS[i]);
            if (!(s.getBlock() instanceof Crochet) || s.getValue(HorizontalDirectionalBlock.FACING) != COTES[i]) mal.append("crochet ").append(i).append(" : ").append(s).append(" ; ");
            else if (level.getBlockState(CROCHETS[i].relative(COTES[i].getOpposite())).isAir() || !level.getBlockState(CROCHETS[i].relative(COTES[i])).isAir()) mal.append("crochet ").append(i).append(" mal pose ; ");
        }
        BlockPos o = BlockPos.containing(CENTRE);
        for (int i = -4; i <= 4; i++) for (int k = -4; k <= 4; k++) for (int y = -1; y < 7; y++) {
            BlockPos q = o.offset(i, y, k);
            if (level.getBlockState(q).getCollisionShape(level, q).isEmpty() == y < 0) mal.append("le milieu : ").append(q).append(" ").append(level.getBlockState(q)).append(" ; ");
        }
        for (int i = 0; i < 3; i++) if (!tourne(level, SERRURE, null)) mal.append("la clef ").append(i).append(" ne tourne pas ; ");
        if (tourne(level, SERRURE, null)) mal.append("une quatrieme clef tourne ; ");
        if (c.vient < 0) mal.append("trois clefs et rien ne vient ; ");
        for (int i = 0; i < ATTENTE + 2 && c.vient >= 0; i++) c.tick(level);
        int barre = 0;
        for (int x = -3; x <= 3; x++) for (int y = 0; y < 7; y++) if (level.getBlockState(HERSE.offset(x, y, 0)).is(bloc("grille_prison"))) barre++;
        if (barre < 35) mal.append("la herse n'a que ").append(barre).append(" barreaux ; ");
        Geolier g = c.venu;
        if (g == null || g.geste() != Geolier.ARRIVE) mal.append("il ne vient pas ; ");
        else {
            tombe(level);
            g.discard();
            for (int i = 0; i < 122; i++) c.tick(level);
            if (!level.getBlockState(HERSE).isAir()) mal.append("la herse ne se leve pas ; ");
            if (tourne(level, SERRURE, null)) mal.append("la serrure rejoue trop tot ; ");
        }
        enferme(level, o, 5, RandomSource.create(4));
        int cage = c.barreaux.size();
        brise(level);
        if (cage != 10 || !c.barreaux.isEmpty() || !level.getBlockState(o.north()).isAir()) mal.append("la cage : ").append(cage).append(" ; ");
        c.revient = 0;
        c.vient = -1;
        c.ouvre = -1;
        clefs(level, 0);
        return mal.toString();
    }
}
