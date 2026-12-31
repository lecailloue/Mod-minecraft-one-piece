package net.lecailloue.onepiece.client;

import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.lecailloue.onepiece.world.Town;
import net.lecailloue.onepiece.world.Travel;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.FogType;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * L'ambiance d'Elyshimasi : les petales qui tombent des cerisiers, les feuilles des bambous et des erables, la brume au pied des bambous, les lucioles la nuit,
 * les eclats des cristaux dans les grottes ; et les bruits : le vent et ses rafales, les bambous, les chutes d'eau, les vagues, les grillons.
 * Tout se passe chez celui qui regarde : rien n'est envoye au serveur. Le reglage « Particules » du jeu diminue ou coupe ce qui vole.
 */
final class Ambiance {
    /** Les images, dans l'ordre de particles/ambiance.json : 4 petales, 2 feuilles de bambou, 2 feuilles d'erable, la luciole, la nappe de brume, l'eclat, puis 2 feuilles rouges, 2 orange et 2 d'or. */
    private static final int PETALE = 0, BAMBOU = 4, ERABLE = 6, LUCIOLE = 8, NAPPE = 9, ECLAT = 10, RUBIS = 11, AMBRE = 13, OR = 15, LAST = 16;
    private static SpriteSet sprites;

    /** Une chute d'eau : le pied, la hauteur (tools/ile11/plages.py les ecrit). */
    private record Chute(int x, int y, int z, int haut) {}

    private static List<Chute> chutes, chutesAutomne;
    /** Le milieu de l'ile ou l'on est, et si c'est l'ile d'Automne. */
    private static int ox = Town.EX, oz = Town.EZ;
    private static boolean automne;
    /** La rafale du moment, de 0 a 1, et le vent en blocs par tick. */
    private static float rafale, ventX, ventZ;
    private static float brume, avant;
    private static Boucle vent, bambous, eau, vagues, grillons;

    static void register(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(OnePieceMod.AMBIANCE.get(), set -> {
            sprites = set;
            return (type, level, x, y, z, vx, vy, vz) -> new Grain(level, x, y, z, PETALE);
        });
    }

    private static List<Chute> chutes() {
        if (automne) return chutesAutomne == null ? chutesAutomne = lit("/onepiece_chutes23.json") : chutesAutomne;
        return chutes == null ? chutes = lit("/onepiece_chutes.json") : chutes;
    }

