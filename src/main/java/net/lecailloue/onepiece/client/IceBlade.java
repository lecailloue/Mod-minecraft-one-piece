package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Powers;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Le fruit de la glace : quand il frappe a main nue, une lame de glace pousse dans son poing ; chaque coup laisse un arc de givre devant lui.
 * Elle reste un peu apres le dernier coup, puis se brise. Modeles ice_saber et ice_slash (tools/voxel/sabre.py) ; les degats : Powers.bladeBonus.
 */
final class IceBlade {
    /** En ticks : combien de temps elle reste apres le dernier coup, combien elle met a pousser, et la duree d'un arc. */
    private static final int KEEP = 36, GROW = 6, ARC = 8;
    private static final Map<Integer, IceBlade> ACTIVE = new HashMap<>();

    /** Le temps qui lui reste, son age, les coups donnes, l'age du dernier arc. */
    private int left = KEEP, age, hits, arc = ARC, last = -1;

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            ACTIVE.clear();
            return;
        }
        if (mc.isPaused()) return;
        for (AbstractClientPlayer player : mc.level.players()) {
            boolean able = ClientState.fruit(player.getId()) == Fruit.HIE && player.getMainHandItem().isEmpty() && !Powers.disabled(player);
            IceBlade blade = ACTIVE.get(player.getId());
            if (blade != null) {
                blade.age++;
                blade.arc++;
                if (!able || --blade.left <= 0) {
                    ACTIVE.remove(player.getId());
                    shatter(player);
                    blade = null;
                }
            }
            if (!able) continue;
            int now = player.swinging ? player.swingTime : -1;
            // un nouveau coup : le bras repart du debut
            if (now >= 0 && (blade == null || blade.last < 0 || now < blade.last)) {
                if (blade == null) {
                    ACTIVE.put(player.getId(), blade = new IceBlade());
                    sound(player, SoundEvents.AMETHYST_CLUSTER_PLACE, 0.8F, 1.5F);
                    sound(player, SoundEvents.GLASS_PLACE, 0.6F, 1.6F);
                }
                blade.left = KEEP;
                blade.arc = 0;
                blade.hits++;
                sound(player, SoundEvents.PLAYER_ATTACK_SWEEP, 0.45F, 1.5F);
            }
            if (blade != null) blade.last = now;
        }
        ACTIVE.keySet().removeIf(id -> mc.level.getEntity(id) == null);
    }

    private static void sound(AbstractClientPlayer player, SoundEvent sound, float volume, float pitch) {
        player.level().playLocalSound(player.getX(), player.getY() + 1.1, player.getZ(), sound, SoundSource.PLAYERS, volume, pitch, false);
    }

    /** Elle se brise : des eclats de glace la ou elle etait. */
    private static void shatter(AbstractClientPlayer player) {
        Vec3 ahead = Vec3.directionFromRotation(0, player.yBodyRot), side = Vec3.directionFromRotation(0, player.yBodyRot + (player.getMainArm() == HumanoidArm.RIGHT ? 90 : -90)), hand = player.position().add(side.scale(0.4)).add(0, 0.9 * player.getScale(), 0);
        RandomSource r = player.getRandom();
        for (int i = 0; i < 18; i++) {
            Vec3 at = hand.add(ahead.scale(0.2 + 1.5 * i / 18)).add(0, 0.25 * i / 18, 0);
            player.level().addParticle(i % 3 == 0 ? ParticleTypes.SNOWFLAKE : new BlockParticleOption(ParticleTypes.BLOCK, Blocks.PACKED_ICE.defaultBlockState()), at.x, at.y, at.z, (r.nextDouble() - 0.5) * 0.1, 0.05 * r.nextDouble(), (r.nextDouble() - 0.5) * 0.1);
        }
        sound(player, SoundEvents.GLASS_BREAK, 0.35F, 1.7F);
    }

    /** La lame dans le repere d'un bras (y vers le bas), comme les autres epees du mod ; par ses propres yeux, dressee et plus petite. */
    private void draw(PoseStack pose, MultiBufferSource buffers, int light, boolean right, boolean eyes, float partialTick) {
        float time = age + partialTick;
        pose.pushPose();
        pose.translate(right ? -0.06F : 0.06F, 0.58F, 0);
        if (eyes) {
            pose.mulPose(Axis.XP.rotationDegrees(-60));
            pose.mulPose(Axis.ZP.rotationDegrees(right ? 12 : -12));
            pose.scale(0.62F, 0.62F, 0.62F);
        } else pose.mulPose(Axis.XP.rotationDegrees(-112));
        ZoanShot saber = new ZoanShot("ice_saber").sky();
        (time < GROW ? saber.play("pousse", time, 1) : saber.play("luit", time - GROW, 1)).draw(pose, 0.86F, buffers, light);
        pose.popPose();
    }

    /** Vue a la troisieme personne : la lame suit le bras. */
    static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) { super(parent); }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing, float limbSwingAmount, float partialTick, float age, float headYaw, float headPitch) {
            IceBlade blade = ACTIVE.get(player.getId());
            if (blade == null || player.isInvisible()) return;
            boolean right = player.getMainArm() == HumanoidArm.RIGHT;
            pose.pushPose();
            (right ? getParentModel().rightArm : getParentModel().leftArm).translateAndRotate(pose);
            blade.draw(pose, buffers, light, right, false, partialTick);
            pose.popPose();
        }
    }

    /** Vue a la premiere personne : la main, puis la lame ; rend vrai si c'est dessine ici. */
    static boolean firstPerson(RenderHandEvent event) {
        AbstractClientPlayer player = Minecraft.getInstance().player;
        IceBlade blade = ACTIVE.get(player.getId());
        if (blade == null || player.isInvisible()) return false;
        return BladeHand.bareHand(event, pose -> blade.draw(pose, event.getMultiBufferSource(), event.getPackedLight(), player.getMainArm() == HumanoidArm.RIGHT, true, event.getPartialTick()));
    }

    /** L'arc de givre de chaque coup, devant celui qui frappe : un coup sur deux part de l'autre cote. */
    static void arcs(RenderLevelStageEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || mc.level == null || ACTIVE.isEmpty()) return;
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        PoseStack pose = event.getPoseStack();
        boolean drawn = false;
        for (AbstractClientPlayer player : mc.level.players()) {
            IceBlade blade = ACTIVE.get(player.getId());
            if (blade == null || blade.arc >= ARC || player.isInvisible()) continue;
            boolean eyes = player == mc.player && mc.options.getCameraType().isFirstPerson() && mc.getCameraEntity() == player;
            Vec3 at = player.getPosition(partial).subtract(event.getCamera().getPosition());
            float side = (blade.hits % 2 == 1) == (player.getMainArm() == HumanoidArm.RIGHT) ? 1 : -1, size = player.getScale();
            pose.pushPose();
            pose.translate(at.x, at.y + player.getEyeHeight() - (eyes ? 0.42F : 0.4F * size), at.z);
            ZoanShot.face(pose, player.getViewYRot(partial), player.getViewXRot(partial));
            pose.mulPose(Axis.ZP.rotationDegrees(side * -24));
            // l'arc du modele balaie de droite a gauche ; dans l'autre sens, on le retourne
            if (side < 0) pose.mulPose(Axis.ZP.rotationDegrees(180));
            new ZoanShot("ice_slash").play("fend", blade.arc + partial, 1).draw(pose, 0.95F * size, buffers, Glow.light());
            pose.popPose();
            drawn = true;
        }
        if (drawn) buffers.endLastBatch();
    }

    private IceBlade() {}
}
