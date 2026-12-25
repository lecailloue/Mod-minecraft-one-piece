package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import org.joml.Vector3f;

/**
 * Un ruban de vapeur blanche qui tourne autour d'un joueur comme une echarpe (la Fulgurance elastique). Une seule particule, redessinee a
 * chaque image le long d'une spirale ; quand il court, elle flotte derriere lui. C'est SurgeBody qui la tient en vie.
 */
final class SteamRibbon extends TextureSheetParticle {
    private static final int PIECES = 40;
    private final AbstractClientPlayer player;
    private final int kind;
    private final float start;
    private float force, forceO, windX, windZ, windXO, windZO;
    private boolean kept = true;

    SteamRibbon(AbstractClientPlayer player, int kind) {
        super((ClientLevel) player.level(), player.getX(), player.getY(), player.getZ());
        this.player = player;
        this.kind = kind;
        start = kind * 2.1F + random.nextFloat();
        lifetime = Integer.MAX_VALUE;
        hasPhysics = false;
        setSprite(SteamPuff.sprites.get(SteamPuff.RIBBON, SteamPuff.LAST));
    }

    /** A chaque tick, tant que la forme dure : la vitesse du joueur, dont le ruban garde la trace. */
    void keep(float windX, float windZ) {
        kept = true;
        // au-dela d'une course, il ne s'allonge plus
        float k = Math.min(1, 0.72F / Math.max(0.01F, Mth.sqrt(windX * windX + windZ * windZ)));
        this.windX = windX * k;
        this.windZ = windZ * k;
    }

    @Override
    public void tick() {
        xo = x;
        yo = y;
        zo = z;
        age++;
        setPos(player.getX(), player.getY(), player.getZ());
        forceO = force;
        windXO = windX;
        windZO = windZ;
        // plus personne ne le retient : il s'efface
        force = Mth.clamp(force + (kept ? 0.14F : -0.16F), 0, 1);
        if (!kept && force <= 0 || player.isRemoved()) remove();
        kept = false;
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    @Override
    protected int getLightColor(float partialTick) { return SurgeFx.white(super.getLightColor(partialTick)); }

    @Override
    public AABB getRenderBoundingBox(float partialTicks) { return player.getBoundingBox().inflate(2.5); }

    /** Son milieu, porte par la taille du joueur et par le vent de sa course. */
    private Vector3f middle(float s, float time, float blowX, float blowZ, float tall, float yaw) {
        Vector3f p = new Vector3f(SuppleMoves.ribbon(kind, s, time, start)).mul(tall);
        // le plus haut suit son dos, les autres tournent librement
        if (kind == 2) p.rotateY((180 - yaw) * Mth.DEG_TO_RAD);
        float drag = s * s * 3.4F;
        return p.add(-blowX * drag, 0, -blowZ * drag);
    }

    @Override
    public void render(VertexConsumer out, Camera camera, float partialTick) {
        float power = Mth.lerp(partialTick, forceO, force), time = age + partialTick, tall = player.getScale();
        if (power <= 0.02F || player.isInvisible() || SteamPuff.blinds(player)) return;
        float px = (float) (Mth.lerp(partialTick, player.xOld, player.getX()) - camera.getPosition().x), py = (float) (Mth.lerp(partialTick, player.yOld, player.getY()) - camera.getPosition().y),
                pz = (float) (Mth.lerp(partialTick, player.zOld, player.getZ()) - camera.getPosition().z);
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot), blowX = Mth.lerp(partialTick, windXO, windX), blowZ = Mth.lerp(partialTick, windZO, windZ);
        int light = getLightColor(partialTick), flow = (int) (time * 0.55F) * 2;
        Vector3f last = null, lastSide = null;
        float lastFade = 0;
        for (int i = 0; i <= PIECES; i++) {
            float s = i / (float) PIECES * (0.35F + 0.65F * power), wide = SuppleMoves.ribbonWidth(s) * tall;
            Vector3f at = middle(s, time, blowX, blowZ, tall, yaw), way = middle(s + 0.012F, time, blowX, blowZ, tall, yaw).sub(at);
            at.add(px, py, pz);
            Vector3f side = way.cross(-at.x, -at.y, -at.z);
            if (side.lengthSquared() < 1e-9F) continue;
            side.normalize(wide);
            // vu dans son axe, il changerait de cote d'un morceau a l'autre
            if (lastSide != null && side.dot(lastSide) < 0) side.negate();
            float fade = power * Math.min(1, s * 7) * Math.min(1, (1 - s) * 6);
            if (last != null) {
                // deux points de l'image par morceau ; elle coule le long du ruban
                int from = Math.floorMod(i * 2 - flow, 32);
                float u0 = Mth.lerp(from / 32F, getU0(), getU1()), u1 = Mth.lerp((from + 2) / 32F, getU0(), getU1());
                vertex(out, at, side, 1, u1, getV0(), fade, light);
                vertex(out, at, side, -1, u1, getV1(), fade, light);
                vertex(out, last, lastSide, -1, u0, getV1(), lastFade, light);
                vertex(out, last, lastSide, 1, u0, getV0(), lastFade, light);
            }
            last = at;
            lastSide = side;
            lastFade = fade;
        }
    }

    private static void vertex(VertexConsumer out, Vector3f at, Vector3f side, int sign, float u, float v, float fade, int light) {
        out.addVertex(at.x + side.x * sign, at.y + side.y * sign, at.z + side.z * sign).setUv(u, v).setColor(1, 1, 1, fade).setLight(light);
    }
}
