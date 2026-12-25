package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.network.chat.Component;
import net.minecraft.world.scores.Team;

/** Le nom au-dessus de la tete : le jeu ne le dessine plus quand le corps d'un joueur est remplace, on le remet comme lui. */
final class NamePlate {
    static void draw(AbstractClientPlayer player, PoseStack pose, MultiBufferSource buffers, int light) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || !Minecraft.renderNames() || player == mc.getCameraEntity() || player.isInvisibleTo(mc.player) || player.isVehicle()) return;
        double far = mc.getEntityRenderDispatcher().distanceToSqr(player);
        if (far > (player.isDiscrete() ? 32 * 32 : 64 * 64) || hidden(player, mc.player)) return;
        Component name = player.getDisplayName();
        pose.pushPose();
        pose.translate(0, player.getBbHeight() + 0.5F, 0);
        pose.mulPose(mc.getEntityRenderDispatcher().cameraOrientation());
        pose.scale(0.025F, -0.025F, 0.025F);
        boolean through = !player.isDiscrete();
        int back = (int) (mc.options.getBackgroundOpacity(0.25F) * 255) << 24;
        float x = -mc.font.width(name) / 2F;
        mc.font.drawInBatch(name, x, 0, 0x20FFFFFF, false, pose.last().pose(), buffers, through ? Font.DisplayMode.SEE_THROUGH : Font.DisplayMode.NORMAL, back, light);
        if (through) mc.font.drawInBatch(name, x, 0, -1, false, pose.last().pose(), buffers, Font.DisplayMode.NORMAL, 0, light);
        pose.popPose();
    }

    /** Les regles des equipes sur les noms. */
    private static boolean hidden(AbstractClientPlayer player, AbstractClientPlayer viewer) {
        Team team = player.getTeam(), mine = viewer.getTeam();
        if (team == null) return false;
        return switch (team.getNameTagVisibility()) {
            case ALWAYS -> false;
            case NEVER -> true;
            case HIDE_FOR_OTHER_TEAMS -> mine != null && !team.isAlliedTo(mine);
            case HIDE_FOR_OWN_TEAM -> mine != null && team.isAlliedTo(mine);
        };
    }

    private NamePlate() {}
}
