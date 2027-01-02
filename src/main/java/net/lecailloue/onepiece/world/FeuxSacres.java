package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.GardienRoi;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.BlockParticleOption;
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
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/**
 * L'aventure du dernier roi, dans la Cite Eteinte d'Elyshimasi. Sept feux sacres sont a rallumer ; au septieme, la flamme court de foyer en foyer dans toute la cite, puis la porte de la
 * chambre du roi se leve. Le coffre du roi reveille le gardien de pierre ; quand il tombe, le coffre s'ouvre. Les endroits viennent de tools/ile11/cite_eteinte.py (onepiece_feux.json).
 */
public final class FeuxSacres extends SavedData {
    private static final String NAME = "onepiece_feux_sacres";
    /** Blocs parcourus par la flamme en un tick, et ticks entre deux crans de la porte. */
    private static final double COURSE = 1.1;
    private static final int CRAN = 9;

    /** Les endroits, dans le monde. torcheres : autour de la porte, une par feu sacre. */
    private record Plan(List<BlockPos> sacres, List<BlockPos> feux, List<BlockPos> torcheres, List<BlockPos> porte, BlockPos coffre, BlockPos poste, float cap) {}

    private static Plan plan;

    private int allumes, porte;
    private boolean vaincu;
    /** La flamme qui court : ou elle est nee, depuis combien de ticks, et les feux qui restent, du plus proche au plus loin. */
    private Vec3 source;
    private int age;
    private List<BlockPos> reste;

    static void init() {
        NeoForge.EVENT_BUS.addListener(FeuxSacres::onLevel);
        NeoForge.EVENT_BUS.addListener(FeuxSacres::onPlayer);
        NeoForge.EVENT_BUS.addListener(FeuxSacres::onCommands);
    }

    private static List<BlockPos> liste(JsonObject o, String nom) {
        List<BlockPos> l = new ArrayList<>();
        for (var e : o.getAsJsonArray(nom)) l.add(point(e.getAsJsonArray()));
        return l;
    }

    private static BlockPos point(JsonArray a) { return new BlockPos(Town.EX + a.get(0).getAsInt(), a.get(1).getAsInt(), Town.EZ + a.get(2).getAsInt()); }

