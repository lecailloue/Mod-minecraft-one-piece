package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.HommePegase;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/**
 * Le parvis du vent, devant le bastion de la falaise : quatre mosaiques y racontent le pegase blanc que le feu vert a vaincu. Quand ses quatre braseros brulent, il redescend (HommePegase).
 * Vaincu, il ne revient pas avant un jour ; s'il ne reste personne, les braseros s'eteignent. Les endroits viennent de tools/ile11/ruines.py (onepiece_pegase.json).
 */
public final class Parvis extends SavedData {
    private static final String NAME = "onepiece_parvis";
    private static final int UN_JOUR = 24000, ATTENTE = 70;

    /** centre : le milieu du sol, la ou il se pose ; feux : les quatre braseros. */
    public record Plan(BlockPos centre, double rayon, BlockPos[] feux) {}

    private static Plan plan;
    /** Le compte a rebours quand les quatre feux brulent (-1 : rien), et celui qui les eteint. */
    private int vient = -1, eteint = -1;
    private long revient;
    /** Le dernier qui est venu (pour les essais). */
    private HommePegase venu;

    static void init() {
        NeoForge.EVENT_BUS.addListener(Parvis::onLevel);
        NeoForge.EVENT_BUS.addListener(Parvis::onCommands);
    }

    private static BlockPos ici(JsonArray a) { return new BlockPos(a.get(0).getAsInt() + Town.EX, a.get(1).getAsInt(), a.get(2).getAsInt() + Town.EZ); }

