package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import org.joml.Vector3f;

/**
 * La brume qui cache le Corbeau : une seule particule, qui dessine de grands lambeaux pales tournes vers celui qui regarde. Ils sont la ou l'animation du
 * modele pousse ses voiles, et derivent un peu. Une particule se dessine apres la mer : on voit donc l'eau a travers.
 */
final class ShipMist extends TextureSheetParticle {
    private static SpriteSet sprites;

    private final ShipEntity ship;
    private final ShipShow show;
    private final ZoanModel model;
    private final float[][] turn, move, size;
    private final int[] puffs;

    static void register(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(OnePieceMod.MIST.get(), set -> {
            sprites = set;
            return (type, level, x, y, z, vx, vy, vz) -> null;
        });
    }

    static ShipMist of(ShipEntity ship, ShipShow show) {
        if (sprites == null || !(ship.level() instanceof ClientLevel level)) return null;
        ShipMist mist = new ShipMist(level, ship, show);
        Minecraft.getInstance().particleEngine.add(mist);
        return mist;
    }

    private ShipMist(ClientLevel level, ShipEntity ship, ShipShow show) {
        super(level, ship.getX(), ship.getY() + ship.plan.deck + 2, ship.getZ());
        this.ship = ship;
        this.show = show;
        model = ShipRenderer.model(ship);
        int n = model.name.length;
        turn = new float[n][3];
        move = new float[n][3];
        size = new float[n][3];
        puffs = java.util.stream.IntStream.range(0, n).filter(i -> model.name[i].startsWith("brume_")).toArray();
        lifetime = Integer.MAX_VALUE;
        hasPhysics = false;
        setSprite(sprites.get(0, 1));
    }

    boolean over() { return removed; }

    @Override
    public void tick() {
        age++;
        xo = x;
        yo = y;
        zo = z;
        if (ship.isRemoved() || show.lid[show.mist] <= 0 && !show.opening[show.mist]) remove();
        else setPos(ship.getX(), ship.getY() + ship.plan.deck + 2, ship.getZ());
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) { return new AABB(x - 50, y - 30, z - 50, x + 50, y + 30, z + 50); }

    @Override
    public void render(VertexConsumer out, Camera camera, float partial) {
        int m = show.mist;
        float grown = Mth.lerp(partial, show.lidO[m], show.lid[m]);
        if (grown <= 0) return;
        for (int i : puffs) for (int a = 0; a < 3; a++) {
            turn[i][a] = move[i][a] = 0;
            size[i][a] = 1;
        }
        ZoanModel.Anim anim = show.opening[m] ? show.opens[m] : show.closes[m];
        anim.apply((show.opening[m] ? grown : 1 - grown) * anim.length, 1, turn, move, size);
        Vec3 eye = camera.getPosition(), at = ship.getPosition(partial).subtract(eye);
        double yaw = Math.toRadians(Mth.rotLerp(partial, ship.yRotO, ship.getYRot())), c = Math.cos(yaw), s = Math.sin(yaw);
        Vector3f left = camera.getLeftVector(), up = camera.getUpVector();
        int light = getLightColor(partial), tint = Glow.tint(), alpha = (int) (205 * Math.min(1, grown * 2));
        float u0 = getU0(), u1 = getU1(), v0 = getV0(), v1 = getV1(), time = age + partial;
        for (int i : puffs) {
            float[] o = model.pivot[i], d = move[i];
            double lx = (o[0] + d[0] + 20 * Mth.sin(time * 0.011F + i * 1.7F)) / 16, ly = (o[1] + d[1] + 10 * Mth.sin(time * 0.015F + i)) / 16, lz = (o[2] + d[2] + 24 * Mth.sin(time * 0.009F + i * 2.3F)) / 16;
            float px = (float) (at.x - c * lx + s * lz), py = (float) (at.y + ly), pz = (float) (at.z - s * lx - c * lz), wide = size[i][0] * 0.16F, tall = size[i][0] * 0.105F;
            // tout contre l'oeil, un lambeau s'efface : il ne coupe pas la vue
            double near = Math.sqrt(px * px + py * py + pz * pz);
            int a = (int) (alpha * Mth.clamp((near - 4) / 11, 0, 1));
            if (a < 4) continue;
            boolean flip = i % 2 == 0;
            for (int k = 0; k < 4; k++) {
                float x = k == 0 || k == 3 ? wide : -wide, y = k < 2 ? -tall : tall;
                out.addVertex(px + left.x() * x + up.x() * y, py + left.y() * x + up.y() * y, pz + left.z() * x + up.z() * y).setUv(x > 0 == flip ? u0 : u1, k < 2 ? v1 : v0).setColor(tint, tint, tint, a).setLight(light);
            }
        }
    }
}
