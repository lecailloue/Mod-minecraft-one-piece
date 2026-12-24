package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.PhoenixForm;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

/** Dessine le joueur change en phoenix (trois poses melangees, ailes qui battent) ou en kitsune (animations de Blockbench). */
public final class ZoanRender {
    /** Blocs par unite : le phoenix fait 6 blocs d'envergure, 3,5 de long et 2 de haut ; le kitsune 2,6 blocs de haut aux oreilles. */
    private static final float PHOENIX_UNIT = 1 / 16F, KITSUNE_UNIT = 2.6F / 64.3F;

    /** Ce qui se poursuit d'une image a l'autre pour un joueur : melanges de poses, pas, battements d'ailes. */
    private static final class State {
        float time = Float.NaN, air, forward, walk, run, stride, flap, tilt, roll, sneak, bodyYaw, attack = 10, swing;
        /** L'attaque du phenix (voir PhoenixForm), celle d'avant, et quand elle a commence. */
        int act, before;
        float since;
    }

    private static final Map<Integer, State> STATES = new HashMap<>();

    public static void draw(AbstractClientPlayer player, Fruit fruit, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean phoenix = fruit == Fruit.PHOENIX;
        ZoanModel model = ZoanModel.of(phoenix ? "phoenix" : "kitsune");
        int n = model.name.length;
        State s = STATES.computeIfAbsent(player.getId(), id -> new State());
        float now = player.tickCount + partialTick, dt = now - s.time;
        boolean fresh = !(dt >= -2 && dt < 40);
        if (fresh) dt = 0;
        else if (dt < 0) dt = 0;
        else s.time = now;
        if (fresh) s.time = now;

        float yaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        Look look = new Look(player, partialTick, yaw);
        // un coup donne : l'attaque se joue en entier, meme si le bras est plus rapide
        float hand = player.getAttackAnim(partialTick);
        if (hand > 0 && (s.swing == 0 || hand < s.swing)) s.attack = 0;
        else s.attack += dt / 20F;
        s.swing = hand;

        Quaternionf[] turn = new Quaternionf[n];
        float[][] move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        float height = phoenix ? phoenix(model, s, player, look, now, dt, fresh, turn, size) : kitsune(model, s, player, look, now, dt, fresh, turn, move, size);

        // dans son cocon, on ne le voit plus
        if (phoenix && s.act == PhoenixForm.EGG && now - s.since > 7) return;
        pose.pushPose();
        // le modele regarde vers -Z : on le retourne pour qu'il regarde vers l'avant du joueur
        pose.mulPose(Axis.YP.rotationDegrees(180F - yaw));
        float unit = phoenix ? PHOENIX_UNIT : KITSUNE_UNIT;
        pose.scale(unit, unit, unit);
        float spin = phoenix && s.act == PhoenixForm.DIVE ? 24 * Mth.clamp(now - s.since - PhoenixForm.DIVE_FROM, 0, 30) : 0;
        if (phoenix && (Math.abs(s.tilt) > 0.1F || Math.abs(s.roll) > 0.1F || spin > 0)) {
            pose.translate(0, 14, 0);
            pose.mulPose(Axis.ZP.rotationDegrees(s.roll));
            pose.mulPose(Axis.XP.rotationDegrees(s.tilt));
            pose.mulPose(Axis.ZP.rotationDegrees(spin));
            pose.translate(0, -14, 0);
        }
        pose.translate(0, height, 0);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(model.texture));
        int overlay = LivingEntityRenderer.getOverlayCoords(player, 0);
        // le phoenix est fait de feu : il brille de lui-meme, et ses flammes defilent image par image
        if (phoenix) light = Glow.light();
        if (model.frames > 0) model.frame = (int) (now * 0.6F);
        upright(model, pose);
        for (int i = 0; i < n; i++) if (model.parent[i] < 0) bone(model, model.solid, i, turn, move, size, pose, consumer, overlay, light);
        if (model.mist && !Glow.shadow()) {
            consumer = buffers.getBuffer(Glow.veil(model.texture));
            for (int i = 0; i < n; i++) if (model.parent[i] < 0) mist(model, i, turn, move, size, pose, consumer, overlay);
        }
        pose.popPose();
    }

    /** La tete par rapport au corps, et la vitesse du joueur en blocs par tick. */
    private static final class Look {
        final float yaw, pitch, speed, climb;

        Look(AbstractClientPlayer player, float partialTick, float body) {
            yaw = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot) - body), -70, 70);
            pitch = Mth.clamp(Mth.lerp(partialTick, player.xRotO, player.getXRot()), -50, 50);
            double dx = player.getX() - player.xo, dz = player.getZ() - player.zo;
            speed = (float) Math.sqrt(dx * dx + dz * dz);
            climb = (float) (player.getY() - player.yo);
        }
    }

    /** Rapproche une valeur de son but, a la meme vitesse quel que soit le nombre d'images par seconde. */
    private static float toward(float value, float goal, float rate, float dt, boolean snap) {
        return snap ? goal : value + (goal - value) * (1 - (float) Math.exp(-rate * dt));
    }

    // ------------------------------------------------------------------ kitsune

    private static float kitsune(ZoanModel m, State s, AbstractClientPlayer player, Look look, float now, float dt, boolean fresh,
                                 Quaternionf[] turn, float[][] move, float[][] size) {
        boolean ground = player.onGround() || player.isInWater() || player.getAbilities().flying;
        s.walk = toward(s.walk, Mth.clamp(look.speed / 0.12F, 0, 1), 0.35F, dt, fresh);
        s.run = toward(s.run, !ground || player.isSprinting() || look.speed > 0.42F ? 1 : 0, 0.3F, dt, fresh);
        s.sneak = toward(s.sneak, player.isCrouching() ? 1 : 0, 0.3F, dt, fresh);
        // la foulee : un tour en 1,2 s au pas, 0,6 s a la course ; elle ralentit en l'air
        s.stride += dt / 20F / Mth.lerp(s.run, 1.2F, 0.6F) * Mth.clamp(look.speed / Mth.lerp(s.run, 0.25F, 0.5F), 0.5F, 1.3F) * (ground ? 1 : 0.35F);

        float age = ClientState.zoanAge(player.getId()) / 20F;
        ZoanModel.Anim howl = m.anims.get("howl"), attack = m.anims.get("attack");
        // le hurlement de la transformation, coupe des qu'on bouge
        float cry = age < howl.length ? Math.min(1, age * 5) * Math.min(1, (howl.length - age) * 2) * Math.max(0, 1 - s.walk * 3) : 0;
        float bite = s.attack < attack.length ? Math.min(1, s.attack * 12) * Math.min(1, (attack.length - s.attack) * 6) : 0;
        float still = (1 - s.walk) * (1 - cry), left = 1 - bite;

        int n = m.name.length;
        float[][] r = new float[n][3];
        m.anims.get("idle").apply(now / 20F, still * (1 - s.sneak) * left, r, move, size);
        m.anims.get("growl").apply(now / 20F, still * s.sneak * left, r, move, size);
        howl.apply(age, cry * (1 - s.walk) * left, r, move, size);
        m.anims.get("walk").apply(s.stride * m.anims.get("walk").length, s.walk * (1 - s.run) * left, r, move, size);
        m.anims.get("run").apply(s.stride * m.anims.get("run").length, s.walk * s.run * left, r, move, size);
        attack.apply(s.attack, bite, r, move, size);

        float free = 1 - cry;
        int neck = m.bone("neck"), head = m.bone("head");
        r[neck][0] -= look.pitch * 0.3F * free;
        r[neck][1] -= look.yaw * 0.4F * free;
        r[head][0] -= look.pitch * 0.5F * free;
        r[head][1] -= look.yaw * 0.6F * free;
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);
        return 0;
    }

    // ------------------------------------------------------------------ phoenix

    private static float phoenix(ZoanModel m, State s, AbstractClientPlayer player, Look look, float now, float dt, boolean fresh,
                                 Quaternionf[] turn, float[][] size) {
        boolean ground = player.onGround() && !player.getAbilities().flying;
        s.air = toward(s.air, ground ? 0 : 1, 0.25F, dt, fresh);
        s.forward = toward(s.forward, Math.max(Mth.clamp((look.speed - 0.1F) / 0.15F, 0, 1), Mth.clamp((-look.climb - 0.25F) / 0.3F, 0, 1)), 0.18F, dt, fresh);
        s.walk = toward(s.walk, ground ? Mth.clamp(look.speed / 0.15F, 0, 1) : 0, 0.35F, dt, fresh);
        s.stride += dt * 0.42F;
        Act a = act(s, player, now);
        // en montant le nez se leve, en piquant il plonge ; en tournant l'aile interieure baisse
        float slope = (float) Math.toDegrees(Math.atan2(look.climb, Math.max(look.speed, 0.15F)));
        s.tilt = a.fold > 0.3F ? toward(s.tilt, Mth.clamp(slope, -88, 80), 0.6F, dt, fresh) : toward(s.tilt, s.air * s.forward * Mth.clamp(slope, -65, 40), 0.2F, dt, fresh);
        float spin = fresh || dt <= 0 ? 0 : Mth.wrapDegrees(player.yBodyRot - player.yBodyRotO);
        s.roll = toward(s.roll, -Mth.clamp(spin * 4, -35, 35) * s.forward * s.air, 0.12F, dt, fresh);

        int n = m.name.length;
        ZoanModel.Pose sol = m.poses.get("sol"), vol = m.poses.get("vol"), face = m.poses.get("face");
        float air = Math.max(s.air, a.fold), forward = Math.max(s.forward, a.fold);
        for (int i = 0; i < n; i++) {
            boolean wing = wing(m, i);
            // une attaque ouvre les ailes meme au sol ; en piquant, il les replie a moitie
            turn[i] = new Quaternionf(sol.turn()[i]).slerp(new Quaternionf(face.turn()[i]).slerp(vol.turn()[i], forward), wing ? Math.max(air, a.open) : air);
            if (wing && a.fold > 0) turn[i].slerp(sol.turn()[i], 0.62F * a.fold);
        }
        float height = Mth.lerp(air, sol.y(), Mth.lerp(forward, face.y(), vol.y()));

        // battements : amples sur place et en montee, presque rien en piquant ; au sol, juste un souffle
        float dive = Mth.clamp((-look.climb - 0.15F) / 0.35F, 0, 1), rise = Mth.clamp(look.climb / 0.3F, 0, 1);
        s.flap += dt * Mth.TWO_PI / Mth.lerp(s.forward, 15F, 22F - 8F * rise);
        float power = s.air * (1 - 0.88F * dive) * (1 - Math.max(a.open, a.fold));
        float breathe = Mth.sin(now * 0.08F) * 2F * (1 - s.air);
        for (int side = 1; side >= -1; side -= 2) {
            String k = side > 0 ? "_d" : "_g";
            world(m, turn, "aile1" + k, 0, 0, 1, side * ((26F - 8F * s.forward) * power * Mth.sin(s.flap) - 8F * s.forward * power + breathe));
            world(m, turn, "aile2" + k, 0, 0, 1, side * 18F * power * Mth.sin(s.flap - 0.9F));
            world(m, turn, "aile3" + k, 0, 0, 1, side * 15F * power * Mth.sin(s.flap - 1.7F));
            world(m, turn, "aile1" + k, 0, 0, 1, side * a.lift);
            world(m, turn, "aile1" + k, 0, 1, 0, side * a.sweep);
            world(m, turn, "aile2" + k, 0, 0, 1, side * a.bend);
            world(m, turn, "aile3" + k, 0, 0, 1, side * a.bend * 0.8F);
            // la marche : une patte apres l'autre
            float step = Mth.sin(s.stride + (side > 0 ? 0 : Mth.PI));
            world(m, turn, "cuisse" + k, 1, 0, 0, 30F * step * s.walk);
            world(m, turn, "tibia" + k, 1, 0, 0, -26F * Math.max(0, Mth.cos(s.stride + (side > 0 ? 0 : Mth.PI))) * s.walk);
        }
        height -= Mth.sin(s.flap) * 1.6F * power;

        // la tete suit le regard et reste droite quand le corps s'incline
        world(m, turn, "cou_haut", 0, 1, 0, -look.yaw * 0.35F);
        world(m, turn, "tete", 0, 1, 0, -look.yaw * 0.5F);
        world(m, turn, "tete", 1, 0, 0, -look.pitch * 0.6F * (1 - 0.6F * s.forward * s.air) - s.tilt * 0.4F);
        float peck = s.attack < 0.5F ? Mth.sin(s.attack / 0.5F * Mth.PI) : 0;
        local(m, turn, "bec_bas", -28F * Math.max(peck, a.beak));
        world(m, turn, "cou_bas", 1, 0, 0, -34F * peck + a.neck);
        world(m, turn, "tete", 1, 0, 0, 14F * peck + a.head);
        world(m, turn, "corps", 1, 0, 0, a.body - 8F * peck);

        // rubans, chaines et flammes
        for (int i = 0; i < n; i++) {
            String name = m.name[i];
            boolean chain = name.startsWith("chaine");
            if (chain || name.startsWith("queue") || name.startsWith("ruban")) {
                int rank = Integer.parseInt(name.substring(name.lastIndexOf('_') + 1));
                float wave = Mth.sin(now * (0.10F + 0.08F * s.forward) - rank * (chain ? 0.35F : 0.7F) + (name.contains("_g") ? 1.3F : 0));
                turn[i].rotateX((float) Math.toRadians(wave * (chain ? 2.2F : 6F) * (0.25F + 0.75F * s.air)));
            } else if (name.startsWith("flamme")) {
                float beat = Mth.sin(now * 0.55F + i * 1.7F) * 0.10F + Mth.sin(now * 0.93F + i) * 0.07F;
                size[i][1] = 1 + beat;
                size[i][0] = size[i][2] = 1 - beat * 0.4F;
                turn[i].rotateZ((float) Math.toRadians(5F * Mth.sin(now * 0.31F + i * 2.1F))).rotateX((float) Math.toRadians(5F * Mth.sin(now * 0.27F + i * 1.3F)));
            }
        }
        return height;
    }

    /** Ce que demande le geste d'une attaque, en degres : ailes ouvertes (part), levees, avancees, pliees ; buste, cou, tete, bec ; et ailes repliees pour piquer (part). */
    private static final class Act { float open, lift, sweep, bend, body, neck, head, beak, fold; }

    /** Les gestes suivent les durees de PhoenixForm : les plumes partent quand les ailes s'abattent, la tornade au grand battement. */
    private static Act act(State s, AbstractClientPlayer player, float now) {
        int act = ClientState.phoenix(player.getId());
        if (act != s.act) {
            s.before = s.act;
            s.act = act;
            s.since = now;
        }
        Act a = new Act();
        float t = now - s.since, w, c;
        switch (act) {
            case PhoenixForm.FEATHERS -> {
                w = VenomBits.smooth(t / 3) * VenomBits.smooth((PhoenixForm.FEATHERS_TIME - t) / 4);
                c = Mth.cos(Mth.TWO_PI * (t - 3) / PhoenixForm.SALVO);
                set(a, w, w * (6 + 34 * c), w * (10 - 26 * c), w * 14 * c, w * (4 + 7 * c), -6 * w, 0, 0);
            }
            case PhoenixForm.TWISTER -> {
                w = VenomBits.smooth(t / 3) * VenomBits.smooth((PhoenixForm.TWISTER_TIME - t) / 4);
                c = keys(t, 0, 0, 5, 1, PhoenixForm.TWISTER_AT, -1, 12, 0.7F, 15, -0.7F, PhoenixForm.TWISTER_TIME, 0);
                set(a, w, 44 * c, -36 * c, 16 * c, 13 * c, -14 * w, 8 * w, w);
            }
            case PhoenixForm.CHAINS -> {
                w = VenomBits.smooth(t / 4) * VenomBits.smooth((PhoenixForm.CHAINS_TIME - t) / 4);
                set(a, w, w * (28 + 2 * Mth.sin(t * 2.2F)), 14 * w, 8 * w, -8 * w, -26 * w, 16 * w, w);
            }
            case PhoenixForm.LIFE -> {
                w = VenomBits.smooth(t / 8) * VenomBits.smooth((PhoenixForm.LIFE_TIME - t) / 8);
                set(a, w, w * (7 * Mth.sin(t * 0.35F) - 4), 30 * w, -8 * w, -6 * w, -20 * w, -14 * w, 0);
            }
            case PhoenixForm.DIVE -> {
                a.fold = VenomBits.smooth((t - PhoenixForm.DIVE_FROM) / 3) * VenomBits.smooth((PhoenixForm.DIVE_TIME - t) / 4);
                w = VenomBits.smooth(t / 4) * (1 - a.fold);
                set(a, Math.max(w, a.fold), 46 * w, -14 * w, 14 * w, 16 * w, -10 * w, 0, 0);
            }
            case PhoenixForm.EGG -> {
                w = VenomBits.smooth(t / 7);
                set(a, 1 - w, -10 * w, 50 * w * (1 - w), 0, 0, -16 * w, -20 * w, 0);
            }
            default -> {
                // il vient d'eclore : les ailes grandes ouvertes
                if (s.before != PhoenixForm.EGG || t > 24 || act != PhoenixForm.BIRD) return a;
                w = 1 - VenomBits.smooth((t - 6) / 18);
                set(a, w, 44 * w, 6 * w, 12 * w, 14 * w, 8 * w, 20 * w, w);
            }
        }
        return a;
    }

    private static void set(Act a, float open, float lift, float sweep, float bend, float body, float neck, float head, float beak) {
        a.open = open;
        a.lift = lift;
        a.sweep = sweep;
        a.bend = bend;
        a.body = body;
        a.neck = neck;
        a.head = head;
        a.beak = beak;
    }

    /** Une valeur qui passe par ces points (temps, valeur, temps, valeur...), sans a-coups. */
    private static float keys(float t, float... k) {
        for (int i = 2; i < k.length; i += 2) if (t <= k[i]) return Mth.lerp(VenomBits.smooth((t - k[i - 2]) / (k[i] - k[i - 2])), k[i - 1], k[i + 1]);
        return k[k.length - 1];
    }

    /** Cet os est-il dans une aile ? */
    private static boolean wing(ZoanModel m, int i) {
        for (; i >= 0; i = m.parent[i]) if (m.name[i].startsWith("aile1")) return true;
        return false;
    }

    /** Tourne un os (et ce qu'il porte) autour d'un axe du modele entier, quelle que soit la pose de ses parents. */
    private static void world(ZoanModel m, Quaternionf[] turn, String name, float x, float y, float z, float degrees) {
        int i = m.bone(name);
        if (i < 0 || degrees == 0) return;
        Quaternionf above = new Quaternionf();
        for (int p = m.parent[i]; p >= 0; p = m.parent[p]) above.premul(turn[p]);
        Vector3f axis = above.conjugate().transform(new Vector3f(x, y, z));
        turn[i].premul(new Quaternionf().rotationAxis((float) Math.toRadians(degrees), axis.x, axis.y, axis.z));
    }

    private static void local(ZoanModel m, Quaternionf[] turn, String name, float degrees) {
        int i = m.bone(name);
        if (i >= 0) turn[i].rotateX((float) Math.toRadians(degrees));
    }

    // ------------------------------------------------------------------ dessin

    /** Un modele complet dont quelques faces ne brillent qu'en partie : elles se redessinent avec la texture de lueur. */
    static void lit(ZoanModel m, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, MultiBufferSource buffers, int overlay, int light) {
        lit(m, m.texture, turn, move, size, pose, buffers, overlay, light);
    }

    /** La meme chose, avec une autre texture rangee comme celle du modele. */
    static void lit(ZoanModel m, net.minecraft.resources.ResourceLocation texture, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, MultiBufferSource buffers, int overlay, int light) {
        light = Glow.tame(light);
        upright(m, pose);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(texture));
        for (int i = 0; i < m.name.length; i++) if (m.parent[i] < 0) bone(m, m.solid, i, turn, move, size, pose, consumer, overlay, light);
        consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(m.glowTexture));
        for (int i = 0; i < m.name.length; i++) {
            if (m.partial[i].length == 0) continue;
            pose.pushPose();
            to(m, i, turn, move, size, pose);
            shine(m.partial[i], pose.last(), consumer, overlay);
            pose.popPose();
        }
        if (!m.mist || Glow.shadow()) return;
        consumer = buffers.getBuffer(Glow.veil(texture));
        for (int i = 0; i < m.name.length; i++) if (m.parent[i] < 0) mist(m, i, turn, move, size, pose, consumer, overlay);
    }

    /** Les parties a demi transparentes, qui eclairent d'elles-memes : l'aura et la fumee des ames. A dessiner apres le reste. */
    static void mist(ZoanModel m, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, VertexConsumer consumer, int overlay) {
        float[] o = m.pivot[i], d = move[i], k = size[i];
        if (k[0] < 0.05F) return;
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        shine(m, m.veil[i], pose.last(), consumer, overlay);
        for (int child : m.children[i]) mist(m, child, turn, move, size, pose, consumer, overlay);
        pose.popPose();
    }

    /** Amene le repere (en pixels du modele) sur cet os, avec tout ce que ses parents lui font subir. */
    static void to(ZoanModel m, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose) {
        if (m.parent[i] >= 0) to(m, m.parent[i], turn, move, size, pose);
        float[] o = m.pivot[i], d = move[i], k = size[i];
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(turn[i]);
        pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
    }

    /** Un modele entier, joue par une seule animation en boucle (la lance, le cookie), au centre du repere. */
    static void whole(ZoanModel m, String anim, float seconds, PoseStack pose, MultiBufferSource buffers, int light) {
        int n = m.name.length;
        float[][] r = new float[n][3], move = new float[n][3], size = new float[n][3];
        for (float[] v : size) v[0] = v[1] = v[2] = 1;
        m.anims.get(anim).apply(seconds, 1, r, move, size);
        Quaternionf[] turn = new Quaternionf[n];
        for (int i = 0; i < n; i++) turn[i] = ZoanModel.euler(m.rest[i][0] + r[i][0], m.rest[i][1] + r[i][1], m.rest[i][2] + r[i][2]);
        pose.pushPose();
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(m.texture));
        for (int i = 0; i < n; i++) if (m.parent[i] < 0) bone(m, m.solid, i, turn, move, size, pose, consumer, net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, light);
        pose.popPose();
    }

    static void bone(ZoanModel m, float[][] plain, int i, Quaternionf[] turn, float[][] move, float[][] size, PoseStack pose, VertexConsumer consumer, int overlay, int light) {
        float[] o = m.pivot[i], d = move[i], k = size[i];
        // un effet au repos est reduit a rien
        if (k[0] < 0.05F) return;
        pose.pushPose();
        pose.translate(o[0] + d[0], o[1] + d[1], o[2] + d[2]);
        pose.mulPose(turn[i]);
        if (k[0] != 1 || k[1] != 1 || k[2] != 1) pose.scale(k[0], k[1], k[2]);
        pose.translate(-o[0], -o[1], -o[2]);
        if (m.lift > 0) lifted(plain[i], pose.last(), consumer, overlay, light, m.up);
        else emit(plain[i], pose.last(), consumer, overlay, light);
        shine(m, m.glow[i], pose.last(), consumer, overlay);
        for (int child : m.children[i]) bone(m, plain, child, turn, move, size, pose, consumer, overlay, light);
        pose.popPose();
    }

    /** Les faces qui brillent d'un os ; un feu anime montre l'image du moment (voir tools/phoenix.py). */
    private static void shine(ZoanModel m, float[] v, PoseStack.Pose at, VertexConsumer consumer, int overlay) {
        if (m.frames == 0) {
            shine(v, at, consumer, overlay);
            return;
        }
        int light = Glow.light(), tint = Glow.tint();
        boolean shaders = Glow.shaders();
        for (int q = 0; q < v.length; q += 4 * ZoanModel.STRIDE) {
            float down = Math.floorMod(m.frame + (int) v[q + 5], m.frames) * m.band;
            boolean away = shaders && away(v, q, at);
            for (int k = 0; k < 4; k++) {
                int i = q + (away ? (4 - k) % 4 : k) * ZoanModel.STRIDE;
                consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(tint, tint, tint, 255).setUv(v[i + 3], v[i + 4] + down)
                        .setOverlay(overlay).setLight(light).setNormal(0, 1, 0);
            }
        }
    }

    /** Une face qui brille : pleine lumiere, sans l'ombre que donne son orientation. */
    static void shine(float[] v, PoseStack.Pose at, VertexConsumer consumer, int overlay) {
        if (v.length == 0) return;
        int light = Glow.light(), tint = Glow.tint();
        boolean shaders = Glow.shaders();
        for (int q = 0; q < v.length; q += 4 * ZoanModel.STRIDE) {
            boolean away = shaders && away(v, q, at);
            for (int k = 0; k < 4; k++) {
                int i = q + (away ? (4 - k) % 4 : k) * ZoanModel.STRIDE;
                consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(tint, tint, tint, 255).setUv(v[i + 3], v[i + 4])
                        .setOverlay(overlay).setLight(light).setNormal(0, 1, 0);
            }
        }
    }

    private static final Vector3f P = new Vector3f(), P1 = new Vector3f(), P3 = new Vector3f();

    /** Cette face tourne-t-elle le dos a la camera (l'origine du repere) ? Un shader l'assombrirait : on la dessine alors dans l'autre sens. */
    private static boolean away(float[] v, int q, PoseStack.Pose at) {
        int b = q + ZoanModel.STRIDE, d = q + 3 * ZoanModel.STRIDE;
        at.pose().transformPosition(v[q], v[q + 1], v[q + 2], P);
        at.pose().transformPosition(v[b], v[b + 1], v[b + 2], P1).sub(P);
        at.pose().transformPosition(v[d], v[d + 1], v[d + 2], P3).sub(P);
        return P1.cross(P3).dot(P) > 0;
    }

    /** Retient ou est le haut, avant de descendre dans les os. */
    static void upright(ZoanModel m, PoseStack pose) {
        if (m.lift > 0) pose.last().transformNormal(0, 1, 0, m.up).normalize().mul(m.lift);
    }

    /** Comme "emit", mais les faces penchent vers le haut : voir ZoanModel.lift. */
    private static void lifted(float[] v, PoseStack.Pose at, VertexConsumer consumer, int overlay, int light, Vector3f up) {
        Vector3f n = new Vector3f();
        for (int i = 0; i < v.length; i += ZoanModel.STRIDE) {
            // les quatre sommets d'une face ont la meme normale
            if (i % (4 * ZoanModel.STRIDE) == 0) at.transformNormal(v[i + 5], v[i + 6], v[i + 7], n).normalize().add(up).normalize();
            consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(255, 255, 255, 255).setUv(v[i + 3], v[i + 4])
                    .setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
        }
    }

    static void emit(float[] v, PoseStack.Pose at, VertexConsumer consumer, int overlay, int light) {
        for (int i = 0; i < v.length; i += ZoanModel.STRIDE) {
            consumer.addVertex(at, v[i], v[i + 1], v[i + 2]).setColor(255, 255, 255, 255).setUv(v[i + 3], v[i + 4])
                    .setOverlay(overlay).setLight(light).setNormal(at, v[i + 5], v[i + 6], v[i + 7]);
        }
    }

    private ZoanRender() {}
}
