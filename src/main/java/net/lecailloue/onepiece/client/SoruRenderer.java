package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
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

/** Un bloc avec un visage (+z dans son repere), et ce que son ame lui donne : flammes, orage, sabres ou ailes. Modeles homie_* : voir tools/voxel/homies.py. */
public class SoruRenderer extends EntityRenderer<SoruEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] FIRE = names("couronne", "braise_", 9), IMPACT = {"impact"}, STORM = storm(), GUARD = names("aureole", "eclat_", 8);

    public SoruRenderer(EntityRendererProvider.Context context) { super(context); }

    private static String[] names(String first, String rest, int count) {
        String[] names = new String[count + 1];
        names[0] = first;
        for (int i = 1; i <= count; i++) names[i] = rest + i;
        return names;
    }

    private static String[] storm() {
        String[] names = new String[14];
        names[0] = "nuage";
        for (int i = 1; i <= 4; i++) names[i] = "arc_" + i;
        for (int i = 1; i <= 9; i++) names[4 + i] = "pluie_" + i;
        return names;
    }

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

    /** Ce que l'ame donne au bloc, dans un repere dont l'avant est -Z. */
    private static void soul(SoruEntity homie, float age, float since, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (homie.soul()) {
            case PROMETHEUS -> new ZoanShot("homie_fire").play("brule", age, 1).draw(pose, 1, buffers, BRIGHT, FIRE);
            case ZEUS -> {
                pose.translate(0, -0.12F, 0);
                new ZoanShot("homie_storm").play("gronde", age, 1).draw(pose, 1, buffers, light, STORM);
            }
            case NAPOLEON -> {
                ZoanShot officer = new ZoanShot("homie_blade");
                if (since < 9) officer.play("tranche", since, 1).draw(pose, 1, buffers, light, "shako", "epaulette_right", "epaulette_left", "sabre_right", "sabre_left", "taille");
                else officer.play("garde", age, 1).draw(pose, 1, buffers, light, "shako", "epaulette_right", "epaulette_left", "sabre_right", "sabre_left");
            }
            case GUARDIAN -> {
                ZoanShot guard = new ZoanShot("homie_guard").play("veille", age, 1);
                guard.draw(pose, 1, buffers, light, GUARD);
                guard.draw(pose, 1, buffers, light, "aile_right", "aile_left");
                if (since < 16) new ZoanShot("homie_guard").play("pulse", since, 1).draw(pose, 2, buffers, BRIGHT, "onde");
            }
        }
    }

    @Override
    public void render(SoruEntity homie, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = homie.tickCount + partialTick, since = homie.tickCount - homie.struck + partialTick;
        float bob = Mth.sin(age * 0.12F + homie.getId()) * 0.08F;
        pose.pushPose();
        pose.translate(0, bob, 0);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-homie.getYRot()));
        Boxes.draw(pose, buffers, light, homie.block(), 0, 0.45F, 0, 0.9F, 0.9F, 0.9F);
        face(homie, age, pose, buffers, light);
        pose.popPose();
        pose.pushPose();
        ZoanShot.face(pose, homie.getYRot(), 0);
        soul(homie, age, since, pose, buffers, light);
        pose.popPose();

        // l'attaque a distance : la boule file vers sa cible, ou l'eclair la relie au nuage
        Vec3 here = homie.getPosition(partialTick).add(0, bob, 0), middle = new Vec3(0, 0.45, 0);
        Entity target = homie.aux() == 0 ? null : homie.level().getEntity(homie.aux());
        if (target != null && homie.value() > 0) {
            Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0).subtract(here);
            if (homie.soul() == SoruEntity.Soul.PROMETHEUS) {
                Vec3 way = to.subtract(middle), at = middle.add(way.scale(Math.min(1, (homie.value() + partialTick) / 8)));
                pose.pushPose();
                pose.translate(at.x, at.y, at.z);
                ZoanShot.face(pose, ZoanShot.yaw(way.x, way.z), (float) (Mth.atan2(-way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG));
                new ZoanShot("homie_fire").play("brule", age * 1.5F, 1).draw(pose, 0.8F, buffers, BRIGHT, "boule", "trainee");
                pose.popPose();
            } else {
                storm(pose, buffers, new Vec3(0, -0.2, 0), target.getPosition(partialTick).add(0, target.getBbHeight() + 5, 0).subtract(here), (int) (age / 2));
            }
        }
        if (since < 10 && homie.where != Vec3.ZERO) {
            Vec3 at = homie.where.subtract(here);
            pose.pushPose();
            if (homie.soul() == SoruEntity.Soul.PROMETHEUS) {
                pose.translate(at.x, at.y + homie.tall / 2, at.z);
                new ZoanShot("homie_fire").play("explose", since, 1).draw(pose, 0.85F, buffers, BRIGHT, IMPACT);
            } else if (homie.soul() == SoruEntity.Soul.ZEUS) {
                pose.translate(at.x, at.y, at.z);
                new ZoanShot("homie_storm").play("tombe", since, 1).draw(pose, 1.1F, buffers, BRIGHT, "foudre_1", "foudre_2", "choc");
            }
            pose.popPose();
        }
        pose.popPose();
        super.render(homie, yaw, partialTick, pose, buffers, light);
    }

    /** Un eclair fait de troncons d'un bloc, qui saute d'un point a l'autre. */
    private static void storm(PoseStack pose, MultiBufferSource buffers, Vec3 from, Vec3 to, int seed) {
        ZoanShot bolt = new ZoanShot("homie_storm");
        int count = Mth.clamp((int) Math.round(from.distanceTo(to) / 1.4), 2, 14);
        Vec3 last = from;
        for (int i = 1; i <= count; i++) {
            double off = i == count ? 0 : 0.55;
            Vec3 next = from.lerp(to, i / (double) count).add((hash(seed + i * 3) - 0.5) * off, (hash(seed + i * 5) - 0.5) * off, (hash(seed + i * 7) - 0.5) * off);
            bolt.span(pose, last, next, 0.8F, buffers, BRIGHT, "troncon_" + ((seed + i) % 3 + 1));
            last = next;
        }
    }

    private static float hash(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 5.7F) * 43758.547F); }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(SoruEntity homie) { return TextureAtlas.LOCATION_BLOCKS; }
}
