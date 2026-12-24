package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.YukiEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

import static net.lecailloue.onepiece.client.ElementModels.hash;

/** La neige de Monet : boules, seisme, terre de neige, blizzards et fonte. Modeles snow_* et leurs animations : voir tools/voxel/neige.py. */
public class YukiRenderer extends EntityRenderer<YukiEntity> {
    private static final ResourceLocation SNOW = OnePieceMod.id("textures/entity/zoan_snow_quake.png");
    private static final BlockState FLAKE = Blocks.SNOW_BLOCK.defaultBlockState();
    /** Le cristal de la terre de neige et ses glacons. */
    private static final String[] CRYSTAL = {"cristal", "petale_1", "petale_2", "petale_3", "petale_4", "petale_5", "petale_6", "petale_7", "petale_8", "petale_9", "petale_10", "petale_11", "petale_12"};

    public YukiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(YukiEntity snow, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = snow.tickCount + partialTick;
        pose.pushPose();
        switch (snow.kind()) {
            case BALL -> {
                // elle attend son tour, invisible
                if (snow.aux() != 0) {
                    pose.translate(0, 0.3F, 0);
                    ZoanShot.face(pose, snow.getYRot(), snow.getXRot());
                    new ZoanShot("snow_ball").play("file", age + 3 * snow.getId(), 1).draw(pose, 0.95F, buffers, light);
                }
            }
            case QUAKE -> quake(snow, age, pose, buffers, light);
            case FIELD -> field(snow, age, pose, buffers, light);
            case MINI -> {
                float radius = snow.radius(YukiEntity.MINI_RADIUS);
                storm("snow_storm", age, 13, YukiEntity.MINI_TIME, 2 * radius / 4.5F, pose, buffers, light);
                flakes(age, radius, 4.4F, 36, YukiEntity.MINI_TIME, 0.5F, pose, buffers);
            }
            case BIG -> {
                float radius = snow.radius(YukiEntity.BIG_RADIUS);
                storm("snow_tempest", age, 15, YukiEntity.BIG_TIME, 6 * radius / 20, pose, buffers, light);
                flakes(age, radius, 16, 150, YukiEntity.BIG_TIME, 1.6F, pose, buffers);
            }
            case BURST -> new ZoanShot("snow_burst").play("jaillit", age, 1).draw(pose, 1, buffers, light);
        }
        pose.popPose();
        super.render(snow, yaw, partialTick, pose, buffers, light);
    }

    /** L'avalanche file devant, et le sol eclate en blocs de neige et de glace derriere elle. */
    private static void quake(YukiEntity snow, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        float length = (float) YukiEntity.QUAKE_LENGTH * Math.max(1F, snow.value()), front = age + 2;
        ZoanShot.face(pose, snow.getYRot(), 0);
        ZoanShot shot = new ZoanShot("snow_quake").play("front", age, 1);
        float sink = Mth.clamp((length + 6 - front) / 6, 0, 1), half = 1.6F + Math.min(front, length) * 0.12F;
        if (sink > 0.05F) {
            // elle s'elargit : un, deux puis trois rouleaux cote a cote
            int rolls = Math.max(1, Math.round(half * 2 / 3.2F));
            float wide = half * 2 / rolls / 3 * 1.06F;
            for (int i = 0; i < rolls; i++) {
                float aside = i - (rolls - 1) / 2F;
                pose.pushPose();
                pose.translate(aside * half * 2 / rolls, 0, Math.abs(aside) * 0.6F - Math.min(front, length + 1));
                pose.scale(wide, (0.75F + 0.35F * wide) * sink, wide);
                shot.draw(pose, 1, buffers, light, "front");
                pose.popPose();
            }
        }
        for (int i = 0; i < 46; i++) {
            float along = hash(i) * length, t = age - along - 1;
            if (t < 0 || t > 20) continue;
            // il jaillit d'un coup et retombe lentement
            float rise = Mth.sin(Mth.PI * (float) Math.pow(t / 20, 0.6));
            if (rise < 0.06F) continue;
            pose.pushPose();
            pose.translate((hash(i + 100) - 0.5F) * 2 * (1.6F + along * 0.12F), -0.15F, -along);
            pose.mulPose(Axis.YP.rotationDegrees(hash(i + 400) * 360));
            pose.mulPose(Axis.XP.rotationDegrees((hash(i + 500) - 0.5F) * 40 * rise));
            pose.scale(1, rise, 1);
            shot.draw(pose, 0.6F + 0.65F * hash(i + 300), buffers, light, "bloc_" + (i % 5 + 1));
            pose.popPose();
        }
    }

