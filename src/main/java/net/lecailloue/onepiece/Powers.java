package net.lecailloue.onepiece;

import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import java.util.List;
import java.util.ArrayList;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Passifs, faiblesses et etat des utilisateurs du Bara Bara no Mi. */
public final class Powers {
    public static final float DODGE_CHANCE = 0.25F;
    public static final float MOCHI_DODGE_CHANCE = 0.4F;
    /** Un Logia laisse passer la plupart des coups. */
    public static final float LOGIA_DODGE_CHANCE = 0.6F;
    public static final float ARROW_DEFLECT_CHANCE = 0.75F;
    public static final float YAMI_PAIN = 1.25F;
    public static final float SPIDER_MULTIPLIER = 0.1F;
    public static final float BLADE_HAND_BONUS = 6F;
    public static final float TREMOR_FIST_BONUS = 5F;
    public static final float GRAVITY_DEFLECT_CHANCE = 0.6F;
    public static final float RIB_CHANCE = 0.5F;
    /** Temps avant de pouvoir revenir une nouvelle fois d'entre les morts (5 minutes). */
    public static final int REVIVE_COOLDOWN = 6000;
    public static final int SOUL_TIME = 300;
    public static final double SOUL_RANGE = 48;
    public static final float BLUNT_MULTIPLIER = 1.5F;
    public static final double FLOAT_HEIGHT = 5.0;

    /** Etat temporaire cote serveur (oublie a la deconnexion et a la mort). */
    public static final class Session {
        /** Quand il a esquive pour la derniere fois (SnakeForm). */
        long dodgedAt;
        public final long[] readyAt = new long[Move.values().length];
        /** Ce que le joueur porte sur lui (voile, bulle, esprit de l'arbre...) : voir ShowEntity.wear. */
        final java.util.Map<ShowEntity.Kind, ShowEntity> shows = new java.util.EnumMap<>(ShowEntity.Kind.class);
        /** La derniere technique lancee, pour la force de ses degats. */
        public Move lastMove;
        public long lastMoveAt;
        public boolean car, floating;
        public int floatTicks, invulnerableTicks, mochiBodyTicks, wingTicks;
        /** Titan magnetique : temps restant (l'attaque en cours est dans "form"). */
        public int titanTicks;
        /** Son coup de poing : depuis quand il est parti, et qui le pilote visait. */
        public int titanPunch = 1000, titanAim = -1;
        /** Les ailes de Robin : en train de planer. */
        public boolean gliding;
        /** Tenebres : pouvoirs coupes pendant ce temps ; charge = ce qui a ete avale. */
        public int sealedTicks, charge;
        /** Corps d'acier de Mr. 1. */
        public int spiderTicks;
        /** Rocher volant de Fujitora. */
        public int rockTicks;
        /** Meteorite en cours de charge. */
        public ZushiEntity meteor;
        /** Fils de Doflamingo : la cage, le fil tenu, et le temps pendant lequel on peut rester en l'air. */
        public ItoEntity cage, swing;
        public int airTicks;
        /** Ame de Brook sortie du corps : le corps reste, l'ame visite. */
        public YomiEntity body, ghost;
        public int soulTicks;
        /** Cracker : ses soldats et l'armure qu'il porte (temps et solidite). */
        public final List<BiscuitGolem> soldiers = new ArrayList<>();
        public int armorTicks;
        public float armorHealth;
        /** Kizaru : temps restant de l'epee de lumiere. */
        public int swordTicks;
        /** Ener : son arche d'or. */
        public MaximEntity ark;
        /** Law : la Room ouverte. */
        public OpeEntity room;
        /** Les homies de Big Mom, deux au plus. */
        public final List<SoruEntity> homies = new ArrayList<>();
        /** Monet : fondue dans la neige, temps de mini blizzard, equipement de neige (bits de SnowSoldier) et soldats. */
        public boolean snowMeld;
        public int blizzardTicks, gearTicks, gearMask;
        public final List<SnowSoldier> snowmen = new ArrayList<>();
        /** Lune : phases remplies (7 = pleine), temps de grande lame et de lune rouge, et ces deux creations. */
        public int moonCharge, growTicks, bloodTicks;
        public LunaEntity giant, blood;
        /** Leopard : la forme prise et le temps restant du grand saut. */
        public int form, leapTicks;
        /** Leopard : la technique en cours, son avancement, la contre-attaque, le fluide noir, la queue qui retient. */
        public Move nekoMove;
        public int nekoTick, tekkai, fluid, tailTicks;
        public Vec3 nekoVec = Vec3.ZERO;
        public LivingEntity tailTarget;
        public boolean cutting;
        public final java.util.Set<Integer> nekoHit = new java.util.HashSet<>();
        /** Caoutchouc : la forme (0, 1 ou 2), la technique en cours et son avancement, les membres tendus. */
        public int gear, gumTick, gumCharge, noAttack, limbMask, gumFlags, dash, dashWait;
        public float bigFall;
        public net.minecraft.world.phys.Vec3 dashWay = net.minecraft.world.phys.Vec3.ZERO;
        public float gumYaw;
        public boolean gumFire;
        public Move gumMove;
        public Vec3 gumVec = Vec3.ZERO, gumPoint = Vec3.ZERO;
        public LivingEntity gumTarget;
        public final GumEntity[] limbs = new GumEntity[4];
        public final java.util.Set<Integer> gumHit = new java.util.HashSet<>();
        /** Troisieme forme : les sauts en l'air (combien deja, l'attente, ou poussent les touches), le ballon (depuis quand), la defense affaiblie. */
        public int hops, hopWait, hopAhead, hopLeft, big, gumWeak;
        public boolean hopSoon, bursting;
        /** La Fulgurance elastique : la forme, les bras sortis (1 : le droit, 2 : le gauche), et lequel a servi le dernier. */
        public boolean snake, snakeLeft;
        public int snakeArms;
        public Move gearMove;
        /** Foret : l'immobilite (position et duree) et la forme d'arbre geant. */
        public Vec3 stillAt = Vec3.ZERO;
        public int still;
        public boolean tree;
        /** Poison : temps restant du corps venimeux. Glisse : temps restant de la peau parfaite. */
        public int venomTicks, slipTicks;
        /** Fantomes : le mode fantome (et la derniere place libre), le temps de forme geante, et ceux qui n'osent plus blesser (jusqu'a quand). */
        public boolean phantom;
        public Vec3 phantomFree = Vec3.ZERO;
        public int giantTicks;
        public final Map<UUID, Long> afraid = new HashMap<>();
    }

    private static final Map<UUID, Session> SESSIONS = new HashMap<>();

    public static Session session(Player player) { return SESSIONS.computeIfAbsent(player.getUUID(), id -> new Session()); }

