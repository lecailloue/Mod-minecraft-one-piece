package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.world.Sibylles;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** La crypte de la Sibylle : le jour tombe en longs rais par la voute crevee, et la voute goutte dans l'eau. */
final class CrypteAmbiance {
    private static final int RAIS = 13;

    private CrypteAmbiance() {}

    private static boolean pres(Minecraft mc, double loin) {
        return mc.level != null && mc.level.dimension() == Travel.GRAND_LINE && mc.gameRenderer.getMainCamera().getPosition().distanceToSqr(Vec3.atCenterOf(Sibylles.plan().centre())) < loin * loin;
    }

    static void rais(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || !pres(mc, 34)) return;
        Vec3 cam = event.getCamera().getPosition(), haut = Vec3.atBottomCenterOf(Sibylles.plan().jour());
        double bas = Sibylles.plan().centre().getY() + 0.9;
        float t = mc.level.getGameTime() % 100000 + event.getPartialTick().getGameTimeDeltaPartialTick(false);
        PoseStack pose = event.getPoseStack();
        Matrix4f m = pose.last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer out = buffers.getBuffer(SibylleRenderer.RAI);
        for (int i = 0; i < RAIS; i++) {
            float g = (i * 2.399F) % Mth.TWO_PI, q = 0.7F + 3.1F * Mth.sqrt((i + 0.5F) / RAIS), larg = 0.35F + 0.55F * ((i * 7 % 5) / 4F), a = (0.15F + 0.10F * Mth.sin(t * 0.017F + i * 1.7F)) * (0.75F + 0.25F * Mth.sin(t * 0.043F + i));
            if (a <= 0.004F) continue;
            double x = haut.x - cam.x + Math.cos(g) * q, z = haut.z - cam.z + Math.sin(g) * q, x2 = x + Math.cos(g) * q * 0.75 + 1.6 + Math.sin(t * 0.004 + i) * 0.4, z2 = z + Math.sin(g) * q * 0.75 - 1.1;
            // une lame qui se tourne vers l'oeil, plus une en croix : le rai garde du corps de partout
            double dx = -(x + x2) / 2, dz = -(z + z2) / 2, d = Math.max(0.01, Math.sqrt(dx * dx + dz * dz)), ux = -dz / d * larg, uz = dx / d * larg;
            for (int k = 0; k < 2; k++) {
                float al = k == 0 ? a : a * 0.6F;
                double wx = ux * (k == 0 ? 1 : 0.45), wz = uz * (k == 0 ? 1 : 0.45);
                for (int e = 1; e >= -1; e -= 2) {
                    pointe(out, m, x - wx * e, haut.y - cam.y, z - wz * e, 0, 0.1F, al);
                    pointe(out, m, x + wx * e, haut.y - cam.y, z + wz * e, 1, 0.1F, al);
                    pointe(out, m, x2 + wx * 1.5 * e, bas - cam.y, z2 + wz * 1.5 * e, 1, 1, al);
                    pointe(out, m, x2 - wx * 1.5 * e, bas - cam.y, z2 - wz * 1.5 * e, 0, 1, al);
                }
            }
        }
        buffers.endBatch(SibylleRenderer.RAI);
    }

    private static void pointe(VertexConsumer out, Matrix4f m, double x, double y, double z, float u, float v, float a) {
        Vector3f p = m.transformPosition(new Vector3f((float) x, (float) y, (float) z));
        SibylleRenderer.point(out, p.x, p.y, p.z, u, v, 0.55F * a, 0.90F * a, a);
    }

    /** Des gouttes se detachent de la voute, partout dans la salle. */
    static void gouttes(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.isPaused() || !pres(mc, 30)) return;
        RandomSource r = mc.level.random;
        BlockPos c = Sibylles.plan().centre();
        for (int i = 0; i < 3; i++) {
            double a = r.nextDouble() * Mth.TWO_PI, q = Math.sqrt(r.nextDouble()) * 14, x = c.getX() + 0.5 + Math.cos(a) * q, z = c.getZ() + 0.5 + Math.sin(a) * q;
            BlockPos.MutableBlockPos p = BlockPos.containing(x, c.getY() + 4, z).mutable();
            int n = 0;
            while (n++ < 16 && mc.level.getBlockState(p).isAir()) p.move(0, 1, 0);
            if (n < 4 || n > 16) continue;
            mc.level.addParticle(ParticleTypes.FALLING_DRIPSTONE_WATER, x, p.getY() - 0.1, z, 0, 0, 0);
            // la goutte arrive : un rond dans l'eau
            if (r.nextInt(3) == 0) for (int k = 0; k < 7; k++) mc.level.addParticle(ParticleTypes.BUBBLE_POP, x + Math.cos(k * 0.9) * 0.22, c.getY() + 0.93, z + Math.sin(k * 0.9) * 0.22, 0, 0, 0);
            if (r.nextInt(14) == 0) mc.level.playLocalSound(x, c.getY() + 1, z, SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, SoundSource.AMBIENT, 0.8F, 0.8F + r.nextFloat() * 0.4F, false);
        }
    }
}
