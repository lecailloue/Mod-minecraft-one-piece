package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import java.util.HashMap;
import java.util.Map;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.ship.ShipDeck;
import net.lecailloue.onepiece.ship.ShipEntity;
import net.lecailloue.onepiece.ship.ShipGear;
import net.lecailloue.onepiece.ship.ShipPlan;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Les bateaux du createur du mod, avec leurs propres animations : au mouillage et en route, melangees selon la vitesse, et par-dessus les voiles qu'on
 * hisse, les portes, les coffres et la roue. Chaque coin de face a sa part de ciel et la lumiere des lanternes (tools/bateaux.py). Ce qui ne bouge
 * jamais sur le grand navire est dessine par {@link ShipHull}.
 */
final class ShipRenderer extends EntityRenderer<ShipEntity> {
    /** De plus loin, on ne distingue plus ce qu'il y a dans les cabines. */
    private static final double ROOMS = 45;

    /** Un modele, et de quoi le mettre en mouvement sans rien fabriquer a chaque image. */
    private static final class Rig {
        final ZoanModel m;
        final float[][] r, move, size, furl, none;
        final Quaternionf[] turn;
        final int hull;
        final int[] wheels, sails;
        final boolean[] hide;
        /** Les os qu'on ne voit que de l'interieur ; ceux que la carte graphique garde en memoire ; la fumee, les canons, la brume. */
        final boolean[] room, fixed, smoke, battery, mist, loose;
        /** Pour l'eclair d'un canon, le numero de ce canon ; -1 pour les autres os. */
        final int[] flash;
        /** Ce que les vitrines montrent tant qu'elles sont vides, et la capsule de chaque bord. */
        final int[] relics;
        final int pod, bay;
        /** Un canon tire en ce moment. */
        boolean shooting;
        final ShipHull still;
        /** Un grand bateau tangue a peine : le pont reste sous les pieds jusqu'a la proue. */
        final float bob;
        final int canoe;

        Rig(ShipPlan plan) {
            m = ZoanModel.of(plan.name);
            int n = m.name.length;
            r = new float[n][3];
            move = new float[n][3];
            size = new float[n][3];
            furl = new float[n][3];
            none = new float[n][3];
            turn = new Quaternionf[n];
            hide = new boolean[n];
            hull = m.bone("coque");
            wheels = new int[plan.wheels.length];
            for (int i = 0; i < wheels.length; i++) wheels[i] = m.bone(plan.wheels[i]);
            ZoanModel.Anim cloth = m.anims.get("sails_furl");
            sails = java.util.stream.IntStream.range(0, n).filter(i -> cloth.size[i] != null).toArray();
            room = new boolean[n];
            for (int i = 0; i < n; i++) {
                String name = m.name[i];
                room[i] = name.startsWith("int_") || name.startsWith("couvercle_") || name.startsWith("poisson_") || name.startsWith("roue_") || name.equals("volant") || name.equals("barre_int")
                        || name.startsWith("coeur") || name.startsWith("rotor_") || name.equals("livre") || name.startsWith("rune_") || name.equals("orbite") || name.startsWith("lampe_brume_") || name.startsWith("relique_") || name.equals("capsule_baie");
            }
            battery = new boolean[n];
            mist = new boolean[n];
            flash = new int[n];
            for (int i = 0; i < n; i++) {
                battery[i] = m.name[i].startsWith("canon_");
                mist[i] = m.name[i].startsWith("brume_");
                flash[i] = m.name[i].startsWith("feu_") ? Integer.parseInt(m.name[i].substring(4)) - 1 : -1;
            }
            // ce qui peut disparaitre d'un instant a l'autre ne va pas avec le reste de l'interieur
            loose = new boolean[n];
            for (int i = 0; i < n; i++) loose[i] = m.name[i].startsWith("relique_") || m.name[i].equals("capsule_baie");
            relics = java.util.stream.IntStream.rangeClosed(1, 5).map(i -> m.bone("relique_" + i)).toArray();
            pod = m.bone("capsule");
            bay = m.bone("capsule_baie");
            smoke = new boolean[n];
            for (int i = 0; i < n; i++) smoke[i] = m.name[i].startsWith("fumee_");
            canoe = m.bone("canot");
            int faces = 0;
            for (float[] v : m.solid) faces += v.length / ZoanModel.STRIDE / 4;
            // un petit bateau se dessine face apres face ; les autres sont confies a la carte graphique
            still = faces > 9000 ? new ShipHull(m, hull, room, battery, loose) : null;
            fixed = still == null ? new boolean[n] : still.fixed;
            float tilt = 0;
            for (String name : new String[]{"float", "sail"}) {
                float[] keys = m.anims.get(name).turn[hull];
                for (int i = 0; keys != null && i < keys.length; i += 4) tilt = Math.max(tilt, Math.abs(keys[i + 1]));
            }
            bob = still == null ? 1 : Math.min(1, 0.1F / (float) (plan.reach * Math.toRadians(Math.max(0.01F, tilt))));
        }

