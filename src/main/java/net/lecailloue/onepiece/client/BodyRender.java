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
        PartEntity.Limb punching = player instanceof AbstractClientPlayer puncher ? GumPunch.arm(puncher) : null;
        if (punching != null) set.add(punching);
        return set;
    }

    private static void before(RenderLivingEvent.Pre<?, ?> event) {
        if (!(event.getEntity() instanceof AbstractClientPlayer player) || !(event.getRenderer().getModel() instanceof PlayerModel<?> model)) return;
        // le pilote du Titan se dessine comme d'habitude, a sa place
        if (MagnetTitan.piloting) return;
        if (!player.isInvisible() && ClientState.titan(player.getId()) != 0 && event.getRenderer() instanceof net.minecraft.client.renderer.entity.player.PlayerRenderer renderer) {
            event.setCanceled(true);
            MagnetTitan.draw(player, renderer, 0, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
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
        // la troisieme forme du caoutchouc, gonflee : le Bastion
        if (!player.isInvisible() && BastionShow.on(player)) {
            event.setCanceled(true);
            BastionShow.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // la troisieme forme du caoutchouc : le Colosse, au skin du joueur
        if (!player.isInvisible() && ColosseBody.shown(player)) {
            event.setCanceled(true);
            ColosseBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // la seconde forme du caoutchouc : le skin du joueur sur un corps souple
        if (!player.isInvisible() && SurgeBody.shown(player)) {
            event.setCanceled(true);
            SurgeBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
            return;
        }
        // le mode fantome : le meme corps, a demi transparent
        if (GhostBody.draw(event, player)) return;
        // le phoenix, le kitsune et le dragon
        // le pterosaure : tant que le tourbillon de feu monte, on voit encore l'homme dedans
        boolean hatching = false;
        if (!player.isInvisible() && ClientState.ptero(player.getId()) != 0) {
            PteroBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight(), false);
            hatching = ClientState.zoanAge(player.getId()) + event.getPartialTick() < net.lecailloue.onepiece.PteroForm.SHOWN;
            if (!hatching) {
                event.setCanceled(true);
                return;
            }
        }
        // le titan solaire : pareil, l'homme se voit dans la colonne de lumiere avant que le titan jaillisse
        if (!player.isInvisible() && ClientState.solar(player.getId()) != 0) {
            SolarBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight(), false);
            hatching = ClientState.zoanAge(player.getId()) + event.getPartialTick() < net.lecailloue.onepiece.SolarForm.SHOWN;
            if (!hatching) {
                event.setCanceled(true);
                return;
            }
        }
        // le predateur jurassique : l'homme, puis l'hybride de lumiere, puis la bete
        if (!player.isInvisible() && ClientState.jura(player.getId()) != 0) {
            JuraBody.draw(player, event.getPartialTick(), event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight(), false);
            hatching = ClientState.zoanAge(player.getId()) + event.getPartialTick() < net.lecailloue.onepiece.JuraForm.SHOWN;
            if (!hatching) {
                event.setCanceled(true);
                return;
            }
        }
        if (!player.isInvisible() && ClientState.zoan(player.getId()) && !hatching) {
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
        if (away.contains(PartEntity.Limb.RIGHT_ARM) || MagnetTitan.armed(player, net.lecailloue.onepiece.JikiEntity.Kind.GIBSON) || SunaRenderer.armed(player)) model.rightArm.visible = model.rightSleeve.visible = false;
        if (away.contains(PartEntity.Limb.LEFT_ARM) || MagnetTitan.armed(player, net.lecailloue.onepiece.JikiEntity.Kind.BEAM)) model.leftArm.visible = model.leftSleeve.visible = false;
        if (away.contains(PartEntity.Limb.TORSO)) model.body.visible = model.jacket.visible = false;
        boolean floating = ClientState.has(player.getId(), ClientState.FLOAT);
        if (floating || away.contains(PartEntity.Limb.RIGHT_LEG)) model.rightLeg.visible = model.rightPants.visible = false;
        if (floating || away.contains(PartEntity.Limb.LEFT_LEG)) model.leftLeg.visible = model.leftPants.visible = false;
        // la scie : on file en tournant sur soi-meme, tete la premiere
        if ((ClientState.gum(player.getId()) & 16) != 0) spin(player, event.getPartialTick(), event.getPoseStack(), 1);
    }

    /** La lenteur du corps d'acier ou du titan solaire ne doit pas zoomer la camera. */
    private static void fov(ComputeFovModifierEvent event) {
        if (steelBody(event.getPlayer()) || ClientState.solar(event.getPlayer().getId()) != 0) event.setNewFovModifier(1F);
        // il court tres vite : la vue s'elargit un peu, pas plus
        if (ClientState.jura(event.getPlayer().getId()) != 0) event.setNewFovModifier(Math.min(event.getNewFovModifier(), 1.12F));
        if (event.getPlayer() instanceof AbstractClientPlayer player && SurgeBody.on(player)) event.setNewFovModifier(Math.min(event.getNewFovModifier(), 1.2F));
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
        // les plaques et les lames qui sortent du corps d'acier
        ZoanShot armor = new ZoanShot("blade_armor");
        armor.draw(pose, 1, buffers, light, "torse", "bras_right", "bras_left", "jambe_right", "jambe_left");
        pose.translate(0, 1.5, 0);
        pose.mulPose(Axis.YP.rotationDegrees(-Mth.wrapDegrees(headYaw - yaw)));
        pose.pushPose();
        pose.translate(0, -1.5, 0);
        armor.draw(pose, 1, buffers, light, "tete");
        pose.popPose();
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
    static void spin(AbstractClientPlayer player, float partialTick, PoseStack pose, int sense) {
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
        // le bras de caoutchouc d'un simple coup de poing
        if (event.getRenderer().getModel() instanceof PlayerModel<?>) GumPunch.draw(player, event.getPartialTick(), pose, event.getMultiBufferSource(), event.getPackedLight());
        float yaw = Mth.rotLerp(event.getPartialTick(), player.yBodyRotO, player.yBodyRot);
        pose.pushPose();
        // dans ce repere, +z est derriere le joueur
        pose.mulPose(Axis.YP.rotationDegrees(180 - yaw));
        if (ClientState.has(player.getId(), ClientState.FLOAT)) feet(player, pose, event.getMultiBufferSource(), event.getPackedLight());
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
        // a la premiere personne, la forme de leopard cache le bras d'homme ; dans le Titan, ce sont ses poings qu'on voit
        if (mc.player != null && (ClientState.form(mc.player.getId()) != 0 || ClientState.zoan(mc.player.getId()) || ClientState.titan(mc.player.getId()) != 0) && event.getItemStack().isEmpty()) {
            event.setCanceled(true);
            return;
        }
        if (mc.player == null || !event.getItemStack().isEmpty() || event.getHand() != InteractionHand.MAIN_HAND) return;
        if (away(mc.player).contains(PartEntity.Limb.RIGHT_ARM) || MagnetTitan.armed(mc.player, net.lecailloue.onepiece.JikiEntity.Kind.GIBSON) || SunaRenderer.armed(mc.player) || BladeHand.firstPerson(event) || IceBlade.firstPerson(event)) {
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
        // les enormes mains du Bastion
        if (BastionShow.on(mc.player) && !mc.player.isInvisible()) {
            event.setCanceled(true);
            BastionShow.eyes(event, mc.player);
            return;
        }
        // l'avant-bras de cristal du Colosse ; pendant ses attaques, ses deux bras sont dessines a part
        if (ClientState.gear(mc.player.getId()) > 0 && !mc.player.isInvisible()) {
            event.setCanceled(true);
            if (!ColosseBody.busy(mc.player)) BladeHand.otherHand(event, pose -> ColosseBody.arm(pose, event.getMultiBufferSource(), event.getPackedLight(),
                    mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT, mc.player));
            return;
        }
        // la premiere forme du caoutchouc : pendant un coup de poing, son bras est dessine dans le monde (GumPunch)
        if (event.getHand() == net.minecraft.world.InteractionHand.MAIN_HAND && GumPunch.arm(mc.player) != null) {
            event.setCanceled(true);
            return;
        }
        // la seconde forme : son bras souple, et l'autre quand il frappe
        if (SurgeBody.on(mc.player) && !mc.player.isInvisible()) {
            event.setCanceled(true);
            SurgeBody.eyes(event, mc.player);
            return;
        }
        // le gantelet de cire
        if (ClientState.has(mc.player.getId(), ClientState.BISCUIT) && !mc.player.isInvisible()
                && BladeHand.bareHand(event, pose -> WaxArmor.gauntlet(pose, event.getMultiBufferSource(), event.getPackedLight(),
                mc.player.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT))) {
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
