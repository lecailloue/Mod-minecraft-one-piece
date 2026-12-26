package net.lecailloue.onepiece.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.LightLayer;

import java.lang.reflect.Method;

/**
 * La lumiere propre des modeles. Sans shader, une face qui brille est dessinee en pleine lumiere. Avec un shader, cette facon de dessiner est
 * prise pour une lampe : le halo devient tout blanc. On passe alors par un dessin transparent ordinaire, eclaire comme pres d'une torche,
 * et c'est le shader qui fait le reste.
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
    /** La force de la torche, et le blanc des faces qui brillent. */
    private static final int TORCH = 14, WHITE = 230;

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

    private static Object captured;
    private static Method naming, named;

    /**
     * Iris inscrit sur chaque sommet le numero de la creature dessinee, et certains shaders retirent leur ombre a celles qu'ils ne connaissent pas au bout
     * de quelques pas : la coque d'un bateau laisserait passer le soleil. Le temps de la dessiner, on lui retire son numero ; rend l'ancien pour "rename".
     */
    static Object unname() {
        if (!shaders() || iris == null) return null;
        try {
            if (captured == null) {
                Class<?> state = Class.forName("net.irisshaders.iris.uniforms.CapturedRenderingState");
                naming = state.getMethod("setCurrentEntity", int.class);
                named = state.getMethod("getCurrentRenderedEntity");
                captured = state.getField("INSTANCE").get(null);
            }
            Object before = named.invoke(captured);
            naming.invoke(captured, 0);
            return before;
        } catch (ReflectiveOperationException | LinkageError other) {
            return null;
        }
    }

    static void rename(Object before) {
        if (before == null) return;
        try {
            naming.invoke(captured, before);
        } catch (ReflectiveOperationException ignored) {
        }
    }

    /** Eclaire comme par une torche, sous le ciel qu'il fait autour du joueur. */
    private static int near() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.getCameraEntity() == null) return LightTexture.pack(TORCH, 12);
        return LightTexture.pack(TORCH, mc.level.getBrightness(LightLayer.SKY, BlockPos.containing(mc.getCameraEntity().getEyePosition())));
    }

    /** La lumiere d'une face qui brille d'elle-meme. */
    static int light() { return shaders() ? near : LightTexture.FULL_BRIGHT; }

    /** La pleine lumiere demandee par un dessin devient, avec un shader, une lumiere raisonnable. */
    static int tame(int light) { return light == LightTexture.FULL_BRIGHT ? light() : light; }

    /** Un blanc un peu retenu : au soleil d'un shader, le blanc pur deborde. */
    static int tint() { return shaders() ? WHITE : 255; }

    /** Les parties a demi transparentes. */
    static RenderType veil(ResourceLocation texture) { return shaders() ? RenderType.entityTranslucent(texture) : RenderType.entityTranslucentEmissive(texture); }

    private Glow() {}
}
