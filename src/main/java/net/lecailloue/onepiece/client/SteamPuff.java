package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import org.joml.Vector3f;

/**
 * La vapeur du fruit de caoutchouc : une volute blanche en gros carres, qui monte en serpentant, se couche avec la vitesse et s'efface. C'est une
 * vraie particule du jeu : elle reste ou elle est nee, et les shaders l'eclairent comme un nuage.
 */
final class SteamPuff extends TextureSheetParticle {
    /** Deux volutes de six images (tools/surge.py). */
    private static final int KINDS = 2, FRAMES = 6;
    /** Apres les volutes : l'image des rubans (SteamRibbon), et celle des nuages (SteamCloud). */
    static final int RIBBON = KINDS * FRAMES, CLOUD = RIBBON + 1, LAST = CLOUD;
    static SpriteSet sprites;
    private final int kind;
    private final boolean flip;
    private final float size;

    static void register(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(OnePieceMod.STEAM.get(), set -> {
            sprites = set;
            return (type, level, x, y, z, vx, vy, vz) -> new SteamPuff(level, x, y, z, vx, vy + 0.03, vz, 1.4F, 26);
        });
    }

    /** Pour l'essai en images, ou la camera n'est pas dans la tete du joueur. */
    static boolean always;

    /** Celui qui regarde par ses propres yeux : sa vapeur passerait devant son regard. */
    static boolean blinds(net.minecraft.world.entity.Entity who) {
        Minecraft mc = Minecraft.getInstance();
        return !always && mc.getCameraEntity() == who && mc.options.getCameraType().isFirstPerson();
    }

    /** Une volute de cette taille (1 : trois quarts de bloc de haut) pour a peu pres autant de ticks. */
    static void add(double x, double y, double z, double vx, double vy, double vz, float size, int life) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null && sprites != null) mc.particleEngine.add(new SteamPuff(mc.level, x, y, z, vx, vy, vz, size, life));
    }

    private SteamPuff(ClientLevel level, double x, double y, double z, double vx, double vy, double vz, float size, int life) {
        super(level, x, y, z);
        xd = vx;
        yd = vy;
        zd = vz;
        lifetime = life + random.nextInt(8);
        kind = random.nextInt(KINDS);
        flip = random.nextBoolean();
        this.size = size * (0.8F + 0.45F * random.nextFloat());
        hasPhysics = false;
        setSprite(sprites.get(kind * FRAMES, LAST));
    }

    @Override
    public void tick() {
        xo = x;
        yo = y;
        zo = z;
        if (age++ >= lifetime) {
            remove();
            return;
        }
        move(xd, yd, zd);
        // l'air la retient : elle ne suit pas celui qui court
        xd *= 0.8;
        zd *= 0.8;
        yd = yd * 0.96 + 0.0018;
        setSprite(sprites.get(kind * FRAMES + Math.min(FRAMES - 1, age * FRAMES / lifetime), LAST));
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }

    /** Blanche meme a l'ombre et la nuit. */
    @Override
    protected int getLightColor(float partialTick) { return SurgeFx.white(super.getLightColor(partialTick)); }

    @Override
    public void render(VertexConsumer out, Camera camera, float partialTick) {
        float px = (float) (Mth.lerp(partialTick, xo, x) - camera.getPosition().x), py = (float) (Mth.lerp(partialTick, yo, y) - camera.getPosition().y), pz = (float) (Mth.lerp(partialTick, zo, z) - camera.getPosition().z);
        float life = Math.min(1, (age + partialTick) / lifetime), half = 0.36F * size * (0.62F + 0.7F * life), fade = Math.min(1, life * 7) * Math.min(1, (1 - life) * 2.6F);
        // debout, tournee vers l'oeil, couchee dans le sens oppose au mouvement
        Vector3f up = new Vector3f((float) -xd * 5, 1, (float) -zd * 5).normalize(), side = new Vector3f(up).cross(-px, -py, -pz);
        if (fade <= 0 || side.lengthSquared() < 1e-5F) return;
        side.normalize(half);
        up.mul(half);
        int light = getLightColor(partialTick);
        float left = flip ? getU1() : getU0(), right = flip ? getU0() : getU1();
        vertex(out, px + side.x - up.x, py + side.y - up.y, pz + side.z - up.z, right, getV1(), fade, light);
        vertex(out, px + side.x + up.x, py + side.y + up.y, pz + side.z + up.z, right, getV0(), fade, light);
        vertex(out, px - side.x + up.x, py - side.y + up.y, pz - side.z + up.z, left, getV0(), fade, light);
        vertex(out, px - side.x - up.x, py - side.y - up.y, pz - side.z - up.z, left, getV1(), fade, light);
    }

    private static void vertex(VertexConsumer out, float x, float y, float z, float u, float v, float fade, int light) { out.addVertex(x, y, z).setUv(u, v).setColor(1, 1, 1, fade).setLight(light); }
}
