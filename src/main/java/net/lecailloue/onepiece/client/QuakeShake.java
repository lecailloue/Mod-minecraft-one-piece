package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.GuraEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.client.event.ViewportEvent;

/** L'ecran tremble et penche pres d'un seisme. Suit le reglage "Effets de distorsion" du jeu. */
public final class QuakeShake {
    static void camera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        float partialTick = (float) event.getPartialTick();
        float shake = 0, roll = 0;
        for (Entity entity : mc.level.entitiesForRendering()) {
            if (entity instanceof net.lecailloue.onepiece.ShowEntity show) shake = Math.max(shake, show.shake(partialTick) * Mth.clamp(1.2F - (float) show.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.ColosseDieu colosse) shake = Math.max(shake, colosse.secousse(partialTick) * Mth.clamp(1.3F - (float) colosse.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.HommePegase pegase) shake = Math.max(shake, pegase.secousse(partialTick) * Mth.clamp(1.3F - (float) pegase.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.Geolier geolier) shake = Math.max(shake, geolier.secousse(partialTick) * Mth.clamp(1.3F - (float) geolier.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.ColosseMine mine) shake = Math.max(shake, mine.secousse(partialTick) * Mth.clamp(1.3F - (float) mine.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.RoiDechu roi) shake = Math.max(shake, roi.secousse(partialTick) * Mth.clamp(1.3F - (float) roi.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (entity instanceof net.lecailloue.onepiece.VieilArbre arbre) shake = Math.max(shake, arbre.secousse(partialTick) * Mth.clamp(1.3F - (float) arbre.position().distanceTo(event.getCamera().getPosition()) / 34, 0, 1));
            if (!(entity instanceof GuraEntity quake)) continue;
            float near = Mth.clamp(1.2F - (float) quake.position().distanceTo(event.getCamera().getPosition()) / 40, 0, 1);
            shake = Math.max(shake, quake.shake(partialTick) * near);
            roll += quake.tiltAngle(partialTick) * near;
        }
        float scale = mc.options.screenEffectScale().get().floatValue();
        if (scale <= 0 || shake <= 0 && roll == 0) return;
        float time = mc.level.getGameTime() % 1000 + partialTick;
        event.setYaw(event.getYaw() + Mth.sin(time * 2.9F) * shake * 2.2F * scale);
        event.setPitch(event.getPitch() + Mth.sin(time * 3.7F + 1) * shake * 2 * scale);
        event.setRoll(event.getRoll() + (Mth.sin(time * 3.3F + 2) * shake * 3 + roll) * scale);
    }

    private QuakeShake() {}
}
