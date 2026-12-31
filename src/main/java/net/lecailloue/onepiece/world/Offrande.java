package net.lecailloue.onepiece.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.lecailloue.onepiece.ColosseDieu;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ItemParticleOption;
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
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;

/**
 * L'offrande au dieu endormi : de l'or ou des Berrys jetes dans le bassin turquoise, sous son visage. Ses yeux s'ouvrent, l'eau bouillonne, et son colosse en sort (ColosseDieu).
 * Vaincu, il ne revient pas avant un jour. Les endroits viennent de tools/ile11/ruines.py (onepiece_colosse.json).
 */
public final class Offrande extends SavedData {
    private static final String NAME = "onepiece_offrande", REFUSE = "onepiece_refuse";
    private static final int UN_JOUR = 24000, ATTENTE = 50;

    /** Les endroits, dans le monde. yeux : les deux paupieres de la statue ; cote, face : la largeur de ses yeux, et vers ou ils regardent ; bassin : son milieu, au niveau de l'eau. */
    public record Plan(Vec3[] yeux, Vec3 cote, Vec3 face, BlockPos bassin, double rx, double rz, BlockPos arene, double rayon) {}

    private static Plan plan;
    /** Le compte a rebours apres une offrande (-1 : rien). */
    private int monte = -1;
    /** Quand il acceptera de nouveau. */
    private long revient;
    /** Le dernier qui est venu (pour les essais). */
    private ColosseDieu venu;

    static void init() {
        NeoForge.EVENT_BUS.addListener(Offrande::onLevel);
        NeoForge.EVENT_BUS.addListener(Offrande::onClick);
        NeoForge.EVENT_BUS.addListener(Offrande::onCommands);
    }

    private static Vec3 vec(JsonArray a, boolean ici) { return new Vec3(a.get(0).getAsDouble() + (ici ? Town.EX : 0), a.get(1).getAsDouble(), a.get(2).getAsDouble() + (ici ? Town.EZ : 0)); }

