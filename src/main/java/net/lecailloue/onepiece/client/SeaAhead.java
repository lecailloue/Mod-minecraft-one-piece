package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.mixin.LevelRendererAccess;
import net.lecailloue.onepiece.mixin.ViewAreaAccess;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ViewArea;
import net.minecraft.client.renderer.chunk.RenderRegionCache;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.util.Mth;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.RenderFrameEvent;

/**
 * Au-dela de vingt-cinq blocs par seconde, le bateau arrive plus vite que le jeu ne dessine : chaque case du monde attend que sa voisine soit prete, et
 * l'on navigue sur du vide. Celui qui est a bord fait donc dessiner lui-meme la mer autour du bateau et devant lui, quelques cases par image, les plus
 * proches d'abord. Sodium dessine le monde a sa facon, bien plus vite : il n'a besoin de rien.
 */
final class SeaAhead {
    /** Une image n'y passe pas plus de quatre millisecondes. */
    private static final long BUDGET = 4_000_000;
    private static final int REACH = 7;
    private static final boolean OTHER = ModList.get().isLoaded("sodium") || ModList.get().isLoaded("embeddium") || ModList.get().isLoaded("rubidium");
    /** Les cases autour d'un point, de la plus proche a la plus lointaine. */
    private static final int[][] ORDER = java.util.stream.IntStream.range(0, (2 * REACH + 1) * (2 * REACH + 1)).mapToObj(i -> new int[]{i % (2 * REACH + 1) - REACH, i / (2 * REACH + 1) - REACH})
            .filter(c -> c[0] * c[0] + c[1] * c[1] <= REACH * REACH + 4).sorted(java.util.Comparator.comparingInt(c -> c[0] * c[0] + c[1] * c[1])).toArray(int[][]::new);

    static void frame(RenderFrameEvent.Pre event) {
        ShipEntity ship = ShipClient.mine();
        Minecraft mc = Minecraft.getInstance();
        if (OTHER || ship == null || mc.level == null || Math.abs(ship.pace()) < 1) return;
        ViewArea area = ((LevelRendererAccess) mc.levelRenderer).onepiecemod$area();
        SectionRenderDispatcher painter = mc.levelRenderer.getSectionRenderDispatcher();
        if (area == null || painter == null) return;
        // le milieu de ce qu'il faut voir est un peu devant l'etrave
        double a = Math.toRadians(ship.getYRot()), ahead = 24 * ship.pace();
        int cx = Mth.floor(ship.getX() - Math.sin(a) * ahead) >> 4, cz = Mth.floor(ship.getZ() + Math.cos(a) * ahead) >> 4, y = Mth.floor(ship.getY() + ship.plan.draft - 0.2) >> 4 << 4;
        RenderRegionCache cache = new RenderRegionCache();
        long until = System.nanoTime() + BUDGET;
        for (int[] cell : ORDER) {
            BlockPos origin = new BlockPos(cx + cell[0] << 4, y, cz + cell[1] << 4);
            if (!mc.level.getChunkSource().hasChunk(origin.getX() >> 4, origin.getZ() >> 4)) continue;
            SectionRenderDispatcher.RenderSection section = ((ViewAreaAccess) area).onepiecemod$section(origin);
            if (section == null || !section.isDirty() || !section.getOrigin().equals(origin) || !section.hasAllNeighbors() || !mc.level.getLightEngine().lightOnInSection(SectionPos.of(origin))) continue;
            painter.rebuildSectionSync(section, cache);
            section.setNotDirty();
            if (System.nanoTime() > until) return;
        }
    }

    private SeaAhead() {}
}