    private static Plan plan() {
        if (plan == null) try (var in = FeuxSacres.class.getResourceAsStream("/onepiece_feux.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            plan = new Plan(liste(o, "sacres"), liste(o, "feux"), liste(o, "torcheres"), liste(o, "porte"), point(o.getAsJsonArray("coffre")), point(o.getAsJsonArray("gardien")), o.get("cap").getAsFloat());
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_feux.json illisible", e);
        }
        return plan;
    }

    private static FeuxSacres of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(FeuxSacres::new, FeuxSacres::load, null), NAME); }

    private static FeuxSacres load(CompoundTag tag, HolderLookup.Provider registries) {
        FeuxSacres f = new FeuxSacres();
        f.allumes = tag.getInt("Allumes");
        f.porte = tag.getInt("Porte");
        f.vaincu = tag.getBoolean("Vaincu");
        return f;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("Allumes", allumes);
        tag.putInt("Porte", porte);
        tag.putBoolean("Vaincu", vaincu);
        return tag;
    }

    private static boolean grandLine(ServerLevel level) { return level.dimension() == Travel.GRAND_LINE; }

    private int combien() { return Integer.bitCount(allumes); }

    private boolean tous() { return combien() == plan().sacres.size(); }

    private static int rangees() { return (int) plan().porte.stream().mapToInt(BlockPos::getY).distinct().count(); }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.feux." + cle, quoi); }

    /** Ce que dit la porte : combien de feux brulent. */
    static Component compte(ServerLevel level) { return texte("porte", grandLine(level) ? of(level).combien() : 0, plan().sacres.size()).withStyle(ChatFormatting.GOLD); }

    private static void titre(ServerLevel level, BlockPos ici, double loin, Component haut, Component bas) {
        for (ServerPlayer p : level.players()) if (p.blockPosition().closerThan(ici, loin)) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 60, 24));
            p.connection.send(new ClientboundSetSubtitleTextPacket(bas));
            p.connection.send(new ClientboundSetTitleTextPacket(haut));
        }
    }

    // ------------------------------------------------------------------ les feux

    /** Un feu sacre vient de prendre. */
    static void allume(ServerLevel level, BlockPos pos, Player player) {
        int i = grandLine(level) ? plan().sacres.indexOf(pos) : -1;
        if (i < 0) return;
        FeuxSacres f = of(level);
        if ((f.allumes & 1 << i) != 0) return;
        f.allumes |= 1 << i;
        f.setDirty();
        int n = f.combien(), tous = plan().sacres.size();
        Feu.allume(level, plan().torcheres.get(n - 1), null);
        level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 2.5F, 0.5F + 0.06F * n);
        level.playSound(null, pos, SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 1.6F, 0.6F);
        titre(level, pos, 90, texte("titre", n, tous).withStyle(ChatFormatting.BOLD, ChatFormatting.GOLD), texte(n == tous ? "tous" : "encore").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
        if (n == tous) f.course(Vec3.atCenterOf(pos));
    }

    private void course(Vec3 from) {
        source = from;
        age = 0;
        reste = new ArrayList<>(plan().feux);
        reste.sort(Comparator.comparingDouble(p -> p.distToCenterSqr(from)));
    }

    /** Un tick de la flamme qui court, puis de la porte qui se leve. Vrai tant qu'il reste quelque chose a faire. */
    private boolean avance(ServerLevel level) {
        if (reste != null) {
            age++;
            double loin = age * COURSE;
            while (!reste.isEmpty() && reste.getFirst().distToCenterSqr(source) < loin * loin) Feu.allume(level, reste.removeFirst(), null);
            if (!reste.isEmpty()) return true;
            reste = null;
            age = 0;
        }
        int n = rangees();
        if (!tous() || porte >= n) return false;
        BlockPos seuil = plan().porte.getFirst();
        if (++age % CRAN != 1) return true;
        monte(level);
        porte++;
        setDirty();
        level.playSound(null, seuil, SoundEvents.PISTON_EXTEND, SoundSource.BLOCKS, 2.4F, 0.5F);
        level.playSound(null, seuil, SoundEvents.DEEPSLATE_BREAK, SoundSource.BLOCKS, 2.4F, 0.5F);
        if (porte < n) return true;
        level.playSound(null, seuil, SoundEvents.ANVIL_LAND, SoundSource.BLOCKS, 1.6F, 0.5F);
        titre(level, seuil, 110, texte("ouverte").withStyle(ChatFormatting.BOLD, ChatFormatting.AQUA), texte("ouverte.sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
        return false;
    }

    /** La porte monte d'un bloc dans la voute : chaque rangee prend la place de celle du dessus. */
    private static void monte(ServerLevel level) {
        List<BlockPos> p = new ArrayList<>(plan().porte);
        p.sort(Comparator.comparingInt(q -> -q.getY()));
        int bas = p.getLast().getY(), haut = p.getFirst().getY();
        for (BlockPos q : p) {
            BlockState dessous = q.getY() > bas ? level.getBlockState(q.below()) : Blocks.AIR.defaultBlockState();
            if (q.getY() == bas || dessous.isAir() || dessous.getBlock() instanceof Nature.Sculpt) level.setBlock(q, dessous, 2 | 16);
            if (q.getY() == bas) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), q.getX() + 0.5, q.getY() + 0.1, q.getZ() + 0.5, 14, 0.4, 0.1, 0.4, 0.05);
            if (q.getY() == haut) level.sendParticles(new BlockParticleOption(ParticleTypes.FALLING_DUST, Blocks.CALCITE.defaultBlockState()), q.getX() + 0.5, q.getY() + 0.9, q.getZ() + 0.5, 6, 0.4, 0, 0.5, 0);
        }
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !grandLine(level)) return;
        FeuxSacres f = of(level);
        if (f.reste == null && (!f.tous() || f.porte >= rangees())) return;
        // la partie a ete quittee en pleine course : la porte finit de se lever des que quelqu'un revient
        if (!level.isLoaded(plan().porte.getFirst())) return;
        f.avance(level);
    }

    // ------------------------------------------------------------------ le coffre et son gardien

    /** Le coffre du roi s'ouvre-t-il pour ce joueur ? Tant que le gardien tient debout, y toucher le reveille. */
    static boolean libre(ServerPlayer player, BlockPos pos) {
        ServerLevel level = player.serverLevel();
        if (!grandLine(level) || !pos.equals(plan().coffre) || of(level).vaincu) return true;
        GardienRoi gardien = gardien(level);
        if (gardien == null && level.getDifficulty() == Difficulty.PEACEFUL) return true;
        if (gardien == null) gardien = dresse(level);
        if (gardien.dort()) gardien.eveille(player);
        level.playSound(null, pos, SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 1, 0.6F);
        player.displayClientMessage(texte("coffre").withStyle(ChatFormatting.RED), true);
        return false;
    }

    private static GardienRoi gardien(ServerLevel level) {
        List<GardienRoi> l = level.getEntitiesOfClass(GardienRoi.class, new AABB(plan().poste).inflate(90), g -> g.isAlive() && g.duRoi);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Pour les essais : la statue, dressee s'il le faut. */
    public static GardienRoi statue(ServerLevel level) {
        GardienRoi g = gardien(level);
        return g != null ? g : dresse(level);
    }

    /** La statue reprend son poste, un genou a terre. */
    private static GardienRoi dresse(ServerLevel level) {
        GardienRoi g = OnePieceMod.GARDIEN.get().create(level);
        g.poste(Vec3.atBottomCenterOf(plan().poste), plan().cap);
        level.addFreshEntity(g);
        return g;
    }

    /** Le gardien vient de tomber : le coffre se libere. */
    public static void tombe(ServerLevel level) {
        FeuxSacres f = of(level);
        f.vaincu = true;
        f.setDirty();
        BlockPos c = plan().coffre;
        level.playSound(null, c, SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 1.6F, 0.6F);
        level.sendParticles(ParticleTypes.END_ROD, c.getX() + 0.5, c.getY() + 1, c.getZ() + 0.5, 60, 0.4, 0.5, 0.4, 0.06);
        titre(level, c, 90, texte("vaincu").withStyle(ChatFormatting.BOLD, ChatFormatting.GOLD), texte("vaincu.sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
    }

    private static void onPlayer(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 20 != 7) return;
        if (!(player.level() instanceof ServerLevel level) || !grandLine(level) || !player.blockPosition().closerThan(plan().poste, 60)) return;
        if (of(level).vaincu || level.getDifficulty() == Difficulty.PEACEFUL || !level.isPositionEntityTicking(plan().poste)) return;
        // un monde d'avant n'a pas de coffre du roi : rien a garder
        if (level.getBlockState(plan().coffre).getBlock() instanceof Coffre && gardien(level) == null) dresse(level);
    }

    // ------------------------------------------------------------------ la commande /roi, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("roi").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", com.mojang.brigadier.arguments.StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"feux", "recommencer"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    boolean tout = com.mojang.brigadier.arguments.StringArgumentType.getString(context, "quoi").toLowerCase(Locale.ROOT).equals("recommencer");
                    if (tout) recommence(level);
                    else for (BlockPos p : plan().sacres) Feu.allume(level, p, null);
                    context.getSource().sendSuccess(() -> texte(tout ? "recommence" : "commande"), true);
                    return 1;
                })));
    }

    private static void eteint(ServerLevel level, BlockPos p) {
        BlockState s = level.getBlockState(p);
        if (s.getBlock() instanceof Feu) level.setBlock(p, s.setValue(Feu.LIT, false), 3);
    }

    /** Quelqu'un vient le chercher pour sa mission (Quetes) : s'il est deja tombe, tout recommence. */
    static void reveille(ServerLevel level) { if (of(level).vaincu) recommence(level); }

    /** Tout revient comme au premier jour : les feux morts, la porte fermee, le gardien a son poste, le coffre plein. */
    static void recommence(ServerLevel level) {
        FeuxSacres f = of(level);
        f.allumes = f.porte = 0;
        f.vaincu = false;
        f.reste = null;
        f.setDirty();
        for (List<BlockPos> l : List.of(plan().sacres, plan().feux, plan().torcheres)) for (BlockPos p : l) eteint(level, p);
        GardienRoi g = gardien(level);
        if (g != null) g.discard();
        // la porte : les cases de la sculpture, son pied au milieu en bas
        BlockPos pied = plan().porte.stream().min(Comparator.comparingInt(BlockPos::getY)).orElseThrow();
        for (var e : Nature.TOUT.get("sc_porte_roi").json().getAsJsonArray("cases")) {
            JsonArray a = e.getAsJsonArray();
            int milieu = (int) Math.round(plan().porte.stream().mapToInt(BlockPos::getX).average().orElse(0));
            BlockState s = Nature.TOUT.get(a.get(3).getAsString()).block().get().defaultBlockState();
            level.setBlock(new BlockPos(milieu + a.get(0).getAsInt(), pied.getY() + a.get(1).getAsInt(), pied.getZ() + a.get(2).getAsInt()), s.hasProperty(HorizontalDirectionalBlock.FACING) ? s.setValue(HorizontalDirectionalBlock.FACING, Direction.NORTH) : s, 2 | 16);
        }
        if (level.getBlockEntity(plan().coffre) instanceof Coffre.Entity coffre) {
            coffre.clearContent();
            coffre.setLootTable(Coffre.butin("roi"), level.random.nextLong());
        }
    }

    // ------------------------------------------------------------------ l'essai

    /** Pour les essais (WorldTest) : toute l'aventure d'un trait. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        for (List<BlockPos> l : List.of(plan().sacres, plan().feux, plan().torcheres, plan().porte, List.of(plan().coffre, plan().poste))) for (BlockPos p : l) level.getChunk(p);
        StringBuilder mal = new StringBuilder();
        for (BlockPos p : plan().sacres) if (!(level.getBlockState(p).getBlock() instanceof Feu feu) || !feu.sacre) mal.append("pas de feu sacre en ").append(p).append(" ; ");
        for (BlockPos p : plan().feux) if (!(level.getBlockState(p).getBlock() instanceof Feu)) mal.append("pas de feu en ").append(p).append(" ").append(level.getBlockState(p)).append(" ; ");
        for (BlockPos p : plan().torcheres) if (!(level.getBlockState(p).getBlock() instanceof Feu)) mal.append("pas de torchere en ").append(p).append(" ; ");
        for (BlockPos p : plan().porte) if (!(level.getBlockState(p).getBlock() instanceof Nature.Sculpt)) mal.append("pas de porte en ").append(p).append(" ; ");
        if (!(level.getBlockState(plan().coffre).getBlock() instanceof Coffre c) || !c.roi) mal.append("pas de coffre du roi ; ");
        if (!mal.isEmpty()) return mal.toString();
        for (int tour = 0; tour < 2; tour++) {   // deux fois : apres « recommencer », tout doit remarcher
            FeuxSacres f = of(level);
            for (BlockPos p : plan().sacres) {
                if (f.porte > 0) mal.append("la porte bouge trop tot ; ");
                Feu.allume(level, p, null);
            }
            for (int i = 0; i < 2000 && f.avance(level); i++) if (i == 1999) mal.append("la flamme n'arrive jamais au bout ; ");
            for (List<BlockPos> l : List.of(plan().sacres, plan().feux, plan().torcheres)) for (BlockPos p : l) if (!level.getBlockState(p).getValue(Feu.LIT)) mal.append("feu encore mort en ").append(p).append(" ; ");
            for (BlockPos p : plan().porte) if (!level.getBlockState(p).isAir()) mal.append("porte encore la en ").append(p).append(" ; ");
            GardienRoi g = dresse(level);
            Vec3 pieds = g.position();
            if (!g.dort()) mal.append("le gardien ne dort pas ; ");
            if (!level.noCollision(g, g.getBoundingBox().deflate(0.05))) mal.append("le gardien est pris dans un mur ; ");
            if (level.getBlockState(BlockPos.containing(pieds.x, pieds.y - 0.6, pieds.z)).isAir()) mal.append("le gardien flotte ; ");
            tombe(level);
            g.discard();
            if (!f.vaincu) mal.append("le coffre reste ferme ; ");
            if (!(level.getBlockEntity(plan().coffre) instanceof Coffre.Entity coffre) || coffre.getLootTable() == null) mal.append("le coffre du roi est vide ; ");
            recommence(level);
            if (f.vaincu || f.combien() != 0 || !(level.getBlockState(plan().porte.getFirst()).getBlock() instanceof Nature.Sculpt)) mal.append("recommencer ne remet pas tout ; ");
        }
        return mal.toString();
    }
}
