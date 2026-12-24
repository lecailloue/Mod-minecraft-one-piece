package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.GuraEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Ce qu'on voit des seismes : l'air qui se brise comme une vitre, les ondes de choc et le sol qui se souleve. Modeles quake_* : voir tools/voxel/seismes.py. */
public class GuraRenderer extends EntityRenderer<GuraEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;

    public GuraRenderer(EntityRendererProvider.Context context) { super(context); }

    private static float chance(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 4.1F) * 43758.547F); }

    /** L'air se brise sur ce rayon (en blocs) : il casse en trois coups, tient "hold" ticks de plus, puis tombe en morceaux. */
    private static void crack(PoseStack pose, MultiBufferSource buffers, float radius, float age, float hold, float roll) {
        float t = age < 8 ? age : age < 8 + hold ? 8 + 0.35F * Mth.sin(age * 1.7F) : age - hold;
        if (age < 0 || t >= 15) return;
        pose.pushPose();
        pose.mulPose(Axis.ZP.rotationDegrees(roll));
        // le modele a quarante pixels de rayon
        new ZoanShot("quake_crack").play("brise", t, 1).draw(pose, radius * 16 / 40, buffers, BRIGHT);
        pose.popPose();
    }

    /** La sphere de seisme, de ce rayon en blocs. */
    static void orb(PoseStack pose, MultiBufferSource buffers, float radius, float age) {
        if (radius > 0.03F) new ZoanShot("quake_orb").play("vibre", age, 1).draw(pose, radius * 2, buffers, BRIGHT);
    }

    /** Un cercle d'onde qui court au ras du sol. */
    private static void ring(PoseStack pose, MultiBufferSource buffers, float radius, float high, float broad, float age) {
        if (radius < 0.6F || high < 0.05F) return;
        ZoanShot shot = new ZoanShot("quake_wave").play("tourne", age, 1);
        int count = Mth.clamp(Math.round(Mth.TWO_PI * radius / broad), 8, 56);
        float wide = Mth.TWO_PI * radius / count;
        for (int i = 0; i < count; i++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(360F * i / count));
            pose.translate(0, 0.02F, -radius);
            pose.scale(wide, high * (0.8F + 0.4F * chance(i)), broad);
            shot.draw(pose, 1, buffers, BRIGHT, "houle");
            pose.popPose();
        }
    }

    /** Dessine le bloc de surface d'une colonne, souleve de "height" blocs : la terre fait une vague. */
    private static void heave(PoseStack pose, MultiBufferSource buffers, Level level, Vec3 here, int x, int z, float height) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Mth.floor(here.y) + 3, z);
        for (int i = 0; i < 12; i++, pos.move(0, -1, 0)) {
            BlockState state = level.getBlockState(pos);
            if (state.getRenderShape() != RenderShape.MODEL || state.getCollisionShape(level, pos).isEmpty()) continue;
            pose.pushPose();
            pose.translate(x - here.x, pos.getY() + height - here.y, z - here.z);
            Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers,
                    LevelRenderer.getLightColor(level, pos.above()), OverlayTexture.NO_OVERLAY);
            pose.popPose();
            return;
        }
    }

    @Override
    public void render(GuraEntity quake, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = quake.tickCount + partialTick;
        Vec3 here = quake.getPosition(partialTick);
        int seed = quake.getId();
        pose.pushPose();
        switch (quake.kind()) {
            case PUNCH -> {
                ZoanShot.face(pose, quake.getYRot(), quake.getXRot());
                crack(pose, buffers, 1.35F, age * 1.5F, 0, 77 * seed);
            }
            case SHOCK -> {
                ZoanShot.face(pose, quake.getYRot(), quake.getXRot());
                // par ses propres yeux, la premiere cassure ne cache pas l'onde
                Minecraft mc = Minecraft.getInstance();
                boolean eyes = mc.player != null && quake.ownerId() == mc.player.getId() && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == mc.player;
                crack(pose, buffers, eyes ? 2.1F : 4, age, eyes ? 0 : 3, 0);
                float distance = (age - GuraEntity.SHOCK_START) * GuraEntity.SHOCK_SPEED;
                for (int i = 0; i < 3; i++) {
                    float d = distance - i * 2.4F;
                    if (d <= 0 || d > GuraEntity.SHOCK_RANGE) continue;
                    // l'anneau est fait avec deux blocs de rayon
                    float size = GuraEntity.shockRadius(d) * quake.zone() / 2 * (1 - 0.14F * i);
                    pose.pushPose();
                    pose.translate(0, 0, -d);
                    pose.scale(size, size, Math.min(size, 1.3F));
                    new ZoanShot("quake_wave").play("tourne", age + 3 * i, 1).draw(pose, 1, buffers, BRIGHT, "onde");
                    pose.popPose();
                }
                // sur son passage, l'air se brise encore
                for (float at = 4; at < GuraEntity.SHOCK_RANGE; at += 5) {
                    pose.pushPose();
                    pose.translate(0, 0, -at);
                    crack(pose, buffers, GuraEntity.shockRadius(at) * quake.zone() * 0.95F, (distance - at) / GuraEntity.SHOCK_SPEED, 0, 63 * at);
                    pose.popPose();
                }
            }
            case FISSURE -> fissure(quake, pose, buffers, here, age, light);
            case QUAKE -> earthquake(quake, pose, buffers, here, age);
            case TILT -> tilt(quake, pose, buffers, here, age);
            case BUBBLE -> {
                float burst = quake.burstAge(partialTick);
                ZoanShot.face(pose, quake.getYRot(), quake.getXRot());
                if (burst < 0) {
                    orb(pose, buffers, 0.95F + 0.06F * Mth.sin(age * 1.9F), age);
                    // elle fend l'air derriere elle
                    pose.translate(0, 0, 1.2F);
                    crack(pose, buffers, 1.6F, 3 + age % 6, 0, 71 * Mth.floor(age / 6));
                } else {
                    float radius = GuraEntity.BURST_RADIUS * quake.zone(), left = Mth.clamp(1 - burst / 9, 0, 1);
                    orb(pose, buffers, Math.min(radius * 0.55F, 1 + burst * 0.9F) * left, age);
                    for (int i = 0; i < 3; i++) {
                        pose.pushPose();
                        pose.mulPose(Axis.YP.rotationDegrees(60 * i));
                        crack(pose, buffers, radius, burst, 0, 40 * i);
                        pose.popPose();
                    }
                }
            }
        }
        pose.popPose();
        super.render(quake, yaw, partialTick, pose, buffers, light);
    }

    /** Trois crevasses de lumiere courent sur le sol, avec des eclairs dresses et des dalles qui sautent. */
    private static void fissure(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age, int light) {
        float left = Mth.clamp((42 - age) / 12F, 0, 1);
        ZoanShot rift = new ZoanShot("quake_rift").play("jaillit", age, 1);
        for (int b = 0; b < 3; b++) {
            for (int s = 1; s < GuraEntity.FISSURE_LENGTH; s++) {
                float since = age - Math.max(0, (s - GuraEntity.FISSURE_START) / GuraEntity.FISSURE_SPEED);
                if (since < 0) break;
                Vec3 from = GuraEntity.branch(quake.getId(), b, here, quake.getYRot(), s).subtract(here);
                Vec3 step = GuraEntity.branch(quake.getId(), b, here, quake.getYRot(), s + 1).subtract(here).subtract(from);
                float up = Math.min(1, since / 2.5F) * left * (1.15F - 0.6F * s / GuraEntity.FISSURE_LENGTH);
                pose.pushPose();
                pose.translate(from.x, 0.05F, from.z);
                ZoanShot.face(pose, ZoanShot.yaw(step.x, step.z), 0);
                if (up > 0.04F) {
                    pose.pushPose();
                    pose.scale(1.2F, up, (float) step.length());
                    rift.draw(pose, 1, buffers, BRIGHT, "fente");
                    pose.popPose();
                }
                if ((s + b) % 3 == 0 && since < 11) {
                    pose.pushPose();
                    pose.translate(0, 0, -0.5F);
                    pose.scale(1, Math.min(1, since / 2) * (1.3F - since / 11), 1);
                    rift.draw(pose, 1 + 0.4F * chance(s + 7 * b), buffers, BRIGHT, "eclair_" + (s % 3 + 1));
                    pose.popPose();
                }
                float rise = 0.42F * since - 0.03F * since * since;
                if ((2 * s + b) % 3 == 0 && rise > -0.5F) {
                    int side = (s + b) % 2 == 0 ? 1 : -1;
                    pose.pushPose();
                    pose.translate(side * (0.7F + 0.08F * since), rise, -0.5F);
                    pose.mulPose(Axis.ZP.rotationDegrees(-side * 13 * since));
                    pose.mulPose(Axis.YP.rotationDegrees(360 * chance(s * 3 + b)));
                    rift.draw(pose, 0.8F + 0.5F * chance(s * 5 + b), buffers, light, "dalle_" + (s % 3 + 1));
                    pose.popPose();
                }
                pose.popPose();
            }
        }
        pose.pushPose();
        ZoanShot.face(pose, quake.getYRot(), 0);
        pose.translate(0, 1.4F, -1.8F);
        crack(pose, buffers, 2.6F, age, 2, 0);
        pose.popPose();
    }

    private static void earthquake(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age) {
        Level level = quake.level();
        int cx = Mth.floor(here.x), cz = Mth.floor(here.z);
        float reach = GuraEntity.QUAKE_RADIUS * quake.zone();
        // le terrain d'abord : la terre se souleve au passage de chaque vague
        for (int x = cx - Mth.ceil(reach); x <= cx + reach; x++) {
            for (int z = cz - Mth.ceil(reach); z <= cz + reach; z++) {
                float distance = (float) Math.hypot(x + 0.5 - here.x, z + 0.5 - here.z);
                if (distance < 2.5F || distance > reach) continue;
                float height = 0;
                for (int wave = 0; wave < GuraEntity.QUAKE_WAVES; wave++) {
                    float off = Math.abs(distance - GuraEntity.waveRadius(wave, age));
                    if (off < 2) height = Math.max(height, 1.5F * (1 - off / 2) * (1 - distance / 30));
                }
                if (height > 0.08F) heave(pose, buffers, level, here, x, z, height);
            }
        }
        for (int wave = 0; wave < GuraEntity.QUAKE_WAVES; wave++) {
            float radius = GuraEntity.waveRadius(wave, age);
            if (radius <= 0 || radius > reach) continue;
            ring(pose, buffers, radius, 2.3F * (1 - radius / (reach * 1.12F)), 1.7F, age);
            // l'air se fend aussi, a des endroits differents a chaque vague
            for (int i = 0; i < 3; i++) {
                int seed = quake.getId() + wave * 11 + i * 3;
                float angle = chance(seed) * Mth.TWO_PI, far = 4 + 8 * chance(seed + 1);
                pose.pushPose();
                pose.translate(Mth.cos(angle) * far, 2 + 3 * chance(seed + 2), Mth.sin(angle) * far);
                pose.mulPose(Axis.YP.rotationDegrees(90 - angle * Mth.RAD_TO_DEG));
                crack(pose, buffers, 2.5F, radius / GuraEntity.QUAKE_SPEED - 2 * i, 0, 90 * chance(seed + 3));
                pose.popPose();
            }
        }
        pose.pushPose();
        ZoanShot.face(pose, quake.getYRot(), 0);
        pose.translate(0, 2.2F, -2.5F);
        crack(pose, buffers, 3.6F, age, 6, 0);
        pose.popPose();
    }

    private static void tilt(GuraEntity quake, PoseStack pose, MultiBufferSource buffers, Vec3 here, float age) {
        Level level = quake.level();
        float yRot = quake.getYRot() * Mth.DEG_TO_RAD;
        // l'axe de bascule : perpendiculaire au regard
        float sx = -Mth.cos(yRot), sz = -Mth.sin(yRot);
        int cx = Mth.floor(here.x), cz = Mth.floor(here.z);
        float radius = GuraEntity.TILT_RADIUS * quake.zone();
        float crest = GuraEntity.tsunamiPosition(age, radius), way = age < GuraEntity.TILT_SECOND ? 1 : -1;
        float slam = (age - GuraEntity.TILT_SLAM) * GuraEntity.SLAM_SPEED;
        // la vague monte au debut et s'efface a la fin
        float grow = Mth.clamp((age - GuraEntity.TILT_FIRST) / 12F, 0, 1);
        for (int x = cx - Mth.ceil(radius); x <= cx + radius; x++) {
            for (int z = cz - Mth.ceil(radius); z <= cz + radius; z++) {
                double dx = x + 0.5 - here.x, dz = z + 0.5 - here.z;
                float distance = (float) Math.hypot(dx, dz);
                if (distance < 2.5F || distance > radius) continue;
                float height = 0;
                if (!Float.isNaN(crest)) {
                    height = GuraEntity.tsunamiHeight((float) (dx * sx + dz * sz) - crest, way) * grow;
                } else if (slam > 0) {
                    float off = Math.abs(distance - slam);
                    if (off < 3.5F) height = 4.5F * (1 - off / 3.5F);
                }
                if (height > 0.08F) heave(pose, buffers, level, here, x, z, height);
            }
        }
        if (!Float.isNaN(crest) && grow > 0.05F) {
            // l'ecume de lumiere s'enroule tout le long de la crete ; chaque piece fait deux blocs de large
            float size = 1.75F, broad = 2 * size;
            ZoanShot foam = new ZoanShot("quake_crest").play("roule", age, 1);
            for (int k = -Mth.floor(radius / broad); k <= radius / broad; k++) {
                float aside = k * broad, far = (float) Math.hypot(aside, crest);
                if (far > radius || far < 3) continue;
                float edge = Mth.clamp((radius - far) / 5, 0.25F, 1);
                pose.pushPose();
                pose.translate(sx * crest - sz * aside, GuraEntity.TILT_HEIGHT * grow - 0.9F, sz * crest + sx * aside);
                ZoanShot.face(pose, ZoanShot.yaw(sx * way, sz * way), 0);
                pose.scale(1, grow * edge, grow);
                foam.draw(pose, size, buffers, BRIGHT, "crete");
                pose.popPose();
            }
        }
        // les deux poings agrippent l'air : il se brise autour de chacun
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            ZoanShot.face(pose, quake.getYRot(), 0);
            pose.translate(side * 1.6F, 1.35F, -0.05F);
            crack(pose, buffers, 2.6F, age, 14, side * 40);
            pose.popPose();
            // et le ciel se fissure
            pose.pushPose();
            pose.translate(sx * side * 9 - sz * 14, 8, sz * side * 9 + sx * 14);
            ZoanShot.face(pose, quake.getYRot(), 0);
            crack(pose, buffers, 7, age - GuraEntity.TILT_FIRST, GuraEntity.TILT_END - GuraEntity.TILT_FIRST - 15, side * 25);
            pose.popPose();
        }
        if (slam > 0 && slam <= radius) ring(pose, buffers, slam, 4.4F * (1 - slam / (radius * 1.15F)), 2.6F, age);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(GuraEntity quake) { return TextureAtlas.LOCATION_BLOCKS; }
}
