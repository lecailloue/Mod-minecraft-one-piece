package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ShowEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Les attaques du phenix (voir PhoenixForm) : modeles phoenix_*, sculptes dans tools/voxel/phenix.py. Ses gestes sont dans ZoanRender. */
final class PhoenixShow {
    /** Vus du milieu, par ses propres yeux : le pique sans son bec ni sa coque, le cocon sans ses plumes, l'explosion sans son coeur ni ses jets. */
    private static final String[] STREAKS = ZoanShot.join(ZoanShot.parts("flamme", 14), ZoanShot.parts("spirale", 3), ZoanShot.parts("plume", 6), ZoanShot.parts("braise", 14)),
            SHELL = ZoanShot.join(ZoanShot.parts("flamme", 12), ZoanShot.parts("spirale", 2), ZoanShot.parts("braise", 12)),
            BURST = ZoanShot.join(ZoanShot.parts("plume", 14), ZoanShot.parts("braise", 18, "onde")),
            FLARE = ZoanShot.parts("braise", 8, "eclair", "jeta_1", "jeta_2", "jeta_3", "jeta_4", "jeta_5", "jeta_6", "jeta_7", "jeta_8", "jet_2", "jet_5", "jet_8", "jet_11");

    static void draw(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers) {
        int light = Glow.light();
        switch (show.kind()) {
            case FEATHER -> {
                ZoanShot.face(pose, Mth.rotLerp(partialTick, show.yRotO, show.getYRot()), Mth.rotLerp(partialTick, show.xRotO, show.getXRot()));
                // elle part de tout pres des yeux : toute petite d'abord
                float grow = ZoanShot.eyes(show) ? Mth.clamp(age / 5, 0.1F, 1) : ShowRenderer.in(age, 2);
                new ZoanShot("phoenix_feather").play("file", age, 1).draw(pose, show.value() * grow * left, buffers, light);
            }
            case FLARE -> new ZoanShot("phoenix_nova").play("explose", age * 1.6F, 1).draw(pose, show.value() * 0.17F, buffers, light, FLARE);
            case PLUNGE -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                LivingEntity owner = ShowRenderer.owner(show);
                if (owner == null) return;
                pose.translate(0, eyes ? owner.getEyeHeight() : 0.95F * owner.getScale(), 0);
                ZoanShot.face(pose, owner.getViewYRot(partialTick), owner.getViewXRot(partialTick));
                ZoanShot plunge = new ZoanShot("phoenix_dive").play("fonce", age, 1);
                float size = show.value() * ShowRenderer.in(age, 3) * left;
                if (eyes) plunge.draw(pose, size * 2.1F, buffers, light, STREAKS);
                else plunge.draw(pose, size, buffers, light);
            }
            case BIND -> {
                if (ShowRenderer.onto(show, partialTick, pose) == null) return;
                ZoanShot chains = new ZoanShot("phoenix_chains");
                (age < 9 ? chains.play("prend", age, 1) : chains.play("tient", age - 9, 1)).draw(pose, show.value() * left, buffers, light);
            }
            case WHIRL -> new ZoanShot("phoenix_twister").play("tourne", age, 1).draw(pose, show.value() * VenomBits.smooth(ShowRenderer.in(age, 9)) * left, buffers, light);
            // le cercle et l'explosion font quatre blocs de rayon
            case LIFE -> new ZoanShot("phoenix_life").play("soigne", age, 1).draw(pose, show.value() / 4 * VenomBits.smooth(ShowRenderer.in(age, 9)) * left, buffers, light);
            case NOVA -> {
                ZoanShot nova = new ZoanShot("phoenix_nova").play("explose", age * 0.9F, 1);
                if (ZoanShot.eyes(show)) nova.draw(pose, show.value() / 4, buffers, light, BURST);
                else nova.draw(pose, show.value() / 4, buffers, light);
            }
            case EGG -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                ZoanShot egg = new ZoanShot("phoenix_egg").play("couve", age, 1);
                float size = VenomBits.smooth(ShowRenderer.in(age, 7)) * left;
                if (eyes) egg.draw(pose, size * 1.25F, buffers, light, SHELL);
                else egg.draw(pose, size, buffers, light);
            }
            default -> {
                // l'oiseau de flammes se dresse au-dessus de lui et monte ; par ses propres yeux, il s'envole devant lui
                ZoanShot.face(pose, show.getYRot(), 0);
                if (ZoanShot.eyes(show)) pose.translate(0, 2 + 0.2F * age, -9 - 0.2F * age);
                else pose.translate(0, 1.6F + 0.22F * age, -0.6F);
                pose.mulPose(Axis.XP.rotationDegrees(55));
                new ZoanShot("phoenix_bird").play("jaillit", age, 1).draw(pose, show.value() * (1 - VenomBits.smooth((age - 22) / 12)) * left, buffers, light);
            }
        }
    }

    private PhoenixShow() {}
}
