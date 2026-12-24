package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.LightLayer;

import java.lang.reflect.Method;

/**
 * La lumiere propre des modeles. Sans shader, une face qui brille est dessinee en pleine lumiere. Avec un shader, cette facon de dessiner est
 * prise pour une lampe : le halo devient tout blanc. Les faces pleines sont alors eclairees comme pres d'une torche, et les voiles
 * gardent leur lumiere, mais avec des couleurs retenues : c'est le shader qui fait le reste.
 */
final class Glow {
    /** Iris et Oculus ont la meme porte d'entree ; "null" si aucun n'est installe. */
    private static Object iris;
    private static Method inUse, shadowPass;
    private static boolean searched, shaders;
    private static long asked = Long.MIN_VALUE;
    private static int near = LightTexture.FULL_BRIGHT;
    /** Pour l'essai en images : comme s'il y avait un shader, ou comme s'il n'y en avait pas. */
    static Boolean forced;

    /** Un shader est-il allume en ce moment ? Demande deux fois par seconde, il peut changer en jeu. */
    static boolean shaders() {
        if (forced != null) return forced;
        long now = System.nanoTime() / 500_000_000L;
        if (now != asked) {
            asked = now;
            shaders = Boolean.getBoolean("onepiecemod.shaders") || ask(inUse());
            near = near();
        }
        return shaders;
    }

    private static Method inUse() {
        if (!searched) {
            searched = true;
            try {
                Class<?> api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                iris = api.getMethod("getInstance").invoke(null);
                inUse = api.getMethod("isShaderPackInUse");
                shadowPass = api.getMethod("isRenderingShadowPass");
            } catch (ReflectiveOperationException | LinkageError absent) {
                iris = null;
            }
        }
        return inUse;
    }

    private static boolean ask(Method question) {
        if (iris == null || question == null) return false;
        try {
            return (Boolean) question.invoke(iris);
        } catch (ReflectiveOperationException e) {
            return false;
        }
    }

    /** Le shader dessine les ombres : les voiles et les halos n'en font pas. */
    static boolean shadow() { return shaders() && ask(shadowPass); }

    /** Eclaire comme par une torche, sous le ciel qu'il fait autour du joueur. */
    private static int near() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.getCameraEntity() == null) return LightTexture.pack(12, 12);
        return LightTexture.pack(12, mc.level.getBrightness(LightLayer.SKY, BlockPos.containing(mc.getCameraEntity().getEyePosition())));
    }

    /** La lumiere d'une face qui brille d'elle-meme. */
    static int light() { return shaders() ? near : LightTexture.FULL_BRIGHT; }

    /** La pleine lumiere demandee par un dessin devient, avec un shader, une lumiere raisonnable. */
    static int tame(int light) { return light == LightTexture.FULL_BRIGHT ? light() : light; }

    /** Un blanc un peu retenu : au soleil d'un shader, le blanc pur deborde. */
    static int tint() { return shaders() ? 205 : 255; }

    /** Ce qui reste de la couleur d'un voile quand un shader est allume : il la multiplie fort, a pleine couleur tout devient blanc. */
    static float strength = 0.45F;

    /** Ou dessiner les parties a demi transparentes, qui eclairent d'elles-memes. */
    static VertexConsumer veil(MultiBufferSource buffers, ResourceLocation texture) { return veil(buffers.getBuffer(RenderType.entityTranslucentEmissive(texture))); }

    static VertexConsumer veil(VertexConsumer consumer) { return shaders() ? new Dim(consumer, strength) : consumer; }

    /** Le meme dessin, aux couleurs retenues. */
    private record Dim(VertexConsumer to, float part) implements VertexConsumer {
        @Override
        public VertexConsumer addVertex(float x, float y, float z) {
            to.addVertex(x, y, z);
            return this;
        }

        @Override
        public VertexConsumer setColor(int red, int green, int blue, int alpha) {
            to.setColor((int) (red * part), (int) (green * part), (int) (blue * part), alpha);
            return this;
        }

        @Override
        public VertexConsumer setUv(float u, float v) {
            to.setUv(u, v);
            return this;
        }

        @Override
        public VertexConsumer setUv1(int u, int v) {
            to.setUv1(u, v);
            return this;
        }

        @Override
        public VertexConsumer setUv2(int u, int v) {
            to.setUv2(u, v);
            return this;
        }

        @Override
        public VertexConsumer setNormal(float x, float y, float z) {
            to.setNormal(x, y, z);
            return this;
        }
    }

    private Glow() {}
}