    public static void init() {
        NeoForge.EVENT_BUS.addListener(Powers::onDamage);
        NeoForge.EVENT_BUS.addListener(TitanForm::attack);
        GumForm.register();
        EarthForm.register();
        NeoForge.EVENT_BUS.addListener(Powers::onDeath);
        NeoForge.EVENT_BUS.addListener(Powers::onFall);
        NeoForge.EVENT_BUS.addListener(Powers::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(Powers::onLogin);
        NeoForge.EVENT_BUS.addListener(Powers::onLogout);
        NeoForge.EVENT_BUS.addListener(Powers::onRespawn);
        NeoForge.EVENT_BUS.addListener(Powers::onDimension);
        NeoForge.EVENT_BUS.addListener(Powers::onStartTracking);
        NeoForge.EVENT_BUS.addListener(Powers::onCommands);
        LunaEntity.init();
    }

    public static Fruit fruit(Player player) {
        if (player.level().isClientSide) return ClientState.fruit(player.getId());
        Fruit fruit = Fruit.byKey(player.getData(OnePieceMod.FRUIT));
        return fruit == Fruit.NONE && player.getData(OnePieceMod.BARA) ? Fruit.BARA : fruit;
    }

    public static boolean hasFruit(Player player) { return fruit(player) != Fruit.NONE; }

    public static void setFruit(ServerPlayer player, Fruit fruit) {
        stopCar(player);
        stopFloat(player);
        stopWing(player);
        TitanForm.end(player);
        session(player).mochiBodyTicks = 0;
        session(player).charge = 0;
        stopSpider(player);
        stopRock(player);
        stopSwing(player);
        endSoul(player);
        stopArmor(player);
        dismissSoldiers(player);
        stopSword(player);
        stopRoom(player);
        YukiEntity.cleanup(player);
        LunaEntity.cleanup(player, fruit);
        session(player).venomTicks = 0;
        VenomEntity.dismiss(player);
        session(player).slipTicks = 0;
        HoroForm.cleanup(player);
        ShowEntity.clear(player);
        ZoanForm.cleanup(player);
        NekoForm.cleanup(player);
        GumForm.cleanup(player);
        EarthForm.cleanup(player);
        ForestForm.cleanup(player);
        remove(player.getAttribute(Attributes.MOVEMENT_SPEED), LIGHT_SPEED);
        remove(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), ICE_REACH);
        SoruEntity.dismissAll(player);
        if (fruit != Fruit.YOMI) setSkeleton(player, false);
        player.setData(OnePieceMod.FRUIT, fruit.key);
        player.setData(OnePieceMod.BARA, false);
        sync(player);
    }

    // ---------------------------------------------------------------- faiblesses

    /** Eau profonde ou granit marin : les pouvoirs ne marchent plus. */
    public static boolean disabled(Player player) {
        if (!player.level().isClientSide && session(player).sealedTicks > 0) return true;
        // un geant ou un dragon a pied : il faut de l'eau bien plus haute
        if (player.isInWater() && player.getFluidHeight(FluidTags.WATER) > 0.6 * Math.max(1, player.getScale())) return true;
        return nearKairoseki(player);
    }