    public static Plan plan() {
        if (plan == null) try (var in = Offrande.class.getResourceAsStream("/onepiece_colosse.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonArray y = o.getAsJsonArray("yeux");
            plan = new Plan(new Vec3[] {vec(y.get(0).getAsJsonArray(), true), vec(y.get(1).getAsJsonArray(), true)}, vec(o.getAsJsonArray("cote"), false), vec(o.getAsJsonArray("face"), false),
                    BlockPos.containing(vec(o.getAsJsonArray("bassin"), true)), o.get("rx").getAsDouble(), o.get("rz").getAsDouble(), BlockPos.containing(vec(o.getAsJsonArray("arene"), true)), o.get("rayon").getAsDouble());
        } catch (IOException e) {
            throw new IllegalStateException("onepiece_colosse.json illisible", e);
        }
        return plan;
    }

    private static Offrande of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(Offrande::new, Offrande::load, null), NAME); }

    private static Offrande load(CompoundTag tag, HolderLookup.Provider registries) {
        Offrande o = new Offrande();
        o.revient = tag.getLong("Revient");
        return o;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Revient", revient);
        return tag;
    }

    private static boolean grandLine(Level level) { return level.dimension() == Travel.GRAND_LINE; }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.offrande." + cle, quoi); }

    private static void titre(ServerLevel level, String cle) {
        for (ServerPlayer p : level.players()) if (p.blockPosition().closerThan(plan().bassin, 70)) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 60, 24));
            p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
            p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, ChatFormatting.GOLD)));
        }
    }

    /** Ce que le dieu accepte : de l'or, des Berrys, ou plus precieux encore. */
    public static boolean plait(ItemStack stack) {
        return stack.is(Items.GOLD_INGOT) || stack.is(Items.RAW_GOLD) || stack.is(Items.GOLD_BLOCK) || stack.is(Items.GOLDEN_APPLE) || stack.is(Items.ENCHANTED_GOLDEN_APPLE) || stack.is(Items.DIAMOND) || stack.is(Items.EMERALD)
                || OnePieceMod.BERRYS.stream().anyMatch(b -> stack.is(b.get()));
    }

    // ------------------------------------------------------------------ le bassin

    private static void onLevel(LevelTickEvent.Post event) {
        if (event.getLevel() instanceof ServerLevel level && grandLine(level)) of(level).tick(level);
    }

    private void tick(ServerLevel level) {
        BlockPos b = plan().bassin;
        if (monte >= 0) monte(level);
        else if (level.getGameTime() % 5 == 2 && level.isLoaded(b) && level.hasNearbyAlivePlayer(b.getX(), b.getY(), b.getZ(), 48)) regarde(level, level.getEntitiesOfClass(ItemEntity.class, new AABB(b).inflate(plan().rx, 5, plan().rz)));
    }

    /** Quelque chose flotte-t-il dans le bassin ? */
    private void regarde(ServerLevel level, List<ItemEntity> objets) {
        BlockPos b = plan().bassin;
        for (ItemEntity e : objets) {
            if (!e.isAlive() || !e.isInWater()) continue;
            double dx = (e.getX() - b.getX() - 0.5) / plan().rx, dz = (e.getZ() - b.getZ() - 0.5) / plan().rz;
            if (dx * dx + dz * dz > 1.1) continue;
            String non = !plait(e.getItem()) ? "refus" : level.getDifficulty() == Difficulty.PEACEFUL ? "paisible" : colosse(level) != null ? "deja" : level.getGameTime() < revient ? "dort" : null;
            if (non == null) {
                accepte(level, e);
                return;
            }
            if (e.getTags().contains(REFUSE)) continue;
            e.addTag(REFUSE);
            for (ServerPlayer p : level.players()) if (p.distanceToSqr(e) < 24 * 24) p.displayClientMessage(texte(non).withStyle(ChatFormatting.GOLD), true);
        }
    }

    /** L'offrande coule en brillant : le dieu l'a prise. */
    private void accepte(ServerLevel level, ItemEntity e) {
        ItemStack un = e.getItem().copyWithCount(1);
        level.sendParticles(ParticleTypes.GLOW, e.getX(), e.getY() + 0.3, e.getZ(), 40, 0.3, 0.3, 0.3, 0.3);
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, un), e.getX(), e.getY() + 0.2, e.getZ(), 16, 0.1, 0.1, 0.1, 0.08);
        level.playSound(null, e.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 3, 0.5F);
        level.playSound(null, e.blockPosition(), SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 2, 0.6F);
        ItemStack reste = e.getItem().copy();
        reste.shrink(1);
        if (reste.isEmpty()) e.discard();
        else e.setItem(reste);
        monte = 0;
        titre(level, "accepte");
    }

    /** Ses yeux s'ouvrent, le bassin bouillonne, puis le colosse monte. */
    private void monte(ServerLevel level) {
        BlockPos b = plan().bassin;
        monte++;
        if (monte % 3 == 0) {
            level.sendParticles(ParticleTypes.SPLASH, b.getX() + 0.5, b.getY() + 1, b.getZ() + 0.5, 20 + monte, plan().rx * 0.4, 0.1, plan().rz * 0.4, 0.3);
            level.sendParticles(ParticleTypes.BUBBLE_POP, b.getX() + 0.5, b.getY() + 1, b.getZ() + 0.5, 20 + monte, plan().rx * 0.4, 0.05, plan().rz * 0.4, 0.04);
            for (Vec3 y : plan().yeux) level.sendParticles(ParticleTypes.GLOW, y.x + plan().face.x, y.y + plan().face.y, y.z + plan().face.z, 4, 1.2, 0.3, 0.3, 0.1);
        }
        if (monte % 12 == 1) level.playSound(null, b, SoundEvents.DEEPSLATE_BREAK, SoundSource.BLOCKS, 3, 0.4F);
        if (monte < ATTENTE) return;
        monte = -1;
        if (level.isLoaded(b) && colosse(level) == null) venu = appelle(level);
    }

    /** Ou il sort : au bord du bassin, du cote de la clairiere, la ou l'eau arrive aux chevilles. */
    private static Vec3 sortie(ServerLevel level) {
        Vec3 b = Vec3.atBottomCenterOf(plan().bassin), a = Vec3.atBottomCenterOf(plan().arene), d = a.subtract(b).multiply(1, 0, 1).normalize();
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        Vec3 dernier = b;
        for (double r = 1; r < 14; r += 0.5) {   // on va vers la clairiere tant qu'il y a de l'eau, on garde la ou elle est basse
            Vec3 p = b.add(d.scale(r));
            q.set(BlockPos.containing(p.x, b.y, p.z));
            if (level.getFluidState(q).isEmpty()) break;
            int n = 0;
            while (n++ < 8 && level.getBlockState(q).getCollisionShape(level, q).isEmpty()) q.move(0, -1, 0);
            dernier = new Vec3(p.x, q.getY() + 1, p.z);
            if (b.y - q.getY() <= 2) break;
        }
        return dernier;
    }

    private static ColosseDieu appelle(ServerLevel level) {
        ColosseDieu c = OnePieceMod.COLOSSE.get().create(level);
        Vec3 ici = sortie(level), a = Vec3.atBottomCenterOf(plan().arene);
        c.sort(ici, a, plan().rayon, (float) (Math.atan2(ici.x - a.x, a.z - ici.z) * 180 / Math.PI));
        level.addFreshEntity(c);
        titre(level, "vient");
        return c;
    }

    private static ColosseDieu colosse(ServerLevel level) {
        var l = level.getEntitiesOfClass(ColosseDieu.class, new AABB(plan().arene).inflate(plan().rayon + 30), c -> !c.isRemoved() && c.duDieu);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Il n'y a plus personne : il retourne sous l'eau. */
    public static void dort(ServerLevel level) { level.playSound(null, plan().bassin, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, SoundSource.BLOCKS, 2, 0.5F); }

    /** Il est tombe : le dieu se rendort pour un jour. */
    public static void tombe(ServerLevel level) {
        Offrande o = of(level);
        o.revient = level.getGameTime() + UN_JOUR;
        o.setDirty();
        titre(level, "vaincu");
    }

    /** On touche la statue a main nue : elle laisse deviner ce qu'elle attend. */
    private static void onClick(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() != InteractionHand.MAIN_HAND || !(event.getEntity() instanceof ServerPlayer p) || !grandLine(event.getLevel()) || !event.getItemStack().isEmpty()) return;
        if (!event.getPos().closerThan(plan().bassin, 60) || !event.getLevel().getBlockState(event.getPos()).getBlock().getDescriptionId().contains("arbre_dieu")) return;
        p.displayClientMessage(texte(p.serverLevel().getGameTime() < of(p.serverLevel()).revient ? "dort" : "attend").withStyle(ChatFormatting.GOLD), true);
    }

    // ------------------------------------------------------------------ la commande /colosse, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("colosse").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", com.mojang.brigadier.arguments.StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"appeler", "renvoyer"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    charge(level);
                    Offrande o = of(level);
                    o.revient = 0;
                    o.setDirty();
                    ColosseDieu la = colosse(level);
                    if (com.mojang.brigadier.arguments.StringArgumentType.getString(context, "quoi").equals("renvoyer")) {
                        if (la != null) la.discard();
                    } else if (la == null && o.monte < 0) {
                        o.monte = 0;
                        titre(level, "accepte");
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) {
        for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++) level.getChunk((plan().bassin.getX() >> 4) + i, (plan().bassin.getZ() >> 4) + j);
    }

    /** Pour les essais et les photos : il est la. */
    public static ColosseDieu montre(ServerLevel level) {
        ColosseDieu c = colosse(level);
        return c != null ? c : appelle(level);
    }

    /** Pour les essais (WorldTest) : l'offrande d'un bout a l'autre. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        charge(level);
        StringBuilder mal = new StringBuilder();
        BlockPos b = plan().bassin;
        if (level.getFluidState(b).isEmpty()) mal.append("pas d'eau dans le bassin en ").append(b).append(" ").append(level.getBlockState(b)).append(" ; ");
        for (Vec3 y : plan().yeux) if (level.getBlockState(BlockPos.containing(y.subtract(plan().face.scale(1.5)))).isAir()) mal.append("pas de visage derriere l'oeil ").append(y).append(" ; ");
        Offrande o = of(level);
        ItemEntity e = new ItemEntity(level, b.getX() + 0.5, b.getY() + 0.3, b.getZ() + 0.5, new ItemStack(Items.COBBLESTONE)), or = new ItemEntity(level, b.getX() + 1.5, b.getY() + 0.3, b.getZ() + 0.5, new ItemStack(Items.GOLD_INGOT, 3));
        level.addFreshEntity(e);
        for (int i = 0; i < 4; i++) e.tick();
        o.regarde(level, List.of(e));
        if (o.monte >= 0 || !e.isAlive()) mal.append("un pave lui suffit ; ");
        level.addFreshEntity(or);
        for (int i = 0; i < 4; i++) or.tick();
        o.regarde(level, List.of(e, or));
        if (o.monte < 0 || or.getItem().getCount() != 2) mal.append("il ne prend pas l'or ; ");
        for (int i = 0; i < ATTENTE + 2 && o.monte >= 0; i++) o.tick(level);
        ColosseDieu c = o.venu;
        if (c == null || c.geste() != ColosseDieu.EVEIL) mal.append("il ne vient pas ; ");
        else {
            Vec3 s = sortie(level);
            OnePieceMod.LOGGER.info("[SELFTEST] le colosse sort en {}, l'eau est a {}", s, b.getY());
            if (b.getY() - s.y > 2 || b.getY() - s.y < 0) mal.append("il sort au mauvais endroit : ").append(s).append(" ; ");
            tombe(level);
            c.discard();
            or.getTags().remove(REFUSE);
            o.regarde(level, List.of(or));
            if (o.monte >= 0) mal.append("il revient trop tot ; ");
        }
        e.discard();
        or.discard();
        o.revient = 0;
        return mal.toString();
    }
}
