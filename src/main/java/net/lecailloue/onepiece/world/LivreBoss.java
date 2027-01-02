package net.lecailloue.onepiece.world;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

import java.util.List;
import java.util.function.Supplier;

/**
 * Le livre des boss : comment appeler chacun d'eux, pas a pas. Il n'existe qu'en creatif : ni recette, ni butin. Chaque etape sait mener la ou elle se passe (commande /livre_boss, que lancent les pastilles du livre).
 * Les textes : onepiecemod.livre.* (tools/aventure.py) ; le dessin : client/LivreBossScreen.
 */
public final class LivreBoss extends Item {
    /** Les endroits d'une etape : un lieu de /ile, ou "E:x,y,z" (Elyshimasi) et "A:x,y,z" (l'ile d'Automne). */
    public record Etape(String... ou) {}

    /** ile : la clef de son nom ; taille : sa hauteur dessinee, en blocs ; appel : les commandes qui l'appellent, separees par des points-virgules. */
    public record Boss(String id, Supplier<? extends EntityType<? extends LivingEntity>> qui, String ile, int vie, float taille, List<Etape> etapes, List<Supplier<? extends Item>> butin, String appel) {}

    private static final String ELY = "onepiecemod.livre.elyshimasi", AUTOMNE = "biome.onepiecemod.automne";

    public static final List<Boss> TOUS = List.of(
            new Boss("gardien", OnePieceMod.GARDIEN, ELY, 360, 7.0F, List.of(new Etape("cite_eteinte"),
                    new Etape("E:-62,114,-378", "E:-55,110,-427", "E:-36,110,-418", "E:-56,114,-450", "E:-83,110,-438", "E:-72,110,-416", "E:-34,114,-451"), new Etape("porte_roi"), new Etape("chambre_roi")),
                    List.of(OnePieceMod.TRIDENT_GARDIEN), "roi recommencer;roi feux"),
            new Boss("sibylle", OnePieceMod.SIBYLLE, ELY, 420, 7.4F, List.of(new Etape("sanctuaire"), new Etape("E:-412,16,710", "E:-414,16,726", "E:-394,16,710", "E:-396,16,726"), new Etape(), new Etape("crypte")),
                    List.of(OnePieceMod.ORBE_SIBYLLE), "sibylle appeler"),
            new Boss("colosse", OnePieceMod.COLOSSE, ELY, 480, 8.4F, List.of(new Etape("dieu"), new Etape(), new Etape()), List.of(OnePieceMod.GANTELET), "colosse appeler"),
            new Boss("pegase", OnePieceMod.PEGASE, ELY, 540, 4.2F, List.of(new Etape("parvis"), new Etape("E:-47,142,-254", "E:-47,142,-232", "E:-21,142,-254", "E:-21,142,-232"), new Etape()), List.of(OnePieceMod.LAME_PEGASE), "pegase appeler"),
            new Boss("geolier", OnePieceMod.GEOLIER, AUTOMNE, 600, 5.6F, List.of(new Etape("prison"), new Etape("A:-304,86,-150", "A:-293,79,-176", "A:-339,72,-186"), new Etape("prison_arene")), List.of(OnePieceMod.BOULET_GEOLIER), "geolier appeler"),
            new Boss("mine", OnePieceMod.COLOSSE_MINE, AUTOMNE, 700, 8.6F, List.of(new Etape("mine_or"), new Etape("A:-240,58,-290", "A:-396,37,-336", "A:-346,18,-344"), new Etape("mine_caverne")), List.of(OnePieceMod.PIOCHE_COLOSSE), "colosse_mine eveiller"),
            new Boss("roi", OnePieceMod.ROI_DECHU, AUTOMNE, 650, 5.4F, List.of(new Etape("chateau_crypte"), new Etape(), new Etape("chateau_trone")), List.of(OnePieceMod.EPEE_ROI), "roi_dechu appeler"),
            new Boss("arbre", OnePieceMod.VIEIL_ARBRE, AUTOMNE, 800, 10F, List.of(new Etape("arbre_nid"), new Etape("arbre_creux")), List.of(OnePieceMod.BATON_ARBRE), "vieil_arbre appeler"),
            new Boss("dragon", OnePieceMod.STORM_DRAGON, "biome.onepiecemod.foudre", 500, 5.8F, List.of(new Etape("9.1"), new Etape()), List.of(OnePieceMod.AZURE_SCALE, OnePieceMod.STORM_HEART), ""),
            new Boss("golem", OnePieceMod.BISCUIT_GOLEM, "biome.onepiecemod.bonbons", 300, 6F, List.of(new Etape("5.1"), new Etape()), List.of(net.lecailloue.onepiece.BiscuitGear.FRAGMENT, net.lecailloue.onepiece.BiscuitGear.GOLEM_BLADE), ""));

    public LivreBoss(Properties properties) { super(properties); }

