package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayDeque;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/**
 * Le sillage d'un voilier, pose a plat sur la mer : le bouillon blanc derriere la poupe, les deux moustaches de l'etrave qui s'ecartent en V, et l'ecume
 * le long de la coque. Une seule particule, redessinee a chaque image d'apres les places ou le bateau est passe ; l'ecume se troue en vieillissant.
 */
final class ShipWake extends TextureSheetParticle {
    /** Combien de temps se voient le bouillon et les moustaches, en ticks. */
    private static final int WASH = 150, ARMS = 95;
    /** Une image d'ecume couvre quatre blocs ; il y en a quatre, de plus en plus claires, puis la goutte des embruns. */
    private static final float TILE = 4;
    private static final int FOAMS = 4, DROP = 4, LAST = 4;
    private static SpriteSet sprites;

    /** Un endroit ou le bateau est passe : sa place, son cap, le chemin fait depuis le depart, et l'elan qu'il avait. */
    private record Mark(double x, double y, double z, double fx, double fz, double run, int born, float force) {}

    private final ShipEntity ship;
    private final ArrayDeque<Mark> marks = new ArrayDeque<>();
    private double run, runO;
    private float force, forceO;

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
        setSprite(sprites.get(0, LAST));
    }

    /** Rien a montrer : il s'efface, un autre naitra au prochain depart. */
    boolean over() { return removed; }

    @Override
    public void tick() {
        age++;
        xo = x;
        yo = y;
        zo = z;
        runO = run;
        forceO = force;
        float pace = ship.isRemoved() ? 0 : ship.pace();
        force += (Mth.clamp((Math.abs(pace) - 0.04F) / 0.5F, 0, 1) - force) * 0.2F;
        run += Math.abs(pace);
        if (!ship.isRemoved()) {
            setPos(ship.getX(), ship.getY() + 1.4, ship.getZ());
            if (pace > 0.05F) marks.addFirst(mark(ship.getX(), ship.getY(), ship.getZ(), ship.getYRot(), run, force));
        }
        while (!marks.isEmpty() && age - marks.peekLast().born > WASH) marks.removeLast();
        if (marks.isEmpty() && force < 0.01F && pace == 0) remove();
    }

    private Mark mark(double x, double y, double z, float yaw, double run, float force) {
        double a = Math.toRadians(yaw);
        return new Mark(x, y + ShipPlan.DRAFT, z, -Math.sin(a), Math.cos(a), run, age, force);
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) {
        Mark tail = marks.peekLast();
        AABB box = new AABB(x, y, z, x, y, z).inflate(14, 2, 14);
        return tail == null ? box : box.minmax(new AABB(tail.x, tail.y, tail.z, tail.x, tail.y, tail.z).inflate(14, 2, 14)).inflate(12, 0, 12);
    }

    // ------------------------------------------------------------------ dessin

    private double cx, cy, cz;
    private int light, tint;
    /** Un shader fait onduler la mer : l'ecume se pose juste au-dessus des cretes. */
    private double crest;
    private VertexConsumer out;

    @Override
    public void render(VertexConsumer out, Camera camera, float partial) {
        Vec3 eye = camera.getPosition();
        this.out = out;
        cx = eye.x;
        cy = eye.y;
        cz = eye.z;
        light = getLightColor(partial);
        tint = Glow.tint();
        crest = Glow.shaders() ? 0.065 : 0;
        float power = Mth.lerp(partial, forceO, force);
        Mark now = ship.isRemoved() ? null : mark(Mth.lerp(partial, ship.xo, ship.getX()), Mth.lerp(partial, ship.yo, ship.getY()), Mth.lerp(partial, ship.zo, ship.getZ()),
                Mth.rotLerp(partial, ship.yRotO, ship.getYRot()), Mth.lerp(partial, runO, run), power);
        float clock = age + partial;
        // du plus bas au plus haut : le bouillon, les moustaches, l'ecume de la coque
        for (int layer = 0; layer < 2; layer++) {
            Mark next = now != null && ship.pace() > 0.05F ? now : null;
            for (Mark mark : marks) {
                if (next != null) {
                    if (next == now && mark.run >= now.run) continue;
                    float a0 = next == now ? 0 : clock - next.born, a1 = clock - mark.born;
                    if (layer == 0) wash(next, a0, mark, a1);
                    else {
                        arm(next, a0, mark, a1, 1);
                        arm(next, a0, mark, a1, -1);
                    }
                }
                next = mark;
            }
        }
        if (now != null && power > 0.03F) skirt(now, power);
    }

    /** Le bouillon : de la poupe jusqu'au bout du sillage, il s'elargit et palit. */
    private void wash(Mark a, float ageA, Mark b, float ageB) {
        if (ageB > WASH) return;
        float fadeA = fade(ageA / WASH) * a.force, fadeB = fade(ageB / WASH) * b.force, wideA = 1.5F + Math.min(2.4F, ageA * 0.03F), wideB = 1.5F + Math.min(2.4F, ageB * 0.03F);
        TextureAtlasSprite foam = sprites.get(Math.min(FOAMS - 1, (int) (ageB / WASH * FOAMS)), LAST);
        for (int side = -1; side <= 1; side += 2) {
            strip(foam, a, -7.6, 0, side * wideA, 0.9F * fadeA, 0.12F * fadeA, b, -7.6, 0, side * wideB, 0.9F * fadeB, 0.12F * fadeB, 0.02);
        }
    }

    /** Une moustache : nee a l'epaule de l'etrave, elle s'ecarte en glissant sur l'eau. */
    private void arm(Mark a, float ageA, Mark b, float ageB, int side) {
        if (ageB > ARMS) return;
        float fadeA = fade(ageA / ARMS) * a.force * Math.min(1, 0.35F + ageA / 8), fadeB = fade(ageB / ARMS) * b.force * Math.min(1, 0.35F + ageB / 8);
        float inA = 1.95F + ageA * 0.115F * a.force, inB = 1.95F + ageB * 0.115F * b.force, wideA = 0.7F + ageA * 0.016F, wideB = 0.7F + ageB * 0.016F;
        TextureAtlasSprite foam = sprites.get(Math.min(FOAMS - 1, (int) (ageB / ARMS * FOAMS)), LAST);
        strip(foam, a, 4.6, side * inA, side * (inA + wideA), 0.15F * fadeA, 0.85F * fadeA, b, 4.6, side * inB, side * (inB + wideB), 0.15F * fadeB, 0.85F * fadeB, 0.035);
    }

    private static float fade(float t) { return t >= 1 ? 0 : (1 - t) * (1 - t * t * 0.4F); }

    /**
     * Une bande entre deux places, de l'ecart "in" a l'ecart "out" de la quille ; "back" la decale le long du bateau. L'image se repete tous les quatre
     * blocs : la bande est coupee la ou elle recommence.
     */
    private void strip(TextureAtlasSprite foam, Mark a, double back, float inA, float outA, float alphaInA, float alphaOutA,
                       Mark b, double backB, float inB, float outB, float alphaInB, float alphaOutB, double up) {
        double from = a.run, to = b.run;
        if (from - to < 1.0E-4) return;
        double cut = Math.floor(from / TILE) * TILE;
        if (cut > to && cut < from) {
            float k = (float) ((from - cut) / (from - to));
            Mark mid = new Mark(Mth.lerp(k, a.x, b.x), Mth.lerp(k, a.y, b.y), Mth.lerp(k, a.z, b.z), Mth.lerp(k, a.fx, b.fx), Mth.lerp(k, a.fz, b.fz), cut, 0, 0);
            float in = Mth.lerp(k, inA, inB), edge = Mth.lerp(k, outA, outB), ai = Mth.lerp(k, alphaInA, alphaInB), ao = Mth.lerp(k, alphaOutA, alphaOutB);
            quad(foam, a, back, inA, outA, alphaInA, alphaOutA, (float) ((from - cut) / TILE), mid, backB, in, edge, ai, ao, 0, up);
            quad(foam, mid, back, in, edge, ai, ao, 1, b, backB, inB, outB, alphaInB, alphaOutB, (float) ((to - cut) / TILE) + 1, up);
            return;
        }
        double base = Math.floor(to / TILE) * TILE;
        quad(foam, a, back, inA, outA, alphaInA, alphaOutA, (float) ((from - base) / TILE), b, backB, inB, outB, alphaInB, alphaOutB, (float) ((to - base) / TILE), up);
    }

    private void quad(TextureAtlasSprite foam, Mark a, double back, float inA, float outA, float alphaInA, float alphaOutA, float va,
                      Mark b, double backB, float inB, float outB, float alphaInB, float alphaOutB, float vb, double up) {
        // une face vue d'en haut tourne dans le sens direct, des deux cotes de la quille
        float ua = Math.abs(outA - inA) / TILE, ub = Math.abs(outB - inB) / TILE;
        if (outA > inA || outB > inB) {
            corner(foam, a, back, inA, 0, va, alphaInA, up);
            corner(foam, b, backB, inB, 0, vb, alphaInB, up);
            corner(foam, b, backB, outB, ub, vb, alphaOutB, up);
            corner(foam, a, back, outA, ua, va, alphaOutA, up);
        } else {
            corner(foam, a, back, outA, ua, va, alphaOutA, up);
            corner(foam, b, backB, outB, ub, vb, alphaOutB, up);
            corner(foam, b, backB, inB, 0, vb, alphaInB, up);
            corner(foam, a, back, inA, 0, va, alphaInA, up);
        }
    }

    private void corner(TextureAtlasSprite foam, Mark m, double back, float across, float u, float v, float alpha, double up) {
        // la droite du bateau : (-fz, fx)
        double px = m.x + m.fx * back - m.fz * across, pz = m.z + m.fz * back + m.fx * across;
        out.addVertex((float) (px - cx), (float) (m.y + up + crest - cy), (float) (pz - cz)).setUv(foam.getU(u), foam.getV(v))
                .setColor(tint, tint, tint, (int) (255 * Mth.clamp(alpha, 0, 1))).setLight(light);
    }

    /** L'ecume qui court le long de la coque, plus large a l'etrave. */
    private void skirt(Mark now, float power) {
        double[][] line = ShipPlan.WATERLINE;
        TextureAtlasSprite foam = sprites.get(0, LAST);
        for (int side = -1; side <= 1; side += 2) {
            for (int i = 0; i + 1 < line.length; i++) {
                float z0 = (float) line[i][0], z1 = (float) line[i + 1][0], w0 = (float) line[i][1] - 0.1F, w1 = (float) line[i + 1][1] - 0.1F;
                float wide0 = 0.35F + 0.75F * power * Math.max(0, (-z0 - 1) / 6), wide1 = 0.35F + 0.75F * power * Math.max(0, (-z1 - 1) / 6);
                // l'ecume reste ou est la mer : elle defile vers l'arriere
                float v = (float) (((-z0 + now.run) % 3 + 3) % 3 / TILE) + 0.125F, step = (z1 - z0) / TILE;
                quad(foam, now, -z0, side * w0, side * (w0 + wide0), 0.85F * power, 0.1F * power, v, now, -z1, side * w1, side * (w1 + wide1), 0.85F * power, 0.1F * power, v - step, 0.05);
            }
        }
    }

    // ------------------------------------------------------------------ les embruns

    /** Une goutte blanche lancee par l'etrave : elle monte, retombe et disparait en touchant l'eau. */
    static final class Drop extends TextureSheetParticle {
        private final double sea;

        Drop(ClientLevel level, double x, double y, double z, double vx, double vy, double vz) {
            super(level, x, y, z);
            xd = vx;
            yd = vy;
            zd = vz;
            sea = y - 0.1;
            lifetime = 12 + random.nextInt(10);
            quadSize = 0.05F + 0.07F * random.nextFloat();
            hasPhysics = false;
            setSprite(sprites.get(DROP, LAST));
            float t = Glow.tint() / 255F;
            setColor(t, t, t);
            setAlpha(0.9F);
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
    static void spray(ShipEntity ship, net.minecraft.util.RandomSource random) {
        float pace = ship.pace();
        Minecraft mc = Minecraft.getInstance();
        Vec3 eye = mc.gameRenderer.getMainCamera().getPosition();
        // de la cale, on les verrait passer a travers la coque
        if (sprites == null || pace < 0.22F || ShipClient.sheltered(eye.x, eye.y, eye.z)) return;
        double a = Math.toRadians(ship.getYRot()), fx = -Math.sin(a), fz = Math.cos(a);
        for (int i = 0; i < 5; i++) {
            if (random.nextFloat() > pace * 1.2F) continue;
            int side = random.nextBoolean() ? 1 : -1;
            double z = -6.8 + random.nextDouble() * 2.2, w = 1.75 + (z + 6.8) * 0.45, out = 0.09 + random.nextDouble() * 0.13, along = pace * (0.6 + random.nextDouble() * 0.3);
            Vec3 at = ship.toWorld(side * w, ShipPlan.DRAFT + 0.05, z);
            mc.particleEngine.add(new Drop((ClientLevel) ship.level(), at.x, at.y, at.z, fx * along - fz * side * out, 0.1 + random.nextDouble() * 0.13 * (0.5 + pace), fz * along + fx * side * out));
        }
    }
}
