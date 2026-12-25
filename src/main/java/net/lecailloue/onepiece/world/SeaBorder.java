package net.lecailloue.onepiece.world;

import net.minecraft.world.level.Level;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.fml.util.ObfuscationReflectionHelper;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.LevelEvent;

/**
 * Le bord du monde de Grand Line, comme le joueur l'a trace sur la carte (Chart.EDGE). C'est la barriere bleue du jeu, avec son mur et ses degats au
 * dela, mais en rectangle : celle du jeu est toujours carree. Le serveur et chaque client remplacent la leur quand la dimension se charge.
 */
public final class SeaBorder extends WorldBorder {
    private final VoxelShape wall = Shapes.join(Shapes.INFINITY, Shapes.box(getMinX(), Double.NEGATIVE_INFINITY, getMinZ(), getMaxX(), Double.POSITIVE_INFINITY, getMaxZ()), BooleanOp.ONLY_FIRST);

    static void init() { NeoForge.EVENT_BUS.addListener(SeaBorder::onLoad); }

    private static void onLoad(LevelEvent.Load event) {
        if (event.getLevel() instanceof Level level && level.dimension() == Travel.GRAND_LINE) ObfuscationReflectionHelper.setPrivateValue(Level.class, level, new SeaBorder(), "worldBorder");
    }

    @Override public double getMinX() { return Chart.EDGE[0]; }

    @Override public double getMaxX() { return Chart.EDGE[1]; }

    @Override public double getMinZ() { return Chart.EDGE[2]; }

    @Override public double getMaxZ() { return Chart.EDGE[3]; }

    @Override public VoxelShape getCollisionShape() { return wall; }
}