    /** Les tenebres coupent les pouvoirs d'un joueur ; un monstre est seulement affaibli. */
    public static void seal(LivingEntity target, int ticks) {
        if (target instanceof Player player) {
            if (!hasFruit(player)) return;
            session(player).sealedTicks = Math.max(session(player).sealedTicks, ticks);
            player.displayClientMessage(Component.translatable("onepiecemod.sealed"), true);
        } else {
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, ticks, 1));
        }
    }

    /** Les mains nues de Mr. 1 sont des lames ; dans celle d'Aokiji, une lame de glace pousse a chaque coup. */
    public static float bladeBonus(Player attacker) {
        return fruit(attacker) == Fruit.SUPA && attacker.getMainHandItem().isEmpty() && !disabled(attacker) || iceBlade(attacker) ? BLADE_HAND_BONUS : 0;
    }

    /** Le fruit de la glace, a main nue : chaque coup part avec une lame de glace (le dessin : client/IceBlade). */
    public static boolean iceBlade(Player player) { return fruit(player) == Fruit.HIE && player.getMainHandItem().isEmpty() && !disabled(player); }

    /** Spider : le corps devient un bloc d'acier, immobile. */
    public static void startSpider(Player player) {
        session(player).spiderTicks = SupaEntity.SPIDER_DURATION;
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, SupaEntity.SPIDER_DURATION, 9, false, false, true));
        SupaEntity.use(player, SupaEntity.Kind.SPIDER);
    }

    public static void stopSpider(Player player) {
        if (session(player).spiderTicks <= 0) return;
        session(player).spiderTicks = 0;
        player.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
    }

    public static boolean nearKairoseki(Player player) {
        if (player.getMainHandItem().is(OnePieceMod.KAIROSEKI_ITEM.get()) || player.getOffhandItem().is(OnePieceMod.KAIROSEKI_ITEM.get())) return true;
        BlockPos feet = player.blockPosition();
        for (BlockPos pos : BlockPos.betweenClosed(feet.offset(-2, -1, -2), feet.offset(2, 2, 2))) {
            if (player.level().getBlockState(pos).is(OnePieceMod.KAIROSEKI.get())) return true;
        }
        return false;
    }

    private static boolean isSlashing(DamageSource source) {
        Entity direct = source.getDirectEntity();
        // les lames de Mr. 1 tranchent aussi (et ne font donc rien a Baggy)
        if (direct instanceof SupaEntity) return true;
        if (direct instanceof ItoEntity string && string.cuts()) return true;
        if (direct instanceof SoruEntity homie && homie.soul() == SoruEntity.Soul.NAPOLEON) return true;
        if (direct == null || direct != source.getEntity() || !(direct instanceof LivingEntity attacker)) return false;
        if (attacker instanceof ServerPlayer cutter && session(cutter).cutting) return true;
        if (attacker instanceof Player player && bladeBonus(player) > 0) return true;
        ItemStack weapon = attacker.getMainHandItem();
        return weapon.is(ItemTags.SWORDS) || weapon.is(ItemTags.AXES) || weapon.is(ItemTags.HOES) || weapon.is(Items.SHEARS);
    }

    private static boolean isBlunt(DamageSource source) {
        if (source.is(DamageTypeTags.IS_EXPLOSION)) return true;
        Entity direct = source.getDirectEntity();
        if (direct == null || direct != source.getEntity()) return false;
        if (direct instanceof IronGolem) return true;
        if (direct instanceof Player p) return p.getMainHandItem().isEmpty() || p.getMainHandItem().is(Items.MACE);
        return direct instanceof LivingEntity living && living.getMainHandItem().is(Items.MACE);
    }

    /**
     * Degats subis par un utilisateur d'un fruit. Renvoie 0 si l'attaque est annulee.
     *
     * @param roll nombre au hasard entre 0 et 1 pour l'esquive automatique
     */
    public static float adjustDamage(Player player, DamageSource source, float amount, float roll) {
        if (disabled(player)) return amount;
        Session s = session(player);
        boolean attack = source.getEntity() != null;
        if (s.invulnerableTicks > 0 && attack) return 0;
        boolean explosion = source.is(DamageTypeTags.IS_EXPLOSION);
        switch (fruit(player)) {
            case MOCHI -> {
                // le mochi mouille perd sa souplesse
                if (attack && !explosion && !player.isInWaterOrRain() && (s.mochiBodyTicks > 0 || roll < MOCHI_DODGE_CHANCE)) return 0;
            }
            case BARA -> {
                if (isSlashing(source)) return 0;
                if (isBlunt(source)) return amount * BLUNT_MULTIPLIER;
                if (attack && roll < DODGE_CHANCE) return 0;
            }
            case JIKI -> {
                Entity direct = source.getDirectEntity();
                // les fleches et tridents sont devies, les armes en metal freinees
                if (direct instanceof AbstractArrow && roll < ARROW_DEFLECT_CHANCE) return 0;
                if (direct == source.getEntity() && direct instanceof LivingEntity attacker && Magnet.isMetal(attacker.getMainHandItem())) {
                    return amount * 0.7F;
                }
            }
            case NEKO -> {
                // le Tekkai Utsugi absorbe le choc et le renvoie a celui qui frappe
                if (s.tekkai > 0 && attack && player instanceof ServerPlayer owner) {
                    if (source.getEntity() instanceof LivingEntity striker && striker != player) NekoForm.reflect(owner, striker, amount);
                    return 0;
                }
            }
            case SUPA -> {
                if (s.spiderTicks > 0 && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return amount * SPIDER_MULTIPLIER;
                // l'acier arrete les lames et les fleches
                if (isSlashing(source) || source.getDirectEntity() instanceof AbstractArrow) return 0;
            }
            case GOMU -> {
                // le caoutchouc ne craint que les lames ; le vide, la noyade et les commandes passent toujours
                if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) || source.is(net.minecraft.world.damagesource.DamageTypes.DROWN)) return amount;
                // gonfle, la lame glisse ; juste apres avoir eclate, elle entre deux fois plus
                return isSlashing(source) ? amount * (s.big > 0 ? GearForm.BIG_GUARD : s.gumWeak > 0 ? 2F : 1F) * (GearForm.guarding(player, s) ? GearForm.GUARD : 1F) : 0;
            }
            case ZUSHI -> {
                // la gravite plaque les projectiles au sol avant qu'ils arrivent
                if (source.getDirectEntity() instanceof Projectile && roll < GRAVITY_DEFLECT_CHANCE) return 0;
            }
            case YAMI -> {
                // les tenebres attirent aussi la douleur
                return amount * YAMI_PAIN;
            }
            case YOMI -> {
                // les fleches passent entre les os
                if (player instanceof ServerPlayer && player.getData(OnePieceMod.SKELETON)
                        && source.getDirectEntity() instanceof AbstractArrow && roll < RIB_CHANCE) return 0;
            }
            case BISU -> {
                // l'armure de biscuit encaisse, puis finit par se briser
                if (s.armorTicks > 0 && (attack || explosion)) {
                    s.armorHealth -= amount;
                    if (s.armorHealth <= 0 && player instanceof ServerPlayer wearer) stopArmor(wearer);
                    return amount * 0.3F;
                }
            }
            case DOKU -> {
                // frapper ce corps de pres empoisonne
                if (attack && source.getDirectEntity() == source.getEntity() && source.getEntity() instanceof LivingEntity striker
                        && striker != player && player instanceof ServerPlayer owner) PoisonForm.touched(owner, striker);
            }
            case DORU -> {
                // la cire fond au feu, armure comprise
                if (source.is(DamageTypeTags.IS_FIRE)) {
                    if (s.armorTicks > 0) {
                        s.armorHealth -= amount * 6;
                        if (s.armorHealth <= 0 && player instanceof ServerPlayer wearer) stopArmor(wearer);
                    }
                    return amount * 1.5F;
                }
                if (s.armorTicks > 0 && (attack || explosion)) {
                    s.armorHealth -= amount;
                    if (s.armorHealth <= 0 && player instanceof ServerPlayer wearer) stopArmor(wearer);
                    return amount * 0.3F;
                }
            }
            case HORO -> {
                // en fantome rien ne blesse ; et celui qu'un fantome a decourage ne peut plus rien
                if (s.phantom && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return 0;
                if (player instanceof ServerPlayer haunted && HoroForm.fears(haunted, source.getEntity())) return 0;
            }
            case SUBE -> {
                // rien n'accroche sur cette peau
                if (attack && !explosion && (s.slipTicks > 0 || roll < SlipForm.SLIP_CHANCE)) return 0;
            }
            case MERA, MAGU -> {
                if (source.is(DamageTypeTags.IS_FIRE)) return 0;
                // le magma brule meme le feu
                if (fruit(player) == Fruit.MERA && source.getDirectEntity() instanceof MaguEntity) return amount * 1.5F;
                if (attack && !explosion && roll < LOGIA_DODGE_CHANCE) return 0;
            }
            case PHOENIX -> {
                // il est fait de feu ; et dans son cocon, rien ne l'atteint
                if (s.form != PhoenixForm.HUMAN && source.is(DamageTypeTags.IS_FIRE)) return 0;
                if (PhoenixForm.safe(player) && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return 0;
            }
            case DRAGON -> {
                // le feu et la foudre sont a lui
                if (s.form != DragonForm.HUMAN && (source.is(DamageTypeTags.IS_FIRE) || source.is(DamageTypeTags.IS_LIGHTNING))) return 0;
            }
            case SOLAR -> {
                // un corps de soleil : le feu ne lui fait rien ; et sous son dome, rien ne passe
                if (s.form != SolarForm.HUMAN && source.is(DamageTypeTags.IS_FIRE)) return 0;
                if (SolarForm.guarded(player) && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return 0;
            }
            case PTERO -> {
                // des braises plein le dos : le feu ne lui fait rien
                if (s.form != PteroForm.HUMAN && source.is(DamageTypeTags.IS_FIRE)) return 0;
            }
            case GORO -> {
                if (source.is(DamageTypeTags.IS_LIGHTNING)) return 0;
                if (attack && !explosion && roll < LOGIA_DODGE_CHANCE) return 0;
            }
            case PIKA -> {
                if (attack && !explosion && roll < LOGIA_DODGE_CHANCE) return 0;
            }
            case SUNA -> {
                // mouille, le sable prend les coups comme un corps
                if (attack && !explosion && !player.isInWaterOrRain() && roll < LOGIA_DODGE_CHANCE) return 0;
            }
            case HIE -> {
                if (source.is(DamageTypeTags.IS_FREEZING)) return 0;
                if (attack && !explosion && roll < LOGIA_DODGE_CHANCE) return 0;
            }
            case YUKI -> {
                if (source.is(DamageTypeTags.IS_FREEZING)) return 0;
                boolean void_ = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
                // fondue dans la neige ou derriere son blizzard : rien ne la touche
                if (!void_ && (s.snowMeld || s.blizzardTicks > 0)) return 0;
                // la neige fond au feu
                if (source.is(DamageTypeTags.IS_FIRE)) return amount * 1.5F;
                // le bouclier arrete les projectiles
                if ((s.gearMask & SnowSoldier.SHIELD) != 0 && source.getDirectEntity() instanceof Projectile) return 0;
                if (attack && !explosion && roll < LOGIA_DODGE_CHANCE) return 0;
                if ((s.gearMask & SnowSoldier.SHIELD) != 0) return amount * 0.6F;
            }
            default -> {}
        }
        return amount;
    }

    private static void onDamage(LivingIncomingDamageEvent event) {
        // en fantome, on ne blesse personne
        if (event.getSource().getEntity() instanceof ServerPlayer spirit && session(spirit).phantom) {
            event.setCanceled(true);
            return;
        }
        // les degats d'une technique grandissent avec ses niveaux de force
        if (event.getSource().is(net.minecraft.world.damagesource.DamageTypes.MOB_PROJECTILE)
                && event.getSource().getEntity() instanceof ServerPlayer owner && hasFruit(owner)) {
            event.setAmount(event.getAmount() * Skills.force(owner));
        }
        if (event.getSource().getDirectEntity() instanceof ServerPlayer attacker && attacker == event.getSource().getEntity()) {
            event.setAmount(event.getAmount() + bladeBonus(attacker));
        }
        // les poings de Barbe Blanche font trembler l'air a chaque coup
        if (event.getSource().getDirectEntity() instanceof ServerPlayer attacker && attacker == event.getSource().getEntity()
                && fruit(attacker) == Fruit.GURA && attacker.getMainHandItem().isEmpty() && !disabled(attacker)) {
            event.setAmount(event.getAmount() + TREMOR_FIST_BONUS);
            LivingEntity target = event.getEntity();
            target.knockback(1.2, attacker.getX() - target.getX(), attacker.getZ() - target.getZ());
            GuraEntity.punch(attacker, target);
        }
        // la lame de glace gele ce qu'elle touche
        if (event.getSource().getDirectEntity() instanceof ServerPlayer attacker && attacker == event.getSource().getEntity() && iceBlade(attacker)) HieEntity.slash(attacker, event.getEntity());
        // le bec et les serres du phenix enflamment ce qu'ils touchent
        if (event.getSource().getDirectEntity() instanceof ServerPlayer attacker && attacker == event.getSource().getEntity() && PhoenixForm.is(attacker) && !disabled(attacker)) {
            event.getEntity().igniteForSeconds(3);
        }
        // un coup de poing ou d'arme d'un utilisateur des tenebres coupe les pouvoirs
        if (event.getEntity() instanceof ServerPlayer victim && event.getSource().getDirectEntity() instanceof ServerPlayer attacker
                && fruit(attacker) == Fruit.YAMI && !disabled(attacker)) {
            seal(victim, 100);
        }
        if (!(event.getEntity() instanceof ServerPlayer player) || !hasFruit(player)) return;
        float result = adjustDamage(player, event.getSource(), event.getAmount(), player.getRandom().nextFloat());
        if (result <= 0) {
            event.setCanceled(true);
            // le feu, le froid ou la foudre qui ne font rien a un Logia : ni bruit ni fumee a chaque fois
            if ((fruit(player).logia() || fruit(player) == Fruit.DRAGON || fruit(player) == Fruit.PTERO || fruit(player) == Fruit.SOLAR) && (event.getSource().is(DamageTypeTags.IS_FIRE)
                    || event.getSource().is(DamageTypeTags.IS_FREEZING)
                    || event.getSource().is(DamageTypeTags.IS_LIGHTNING))) return;
            // un mur traverse ou un coup dans le vide : le fantome ne bronche pas
            if (session(player).phantom) return;
            ServerLevel level = player.serverLevel();
            if (fruit(player).logia()) {
                passThrough(player);
                return;
            }
            if (fruit(player) == Fruit.BARA && isSlashing(event.getSource())) {
                // tranche pour de faux : coupe a la taille, a la tete ou au bras, puis tout se recolle
                split(player, player.getRandom().nextInt(3));
                level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1F, 1.2F);
            } else if (fruit(player) == Fruit.SOLAR) {
                // le coup s'arrete sur le dome dore
                level.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 4, player.getZ(), 14, 2.4, 2, 2.4, 0.05);
                level.playSound(null, player.blockPosition(), SoundEvents.SHIELD_BLOCK, SoundSource.PLAYERS, 1.2F, 1.2F);
            } else if (fruit(player) == Fruit.SUPA) {
                // la lame rebondit sur l'acier
                level.sendParticles(ParticleTypes.CRIT, player.getX(), player.getY() + 1, player.getZ(), 16, 0.3, 0.4, 0.3, 0.3);
                level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.35F, 1.9F);
            } else {
                level.sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 12, 0.4, 0.5, 0.4, 0.02);
            }
            if (fruit(player) != Fruit.SUPA && fruit(player) != Fruit.ZUSHI) {
                level.playSound(null, player.blockPosition(), SoundEvents.SLIME_BLOCK_BREAK, SoundSource.PLAYERS, 0.7F, 1.5F);
            }
        } else {
            event.setAmount(result);
        }
    }

    /** Le coup traverse l'element. */
    private static void passThrough(ServerPlayer player) {
        var particle = switch (fruit(player)) {
            case MERA -> ParticleTypes.FLAME;
            case HIE, YUKI -> ParticleTypes.SNOWFLAKE;
            case MAGU -> ParticleTypes.LAVA;
            case GORO -> ParticleTypes.ELECTRIC_SPARK;
            case SUNA -> new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK,
                    net.minecraft.world.level.block.Blocks.SAND.defaultBlockState());
            default -> ParticleTypes.END_ROD;
        };
        var sound = switch (fruit(player)) {
            case HIE -> SoundEvents.GLASS_BREAK;
            case GORO -> SoundEvents.TRIDENT_HIT;
            case PIKA -> SoundEvents.AMETHYST_BLOCK_BREAK;
            case SUNA -> SoundEvents.SAND_BREAK;
            case YUKI -> SoundEvents.SNOW_BREAK;
            default -> SoundEvents.FIRECHARGE_USE;
        };
        player.serverLevel().sendParticles(particle, player.getX(), player.getY() + 1, player.getZ(), 20, 0.3, 0.5, 0.3, 0.03);
        player.level().playSound(null, player.blockPosition(), sound, SoundSource.PLAYERS, 0.7F, 1.5F);
    }

    /** Montre la decoupe au joueur et a ceux qui le voient. */
    public static void split(ServerPlayer player, int cut) {
        if (player instanceof FakePlayer) return;
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new Net.Split(player.getId(), cut));
    }

    private static void onDeath(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !hasFruit(player)) return;
        if (!event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY) && (revive(player) || PhoenixForm.reborn(player))) {
            event.setCanceled(true);
            return;
        }
        SoruEntity.dismissAll(player);
        endSoul(player);
    }

    private static void onFall(LivingFallEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && hasFruit(player) && fruit(player) != Fruit.YAMI && !disabled(player)) {
            // Fujitora ne tombe jamais trop vite
            // et les fils rattrapent Doflamingo
            boolean caught = ZoanForm.transformed(player) || TitanForm.is(player) || fruit(player) == Fruit.LUNE || fruit(player) == Fruit.NEKO || fruit(player) == Fruit.ZUSHI || fruit(player) == Fruit.ITO || fruit(player) == Fruit.SUNA || session(player).wingTicks > 0;
            event.setDamageMultiplier(caught ? 0 : event.getDamageMultiplier() * 0.2F);
        }
    }

    // ---------------------------------------------------------------- Yomi Yomi : revenir, sortir de son corps, courir sur l'eau

    /** Une seconde vie : l'ame retrouve le corps, qui n'est plus qu'un squelette. */
    public static boolean revive(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        if (fruit(player) != Fruit.YOMI || disabled(player) || level.getGameTime() < player.getData(OnePieceMod.REVIVE_AT)) return false;
        player.setData(OnePieceMod.REVIVE_AT, level.getGameTime() + REVIVE_COOLDOWN);
        endSoul(player);
        player.setHealth(player.getMaxHealth());
        player.removeAllEffects();
        player.clearFire();
        player.setTicksFrozen(0);
        player.fallDistance = 0;
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 1));
        player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 80, 3));
        setSkeleton(player, true);
        YomiEntity.revival(player);
        level.playSound(null, player.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 0.8F, 1.3F);
        level.playSound(null, player.blockPosition(), SoundEvents.SKELETON_AMBIENT, SoundSource.PLAYERS, 1F, 1F);
        level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, player.getX(), player.getY() + 1, player.getZ(), 60, 0.5, 0.9, 0.5, 0.05);
        player.displayClientMessage(Component.translatable("onepiecemod.revived"), true);
        return true;
    }

    private static final net.minecraft.resources.ResourceLocation BONE_SPEED = OnePieceMod.id("bone_speed");

    public static void setSkeleton(ServerPlayer player, boolean skeleton) {
        boolean was = player.getData(OnePieceMod.SKELETON);
        player.setData(OnePieceMod.SKELETON, skeleton);
        // un squelette est leger
        if (skeleton) {
            modifier(player.getAttribute(Attributes.MOVEMENT_SPEED),
                    new AttributeModifier(BONE_SPEED, 0.2, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        } else remove(player.getAttribute(Attributes.MOVEMENT_SPEED), BONE_SPEED);
        if (was != skeleton) sync(player);
    }

    /** L'ame quitte le corps : on traverse les murs pour aller voir, le corps reste sans defense. */
    public static void startSoul(ServerPlayer player) {
        Session s = session(player);
        if (s.body != null) return;
        stopCar(player);
        stopFloat(player);
        player.stopRiding();
        Vec3 at = player.position();
        player.setData(OnePieceMod.SOUL_AWAY, at.x + " " + at.y + " " + at.z + " " + player.gameMode.getGameModeForPlayer().getName());
        s.body = YomiEntity.body(player);
        s.ghost = YomiEntity.ghost(player, at);
        s.soulTicks = SOUL_TIME;
        YomiEntity.burst(player, at.add(0, 1, 0));
        player.setGameMode(GameType.SPECTATOR);
        player.level().playSound(null, player.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.PLAYERS, 3F, 0.9F);
    }

    /** L'ame rentre dans son corps. */
    public static void endSoul(ServerPlayer player) {
        Session s = session(player);
        String away = player.getData(OnePieceMod.SOUL_AWAY);
        if (s.body != null) s.body.discard();
        if (s.ghost != null) s.ghost.discard();
        s.body = null;
        s.ghost = null;
        s.soulTicks = 0;
        if (away.isEmpty()) return;
        player.setData(OnePieceMod.SOUL_AWAY, "");
        String[] parts = away.split(" ");
        // quelqu'un d'autre a deja change le mode de jeu : on n'y touche pas
        if (player.gameMode.getGameModeForPlayer() != GameType.SPECTATOR) return;
        player.setCamera(player);
        player.setGameMode(GameType.byName(parts[3], GameType.SURVIVAL));
        // en creatif, le vol du spectateur resterait actif
        player.getAbilities().flying = false;
        player.onUpdateAbilities();
        player.teleportTo(Double.parseDouble(parts[0]), Double.parseDouble(parts[1]), Double.parseDouble(parts[2]));
        player.fallDistance = 0;
        YomiEntity.burst(player, player.position().add(0, 1, 0));
        player.level().playSound(null, player.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.PLAYERS, 2F, 1.6F);
    }

    private static void wander(ServerPlayer player, Session s) {
        if (s.body.isRemoved() || s.body.level() != player.level() || player.gameMode.getGameModeForPlayer() != GameType.SPECTATOR
                || --s.soulTicks <= 0) {
            endSoul(player);
            return;
        }
        Vec3 out = player.position().subtract(s.body.position());
        if (out.length() > SOUL_RANGE) {
            Vec3 edge = s.body.position().add(out.normalize().scale(SOUL_RANGE - 1));
            player.teleportTo(edge.x, edge.y, edge.z);
        }
        // l'ame voit les vivants a travers les murs
        if (player.tickCount % 10 == 0) {
            for (LivingEntity seen : player.level().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(16))) {
                if (seen != player) seen.addEffect(new MobEffectInstance(MobEffects.GLOWING, 40, 0, false, false), player);
            }
        }
        if (s.soulTicks % 100 == 0) {
            player.displayClientMessage(Component.translatable("onepiecemod.soul_time", s.soulTicks / 20), true);
        }
    }

    /**
     * Assez leger pour courir sur l'eau. Appele chez le joueur (c'est lui qui calcule son mouvement).
     * Renvoie vrai quand il est porte par la surface.
     */
    public static boolean runOnWater(Player player) {
        if (fruit(player) != Fruit.YOMI || !player.isSprinting() || player.isShiftKeyDown() || player.getAbilities().flying
                || player.isPassenger()) return false;
        BlockPos below = BlockPos.containing(player.getX(), player.getY() - 0.2, player.getZ());
        FluidState water = player.level().getFluidState(below);
        if (!water.is(FluidTags.WATER) || !player.level().getBlockState(below).getCollisionShape(player.level(), below).isEmpty()) return false;
        double surface = below.getY() + water.getHeight(player.level(), below);
        Vec3 speed = player.getDeltaMovement();
        if (player.getY() < surface - 0.45 || player.getY() > surface + 0.12 || speed.y > 0.05) return false;
        player.setPos(player.getX(), surface + 0.001, player.getZ());
        player.setDeltaMovement(speed.x, 0, speed.z);
        player.setOnGround(true);
        player.fallDistance = 0;
        return true;
    }

    /** Aokiji marche sur la mer : l'eau gele sous ses pieds. */
    public static void frostWalk(ServerPlayer player) {
        if (player.isInWater() || player.getAbilities().flying || player.isPassenger()) return;
        BlockPos feet = player.blockPosition();
        for (BlockPos pos : BlockPos.betweenClosed(feet.offset(-2, -2, -2), feet.offset(2, -1, 2))) {
            if (Math.abs(pos.getX() - feet.getX()) + Math.abs(pos.getZ() - feet.getZ()) <= 3) HieEntity.frost(player.level(), pos);
        }
    }

    // ---------------------------------------------------------------- Pika Pika : l'epee de lumiere

    public static final int SWORD_DURATION = 600;
    private static final net.minecraft.resources.ResourceLocation LIGHT_SPEED = OnePieceMod.id("light_speed"), ICE_REACH = OnePieceMod.id("ice_reach");
    private static final net.minecraft.resources.ResourceLocation LIGHT_EDGE = OnePieceMod.id("light_edge");
    private static final net.minecraft.resources.ResourceLocation LIGHT_REACH = OnePieceMod.id("light_reach");

    private static void stopRoom(ServerPlayer player) {
        Session s = session(player);
        if (s.room != null) s.room.discard();
        s.room = null;
    }

    /** Ama no Murakumo : une epee de lumiere dans la main. La relancer la fait disparaitre. */
    public static void toggleSword(ServerPlayer player) {
        Session s = session(player);
        if (s.swordTicks > 0) {
            stopSword(player);
            return;
        }
        s.swordTicks = SWORD_DURATION;
        modifier(player.getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(LIGHT_EDGE, 12, AttributeModifier.Operation.ADD_VALUE));
        modifier(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), new AttributeModifier(LIGHT_REACH, 2, AttributeModifier.Operation.ADD_VALUE));
        player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1.2F, 2F);
        sync(player);
    }

    public static void stopSword(ServerPlayer player) {
        Session s = session(player);
        if (s.swordTicks <= 0) return;
        s.swordTicks = 0;
        remove(player.getAttribute(Attributes.ATTACK_DAMAGE), LIGHT_EDGE);
        remove(player.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), LIGHT_REACH);
        player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_DEACTIVATE, SoundSource.PLAYERS, 1F, 2F);
        sync(player);
    }

    // ---------------------------------------------------------------- Bisu Bisu : soldats, armure, biscuits

    public static final int ARMOR_DURATION = 600;
    public static final float ARMOR_HEALTH = 40;
    private static final net.minecraft.resources.ResourceLocation BISCUIT_ARMOR = OnePieceMod.id("biscuit_armor");
    private static final net.minecraft.resources.ResourceLocation BISCUIT_TOUGH = OnePieceMod.id("biscuit_tough");
    private static final net.minecraft.resources.ResourceLocation BISCUIT_WEIGHT = OnePieceMod.id("biscuit_weight");
    private static final net.minecraft.resources.ResourceLocation BISCUIT_FIST = OnePieceMod.id("biscuit_fist");

    public static void dismissSoldiers(ServerPlayer player) {
        Session s = session(player);
        for (BiscuitGolem soldier : s.soldiers) if (!soldier.isRemoved()) soldier.crumble();
        s.soldiers.clear();
    }

    public static void startArmor(ServerPlayer player) {
        Session s = session(player);
        boolean worn = s.armorTicks > 0;
        s.armorTicks = ARMOR_DURATION;
        s.armorHealth = ARMOR_HEALTH;
        modifier(player.getAttribute(Attributes.ARMOR), new AttributeModifier(BISCUIT_ARMOR, 12, AttributeModifier.Operation.ADD_VALUE));
        modifier(player.getAttribute(Attributes.ARMOR_TOUGHNESS), new AttributeModifier(BISCUIT_TOUGH, 4, AttributeModifier.Operation.ADD_VALUE));
        modifier(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), new AttributeModifier(BISCUIT_WEIGHT, 0.6, AttributeModifier.Operation.ADD_VALUE));
        modifier(player.getAttribute(Attributes.ATTACK_DAMAGE), new AttributeModifier(BISCUIT_FIST, 7, AttributeModifier.Operation.ADD_VALUE));
        player.level().playSound(null, player.blockPosition(), SoundEvents.ROOTED_DIRT_PLACE, SoundSource.PLAYERS, 1.5F, 0.8F);
        if (!worn) sync(player);
    }

    public static void stopArmor(ServerPlayer player) {
        Session s = session(player);
        if (s.armorTicks <= 0) return;
        s.armorTicks = 0;
        remove(player.getAttribute(Attributes.ARMOR), BISCUIT_ARMOR);
        remove(player.getAttribute(Attributes.ARMOR_TOUGHNESS), BISCUIT_TOUGH);
        remove(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), BISCUIT_WEIGHT);
        remove(player.getAttribute(Attributes.ATTACK_DAMAGE), BISCUIT_FIST);
        player.serverLevel().sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(fruit(player) == Fruit.DORU ? Items.SMOOTH_QUARTZ : Items.COOKIE)),
                player.getX(), player.getY() + 1, player.getZ(), 40, 0.4, 0.6, 0.4, 0.1);
        player.level().playSound(null, player.blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, SoundSource.PLAYERS, 1.5F, 1F);
        sync(player);
    }

    /** Des biscuits qu'on peut manger. */
    public static void snack(ServerPlayer player) {
        player.getInventory().placeItemBackInInventory(new ItemStack(Items.COOKIE, 6));
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1.5F, 1.8F);
    }

    // ---------------------------------------------------------------- tick

    private static void onPlayerTick(PlayerTickEvent.Post event) {
        Player player = event.getEntity();
        // une ame laissee dehors (plantage, rechargement) retrouve son corps
        if (player instanceof ServerPlayer lost && !lost.getData(OnePieceMod.SOUL_AWAY).isEmpty() && session(lost).body == null) {
            endSoul(lost);
        }
        if (!hasFruit(player)) return;
        if (player instanceof ServerPlayer wanderer && session(wanderer).body != null) {
            // spectateur : ni noyade ni faiblesse, seulement le temps qui passe
            wander(wanderer, session(wanderer));
            return;
        }
        boolean off = disabled(player);
        if (off && player.isInWater() && !player.getAbilities().flying) {
            // l'utilisateur d'un fruit coule
            Vec3 v = player.getDeltaMovement();
            player.setDeltaMovement(v.x * 0.8, Math.min(v.y, 0) - 0.04, v.z * 0.8);
            player.setSwimming(false);
        }
        if (player.level().isClientSide) {
            if (ClientState.has(player.getId(), ClientState.FLOAT)) limitHeight(player);
            if (!off && player.isLocalPlayer()) runOnWater(player);
            return;
        }
        if (!(player instanceof ServerPlayer server)) return;
        Session s = session(server);
        // un homie reste pres de son maitre, meme apres une teleportation
        for (SoruEntity homie : s.homies) {
            if (!homie.isRemoved() && homie.level() == server.level() && homie.distanceToSqr(server) > 1024) homie.moveTo(server.position());
        }
        if (s.invulnerableTicks > 0) s.invulnerableTicks--;
        if (s.mochiBodyTicks > 0) s.mochiBodyTicks--;
        boolean sealed = s.sealedTicks > 0;
        if (sealed) s.sealedTicks--;
        if (s.spiderTicks > 0) s.spiderTicks--;
        if (off) {
            if (!sealed && server.tickCount % 10 == 0) {
                server.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 40, 0, false, false, true));
                server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1, false, false, true));
            }
            stopCar(server);
            stopFloat(server);
            stopWing(server);
            TitanForm.end(server);
            stopSpider(server);
            stopRock(server);
            stopArmor(server);
            stopSword(server);
            remove(server.getAttribute(Attributes.MOVEMENT_SPEED), LIGHT_SPEED);
        }
        if (s.floating) {
            if (++s.floatTicks == 4) {
                server.getAbilities().flying = true;
                server.onUpdateAbilities();
            }
            limitHeight(server);
        }
        if (s.rockTicks > 0) {
            if (s.rockTicks == ZushiEntity.ROCK_DURATION - 3) {
                server.getAbilities().flying = true;
                server.onUpdateAbilities();
            }
            if (--s.rockTicks == 0) {
                s.rockTicks = 1;
                stopRock(server);
                server.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 100, 0, false, false, true));
            }
        }
        if (!off && (fruit(server) == Fruit.MERA || fruit(server) == Fruit.MAGU) && server.getRemainingFireTicks() > 0) {
            server.clearFire();
        }
        // la lame de glace porte un bloc plus loin que la main
        if (fruit(server) == Fruit.HIE) {
            if (!off && iceBlade(server)) modifier(server.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), new AttributeModifier(ICE_REACH, 1, AttributeModifier.Operation.ADD_VALUE));
            else remove(server.getAttribute(Attributes.ENTITY_INTERACTION_RANGE), ICE_REACH);
        }
        if (!off && fruit(server) == Fruit.HIE) {
            server.setTicksFrozen(0);
            frostWalk(server);
        }
        if (fruit(server) == Fruit.YUKI) YukiEntity.playerTick(server, s, off);
        if (fruit(server) == Fruit.LUNE) LunaEntity.playerTick(server, s, off);
        if (fruit(server) == Fruit.NEKO) NekoForm.tick(server, s, off);
        if (fruit(server) == Fruit.GOMU) GumForm.tick(server, s, off);
        if (fruit(server) == Fruit.MORI) ForestForm.tick(server, s, off);
        if (ZoanForm.is(fruit(server))) ZoanForm.tick(server, s, off);
        if (fruit(server) == Fruit.HORO) HoroForm.tick(server, s, off);
        if (fruit(server) == Fruit.DOKU) PoisonForm.tick(server, s, off);
        if (fruit(server) == Fruit.SUBE) SlipForm.tick(server, s, off);
        if (!off && fruit(server) == Fruit.PIKA) {
            // vif comme la lumiere
            modifier(server.getAttribute(Attributes.MOVEMENT_SPEED),
                    new AttributeModifier(LIGHT_SPEED, 0.3, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
        if (s.swordTicks > 0 && --s.swordTicks == 0) {
            s.swordTicks = 1;
            stopSword(server);
        }
        if (fruit(server) == Fruit.YOMI) {
            if (server.getData(OnePieceMod.SKELETON)) {
                // pas de chair : le poison ne prend pas, et la legerete revient apres une reconnexion
                if (server.hasEffect(MobEffects.POISON)) server.removeEffect(MobEffects.POISON);
                if (server.tickCount % 20 == 0) setSkeleton(server, true);
            }
            if (server.isSprinting() && server.tickCount % 3 == 0
                    && server.level().getFluidState(BlockPos.containing(server.getX(), server.getY() - 0.2, server.getZ())).is(FluidTags.WATER)) {
                server.serverLevel().sendParticles(ParticleTypes.SPLASH, server.getX(), server.getY() + 0.1, server.getZ(), 12, 0.3, 0, 0.3, 0.1);
            }
        }
        if (s.armorTicks > 0) {
            // la pluie ramollit le biscuit
            if (fruit(server) == Fruit.BISU && server.tickCount % 10 == 0 && server.level().isRainingAt(server.blockPosition())) s.armorHealth -= 2;
            if (s.armorTicks == 1 || s.armorHealth <= 0) stopArmor(server);
            else s.armorTicks--;
        }
        if (s.swing != null && s.swing.isRemoved()) s.swing = null;
        // apres avoir lache le fil, on garde le droit d'etre en l'air jusqu'a l'atterrissage
        if (s.swing == null && s.airTicks > 0 && (--s.airTicks == 0 || server.onGround())) stopSwing(server);
        if (s.wingTicks > 0) {
            glide(server);
            if (--s.wingTicks == 0) {
                s.wingTicks = 1;
                stopWing(server);
                server.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 100, 0, false, false, true));
            }
        }
        if (fruit(server) == Fruit.JIKI) TitanForm.tick(server, s);
        if (!off && server.tickCount % 3 == 0 && fruit(server) == Fruit.JIKI) Magnet.collect(server);
    }

    /** Distance entre les pieds du joueur et le sol (16 au maximum). */
    public static double heightAboveGround(Player player) {
        for (double d = 0; d < 16; d += 0.25) {
            if (!player.level().noCollision(player, player.getBoundingBox().move(0, -d - 0.25, 0))) return d;
        }
        return 16;
    }

    /** Les pieds ne volent pas : on ne peut pas s'eloigner du sol. */
    private static void limitHeight(Player player) {
        double height = heightAboveGround(player);
        if (height > FLOAT_HEIGHT) {
            Vec3 v = player.getDeltaMovement();
            player.setDeltaMovement(v.x, Math.min(v.y, -0.2), v.z);
        }
    }

    // ---------------------------------------------------------------- voiture et flottaison

    private static final net.minecraft.resources.ResourceLocation CAR_SPEED = OnePieceMod.id("car_speed");
    private static final net.minecraft.resources.ResourceLocation CAR_STEP = OnePieceMod.id("car_step");
    private static final net.minecraft.resources.ResourceLocation FLOAT_FLIGHT = OnePieceMod.id("float_flight");

    public static void toggleCar(ServerPlayer player) {
        if (session(player).car) {
            stopCar(player);
            return;
        }
        stopFloat(player);
        session(player).car = true;
        modifier(player.getAttribute(Attributes.MOVEMENT_SPEED), new AttributeModifier(CAR_SPEED, 0.9, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        modifier(player.getAttribute(Attributes.STEP_HEIGHT), new AttributeModifier(CAR_STEP, 0.6, AttributeModifier.Operation.ADD_VALUE));
        sync(player);
    }

    public static void stopCar(ServerPlayer player) {
        Session s = session(player);
        if (!s.car) return;
        s.car = false;
        remove(player.getAttribute(Attributes.MOVEMENT_SPEED), CAR_SPEED);
        remove(player.getAttribute(Attributes.STEP_HEIGHT), CAR_STEP);
        sync(player);
    }

    public static void toggleFloat(ServerPlayer player) {
        if (session(player).floating) {
            stopFloat(player);
            return;
        }
        stopCar(player);
        Session s = session(player);
        s.floating = true;
        s.floatTicks = 0;
        modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(FLOAT_FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
        player.setDeltaMovement(player.getDeltaMovement().add(0, 0.5, 0));
        player.hurtMarked = true;
        sync(player);
    }

    public static void stopFloat(ServerPlayer player) {
        Session s = session(player);
        if (!s.floating) return;
        s.floating = false;
        remove(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), FLOAT_FLIGHT);
        if (!player.isCreative() && !player.isSpectator()) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
        sync(player);
    }

    static void modifier(AttributeInstance attribute, AttributeModifier modifier) {
        if (attribute != null) attribute.addOrUpdateTransientModifier(modifier);
    }

    static void remove(AttributeInstance attribute, net.minecraft.resources.ResourceLocation id) {
        if (attribute != null) attribute.removeModifier(id);
    }

    // ---------------------------------------------------------------- ailes de bras

    public static final int WING_DURATION = 600;
    private static final net.minecraft.resources.ResourceLocation ROCK_FLIGHT = OnePieceMod.id("rock_flight");

    private static final net.minecraft.resources.ResourceLocation SWING_FLIGHT = OnePieceMod.id("swing_flight");

    /** Le mouvement est calcule par le jeu du joueur ; le serveur l'autorise a rester en l'air. */
    public static void startSwing(ServerPlayer player) {
        Session s = session(player);
        if (s.swing != null) s.swing.discard();
        s.swing = ItoEntity.swing(player);
        s.airTicks = 100;
        modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(SWING_FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
    }

    public static void stopSwing(ServerPlayer player) {
        Session s = session(player);
        if (s.swing != null) s.swing.discard();
        s.swing = null;
        s.airTicks = 0;
        AttributeInstance flight = player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT);
        if (flight == null || !flight.hasModifier(SWING_FLIGHT)) return;
        flight.removeModifier(SWING_FLIGHT);
        if (!player.isCreative() && !player.isSpectator() && player.getAbilities().flying) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
    }

    public static void toggleRock(ServerPlayer player) {
        if (session(player).rockTicks > 0) {
            stopRock(player);
            return;
        }
        session(player).rockTicks = ZushiEntity.ROCK_DURATION;
        modifier(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), new AttributeModifier(ROCK_FLIGHT, 1, AttributeModifier.Operation.ADD_VALUE));
        player.setDeltaMovement(player.getDeltaMovement().add(0, 0.7, 0));
        player.hurtMarked = true;
        ZushiEntity.use(player, ZushiEntity.Kind.ROCK);
    }

    public static void stopRock(ServerPlayer player) {
        Session s = session(player);
        if (s.rockTicks <= 0) return;
        s.rockTicks = 0;
        remove(player.getAttribute(NeoForgeMod.CREATIVE_FLIGHT), ROCK_FLIGHT);
        if (!player.isCreative() && !player.isSpectator()) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
    }

    public static void toggleWing(ServerPlayer player) {
        if (session(player).wingTicks > 0) {
            stopWing(player);
            return;
        }
        stopCar(player);
        stopFloat(player);
        session(player).wingTicks = WING_DURATION;
        session(player).gliding = false;
        // le premier coup d'aile lance haut dans le ciel
        player.setDeltaMovement(player.getDeltaMovement().add(0, 1.25, 0));
        player.hurtMarked = true;
        sync(player);
    }

    public static void stopWing(ServerPlayer player) {
        Session s = session(player);
        if (s.wingTicks <= 0) return;
        s.wingTicks = 0;
        if (s.gliding) player.stopFallFlying();
        s.gliding = false;
        sync(player);
    }

    /**
     * Vol d'elytres sans elytres : le jeu coupe ce vol a chaque tick quand rien n'est porte sur le torse, on le
     * retablit juste apres. Il commence des que le joueur retombe et cesse quand il se pose.
     */
    public static void glide(ServerPlayer player) {
        Session s = session(player);
        if (player.onGround() || player.isInWater() || player.isPassenger() || player.getAbilities().flying) {
            // pose : il replie les ailes
            if (s.gliding) player.stopFallFlying();
            s.gliding = false;
            return;
        }
        if (!s.gliding && player.fallDistance < 0.6F) return;
        s.gliding = true;
        player.startFallFlying();
    }

    // ---------------------------------------------------------------- synchronisation

    private static int flags(ServerPlayer player) {
        Session s = session(player);
        boolean bones = fruit(player) == Fruit.YOMI && player.getData(OnePieceMod.SKELETON);
        return (s.swordTicks > 0 ? ClientState.LIGHT_SWORD : 0) | (s.armorTicks > 0 ? ClientState.BISCUIT : 0) | (bones ? ClientState.SKELETON : 0) | (s.phantom ? ClientState.GHOST : 0) | (fruit(player).ordinal() & 31) | (fruit(player).ordinal() >> 5 << ClientState.FRUIT_HIGH) | (s.car ? ClientState.CAR : 0) | (s.floating ? ClientState.FLOAT : 0)
                | (s.wingTicks > 0 ? ClientState.WING : 0)
                | (s.snowMeld ? ClientState.SNOW_MELD : 0) | (s.gearTicks > 0 ? s.gearMask << 13 : 0)
                | (s.moonCharge << ClientState.MOON_SHIFT) | (s.growTicks > 0 ? ClientState.MOON_GROW : 0) | (s.bloodTicks > 0 ? ClientState.MOON_BLOOD : 0)
                | (fruit(player) == Fruit.NEKO || fruit(player) == Fruit.JIKI || ZoanForm.is(fruit(player)) ? s.form << ClientState.FORM_SHIFT : 0)
                | (fruit(player) == Fruit.DOKU && s.venomTicks > 0 ? (s.venomTicks > 10 ? 1 : 2) << ClientState.FORM_SHIFT : 0)
                | (fruit(player) == Fruit.GOMU ? (s.gumFlags & 63) << ClientState.GUM_SHIFT | (s.gumFlags >> 6 & 3) << ClientState.FORM_SHIFT | ((s.gumFlags & 256) != 0 ? ClientState.SNAKE : 0) : 0);
    }

    public static void sync(ServerPlayer player) {
        if (player instanceof FakePlayer) return;
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new Net.State(player.getId(), flags(player)));
        Skills.send(player);
    }

    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) sync(player);
    }

    private static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            // les blocs sont rendus avant la sauvegarde
            SoruEntity.dismissAll(player);
            stopCar(player);
            stopFloat(player);
            stopWing(player);
            TitanForm.end(player);
            stopSwing(player);
            endSoul(player);
            stopArmor(player);
            dismissSoldiers(player);
            stopSword(player);
            stopRoom(player);
            YukiEntity.cleanup(player);
            LunaEntity.cleanup(player, Fruit.LUNE);
            ZoanForm.cleanup(player);
            HoroForm.cleanup(player);
            ShowEntity.clear(player);
            VenomEntity.dismiss(player);
            EarthForm.cleanup(player);
            ForestForm.cleanup(player);
            SESSIONS.remove(player.getUUID());
        }
    }

    private static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            SESSIONS.remove(player.getUUID());
            sync(player);
        }
    }

    private static void onDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            SoruEntity.dismissAll(player);
            sync(player);
        }
    }

    private static void onStartTracking(PlayerEvent.StartTracking event) {
        if (event.getTarget() instanceof ServerPlayer target && event.getEntity() instanceof ServerPlayer watcher) {
            PacketDistributor.sendToPlayer(watcher, new Net.State(target.getId(), flags(target)));
        }
    }

    // ---------------------------------------------------------------- commande /fruit

    private static void onCommands(RegisterCommandsEvent event) {
        var give = Commands.literal("donner");
        for (Fruit fruit : Fruit.values()) {
            if (fruit != Fruit.NONE) give.then(Commands.literal(fruit.key).executes(context -> command(context, fruit)));
        }
        event.getDispatcher().register(Commands.literal("fruit").requires(source -> source.hasPermission(2))
                .then(give)
                .then(Commands.literal("retirer").executes(context -> command(context, Fruit.NONE)))
                .then(Commands.literal("libre").executes(context -> FreeRule.flip(context.getSource()))
                        .then(Commands.literal("on").executes(context -> FreeRule.command(context.getSource(), true)))
                        .then(Commands.literal("off").executes(context -> FreeRule.command(context.getSource(), false)))));
    }

    private static int command(CommandContext<CommandSourceStack> context, Fruit fruit) throws CommandSyntaxException {
        setFruit(context.getSource().getPlayerOrException(), fruit);
        context.getSource().sendSuccess(() -> Component.translatable(fruit == Fruit.NONE ? "onepiecemod.fruit.removed" : "onepiecemod.fruit.given"), false);
        return 1;
    }

    private Powers() {}
}
