package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.MochiEntity;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Le mochi de Katakuri : une pate epaisse et collante, noire quand le fluide la durcit. Modeles mochi_* et leurs animations : voir tools/voxel/mochi.py. */
public class MochiRenderer extends EntityRenderer<MochiEntity> {
    private static final ResourceLocation DOUGH = OnePieceMod.id("textures/entity/zoan_mochi_fist.png");
    /** Un poing plus gros que cela sort d'un donut, pas de l'epaule. */
    private static final float GIANT = 1.9F;
    /** Ce qu'on voit du corps en mochi avec ses propres yeux : la flaque seulement. */
    private static final String[] PUDDLE = {"flaque", "bulle_1", "bulle_2", "bulle_3", "bulle_4", "bulle_5"};

    public MochiRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(MochiEntity mochi, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        if (mochi.waiting()) return;
        float yRot = Mth.rotLerp(partialTick, mochi.yRotO, mochi.getYRot()), xRot = Mth.rotLerp(partialTick, mochi.xRotO, mochi.getXRot());
        float age = mochi.tickCount + partialTick, since = age - mochi.delay(), scale = mochi.scale();
        LivingEntity owner = mochi.level().getEntity(mochi.ownerId()) instanceof LivingEntity living ? living : null;
        Minecraft mc = Minecraft.getInstance();
        boolean eyes = owner != null && owner == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson();
        Vec3 way = Vec3.directionFromRotation(xRot, yRot);
        pose.pushPose();
        switch (mochi.kind()) {
            case FIST -> {
                boolean giant = scale > GIANT;
                float side = giant ? 1 : side(mochi, owner);
                Vec3 from = giant ? mochi.born : owner == null ? null : shoulder(owner, side, eyes, partialTick);
                if (from != null) arm(from.subtract(mochi.getPosition(partialTick)), way.scale(-0.85 * scale), 0.9F * scale, age, pose, buffers, light);
                ZoanShot.face(pose, yRot, xRot);
                // le pouce est a l'interieur
                if (side < 0) pose.scale(-1, 1, 1);
                new ZoanShot(mochi.haki() ? "mochi_haki" : "mochi_fist").play("vole", age, 1)
                        .draw(pose, scale * (giant ? Mth.clamp((since + 1) / 3F, 0.4F, 1) : 1), buffers, light);
            }
            case TSUKI -> {
                float grow = Mth.clamp((since + 1) / 3F, 0.35F, 1);
                if (owner != null) arm(shoulder(owner, 1, eyes, partialTick).subtract(mochi.getPosition(partialTick)), way.scale(-2 * grow), 0.85F, age, pose, buffers, light);
                ZoanShot.face(pose, yRot, xRot);
                // les pointes depassent l'endroit ou le coup porte
                pose.translate(0, 0, 1.1F * grow);
                new ZoanShot("mochi_trident").play("vrille", age, 1).draw(pose, grow, buffers, light);
            }
            case STOMP -> {
                ZoanShot.face(pose, owner == null ? 0 : owner.getYRot(), 0);
                ZoanShot shot = new ZoanShot("mochi_leg");
                (since < MochiEntity.FALL ? shot.play("tombe", age, 1) : shot.play("ecrase", since - MochiEntity.FALL, 1)).draw(pose, 1, buffers, light);
            }
            case WAVE -> {
                ZoanShot.face(pose, yRot, 0);
                // au bout de sa course, elle s'etale
                float fall = 1 - Mth.clamp((since - (float) (MochiEntity.WAVE_RANGE / MochiEntity.WAVE_SPEED) + 2.5F) / 3F, 0, 1);
                pose.scale(1.25F - 0.25F * fall, Math.max(0.06F, fall), 1.25F - 0.25F * fall);
                ZoanShot shot = new ZoanShot("mochi_wave");
                (since < 5 ? shot.play("surgit", since, 1) : shot.play("roule", since, 1)).draw(pose, 1, buffers, light);
            }
            case DONUT -> {
                ZoanShot.face(pose, yRot, xRot);
                ZoanShot shot = new ZoanShot("mochi_donut");
                (since < MochiEntity.SHOT ? shot.play("nait", since, 1) : shot.play("tire", since - MochiEntity.SHOT, 1)).draw(pose, 1, buffers, light);
            }
            case ZANGIRI -> {
                float grow = Mth.clamp((since + 1) / 3F, 0.3F, 1) * Mth.clamp((MochiEntity.SPIN + 1 - since) / 3F, 0, 1);
                ZoanShot.face(pose, yRot, 0);
                // a la premiere personne, elle tourne plus bas pour ne pas boucher la vue
                pose.translate(0, eyes ? -0.55F : 0, eyes ? -1.7F : -1.3F);
                if (grow > 0.02F) new ZoanShot("mochi_spin").play("tourne", age, 1).draw(pose, grow * (eyes ? 0.8F : 1), buffers, light);
            }
            case BODY -> {
                float end = since - (MochiEntity.BODY_TIME - 8);
                ZoanShot shot = new ZoanShot("mochi_body");
                if (since < 8) shot.play("nait", since, 1);
                else if (end > 0) shot.play("fond", end, 1);
                else shot.play("coule", since, 1);
                if (eyes) shot.draw(pose, 1, buffers, light, PUDDLE);
                else shot.draw(pose, 1, buffers, light);
            }
        }
        pose.popPose();
        super.render(mochi, yaw, partialTick, pose, buffers, light);
    }

    /** De quel cote du corps ce poing est-il parti ? */
    private static float side(MochiEntity mochi, LivingEntity owner) {
        if (owner == null || mochi.born == null) return 1;
        return mochi.born.subtract(owner.position()).dot(Vec3.directionFromRotation(0, owner.getYRot() + 90)) < 0 ? -1 : 1;
    }

    private static Vec3 shoulder(LivingEntity owner, float side, boolean eyes, float partialTick) {
        Vec3 right = Vec3.directionFromRotation(0, owner.getViewYRot(partialTick) + 90);
        return eyes ? owner.getEyePosition(partialTick).add(right.scale(side * 0.55)).add(0, -0.6, 0)
                : owner.getPosition(partialTick).add(right.scale(side * 0.34)).add(0, owner.isCrouching() ? 1.05 : 1.3, 0);
    }

    /** Le bras elastique : le modele mesure quatre blocs, chacun de ses morceaux s'etire pour relier les deux bouts. */
    private static void arm(Vec3 from, Vec3 to, float thick, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        Vec3 way = to.subtract(from);
        float reach = (float) way.length() / (4 * thick);
        if (reach < 0.06F) return;
        ZoanShot shot = new ZoanShot("mochi_arm").play("ondule", age, 1);
        // plus il est long, plus il est fin
        float thin = Mth.clamp(1 / Mth.sqrt(reach), 0.62F, 1.1F);
        for (int i = 0; i < shot.move.length; i++) {
            float z = shot.m.pivot[i][2];
            if (z > -1) continue;
            shot.move[i][2] = reach * (z + shot.move[i][2]) - z;
            shot.size[i][0] *= thin;
            shot.size[i][1] *= thin;
            shot.size[i][2] *= reach;
        }
        pose.pushPose();
        pose.translate(from.x, from.y, from.z);
        ZoanShot.face(pose, (float) (Mth.atan2(-way.x, way.z) * Mth.RAD_TO_DEG), (float) -(Mth.atan2(way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG));
        shot.draw(pose, thick, buffers, light);
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(MochiEntity mochi) { return DOUGH; }
}
