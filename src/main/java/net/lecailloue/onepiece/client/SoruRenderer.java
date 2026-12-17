package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.SoruEntity;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.Random;

import static net.lecailloue.onepiece.client.Mesh.v;

/** Un bloc avec un visage, et les attributs de son ame. Dans le repere dessine, +z est la face. */
public class SoruRenderer extends EntityRenderer<SoruEntity> {
    public SoruRenderer(EntityRendererProvider.Context context) { super(context); }

    private static void box(PoseStack pose, MultiBufferSource buffers, int light, Block block,
                            float x, float y, float z, float width, float height, float depth) {
        Boxes.draw(pose, buffers, light, block.defaultBlockState(), x, y, z, width, height, depth);
    }

    /** Un morceau de visage, plat sur la face du bloc, eventuellement penche (degres, sens inverse des aiguilles). */
    private static void part(PoseStack pose, MultiBufferSource buffers, int light, Block block,
                             float x, float y, float width, float height, float angle, int layer) {
        pose.pushPose();
        pose.translate(x, y, 0.462F + layer * 0.014F);
        pose.mulPose(Axis.ZP.rotationDegrees(angle));
        box(pose, buffers, light, block, 0, 0, 0, width, height, 0.028F);
        pose.popPose();
    }

    /** Promethee : arrogant et furieux, la gueule pleine de crocs et de braises. */
    private static void prometheusFace(PoseStack pose, MultiBufferSource buffers, int light, boolean blink, boolean attacking) {
        int glow = LightTexture.FULL_BRIGHT;
        for (int side = -1; side <= 1; side += 2) {
            if (!blink) {
                part(pose, buffers, glow, Blocks.YELLOW_CONCRETE, side * 0.2F, 0.565F, 0.24F, 0.1F, side * 15, 0);
                part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.17F, 0.56F, 0.045F, 0.095F, side * 15, 1);
            }
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.21F, 0.665F, 0.36F, 0.095F, side * 24, 2);
        }
        float open = attacking ? 0.33F : 0.23F;
        float middle = 0.25F;
        part(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, middle, 0.58F, open, 0, 0);
        part(pose, buffers, glow, Blocks.MAGMA_BLOCK, 0, middle - open * 0.18F, 0.46F, open * 0.42F, 0, 1);
        for (int i = 0; i < 4; i++) {
            float x = -0.195F + i * 0.13F;
            float fang = i == 0 || i == 3 ? 0.11F : 0.065F;
            part(pose, buffers, light, Blocks.WHITE_CONCRETE, x, middle + open / 2 - fang / 2, 0.06F, fang, 0, 2);
            if (i < 3) part(pose, buffers, light, Blocks.WHITE_CONCRETE, x + 0.065F, middle - open / 2 + 0.03F, 0.055F, 0.06F, 0, 2);
        }
        // les coins de la bouche tombent
        for (int side = -1; side <= 1; side += 2) {
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.32F, middle - 0.07F, 0.13F, 0.07F, -side * 40, 0);
        }
    }

    /** Zeus : vieux grincheux, gros sourcils de nuage, moustache et moue. */
    private static void zeusFace(PoseStack pose, MultiBufferSource buffers, int light, boolean blink, boolean attacking) {
        int glow = LightTexture.FULL_BRIGHT;
        for (int side = -1; side <= 1; side += 2) {
            if (!blink) {
                part(pose, buffers, glow, Blocks.YELLOW_CONCRETE, side * 0.19F, 0.555F, 0.15F, 0.075F, 0, 0);
                part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.17F, 0.55F, 0.05F, 0.07F, 0, 1);
            }
            // paupiere lourde, puis sourcil broussailleux
            part(pose, buffers, light, Blocks.GRAY_CONCRETE, side * 0.19F, 0.605F, 0.2F, 0.05F, side * 10, 2);
            part(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.21F, 0.68F, 0.38F, 0.12F, side * 19, 3);
            part(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.39F, 0.745F, 0.13F, 0.08F, side * 40, 4);
            // moustache tombante
            part(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.15F, 0.37F, 0.3F, 0.1F, -side * 24, 3);
            part(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.31F, 0.26F, 0.08F, 0.17F, side * 12, 4);
        }
        // un nez rond au-dessus de la moustache
        part(pose, buffers, light, Blocks.LIGHT_GRAY_CONCRETE, 0, 0.455F, 0.13F, 0.13F, 0, 4);
        part(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, 0.21F, 0.26F, attacking ? 0.17F : 0.055F, 0, 0);
        if (attacking) part(pose, buffers, glow, Blocks.YELLOW_CONCRETE, 0.05F, 0.23F, 0.05F, 0.13F, -25, 1);
        for (int side = -1; side <= 1; side += 2) {
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.15F, 0.18F, 0.09F, 0.05F, -side * 40, 0);
        }
    }

    /** Napoleon : un general severe, balafre, moustache noire, machoire serree. */
    private static void napoleonFace(PoseStack pose, MultiBufferSource buffers, int light, boolean blink) {
        for (int side = -1; side <= 1; side += 2) {
            if (!blink) {
                part(pose, buffers, LightTexture.FULL_BRIGHT, Blocks.WHITE_CONCRETE, side * 0.19F, 0.56F, 0.19F, 0.09F, side * 8, 0);
                part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.17F, 0.557F, 0.06F, 0.08F, 0, 1);
            }
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.2F, 0.655F, 0.34F, 0.08F, side * 19, 2);
            // moustache en guidon
            part(pose, buffers, light, Blocks.BLACK_WOOL, side * 0.13F, 0.335F, 0.27F, 0.09F, -side * 9, 3);
            part(pose, buffers, light, Blocks.BLACK_WOOL, side * 0.3F, 0.365F, 0.11F, 0.06F, side * 42, 3);
            // plis aux joues
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.34F, 0.45F, 0.025F, 0.14F, side * 22, 0);
        }
        // la balafre en travers de l'oeil
        part(pose, buffers, light, Blocks.RED_CONCRETE, -0.22F, 0.57F, 0.04F, 0.4F, -24, 3);
        part(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, 0.21F, 0.34F, 0.045F, 0, 0);
        part(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, 0.13F, 0.14F, 0.03F, 0, 0);
    }

    /** Le gardien : un ancien, impassible, yeux mi-clos lumineux et longue barbe. */
    private static void guardianFace(PoseStack pose, MultiBufferSource buffers, int light, boolean blink) {
        int glow = LightTexture.FULL_BRIGHT;
        for (int side = -1; side <= 1; side += 2) {
            if (!blink) part(pose, buffers, glow, Blocks.SEA_LANTERN, side * 0.19F, 0.555F, 0.2F, 0.055F, side * 7, 0);
            part(pose, buffers, light, Blocks.BLACK_CONCRETE, side * 0.19F, 0.6F, 0.25F, 0.045F, side * 7, 1);
            // longs sourcils qui retombent
            part(pose, buffers, light, Blocks.LIGHT_GRAY_WOOL, side * 0.2F, 0.665F, 0.32F, 0.075F, -side * 6, 2);
            part(pose, buffers, light, Blocks.LIGHT_GRAY_WOOL, side * 0.4F, 0.56F, 0.07F, 0.2F, side * 10, 3);
            part(pose, buffers, light, Blocks.WHITE_WOOL, side * 0.14F, 0.33F, 0.27F, 0.09F, -side * 28, 4);
        }
        // nez droit, bouche close, barbe sous le bloc et marque au front
        part(pose, buffers, light, Blocks.LIGHT_GRAY_CONCRETE, 0, 0.46F, 0.09F, 0.19F, 0, 3);
        part(pose, buffers, light, Blocks.BLACK_CONCRETE, 0, 0.275F, 0.22F, 0.04F, 0, 0);
        part(pose, buffers, light, Blocks.WHITE_WOOL, 0, 0.15F, 0.48F, 0.18F, 0, 2);
        part(pose, buffers, light, Blocks.WHITE_WOOL, 0, 0.0F, 0.32F, 0.16F, 0, 2);
        part(pose, buffers, light, Blocks.WHITE_WOOL, 0, -0.14F, 0.17F, 0.15F, 0, 2);
        part(pose, buffers, glow, Blocks.GOLD_BLOCK, 0, 0.785F, 0.1F, 0.1F, 45, 1);
    }

    private static void face(SoruEntity homie, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        // chacun cligne des yeux a son rythme
        boolean blink = (age + homie.getId() * 17) % 90 < 4;
        boolean attacking = homie.aux() != 0;
        switch (homie.soul()) {
            case PROMETHEUS -> prometheusFace(pose, buffers, light, blink, attacking);
            case ZEUS -> zeusFace(pose, buffers, light, blink, attacking);
            case NAPOLEON -> napoleonFace(pose, buffers, light, blink);
            case GUARDIAN -> guardianFace(pose, buffers, light, blink);
        }
    }

    private static final Mesh ORB = Mesh.ball(1, 1, 1, 10, 0, 1, false);
    private static final Mesh PUFF = Mesh.ball(1, 0.72F, 1, 9, 0.12F, 95, false);
    private static final Mesh FLAME = Mesh.horn(v(0, 0, 0), v(0.3F, 0.02F, 0), v(0.46F, 0.24F, 0), 0.13F, 8);
    private static final Mesh FLAME_HEART = Mesh.horn(v(0, 0, 0), v(0.2F, 0.01F, 0), v(0.3F, 0.15F, 0), 0.075F, 8);
    private static final Mesh HAT = hat(0);
    private static final Mesh HAT_TRIM = hat(1);
    private static final Mesh BADGE = Mesh.ball(0.11F, 0.11F, 0.05F, 8, 0, 1, false);
    private static final Mesh SWORD = Mesh.blade(new Vector3f[]{v(0, 0.18F, 0), v(0, 0.5F, 0), v(0, 1.15F, 0), v(0, 1.45F, 0)},
            new float[]{0.075F, 0.085F, 0.065F, 0}, v(0, 0, 1), 0.04F);
    private static final Mesh GRIP = Mesh.cone(v(0, -0.14F, 0), v(0, 0.18F, 0), 0.045F, 0.045F, 8, false);
    private static final Mesh CROSSGUARD = Mesh.tube(Mesh.curve(v(-0.24F, 0.26F, 0), v(0, 0.1F, 0), v(0.24F, 0.26F, 0), 8),
            Mesh.taper(9, 0.04F, 0.04F), 8, false);
    private static final Mesh HALO = Mesh.torus(0.43F, 0.045F, 36, 8);
    private static final Mesh FEATHER = Mesh.leaf(v(0, 0, 0), v(0.38F, 0.12F, 0), v(0.78F, -0.02F, 0), 0.1F, v(0, 0, 1), 0.04F);

    /** Le bicorne : une coiffe haute au milieu qui retombe en deux pointes ; version 1 : le galon dore. */
    private static Mesh hat(int trim) {
        int slices = 17;
        Vector3f[][] rings = new Vector3f[slices][8];
        for (int i = 0; i < slices; i++) {
            float s = i / 8F - 1;
            float body = Math.max(0, 1 - s * s);
            float high = trim == 0 ? 0.04F + 0.42F * (float) Math.pow(body, 0.8) : 0.05F;
            float deep = (trim == 0 ? 0.03F + 0.27F * Mth.sqrt(body) : 0.04F + 0.29F * Mth.sqrt(body));
            float base = 0.04F * s * s;
            for (int k = 0; k < 8; k++) {
                float a = k * Mth.TWO_PI / 8;
                rings[i][k] = v(s * 0.74F, base + high * 0.5F + Mth.sin(a) * high * 0.5F, -Mth.cos(a) * deep);
            }
        }
        return Mesh.loft(rings, false, 1, 3);
    }

    private static void soul(SoruEntity.Soul soul, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (soul) {
            case PROMETHEUS -> {
                // une couronne de flammes qui ondulent
                for (int i = 0; i < 9; i++) {
                    pose.pushPose();
                    pose.translate(0, 0.45, -0.08);
                    pose.mulPose(Axis.ZP.rotationDegrees(i * 40 + age * 4));
                    pose.translate(0.56, 0, 0);
                    float flicker = 0.85F + 0.3F * Mth.sin(age * 0.45F + i * 2);
                    pose.scale(flicker, 1 + 0.3F * Mth.sin(age * 0.7F + i), 1);
                    Shapes.shine(FLAME, pose, buffers, 0xF0FF7A14);
                    Shapes.shine(FLAME_HEART, pose, buffers, 0xFFFFE060);
                    pose.popPose();
                }
            }
            case ZEUS -> {
                // un nuage d'orage sous le bloc, avec de petits eclairs
                for (int i = 0; i < 8; i++) {
                    float angle = i * Mth.TWO_PI / 8 + age * 0.03F;
                    float size = 0.24F + (i % 3) * 0.06F;
                    pose.pushPose();
                    pose.translate(Mth.cos(angle) * 0.52F, -0.1F + Mth.sin(age * 0.15F + i) * 0.05F, Mth.sin(angle) * 0.42F);
                    pose.scale(size, size, size);
                    Shapes.tinted(PUFF, pose, buffers, Shapes.PLAIN, light, i % 2 == 0 ? 0xFFB9BEC9 : 0xFF70758A);
                    pose.popPose();
                }
                for (int i = 0; i < 3; i++) {
                    float x = Mth.sin((int) (age / 3) * 5.1F + i * 2) * 0.6F;
                    lightning(pose, buffers, v(x, -0.2F, 0.18F * i), v(x + 0.12F, -0.72F, 0.18F * i), 4, 0.09F, 0.028F, i + (int) (age / 3));
                }
            }
            case NAPOLEON -> {
                // le bicorne et son sabre
                pose.pushPose();
                pose.translate(0, 0.9F, 0);
                Shapes.tinted(HAT, pose, buffers, Shapes.PLAIN, light, 0xFF17171C);
                Shapes.tinted(HAT_TRIM, pose, buffers, Shapes.PLAIN, light, 0xFFD9AE2C);
                pose.translate(0, 0.22F, 0.31F);
                Shapes.tinted(BADGE, pose, buffers, Shapes.PLAIN, light, 0xFFF3CC40);
                pose.popPose();
                pose.pushPose();
                pose.translate(0.75, 0.45, 0.1);
                pose.mulPose(Axis.XP.rotationDegrees(55 + Mth.sin(age * 0.25F) * 25));
                Shapes.solid(SWORD, pose, buffers, Shapes.EDGE, light);
                Shapes.tinted(GRIP, pose, buffers, Shapes.PLAIN, light, 0xFF5A3018);
                pose.translate(0, -0.06F, 0);
                Shapes.tinted(CROSSGUARD, pose, buffers, Shapes.PLAIN, light, 0xFFD9AE2C);
                pose.popPose();
            }
            case GUARDIAN -> {
                // une aureole et deux ailes de plumes
                pose.pushPose();
                pose.translate(0, 1.18, 0);
                pose.mulPose(Axis.XP.rotationDegrees(90));
                Shapes.shine(HALO, pose, buffers, 0xF0FFE7A0);
                pose.popPose();
                float flap = Mth.sin(age * 0.3F) * 20;
                for (int side = -1; side <= 1; side += 2) {
                    pose.pushPose();
                    pose.translate(side * 0.44, 0.58, -0.2);
                    pose.scale(side, 1, 1);
                    pose.mulPose(Axis.ZP.rotationDegrees(14 + flap));
                    for (int i = 0; i < 5; i++) {
                        pose.pushPose();
                        pose.translate(0, -i * 0.045F, -i * 0.012F);
                        pose.mulPose(Axis.ZP.rotationDegrees(24 - i * 17));
                        float length = 1 - i * 0.11F;
                        pose.scale(length, length, 1);
                        Shapes.tinted(FEATHER, pose, buffers, Shapes.PLAIN, light, i % 2 == 0 ? 0xFFF7F7FB : 0xFFE0E3EE);
                        pose.popPose();
                    }
                    pose.popPose();
                }
            }
        }
    }

    /** Un eclair en zigzag : coeur blanc et halo jaune, avec des branches. */
    private static void lightning(PoseStack pose, MultiBufferSource buffers, Vector3f from, Vector3f to, int pieces,
                                  float spread, float width, int seed) {
        Random random = new Random(seed);
        Vector3f[] path = new Vector3f[pieces + 1];
        for (int i = 0; i <= pieces; i++) {
            path[i] = new Vector3f(from).lerp(to, i / (float) pieces);
            if (i > 0 && i < pieces) {
                path[i].add((random.nextFloat() - 0.5F) * spread * 2, (random.nextFloat() - 0.5F) * spread * 2,
                        (random.nextFloat() - 0.5F) * spread * 2);
            }
        }
        VertexConsumer glow = Shapes.glow(buffers);
        for (int i = 0; i < pieces; i++) {
            Shapes.stroke(glow, pose.last(), path[i], path[i + 1], width * 3.2F, 0x90FFD818);
            Shapes.stroke(glow, pose.last(), path[i], path[i + 1], width, 0xFFFFFDE0);
            if (pieces > 6 && i % 4 == 2) {
                Vector3f branch = new Vector3f(path[i]).add((random.nextFloat() - 0.5F) * spread * 5,
                        -random.nextFloat() * spread * 3, (random.nextFloat() - 0.5F) * spread * 5);
                Shapes.stroke(glow, pose.last(), path[i], branch, width * 1.4F, 0xE0FFE850);
            }
        }
    }

    @Override
    public void render(SoruEntity homie, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = homie.tickCount + partialTick;
        float bob = Mth.sin(age * 0.12F + homie.getId()) * 0.08F;
        pose.pushPose();
        pose.translate(0, bob, 0);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-homie.getYRot()));
        Boxes.draw(pose, buffers, light, homie.block(), 0, 0.45F, 0, 0.9F, 0.9F, 0.9F);
        face(homie, age, pose, buffers, light);
        soul(homie.soul(), age, pose, buffers, light);
        pose.popPose();

        // l'attaque a distance en cours
        Entity target = homie.aux() == 0 ? null : homie.level().getEntity(homie.aux());
        if (target != null && homie.value() > 0) {
            Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0)
                    .subtract(homie.getPosition(partialTick)).subtract(0, 0.45, 0);
            pose.translate(0, 0.45, 0);
            if (homie.soul() == SoruEntity.Soul.PROMETHEUS) {
                Vector3f ball = to.scale(Math.min(1, (homie.value() + partialTick) / 8)).toVector3f();
                Vector3f back = new Vector3f(ball).normalize().negate();
                pose.translate(ball.x, ball.y, ball.z);
                // la trainee de feu
                Shapes.shine(Mesh.horn(v(0, 0, 0), new Vector3f(back).mul(0.8F).add(0, 0.2F, 0), new Vector3f(back).mul(1.9F),
                        0.34F, 10), pose, buffers, 0x90FF5A08);
                pose.mulPose(Axis.YP.rotationDegrees(age * 25));
                pose.mulPose(Axis.XP.rotationDegrees(age * 31));
                pose.scale(0.2F, 0.2F, 0.2F);
                Shapes.shine(ORB, pose, buffers, 0xFFFFF4B0);
                pose.scale(1.55F, 1.55F, 1.55F);
                Shapes.shine(PUFF, pose, buffers, 0xC0FF9A18);
                pose.scale(1.3F, 1.3F, 1.3F);
                Shapes.shine(PUFF, pose, buffers, 0x70FF3A08);
            } else {
                // un eclair du nuage a la cible
                lightning(pose, buffers, v(0, -0.4F, 0), to.toVector3f(), 14, 0.34F, 0.06F, (int) (age / 2));
            }
        }
        pose.popPose();
        super.render(homie, yaw, partialTick, pose, buffers, light);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(SoruEntity homie) { return TextureAtlas.LOCATION_BLOCKS; }
}
