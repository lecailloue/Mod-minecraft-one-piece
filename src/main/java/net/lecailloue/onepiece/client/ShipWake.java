package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Le sillage d'un voilier, pose a plat sur la mer : une seule particule, qui dessine tous les pixels d'ecume de ShipFoam. */
final class ShipWake extends TextureSheetParticle {
    /** Blanc, pale, turquoise clair, turquoise : rouge, vert, bleu, opacite. */
    private static final int[][] SHADES = {{246, 252, 255, 245}, {198, 231, 242, 214}, {120, 201, 220, 158}, {62, 160, 194, 106}};
    private static SpriteSet sprites;

    private final ShipEntity ship;
    private final ShipFoam foam = new ShipFoam();
    private double sea;
    private float force;

    static void register(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(OnePieceMod.FOAM.get(), set -> {
            sprites = set;
            return (type, level, x, y, z, vx, vy, vz) -> new Drop(level, x, y, z, vx, vy, vz);
        });
    }

    static ShipWake of(ShipEntity ship) {
        if (sprites == null || !(ship.level() instanceof ClientLevel level)) return null;
        ShipWake wake = new ShipWake(level, ship);
        Minecraft.getInstance().particleEngine.add(wake);
        return wake;
    }

    private ShipWake(ClientLevel level, ShipEntity ship) {
        super(level, ship.getX(), ship.getY() + 1.4, ship.getZ());
        this.ship = ship;
        lifetime = Integer.MAX_VALUE;
        hasPhysics = false;
        setSprite(sprites.get(0, 1));
    }

    /** L'eau est redevenue lisse : il s'efface, un autre naitra au prochain depart. */
    boolean over() { return removed; }

    @Override
    public void tick() {
        age++;
        xo = x;
        yo = y;
        zo = z;
        float pace = ship.isRemoved() ? 0 : ship.pace();
        force += (Mth.clamp((Math.abs(pace) - 0.04F) / 0.5F, 0, 1) - force) * 0.2F;
        if (!ship.isRemoved()) {
            setPos(ship.getX(), ship.getY() + 1.4, ship.getZ());
            sea = ship.getY() + ShipPlan.DRAFT;
        }
        double a = Math.toRadians(ship.getYRot());
        foam.tick(ship.getX(), ship.getZ(), -Math.sin(a), Math.cos(a), pace, ship.isRemoved() ? 0 : force, ShipPlan.WATERLINE);
        if (foam.cold() && pace == 0) remove();
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) { return new AABB(x - 130, y - 3, z - 130, x + 130, y + 2, z + 130); }

    @Override
    public void render(VertexConsumer out, Camera camera, float partial) {
        Vec3 eye = camera.getPosition();
        int light = getLightColor(partial), tint = Glow.tint();
        // un shader fait onduler la mer : l'ecume se pose juste au-dessus des cretes
        float up = (float) (sea + (Glow.shaders() ? 0.09 : 0.03) - eye.y), u = sprite.getU(0.5F), v = sprite.getV(0.5F);
        for (int i = 0; i < foam.count; i++) {
            int[] c = SHADES[foam.bands[i * 4 + 3]];
            int r = c[0] * tint / 255, g = c[1] * tint / 255, b = c[2] * tint / 255;
            float x0 = (float) (foam.bands[i * 4] * ShipFoam.CELL - eye.x), z0 = (float) (foam.bands[i * 4 + 1] * ShipFoam.CELL - eye.z),
                    x1 = x0 + (float) (foam.bands[i * 4 + 2] * ShipFoam.CELL), z1 = z0 + (float) ShipFoam.CELL;
            out.addVertex(x0, up, z0).setUv(u, v).setColor(r, g, b, c[3]).setLight(light);
            out.addVertex(x0, up, z1).setUv(u, v).setColor(r, g, b, c[3]).setLight(light);
            out.addVertex(x1, up, z1).setUv(u, v).setColor(r, g, b, c[3]).setLight(light);
            out.addVertex(x1, up, z0).setUv(u, v).setColor(r, g, b, c[3]).setLight(light);
        }
    }

    // ------------------------------------------------------------------ les embruns

    /** Un pixel blanc lance par l'etrave : il monte, retombe et disparait en touchant l'eau. */
    static final class Drop extends TextureSheetParticle {
        private final double sea;

        Drop(ClientLevel level, double x, double y, double z, double vx, double vy, double vz) {
            super(level, x, y, z);
            xd = vx;
            yd = vy;
            zd = vz;
            sea = y - 0.1;
            lifetime = 12 + random.nextInt(10);
            quadSize = 0.05F + 0.06F * random.nextFloat();
            hasPhysics = false;
            setSprite(sprites.get(0, 1));
            int[] c = SHADES[random.nextInt(4) == 0 ? 1 : 0];
            float t = Glow.tint() / 65025F;
            setColor(c[0] * t, c[1] * t, c[2] * t);
            setAlpha(0.92F);
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            if (age++ >= lifetime || yd < 0 && y < sea) {
                remove();
                return;
            }
            move(xd, yd, zd);
            yd -= 0.026;
            xd *= 0.95;
            zd *= 0.95;
        }

        @Override
        public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }
    }

    /** Les embruns d'un tick : ils jaillissent des deux joues de l'etrave. */
    static void spray(ShipEntity ship, RandomSource random) {
        float pace = ship.pace();
        Minecraft mc = Minecraft.getInstance();
        Vec3 eye = mc.gameRenderer.getMainCamera().getPosition();
        // de la cale, on les verrait passer a travers la coque
        if (sprites == null || pace < 0.22F || ShipClient.sheltered(eye.x, eye.y, eye.z)) return;
        double a = Math.toRadians(ship.getYRot()), fx = -Math.sin(a), fz = Math.cos(a);
        for (int i = 0; i < 6; i++) {
            if (random.nextFloat() > pace * 1.2F) continue;
            int side = random.nextBoolean() ? 1 : -1;
            double z = -6.8 + random.nextDouble() * 2.2, w = 1.75 + (z + 6.8) * 0.45, out = 0.09 + random.nextDouble() * 0.13, along = pace * (0.6 + random.nextDouble() * 0.3);
            Vec3 at = ship.toWorld(side * w, ShipPlan.DRAFT + 0.05, z);
            mc.particleEngine.add(new Drop((ClientLevel) ship.level(), at.x, at.y, at.z, fx * along - fz * side * out, 0.1 + random.nextDouble() * 0.13 * (0.5 + pace), fz * along + fx * side * out));
        }
    }
}