        void reset() {
            for (int i = 0; i < r.length; i++) for (int a = 0; a < 3; a++) {
                r[i][a] = move[i][a] = 0;
                size[i][a] = furl[i][a] = 1;
            }
        }
    }

    private static final Map<String, Rig> RIGS = new HashMap<>();

    ShipRenderer(EntityRendererProvider.Context context) { super(context); }

    private static Rig rig(ShipEntity ship) { return RIGS.computeIfAbsent(ship.plan.name, name -> new Rig(ship.plan)); }

    static ZoanModel model(ShipEntity ship) { return ZoanModel.of(ship.plan.name); }

    @Override
    public ResourceLocation getTextureLocation(ShipEntity ship) { return model(ship).texture; }

    @Override
    public void render(ShipEntity ship, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        ShipShow show = ShipClient.show(ship);
        boolean shadow = Glow.shadow();
        if (shadow && show.cast == ShipClient.image) return;
        if (shadow) show.cast = ShipClient.image;
        else show.drawn = ShipClient.image;
        Object name = Glow.unname();
        try {
            paint(ship, show, shadow, partial, pose, buffers, light);
        } finally {
            Glow.rename(name);
        }
        if (!shadow) super.render(ship, yaw, partial, pose, buffers, light);
    }

    /** Des shaders ne dessinent l'ombre que du joueur : elle emporte alors celle du bateau, sinon le soleil entrerait dans les cabines. */
    static void shade(RenderPlayerEvent.Pre event) {
        Player me = Minecraft.getInstance().player;
        if (event.getEntity() != me || me == null || !Glow.shadow()) return;
        float partial = event.getPartialTick();
        for (ShipEntity ship : ShipDeck.fleet(me.level())) {
            if (ship.level() != me.level() || !ship.close(me) || ShipClient.show(ship).cast == ShipClient.image) continue;
            Vec3 off = ship.getPosition(partial).subtract(me.getPosition(partial));
            var out = Minecraft.getInstance().getEntityRenderDispatcher();
            event.getPoseStack().pushPose();
            event.getPoseStack().translate(off.x, off.y, off.z);
            out.getRenderer(ship).render(ship, 0, partial, event.getPoseStack(), event.getMultiBufferSource(), out.getPackedLightCoords(ship, partial));
            event.getPoseStack().popPose();
        }
    }

