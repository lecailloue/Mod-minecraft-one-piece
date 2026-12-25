package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.JuraWild;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.PteroWild;
import net.lecailloue.onepiece.ShowEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Vector3f;

/**
 * Les grandes attaques du predateur jurassique et du pterosaure (voir JuraWild et PteroWild) : modeles jura_* et ptero_*, sculptes dans
 * tools/voxel/jurassique.py ; la meute et la nuee sont les creatures elles-memes, en petit et d'une autre matiere (tools/dinospectres.py).
 * Les morceaux de sol qui se soulevent sont de vrais blocs : de l'herbe sur l'herbe, du sable sur le sable.
 */
final class DinoShow {
    private static final ResourceLocation PACK = OnePieceMod.id("textures/entity/jura_pack.png"), FLOCK = OnePieceMod.id("textures/entity/ptero_flock.png"), EMBERS = OnePieceMod.id("textures/entity/jura_crash.png");
    private static final String[][] BLADE = {{"lame_1"}, {"lame_2"}};
    /** Le rayon des modeles, en blocs : les fissures du seisme, la gerbe de feu. */
    private static final float CRACKS = 5.75F, SPLASH = 2;

    static void draw(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        int glow = Glow.light();
        float in = ShowRenderer.in(age, 4);
        switch (show.kind()) {
            case ROAR -> roar(show, age, partialTick, pose, buffers, glow);
            case CLAW -> {
                aim(show, partialTick, pose);
                launched(show, new ZoanShot("jura_claw").play("file", age, 1), age, 1, 3, 7).draw(pose, 0.95F * grow(show, age) * left, buffers, glow);
            }
            case QUAKE -> {
                dusty(show, new ZoanShot("jura_quake").play("frappe", age, 1), 16).draw(pose, show.value() / CRACKS, buffers, glow);
                slabs(show, age, show.value() * 0.9F, 0, 22, pose, buffers, light);
                clods(show, age, show.value() * 0.8F, pose, buffers, light);
            }
            case CRASH -> {
                dusty(show, new ZoanShot("jura_quake").recolor(EMBERS).play("frappe", age, 1), 16).draw(pose, show.value() / CRACKS, buffers, glow);
                new ZoanShot("ptero_burst").play("jaillit", age * 0.6F, 1).draw(pose, show.value() / SPLASH * 0.72F, buffers, glow);
                // les bords du cratere se dressent
                slabs(show, age, show.value() * 0.98F, (float) JuraWild.CRATER, 24, pose, buffers, light);
                clods(show, age, show.value(), pose, buffers, light);
            }
            case FOSSIL -> {
                ZoanShot cage = new ZoanShot("jura_cage");
                if (left < 1) cage.play("brise", (1 - left) * JuraWild.BREAK, 1);
                else if (age < JuraWild.RISE) cage.play("sort", age, 1);
                else cage.play("tient", age - JuraWild.RISE, 1);
                pose.pushPose();
                ZoanShot.face(pose, show.getYRot(), 0);
                dusty(show, cage, 12).draw(pose, show.value(), buffers, light);
                pose.popPose();
                rim(show, age, left, 2.5F * show.value() * 0.9F, 14, 0.5F, pose, buffers, light);
            }
            case METEOR -> {
                aim(show, partialTick, pose);
                new ZoanShot("jura_meteor").play("tombe", age, 1).draw(pose, show.value() * ShowRenderer.in(age, 8) * left, buffers, glow);
            }
            case RAPTOR -> raptor(show, age, left, partialTick, pose, buffers);
            case EMBER -> {
                aim(show, partialTick, pose);
                new ZoanShot("ptero_ember").play("tombe", age, 1).draw(pose, show.value() * in * left, buffers, glow);
            }
            case SCORCH -> new ZoanShot("ptero_burst").play("jaillit", age, 1).draw(pose, show.value() / SPLASH * 0.8F, buffers, glow);
            case TORNADO -> new ZoanShot("ptero_twister").play("tourne", age, 1).draw(pose, show.value() * VenomBits.smooth(ShowRenderer.in(age, 10)) * left, buffers, glow);
            case BLADE -> {
                aim(show, partialTick, pose);
                int which = show.aux() & 1;
                launched(show, new ZoanShot("ptero_blades").play("file", age, 1), age, which + 1, which + 1, 6).draw(pose, 0.95F * grow(show, age) * left, buffers, glow, BLADE[which]);
            }
            case VOLCANO -> {
                pose.pushPose();
                // a la fin, il rentre sous terre
                pose.translate(0, -5.6F * (1 - left), 0);
                ZoanShot volcano = new ZoanShot("ptero_volcano");
                if (age < PteroWild.RISE) volcano.play("surgit", age, 1);
                else volcano.play("crache", age - PteroWild.RISE, 1);
                if (left < 1) for (String jet : new String[]{"fontaine_1", "fontaine_2", "fontaine_3"}) volcano.resize(jet, Math.max(0.02F, left * 1.4F - 0.4F));
                volcano.draw(pose, 1, buffers, light);
                pose.popPose();
                rim(show, age, left, (float) PteroWild.FOOT, 22, 0.95F, pose, buffers, light);
            }
            // rien a dessiner : la proie est deja la (voir PteroBody.grip)
            case GRIP -> { }
            default -> {
                aim(show, partialTick, pose);
                new ZoanShot("pterosaur").play("fly_fast", age * 1.2F + 5 * show.aux(), 1).spirit(pose, show.value() * ShowRenderer.in(age, 6) * left, buffers, FLOCK, 5);
            }
        }
    }

