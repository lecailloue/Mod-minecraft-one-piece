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
    static final int KINDS = 3;
    private static final int PIECES = 22;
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
        setSprite(SteamPuff.sprites.get(SteamPuff.LAST, SteamPuff.LAST));
    }

    /** A chaque tick, tant que la forme dure : la vitesse du joueur, dont le ruban garde la trace. */
    void keep(float windX, float windZ) {
        kept = true;
        this.windX = windX;
        this.windZ = windZ;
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

    /** Le milieu du ruban, de son debut (0) a sa pointe (1), par rapport aux pieds du joueur. */
    private Vector3f middle(float s, float time, float blowX, float blowZ, float tall) {
        float round, wide, high;
        switch (kind) {
            // autour des jambes, dans un sens ; autour du torse, dans l'autre ; et des epaules jusqu'au-dessus de la tete
            case 0 -> {
                round = start + time * 0.15F + s * 4.2F;
                wide = 0.42F + 0.34F * s;
                high = 0.12F + 0.85F * s;
            }
            case 1 -> {
                round = start - time * 0.12F - s * 4.6F;
                wide = 0.52F + 0.26F * s + 0.06F * Mth.sin(time * 0.09F);
                high = 0.72F + 0.62F * s;
            }
            default -> {
                round = start + time * 0.13F + s * 3.9F;
                wide = 0.62F - 0.14F * s + 0.3F * s * s;
                high = 1.2F + 0.95F * s;
            }
        }
        high += 0.07F * Mth.sin(time * 0.21F + s * 8);
        float drag = s * s * 3.4F;
        return new Vector3f(Mth.cos(round) * wide * tall - blowX * drag, high * tall, Mth.sin(round) * wide * tall - blowZ * drag);
    }

    @Override
    public void render(VertexConsumer out, Camera camera, float partialTick) {
        float power = Mth.lerp(partialTick, forceO, force), time = age + partialTick, tall = player.getScale();
        if (power <= 0.02F || player.isInvisible() || SteamPuff.blinds(player)) return;
        float px = (float) (Mth.lerp(partialTick, player.xOld, player.getX()) - camera.getPosition().x), py = (float) (Mth.lerp(partialTick, player.yOld, player.getY()) - camera.getPosition().y),
                pz = (float) (Mth.lerp(partialTick, player.zOld, player.getZ()) - camera.getPosition().z);
        float blowX = Mth.lerp(partialTick, windXO, windX), blowZ = Mth.lerp(partialTick, windZO, windZ);
        int light = getLightColor(partialTick), flow = (int) (time * 0.55F) * 2;
        Vector3f last = null, lastSide = null;
        float lastFade = 0;
        for (int i = 0; i <= PIECES; i++) {
            float s = i / (float) PIECES * (0.35F + 0.65F * power), wide = 0.03F + 0.2F * (float) Math.pow(Math.max(0, Mth.sin(Mth.PI * Mth.clamp(s * 1.03F + 0.03F, 0, 1))), 0.7) * tall;
            Vector3f at = middle(s, time, blowX, blowZ, tall), way = middle(s + 0.02F, time, blowX, blowZ, tall).sub(at);
            at.add(px, py, pz);
            Vector3f side = way.cross(-at.x, -at.y, -at.z);
            if (side.lengthSquared() < 1e-9F) continue;
            side.normalize(wide);
            float fade = power * Math.min(1, s * 7) * Math.min(1, (1 - s) * 3.2F);
            if (last != null) {
                // quatre points de l'image par morceau ; elle coule le long du ruban
                int from = Math.floorMod(i * 4 - flow, 32);
                float u0 = Mth.lerp(from / 32F, getU0(), getU1()), u1 = Mth.lerp((from + 4) / 32F, getU0(), getU1());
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
