package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.Sibylle;
import net.lecailloue.onepiece.world.Sibylles;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.AABB;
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

    /** Une goutte qui tombe, puis (y au ras de l'eau) le rond qu'elle laisse. */
    private static final class Goutte {
        double x, y, avant, z, chute, bas;
        int rond = -1;
        boolean eau;
    }

    private static final java.util.List<Goutte> GOUTTES = new java.util.ArrayList<>();

    /** Une goutte part d'ici : on cherche une fois ce qu'elle va toucher. */
    private static void tombe(Minecraft mc, double x, double y, double z) {
        BlockPos.MutableBlockPos p = BlockPos.containing(x, y, z).mutable();
        int n = 0;
        while (n++ < 24 && mc.level.getBlockState(p).getFluidState().isEmpty() && mc.level.getBlockState(p).getCollisionShape(mc.level, p).isEmpty()) p.move(0, -1, 0);
        if (n > 24 || GOUTTES.size() > 260) return;
        Goutte g = new Goutte();
        g.x = x;
        g.y = g.avant = y;
        g.z = z;
        g.eau = !mc.level.getBlockState(p).getFluidState().isEmpty();
        g.bas = p.getY() + (g.eau ? 0.905 : 1.01);
        if (g.bas < y) GOUTTES.add(g);
    }

    /** La voute de la crypte goutte partout ; la Sibylle ruisselle, du voile, des manches, de l'aureole et de la robe. */
    static void gouttes(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) GOUTTES.clear();
        if (mc.level == null || mc.isPaused()) return;
        RandomSource r = mc.level.random;
        GOUTTES.removeIf(g -> g.rond > 16);
        for (Goutte g : GOUTTES) {
            g.avant = g.y;
            if (g.rond >= 0) g.rond++;
            else if ((g.y -= g.chute = Math.min(0.95, g.chute + 0.04)) <= g.bas) {
                g.y = g.bas;
                g.rond = g.eau ? 0 : 99;
                if (!g.eau) mc.level.addParticle(ParticleTypes.SPLASH, g.x, g.bas, g.z, 0, 0, 0);
                if (r.nextInt(9) == 0) mc.level.playLocalSound(g.x, g.bas, g.z, SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, SoundSource.AMBIENT, 0.7F, 0.8F + r.nextFloat() * 0.5F, false);
            }
        }
        if (pres(mc, 30)) {
            BlockPos c = Sibylles.plan().centre();
            for (int i = 0; i < 2; i++) {
                double a = r.nextDouble() * Mth.TWO_PI, q = Math.sqrt(r.nextDouble()) * 14, x = c.getX() + 0.5 + Math.cos(a) * q, z = c.getZ() + 0.5 + Math.sin(a) * q;
                BlockPos.MutableBlockPos p = BlockPos.containing(x, c.getY() + 4, z).mutable();
                int n = 0;
                while (n++ < 16 && mc.level.getBlockState(p).isAir()) p.move(0, 1, 0);
                if (n > 3 && n < 17) tombe(mc, x, p.getY() - 0.1, z);
            }
        }
        for (Sibylle s : mc.level.getEntitiesOfClass(Sibylle.class, new AABB(mc.gameRenderer.getMainCamera().getBlockPosition()).inflate(40))) for (int i = 0; i < 2; i++) {
            if (r.nextInt(3) == 0) continue;
            Vec3 devant = Vec3.directionFromRotation(0, s.yBodyRot), cote = new Vec3(devant.z, 0, -devant.x);
            double h, l, f;
            switch (r.nextInt(5)) {
                case 0 -> { h = 6; l = r.nextGaussian() * 0.7; f = -0.55; }                                        // l'aureole
                case 1 -> { h = 2.6; l = (r.nextBoolean() ? 1 : -1) * (0.75 + r.nextDouble() * 0.4); f = 0.35; }  // les manches
                case 2 -> { h = 1.9; l = (r.nextBoolean() ? 1 : -1) * (0.8 + r.nextDouble() * 0.5); f = -0.3 + r.nextDouble() * 0.6; }   // le bord du voile
                default -> { h = 0.5 + r.nextDouble(); l = r.nextGaussian() * 0.45; f = r.nextGaussian() * 0.4; }  // la robe
            }
            Vec3 p = s.position().add(cote.scale(l)).add(devant.scale(f));
            tombe(mc, p.x, p.y + h, p.z);
        }
    }

    /** Les gouttes : un petit trait clair ; leurs ronds dans l'eau : un anneau qui s'ouvre et s'efface. */
    static void eau(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || GOUTTES.isEmpty() || mc.level == null) return;
        Vec3 cam = event.getCamera().getPosition();
        float part = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        Matrix4f m = event.getPoseStack().last().pose();
        var buffers = mc.renderBuffers().bufferSource();
        VertexConsumer out = buffers.getBuffer(SibylleRenderer.RAI);
        for (Goutte g : GOUTTES) {
            double x = g.x - cam.x, z = g.z - cam.z, d = Math.max(0.01, Math.sqrt(x * x + z * z));
            if (g.rond < 0) {
                double y = Mth.lerp(part, g.avant, g.y) - cam.y, w = 0.018 + d * 0.0012, h = 0.09 + g.chute * 0.32, wx = -z / d * w, wz = x / d * w;
                for (int e = 1; e >= -1; e -= 2) {
                    pointe(out, m, x - wx * e, y, z - wz * e, 0, 0.1F, 0.85F);
                    pointe(out, m, x + wx * e, y, z + wz * e, 1, 0.1F, 0.85F);
                    pointe(out, m, x + wx * e, y + h, z + wz * e, 1, 0.9F, 0.85F);
                    pointe(out, m, x - wx * e, y + h, z - wz * e, 0, 0.9F, 0.85F);
                }
            } else if (g.eau) {
                float f = (g.rond + part) / 17F, r = 0.08F + 0.55F * Mth.sqrt(f), a = 0.42F * (1 - f) * (1 - f);
                double y = g.bas - cam.y, w = 0.05 + 0.03 * f;
                for (int k = 0; k < 14; k++) {
                    double c = Math.cos(k * Mth.TWO_PI / 14), s = Math.sin(k * Mth.TWO_PI / 14), c2 = Math.cos((k + 1) * Mth.TWO_PI / 14), s2 = Math.sin((k + 1) * Mth.TWO_PI / 14);
                    pointe(out, m, x + c * (r + w), y, z + s * (r + w), 1, 0.05F, a);
                    pointe(out, m, x + c * (r - w), y, z + s * (r - w), 0, 0.05F, a);
                    pointe(out, m, x + c2 * (r - w), y, z + s2 * (r - w), 0, 0.05F, a);
                    pointe(out, m, x + c2 * (r + w), y, z + s2 * (r + w), 1, 0.05F, a);
                }
            }
        }
        buffers.endBatch(SibylleRenderer.RAI);
    }
}
