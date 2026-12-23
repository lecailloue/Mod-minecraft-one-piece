package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.SupaEntity;
import net.lecailloue.onepiece.PartEntity;
import net.lecailloue.onepiece.Powers;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import org.joml.Vector3f;
import net.neoforged.neoforge.client.event.ComputeFovModifierEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import net.neoforged.neoforge.common.NeoForge;

import java.util.EnumSet;

/** Apparence du joueur : morceaux absents, voiture, pieds restes au sol. */
public final class BodyRender {

    public static void init() {
        NeoForge.EVENT_BUS.addListener(BodyRender::before);
        NeoForge.EVENT_BUS.addListener(BodyRender::after);
        NeoForge.EVENT_BUS.addListener(BodyRender::hand);
        NeoForge.EVENT_BUS.addListener(BodyRender::fov);
    }

    /** Morceaux actuellement detaches de ce joueur. */
    private static EnumSet<PartEntity.Limb> away(Entity player) {
        EnumSet<PartEntity.Limb> set = EnumSet.noneOf(PartEntity.Limb.class);
        for (PartEntity part : player.level().getEntitiesOfClass(PartEntity.class, player.getBoundingBox().inflate(24),
                p -> p.ownerId() == player.getId())) {
            set.add(part.limb());
        }
        // les membres de caoutchouc etires sont dessines a part
        int gum = ClientState.gum(player.getId());
        if ((gum & 1) != 0) set.add(PartEntity.Limb.RIGHT_ARM);
        if ((gum & 2) != 0) set.add(PartEntity.Limb.LEFT_ARM);
        if ((gum & 4) != 0) set.add(PartEntity.Limb.RIGHT_LEG);
        if ((gum & 8) != 0) set.add(PartEntity.Limb.LEFT_LEG);
        return set;
    }

