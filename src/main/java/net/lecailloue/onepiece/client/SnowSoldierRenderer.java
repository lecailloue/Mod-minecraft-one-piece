package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SnowSoldier;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** Le soldat de neige (modele snow_soldier, voir tools/voxel/neige.py) : il sort du sol, marche, frappe, et porte l'equipement qu'on lui donne. */
public class SnowSoldierRenderer extends EntityRenderer<SnowSoldier> {
    private static final ResourceLocation TEXTURE = OnePieceMod.id("textures/entity/zoan_snow_soldier.png");
    private static final String[] ARMOR = {"e_torse", "e_casque", "e_epaule_right", "e_epaule_left", "e_jambe_right", "e_jambe_left"};

    public SnowSoldierRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.6F;
    }

    @Override
    public void render(SnowSoldier soldier, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = soldier.tickCount + partialTick, blow = soldier.getAttackAnim(partialTick);
        float going = Mth.clamp(soldier.walkAnimation.speed(partialTick) * 1.6F, 0, 1);
        ZoanShot shot = new ZoanShot("snow_soldier").play("repos", age, 1 - 0.7F * going);
        // un pas de chaque pied par boucle, au rythme des autres creatures du jeu
        if (going > 0.01F) shot.play("marche", soldier.walkAnimation.position(partialTick) * 0.6662F / Mth.TWO_PI * 20, going);
        if (blow > 0) shot.play("frappe", blow * 10, 1);
        if (age < 12) shot.play("nait", age, 1);
        int gear = soldier.gear();
        if ((gear & SnowSoldier.SWORD) == 0) hide(shot, "e_epee");
        if ((gear & SnowSoldier.SHIELD) == 0) hide(shot, "e_bouclier");
        if ((gear & SnowSoldier.ARMOR) == 0) hide(shot, ARMOR);
        pose.pushPose();
        ZoanShot.face(pose, Mth.rotLerp(partialTick, soldier.yBodyRotO, soldier.yBodyRot), 0);
        shot.draw(pose, 1, buffers, light, OverlayTexture.pack(OverlayTexture.u(0), OverlayTexture.v(soldier.hurtTime > 0)));
        pose.popPose();
        super.render(soldier, yaw, partialTick, pose, buffers, light);
    }

    private static void hide(ZoanShot shot, String... bones) {
        for (String bone : bones) shot.size[shot.m.bone(bone)][0] = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(SnowSoldier soldier) { return TEXTURE; }
}
