package net.lecailloue.onepiece.mixin;

import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.ViewArea;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Toutes les cases du monde qui se dessinent (voir client/SeaAhead). */
@Mixin(LevelRenderer.class)
public interface LevelRendererAccess {
    @Accessor("viewArea")
    ViewArea onepiecemod$area();
}
