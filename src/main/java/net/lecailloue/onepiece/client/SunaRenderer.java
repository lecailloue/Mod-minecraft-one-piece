package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SunaEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * Le sable de Crocodile : une lame qui laboure le sol, une tornade, un tournesol de sables mouvants, une gueule de crocodile qui crache
 * une epee, une main qui boit l'eau. Modeles sand_* et leurs animations : voir tools/voxel/sable.py.
 */
public class SunaRenderer extends EntityRenderer<SunaEntity> {
    private static final ResourceLocation SAND = OnePieceMod.id("textures/entity/sand.png");
    /** L'epee : 137 unites de la garde a la pointe, posee devant le joueur, pour finir la ou elle frappe. */
    private static final float SWORD = 1.62F, SWORD_AHEAD = 2.5F;

    public SunaRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(SunaEntity suna, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = suna.tickCount + partialTick;
        pose.pushPose();
        switch (suna.kind()) {
            case SPADA -> {
                ZoanShot.face(pose, suna.getYRot(), 0);
                float fall = age - (SunaEntity.SPADA_TIME - 6);
                ZoanShot shot = new ZoanShot("sand_spada");
                if (age < 6) shot.play("surgit", age, 1);
                else if (fall > 0) shot.play("tombe", fall, 1);
                else shot.play("file", age, 1);
                shot.draw(pose, 1.05F, buffers, light);
            }
            case TORNADO -> {
                ZoanShot.face(pose, suna.getYRot(), 0);
                float grow = Mth.clamp(age / 24F, 0.08F, 1) * Mth.clamp((SunaEntity.TORNADO_TIME - age) / 14F, 0, 1);
                Shapes.disc(Shapes.glow(buffers), pose.last(), 7.5F * Mth.sqrt(grow), 0.06F, 0x60C0A058, 0x00C0A058);
                pose.scale(Mth.sqrt(grow), grow, Mth.sqrt(grow));
                if (grow > 0.01F) new ZoanShot("sand_tornado").play("tourne", age, 1).draw(pose, 4, buffers, light);
            }
            case PIT -> {
                float close = age - (SunaEntity.PIT_TIME - 12);
                ZoanShot shot = new ZoanShot("sand_pit");
                if (age < 12) shot.play("ouvre", age, 1);
                else if (close > 0) shot.play("ferme", close, 1);
                else shot.play("tourne", age - 12, 1);
                pose.translate(0, 0.02F, 0);
                shot.draw(pose, 4, buffers, light);
            }
            case GRANDE -> {
                ZoanShot.face(pose, suna.getYRot(), 0);
                pose.translate(0, 5.6F * SWORD / 16, -SWORD_AHEAD);
                new ZoanShot("sand_sword").play("abat", age, 1).draw(pose, SWORD, buffers, light);
            }
            case DRAIN -> hand(suna, age, partialTick, pose, buffers, light);
        }
        pose.popPose();
        super.render(suna, yaw, partialTick, pose, buffers, light);
    }

    /** La main part de l'epaule droite du joueur et s'arrete sur sa victime. */
    private static void hand(SunaEntity suna, float age, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Minecraft mc = Minecraft.getInstance();
        if (!(suna.level().getEntity(suna.ownerId()) instanceof LivingEntity owner)) return;
        boolean eyes = owner == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson();
        float yaw = suna.getViewYRot(partialTick);
        Vec3 way = Vec3.directionFromRotation(suna.getViewXRot(partialTick), yaw), ahead = Vec3.directionFromRotation(0, yaw), side = Vec3.directionFromRotation(0, yaw + 90);
        Vec3 eye = owner.getEyePosition(partialTick);
        Vec3 shoulder = eyes ? eye.add(side.scale(0.55)).add(ahead.scale(0.1)).add(0, -0.5, 0) : owner.getPosition(partialTick).add(side.scale(0.38)).add(0, owner.isCrouching() ? 1.05 : 1.3, 0);
        Vec3 to = eye.add(way.scale(suna.value())).add(0, -0.15, 0).subtract(shoulder);
        ZoanShot shot = new ZoanShot("sand_hand").play("saisit", age, 1);
        // le modele est fait pour 74 unites : le bras se tasse quand la victime est plus pres
        float reach = Mth.clamp(((float) to.length() * 16 - 4) / 74F, 0.24F, 1.1F);
        int arm = shot.m.bone("membre");
        for (int i = 0; i < shot.move.length; i++) if (shot.m.parent[i] == arm) shot.move[i][2] = reach * (shot.m.pivot[i][2] + shot.move[i][2]) - shot.m.pivot[i][2];
        Vec3 from = shoulder.subtract(suna.getPosition(partialTick));
        pose.translate(from.x, from.y, from.z);
        ZoanShot.face(pose, (float) (Mth.atan2(-to.x, to.z) * Mth.RAD_TO_DEG), (float) -(Mth.atan2(to.y, to.horizontalDistance()) * Mth.RAD_TO_DEG));
        shot.draw(pose, 1, buffers, light);
    }

    /** Le bras droit de ce joueur est-il change en sable ? */
    static boolean armed(AbstractClientPlayer player) {
        return ClientState.fruit(player.getId()) == Fruit.SUNA && !player.level().getEntitiesOfClass(SunaEntity.class, player.getBoundingBox().inflate(4),
                s -> s.kind() == SunaEntity.Kind.DRAIN && s.ownerId() == player.getId()).isEmpty();
    }

    @Override
    public ResourceLocation getTextureLocation(SunaEntity suna) { return SAND; }
}
