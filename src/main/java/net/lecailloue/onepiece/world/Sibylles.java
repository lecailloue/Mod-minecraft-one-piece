package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.Sibylle;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.BlockParticleOption;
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
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import org.joml.Vector3f;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/**
 * Le rite de la Sibylle, au sanctuaire des abysses. Les quatre statues de la grande salle portent chacune une perle ; une main posee dessus l'eteint, et sa lumiere file vers le dauphin de pierre.
 * A la quatrieme, le dauphin s'efface : le passage descend a la crypte. La, le trepied prend la lumiere des perles, et la Sibylle monte de l'eau. Vaincue, elle rend les perles au bout d'un jour.
 * Les endroits viennent de tools/ile11/abysses.py (onepiece_sibylle.json).
 */
public final class Sibylles extends SavedData {
    private static final String NAME = "onepiece_sibylle";
    private static final int UN_JOUR = 24000;
    private static final DustParticleOptions LUMIERE = new DustParticleOptions(new Vector3f(0.29F, 0.89F, 0.83F), 1.4F);

    /** Les endroits, dans le monde. centre : ou elle se tient, a la hauteur ou l'on marche ; jour : le trou de la voute. */
    public record Plan(List<BlockPos> perles, List<BlockPos> porte, BlockPos trepied, BlockPos centre, BlockPos autel, BlockPos seuil, BlockPos jour, double rayon) {}

    /** Une lumiere qui file d'une perle vers le dauphin, ou vers le trepied. */
    private static final class Vol {
        Vec3 de, a;
        int age;
    }

    private static Plan plan;
    private final List<Vol> vols = new ArrayList<>();
    private int prises, ouvre = -1;
    private boolean ouvert;
    /** Quand les perles se rallument (0 : elles n'attendent rien). */
    private long revient;

    static void init() {
        NeoForge.EVENT_BUS.addListener(Sibylles::onLevel);
        NeoForge.EVENT_BUS.addListener(Sibylles::onClick);
        NeoForge.EVENT_BUS.addListener(Sibylles::onCommands);
    }

    private static BlockPos point(JsonArray a) { return new BlockPos(Town.EX + a.get(0).getAsInt(), a.get(1).getAsInt(), Town.EZ + a.get(2).getAsInt()); }

    private static List<BlockPos> liste(JsonObject o, String nom) {
        List<BlockPos> l = new ArrayList<>();
        for (var e : o.getAsJsonArray(nom)) l.add(point(e.getAsJsonArray()));
        return l;
    }

