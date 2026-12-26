package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import org.joml.Matrix4f;

/**
 * La coque du grand navire : pres de soixante mille faces qui ne bougent jamais entre elles. Les recalculer a chaque image mettrait le jeu a genoux ;
 * la carte graphique les garde donc en memoire, et on lui dit seulement ou est le bateau. L'interieur est a part : de loin, on ne le dessine pas.
 */
final class ShipHull {
    /** Le dessin du jeu pour les creatures, a un detail pres : la brume et l'ombre se calculent une fois le bateau mis a sa place. */
    private static ShaderInstance paint;

    static void init(IEventBus modBus) {
        modBus.addListener((RegisterShadersEvent event) -> {
            try {
                event.registerShader(new ShaderInstance(event.getResourceProvider(), OnePieceMod.id("navire"), DefaultVertexFormat.NEW_ENTITY), shader -> paint = shader);
            } catch (IOException e) {
                OnePieceMod.LOGGER.error("le dessin du grand navire est illisible", e);
            }
        });
    }

    private final ZoanModel model;
    /** Les os dessines ici : fixes par rapport a la coque. */
    final boolean[] fixed;
    /** Les os du dehors, ceux du dedans, puis les canons au repos : quand l'un d'eux tire, ils se dessinent a part. */
    private final List<List<Integer>> groups = List.of(new ArrayList<>(), new ArrayList<>(), new ArrayList<>());

    /** Une copie de la coque pour un eclairage donne ; deux suffisent, meme quand deux navires se croisent au bord d'une ile. */
    private static final class Copy {
        final VertexBuffer[] parts = new VertexBuffer[3];
        int light;
        boolean shaders;
        long used;
    }

    private final List<Copy> copies = new ArrayList<>();

    ShipHull(ZoanModel model, int root, boolean[] room, boolean[] battery, boolean[] loose) {
        this.model = model;
        fixed = new boolean[model.name.length];
        for (int i = 0; i < fixed.length; i++) {
            if (model.solid[i].length == 0 || loose[i]) continue;
            boolean still = true;
            for (int b = i; b != root && still; b = model.parent[b]) {
                if (b < 0) still = false;
                else {
                    int bone = b;
                    still = battery[b] || model.rest[b][0] == 0 && model.rest[b][1] == 0 && model.rest[b][2] == 0
                            && model.anims.values().stream().noneMatch(a -> a.turn[bone] != null || a.move[bone] != null || a.size[bone] != null);
                }
            }
            if (!still) continue;
            fixed[i] = true;
            groups.get(battery[i] ? 2 : room[i] ? 1 : 0).add(i);
        }
    }

    private static VertexBuffer build(ZoanModel m, List<Integer> bones, int sky, int torch) {
        int n = 0;
        for (int i : bones) n += m.solid[i].length / ZoanModel.STRIDE;
        if (n == 0) return null;
        try (ByteBufferBuilder room = new ByteBufferBuilder(n * 60)) {
            BufferBuilder out = new BufferBuilder(room, VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
            for (int i : bones) {
                float[] v = m.solid[i];
                byte[] shade = m.shade[i];
                for (int p = 0, c = 0; p < v.length; p += ZoanModel.STRIDE, c++) {
                    out.addVertex(v[p] / 16, v[p + 1] / 16, v[p + 2] / 16).setColor(255, 255, 255, 255).setUv(v[p + 3], v[p + 4]).setOverlay(OverlayTexture.NO_OVERLAY)
                            .setLight(ShipRenderer.light(shade[c], sky, torch)).setNormal(v[p + 5], v[p + 6], v[p + 7]);
                }
            }
            MeshData mesh = out.buildOrThrow();
            VertexBuffer buffer = new VertexBuffer(VertexBuffer.Usage.STATIC);
            buffer.bind();
            buffer.upload(mesh);
            VertexBuffer.unbind();
            return buffer;
        }
    }

    private static void free(Copy copy) { for (VertexBuffer part : copy.parts) if (part != null) part.close(); }

    private Copy copy(int sky, int torch) {
        int light = sky << 4 | torch;
        boolean shaders = Glow.shaders();
        // un shader qu'on allume ou qu'on eteint change la forme des donnees
        if (!copies.isEmpty() && copies.get(0).shaders != shaders) {
            for (Copy old : copies) free(old);
            copies.clear();
        }
        Copy found = null;
        for (Copy copy : copies) if (copy.light == light) found = copy;
        if (found == null) {
            if (copies.size() < 2) copies.add(found = new Copy());
            else {
                found = copies.get(0).used <= copies.get(1).used ? copies.get(0) : copies.get(1);
                free(found);
            }
            found.light = light;
            found.shaders = shaders;
            for (int i = 0; i < 3; i++) found.parts[i] = build(model, groups.get(i), sky, torch);
        }
        found.used = System.nanoTime();
        return found;
    }

    /** Dessine la coque la ou se trouve son os ("at" : en seiziemes de bloc), l'interieur si on peut le voir, et les canons s'ils sont au repos. */
    void draw(PoseStack.Pose at, int sky, int torch, boolean rooms, boolean battery) {
        RenderSystem.assertOnRenderThread();
        Copy copy = copy(sky, torch);
        RenderType type = RenderType.entityCutoutNoCull(model.texture);
        type.setupRenderState();
        Matrix4f place = new Matrix4f(at.pose()).scale(16), view = new Matrix4f(RenderSystem.getModelViewMatrix());
        ShaderInstance shader = Glow.shaders() || paint == null ? RenderSystem.getShader() : paint;
        if (shader == paint) paint.safeGetUniform("Place").set(place);
        else view.mul(place);
        for (int i = 0; i < 3; i++) {
            if (copy.parts[i] == null || i == 1 && !rooms || i == 2 && !battery) continue;
            copy.parts[i].bind();
            copy.parts[i].drawWithShader(view, RenderSystem.getProjectionMatrix(), shader);
        }
        VertexBuffer.unbind();
        type.clearRenderState();
    }
}