    private static void before(RenderLivingEvent.Pre<?, ?> event) {
        if (!(event.getEntity() instanceof AbstractClientPlayer player) || !(event.getRenderer().getModel() instanceof PlayerModel<?> model)) return;
        // fondue dans la neige : plus rien a voir
        if (ClientState.has(player.getId(), ClientState.SNOW_MELD)) {
            event.setCanceled(true);
            return;
        }
        int[] split = ClientState.splitOf(player.getId());
        if (split != null && !player.isInvisible()) {
            event.setCanceled(true);
            CutRender.draw(player, split[1], split[0] + event.getPartialTick(), event.getPartialTick(), away(player),
                    ClientState.has(player.getId(), ClientState.FLOAT), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        if (!player.isInvisible() && steelBody(player)) {
            event.setCanceled(true);
            steel(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // le leopard : le corps est celui de la forme prise
        if (!player.isInvisible() && ClientState.form(player.getId()) != 0) {
            event.setCanceled(true);
            NekoRender.draw(player, ClientState.form(player.getId()), event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // le mode fantome : le meme corps, a demi transparent
        if (GhostBody.draw(event, player)) return;
        // le phoenix, le kitsune et le dragon
        if (!player.isInvisible() && ClientState.zoan(player.getId())) {
            event.setCanceled(true);
            if (ClientState.fruit(player.getId()) == net.lecailloue.onepiece.Fruit.DRAGON) {
                DragonBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
                return;
            }
            ZoanRender.draw(player, ClientState.fruit(player.getId()), event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        if (ClientState.has(player.getId(), ClientState.CAR)) {
            event.setCanceled(true);
            car(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // PlayerRenderer remet toutes les parties visibles a chaque image
        EnumSet<PartEntity.Limb> away = away(player);
        // un squelette : la chair n'est plus dessinee, les os le sont par une couche a part
        if (ClientState.has(player.getId(), ClientState.SKELETON)) model.setAllVisible(false);
        // le bras tendu de Doflamingo est dessine a part
        if (ItoBody.aim(player, event.getPartialTick()) != null) model.rightArm.visible = model.rightSleeve.visible = false;
        // les bras ecartes de Barbe Blanche sont dessines a part
        if (GuraBody.of(player, event.getPartialTick()).spread()) {
            model.rightArm.visible = model.rightSleeve.visible = false;
            model.leftArm.visible = model.leftSleeve.visible = false;
        }
        if (away.contains(PartEntity.Limb.RIGHT_ARM)) model.rightArm.visible = model.rightSleeve.visible = false;
        if (away.contains(PartEntity.Limb.LEFT_ARM)) model.leftArm.visible = model.leftSleeve.visible = false;
        if (away.contains(PartEntity.Limb.TORSO)) model.body.visible = model.jacket.visible = false;
        boolean floating = ClientState.has(player.getId(), ClientState.FLOAT);
        if (floating || away.contains(PartEntity.Limb.RIGHT_LEG)) model.rightLeg.visible = model.rightPants.visible = false;
        if (floating || away.contains(PartEntity.Limb.LEFT_LEG)) model.leftLeg.visible = model.leftPants.visible = false;
        // la scie : on file en tournant sur soi-meme, tete la premiere
        if ((ClientState.gum(player.getId()) & 16) != 0) spin(player, event.getPartialTick(), event.getPoseStack(), 1);
    }

    /** La lenteur du corps d'acier ne doit pas zoomer la camera. */
    private static void fov(ComputeFovModifierEvent event) {
        if (steelBody(event.getPlayer())) event.setNewFovModifier(1F);
    }

    private static boolean steelBody(Entity player) {
        return !player.level().getEntitiesOfClass(SupaEntity.class, player.getBoundingBox().inflate(4),
                e -> e.ownerId() == player.getId() && e.kind() == SupaEntity.Kind.SPIDER).isEmpty();
    }

    /** Spider : tout le corps en acier, fige. */
    private static void steel(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        PlayerSkin skin = Limbs.skin(player);
        ResourceLocation metal = OnePieceMod.id("textures/entity/steel_skin.png");
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float headYaw = Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180 - yaw));
        pose.scale(0.9375F, 0.9375F, 0.9375F);
        limb(PartEntity.Limb.TORSO, 0, 1.125, skin, metal, pose, buffers, light);
        limb(PartEntity.Limb.RIGHT_ARM, 0.375, 1.125, skin, metal, pose, buffers, light);
        limb(PartEntity.Limb.LEFT_ARM, -0.375, 1.125, skin, metal, pose, buffers, light);
        limb(PartEntity.Limb.RIGHT_LEG, 0.125, 0.375, skin, metal, pose, buffers, light);
        limb(PartEntity.Limb.LEFT_LEG, -0.125, 0.375, skin, metal, pose, buffers, light);
        pose.translate(0, 1.5, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.wrapDegrees(headYaw - yaw)));
        pose.translate(0, 0.25, 0);
        Limbs.head(skin, metal, pose, buffers, light);
        pose.popPose();
    }

    private static void limb(PartEntity.Limb limb, double x, double y, PlayerSkin skin, ResourceLocation texture,
                             PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.translate(x, y, 0);
        Limbs.draw(limb, skin, texture, pose, buffers, light);
        pose.popPose();
    }

    /** Fait tourner le joueur autour de son axe lateral (sens : 1 pour tourner, -1 pour defaire). */
    private static void spin(AbstractClientPlayer player, float partialTick, PoseStack pose, int sense) {
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float angle = (player.tickCount + partialTick) * 55F * sense;
        pose.translate(0, 0.9, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.mulPose(Axis.XP.rotationDegrees(angle));
        pose.mulPose(Axis.YP.rotationDegrees(yaw));
        pose.translate(0, -0.9, 0);
    }

    private static void after(RenderLivingEvent.Post<?, ?> event) {
        if (event.getEntity() instanceof AbstractClientPlayer spinner && (ClientState.gum(spinner.getId()) & 16) != 0
                && event.getRenderer().getModel() instanceof PlayerModel<?>) {
            spin(spinner, event.getPartialTick(), event.getPoseStack(), -1);
        }
        if (!(event.getEntity() instanceof AbstractClientPlayer player) || player.isInvisible()) return;
        PoseStack pose = event.getPoseStack();
        float yaw = Mth.rotLerp(event.getPartialTick(), player.yBodyRotO, player.yBodyRot);
        pose.pushPose();
        // dans ce repere, +z est derriere le joueur
        pose.mulPose(Axis.YP.rotationDegrees(180 - yaw));
        if (ClientState.has(player.getId(), ClientState.FLOAT)) feet(player, pose, event.getMultiBufferSource(), event.getPackedLight());
        if (ClientState.has(player.getId(), ClientState.ROTTEN)) rotten(pose, event.getMultiBufferSource(), event.getPackedLight());
        pose.popPose();
    }

    /** En flottaison, les pieds restent au sol sous le joueur. */
    private static void feet(AbstractClientPlayer player, PoseStack pose, MultiBufferSource buffers, int light) {
        EnumSet<PartEntity.Limb> away = away(player);
        double height = Powers.heightAboveGround(player);
        PlayerSkin skin = Limbs.skin(player);
        pose.pushPose();
        pose.translate(0, -height + 0.375, 0);
        for (PartEntity.Limb leg : new PartEntity.Limb[]{PartEntity.Limb.RIGHT_LEG, PartEntity.Limb.LEFT_LEG}) {
            if (away.contains(leg)) continue;
            pose.pushPose();
            pose.translate(leg == PartEntity.Limb.RIGHT_LEG ? 0.125 : -0.125, 0, 0);
            Limbs.draw(leg, skin, pose, buffers, light);
            pose.popPose();
        }
        pose.popPose();
    }

    private static final Mesh CHEST = Mesh.ball(0.36F, 0.34F, 0.24F, 7, 0.1F, 71, true);
    private static final Mesh PAULDRON = Mesh.ball(0.27F, 0.22F, 0.29F, 7, 0.12F, 73, true);
    private static final Mesh BIG_FIST = Mesh.ball(0.33F, 0.32F, 0.35F, 6, 0.2F, 79, true);
    private static final Mesh CORE = Mesh.torus(0.13F, 0.045F, 14, 6);

    /** Punk Rotten : une armure de ferraille tordue avec des cornes et un bras enorme. */
    private static void rotten(PoseStack pose, MultiBufferSource buffers, int light) {
        // dans ce repere, +z est derriere le joueur : la face avant est en -z
        pose.pushPose();
        pose.translate(0, 1.15F, -0.02F);
        Shapes.solid(CHEST, pose, buffers, Shapes.IRON, light);
        JikiModels.heap(pose, buffers, light, 11, 16, 0, 0, 0, 0.34F, 0.32F, 0.22F, 0.22F);
        pose.translate(0, 0, -0.27F);
        Shapes.solid(CORE, pose, buffers, Shapes.EDGE, light);
        pose.popPose();
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate(side * 0.47F, 1.48F, 0);
            Shapes.solid(PAULDRON, pose, buffers, Shapes.SCRAP, light);
            pose.popPose();
            Shapes.solid(Mesh.horn(Mesh.v(side * 0.55F, 1.6F, 0), Mesh.v(side * 0.9F, 1.8F, 0), Mesh.v(side * 0.72F, 2.15F, -0.1F), 0.09F, 7),
                    pose, buffers, Shapes.EDGE, light);
            // les cornes du casque
            Shapes.solid(Mesh.horn(Mesh.v(side * 0.2F, 1.9F, 0), Mesh.v(side * 0.55F, 2.05F, 0), Mesh.v(side * 0.34F, 2.45F, -0.15F), 0.1F, 8),
                    pose, buffers, Shapes.IRON, light);
            JikiModels.heap(pose, buffers, light, 13 + side, 9, side * 0.16F, 0.28F, 0, 0.14F, 0.22F, 0.17F, 0.24F);
        }
        // bras droit (x positif dans ce repere) demesure
        Vector3f[] arm = Mesh.curve(Mesh.v(0.48F, 1.45F, 0), Mesh.v(0.95F, 1.2F, 0), Mesh.v(0.76F, 0.62F, -0.08F), 8);
        Shapes.solid(Mesh.tube(arm, Mesh.taper(9, 0.13F, 0.22F), 8, true), pose, buffers, Shapes.IRON, light);
        JikiModels.heap(pose, buffers, light, 17, 10, 0.86F, 1.08F, -0.02F, 0.16F, 0.3F, 0.16F, 0.26F);
        pose.pushPose();
        pose.translate(0.76F, 0.55F, -0.08F);
        Shapes.solid(BIG_FIST, pose, buffers, Shapes.SCRAP, light);
        JikiModels.heap(pose, buffers, light, 19, 12, 0, 0, 0, 0.3F, 0.3F, 0.32F, 0.3F);
        pose.popPose();
        JikiModels.heap(pose, buffers, light, 23, 10, -0.52F, 1.05F, 0, 0.14F, 0.34F, 0.15F, 0.22F);
    }

    /** Bara Bara Car : torse couche, tete devant, bras et jambes en guise de roues. */
    private static void car(AbstractClientPlayer player, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        PlayerSkin skin = Limbs.skin(player);
        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float spin = player.walkAnimation.position(partialTick) * 90;
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        // chassis : +z est l'avant
        pose.pushPose();
        pose.translate(0, 0.45, -0.05);
        pose.mulPose(Axis.XP.rotationDegrees(90));
        pose.mulPose(Axis.YP.rotationDegrees(180));   // ventre vers le sol
        Limbs.draw(PartEntity.Limb.TORSO, skin, pose, buffers, light);
        pose.popPose();
        pose.pushPose();
        pose.translate(0, 0.85, 0.3);
        pose.mulPose(Axis.YP.rotationDegrees(180));   // le visage regarde la route
        Limbs.head(skin, pose, buffers, light);
        pose.popPose();
        wheel(PartEntity.Limb.RIGHT_ARM, -0.45, 0.4, spin, skin, pose, buffers, light);
        wheel(PartEntity.Limb.LEFT_ARM, 0.45, 0.4, spin, skin, pose, buffers, light);
        wheel(PartEntity.Limb.RIGHT_LEG, -0.45, -0.45, spin, skin, pose, buffers, light);
        wheel(PartEntity.Limb.LEFT_LEG, 0.45, -0.45, spin, skin, pose, buffers, light);
        pose.popPose();
    }

    private static void wheel(PartEntity.Limb limb, double x, double z, float spin, PlayerSkin skin, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.translate(x, 0.38, z);
        pose.mulPose(Axis.XP.rotationDegrees(spin));
        Limbs.draw(limb, skin, pose, buffers, light);
        pose.popPose();
    }

    /** Vue a la premiere personne : pas de bras quand il est parti. */
    private static void hand(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && ClientState.has(mc.player.getId(), ClientState.SNOW_MELD)) {
            event.setCanceled(true);
            return;
        }
        // a la premiere personne, la forme de leopard cache le bras d'homme
        if (mc.player != null && (ClientState.form(mc.player.getId()) != 0 || ClientState.zoan(mc.player.getId())) && event.getItemStack().isEmpty()) {
            event.setCanceled(true);
            return;
        }
        if (mc.player == null || !event.getItemStack().isEmpty() || event.getHand() != InteractionHand.MAIN_HAND) return;
        if (away(mc.player).contains(PartEntity.Limb.RIGHT_ARM) || BladeHand.firstPerson(event)) {
            event.setCanceled(true);
            return;
        }
        // le bras d'os de Brook
        if (ClientState.has(mc.player.getId(), ClientState.SKELETON) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> {})) {
            event.setCanceled(true);
            return;
        }
        // l'epee de lumiere
        if (ClientState.has(mc.player.getId(), ClientState.LIGHT_SWORD) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> LightSword.draw(pose, event.getMultiBufferSource(),
                mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT, mc.player.tickCount + event.getPartialTick(), true))) {
            event.setCanceled(true);
            return;
        }
        // l'epee de neige
        if (ClientState.has(mc.player.getId(), ClientState.SNOW_SWORD) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> SnowModels.sword(pose, event.getMultiBufferSource(), event.getPackedLight(),
                mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT, true))) {
            event.setCanceled(true);
            return;
        }
        // le bras couvert de poison
        if (ClientState.venom(mc.player.getId()) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> VenomSkin.arm(pose, event.getMultiBufferSource(), event.getPackedLight(),
                mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT, mc.player.getId(), event.getPartialTick()))) {
            event.setCanceled(true);
            return;
        }
        // le gantelet de biscuit
        if (ClientState.has(mc.player.getId(), ClientState.BISCUIT) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> {
                    boolean rightHand = mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT;
                    if (ClientState.fruit(mc.player.getId()) == net.lecailloue.onepiece.Fruit.DORU) WaxArmor.gauntlet(pose, event.getMultiBufferSource(), event.getPackedLight(), rightHand);
                    else BisuModels.gauntlet(pose, event.getMultiBufferSource(), event.getPackedLight(), rightHand);
                })) {
            event.setCanceled(true);
            return;
        }
        // la boule de seisme autour du poing
        GuraBody.State quake = GuraBody.of(mc.player, event.getPartialTick());
        boolean right = mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT;
        float strength = right ? quake.right() : quake.left();
        if (strength > 0 && !mc.player.isInvisible() && BladeHand.bareHand(event, pose -> GuraBody.fist(pose,
                event.getMultiBufferSource(), right, strength * 0.65F, mc.player.tickCount + event.getPartialTick()))) {
            event.setCanceled(true);
        }
    }

    private BodyRender() {}
}
