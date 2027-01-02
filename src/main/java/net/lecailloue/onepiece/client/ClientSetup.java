package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.lecailloue.onepiece.ClientState;
import net.lecailloue.onepiece.Fruit;
import net.lecailloue.onepiece.Move;
import net.lecailloue.onepiece.Skills;
import net.lecailloue.onepiece.Net;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.network.chat.Component;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;

public final class ClientSetup {
    public static final KeyMapping USE_KEY = new KeyMapping("key.onepiecemod.use", InputConstants.KEY_V, "key.categories.onepiecemod");
    public static final KeyMapping MENU_KEY = new KeyMapping("key.onepiecemod.menu", InputConstants.KEY_B, "key.categories.onepiecemod");
    public static final KeyMapping SKILLS_KEY = new KeyMapping("key.onepiecemod.skills", InputConstants.KEY_K, "key.categories.onepiecemod");
    public static final KeyMapping SWING_KEY = new KeyMapping("key.onepiecemod.swing", InputConstants.KEY_G, "key.categories.onepiecemod");
    /** Technique choisie dans le menu. */
    public static Move selected = Move.HO;

    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent e) -> {
            e.register(USE_KEY);
            e.register(MENU_KEY);
            e.register(SKILLS_KEY);
            e.register(QueteClient.JOURNAL_KEY);
            e.register(SWING_KEY);
        });
        modBus.addListener((EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerBlockEntityRenderer(net.lecailloue.onepiece.world.TownBlocks.MILL.get(), MillRenderer::new);
            e.registerEntityRenderer(OnePieceMod.PART.get(), PartRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SHIP.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.GREAT_SHIP.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SWALLOW.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.CRAB.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.TURTLE.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.RAY.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.RAVEN.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SCARLET.get(), ShipRenderer::new);
            for (var small : java.util.List.of(OnePieceMod.RAFT, OnePieceMod.OTTER, OnePieceMod.HEN, OnePieceMod.SWORDFISH)) e.registerEntityRenderer(small.get(), ShipRenderer::new);
            e.registerEntityRenderer(OnePieceMod.CAPSULE.get(), CapsuleRenderer::new);
            e.registerEntityRenderer(OnePieceMod.CANNONBALL.get(), context -> new ThrownItemRenderer<>(context, 2.2F, false));
            e.registerEntityRenderer(OnePieceMod.GUM.get(), GumRenderer::new);
            e.registerEntityRenderer(OnePieceMod.MOCHI.get(), MochiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.HANA.get(), HanaRenderer::new);
            e.registerEntityRenderer(OnePieceMod.JIKI.get(), JikiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.YAMI.get(), YamiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SUPA.get(), SupaRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ZUSHI.get(), ZushiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SORU.get(), SoruRenderer::new);
            e.registerEntityRenderer(OnePieceMod.GURA.get(), GuraRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ITO.get(), ItoRenderer::new);
            e.registerEntityRenderer(OnePieceMod.YOMI.get(), YomiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.BISU.get(), BisuRenderer::new);
            e.registerEntityRenderer(OnePieceMod.MERA.get(), MeraRenderer::new);
            e.registerEntityRenderer(OnePieceMod.HIE.get(), HieRenderer::new);
            e.registerEntityRenderer(OnePieceMod.MAGU.get(), MaguRenderer::new);
            e.registerEntityRenderer(OnePieceMod.GORO.get(), GoroRenderer::new);
            e.registerEntityRenderer(OnePieceMod.MAXIM.get(), MaximRenderer::new);
            e.registerEntityRenderer(OnePieceMod.PIKA.get(), PikaRenderer::new);
            e.registerEntityRenderer(OnePieceMod.OPE.get(), OpeRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SUNA.get(), SunaRenderer::new);
            e.registerEntityRenderer(OnePieceMod.YUKI.get(), YukiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.WAX.get(), WaxRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SHOW.get(), ShowRenderer::new);
            e.registerEntityRenderer(OnePieceMod.LUNA.get(), LunaRenderer::new);
            e.registerEntityRenderer(OnePieceMod.VENOM.get(), VenomRenderer::new);
            e.registerEntityRenderer(OnePieceMod.STORM_DRAGON.get(), StormDragonRenderer::new);
            e.registerEntityRenderer(OnePieceMod.BISCUIT_GOLEM.get(), BiscuitGolemRenderer::new);
            e.registerEntityRenderer(OnePieceMod.GARDIEN.get(), GardienRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SIBYLLE.get(), SibylleRenderer::new);
            e.registerEntityRenderer(OnePieceMod.COLOSSE.get(), ColosseRenderer::new);
            e.registerEntityRenderer(OnePieceMod.PEGASE.get(), PegaseRenderer::new);
            e.registerEntityRenderer(OnePieceMod.GEOLIER.get(), GeolierRenderer::new);
            e.registerEntityRenderer(OnePieceMod.COLOSSE_MINE.get(), ColosseMineRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ROI_DECHU.get(), RoiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ECLAT_ROI.get(), EclatRoiRenderer::new);
            e.registerEntityRenderer(OnePieceMod.VIEIL_ARBRE.get(), VieilArbreRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ECLAT_ARBRE.get(), EclatArbreRenderer::new);
            e.registerEntityRenderer(OnePieceMod.SYLVESTRE.get(), SylvestreRenderer::new);
            e.registerEntityRenderer(OnePieceMod.ECLAT_MINE.get(), EclatMineRenderer::new);
            e.registerEntityRenderer(OnePieceMod.BOULET_VOLE.get(), BouletVoleRenderer::new);
            e.registerEntityRenderer(OnePieceMod.HABITANT.get(), HabitantRenderer::new);
            e.registerEntityRenderer(OnePieceMod.PIRATE.get(), HabitantRenderer::new);
            e.registerEntityRenderer(OnePieceMod.TROUVAILLE.get(), TrouvailleRenderer::new);
            e.registerEntityRenderer(OnePieceMod.FEU_PEGASE.get(), FeuPegaseRenderer::new);
            // le modele du dragon est lourd : il se lit en arriere-plan, pas au milieu d'un combat
            net.minecraft.Util.backgroundExecutor().execute(() -> {
                for (String name : new String[]{"voilier", "storm_dragon", "biscuit_golem", "biscuit_armor", "magnet_titan", "magnet_cannon", "magnet_scrap", "magnet_pistols", "magnet_gibson", "magnet_bull", "magnet_horseshoe", "magnet_crown",
                        "sand_spada", "sand_tornado", "sand_pit", "sand_sword", "sand_hand", "volt_ball", "volt_drums", "volt_nova", "volt_impact", "volt_cloud", "volt_dragon", "volt_raigo", "volt_storm", "maxim_ark", "pterosaur", "solar_titan", "jurassic_beast", "jurassic_fx", "jurassic_hybrid",
                        "mochi_fist", "mochi_haki", "mochi_arm", "mochi_trident", "mochi_leg", "mochi_wave", "mochi_donut", "mochi_spin", "mochi_body", "wax_harpoon", "wax_lock", "wax_wall", "wax_twin", "wax_armor", "wax_cake", "wax_statue", "wax_splash",
                        "snow_ball", "snow_quake", "snow_field", "snow_soldier", "snow_gear", "snow_storm", "snow_tempest", "snow_burst",
                        "wandering_soul", "soul_wisp", "soul_slash", "soul_fx", "spectral_titan", "spectral_fx",
                        "blade_claws", "blade_cross", "blade_drill", "blade_skates", "blade_daisy", "blade_armor", "quake_crack", "quake_orb", "quake_wave", "quake_rift", "quake_crest",
                        "string_bullet", "string_claw", "string_lance", "string_puppet", "string_cage", "string_bits", "homie_fire", "homie_storm", "homie_blade", "homie_guard",
                        "dark_vortex", "dark_hole", "dark_comets", "dark_burst", "dark_fist", "fire_bullet", "fire_fist", "fire_fly", "fire_pillar", "fire_sun", "fire_blast", "ice_lance", "ice_pheasant", "ice_prison", "ice_age",
                        "magma_fist", "magma_hound", "magma_blast", "light_beam", "light_jewel", "light_mirror", "light_sword",
                        "ghost_small", "ghost_big", "ghost_fx", "slip_wave", "slip_spin", "slip_floor", "slip_pearl", "slip_fx", "ope_room", "ope_lift", "ope_slash", "ope_heart", "ope_gamma", "ope_swap",
                        "moon_slash", "moon_mini", "moon_blade", "moon_rift", "moon_full", "moon_impact", "blood_moon", "blood_seal", "earth_boulder", "earth_crack", "earth_shock", "earth_crest", "earth_obelisk", "earth_seal", "earth_slab",
                        "forest_root", "forest_cage", "forest_spirit", "forest_burst", "forest_leaves", "forest_seed", "forest_grove", "forest_seal",
                        "gum_fist", "gum_cannon", "gum_burst", "gum_quake", "gum_leg", "gum_blast", "colosse", "phoenix_feather", "phoenix_dive", "phoenix_chains", "phoenix_twister", "phoenix_life",
                    "phoenix_egg", "phoenix_nova", "phoenix_bird"}) ZoanModel.of(name);
            });
            e.registerEntityRenderer(OnePieceMod.SNOWMAN.get(), SnowSoldierRenderer::new);
            e.registerEntityRenderer(net.minecraft.world.entity.EntityType.BLOCK_DISPLAY, EvenDisplay::new);
            for (var kind : net.lecailloue.onepiece.SeaMonster.Kind.values())
                e.registerEntityRenderer(OnePieceMod.SEA.get(kind).get(), SeaMonsterRenderer::new);
            for (var kind : net.lecailloue.onepiece.SeaFish.Kind.values())
                e.registerEntityRenderer(OnePieceMod.FISH.get(kind).get(), SeaFishRenderer::new);
            for (var kind : net.lecailloue.onepiece.Oiseau.Kind.values())
                e.registerEntityRenderer(OnePieceMod.OISEAUX.get(kind).get(), OiseauRenderer::new);
        });
        // l'armure croustillante a son modele 3D ; le bouclier se leve comme celui du jeu
        modBus.addListener((net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent e) -> e.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            private BiscuitArmor armor;

            @Override
            public net.minecraft.client.model.Model getGenericArmorModel(net.minecraft.world.entity.LivingEntity wearer, net.minecraft.world.item.ItemStack stack,
                                                                         net.minecraft.world.entity.EquipmentSlot slot, net.minecraft.client.model.HumanoidModel<?> worn) {
                if (armor == null) armor = new BiscuitArmor();
                return armor.on(wearer, slot, worn);
            }
        }, net.lecailloue.onepiece.BiscuitGear.HELMET.get(), net.lecailloue.onepiece.BiscuitGear.CHEST.get(), net.lecailloue.onepiece.BiscuitGear.LEGS.get(), net.lecailloue.onepiece.BiscuitGear.BOOTS.get()));
        // pendant que le boulet du geolier vole, la main ne tient que la poignee
        modBus.addListener((net.neoforged.fml.event.lifecycle.FMLClientSetupEvent e) -> e.enqueueWork(() -> net.minecraft.client.renderer.item.ItemProperties.register(OnePieceMod.BOULET_GEOLIER.get(), OnePieceMod.id("parti"),
                (stack, level, entity, seed) -> entity instanceof net.minecraft.world.entity.player.Player p && p.getMainHandItem() == stack && p.getCooldowns().getCooldownPercent(stack.getItem(), 0) > 0.35F ? 1 : 0)));
        modBus.addListener((net.neoforged.fml.event.lifecycle.FMLClientSetupEvent e) -> e.enqueueWork(() -> net.minecraft.client.renderer.item.ItemProperties.register(
                net.lecailloue.onepiece.BiscuitGear.SHIELD.get(), net.minecraft.resources.ResourceLocation.withDefaultNamespace("blocking"),
                (stack, level, holder, seed) -> holder != null && holder.isUsingItem() && holder.getUseItem() == stack ? 1 : 0)));
        modBus.addListener((EntityRenderersEvent.AddLayers e) -> {
            for (PlayerSkin.Model skin : e.getSkins()) {
                if (e.getSkin(skin) instanceof PlayerRenderer renderer) {
                    renderer.addLayer(new BladeHand.Layer(renderer));
                    renderer.addLayer(new IceBlade.Layer(renderer));
                    renderer.addLayer(new GuraBody.Layer(renderer));
                    renderer.addLayer(new ItoBody.Layer(renderer));
                    renderer.addLayer(new Wings.Layer(renderer));
                    renderer.addLayer(new BisuModels.Armor(renderer));
                    renderer.addLayer(new VenomSkin.Layer(renderer));
                    renderer.addLayer(new LightSword(renderer));
                    renderer.addLayer(new SnowModels.GearLayer(renderer));
                    renderer.addLayer(new SkeletonBody.Layer(renderer, e.getEntityModels()));
                }
            }
        });
        modBus.addListener(SteamPuff::register);
        modBus.addListener(Ambiance::register);
        NeoForge.EVENT_BUS.addListener(Ambiance::tick);
        NeoForge.EVENT_BUS.addListener(Ambiance::fog);
        NeoForge.EVENT_BUS.addListener(CrypteAmbiance::rais);
        NeoForge.EVENT_BUS.addListener(ColosseRenderer::yeux);
        NeoForge.EVENT_BUS.addListener(FlammesPegase::braseros);
        NeoForge.EVENT_BUS.addListener(CrypteAmbiance::eau);
        NeoForge.EVENT_BUS.addListener(CrypteAmbiance::gouttes);
        Vegetation.register(modBus);
        ShipClient.init(modBus);
        QueteClient.init();
        NeoForge.EVENT_BUS.addListener(BladeHand::tick);
        NeoForge.EVENT_BUS.addListener(IceBlade::tick);
        NeoForge.EVENT_BUS.addListener(IceBlade::arcs);
        modBus.addListener((RegisterGuiLayersEvent e) -> {
            e.registerAboveAll(OnePieceMod.id("move"), ClientSetup::hud);
            e.registerAboveAll(OnePieceMod.id("moon"), LunaHud::draw);
            e.registerAboveAll(OnePieceMod.id("voilier"), ShipClient::hud);
            e.registerAboveAll(OnePieceMod.id("missions"), QueteClient::hud);
        });
        NeoForge.EVENT_BUS.addListener(LunaHud::fog);
        NeoForge.EVENT_BUS.addListener(ClientSetup::tick);
        NeoForge.EVENT_BUS.addListener(DragonBody::tick);
        NeoForge.EVENT_BUS.addListener(PteroBody::tick);
        NeoForge.EVENT_BUS.addListener(PteroBody::eyes);
        NeoForge.EVENT_BUS.addListener(PteroBody::camera);
        NeoForge.EVENT_BUS.addListener(SolarBody::tick);
        NeoForge.EVENT_BUS.addListener(SolarBody::eyes);
        NeoForge.EVENT_BUS.addListener(SolarBody::camera);
        NeoForge.EVENT_BUS.addListener(JuraBody::tick);
        NeoForge.EVENT_BUS.addListener(ColosseBody::tick);
        NeoForge.EVENT_BUS.addListener(SurgeBody::tick);
        NeoForge.EVENT_BUS.addListener(BastionShow::tick);
        NeoForge.EVENT_BUS.addListener(AirHops::tick);
        NeoForge.EVENT_BUS.addListener(AirHops::key);
        NeoForge.EVENT_BUS.addListener(AirHops::view);
        NeoForge.EVENT_BUS.addListener(SurgeBody::key);
        NeoForge.EVENT_BUS.addListener(SurgeBody::far);
        NeoForge.EVENT_BUS.addListener(GumPunch::tick);
        NeoForge.EVENT_BUS.addListener(GumPunch::eyes);
        NeoForge.EVENT_BUS.addListener(ColosseBody::eyes);
        NeoForge.EVENT_BUS.addListener(JuraBody::eyes);
        NeoForge.EVENT_BUS.addListener(MagnetTitan::tick);
        NeoForge.EVENT_BUS.addListener(MagnetTitan::eyes);
        NeoForge.EVENT_BUS.addListener(MagnetTitan::click);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> ClientState.clear());
        BodyRender.init();
        NeoForge.EVENT_BUS.addListener(GhostBody::move);
        NeoForge.EVENT_BUS.addListener(SoulTarget::render);
        NeoForge.EVENT_BUS.addListener(DragonBody::camera);
        NeoForge.EVENT_BUS.addListener(QuakeShake::camera);
        NeoForge.EVENT_BUS.addListener(StringSwing::tick);
        NeoForge.EVENT_BUS.addListener(Wings::tick);
        if (System.getProperty("onepiece.clienttest") != null) ClientTest.init();
    }

    private static boolean holding, swinging;

    private static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (!mc.isPaused()) ClientState.tickCooldowns();
        Fruit current = mc.player == null ? Fruit.NONE : ClientState.fruit(mc.player.getId());
        boolean fruit = current != Fruit.NONE;
        // la technique choisie doit appartenir au fruit du joueur
        if (fruit && selected.fruit != current) selected = Skills.order(current).get(0);
        while (USE_KEY.consumeClick()) {
            if (fruit && mc.screen == null) {
                PacketDistributor.sendToServer(new Net.UseMove(selected.ordinal()));
                if (selected.held()) holding = true;
            }
        }
        // technique chargee : elle part quand la touche est relachee
        if (holding && (!USE_KEY.isDown() || mc.screen != null)) {
            holding = false;
            if (mc.player != null) PacketDistributor.sendToServer(new Net.Release());
        }
        // la touche du fil volant, sans avoir a changer de technique
        boolean wants = current == Fruit.ITO && mc.screen == null && SWING_KEY.isDown();
        if (wants != swinging && mc.player != null) {
            swinging = wants;
            PacketDistributor.sendToServer(wants ? new Net.UseMove(Move.SWING.ordinal()) : new Net.Release());
        }
        while (SKILLS_KEY.consumeClick()) {
            // meme sans fruit : on y ameliore aussi son bateau
            if (mc.player != null && mc.screen == null) mc.setScreen(new SkillScreen());
        }
        while (MENU_KEY.consumeClick()) {
            if (fruit && mc.screen == null) mc.setScreen(new MoveScreen());
        }
    }

    private static void hud(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || ClientState.fruit(mc.player.getId()) != selected.fruit) return;
        int cooldown = ClientState.COOLDOWNS[selected.ordinal()];
        Component name = Component.translatable(selected.translationKey());
        if (!ClientState.unlocked(selected)) name = Component.literal(name.getString() + " (" + Component.translatable("onepiecemod.skill.locked_tag").getString() + ")");
        Component line = cooldown > 0 ? Component.literal(name.getString() + "  " + (cooldown + 19) / 20 + " s") : name;
        Component help = Component.translatable("onepiecemod.hud.help", USE_KEY.getTranslatedKeyMessage(), MENU_KEY.getTranslatedKeyMessage());
        int y = graphics.guiHeight() - 30;
        graphics.drawString(mc.font, line, 6, y, cooldown > 0 ? 0x999999 : 0xFFD54A);
        graphics.drawString(mc.font, help, 6, y + 11, 0xBBBBBB);
    }

    private ClientSetup() {}
}
