package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.client.renderer.texture.MipmapGenerator;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

import java.io.IOException;

/** Une image tres fine posee sur une creature : comme celles des blocs, elle a ses versions reduites, sinon elle scintille des qu'on recule. */
final class TextureReduite extends AbstractTexture {
    private static final int NIVEAUX = 3;
    private final ResourceLocation ou;

    TextureReduite(ResourceLocation ou) { this.ou = ou; }

    @Override
    public void load(ResourceManager resources) throws IOException {
        NativeImage image;
        try (var in = resources.open(ou)) {
            image = NativeImage.read(in);
        }
        NativeImage[] niveaux = MipmapGenerator.generateMipLevels(new NativeImage[] {image}, NIVEAUX);
        if (RenderSystem.isOnRenderThreadOrInit()) envoie(niveaux);
        else RenderSystem.recordRenderCall(() -> envoie(niveaux));
    }

    private void envoie(NativeImage[] niveaux) {
        TextureUtil.prepareImage(getId(), NIVEAUX, niveaux[0].getWidth(), niveaux[0].getHeight());
        for (int i = 0; i < niveaux.length; i++) niveaux[i].upload(i, 0, 0, 0, 0, niveaux[i].getWidth(), niveaux[i].getHeight(), true, true);
    }

    /** Le jeu demande toujours une image nette et sans reduction pour les creatures : on garde les notres. */
    @Override
    public void setFilter(boolean blur, boolean mipmap) { super.setFilter(false, true); }
}
