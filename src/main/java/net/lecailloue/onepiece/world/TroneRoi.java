package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.lecailloue.onepiece.RoiDechu;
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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * Le trone du vieux chateau, sur l'ile d'automne. L'epee du roi dechu est plantee au milieu de la salle ; sa couronne repose dans la crypte, sous l'estrade (CoussinCouronne). On peut s'asseoir sur le trone d'un clic ; qui le fait
 * avec la couronne sur la tete l'appelle : la cloche sonne, l'armure se recompose autour de l'epee (RoiDechu). S'il n'y a plus personne, l'armure retombe. Vaincu, il ne revient pas avant un jour.
 * Le roi n'est jamais enregistre avec le monde : c'est d'ici qu'il vient. Le coussin est place par tools/ile23/garnit.py ; dans un monde d'avant, il se pose quand on approche.
 */
public final class TroneRoi extends SavedData {
    private static final String NAME = "onepiece_trone_roi", SIEGE = "onepiece_trone";
    private static final int UN_JOUR = 24000, ATTENTE = 50;
    private static final BlockPos COUSSIN = ici(357, 103, -370);
    private static final Direction COTE = Direction.SOUTH;
    /** Le milieu de la salle, la ou se plante l'epee ; lui se tient juste derriere, face au trone. */
    private static final Vec3 CENTRE = new Vec3(Town.AX + 357.5, 103, Town.AZ - 343.5), COUCHE = CENTRE.add(0, 0, 1.3), ASSISE = new Vec3(Town.AX + 357.5, 111.5, Town.AZ - 369.45);
    private static final AABB TRONE = new AABB(Town.AX + 355, 109, Town.AZ - 371, Town.AX + 360, 117, Town.AZ - 368);
    private static final double RAYON = 13;

    private long revient;
    private int vient = -1;
    private final Set<UUID> vus = new HashSet<>();

    private static BlockPos ici(int x, int y, int z) { return new BlockPos(x + Town.AX, y, z + Town.AZ); }

    static void init() {
        NeoForge.EVENT_BUS.addListener(TroneRoi::onLevel);
        NeoForge.EVENT_BUS.addListener(TroneRoi::onClic);
        NeoForge.EVENT_BUS.addListener(TroneRoi::onCommands);
    }

    private static TroneRoi of(ServerLevel level) { return level.getDataStorage().computeIfAbsent(new Factory<>(TroneRoi::new, TroneRoi::load, null), NAME); }

    private static TroneRoi load(CompoundTag tag, HolderLookup.Provider registries) {
        TroneRoi c = new TroneRoi();
        c.revient = tag.getLong("Revient");
        return c;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Revient", revient);
        return tag;
    }

    private static MutableComponent texte(String cle, Object... quoi) { return Component.translatable("onepiecemod.trone." + cle, quoi); }