    private static List<Chute> lit(String fichier) {
        List<Chute> l = new ArrayList<>();
        try (var in = Ambiance.class.getResourceAsStream(fichier)) {
            for (var e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                var a = e.getAsJsonArray();
                l.add(new Chute(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt()));
            }
        } catch (IOException e) {
            throw new IllegalStateException(fichier + " illisible", e);
        }
        return l;
    }

    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null || mc.isPaused()) return;
        avant = brume;
        double px = mc.gameRenderer.getMainCamera().getPosition().x, py = mc.gameRenderer.getMainCamera().getPosition().y, pz = mc.gameRenderer.getMainCamera().getPosition().z;
        automne = Math.max(Math.abs(px - Town.AX), Math.abs(pz - Town.AZ)) < 700;
        ox = automne ? Town.AX : Town.EX;
        oz = automne ? Town.AZ : Town.EZ;
        double x = px - ox, z = pz - oz;
        if (level.dimension() != Travel.GRAND_LINE || Math.max(Math.abs(x), Math.abs(z)) > 1050) {
            brume = Math.max(0, brume - 0.02F);
            for (Boucle b : new Boucle[] {vent, bambous, eau, vagues, grillons}) if (b != null) b.but = 0;
            return;
        }
        BlockPos ici = BlockPos.containing(px, py, pz);
        long t = level.getGameTime();
        rafale = Mth.clamp(0.5F + 0.75F * Mth.sin(t / 97F) * Mth.sin(t / 231F + 1) + 0.25F * Mth.sin(t / 41F), 0, 1);
        float cap = 2.2F + 0.6F * Mth.sin(t / 1900F), force = 0.015F + 0.075F * rafale;
        ventX = Mth.cos(cap) * force;
        ventZ = Mth.sin(cap) * force;
        float dehors = level.getBrightness(LightLayer.SKY, ici) / 15F;
        String nature = level.getBiome(ici).unwrapKey().map(k -> k.location().getPath()).orElse("");
        long heure = level.getDayTime() % 24000;
        boolean nuit = heure > 12900 && heure < 23100, pluie = level.isRaining();
        float aube = heure > 22500 || heure < 1500 || heure > 11500 && heure < 14000 ? 1 : nuit ? 0.8F : 0.5F;
        boolean foret = nature.equals("elyshimasi_bambouseraie");
        brume = Mth.approach(brume, foret ? aube * dehors : 0, 0.006F);
        sons(mc, level, x, py, z, dehors, nature, nuit && !pluie, foret);
        if (sprites == null) return;
        float dose = switch (mc.options.particles().get()) {
            case ALL -> 1;
            case DECREASED -> 0.4F;
            case MINIMAL -> 0;
        };
        if (dose == 0) return;
        RandomSource r = level.random;
        if (dehors > 0.05F) {
            feuilles(mc, level, r, ici, (int) (40 * dose));
            if (foret || brume > 0.1F) if (r.nextFloat() < 0.28F * dose * (0.5F + aube)) nappe(mc, level, r, ici);
            if (nuit && !pluie && !nature.equals("elyshimasi_montagne")) for (int i = 0; i < 2; i++) if (r.nextFloat() < 0.45F * dose) luciole(mc, level, r, ici);
        }
        if (dehors < 0.6F) cristaux(mc, level, r, ici, (int) (26 * dose));
        if (!automne && py > 100 && py < 146 && x > -108 && x < -18 && z > -470 && z < -340) for (int i = 0; i < 3; i++)   // la cite eteinte : de la cendre flotte encore
            if (r.nextFloat() < dose) level.addParticle(net.minecraft.core.particles.ParticleTypes.WHITE_ASH, px + r.nextGaussian() * 9, py + r.nextGaussian() * 5, pz + r.nextGaussian() * 9, 0, 0, 0);
        for (Chute c : chutes()) {   // l'eau qui eclabousse au pied des grandes chutes
            if (c.haut < 7 || Math.abs(c.x - x) > 60 || Math.abs(c.z - z) > 60 || r.nextFloat() > 0.24F * dose) continue;
            Grain g = new Grain(level, c.x + ox + 0.5 + r.nextGaussian() * 3.4, c.y + 0.5 + r.nextFloat() * 2, c.z + oz + 0.5 + r.nextGaussian() * 3.4, NAPPE);
            g.taille(1 + r.nextFloat() * 1.5F, 0.32F, 60 + r.nextInt(40));
            g.monte = 0.02F;
            mc.particleEngine.add(g);
        }
    }

    /** Une colonne au hasard autour de celui qui regarde : si un cerisier, un bambou ou un erable la couvre, une feuille s'en detache. */
    private static void feuilles(Minecraft mc, ClientLevel level, RandomSource r, BlockPos ici, int essais) {
        for (int i = 0; i < essais; i++) {
            double a = r.nextFloat() * Math.PI * 2, d = 1 + 27 * r.nextFloat();
            int x = Mth.floor(ici.getX() + Math.cos(a) * d), z = Mth.floor(ici.getZ() + Math.sin(a) * d);
            int haut = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
            if (Math.abs(haut - ici.getY()) > 40) continue;
            String n = nom(level.getBlockState(new BlockPos(x, haut, z)));
            int genre = n.startsWith("arbre_cer") || n.contains("cerisier") || n.startsWith("cherry") ? PETALE : n.startsWith("arbre_era") ? ERABLE : n.endsWith("bambou") ? BAMBOU
                    : n.equals("feuilles_rubis") || n.equals("feuilles_grenat") ? RUBIS : n.equals("feuilles_ambre") ? AMBRE : n.equals("feuilles_or") ? OR : -1;
            if (genre < 0 || r.nextFloat() > (genre == PETALE ? 0.22F + 0.45F * rafale : 0.10F + 0.22F * rafale)) continue;
            mc.particleEngine.add(new Grain(level, x + r.nextFloat(), haut - r.nextFloat() * 3.5, z + r.nextFloat(), genre));
        }
    }

    private static void nappe(Minecraft mc, ClientLevel level, RandomSource r, BlockPos ici) {
        double a = r.nextFloat() * Math.PI * 2, d = 7 + 25 * r.nextFloat();
        int x = Mth.floor(ici.getX() + Math.cos(a) * d), z = Mth.floor(ici.getZ() + Math.sin(a) * d), y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        if (Math.abs(y - ici.getY()) > 14 || !level.getBiome(new BlockPos(x, y, z)).unwrapKey().map(k -> k.location().getPath().equals("elyshimasi_bambouseraie")).orElse(false)) return;
        Grain g = new Grain(level, x + 0.5, y + 0.5 + r.nextFloat() * 1.6, z + 0.5, NAPPE);
        g.taille(2.4F + r.nextFloat() * 2.2F, 0.28F + 0.12F * r.nextFloat(), 240 + r.nextInt(160));
        mc.particleEngine.add(g);
    }

    private static void luciole(Minecraft mc, ClientLevel level, RandomSource r, BlockPos ici) {
        double a = r.nextFloat() * Math.PI * 2, d = 4 + 24 * r.nextFloat();
        int x = Mth.floor(ici.getX() + Math.cos(a) * d), z = Mth.floor(ici.getZ() + Math.sin(a) * d), y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        if (Math.abs(y - ici.getY()) > 14 || y <= 63 || !level.getFluidState(new BlockPos(x, y - 1, z)).isEmpty() && r.nextBoolean()) return;
        if (level.getBrightness(LightLayer.BLOCK, new BlockPos(x, y, z)) > 9) return;   // elles fuient les feux
        mc.particleEngine.add(new Grain(level, x + 0.5, y + 0.4 + r.nextFloat() * 2.4, z + 0.5, LUCIOLE));
    }

    /** Dans les grottes : un eclat se detache d'un cristal, de temps en temps une goutte tombe dans l'eau. */
    private static void cristaux(Minecraft mc, ClientLevel level, RandomSource r, BlockPos ici, int essais) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = 0; i < essais; i++) {
            p.setWithOffset(ici, r.nextInt(29) - 14, r.nextInt(17) - 6, r.nextInt(29) - 14);
            String n = nom(level.getBlockState(p));
            if (!n.startsWith("cristal_") && !n.startsWith("grappe_")) continue;
            Grain g = new Grain(level, p.getX() - 0.2 + r.nextFloat() * 1.4, p.getY() + r.nextFloat() * 1.5, p.getZ() - 0.2 + r.nextFloat() * 1.4, ECLAT);
            if (n.contains("rose")) g.setColor(1, 0.72F, 0.88F);
            else if (n.contains("lilas")) g.setColor(0.80F, 0.70F, 1);
            else g.setColor(0.62F, 0.94F, 1);
            mc.particleEngine.add(g);
        }
        if (r.nextInt(70) == 0 && level.getBrightness(LightLayer.SKY, ici) < 6 && ici.getY() > 40)
            level.playLocalSound(ici.getX() + r.nextInt(17) - 8, ici.getY() + 1, ici.getZ() + r.nextInt(17) - 8, SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, SoundSource.AMBIENT, 0.7F, 0.8F + r.nextFloat() * 0.5F, false);
    }

    private static String nom(BlockState state) { return BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath(); }

    // ---------------------------------------------------------------- les bruits
    private static void sons(Minecraft mc, ClientLevel level, double x, double y, double z, float dehors, String nature, boolean nuit, boolean foret) {
        if (vent == null || vent.isStopped()) vent = Boucle.lance(mc, OnePieceMod.SON_VENT, vent, 0.01F);
        if (vent != null) vent.but = dehors * (0.10F + 0.34F * rafale) * (nature.equals("elyshimasi_montagne") ? 1.5F : foret ? 0.7F : 1);
        bambous = place(mc, OnePieceMod.SON_BAMBOU, bambous, foret ? dehors * (0.10F + 0.40F * rafale) : 0);
        vagues = place(mc, OnePieceMod.SON_VAGUES, vagues, nature.equals("elyshimasi_littoral") ? dehors * 0.45F * (float) Mth.clamp(1 - (y - 68) / 26, 0, 1)
                : automne ? dehors * 0.45F * rivage(level, mc.gameRenderer.getMainCamera().getBlockPosition()) * (float) Mth.clamp(1 - (y - 68) / 30, 0, 1) : 0);
        grillons = place(mc, OnePieceMod.SON_GRILLONS, grillons, nuit && !nature.equals("elyshimasi_montagne") && !nature.equals("elyshimasi_littoral") ? dehors * 0.16F : 0);
        Chute pres = null;
        double force = 0;
        for (Chute c : chutes()) {
            double porte = 20 + 1.5 * Math.min(30, c.haut), dy = Math.max(0, Math.max(c.y - y, y - c.y - c.haut)), d = Math.sqrt((c.x - x) * (c.x - x) + (c.z - z) * (c.z - z) + dy * dy);
            if (d >= porte) continue;
            double f = (1 - d / porte) * (1 - d / porte) * Math.min(1, 0.32 + c.haut / 28D);
            if (f > force) {
                force = f;
                pres = c;
            }
        }
        eau = place(mc, OnePieceMod.SON_CHUTE, eau, (float) force);
        if (eau != null && pres != null) {
            eau.va(pres.x + ox + 0.5, Mth.clamp(y, pres.y, pres.y + pres.haut), pres.z + oz + 0.5);
        }
    }

    /** De 0 a 1 : combien de mer autour d'ici (l'ile d'Automne n'a pas de biome de rivage). */
    private static float rivage(ClientLevel level, BlockPos ici) {
        int n = 0;
        for (int i = 0; i < 8; i++) if (level.getBiome(ici.offset((int) (Math.cos(i * 0.785) * 46), 0, (int) (Math.sin(i * 0.785) * 46))).unwrapKey().map(k -> !k.location().getPath().equals("automne")).orElse(false)) n++;
        return Math.min(1, n / 3F);
    }

    private static Boucle place(Minecraft mc, Supplier<SoundEvent> son, Boucle b, float but) {
        if (but > 0.01F && (b == null || b.isStopped())) b = Boucle.lance(mc, son, b, 0.012F);
        if (b != null) b.but = but;
        return b;
    }

    /** Un bruit qui tourne en boucle ; son volume va doucement vers « but », puis il s'arrete quand il s'est tu. */
    private static final class Boucle extends AbstractTickableSoundInstance {
        private final float pas;
        private float but;
        private int muet;

        private Boucle(SoundEvent son, float pas) {
            super(son, SoundSource.AMBIENT, SoundInstance.createUnseededRandom());
            this.pas = pas;
            looping = true;
            delay = 0;
            volume = 0.001F;
            relative = true;
            attenuation = Attenuation.NONE;
        }

        static Boucle lance(Minecraft mc, Supplier<SoundEvent> son, Boucle avant, float pas) {
            if (avant != null && mc.level != null && mc.level.getGameTime() % 40 != 0) return avant;   // pas plus d'un essai toutes les deux secondes
            Boucle b = new Boucle(son.get(), pas);
            mc.getSoundManager().play(b);
            return b;
        }

        void va(double px, double py, double pz) {
            relative = false;
            x = px;
            y = py;
            z = pz;
        }

        @Override
        public boolean canStartSilent() { return true; }

        @Override
        public void tick() {
            volume = Mth.approach(volume, but, pas);
            muet = volume <= 0 && but <= 0 ? muet + 1 : 0;
            if (muet > 60 || Minecraft.getInstance().level == null) stop();
        }
    }

    // ---------------------------------------------------------------- la brume des bambous
    static void fog(ViewportEvent.RenderFog event) {
        float k = Mth.lerp((float) event.getPartialTick(), avant, brume);
        if (k < 0.02F || event.getMode() != FogRenderer.FogMode.FOG_TERRAIN || event.getType() != FogType.NONE) return;
        event.setNearPlaneDistance(Mth.lerp(k, event.getNearPlaneDistance(), 4));
        event.setFarPlaneDistance(Math.min(event.getFarPlaneDistance(), Mth.lerp(k, event.getFarPlaneDistance(), 105)));
        event.setCanceled(true);
    }

    // ---------------------------------------------------------------- ce qui vole
    private static final class Grain extends TextureSheetParticle {
        private final int genre;
        private final float phase, tour;
        private float voile = 1, monte, opacite = 1, versX, versY, versZ;
        private int pose;

        Grain(ClientLevel level, double x, double y, double z, int genre) {
            super(level, x, y, z);
            this.genre = genre;
            phase = random.nextFloat() * 6.28F;
            tour = (random.nextFloat() - 0.5F) * 0.22F;
            xd = yd = zd = 0;
            int image = genre + (genre == PETALE ? random.nextInt(4) : genre == BAMBOU || genre == ERABLE || genre >= RUBIS ? random.nextInt(2) : 0);
            setSprite(sprites.get(image, LAST));
            switch (genre) {
                case LUCIOLE -> {
                    lifetime = 130 + random.nextInt(130);
                    quadSize = 0.13F + random.nextFloat() * 0.06F;
                    hasPhysics = false;
                    alpha = 0;
                }
                case ECLAT -> {
                    lifetime = 34 + random.nextInt(40);
                    quadSize = 0.05F + random.nextFloat() * 0.05F;
                    hasPhysics = false;
                    alpha = 0;
                }
                case NAPPE -> {
                    hasPhysics = false;
                    taille(2, 0.12F, 200);
                }
                default -> {
                    lifetime = 260 + random.nextInt(120);
                    quadSize = (genre == PETALE ? 0.09F : 0.11F) * (0.8F + 0.5F * random.nextFloat());
                    setSize(0.05F, 0.05F);
                    roll = oRoll = phase;
                    yd = -0.03;
                    float k = 0.88F + 0.12F * random.nextFloat();
                    setColor(k, k, k);
                }
            }
        }

        void taille(float t, float voile, int vie) {
            quadSize = t;
            this.voile = voile;
            lifetime = vie;
            alpha = 0;
            roll = oRoll = phase;
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            oRoll = roll;
            if (age++ >= lifetime) {
                remove();
                return;
            }
            float vie = Math.min(1, Math.min(age, lifetime - age) / (genre == NAPPE ? lifetime * 0.3F : 14F));
            switch (genre) {
                case NAPPE -> {
                    alpha = voile * vie;
                    roll += tour * 0.02F;
                    move(ventX * 0.35, monte, ventZ * 0.35);
                }
                case LUCIOLE -> {
                    if (age % 23 == 1) {
                        versX = (random.nextFloat() - 0.5F) * 0.07F;
                        versY = (random.nextFloat() - 0.47F) * 0.035F;
                        versZ = (random.nextFloat() - 0.5F) * 0.07F;
                    }
                    xd += (versX - xd) * 0.08;
                    yd += (versY - yd) * 0.08;
                    zd += (versZ - zd) * 0.08;
                    float s = Mth.sin(age * 0.11F + phase);
                    alpha = vie * Mth.clamp(0.25F + 0.95F * s, 0, 1);
                    move(xd, yd, zd);
                }
                case ECLAT -> {
                    alpha = vie * (0.55F + 0.45F * Mth.sin(age * 0.5F + phase));
                    move(Mth.sin(age * 0.07F + phase) * 0.004, 0.008, Mth.cos(age * 0.06F + phase) * 0.004);
                }
                default -> {
                    if (onGround || pose > 0) {   // posee, elle reste un moment puis s'efface
                        if (++pose > 70) quadSize *= 0.93F;
                        if (pose > 100) remove();
                        return;
                    }
                    float s = Mth.sin(age * 0.13F + phase);
                    xd += (ventX + Mth.cos(phase) * s * 0.028 - xd) * 0.07;
                    zd += (ventZ + Mth.sin(phase) * s * 0.028 - zd) * 0.07;
                    yd += (-0.045 - 0.018 * Math.abs(s) + 0.02 * rafale - yd) * 0.10;
                    roll += tour * (0.5F + rafale);
                    move(xd, yd, zd);
                    if (!level.getFluidState(BlockPos.containing(x, y - 0.05, z)).isEmpty()) pose = 1;
                }
            }
        }

        /** De trop pres, une nappe de brume barrerait la vue : elle s'efface. */
        @Override
        public void render(VertexConsumer out, Camera camera, float partial) {
            if (genre != NAPPE) {
                if (genre < LUCIOLE && camera.getPosition().distanceToSqr(x, y, z) < 2) return;   // un petale devant l'oeil cacherait la moitie de l'ecran
                super.render(out, camera, partial);
                return;
            }
            float garde = alpha;
            alpha *= (float) Mth.clamp((Math.sqrt(camera.getPosition().distanceToSqr(x, y, z)) - 2.5) / 5, 0, 1);
            if (alpha > 0.004F) super.render(out, camera, partial);
            alpha = garde;
        }

        @Override
        protected int getLightColor(float partial) { return genre == LUCIOLE || genre == ECLAT ? 15728880 : super.getLightColor(partial); }

        @Override
        public ParticleRenderType getRenderType() { return genre >= LUCIOLE ? ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT : ParticleRenderType.PARTICLE_SHEET_OPAQUE; }
    }

    private Ambiance() {}
}
