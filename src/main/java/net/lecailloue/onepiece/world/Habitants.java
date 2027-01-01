package net.lecailloue.onepiece.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.Habitant;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

/**
 * Qui vit ou dans la cite d'Elyshimasi et sur l'ile d'automne. Chaque poste (tools/ile11/postes.py, tools/ile23/vie.py, onepiece_habitants*.json) recoit son habitant la premiere fois qu'un joueur s'en approche ; celui-ci est alors garde avec le monde.
 * S'il meurt, un autre prend sa place un peu plus tard. Les mondes deja commences se peuplent aussi.
 */
public final class Habitants extends SavedData {
    private static final String NAME = "onepiece_habitants";
    private static final int PORTEE = 96, RELEVE = 6000;
    private static final long LA = -1;

    /** cle : le metier et son rang ; ici : ses pieds ; rayon : jusqu'ou il se promene. */
    public record Poste(String cle, int metier, BlockPos ici, int rayon) {}

    private static List<Poste> postes;
    /** cle -> LA : il y est ; sinon l'heure a laquelle il revient. */
    private final Map<String, Long> etat = new HashMap<>();

    static void init() {
        NeoForge.EVENT_BUS.addListener(Habitants::onLevel);
        NeoForge.EVENT_BUS.addListener(Habitants::onCommands);
    }

    public static List<Poste> postes() {
        if (postes == null) {
            List<Poste> l = new ArrayList<>();
            lis(l, "/onepiece_habitants.json", Town.EX, Town.EZ);
            lis(l, "/onepiece_habitants23.json", Town.AX, Town.AZ);
            postes = l;
        }
        return postes;
    }

    /** Les postes d'une ile ; ses coordonnees partent de son milieu. */
    private static void lis(List<Poste> l, String nom, int ox, int oz) {
        try (var in = Habitants.class.getResourceAsStream(nom)) {
            Map<String, Integer> n = new HashMap<>();
            for (var e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                JsonObject o = e.getAsJsonObject();
                String qui = o.get("qui").getAsString();
                l.add(new Poste(qui + "_" + n.merge(qui, 1, Integer::sum), Habitant.rang(qui), new BlockPos(o.get("x").getAsInt() + ox, o.get("y").getAsInt(), o.get("z").getAsInt() + oz), o.get("r").getAsInt()));
            }
        } catch (IOException e) {
            throw new IllegalStateException(nom + " illisible", e);
        }
    }