    private static void titre(ServerPlayer p, String cle, ChatFormatting couleur) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 54, 20));
        p.connection.send(new ClientboundSetSubtitleTextPacket(texte(cle + ".sub").withStyle(ChatFormatting.ITALIC, ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(texte(cle).withStyle(ChatFormatting.BOLD, couleur)));
    }

    private static void titre(ServerLevel level, String cle, ChatFormatting couleur) { for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 50)) titre(p, cle, couleur); }

    // ------------------------------------------------------------------ s'asseoir

    private static void onClic(PlayerInteractEvent.RightClickBlock event) {
        if (event.getLevel().dimension() != Travel.GRAND_LINE || !TRONE.contains(event.getPos().getCenter()) || event.getEntity().isShiftKeyDown() || event.getEntity().isPassenger() || event.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;
        if (event.getItemStack().getItem() instanceof net.minecraft.world.item.BlockItem) return;
        if (event.getLevel() instanceof ServerLevel level) assied(level, event.getEntity());
        event.setCanceled(true);
        event.setCancellationResult(net.minecraft.world.InteractionResult.sidedSuccess(event.getLevel().isClientSide));
    }

    /** On s'assied. Rend vrai si cela l'appelle. */
    private static boolean assied(ServerLevel level, Player player) {
        for (Entity e : sieges(level)) if (e.isVehicle()) return false;
        Entity siege = EntityType.INTERACTION.create(level);
        siege.addTag(SIEGE);
        siege.moveTo(ASSISE.x, ASSISE.y, ASSISE.z, 0, 0);
        level.addFreshEntity(siege);
        player.setYRot(0);
        player.startRiding(siege, true);
        level.playSound(null, BlockPos.containing(ASSISE), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 1, 0.7F);
        TroneRoi c = of(level);
        RoiDechu g = roi(level);
        if (g != null && g.geste() != RoiDechu.DORT || c.vient >= 0) return false;
        boolean couronne = player.getItemBySlot(EquipmentSlot.HEAD).is(OnePieceMod.COURONNE_ROI.get());
        String non = level.getGameTime() < c.revient ? "dort" : !couronne ? "nu" : level.getDifficulty() == Difficulty.PEACEFUL ? "paisible" : null;
        if (non != null) {
            player.displayClientMessage(texte(non).withStyle(non.equals("nu") ? ChatFormatting.GOLD : ChatFormatting.GRAY), false);
            return false;
        }
        c.vient = 0;
        titre(level, "ose", ChatFormatting.DARK_RED);
        return true;
    }

    private static java.util.List<Entity> sieges(ServerLevel level) { return level.getEntities((Entity) null, TRONE.inflate(2), e -> e.getTags().contains(SIEGE)); }

    // ------------------------------------------------------------------ le roi

    private static void onLevel(LevelTickEvent.Post event) { if (event.getLevel() instanceof ServerLevel level && level.dimension() == Travel.GRAND_LINE) of(level).tick(level); }

    private void tick(ServerLevel level) {
        if (level.getGameTime() % 20 == 13) veille(level);
        if (vient < 0) return;
        if (vient % 24 == 0) {
            level.playSound(null, CENTRE.x, CENTRE.y + 8, CENTRE.z, SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 5, 0.5F);
            level.playSound(null, CENTRE.x, CENTRE.y + 8, CENTRE.z, SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 2, 0.5F);
        }
        if (++vient < ATTENTE) return;
        vient = -1;
        if (!level.isPositionEntityTicking(BlockPos.containing(CENTRE))) return;
        RoiDechu g = roi(level);
        if (g == null) g = couche(level);
        if (g.geste() == RoiDechu.DORT) g.arrive(CENTRE, RAYON);
    }

    private void veille(ServerLevel level) {
        for (Entity e : sieges(level)) if (!e.isVehicle()) e.discard();
        boolean pres = false, dessus = false;
        for (ServerPlayer p : level.players()) {
            pres |= p.position().closerThan(CENTRE, 90);
            dessus |= p.position().closerThan(CENTRE, 20);
            if (p.position().closerThan(CENTRE, 60)) coussin(level);
        }
        if (!pres || !level.isPositionEntityTicking(BlockPos.containing(CENTRE))) return;
        RoiDechu g = roi(level);
        if (g == null && level.getGameTime() >= revient && (revient == 0 || !dessus)) g = couche(level);
        if (g == null || g.geste() != RoiDechu.DORT) return;
        for (ServerPlayer p : level.players()) if (p.position().closerThan(CENTRE, 14) && vus.add(p.getUUID())) titre(p, "epee", ChatFormatting.GOLD);
    }

    private RoiDechu couche(ServerLevel level) {
        RoiDechu g = OnePieceMod.ROI_DECHU.get().create(level);
        g.endort(COUCHE, 180);   // le regard vers le trone
        level.addFreshEntity(g);
        return g;
    }

    private static RoiDechu roi(ServerLevel level) {
        var l = level.getEntitiesOfClass(RoiDechu.class, new AABB(CENTRE, CENTRE).inflate(48, 30, 48), g -> !g.isRemoved() && g.duTrone);
        return l.isEmpty() ? null : l.getFirst();
    }

    /** Il ouvre les yeux : son nom s'affiche. */
    public static void nomme(ServerLevel level) { titre(level, "vient", ChatFormatting.RED); }

    /** A la moitie de sa vie. */
    public static void embrase(ServerLevel level) { titre(level, "embrase", ChatFormatting.RED); }

    /** Il n'y a plus personne : l'epee attend de nouveau. */
    public static void rendort(ServerLevel level) { of(level).vus.clear(); }

    public static void tombe(ServerLevel level) {
        TroneRoi c = of(level);
        c.revient = level.getGameTime() + UN_JOUR;
        c.vus.clear();
        c.setDirty();
        titre(level, "vaincu", ChatFormatting.GOLD);
    }

    /** Le coussin et sa couronne, s'ils manquent (les mondes d'avant). */
    private static void coussin(ServerLevel level) {
        if (!level.isLoaded(COUSSIN)) return;
        BlockState s = level.getBlockState(COUSSIN);
        if (s.getBlock() instanceof CoussinCouronne || !s.canBeReplaced() || !level.getBlockState(COUSSIN.below()).isFaceSturdy(level, COUSSIN.below(), Direction.UP)) return;
        level.setBlock(COUSSIN, BuiltInRegistries.BLOCK.get(OnePieceMod.id("coussin_couronne")).defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, COTE), 3);
    }

    // ------------------------------------------------------------------ la commande /roi_dechu, pour essayer

    private static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("roi_dechu").requires(source -> source.hasPermission(2)).then(Commands.argument("quoi", StringArgumentType.word())
                .suggests((context, builder) -> SharedSuggestionProvider.suggest(new String[] {"appeler", "renvoyer", "couronne"}, builder)).executes(context -> {
                    ServerLevel level = context.getSource().getServer().getLevel(Travel.GRAND_LINE);
                    if (level == null) return 0;
                    String quoi = StringArgumentType.getString(context, "quoi");
                    if (quoi.equals("couronne")) {
                        if (context.getSource().getPlayer() != null) context.getSource().getPlayer().getInventory().add(new ItemStack(OnePieceMod.COURONNE_ROI.get()));
                    } else {
                        charge(level);
                        RoiDechu la = roi(level);
                        if (la != null) la.discard();
                        TroneRoi c = of(level);
                        c.revient = 0;
                        c.vient = -1;
                        c.setDirty();
                        la = c.couche(level);
                        if (quoi.equals("appeler")) la.arrive(CENTRE, RAYON);
                    }
                    context.getSource().sendSuccess(() -> texte("commande"), true);
                    return 1;
                })));
    }

    private static void charge(ServerLevel level) { for (int i = -2; i <= 2; i++) for (int j = -3; j <= 2; j++) level.getChunk(((int) CENTRE.x >> 4) + i, ((int) CENTRE.z >> 4) + j); }

    /** Pour les photos : son epee plantee, ou lui. */
    public static RoiDechu montre(ServerLevel level) {
        RoiDechu g = roi(level);
        if (g != null) g.discard();
        return of(level).couche(level);
    }

    /** Pour les essais (WorldTest) : la couronne, le trone, l'eveil, et tout ce qui suit. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level, Player player) {
        charge(level);
        StringBuilder mal = new StringBuilder();
        TroneRoi c = of(level);
        c.revient = 0;
        c.vient = -1;
        BlockState s = level.getBlockState(COUSSIN);
        if (!(s.getBlock() instanceof CoussinCouronne) || s.getValue(HorizontalDirectionalBlock.FACING) != COTE) mal.append("coussin : ").append(s).append(" ; ");
        level.removeBlock(COUSSIN, false);
        coussin(level);
        if (!(level.getBlockState(COUSSIN).getBlock() instanceof CoussinCouronne)) mal.append("le coussin ne se repose pas ; ");
        BlockPos o = BlockPos.containing(CENTRE), siege = BlockPos.containing(ASSISE);
        for (int i = -3; i <= 3; i++) for (int k = -3; k <= 3; k++) for (int y = 0; y < 6; y++) {
            BlockPos q = o.offset(i, y, k);
            if (level.getBlockState(q).getCollisionShape(level, q).isEmpty() ? false : level.getBlockState(q).getCollisionShape(level, q).max(Direction.Axis.Y) > 0.3) mal.append("le milieu : ").append(q).append(" ").append(level.getBlockState(q)).append(" ; ");
        }
        if (level.getBlockState(siege).getCollisionShape(level, siege).isEmpty() || !level.getBlockState(siege.above()).getCollisionShape(level, siege.above()).isEmpty()) mal.append("le trone : ").append(level.getBlockState(siege)).append(" sous ").append(level.getBlockState(siege.above())).append(" ; ");
        RoiDechu la = roi(level);
        if (la != null) la.discard();
        RoiDechu g = c.couche(level);
        if (g.geste() != RoiDechu.DORT || g.hurt(level.damageSources().playerAttack(player), 50)) mal.append("il ne dort pas ; ");
        player.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
        if (assied(level, player)) mal.append("il vient sans sa couronne ; ");
        player.stopRiding();
        for (Entity e : sieges(level)) e.discard();
        player.setItemSlot(EquipmentSlot.HEAD, new ItemStack(OnePieceMod.COURONNE_ROI.get()));
        if (!assied(level, player)) mal.append("couronne, assis, et rien ne vient ; ");
        player.stopRiding();
        for (Entity e : sieges(level)) e.discard();
        player.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
        c.vient = -1;
        g.arrive(CENTRE, RAYON);
        if (g.geste() != RoiDechu.ARRIVE) mal.append("il ne s'eveille pas ; ");
        tombe(level);
        g.discard();
        if (c.revient <= level.getGameTime()) mal.append("vaincu, il revient trop tot ; ");
        c.revient = 0;
        return mal.toString();
    }
}
