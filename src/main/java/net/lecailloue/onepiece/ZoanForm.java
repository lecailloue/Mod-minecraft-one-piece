package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.common.NeoForgeMod;

/**
 * Les fruits du phoenix et du kitsune : prendre ou quitter la forme animale. Le phoenix vole, ne craint pas le feu et eclaire autour de lui
 * (ses attaques : voir PhoenixForm), le kitsune court vite et saute haut, sans attaque. Le dessin est cote client (ZoanRender).
 * Le dragon, le pterosaure, le titan solaire et le predateur jurassique suivent les memes regles, avec leurs attaques : voir DragonForm, PteroForm, SolarForm et JuraForm.
 */
public final class ZoanForm {
    private static final ResourceLocation FLIGHT = OnePieceMod.id("phoenix_flight");

    public static boolean is(Fruit fruit) { return fruit == Fruit.PHOENIX || fruit == Fruit.KITSUNE || fruit == Fruit.DRAGON || fruit == Fruit.PTERO || fruit == Fruit.SOLAR || fruit == Fruit.JURA; }

    /** Le joueur est-il sous sa forme animale ? */
    public static boolean transformed(Player player) { return is(Powers.fruit(player)) && Powers.session(player).form != 0; }

    public static void toggle(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        boolean phoenix = Powers.fruit(player) == Fruit.PHOENIX;
        ServerLevel level = player.serverLevel();
        if (s.form != 0) {
            cleanup(player);
        } else {
            s.form = 1;
            if (phoenix) Powers.modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
            if (phoenix) PhoenixForm.claws(player, true);
            effects(player, phoenix);
        }
        boolean on = s.form != 0;
        level.sendParticles(phoenix ? ParticleTypes.FLAME : ParticleTypes.SOUL_FIRE_FLAME, player.getX(), player.getY() + 1, player.getZ(), on ? 70 : 25, 0.7, 0.9, 0.7, 0.08);
        level.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 20, 0.5, 0.8, 0.5, 0.05);
        if (!on) level.playSound(null, player.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.6F, 1.2F);
        else if (phoenix) {
            level.playSound(null, player.blockPosition(), SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 1.0F, 0.8F);
            level.playSound(null, player.blockPosition(), SoundEvents.PHANTOM_FLAP, SoundSource.PLAYERS, 1.5F, 0.7F);
        } else level.playSound(null, player.blockPosition(), SoundEvents.WOLF_HOWL, SoundSource.PLAYERS, 1.2F, 1.1F);
        Powers.sync(player);
    }

    /** Chaque tick : les dons de la forme ; dans l'eau ou pres du granit marin, on redevient humain. */
    public static void tick(ServerPlayer player, Powers.Session s, boolean off) {
        if (s.form == 0) return;
        if (Powers.fruit(player) == Fruit.DRAGON) {
            DragonForm.tick(player, off);
            return;
        }
        if (Powers.fruit(player) == Fruit.PTERO) {
            PteroForm.tick(player, off);
            return;
        }
        if (Powers.fruit(player) == Fruit.SOLAR) {
            SolarForm.tick(player, off);
            return;
        }
        if (Powers.fruit(player) == Fruit.JURA) {
            JuraForm.tick(player, off);
            return;
        }
        if (off) {
            toggle(player);
            return;
        }
        boolean phoenix = Powers.fruit(player) == Fruit.PHOENIX;
        if (phoenix && player.getRemainingFireTicks() > 0) player.clearFire();
        if (player.tickCount % 10 == 0) effects(player, phoenix);
        if (phoenix && player.tickCount % 2 == 0) {
            // il est fait de feu : il eclaire autour de lui et seme des etincelles
            EmberLight.follow(player);
            if (player.tickCount % 6 == 0) player.serverLevel().sendParticles(ParticleTypes.FLAME, player.getX(), player.getY() + 1.2, player.getZ(), 1, 1.3, 0.5, 1.3, 0.012);
        }
        if (phoenix && player.getAbilities().flying && player.tickCount % 24 == 0) {
            player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.PHANTOM_FLAP, SoundSource.PLAYERS, 0.5F, 0.8F);
        }
    }

    private static void effects(ServerPlayer player, boolean phoenix) {
        if (phoenix) {
            player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 30, 0, true, false, false));
        } else {
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 30, 2, true, false, false));
            player.addEffect(new MobEffectInstance(MobEffects.JUMP, 30, 1, true, false, false));
        }
    }

    /** Fin de la forme (technique, fruit retire, deconnexion) : le droit de voler s'en va avec elle. */
    public static void cleanup(ServerPlayer player) {
        Powers.Session s = Powers.session(player);
        if (is(Powers.fruit(player))) s.form = 0;
        EmberLight.out(player);
        PhoenixForm.claws(player, false);
        DragonForm.shrink(player);
        PteroForm.shrink(player);
        SolarForm.shrink(player);
        JuraForm.shrink(player);
        AttributeInstance flight = player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT);
        if (flight == null || !flight.hasModifier(FLIGHT)) return;
        flight.removeModifier(FLIGHT);
        if (!player.isCreative() && !player.isSpectator()) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
    }

    private ZoanForm() {}
}
