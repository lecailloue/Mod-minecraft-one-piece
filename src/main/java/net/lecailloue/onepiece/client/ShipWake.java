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
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/**
 * Le sillage d'un bateau, pose a plat sur la mer : une seule particule, qui dessine tous les pixels d'ecume de ShipFoam. Les barques et les radeaux du jeu
 * ont le meme que le voilier, en plus petit, et le grand navire en plus grand.
 */
final class ShipWake extends TextureSheetParticle {
    /** Blanc, pale, turquoise clair, turquoise : rouge, vert, bleu, opacite. */
    private static final int[][] SHADES = {{246, 252, 255, 245}, {198, 231, 242, 214}, {120, 201, 220, 158}, {62, 160, 194, 106}};
    /** Une barque : voir ShipPlan.wake et ShipPlan.waterline. */
    private static final double[] SKIFF = {0.5, 1.7, 1.0, 1.9, 0.4};
    private static final double[][] SKIFF_LINE = {{-0.95, 0.5}, {-0.6, 0.62}, {0, 0.66}, {0.6, 0.62}, {0.95, 0.5}};
    private static SpriteSet sprites;

    private final Entity ship;
    private final ShipFoam foam;
    /** L'echelle : combien de blocs pour une unite de ShipFoam ; et le contour de la coque a cette echelle. */
    private final double unit;
    private final double[][] line;
    private double sea, px, pz;
    private float force;

    static void register(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(OnePieceMod.FOAM.get(), set -> {
            sprites = set;
            return (type, level, x, y, z, vx, vy, vz) -> new Drop(level, x, y, z, vx, vy, vz);
        });
    }

    static ShipWake of(Entity ship) {
        if (sprites == null || !(ship.level() instanceof ClientLevel level)) return null;
        ShipPlan plan = ship instanceof ShipEntity s ? s.plan : null;
        ShipWake wake = new ShipWake(level, ship, plan == null ? SKIFF : plan.wake, plan == null ? SKIFF_LINE : plan.waterline);
        Minecraft.getInstance().particleEngine.add(wake);
        return wake;
    }

    private ShipWake(ClientLevel level, Entity ship, double[] shape, double[][] line) {
        super(level, ship.getX(), ship.getY() + 1.4, ship.getZ());
        this.ship = ship;
        unit = shape[0];
        this.line = new double[line.length][];
        for (int i = 0; i < line.length; i++) this.line[i] = new double[]{line[i][0] / unit, line[i][1] / unit};
        foam = new ShipFoam(shape, ship instanceof ShipEntity ? 1 << 16 : 1 << 13);
        px = ship.getX();
        pz = ship.getZ();
        lifetime = Integer.MAX_VALUE;
        hasPhysics = false;
        setSprite(sprites.get(0, 1));
    }

    /** L'eau est redevenue lisse : il s'efface, un autre naitra au prochain depart. */
    boolean over() { return removed; }

    /** La surface de l'eau ou flotte cette barque, ou NaN si elle n'est pas sur l'eau. */
    static double surface(Entity boat) {
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(boat.getY()) + 1; y >= Mth.floor(boat.getY() - 0.1); y--) {
            at.set(Mth.floor(boat.getX()), y, Mth.floor(boat.getZ()));
            FluidState fluid = boat.level().getFluidState(at);
            if (fluid.is(FluidTags.WATER)) {
                double top = y + fluid.getHeight(boat.level(), at);
                return top - boat.getY() > 1 ? Double.NaN : top;
            }
        }
        return Double.NaN;
    }

    @Override
    public void tick() {
        age++;
        xo = x;
        yo = y;
        zo = z;
        double a = Math.toRadians(ship.getYRot()), fx = -Math.sin(a), fz = Math.cos(a), dx = ship.getX() - px, dz = ship.getZ() - pz;
        // emporte ailleurs d'un coup : il n'a pas navigue jusque-la
        if (dx * dx + dz * dz > 64 * unit * unit) {
            px = ship.getX();
            pz = ship.getZ();
            dx = dz = 0;
        }
        float pace = 0;
        if (!ship.isRemoved()) {
            setPos(ship.getX(), ship.getY() + 1.4, ship.getZ());
            if (ship instanceof ShipEntity s) {
                pace = s.pace();
                sea = ship.getY() + s.plan.draft;
            } else {
                double top = surface(ship);
                if (!Double.isNaN(top)) {
                    pace = (float) (dx * fx + dz * fz);
                    sea = top;
                }
            }
        }
        // une barque file moins vite, mais son ecume est aussi vive
        force += (Mth.clamp((Math.abs(pace) - 0.04F) / (unit < 1 ? 0.26F : 0.5F), 0, 1) - force) * 0.2F;
        // les vagues d'un petit bateau battent plus vite que celles d'un grand
        int every = Math.max(1, (int) Math.round(unit)), beats = unit < 1 ? (int) Math.round(1 / unit) : age % every == 0 ? 1 : 0;
        for (int i = 1; i <= beats; i++) {
            double k = i / (double) beats;
            foam.tick((px + dx * k) / unit, (pz + dz * k) / unit, fx, fz, pace * every / beats / unit, ship.isRemoved() ? 0 : force, line);
        }
        if (beats > 0) {
            px += dx;
            pz += dz;
        }
        if (foam.cold() && Math.abs(pace) < 0.03F) remove();
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) {
        double r = 130 * unit;
        return new AABB(x - r, y - 9, z - r, x + r, y + 9, z + r);
    }

    @Override
    public void render(VertexConsumer out, Camera camera, float partial) {
        Vec3 eye = camera.getPosition();
        int light = getLightColor(partial), tint = Glow.tint();
        // un shader fait onduler la mer : l'ecume se pose juste au-dessus des cretes
        float up = (float) (sea + (Glow.shaders() ? 0.09 : 0.03) - eye.y), u = sprite.getU(0.5F), v = sprite.getV(0.5F);
        double cell = ShipFoam.CELL * unit;
        for (int i = 0; i < foam.count; i++) {
            int[] c = SHADES[foam.bands[i * 4 + 3]];
            int r = c[0] * tint / 255, g = c[1] * tint / 255, b = c[2] * tint / 255;
            float x0 = (float) (foam.bands[i * 4] * cell - eye.x), z0 = (float) (foam.bands[i * 4 + 1] * cell - eye.z),
                    x1 = x0 + (float) (foam.bands[i * 4 + 2] * cell), z1 = z0 + (float) cell;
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
        double a = Math.toRadians(ship.getYRot()), fx = -Math.sin(a), fz = Math.cos(a), big = Math.sqrt(ship.plan.wake[0]);
        double[][] line = ship.plan.waterline;
        for (int i = 0; i < 6 * ship.plan.wake[0]; i++) {
            if (random.nextFloat() > pace * 1.2F) continue;
            int side = random.nextBoolean() ? 1 : -1, n = random.nextInt(1 + line.length / 5);
            double w = line[n][1] + 0.35 + 0.35 * random.nextDouble(), out = (0.09 + random.nextDouble() * 0.13) * big, along = pace * (0.6 + random.nextDouble() * 0.3);
            Vec3 at = ship.toWorld(side * w, ship.plan.draft + 0.05, line[n][0] - 0.3);
            mc.particleEngine.add(new Drop((ClientLevel) ship.level(), at.x, at.y, at.z, fx * along - fz * side * out, 0.1 + random.nextDouble() * 0.13 * (0.5 + pace) * big, fz * along + fx * side * out));
        }
    }
}