    private static Habitants of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(Habitants::new, Habitants::load, null), NAME); }

    private static Habitants load(CompoundTag tag, HolderLookup.Provider registries) {
        Habitants h = new Habitants();
        CompoundTag e = tag.getCompound("Postes");
        for (String cle : e.getAllKeys()) h.etat.put(cle, e.getLong(cle));
        return h;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        CompoundTag e = new CompoundTag();
        etat.forEach(e::putLong);
        tag.put("Postes", e);
        return tag;
    }

    private static void onLevel(LevelTickEvent.Post event) {
        if (event.getLevel() instanceof ServerLevel level && level.dimension() == Travel.GRAND_LINE && level.getGameTime() % 20 == 7 && !level.players().isEmpty()) of(level).peuple(level);
    }

    private void peuple(ServerLevel level) {
        int venus = 0;
        for (Poste p : postes()) {
            long quand = etat.getOrDefault(p.cle, 0L);
            if (quand == LA || quand > level.getGameTime()) continue;
            boolean pres = false;
            for (ServerPlayer joueur : level.players()) if (joueur.blockPosition().closerThan(p.ici, PORTEE)) pres = true;
            if (!pres || !level.isPositionEntityTicking(p.ici) || !level.areEntitiesLoaded(ChunkPos.asLong(p.ici))) continue;
            if (vient(level, p) && ++venus >= 8) return;
        }
    }

    private boolean vient(ServerLevel level, Poste p) {
        // le monde a pu etre sauve sans ce registre : s'il est deja la, on ne le double pas
        if (level.getEntitiesOfClass(Habitant.class, new AABB(p.ici).inflate(p.rayon + 30), h -> h.poste().equals(p.cle)).isEmpty()) {
            Habitant h = pose(level, p.metier, Vec3.atBottomCenterOf(p.ici), level.random.nextFloat() * 360);
            if (h == null) return false;
            h.sInstalle(p.metier, p.cle, p.ici, p.rayon);
            level.addFreshEntity(h);
        }
        etat.put(p.cle, LA);
        setDirty();
        return true;
    }

    /** Un habitant debout ici, ou un peu au-dessus si le sol monte ; null si la place est prise. */
    private static Habitant pose(ServerLevel level, int metier, Vec3 ici, float cap) {
        Habitant h = OnePieceMod.HABITANT.get().create(level);
        if (h == null) return null;
        for (double haut : new double[] {0, 0.5, 1, 1.5, 2}) {
            h.moveTo(ici.x, ici.y + haut, ici.z, cap, 0);
            if (!level.noCollision(h)) continue;
            h.yBodyRot = h.yHeadRot = cap;
            h.devient(metier);
            h.finalizeSpawn(level, level.getCurrentDifficultyAt(h.blockPosition()), MobSpawnType.STRUCTURE, null);
            return h;
        }
        h.discard();
        return null;
    }

    /** Il n'est plus la : un autre viendra. */
    public static void libere(ServerLevel level, String cle) {
        if (level.dimension() != Travel.GRAND_LINE) return;
        Habitants h = of(level);
        h.etat.put(cle, level.getGameTime() + RELEVE);
        h.setDirty();
    }

    // ------------------------------------------------------------------ la commande /habitant, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("habitant").requires(source -> source.hasPermission(2)).then(Commands.argument("qui", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(Stream.concat(Stream.of("tous"), Stream.of(Habitant.METIERS)), builder)).executes(context -> {
                    ServerLevel level = context.getSource().getLevel();
                    String qui = StringArgumentType.getString(context, "qui");
                    Vec3 ici = context.getSource().getPosition();
                    float cap = context.getSource().getRotation().y;
                    int m = Habitant.rang(qui), n = 0;
                    if (m < 0 && !qui.equals("tous")) {
                        context.getSource().sendFailure(Component.translatable("onepiecemod.habitant.inconnu"));
                        return 0;
                    }
                    Vec3 devant = Vec3.directionFromRotation(0, cap), droite = Vec3.directionFromRotation(0, cap + 90);
                    for (int i = m < 0 ? 0 : m; i < (m < 0 ? Habitant.METIERS.length : m + 1); i++) {
                        Vec3 la = m < 0 ? ici.add(devant.scale(4 + i / 9 * 2.6)).add(droite.scale((i % 9 - 4) * 2.2)) : ici.add(devant.scale(2.5));
                        Habitant h = pose(level, i, la, cap + 180);
                        if (h == null) continue;
                        h.sInstalle(i, "", h.blockPosition(), m < 0 ? 2 : 10);
                        level.addFreshEntity(h);
                        n++;
                    }
                    return n;
                })));
    }

    /** Pour les photos : le poste de celui-ci, ou null. */
    public static Poste poste(String cle) { return postes().stream().filter(p -> p.cle.equals(cle)).findFirst().orElse(null); }

    /** Pour les essais (WorldTest) : chaque poste a son sol et sa place, et l'habitant garde son metier d'une partie a l'autre. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        java.util.Set<Integer> vus = new java.util.HashSet<>();
        for (Poste p : postes()) {
            level.getChunk(p.ici);
            if (p.metier < 0) {
                mal.append(p.cle).append(" : metier inconnu ; ");
                continue;
            }
            vus.add(p.metier);
            Habitant h = pose(level, p.metier, Vec3.atBottomCenterOf(p.ici), 0);
            if (h == null) {
                mal.append(p.cle).append(" : pas de place en ").append(p.ici).append(" ").append(level.getBlockState(p.ici)).append(" ; ");
                continue;
            }
            if (level.noCollision(h, h.getBoundingBox().move(0, -1.6, 0))) mal.append(p.cle).append(" : rien sous ses pieds en ").append(p.ici).append(" ; ");
            h.sInstalle(p.metier, p.cle, p.ici, p.rayon);
            CompoundTag tag = new CompoundTag();
            h.addAdditionalSaveData(tag);
            Habitant autre = OnePieceMod.HABITANT.get().create(level);
            autre.readAdditionalSaveData(tag);
            if (autre.metier() != p.metier || !autre.poste().equals(p.cle) || !autre.hasRestriction() || !autre.getRestrictCenter().equals(p.ici)) mal.append(p.cle).append(" : il oublie qui il est ; ");
        }
        if (vus.size() != Habitant.METIERS.length) mal.append(vus.size()).append(" metiers dans la ville ; ");
        return mal.toString();
    }

    private Habitants() {}
}
