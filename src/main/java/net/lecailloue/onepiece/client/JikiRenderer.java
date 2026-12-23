package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.JikiEntity;
import net.lecailloue.onepiece.TitanForm;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/**
 * Les techniques de metal de Kidd : la ferraille s'assemble en pistolets, en bras geant, en taureau, en aimant ou en couronne, frappe,
 * puis se disloque. Modeles magnet_* et leurs animations : voir tools/metal.
 */
public class JikiRenderer extends EntityRenderer<JikiEntity> {
    /** Ce que tirent les pistolets, dans l'ordre. */
    private static final String[] SCRAP = {"boulon", "engrenage", "ecrou", "vis", "scie", "cle", "ressort", "plaque"};

    public JikiRenderer(EntityRendererProvider.Context context) { super(context); }

    /** Un modele fige a un instant de ses animations. */
    private static final class Shot {
        final ZoanModel m;
        final float[][] turns, move, size;

        Shot(String model) {
            m = ZoanModel.of(model);
            int n = m.name.length;
            turns = new float[n][3];
            move = new float[n][3];
            size = new float[n][3];
            for (float[] v : size) v[0] = v[1] = v[2] = 1;
        }

        Shot play(String anim, float ticks, float weight) {
            m.anims.get(anim).apply(Math.max(0, ticks) / 20F, weight, turns, move, size);
            return this;
        }

        void draw(PoseStack pose, MultiBufferSource buffers, int light) {
            Quaternionf[] turn = new Quaternionf[m.name.length];
            for (int i = 0; i < turn.length; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + turns[i][0], m.rest[i][1] + turns[i][1], m.rest[i][2] + turns[i][2]);
            pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
            ZoanRender.lit(m, turn, move, size, pose, buffers, OverlayTexture.NO_OVERLAY, light);
        }
    }

    @Override
    public void render(JikiEntity jiki, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = jiki.tickCount + partialTick;
        pose.pushPose();
        switch (jiki.kind()) {
            case BEAM -> MagnetTitan.cannon(jiki, partialTick, pose, buffers, light);
            case SCRAP -> {
                float grown = Mth.clamp(age / 2, 0.2F, 0.9F);
                face(pose, jiki.getYRot(), jiki.getXRot());
                pose.scale(grown, grown, grown);
                Shot shot = new Shot("magnet_scrap").play("vol", age, 1);
                int kept = shot.m.bone(SCRAP[Math.floorMod(jiki.aux(), SCRAP.length)]);
                for (int i = 0; i < shot.size.length; i++) if (shot.m.parent[i] < 0 && i != kept) shot.size[i][0] = 0;
                shot.draw(pose, buffers, light);
            }
            case BULL -> {
                face(pose, jiki.getYRot(), 0);
                Shot shot = new Shot("magnet_bull");
                if (jiki.aux() > 0) shot.play("eclate", age - jiki.aux(), 1);
                else {
                    float run = VenomBits.smooth((age - JikiEntity.RISE + 1) / 3);
                    shot.play("assemble", age, 1 - run).play("course", age - JikiEntity.RISE + 1, run);
                }
                shot.draw(pose, buffers, light);
            }
            default -> held(jiki, age, partialTick, pose, buffers, light);
        }
        pose.popPose();
        super.render(jiki, yaw, partialTick, pose, buffers, light);
    }

    /** Tourne le modele, dont l'avant est -Z, dans cette direction. */
    private static void face(PoseStack pose, float yaw, float pitch) {
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
    }

    /** Ce qui suit le lanceur. A la premiere personne, tout se decale un peu pour laisser voir devant soi. */
    private static void held(JikiEntity jiki, float age, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        Minecraft mc = Minecraft.getInstance();
        if (!(jiki.level().getEntity(jiki.ownerId()) instanceof LivingEntity owner)) return;
        boolean eyes = owner == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson(), titan = ClientState.titan(owner.getId()) != TitanForm.NONE;
        float look = owner.getViewYRot(partialTick), pitch = owner.getViewXRot(partialTick), big = owner.getScale(), lift = titan ? 3.31F : 0;
        Vec3 feet = owner.getPosition(partialTick), eye = owner.getEyePosition(partialTick), here = jiki.getPosition(partialTick);
        switch (jiki.kind()) {
            case REPEL -> {
                to(pose, feet.subtract(here));
                face(pose, look, 0);
                // autour d'un Titan, elle grandit, mais pas plus loin que ce qu'elle touche
                float wide = Math.min(big, 1.4F);
                pose.scale(wide, wide, wide);
                new Shot("magnet_crown").play("repousse", age, 1).draw(pose, buffers, light);
            }
            case PISTOLS -> {
                Shot shot = new Shot("magnet_pistols").play("salve", age, 1);
                int right = shot.m.bone("arme_right"), left = shot.m.bone("arme_left");
                // les canons visent la ou il regarde
                shot.turns[right][0] -= pitch;
                shot.turns[left][0] -= pitch;
                float s = big;
                if (eyes) {
                    s *= 0.7F;
                    shot.move[right][0] += 6;
                    shot.move[left][0] -= 6;
                    to(pose, eye.subtract(here).add(ahead(look).scale(0.3 * big)).add(0, -1.5 * big, 0));
                } else to(pose, feet.subtract(here));
                face(pose, look, 0);
                pose.scale(s, s, s);
                shot.draw(pose, buffers, light);
            }
            case ATTRACT -> {
                Vec3 at = eyes ? eye.add(ahead(look).scale(0.5)).add(0, 0.95, 0) : feet.add(ahead(look).scale(0.35)).add(0, 2.85 + lift, 0);
                to(pose, at.subtract(here));
                face(pose, look, pitch * 0.5F);
                new Shot("magnet_horseshoe").play("attire", age, 1).draw(pose, buffers, light);
            }
            case GIBSON -> {
                // du cote de l'epaule droite ; il frappe a plat, dans la direction du lancer
                Vec3 flat = ahead(jiki.getYRot()), side = ahead(jiki.getYRot() + 90);
                Vec3 shoulder = eyes ? eye.add(side.scale(0.95)).add(flat.scale(0.1)).add(0, -0.85, 0) : feet.add(side.scale(0.45)).add(0, 1.3 + lift, 0);
                Vec3 way = eyes ? eye.add(flat.scale(6.8)).add(0, -0.5, 0).subtract(shoulder) : flat;
                to(pose, shoulder.subtract(here));
                face(pose, (float) (Mth.atan2(-way.x, way.z) * Mth.RAD_TO_DEG), (float) -(Mth.atan2(way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG));
                new Shot("magnet_gibson").play("coup", age, 1).draw(pose, buffers, light);
            }
            default -> { }
        }
    }

    private static Vec3 ahead(float yaw) { return Vec3.directionFromRotation(0, yaw); }

    private static void to(PoseStack pose, Vec3 by) { pose.translate(by.x, by.y, by.z); }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(JikiEntity jiki) { return TextureAtlas.LOCATION_BLOCKS; }
}
