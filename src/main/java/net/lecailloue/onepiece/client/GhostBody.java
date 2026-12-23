package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.ClientState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.MovementInputUpdateEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;

/** Le mode fantome cote client : le corps a demi transparent, et les murs qui n'arretent plus le joueur local. */
final class GhostBody {
    private static boolean drawing, culling;

    static boolean is(int entityId) { return ClientState.has(entityId, ClientState.GHOST); }

    /** Redessine le joueur avec sa peau, bleutee et transparente, sans rien de ce qu'il porte. Vrai si c'est fait. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    static boolean draw(RenderLivingEvent.Pre<?, ?> event, AbstractClientPlayer player) {
        if (drawing || !is(player.getId()) || player.isInvisible()) return false;
        RenderType skin = RenderType.entityTranslucent(player.getSkin().texture());
        MultiBufferSource buffers = event.getMultiBufferSource();
        MultiBufferSource faint = type -> type == skin ? new Faint(buffers.getBuffer(type)) : Nothing.INSTANCE;
        event.setCanceled(true);
        drawing = true;
        event.getPoseStack().pushPose();
        try {
            event.getPoseStack().translate(0, 0.12 + 0.08 * Mth.sin((player.tickCount + event.getPartialTick()) * 0.12F), 0);
            float yaw = Mth.lerp(event.getPartialTick(), player.yRotO, player.getYRot());
            ((LivingEntityRenderer) event.getRenderer()).render(player, yaw, event.getPartialTick(), event.getPoseStack(), faint, event.getPackedLight());
        } finally {
            event.getPoseStack().popPose();
            drawing = false;
        }
        return true;
    }

    /** Au milieu du tick du joueur, juste avant son deplacement : plus de collisions, et toujours en vol. */
    static void move(MovementInputUpdateEvent event) {
        if (!(event.getEntity() instanceof LocalPlayer player)) return;
        Minecraft mc = Minecraft.getInstance();
        boolean ghost = is(player.getId());
        if (ghost != culling) {
            // vue depuis l'interieur d'un mur : tout est dessine
            culling = ghost;
            mc.smartCull = !ghost;
        }
        if (!ghost) return;
        player.noPhysics = true;
        player.setOnGround(false);
        player.getAbilities().flying = true;
    }

    /** Les couleurs palies d'un corps de fantome. */
    private record Faint(VertexConsumer to) implements VertexConsumer {
        @Override public VertexConsumer addVertex(float x, float y, float z) { to.addVertex(x, y, z); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { to.setColor(150 + r * 85 / 255, 170 + g * 80 / 255, 255, a * 120 / 255); return this; }
        @Override public VertexConsumer setUv(float u, float v) { to.setUv(u, v); return this; }
        @Override public VertexConsumer setUv1(int u, int v) { to.setUv1(u, v); return this; }
        @Override public VertexConsumer setUv2(int u, int v) { to.setUv2(u, v); return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { to.setNormal(x, y, z); return this; }
    }

    /** Ce que porte le fantome ne se voit pas. */
    private enum Nothing implements VertexConsumer {
        INSTANCE;

        @Override public VertexConsumer addVertex(float x, float y, float z) { return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer setUv(float u, float v) { return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { return this; }
    }

    private GhostBody() {}
}
