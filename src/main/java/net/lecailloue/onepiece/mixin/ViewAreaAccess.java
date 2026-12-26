package net.lecailloue.onepiece.mixin;

import net.minecraft.client.renderer.ViewArea;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** La case du monde qui se dessine a cet endroit (voir client/SeaAhead). */
@Mixin(ViewArea.class)
public interface ViewAreaAccess {
    @Invoker("getRenderSectionAt")
    SectionRenderDispatcher.RenderSection onepiecemod$section(BlockPos pos);
}