    /** Un cristal de neige s'ouvre a ses pieds, et une vague de neige roule tout autour jusqu'au bord. */
    private static void field(YukiEntity snow, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        if (age > 62) return;
        Minecraft mc = Minecraft.getInstance();
        boolean eyes = mc.getCameraEntity() != null && mc.getCameraEntity().getId() == snow.ownerId() && mc.options.getCameraType().isFirstPerson();
        ZoanShot shot = new ZoanShot("snow_field").play("eclot", age, 1);
        float melt = Mth.clamp((62 - age) / 14, 0, 1);
        if (melt > 0.05F) {
            pose.pushPose();
            // vu de l'interieur, les glacons restent bas : on voit par-dessus
            pose.scale(1, melt * (eyes ? 0.45F : 1), 1);
            shot.draw(pose, 2, buffers, light, CRYSTAL);
            pose.popPose();
        }
        float full = snow.radius(YukiEntity.FIELD_RADIUS), radius = full * Mth.clamp(age / YukiEntity.FIELD_SPREAD, 0, 1);
        float high = Mth.clamp(age / 6, 0, 1) * Mth.clamp((YukiEntity.FIELD_SPREAD + 8 - age) / 10, 0, 1);
        if (high < 0.05F || radius < 1.5F) return;
        float size = 1.6F + 2.6F * radius / full;
        int count = Math.max(6, Mth.ceil(Mth.TWO_PI * radius / (34 * size / 16 * 0.94F)));
        Level level = snow.level();
        for (int i = 0; i < count; i++) {
            float a = Mth.TWO_PI * (i + 0.5F) / count, dx = Mth.cos(a), dz = Mth.sin(a);
            double x = snow.getX() + dx * radius, z = snow.getZ() + dz * radius;
            // elle suit le relief
            int ground = level.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(x), Mth.floor(z));
            if (Math.abs(ground - snow.getY()) > 16) continue;
            pose.pushPose();
            pose.translate(dx * radius, ground - snow.getY() - 0.15, dz * radius);
            ZoanShot.face(pose, (float) Mth.atan2(-dx, dz) * Mth.RAD_TO_DEG, 0);
            pose.scale(1, high, 1);
            shot.draw(pose, size * (0.92F + 0.2F * hash(i)), buffers, LevelRenderer.getLightColor(level, BlockPos.containing(x, ground + 1, z)), i % 2 == 0 ? "crete_1" : "crete_2");
            pose.popPose();
        }
    }

    private static void storm(String model, float age, int in, int time, float scale, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanShot shot = new ZoanShot(model);
        float end = age - (time - 13);
        if (age < in) shot.play("nait", age, 1);
        else if (end > 0) shot.play("fond", end, 1);
        else shot.play("tourne", age, 1);
        shot.draw(pose, scale, buffers, light);
    }

    /** Les flocons qui tournent a l'interieur. */
    private static void flakes(float age, float radius, float height, int count, int time, float size, PoseStack pose, MultiBufferSource buffers) {
        float grow = Mth.clamp(age / 12, 0.05F, 1) * Mth.clamp((time - age) / 12, 0, 1);
        for (int i = 0; i < count; i++) {
            float up = (hash(i) + age * 0.02F * (0.5F + hash(i + 9))) % 1F, a = i * 2.39996F - age * (0.12F + 0.14F * hash(i + 4)), r = radius * grow * (0.25F + 0.7F * hash(i + 7)), s = (0.08F + 0.14F * hash(i + 11)) * size;
            Boxes.draw(pose, buffers, LightTexture.FULL_BRIGHT, FLAKE, Mth.cos(a) * r, up * height * grow, Mth.sin(a) * r, s, s, s);
        }
    }

    @Override
    public ResourceLocation getTextureLocation(YukiEntity snow) { return SNOW; }
}