    /** Lance de tout pres des yeux, c'est tout petit d'abord... */
    private static float grow(ShowEntity show, float age) { return ZoanShot.eyes(show) ? Mth.clamp(age / 6, 0.1F, 1) : ShowRenderer.in(age, 4); }

    /** ... et les trainees, qui passeraient a travers la vue du lanceur, ne poussent qu'une fois la lame au loin. */
    private static ZoanShot launched(ShowEntity show, ZoanShot shot, float age, int from, int to, int trails) {
        if (!ZoanShot.eyes(show) || age > 10) return shot;
        float size = Mth.clamp((age - 5) / 5, 0.02F, 1);
        for (int j = from; j <= to; j++) for (int i = 1; i <= trails; i++) shot.resize("trainee_" + j + "_" + i, size);
        return shot;
    }

    /** La poussiere du modele eclaire toute seule : la nuit, elle s'efface, et les vraies particules font le reste. */
    private static ZoanShot dusty(ShowEntity show, ZoanShot shot, int puffs) {
        BlockPos at = show.blockPosition().above();
        float day = show.level() instanceof ClientLevel level ? level.getSkyDarken(1) : 1, bright = Math.max(show.level().getBrightness(LightLayer.BLOCK, at), show.level().getBrightness(LightLayer.SKY, at) * day) / 15F;
        for (int i = 1; i <= puffs; i++) shot.resize("poussiere_" + i, 0.7F * Mth.clamp(bright * 1.7F - 0.45F, 0.02F, 1));
        return shot;
    }

    /** Vers ou il file. */
    private static void aim(ShowEntity show, float partialTick, PoseStack pose) {
        ZoanShot.face(pose, Mth.rotLerp(partialTick, show.yRotO, show.getYRot()), Mth.rotLerp(partialTick, show.xRotO, show.getXRot()));
    }

    /** Le cri sort de la gueule de la bete, la ou son geste la met ; par ses propres yeux, il part d'un peu plus bas. */
    private static void roar(ShowEntity show, float age, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        boolean eyes = ZoanShot.carry(show, partialTick, pose);
        LivingEntity owner = ShowRenderer.owner(show);
        if (owner == null) return;
        float yaw = owner.getViewYRot(partialTick), pitch = owner.getViewXRot(partialTick);
        if (eyes) {
            pose.translate(0, owner.getEyeHeight() - 0.75F, 0);
            ZoanShot.face(pose, yaw, pitch);
            pose.translate(0, 0, -1.6F);
        } else {
            Vector3f mouth = new ZoanShot("jurassic_beast").play("rugit", age + JuraWild.ROAR_AT, 1).where("langue", 0, 45.4F, -24, 1);
            ZoanShot.face(pose, yaw, 0);
            pose.translate(mouth.x, mouth.y, mouth.z);
            pose.mulPose(Axis.XP.rotationDegrees(-pitch));
        }
        new ZoanShot("jura_roar").play("rugit", age, 1).draw(pose, 1.15F, buffers, light);
    }

    /** Un petit predateur d'energie : il court, et mord quand le serveur le dit. */
    private static void raptor(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers) {
        ZoanShot.face(pose, Mth.rotLerp(partialTick, show.yRotO, show.getYRot()), 0);
        double x = show.getX() - show.xo, z = show.getZ() - show.zo;
        float run = Mth.clamp((float) Math.sqrt(x * x + z * z) / 0.22F, 0, 1), since = age - show.turnedAt, bite = since < 13 ? VenomBits.smooth((since + 1) / 2) * VenomBits.smooth((13 - since) / 4) : 0;
        new ZoanShot("jurassic_beast").play("repos", age + 17 * (show.aux() & 7), (1 - run) * (1 - bite)).play("course", age * 1.2F + 5 * (show.aux() & 7), run * (1 - bite)).play("morsure", 4 + since * 1.3F, bite)
                .spirit(pose, show.value() * ShowRenderer.in(age, 6) * left, buffers, PACK, 8);
    }

    // ------------------------------------------------------------------ le vrai sol

    /** Le bloc du sol a cet endroit ; null s'il n'y en a pas. */
    private static BlockState soil(ShowEntity show, double x, double z) {
        BlockState state = show.level().getBlockState(BlockPos.containing(show.getX() + x, show.getY() - 0.5, show.getZ() + z));
        return state.isAir() || !state.getFluidState().isEmpty() ? null : state;
    }