    static void init() { NeoForge.EVENT_BUS.addListener(LivreBoss::onCommands); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (level.isClientSide) net.lecailloue.onepiece.client.LivreBossScreen.ouvre(0);
        return InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide);
    }

    @Override public boolean isFoil(ItemStack stack) { return true; }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) { lines.add(Component.translatable("onepiecemod.livre.tooltip").withStyle(net.minecraft.ChatFormatting.GRAY)); }

    // ------------------------------------------------------------------ y aller, l'appeler

    private static void onCommands(RegisterCommandsEvent event) {
        var boss = IntegerArgumentType.integer(0, TOUS.size() - 1);
        event.getDispatcher().register(Commands.literal("livre_boss").requires(s -> s.hasPermission(2) || s.getEntity() instanceof Player p && p.isCreative())
                .then(Commands.literal("va").then(Commands.argument("boss", boss).then(Commands.argument("etape", IntegerArgumentType.integer(0, 9)).then(Commands.argument("lieu", IntegerArgumentType.integer(0, 9)).executes(c -> {
                    Boss b = TOUS.get(IntegerArgumentType.getInteger(c, "boss"));
                    int e = IntegerArgumentType.getInteger(c, "etape"), n = IntegerArgumentType.getInteger(c, "lieu");
                    return e < b.etapes.size() && n < b.etapes.get(e).ou.length && va(c.getSource().getPlayerOrException(), b.etapes.get(e).ou[n]) ? 1 : 0;
                })))))
                .then(Commands.literal("appeler").then(Commands.argument("boss", boss).executes(c -> appelle(c.getSource(), TOUS.get(IntegerArgumentType.getInteger(c, "boss")))))));
    }

    /** On va la ou l'appel se termine, et on l'appelle. Le dragon et le golem viennent d'eux-memes : il suffit que leurs trois jours de repos soient finis. */
    private static int appelle(CommandSourceStack source, Boss b) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        String ou = null;
        for (Etape e : b.etapes) if (e.ou.length == 1) ou = e.ou[0];
        if (ou == null || !va(player, ou)) return 0;
        if (b.appel.isEmpty()) StormLair.pret(player.server.getLevel(Travel.GRAND_LINE));
        else for (String c : b.appel.split(";")) player.server.getCommands().performPrefixedCommand(player.createCommandSourceStack().withPermission(2).withSuppressedOutput(), c);
        return 1;
    }

    private static boolean va(ServerPlayer player, String ou) {
        if (ou.charAt(1) != ':') return Travel.va(player, ou);
        ServerLevel level = player.server.getLevel(Travel.GRAND_LINE);
        if (level == null) return false;
        BlockPos but = place(ou), la = debout(level, but);
        if (la == null) return false;
        Vec3 oeil = Vec3.atBottomCenterOf(la).add(0, 1.62, 0), d = Vec3.atCenterOf(but).subtract(oeil);
        player.stopRiding();
        player.teleportTo(level, la.getX() + 0.5, la.getY(), la.getZ() + 0.5, (float) Math.toDegrees(Math.atan2(-d.x, d.z)), (float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())));
        return true;
    }

    private static BlockPos place(String ou) {
        String[] q = ou.substring(2).split(",");
        boolean ely = ou.charAt(0) == 'E';
        return new BlockPos(Integer.parseInt(q[0]) + (ely ? Town.EX : Town.AX), Integer.parseInt(q[1]), Integer.parseInt(q[2]) + (ely ? Town.EZ : Town.AZ));
    }

    /** Ou se tenir, tout pres de la : deux cases libres sur un sol, et rien entre les yeux et le but. */
    private static BlockPos debout(ServerLevel level, BlockPos but) {
        BlockPos mieux = null;
        double note = 1e9;
        for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) {
            level.getChunk(but.getX() + x >> 4, but.getZ() + z >> 4);
            for (int y = 2; y >= -11; y--) {
                BlockPos p = but.offset(x, y, z);
                if (x == 0 && z == 0 || !level.getBlockState(p).getCollisionShape(level, p).isEmpty() || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty() || level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty()) continue;
                double d = Math.abs(Math.hypot(x, z) - 2) + 0.3 * Math.abs(y) + (level.getFluidState(p).isEmpty() ? 0 : 3);
                if (d >= note) continue;
                Vec3 o = Vec3.atBottomCenterOf(p).add(0, 1.62, 0);
                var vu = level.clip(new net.minecraft.world.level.ClipContext(o, Vec3.atCenterOf(but), net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, net.minecraft.world.phys.shapes.CollisionContext.empty()));
                if (vu.getType() != net.minecraft.world.phys.HitResult.Type.MISS && vu.getBlockPos().distManhattan(but) > 1) d += 4;
                if (d >= note) continue;
                note = d;
                mieux = p;
            }
        }
        return mieux;
    }

    /** Pour les essais (WorldTest) : chaque endroit du livre existe, et l'on peut s'y tenir. Rend ce qui ne va pas, ou "". */
    static String essai(ServerLevel level) {
        StringBuilder mal = new StringBuilder();
        for (Boss b : TOUS) for (Etape e : b.etapes) for (String ou : e.ou) {
            if (ou.charAt(1) != ':') {
                if (!Travel.existe(ou)) mal.append(b.id).append(" : pas de lieu ").append(ou).append(" ; ");
            } else {
                BlockPos but = place(ou), la = debout(level, but);
                if (la == null) mal.append(b.id).append(" : nulle part ou se tenir pres de ").append(ou).append(" ; ");
                else if (level.getBlockState(but).isAir()) mal.append(b.id).append(" : rien en ").append(ou).append(" ; ");
                else OnePieceMod.LOGGER.info("[SELFTEST] livre : {} {} {} -> {}", b.id, ou, level.getBlockState(but), la);
            }
        }
        return mal.toString();
    }
}
