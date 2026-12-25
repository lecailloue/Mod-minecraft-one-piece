package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * Le nuage de vapeur sur lequel la Fulgurance prend appui a chaque grand bond : une seule particule, quatorze boules blanches tournees vers
 * l'oeil (SuppleMoves.cloud). Il s'ecrase sous son pied, rebondit, puis reste la un moment et se defait.
 */
final class SteamCloud extends TextureSheetParticle {
    private static final int LIFE = 60;

    /** Sous ses pieds : pose sur le sol, ou en plein ciel. */
    static void add(AbstractClientPlayer player) {
        if (SteamPuff.sprites == null || !(player.level() instanceof ClientLevel level)) return;
        double x = player.getX(), y = player.getY(), z = player.getZ();
        HitResult ground = level.clip(new ClipContext(new Vec3(x, y + 0.3, z), new Vec3(x, y - 1.3, z), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        y = ground.getType() == HitResult.Type.MISS ? y - 0.3 : ground.getLocation().y + 0.3;
        Minecraft.getInstance().particleEngine.add(new SteamCloud(level, x, y, z));
        for (int i = 0; i < 8; i++) {
            float a = i * Mth.PI / 4 + 0.3F;
            SteamPuff.add(x + Mth.cos(a) * 0.9, y - 0.1, z + Mth.sin(a) * 0.9, Mth.cos(a) * 0.09, 0.015, Mth.sin(a) * 0.09, 0.75F, 14);
        }
    }

    private SteamCloud(ClientLevel level, double x, double y, double z) {
        super(level, x, y, z);
        lifetime = LIFE;
        hasPhysics = false;
        setSprite(SteamPuff.sprites.get(SteamPuff.CLOUD, SteamPuff.LAST));
    }

    @Override
    public void tick() {
        xo = x;
        yo = y;
        zo = z;
        y += 0.004;
        if (age++ >= lifetime) remove();
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    protected int getLightColor(float partialTick) { return SurgeFx.white(super.getLightColor(partialTick)); }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) { return new AABB(x - 2, y - 1, z - 2, x + 2, y + 1.5, z + 2); }

    @Override
    public void render(VertexConsumer out, Camera camera, float partialTick) {
        float px = (float) (x - camera.getPosition().x), py = (float) (Mth.lerp(partialTick, yo, y) - camera.getPosition().y), pz = (float) (z - camera.getPosition().z), t = age + partialTick;
        List<float[]> lumps = new ArrayList<>();
        for (int i = 0; i < SuppleMoves.LUMPS; i++) {
            float[] c = SuppleMoves.cloud(i, t, LIFE);
            if (c[3] < 0.02F) continue;
            c[0] += px;
            c[1] += py;
            c[2] += pz;
            lumps.add(c);
        }
        // les plus loin d'abord
        lumps.sort((a, b) -> Float.compare(b[0] * b[0] + b[1] * b[1] + b[2] * b[2], a[0] * a[0] + a[1] * a[1] + a[2] * a[2]));
        Vector3f right = camera.rotation().transform(new Vector3f(1, 0, 0)), up = camera.rotation().transform(new Vector3f(0, 1, 0));
        int light = getLightColor(partialTick);
        for (float[] c : lumps) {
            vertex(out, c, right, up, 1, -1, getU1(), getV1(), light);
            vertex(out, c, right, up, 1, 1, getU1(), getV0(), light);
            vertex(out, c, right, up, -1, 1, getU0(), getV0(), light);
            vertex(out, c, right, up, -1, -1, getU0(), getV1(), light);
        }
    }

    private static void vertex(VertexConsumer out, float[] c, Vector3f right, Vector3f up, int a, int b, float u, float v, int light) {
        float s = c[3];
        out.addVertex(c[0] + (right.x * a + up.x * b) * s, c[1] + (right.y * a + up.y * b) * s, c[2] + (right.z * a + up.z * b) * s).setUv(u, v).setColor(1F, 1F, 1F, 0.96F).setLight(light);
    }
}