    /** Un bloc etire : largeur, hauteur, profondeur ; penche vers le dehors du cercle. */
    private static void slab(BlockState state, PoseStack pose, MultiBufferSource buffers, double x, double y, double z, float a, float tilt, float roll, float wide, float high, float deep, int light) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.mulPose(Axis.YP.rotationDegrees(-a));
        pose.mulPose(Axis.XP.rotationDegrees(-tilt));
        pose.mulPose(Axis.ZP.rotationDegrees(roll));
        pose.scale(wide, high, deep);
        pose.translate(-0.5F, -0.5F, -0.5F);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers, Glow.tame(light), OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    private static final float[] RINGS = {0.27F, 0.49F, 0.74F, 0.97F}, HIGH = {0.95F, 1.3F, 1.0F, 0.6F}, TILT = {34, 46, 30, 20};

    /** Le sol se souleve en couronnes de dalles, puis se recouche a partir de "until". */
    private static void slabs(ShowEntity show, float age, float radius, float inner, float until, PoseStack pose, MultiBufferSource buffers, int light) {
        float down = VenomBits.smooth((age - until) / 9);
        for (int ring = 0, k = 0; ring < 4; ring++) {
            float far = radius * RINGS[ring], up = VenomBits.smooth((age + 1.4F - ring * 1.1F) / 2.6F) * (1 - down);
            int n = Math.max(7, Math.round(far * 3.1F));
            k += 20;
            if (far < inner || up < 0.04F) continue;
            for (int i = 0; i < n; i++, k++) {
                float a = 360F / n * i + 9 * ring + 14 * (ShowRenderer.hash(k) - 0.5F), r = far + 0.6F * (ShowRenderer.hash(k + 50) - 0.5F), high = HIGH[ring] * (0.7F + 0.65F * ShowRenderer.hash(k + 90)), wide = 1.05F + 0.5F * ShowRenderer.hash(k + 130);
                double x = Mth.sin(a * Mth.DEG_TO_RAD) * r, z = -Mth.cos(a * Mth.DEG_TO_RAD) * r;
                BlockState state = soil(show, x, z);
                if (state != null) slab(state, pose, buffers, x, high * (0.24F * up - 0.62F * (1 - up)), z, a, TILT[ring] * up * (0.75F + 0.5F * ShowRenderer.hash(k + 170)), 22 * (ShowRenderer.hash(k + 210) - 0.5F) * up, wide, high, wide * 0.72F, light);
            }
        }
    }

    /** Des mottes sautent et retombent. */
    private static void clods(ShowEntity show, float age, float radius, PoseStack pose, MultiBufferSource buffers, int light) {
        if (age > 22) return;
        for (int i = 0; i < 26; i++) {
            float a = i * 2.39996F, start = radius * (0.2F + 0.6F * ShowRenderer.hash(i + 9)), far = start + age * (0.05F + 0.09F * ShowRenderer.hash(i)), rise = (0.42F + 0.36F * ShowRenderer.hash(i + 30)) * age - 0.036F * age * age;
            BlockState state = soil(show, Mth.sin(a) * start, Mth.cos(a) * start);
            if (state != null && rise > -0.5F) ShowRenderer.piece(state, pose, buffers, Mth.sin(a) * far, rise + 0.2F, Mth.cos(a) * far, age * 24 + i * 50, age * 31 + i * 40, (0.2F + 0.26F * ShowRenderer.hash(i + 7)) * Mth.clamp((22 - age) / 5, 0.02F, 1), light);
        }
    }

    /** Un bourrelet de terre retournee, la ou quelque chose est sorti du sol. */
    private static void rim(ShowEntity show, float age, float left, float radius, int n, float size, PoseStack pose, MultiBufferSource buffers, int light) {
        for (int i = 0; i < n; i++) {
            float a = 360F / n * i + 12 * (ShowRenderer.hash(i) - 0.5F), r = radius + 0.4F * size * (ShowRenderer.hash(i + 40) - 0.5F), up = VenomBits.smooth((age - 3 * ShowRenderer.hash(i + 60)) / 4) * left, k = size * (0.75F + 0.6F * ShowRenderer.hash(i + 80));
            double x = Mth.sin(a * Mth.DEG_TO_RAD) * r, z = -Mth.cos(a * Mth.DEG_TO_RAD) * r;
            BlockState state = up < 0.05F ? null : soil(show, x, z);
            if (state != null) slab(state, pose, buffers, x, k * (0.22F * up - 0.55F * (1 - up)), z, a, 34 * up * (0.6F + 0.8F * ShowRenderer.hash(i + 100)), 30 * (ShowRenderer.hash(i + 120) - 0.5F), k * 1.15F, k, k * 0.8F, light);
        }
    }

    private DinoShow() {}
}