    public static Plan plan() {
        if (plan == null) try (var in = Parvis.class.getResourceAsStream("/onepiece_pegase.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonArray f = o.getAsJsonArray("feux");
            BlockPos[] feux = new BlockPos[f.size()];
            for (int i = 0; i < feux.length; i++) feux[i] = ici(f.get(i).getAsJsonArray());
            plan = new Plan(ici(o.getAsJsonArray("centre")), o.get("rayon").getAsDouble(), feux);
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_pegase.json illisible", e);
        }
        return plan;
    }

    private static Parvis of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(Parvis::new, Parvis::load, null), NAME); }

    private static Parvis load(CompoundTag tag, HolderLookup.Provider registries) {
        Parvis p = new Parvis();
        p.revient = tag.getLong("Revient");
        return p;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Revient", revient);
        return tag;
    }

    private static boolean grandLine(Level level) { return level.dimension() == Travel.GRAND_LINE; }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.parvis." + cle, quoi); }

    private static void titre(ServerLevel level, String cle) {
        for (ServerPlayer p : level.players()) if (p.blockPosition().closerThan(plan().centre, 60)) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 56, 22));
            p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
            p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, ChatFormatting.GREEN)));
        }
    }

    // ------------------------------------------------------------------ les braseros

    private static boolean duParvis(BlockPos pos) {
        for (BlockPos f : plan().feux) if (f.equals(pos)) return true;
        return false;
    }

    private static int allumes(ServerLevel level) {
        int n = 0;
        for (BlockPos f : plan().feux) if (brule(level.getBlockState(f))) n++;
        return n;
    }

    /** Ce brasero porte-t-il sa flamme verte ? (aussi pour client/PegaseRenderer) */
    public static boolean brule(BlockState state) { return state.getBlock() instanceof Feu feu && feu.vent && state.getValue(Feu.LIT); }

    private static void feu(ServerLevel level, BlockPos pos, boolean lit) {
        BlockState s = level.getBlockState(pos);
        if (!(s.getBlock() instanceof Feu feu) || !feu.vent || s.getValue(Feu.LIT) == lit) return;
        level.setBlock(pos, s.setValue(Feu.LIT, lit), 3);
        double x = pos.getX() + 0.5, y = pos.getY() + 1.6, z = pos.getZ() + 0.5;
        level.sendParticles(lit ? ParticleTypes.GLOW : ParticleTypes.LARGE_SMOKE, x, y, z, lit ? 50 : 14, 0.3, 0.4, 0.3, lit ? 0.2 : 0.02);
        level.playSound(null, pos, lit ? SoundEvents.FIRECHARGE_USE : SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, lit ? 1.6F : 0.8F, lit ? 0.6F : 0.8F);
    }

    private static void eteint(ServerLevel level) { for (BlockPos f : plan().feux) feu(level, f, false); }

    /** Ce que dit un brasero eteint quand on le touche. */
    static MutableComponent attend(ServerLevel level) { return level.getGameTime() < of(level).revient ? texte("dort") : texte("attend", allumes(level), plan().feux.length); }

    /** On porte une flamme a ce brasero (Feu). */
    static void allume(ServerLevel level, BlockPos pos, Player player) {
        if (!grandLine(level) || !duParvis(pos)) {
            feu(level, pos, true);
            return;
        }
        Parvis ici = of(level);
        String non = level.getDifficulty() == Difficulty.PEACEFUL ? "paisible" : level.getGameTime() < ici.revient ? "dort" : null;
        if (non != null) {
            level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 1, 0.7F);
            level.sendParticles(ParticleTypes.LARGE_SMOKE, pos.getX() + 0.5, pos.getY() + 1.4, pos.getZ() + 0.5, 12, 0.2, 0.2, 0.2, 0.02);
            if (player != null) player.displayClientMessage(texte(non).withStyle(ChatFormatting.GREEN), true);
            return;
        }
        feu(level, pos, true);
        ici.eteint = -1;
        int n = allumes(level);
        if (n < plan().feux.length) {
            for (ServerPlayer p : level.players()) if (p.blockPosition().closerThan(plan().centre, 40)) p.displayClientMessage(texte("allume", n, plan().feux.length).withStyle(ChatFormatting.GREEN), true);
        } else if (pegase(level) == null && ici.vient < 0) {
            ici.vient = 0;
            titre(level, "appelle");
        }
    }

    // ------------------------------------------------------------------ il descend

    private static void onLevel(LevelTickEvent.Post event) {
        if (event.getLevel() instanceof ServerLevel level && grandLine(level)) of(level).tick(level);
    }

    private void tick(ServerLevel level) {
        if (eteint >= 0 && --eteint < 0) eteint(level);
        if (vient < 0) return;
        BlockPos c = plan().centre;
        vient++;
        // le vent tourne au-dessus du parvis ; les quatre flammes s'etirent vers le milieu
        for (int i = 0; i < 6; i++) {
            double a = vient * 0.16 + i * Math.PI / 3, r = plan().rayon * (1 - vient / (double) ATTENTE * 0.8), y = c.getY() + 1 + i * 0.5 + vient * 0.12;
            level.sendParticles(ParticleTypes.CLOUD, c.getX() + 0.5 + Math.cos(a) * r, y, c.getZ() + 0.5 + Math.sin(a) * r, 0, -Math.sin(a) * 0.5, 0.08, Math.cos(a) * 0.5, 1);
            level.sendParticles(ParticleTypes.GLOW, c.getX() + 0.5 + Math.cos(a + 0.4) * r, y + 0.6, c.getZ() + 0.5 + Math.sin(a + 0.4) * r, 1, 0.1, 0.1, 0.1, 0.02);
        }
        if (vient % 2 == 0) for (BlockPos f : plan().feux) {
            Vec3 d = Vec3.atCenterOf(c).add(0, 9, 0).subtract(Vec3.atCenterOf(f).add(0, 1.6, 0)).scale(0.05);
            level.sendParticles(ParticleTypes.GLOW, f.getX() + 0.5, f.getY() + 2, f.getZ() + 0.5, 0, d.x, d.y, d.z, 1);
        }
        if (vient % 16 == 1) level.playSound(null, c, SoundEvents.ELYTRA_FLYING, SoundSource.HOSTILE, 0.5F, 0.6F + vient * 0.01F);
        if (vient % 24 == 1) level.playSound(null, c, SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 2, 0.6F);
        if (vient < ATTENTE) return;
        vient = -1;
        if (level.isLoaded(c) && pegase(level) == null) venu = appelle(level);
    }

    private static HommePegase appelle(ServerLevel level) {
        HommePegase p = OnePieceMod.PEGASE.get().create(level);
        for (BlockPos f : plan().feux) feu(level, f, true);
        p.arrive(Vec3.atBottomCenterOf(plan().centre), plan().rayon, 180);   // face au bastion, d'ou l'on vient
        level.addFreshEntity(p);
        titre(level, "vient");
        return p;
    }

    private static HommePegase pegase(ServerLevel level) {
        var l = level.getEntitiesOfClass(HommePegase.class, new AABB(plan().centre).inflate(plan().rayon + 40), p -> !p.isRemoved() && p.duParvis);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Il change de forme : 1, l'hybride ; 2, le pegase. */
    public static void forme(ServerLevel level, int forme) { titre(level, forme == HommePegase.HYBRIDE ? "hybride" : "complet"); }

    /** Il n'y a plus personne : les braseros meurent, on peut les rallumer aussitot. */
    public static void dort(ServerLevel level) {
        eteint(level);
        level.playSound(null, plan().centre, SoundEvents.PHANTOM_FLAP, SoundSource.HOSTILE, 2, 0.6F);
    }

    /** Vaincu : le feu vert le quitte, puis quitte les braseros. */
    public static void tombe(ServerLevel level) {
        Parvis p = of(level);
        p.revient = level.getGameTime() + UN_JOUR;
        p.eteint = 130;
        p.setDirty();
        titre(level, "vaincu");
    }

    // ------------------------------------------------------------------ la commande /pegase, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("pegase").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"appeler", "renvoyer"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    charge(level);
                    Parvis ici = of(level);
                    ici.revient = 0;
                    ici.setDirty();
                    HommePegase la = pegase(level);
                    if (StringArgumentType.getString(context, "quoi").equals("renvoyer")) {
                        if (la != null) la.discard();
                        ici.vient = -1;
                        eteint(level);
                    } else if (la == null && ici.vient < 0) {
                        ici.eteint = -1;
                        for (BlockPos f : plan().feux) feu(level, f, true);
                        ici.vient = 0;
                        titre(level, "appelle");
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) {
        for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) level.getChunk((plan().centre.getX() >> 4) + i, (plan().centre.getZ() >> 4) + j);
    }

    /** Pour les essais et les photos : il est la. */
    public static HommePegase montre(ServerLevel level) {
        HommePegase p = pegase(level);
        return p != null ? p : appelle(level);
    }

    /** Pour les essais (WorldTest) : les quatre feux, du premier a sa venue. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        charge(level);
        StringBuilder mal = new StringBuilder();
        BlockPos c = plan().centre;
        Parvis ici = of(level);
        ici.revient = 0;
        if (plan().feux.length != 4) mal.append(plan().feux.length).append(" braseros ; ");
        for (BlockPos f : plan().feux) if (!(level.getBlockState(f).getBlock() instanceof Feu feu) || !feu.vent) mal.append("pas de brasero en ").append(f).append(" ").append(level.getBlockState(f)).append(" ; ");
        for (int i = -3; i <= 3; i++) for (int k = -3; k <= 3; k++) {
            BlockPos q = c.offset(i, 0, k);
            if (level.getBlockState(q.below()).getCollisionShape(level, q.below()).isEmpty()) mal.append("pas de sol en ").append(q.below()).append(" ; ");
            for (int y = 0; y < 6; y++) if (!level.getBlockState(q.above(y)).getCollisionShape(level, q.above(y)).isEmpty()) mal.append("le milieu est encombre en ").append(q.above(y)).append(" ").append(level.getBlockState(q.above(y))).append(" ; ");
        }
        for (int i = 0; i < plan().feux.length; i++) {
            if (ici.vient >= 0) mal.append("il vient avec ").append(i).append(" feux ; ");
            allume(level, plan().feux[i], null);
            if (allumes(level) != i + 1) mal.append("le feu ").append(i).append(" ne prend pas ; ");
        }
        if (ici.vient < 0) mal.append("quatre feux et rien ne vient ; ");
        for (int i = 0; i < ATTENTE + 2 && ici.vient >= 0; i++) ici.tick(level);
        HommePegase p = ici.venu;
        if (p == null || p.geste() != HommePegase.ARRIVE) mal.append("il ne vient pas ; ");
        else {
            tombe(level);
            p.discard();
            for (int i = 0; i < 132; i++) ici.tick(level);
            if (allumes(level) != 0) mal.append("les feux ne meurent pas ; ");
            allume(level, plan().feux[0], null);
            if (allumes(level) != 0) mal.append("ils se rallument trop tot ; ");
        }
        ici.revient = 0;
        ici.vient = -1;
        eteint(level);
        return mal.toString();
    }
}
