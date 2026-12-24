package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.WaxEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.Map;

/** La cire de Mr. 3 : harpon, entrave, mur, doubles, gateau, statues. Modeles wax_* et leurs animations : voir tools/voxel/cire.py. */
public class WaxRenderer extends EntityRenderer<WaxEntity> {
    private static final ResourceLocation WAX = OnePieceMod.id("textures/entity/zoan_wax_cake.png");

    public WaxRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override
    public void render(WaxEntity wax, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = wax.tickCount + partialTick;
        pose.pushPose();
        switch (wax.kind()) {
            case HARPOON -> {
                ZoanShot.face(pose, wax.getYRot(), wax.getXRot());
                // la pointe depasse un peu l'endroit ou il frappe
                pose.translate(0, 0, 0.8F);
                new ZoanShot("wax_harpoon").play("file", age, 1).draw(pose, Mth.clamp((age + 1) / 3F, 0.35F, 1), buffers, light);
            }
            case LOCK -> lock(wax, age, partialTick, pose, buffers, light);
            case WALL -> wall(wax, age, pose, buffers, light);
            case TWIN -> {
                ZoanShot.face(pose, wax.getYRot(), 0);
                ZoanShot shot = new ZoanShot("wax_twin");
                if (wax.burstAt >= 0) shot.play("eclate", age - wax.burstAt, 1);
                else if (age < 9) shot.play("nait", age, 1);
                else shot.play("attend", age, 1);
                // la meme taille qu'un joueur
                shot.draw(pose, 0.9375F, buffers, light);
            }
            case CAKE -> {
                ZoanShot shot = new ZoanShot("wax_cake");
                float end = age - (WaxEntity.CAKE_TIME - 8);
                if (age < 15) shot.play("monte", age, 1);
                else if (end > 0) shot.play("fond", end, 1);
                else shot.play("tourne", age - 15, 1);
                // la vapeur va aussi loin que la cire agit
                float wide = wax.value() / 7F;
                for (int i = 1; i <= 3; i++) {
                    float[] size = shot.size[shot.m.bone("vapeur_" + i)];
                    size[0] *= wide;
                    size[2] *= wide;
                }
                shot.draw(pose, 2, buffers, light);
            }
            case STATUE -> {
                // la coque de cire est faite pour un etre d'un bloc de large et de deux de haut
                Entity target = wax.level().getEntity(wax.aux());
                if (target != null) {
                    Vec3 at = target.getPosition(partialTick).subtract(wax.getPosition(partialTick));
                    pose.translate(at.x, at.y, at.z);
                    ZoanShot.face(pose, target.getYRot(), 0);
                    float wide = target.getBbWidth() + 0.3F;
                    pose.scale(wide, target.getBbHeight() * 0.52F, wide);
                    ZoanShot shot = new ZoanShot("wax_statue");
                    (age < 10 ? shot.play("prend", age, 1) : shot.play("fige", age, 1)).draw(pose, 1, buffers, light);
                }
            }
            case SPLASH -> new ZoanShot("wax_splash").play("jaillit", age, 1).draw(pose, wax.value(), buffers, light);
        }
        pose.popPose();
        super.render(wax, yaw, partialTick, pose, buffers, light);
    }

    /** Une boule de cire vole vers la cible, puis durcit autour de ses jambes ; le cadenas regarde celui qui l'a lancee. */
    private static void lock(WaxEntity wax, float age, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanShot shot = new ZoanShot("wax_lock");
        Entity target = wax.level().getEntity(wax.aux());
        if (age < WaxEntity.FLY || target == null) {
            ZoanShot.face(pose, wax.getYRot(), 0);
            shot.play("vole", age, 1).draw(pose, 0.9F, buffers, light);
            return;
        }
        Vec3 at = target.getPosition(partialTick).subtract(wax.getPosition(partialTick));
        pose.translate(at.x, at.y, at.z);
        ZoanShot.face(pose, wax.getYRot() + 180, 0);
        float wide = (target.getBbWidth() + 0.75F) / 1.35F;
        pose.scale(wide, Mth.clamp(target.getBbHeight() / 1.95F, 0.5F, 2.5F), wide);
        float t = age - WaxEntity.FLY, end = age - (WaxEntity.LOCK_TIME - 7);
        if (t < 9) shot.play("prend", t, 1);
        else if (end > 0) shot.play("fond", end, 1);
        else shot.play("tient", t, 1);
        shot.draw(pose, 1, buffers, light);
    }

    /** Chaque bloc du mur porte son morceau de modele, et le plus haut de chaque colonne ses bougies. */
    private static void wall(WaxEntity wax, float age, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanShot shot = new ZoanShot("wax_wall").play("tient", age, 1);
        for (Map.Entry<BlockPos, Integer> block : wax.born.entrySet()) {
            BlockPos pos = block.getKey();
            Integer gone = wax.gone.get(pos);
            float melt = gone == null ? 0 : Mth.clamp((age - gone) / 8F, 0, 1), fresh = 1 - Mth.clamp((age - block.getValue()) / 4F, 0, 1);
            if (melt >= 1) continue;
            int x = pos.getX(), y = pos.getY(), z = pos.getZ(), mix = Math.floorMod(x * 31 + z * 17 + y * 7, 3) + 1;
            pose.pushPose();
            pose.translate(x + 0.5 - wax.getX(), y - wax.getY(), z + 0.5 - wax.getZ());
            pose.mulPose(Axis.YP.rotationDegrees(90 * Math.floorMod(x + y * 3 + z, 4)));
            // il gonfle en sortant du sol, et s'affaisse quand il fond
            float wide = 1 + 0.25F * fresh + 0.3F * melt;
            pose.scale(wide, 1.02F - 0.95F * melt, wide);
            shot.draw(pose, 1, buffers, light, "bloc_" + mix);
            BlockPos above = pos.above();
            if (!wax.born.containsKey(above) || wax.gone.containsKey(above)) {
                pose.translate(0, 1, 0);
                shot.draw(pose, 1, buffers, light, "haut_" + (Math.floorMod(x * 13 + z * 7, 3) + 1));
            }
            pose.popPose();
        }
    }

    @Override
    public ResourceLocation getTextureLocation(WaxEntity wax) { return WAX; }
}