    public static Plan plan() {
        if (plan == null) try (var in = Sibylles.class.getResourceAsStream("/onepiece_sibylle.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            plan = new Plan(liste(o, "perles"), liste(o, "porte"), point(o.getAsJsonArray("trepied")), point(o.getAsJsonArray("centre")), point(o.getAsJsonArray("autel")), point(o.getAsJsonArray("seuil")), point(o.getAsJsonArray("jour")), o.get("rayon").getAsDouble());
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_sibylle.json illisible", e);
        }
        return plan;
    }

    private static Sibylles of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(Sibylles::new, Sibylles::load, null), NAME); }

    private static Sibylles load(CompoundTag tag, HolderLookup.Provider registries) {
        Sibylles s = new Sibylles();
        s.prises = tag.getInt("Perles");
        s.ouvert = tag.getBoolean("Ouvert");
        s.revient = tag.getLong("Revient");
        return s;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("Perles", prises);
        tag.putBoolean("Ouvert", ouvert);
        tag.putLong("Revient", revient);
        return tag;
    }

    private static boolean grandLine(Level level) { return level.dimension() == Travel.GRAND_LINE; }

    private boolean toutes() { return Integer.bitCount(prises) == plan().perles.size(); }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.sibylle." + cle, quoi); }

    private static void titre(ServerLevel level, BlockPos ici, double loin, Component haut, Component bas) {
        for (ServerPlayer p : level.players()) if (p.blockPosition().closerThan(ici, loin)) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 60, 24));
            p.connection.send(new ClientboundSetSubtitleTextPacket(bas));
            p.connection.send(new ClientboundSetTitleTextPacket(haut));
        }
    }

    // ------------------------------------------------------------------ les perles

    /** La perle que porte la statue touchee, ou -1. */
    private static int perle(Level level, BlockPos pos) {
        for (int i = 0; i < plan().perles.size(); i++) {
            BlockPos p = plan().perles.get(i);
            int dx = Math.abs(p.getX() - pos.getX()), dy = p.getY() - pos.getY(), dz = Math.abs(p.getZ() - pos.getZ());
            if (dx <= 2 && dz <= 2 && dy >= 0 && dy <= 5 && (pos.equals(p) || level.getBlockState(pos).getBlock() instanceof Nature.Sculpt) && level.getBlockState(p).getBlock() instanceof Rite) return i;
        }
        return -1;
    }

    private static void onClick(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() != InteractionHand.MAIN_HAND || !grandLine(event.getLevel()) || event.getEntity().isSecondaryUseActive()) return;
        int i = perle(event.getLevel(), event.getPos());
        if (i < 0) return;
        if (event.getEntity() instanceof ServerPlayer p && !prend(p.serverLevel(), i)) p.displayClientMessage(texte("morte").withStyle(ChatFormatting.AQUA), true);
        event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
        event.setCanceled(true);
    }

    /** Une main se pose sur la perle : elle s'eteint. Faux si elle l'etait deja. */
    private static boolean prend(ServerLevel level, int i) {
        BlockPos pos = plan().perles.get(i);
        BlockState state = level.getBlockState(pos);
        if (!(state.getBlock() instanceof Rite) || !state.getValue(Rite.LIT)) return false;
        Sibylles s = of(level);
        level.setBlock(pos, state.setValue(Rite.LIT, false), 3);
        s.prises |= 1 << i;
        s.setDirty();
        int n = Integer.bitCount(s.prises), tout = plan().perles.size();
        Vol v = new Vol();
        v.de = Vec3.atCenterOf(pos).subtract(0, 0.8, 0);
        v.a = Vec3.atCenterOf(plan().porte.get(plan().porte.size() / 6));
        s.vols.add(v);
        level.playSound(null, pos, SoundEvents.CONDUIT_DEACTIVATE, SoundSource.BLOCKS, 1.6F, 0.8F + 0.1F * n);
        level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 2, 0.6F + 0.1F * n);
        level.sendParticles(ParticleTypes.GLOW, v.de.x, v.de.y, v.de.z, 30, 0.3, 0.3, 0.3, 0.3);
        titre(level, pos, 40, texte("perle", n, tout).withStyle(ChatFormatting.BOLD, ChatFormatting.AQUA), texte(n < tout ? "encore" : s.ouvert ? "trepied" : "dauphin").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
        if (n == tout && !s.ouvert) s.ouvre = -50;
        return true;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (event.getLevel() instanceof ServerLevel level && grandLine(level)) of(level).tick(level);
    }

    private void tick(ServerLevel level) {
        for (Iterator<Vol> it = vols.iterator(); it.hasNext(); ) {
            Vol v = it.next();
            double f = Math.min(1, ++v.age / 44.0), g = f * f * (3 - 2 * f);
            Vec3 p = v.de.lerp(v.a, g).add(0, Math.sin(Math.PI * g) * 1.8, 0);
            level.sendParticles(LUMIERE, p.x, p.y, p.z, 5, 0.12, 0.12, 0.12, 0);
            level.sendParticles(ParticleTypes.GLOW, p.x, p.y, p.z, 2, 0.1, 0.1, 0.1, 0.05);
            if (v.age >= 44) {
                level.sendParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, 14, 0.2, 0.2, 0.2, 0.06);
                level.playSound(null, BlockPos.containing(p), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 2, 0.7F);
                it.remove();
            }
        }
        if (!ouvert && toutes() && level.isLoaded(plan().porte.getFirst())) efface(level);
        long t = level.getGameTime();
        if (t % 20 == 3) garde(level, t);
    }

    /** Le dauphin s'en va, rang par rang, du haut vers le bas. */
    private void efface(ServerLevel level) {
        if (++ouvre < 0 || ouvre % 9 != 0) return;
        List<BlockPos> l = plan().porte;
        int haut = l.stream().mapToInt(BlockPos::getY).max().orElse(0), y = haut - ouvre / 9, bas = l.stream().mapToInt(BlockPos::getY).min().orElse(0);
        for (BlockPos p : l) if (p.getY() == y) {
            BlockState s = level.getBlockState(p);
            if (!s.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.QUARTZ_BLOCK.defaultBlockState()), p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, 10, 0.3, 0.3, 0.3, 0.05);
            level.setBlock(p, Blocks.AIR.defaultBlockState(), 2 | 16);
        }
        level.playSound(null, l.getFirst(), SoundEvents.DEEPSLATE_BREAK, SoundSource.BLOCKS, 2, 0.5F);
        level.playSound(null, l.getFirst(), SoundEvents.PISTON_CONTRACT, SoundSource.BLOCKS, 1.6F, 0.5F);
        if (y > bas) return;
        ouvert = true;
        ouvre = -1;
        setDirty();
        titre(level, l.getFirst(), 60, texte("ouvert").withStyle(ChatFormatting.BOLD, ChatFormatting.AQUA), texte("ouvert.sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
    }

    /** De temps en temps : les perles qui reviennent, le trepied qui luit quand il est pret, ou qui s'eteint si elle est partie. */
    private void garde(ServerLevel level, long t) {
        if (revient > 0 && t > revient && level.isLoaded(plan().perles.getFirst()) && level.isLoaded(plan().perles.getLast())) {
            revient = 0;
            rallume(level);
        }
        BlockPos tr = plan().trepied;
        if (!level.isLoaded(tr) || !level.isPositionEntityTicking(tr) || !(level.getBlockState(tr).getBlock() instanceof Rite)) return;
        boolean lit = level.getBlockState(tr).getValue(Rite.LIT);
        if (lit && sibylle(level) == null) dort(level);
        else if (!lit && toutes() && revient == 0) level.sendParticles(ParticleTypes.GLOW, tr.getX() + 0.5, tr.getY() + 1.5, tr.getZ() + 0.5, 8, 0.4, 0.2, 0.4, 0.05);
    }

    private void rallume(ServerLevel level) {
        prises = 0;
        setDirty();
        for (BlockPos p : plan().perles) {
            BlockState s = level.getBlockState(p);
            if (s.getBlock() instanceof Rite) level.setBlock(p, s.setValue(Rite.LIT, true), 3);
        }
    }

    // ------------------------------------------------------------------ le trepied et la Sibylle

    private static Sibylle sibylle(ServerLevel level) {
        List<Sibylle> l = level.getEntitiesOfClass(Sibylle.class, new AABB(plan().centre).inflate(40), s -> !s.isRemoved() && s.duTemple);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Quelqu'un touche le trepied eteint. */
    static void appelle(ServerPlayer player, BlockPos pos) {
        ServerLevel level = player.serverLevel();
        if (!grandLine(level) || !pos.equals(plan().trepied)) return;
        Sibylles s = of(level);
        Component non = s.revient > 0 ? texte("repos") : !s.toutes() ? texte("manque", Integer.bitCount(s.prises), plan().perles.size()) : level.getDifficulty() == Difficulty.PEACEFUL ? texte("paisible") : null;
        if (non != null) {
            player.displayClientMessage(non.copy().withStyle(ChatFormatting.AQUA), true);
            return;
        }
        monte(level);
    }

    /** Le feu froid prend, et elle monte de l'eau. */
    private static Sibylle monte(ServerLevel level) {
        BlockPos tr = plan().trepied;
        level.setBlock(tr, level.getBlockState(tr).setValue(Rite.LIT, true), 3);
        level.playSound(null, tr, SoundEvents.FIRECHARGE_USE, SoundSource.BLOCKS, 1.6F, 0.5F);
        level.playSound(null, tr, SoundEvents.CONDUIT_ACTIVATE, SoundSource.BLOCKS, 2, 0.6F);
        level.sendParticles(ParticleTypes.GLOW, tr.getX() + 0.5, tr.getY() + 1.8, tr.getZ() + 0.5, 60, 0.4, 0.5, 0.4, 0.4);
        Sibylle deja = sibylle(level);
        if (deja != null) return deja;
        Sibylle s = OnePieceMod.SIBYLLE.get().create(level);
        s.appelle(Vec3.atBottomCenterOf(plan().centre), plan().rayon, 180);
        level.addFreshEntity(s);
        titre(level, plan().centre, 50, texte("nom").withStyle(ChatFormatting.BOLD, ChatFormatting.DARK_AQUA), texte("eveil").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
        return s;
    }

    private static void trepied(ServerLevel level, boolean allume) {
        BlockState s = level.getBlockState(plan().trepied);
        if (s.getBlock() instanceof Rite) level.setBlock(plan().trepied, s.setValue(Rite.LIT, allume), 3);
    }

    /** Il n'y a plus personne : elle redescend. Les perles restent donnees, il suffit de rallumer le trepied. */
    public static void dort(ServerLevel level) {
        trepied(level, false);
        level.playSound(null, plan().trepied, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 1, 0.6F);
    }

    /** Elle est tombee : le trepied s'eteint, les perles reviendront dans un jour. */
    public static void vaincue(ServerLevel level) {
        trepied(level, false);
        Sibylles s = of(level);
        s.revient = level.getGameTime() + UN_JOUR;
        s.setDirty();
        titre(level, plan().centre, 60, texte("vaincue").withStyle(ChatFormatting.BOLD, ChatFormatting.AQUA), texte("vaincue.sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE));
    }

    // ------------------------------------------------------------------ la commande /sibylle, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("sibylle").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", com.mojang.brigadier.arguments.StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"perles", "appeler", "recommencer"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    String quoi = com.mojang.brigadier.arguments.StringArgumentType.getString(context, "quoi");
                    plan().perles.forEach(level::getChunk);
                    level.getChunk(plan().trepied);
                    Sibylles s = of(level);
                    switch (quoi) {
                        case "recommencer" -> {
                            s.revient = 0;
                            s.rallume(level);
                            trepied(level, false);
                            Sibylle la = sibylle(level);
                            if (la != null) la.discard();
                        }
                        case "appeler" -> {
                            for (int i = 0; i < plan().perles.size(); i++) prend(level, i);
                            s.revient = 0;
                            monte(level);
                        }
                        default -> {
                            s.revient = 0;
                            for (int i = 0; i < plan().perles.size(); i++) prend(level, i);
                        }
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    /** Pour les essais et les photos : elle est la, sortie de l'eau s'il le faut. */
    public static Sibylle montre(ServerLevel level) {
        Sibylle s = sibylle(level);
        return s != null ? s : monte(level);
    }

    /** Pour les essais (WorldTest) : tout le rite d'un trait. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        for (List<BlockPos> l : List.of(plan().perles, plan().porte, List.of(plan().trepied, plan().centre, plan().jour))) for (BlockPos p : l) level.getChunk(p);
        StringBuilder mal = new StringBuilder();
        for (BlockPos p : plan().perles) if (!(level.getBlockState(p).getBlock() instanceof Rite r) || !r.perle || !level.getBlockState(p).getValue(Rite.LIT)) mal.append("pas de perle en ").append(p).append(" ").append(level.getBlockState(p)).append(" ; ");
        if (!(level.getBlockState(plan().trepied).getBlock() instanceof Rite r) || r.perle || level.getBlockState(plan().trepied).getValue(Rite.LIT)) mal.append("pas de trepied : ").append(level.getBlockState(plan().trepied)).append(" ; ");
        for (BlockPos p : plan().porte) if (level.getBlockState(p).isAir() && p.getX() < plan().porte.getFirst().getX()) mal.append("un trou dans le passage scelle en ").append(p).append(" ; ");
        if (plan().porte.stream().filter(p -> level.getBlockState(p).getBlock() instanceof Nature.Sculpt).count() < 8) mal.append("le dauphin de pierre n'est pas sur le mur ; ");
        if (!mal.isEmpty()) return mal.toString();
        Sibylles s = of(level);
        for (int tour = 0; tour < 2; tour++) {
            for (int i = 0; i < plan().perles.size(); i++) if (!prend(level, i)) mal.append("la perle ").append(i).append(" ne se prend pas ; ");
            if (prend(level, 0)) mal.append("une perle eteinte se reprend ; ");
            for (int i = 0; i < 400 && !s.ouvert; i++) s.tick(level);
            if (!s.ouvert) mal.append("le dauphin ne s'efface pas ; ");
            for (BlockPos p : plan().porte) if (!level.getBlockState(p).isAir()) mal.append("le passage est encore bouche en ").append(p).append(" ; ");
            Sibylle b = monte(level);
            if (!level.getBlockState(plan().trepied).getValue(Rite.LIT) || b.geste() != Sibylle.EMERGE) mal.append("elle ne vient pas ; ");
            vaincue(level);
            b.discard();
            if (s.revient == 0 || level.getBlockState(plan().trepied).getValue(Rite.LIT)) mal.append("sa chute n'eteint pas le trepied ; ");
            s.revient = 0;
            s.rallume(level);
            for (BlockPos p : plan().perles) if (!level.getBlockState(p).getValue(Rite.LIT)) mal.append("les perles ne reviennent pas ; ");
        }
        return mal.toString();
    }
}