    private static void paint(ShipEntity ship, ShipShow show, boolean shadow, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        Rig rig = rig(ship);
        ZoanModel m = rig.m;
        rig.reset();
        float time = (show.clock + partial) / 20F, way = Mth.lerp(partial, show.wayO, show.way);
        m.anims.get("float").apply(time, 1 - way, rig.r, rig.move, rig.size);
        m.anims.get("sail").apply(time, way, rig.r, rig.move, rig.size);
        for (int i = 0; i < show.lid.length; i++) {
            float at = Mth.lerp(partial, show.lidO[i], show.lid[i]);
            if (at <= 0) continue;
            ZoanModel.Anim anim = show.opening[i] ? show.opens[i] : show.closes[i];
            anim.apply((show.opening[i] ? at : 1 - at) * anim.length, 1, rig.r, rig.move, rig.size);
        }
        // les voiles se replient ou se gonflent par-dessus leur propre mouvement
        float cloth = Mth.lerp(partial, show.clothO, show.cloth);
        if (cloth < 1) {
            ZoanModel.Anim anim = m.anims.get(show.hoisting ? "sails_unfurl" : "sails_furl");
            anim.apply((show.hoisting ? cloth : 1 - cloth) * anim.length, 1, rig.none, rig.none, rig.furl);
            for (int i : rig.sails) for (int a = 0; a < 3; a++) rig.size[i][a] *= rig.furl[i][a];
        }
        for (int i : rig.wheels) rig.r[i][2] -= 135 * Mth.lerp(partial, show.wheelO, show.wheel);
        boolean great = rig.still != null, rooms = true, fire = ship.state(ShipGear.FIRE);
        if (great) {
            for (int a = 0; a < 3; a++) {
                rig.r[rig.hull][a] *= rig.bob;
                rig.move[rig.hull][a] *= rig.bob;
            }
            Vec3 eye = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
            double dx = Math.max(0, Math.hypot(eye.x - ship.getX(), eye.z - ship.getZ()) - ship.plan.reach), dy = Math.max(0, eye.y - ship.getY() - ship.plan.deck - 8);
            rooms = !shadow && dx * dx + dy * dy < ROOMS * ROOMS;
            if (rooms) {
                play(rig, "engine", Mth.lerp(partial, show.steamO, show.steam) / 20F);
                play(rig, "aquarium", time);
                play(rig, "enchant", time);
                play(rig, "mist_heart", time);
            }
            rig.shooting = false;
            for (int i = 0; i < show.shots.length; i++) if (show.shots[i] >= 0) {
                rig.shooting = true;
                play(rig, "cannon_" + (i + 1) + "_fire", (show.shots[i] + partial) / 20F);
            }
            if (show.roar >= 0) play(rig, "roar", (show.roar + partial) / 20F);
            if (show.haul != 0) play(rig, "capstan", Mth.lerp(partial, show.haulO, show.haul) / 20F);
            if (fire && m.anims.containsKey("smoke")) m.anims.get("smoke").apply(time, 1, rig.r, rig.move, rig.size);
            if (show.clap >= 0) m.anims.get("claws_snap").apply((show.clap + partial) / 20F, 1, rig.r, rig.move, rig.size);
        }
        // un canot a la mer est une vraie barque ; un four eteint ne fume pas
        boolean afloat = show.canoe >= 0 && show.lid[show.canoe] >= 1 && show.opening[show.canoe];
        // de meme une capsule de plongee sortie ; un canon qui ne tire pas n'a pas d'eclair ; la brume se dessine a part
        boolean away = show.pod >= 0 && show.lid[show.pod] >= 1 && show.opening[show.pod];
        for (int i = 0; i < rig.hide.length; i++) rig.hide[i] = !rooms && rig.room[i] || rig.smoke[i] && !fire || i == rig.canoe && afloat || rig.mist[i]
                || i == rig.pod && away || i == rig.bay && ship.state(ShipGear.BAY) || rig.flash[i] >= 0 && show.shots[rig.flash[i]] < 0;
        for (int i = 0; i < rig.relics.length; i++) if (rig.relics[i] >= 0 && !ship.relic(i).isEmpty()) rig.hide[rig.relics[i]] = true;
        rig.r[rig.hull][2] += (great ? 0.5F : 1) * Mth.lerp(partial, show.heelO, show.heel);
        for (int i = 0; i < rig.turn.length; i++) rig.turn[i] = ZoanModel.euler(m.rest[i][0] + rig.r[i][0], m.rest[i][1] + rig.r[i][1], m.rest[i][2] + rig.r[i][2]);

        int sky = LightTexture.sky(light), torch = LightTexture.block(light);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(partial, ship.yRotO, ship.getYRot())));
        if (ship.plan.draft > 1 && !shadow) bilge(ship.plan, pose.last(), buffers.getBuffer(RenderType.waterMask()));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture));
        for (int i = 0; i < m.name.length; i++) if (m.parent[i] < 0) bone(rig, i, pose, out, sky, torch, rooms || shadow);
        if (!shadow && rooms && rig.relics[0] >= 0) relics(ship, rig, time, pose, buffers, sky, torch);
        if (!shadow && show.mist >= 0 && show.lid[show.mist] > 0) fog(rig, Mth.lerp(partial, show.lidO[show.mist], show.lid[show.mist]), time, pose, buffers.getBuffer(RenderType.entityTranslucent(MIST)), light);
        pose.popPose();
    }

    private static void play(Rig rig, String name, float time) {
        ZoanModel.Anim anim = rig.m.anims.get(name);
        if (anim != null) anim.apply(time, 1, rig.r, rig.move, rig.size);
    }

    /** Se place dans le repere de cet os, qui tient directement a la coque ou qui est la coque. */
    private static void enter(Rig rig, int i, PoseStack pose) {
        float[] o = rig.m.pivot[i], d = rig.move[i], k = rig.size[i];
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(rig.turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
    }

    /** Les objets exposes dans les vitrines tournent lentement sous leur verre. */
    private static void relics(ShipEntity ship, Rig rig, float time, PoseStack pose, MultiBufferSource buffers, int sky, int torch) {
        ShipPlan plan = ship.plan;
        for (int g = 0; g < plan.gears.length; g++) {
            if (!plan.gearNames[g].startsWith("vitrine_")) continue;
            int i = Integer.parseInt(plan.gearNames[g].substring(8)) - 1;
            if (ship.relic(i).isEmpty()) continue;
            double[] z = plan.gears[g];
            double x = (z[0] + z[3]) / 2, y = z[1] + 2.1, w = (z[2] + z[5]) / 2;
            pose.pushPose();
            enter(rig, rig.hull, pose);
            pose.scale(16, 16, 16);
            pose.translate(x, y + 0.05 * Mth.sin(time * 1.6F + i), w);
            pose.mulPose(Axis.YP.rotationDegrees(time * 24 + i * 70));
            pose.scale(0.75F, 0.75F, 0.75F);
            Minecraft.getInstance().getItemRenderer().renderStatic(ship.relic(i), ItemDisplayContext.FIXED, LightTexture.pack(Math.max(torch, plan.lamp(x, y, w)), sky / 3), OverlayTexture.NO_OVERLAY,
                    pose, buffers, ship.level(), i);
            pose.popPose();
        }
    }

    private static final ResourceLocation MIST = OnePieceMod.id("textures/entity/brume.png");

    /** La brume du Corbeau : de grands lambeaux pales, a demi transparents, tournes vers celui qui regarde. Ils sont la ou l'animation du modele pousse ses voiles, et derivent un peu. */
    private static void fog(Rig rig, float grown, float time, PoseStack pose, VertexConsumer out, int light) {
        ZoanModel m = rig.m;
        var camera = Minecraft.getInstance().gameRenderer.getMainCamera();
        Vector3f left = camera.getLeftVector(), up = camera.getUpVector(), at = new Vector3f();
        Matrix4f place = pose.last().pose();
        int alpha = (int) (92 * Math.min(1, grown * 2));
        for (int i = 0; i < m.name.length; i++) {
            if (!rig.mist[i]) continue;
            float[] o = m.pivot[i], d = rig.move[i];
            place.transformPosition(o[0] + d[0] + 20 * Mth.sin(time * 0.21F + i * 1.7F), o[1] + d[1] + 10 * Mth.sin(time * 0.3F + i), o[2] + d[2] + 24 * Mth.sin(time * 0.17F + i * 2.3F), at);
            float wide = rig.size[i][0] * 0.125F, tall = rig.size[i][0] * 0.085F;
            boolean flip = i % 2 == 0;
            for (int k = 0; k < 4; k++) {
                float x = k == 0 || k == 3 ? wide : -wide, y = k < 2 ? -tall : tall;
                out.addVertex(at.x + left.x() * x + up.x() * y, at.y + left.y() * x + up.y() * y, at.z + left.z() * x + up.z() * y).setColor(255, 255, 255, alpha)
                        .setUv(x > 0 == flip ? 0 : 1, k < 2 ? 1 : 0).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(0, 1, 0);
            }
        }
    }

    /** "floors" : avec les pieces, qu'on les voie ou qu'elles fassent de l'ombre. */
    private static void bone(Rig rig, int i, PoseStack pose, VertexConsumer out, int sky, int torch, boolean floors) {
        if (rig.hide[i]) return;
        ZoanModel m = rig.m;
        float[] o = m.pivot[i], d = rig.move[i], k = rig.size[i];
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(rig.turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        PoseStack.Pose at = pose.last();
        if (i == rig.hull && rig.still != null) rig.still.draw(at, sky, torch, floors, !rig.shooting);
        if (!rig.fixed[i] || rig.battery[i] && rig.shooting) {
            float[] v = m.solid[i];
            byte[] shade = m.shade[i];
            for (int p = 0, c = 0; p < v.length; p += ZoanModel.STRIDE, c++) {
                out.addVertex(at, v[p], v[p + 1], v[p + 2]).setColor(255, 255, 255, 255).setUv(v[p + 3], v[p + 4]).setOverlay(OverlayTexture.NO_OVERLAY)
                        .setLight(light(shade[c], sky, torch)).setNormal(at, v[p + 5], v[p + 6], v[p + 7]);
            }
        }
        // le verre des lanternes
        ZoanRender.shine(m.glow[i], at, out, OverlayTexture.NO_OVERLAY);
        for (int child : m.children[i]) bone(rig, child, pose, out, sky, torch, floors);
        pose.popPose();
    }

    /** Ce qui eclaire ce coin de face : la lanterne la plus proche ou la torche d'a cote, et la part de ciel qu'il voit. */
    static int light(byte shade, int sky, int torch) {
        int s = shade & 255;
        return LightTexture.pack(Math.max(torch, Math.min(14, s >> 4)), (sky * (s & 15) + 7) / 15);
    }

    /** La cale du grand navire est sous le niveau de la mer : ce voile invisible, tendu d'un bord a l'autre, empeche le jeu de peindre l'eau par-dessus. */
    private static void bilge(ShipPlan plan, PoseStack.Pose at, VertexConsumer out) {
        double[][] line = plan.waterline;
        float gap = Glow.shaders() ? 0.16F : 0.06F;
        for (int side = -1; side <= 1; side += 2) {
            float y = (float) plan.draft + side * gap;
            for (int i = 0; i + 1 < line.length; i++) {
                float z0 = (float) line[i][0], z1 = (float) line[i + 1][0], w0 = (float) line[i][1] - 0.15F, w1 = (float) line[i + 1][1] - 0.15F;
                if (w0 <= 0 || w1 <= 0) continue;
                // vu du dessus, puis vu du dessous
                out.addVertex(at, -w0, y, z0);
                out.addVertex(at, -w1, y, z1);
                out.addVertex(at, w1, y, z1);
                out.addVertex(at, w0, y, z0);
                out.addVertex(at, w0, y, z0);
                out.addVertex(at, w1, y, z1);
                out.addVertex(at, -w1, y, z1);
                out.addVertex(at, -w0, y, z0);
            }
        }
    }
}
