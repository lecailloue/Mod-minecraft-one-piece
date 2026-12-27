package net.lecailloue.onepiece;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.Comparator;
import java.util.List;

/** Lancement des techniques (cote serveur). */
public final class Moves {

    /** La touche d'une technique chargee est relachee. */
    public static void release(ServerPlayer player) {
        Powers.Session session = Powers.session(player);
        if (session.meteor != null) session.meteor.launch();
        session.meteor = null;
        if (session.swing != null) session.swing.discard();
        session.swing = null;
    }

    public static boolean use(ServerPlayer player, Move move) {
        // sorti de son corps, on est spectateur : seule la technique de l'ame marche, pour rentrer
        if (move == Move.SOUL && Powers.session(player).body != null) {
            Powers.endSoul(player);
            return true;
        }
        if (Powers.fruit(player) != move.fruit || !player.isAlive() || player.isSpectator()) return false;
        if (Powers.disabled(player)) {
            player.displayClientMessage(Component.translatable(Powers.session(player).sealedTicks > 0 ? "onepiecemod.sealed" : "onepiecemod.disabled"), true);
            return false;
        }
        // les techniques se debloquent dans l'arbre de competences
        if (!Skills.has(player, move)) {
            player.displayClientMessage(Component.translatable("onepiecemod.skill.locked"), true);
            return false;
        }
        Powers.Session session = Powers.session(player);
        long now = player.serverLevel().getGameTime();
        // relancer la cage la fait disparaitre
        if (move == Move.BIRDCAGE && session.cage != null && !session.cage.isRemoved()) {
            session.cage.discard();
            session.cage = null;
            return true;
        }
        // l'arche deja la : on monte a bord ou on redescend ; accroupi, on la renvoie
        if (move == Move.MAXIM && session.ark != null && !session.ark.isRemoved()) {
            MaximMoves.board(player, session.ark);
            return true;
        }
        // une technique maintenue (catapulte, scie, claque) se relance ou s'arrete en la rappuyant
        if (move.fruit == Fruit.GOMU && GumForm.release(player, move)) return true;
        if (move.fruit == Fruit.TSUCHI && EarthForm.release(player, move)) return true;
        if (move.fruit == Fruit.MORI && ForestForm.release(player, move)) return true;
        // le Titan deja la : il se disloque
        if (move == Move.ROTTEN && TitanForm.is(player)) {
            TitanForm.end(player);
            return true;
        }
        // le geant de poison deja la : il charge
        if (move == Move.POISONGIANT && VenomEntity.charge(player)) return true;
        if (move.fruit == Fruit.HORO) {
            if (HoroForm.release(player, move)) return true;
            // un fantome ne fait de mal a personne
            String refusal = HoroForm.refusal(player, move);
            if (refusal != null) {
                player.displayClientMessage(Component.translatable(refusal), true);
                return false;
            }
        }
        if (now < session.readyAt[move.ordinal()]) return false;

        ServerLevel level = player.serverLevel();
        // fruits libres : la forme que demande cette technique se prend toute seule, puis la technique part
        boolean free = FreeRule.on(player);
        Move missing = free ? FreeRule.missing(player, move) : null;
        if (missing != null) return FreeRule.after(player, missing, move);
        // une attaque lancee sur l'arche la charge
        if (move.fruit == Fruit.GORO && move != Move.MAXIM && session.ark != null && !session.ark.isRemoved()
                && session.ark.fedBy(player)) {
            session.ark.feed(move);
            int wait = Skills.cooldown(player, move);
            session.readyAt[move.ordinal()] = now + wait;
            if (!(player instanceof FakePlayer)) PacketDistributor.sendToPlayer(player, new Net.Cooldown(move.ordinal(), wait));
            return true;
        }
        // les bras de Robin ne poussent que sur une cible en vue
        LivingEntity target = null;
        if (move == Move.DOS || move == Move.CLUTCH || move == Move.SLAP || move == Move.GIGANTE || move == Move.KUROUZU
                || move == Move.PARASITE || move == Move.ICE_TIME || move == Move.LIGHT_KICK || move == Move.RAIUN
                || move == Move.RAIRYU || move == Move.EARTHCRUSH || move == Move.EARTHCLAP || move == Move.EARTHMAX
                || move == Move.FORESTROOTS || move == Move.FORESTBIND || move == Move.FORESTOAKS || move == Move.FORESTSKY
                || move == Move.FORESTVINE || move == Move.FORESTSEED || move == Move.POISONHYDRA || move == Move.WAXLOCK
                || move == Move.SLIPHANDS || move == Move.SLIPPUCK || move == Move.HOROSHOT || move == Move.HOROBIG
                || move == Move.GUMHUNT && session.gear == 2 || move == Move.PHOENIXCHAINS) {
            target = aimedTarget(player, move.fruit == Fruit.GORO || move == Move.FORESTSKY || move == Move.GUMHUNT ? 40 : 24);
            if (target == null) {
                player.displayClientMessage(Component.translatable("onepiecemod.no_target"), true);
                return false;
            }
        }
        // Big Mom donne une ame au bloc qu'elle regarde
        BlockHitResult block = null;
        if (move.fruit == Fruit.SORU && move != Move.RECALL) {
            block = SoruEntity.aimedBlock(player);
            if (block == null) {
                player.displayClientMessage(Component.translatable("onepiecemod.no_block"), true);
                return false;
            }
        }
        // Lune : sauf la fissure, tout se fait de nuit ; les coups d'epee demandent l'epee en main ; la lune rouge, la lune pleine
        if (move.fruit == Fruit.LUNE) {
            String refusal = session.bloodTicks > 0 ? "onepiecemod.moon.busy" : free ? null
                    : move != Move.MOONRIFT && !LunaEntity.isNight(level) ? "onepiecemod.moon.day"
                    : LunaEntity.needsSword(move) && !LunaEntity.holding(player) ? "onepiecemod.moon.nosword"
                    : move == Move.BLOODMOON && session.moonCharge < LunaEntity.FULL ? "onepiecemod.moon.notfull" : null;
            if (refusal != null) {
                player.displayClientMessage(Component.translatable(refusal), true);
                return false;
            }
        }
        // Caoutchouc : une technique a la fois, la seconde forme se merite
        if (move.fruit == Fruit.GOMU) {
            String refusal = GumForm.refusal(player, move);
            if (refusal != null) {
                player.displayClientMessage(Component.translatable(refusal), true);
                return false;
            }
        }
        // Leopard : les techniques de corps a corps demandent une forme de bete
        if (move.fruit == Fruit.NEKO) {
            String refusal = NekoForm.refusal(player, move);
            if (refusal != null) {
                player.displayClientMessage(Component.translatable(refusal), true);
                return false;
            }
        }
        // attaquer fait reprendre forme a celle qui fondait dans la neige
        if (move != Move.SNOWSTEP && session.snowMeld) YukiEntity.unmeld(player);
        // bouger pour attaquer met fin au corps d'acier
        if (move != Move.SPIDER) Powers.stopSpider(player);
        switch (move) {
            case HO -> PartEntity.spawn(player, PartEntity.Kind.PUNCH, PartEntity.Limb.RIGHT_ARM);
            case CRAWL -> PartEntity.spawn(player, PartEntity.Kind.CRAWL, PartEntity.Limb.LEFT_ARM);
            case SENBEI -> {
                PartEntity.spawn(player, PartEntity.Kind.SENBEI, PartEntity.Limb.RIGHT_LEG);
                PartEntity.spawn(player, PartEntity.Kind.SENBEI, PartEntity.Limb.LEFT_LEG);
            }
            case FESTIVAL -> {
                PartEntity.Limb[] limbs = PartEntity.Limb.values();
                for (int i = 0; i < limbs.length; i++) {
                    PartEntity part = PartEntity.spawn(player, PartEntity.Kind.FESTIVAL, limbs[i]);
                    part.setOrbit(i, limbs.length);
                }
            }
            case CIRCUS -> PartEntity.spawn(player, PartEntity.Kind.CIRCUS, PartEntity.Limb.RIGHT_ARM);
            case DISARM -> PartEntity.spawn(player, PartEntity.Kind.DISARM, PartEntity.Limb.LEFT_ARM);
            case CAR -> Powers.toggleCar(player);
            case FLOAT -> Powers.toggleFloat(player);
            case DODGE -> dodge(player);
            case DOS -> HanaEntity.onTarget(player, HanaEntity.Kind.GRAB, target);
            case CLUTCH -> HanaEntity.onTarget(player, HanaEntity.Kind.CLUTCH, target);
            case SLAP -> HanaEntity.onTarget(player, HanaEntity.Kind.SLAP, target);
            case CIEN -> HanaEntity.field(player);
            case GIGANTE -> HanaEntity.giant(player, target);
            case WING -> Powers.toggleWing(player);
            case OJOS -> {
                // des yeux eclosent partout : tous les etres vivants proches sont reperes
                for (LivingEntity seen : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(32))) {
                    if (seen != player) seen.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0, false, false), player);
                }
            }
            case REPEL -> JikiEntity.repel(player);
            case ATTRACT -> JikiEntity.attract(player);
            case PISTOLS -> JikiEntity.pistols(player);
            case GIBSON -> JikiEntity.gibson(player);
            case CORNA -> JikiEntity.bull(player);
            case ROTTEN -> { if (!TitanForm.start(player)) return false; }
            case TITANSTRIKE, TITANWAVE -> { if (!TitanForm.use(player, move)) return false; }
            case DAMNED -> JikiEntity.beam(player);
            case SPAR_CLAW -> SupaEntity.use(player, SupaEntity.Kind.CLAW);
            case ATOMIC_SPAR -> SupaEntity.use(player, SupaEntity.Kind.SPAR);
            case SPIRAL_HOLLOW -> SupaEntity.use(player, SupaEntity.Kind.SPIRAL);
            case ATOMIC_SPURT -> SupaEntity.use(player, SupaEntity.Kind.SPURT);
            case DAISY -> SupaEntity.use(player, SupaEntity.Kind.DAISY);
            case SPIDER -> Powers.startSpider(player);
            case PROMETHEUS -> SoruEntity.infuse(player, SoruEntity.Soul.PROMETHEUS, block);
            case ZEUS -> SoruEntity.infuse(player, SoruEntity.Soul.ZEUS, block);
            case NAPOLEON -> SoruEntity.infuse(player, SoruEntity.Soul.NAPOLEON, block);
            case GUARDIAN -> SoruEntity.infuse(player, SoruEntity.Soul.GUARDIAN, block);
            case RECALL -> SoruEntity.dismissAll(player);
            case JIGOKU -> ZushiEntity.use(player, ZushiEntity.Kind.CRUSH);
            case MOKO -> ZushiEntity.use(player, ZushiEntity.Kind.TIGER);
            case LIFT -> ZushiEntity.use(player, ZushiEntity.Kind.LIFT);
            case METEOR -> ZushiEntity.use(player, ZushiEntity.Kind.METEOR);
            case ROCK -> Powers.toggleRock(player);
            case GIANT -> ZushiEntity.use(player, ZushiEntity.Kind.GIANT);
            case KUROUZU -> YamiEntity.vortex(player, target);
            case BLACK_HOLE -> YamiEntity.hole(player);
            case LIBERATION -> YamiEntity.liberation(player);
            case ABSORB -> YamiEntity.shield(player);
            case DARK_FIST -> YamiEntity.fist(player);
            case KAISHIN -> GuraEntity.use(player, GuraEntity.Kind.SHOCK);
            case FISSURE -> GuraEntity.use(player, GuraEntity.Kind.FISSURE);
            case QUAKE -> GuraEntity.use(player, GuraEntity.Kind.QUAKE);
            case TILT -> GuraEntity.use(player, GuraEntity.Kind.TILT);
            case BUBBLE -> GuraEntity.use(player, GuraEntity.Kind.BUBBLE);
            case TAMAITO -> ItoEntity.bullets(player);
            case GOSHIKI -> ItoEntity.claw(player);
            case OVERHEAT -> ItoEntity.whip(player);
            case PARASITE -> ItoEntity.parasite(player, target);
            case BIRDCAGE -> session.cage = ItoEntity.cage(player);
            case SEW -> ItoEntity.sew(player);
            case SWING -> Powers.startSwing(player);
            case HITODAMA -> YomiEntity.hitodama(player);
            case SLASH -> YomiEntity.slash(player);
            case LULLABY -> YomiEntity.lullaby(player);
            case PARADE -> YomiEntity.parade(player);
            case SOUL -> Powers.startSoul(player);
            case SOLDIER -> { if (!BiscuitGolem.summon(player, false)) return false; }
            case ARMY -> { if (!BiscuitGolem.summon(player, true)) return false; }
            case ARMOR -> BiscuitGear.equip(player);
            case PRETZEL -> BisuEntity.pretzel(player);
            case DISCS -> BisuEntity.discs(player);
            case SNACK -> Powers.snack(player);
            case HIGAN -> MeraEntity.higan(player);
            case HIKEN -> MeraEntity.hiken(player);
            case HOTARUBI -> MeraEntity.hotarubi(player);
            case HIBASHIRA -> MeraEntity.hibashira(player);
            case ENTEI -> MeraEntity.entei(player);
            case PARTISAN -> HieEntity.partisan(player);
            case PHEASANT -> HieEntity.pheasant(player);
            case ICE_TIME -> HieEntity.iceTime(player, target);
            case ICE_AGE -> HieEntity.iceAge(player);
            case DAIFUNKA -> MaguEntity.daifunka(player);
            case MEIGO -> MaguEntity.meigo(player);
            case INUGAMI -> MaguEntity.inugami(player);
            case RYUSEI -> MaguEntity.ryusei(player);
            case KARI -> { if (!GoroEntity.kari(player)) return false; }
            case RAIKYU -> GoroEntity.raikyu(player);
            case HODEN -> GoroEntity.hoden(player);
            case RAIUN -> GoroEntity.raiun(player, target);
            case RAIRYU -> GoroEntity.rairyu(player, target);
            case RAIGO -> GoroEntity.raigo(player);
            case MAMARAGAN -> GoroEntity.mamaragan(player);
            case MAXIM -> session.ark = MaximEntity.summon(player);
            case LASER -> PikaEntity.laser(player);
            case YATA -> PikaEntity.yata(player);
            case LIGHT_KICK -> PikaEntity.kick(player, target);
            case YASAKANI -> PikaEntity.yasakani(player);
            case MURAKUMO -> Powers.toggleSword(player);
            case ROOM -> OpeEntity.room(player);
            // sans Room ou sans cible, rien ne se passe et rien n'est a recharger
            case SHAMBLES -> { if (!OpeEntity.shambles(player)) return false; }
            case TAKT -> { if (!OpeEntity.takt(player)) return false; }
            case AMPUTATE -> { if (!OpeEntity.amputate(player)) return false; }
            case MES -> { if (!OpeEntity.mes(player)) return false; }
            case GAMMA_KNIFE -> { if (!OpeEntity.gammaKnife(player)) return false; }
            case SPADA -> SunaEntity.spada(player);
            case SABLES -> SunaEntity.sables(player);
            case GIRASOLE -> SunaEntity.girasole(player);
            case GRANDE_ESPADA -> SunaEntity.grandeEspada(player);
            case GROUND_DEATH -> SunaEntity.drain(player);
            case SNOWBALLS -> YukiEntity.snowballs(player);
            case SNOWSTEP -> { if (!YukiEntity.step(player)) return false; }
            case SNOWQUAKE -> YukiEntity.shake(player);
            case SNOWFIELD -> YukiEntity.field(player);
            case SNOWMEN -> { if (!SnowSoldier.summon(player, player.isShiftKeyDown())) return false; }
            case SNOWGEAR -> { if (!YukiEntity.gear(player)) return false; }
            case BLIZZARD -> YukiEntity.mini(player);
            case WHITEOUT -> YukiEntity.big(player);
            case MOONRIFT -> LunaEntity.rift(player);
            case MOONSLASH -> LunaEntity.slash(player);
            case MOONGROW -> LunaEntity.grow(player);
            case MOONPIERCE -> { if (!LunaEntity.pierce(player)) return false; }
            case MOONBLADES -> LunaEntity.blades(player);
            case MOONDASH -> LunaEntity.dash3(player);
            case MOONFALL -> LunaEntity.fall(player);
            case BLOODMOON -> LunaEntity.blood(player);
            case GUMPISTOL, GUMROCKET, GUMGATLING, GUMWHIP, GUMTORNADO, GUMGEAR, GUMCATAPULT, GUMRAM, GUMSAW, GUMCLAP, GUMGIANT -> GumForm.start(player, move);
            case GUMSNAKE, GUMLUNGE, GUMBROKEN, GUMFLURRY, GUMSIDES, GUMBLINK, GUMLEAP, GUMRICOCHET -> { if (!SnakeForm.use(player, move, target)) return false; }
            case GUMGEAR3, GUMVOLLEY, GUMCANNON, GUMSTOMP, GUMHUNT, GUMSWEEP, GUMBALLOON -> { if (!GearForm.use(player, move, target)) return false; }
            case EARTHROCK, EARTHWAVE, EARTHCRUSH, EARTHCLAP, EARTHARENA, EARTHLAND, EARTHMAX -> { if (!EarthForm.use(player, move, target)) return false; }
            case FORESTROOTS, FORESTBIND, FORESTTREE, FORESTOAKS, FORESTSKY, FORESTVINE, FORESTLEAVES, FORESTSEED, FORESTGROVE -> { if (!ForestForm.use(player, move, target)) return false; }
            case NEKOHYBRID -> NekoForm.toggle(player, NekoForm.HYBRID);
            case NEKOBEAST -> NekoForm.toggle(player, NekoForm.BEAST);
            case NEKOAWAKE -> NekoForm.toggle(player, NekoForm.AWAKE);
            case NEKOBITE, NEKOBACHI, NEKOOUREN, NEKOKAMISORI, NEKOHYOUBI, NEKOTAIL, NEKOGAICHOU, NEKOTEKKAI, NEKOMADARA,
                    NEKOROKUOGAN, NEKOFLUID, NEKOSAIDAI -> NekoForm.use(player, move);
            case KITSUNEFORM -> ZoanForm.toggle(player);
            case PHOENIXFORM, PHOENIXFEATHERS, PHOENIXDIVE, PHOENIXCHAINS, PHOENIXTWISTER, PHOENIXLIFE, PHOENIXREBIRTH -> { if (!PhoenixForm.use(player, move, target)) return false; }
            case SOLARFORM, SOLARPALM, SOLARPUNCH, SOLARWAVE, SOLARGUARD -> { if (!SolarForm.use(player, move)) return false; }
            case JURAFORM, JURABITE, JURATAIL, JURACHARGE, JURAROAR, JURACLAW, JURAQUAKE, JURACAGE, JURAPACK, JURAMETEOR -> { if (!JuraForm.use(player, move)) return false; }
            case PTEROFORM, PTEROBREATH, PTERODIVE, PTEROBLADES, PTEROGRAB, PTEROEMBERS, PTEROTWISTER, PTEROFLOCK, PTEROVOLCANO -> { if (!PteroForm.use(player, move)) return false; }
            case DRAGONFORM, DRAGONBREATH, DRAGONDIVE, DRAGONSTORM -> { if (!DragonForm.use(player, move)) return false; }
            case POISONSHOT, POISONCLOUD, POISONPOOL, POISONSKIN, POISONHYDRA, POISONGIANT -> { if (!PoisonForm.use(player, move, target)) return false; }
            case HOROSHOT, HOROTRIO, HOROBIG, HOROGIANT, HOROGHOST -> { if (!HoroForm.use(player, move, target)) return false; }
            case WAXSHOT, WAXLOCK, WAXWALL, WAXTWINS, WAXARMOR, WAXCAKE -> { if (!WaxForm.use(player, move, target)) return false; }
            case SLIPDASH, SLIPSPIN, SLIPHANDS, SLIPFLOOR, SLIPSKIN, SLIPPUCK -> { if (!SlipForm.use(player, move, target)) return false; }
            case TSUKI -> MochiEntity.tsuki(player);
            case YAKI -> MochiEntity.yaki(player);
            case KAKU -> MochiEntity.kaku(player);
            case YANAGI -> MochiEntity.yanagi(player);
            case NAGARE -> MochiEntity.nagare(player);
            case DONUTS -> MochiEntity.donuts(player);
            case ZANGIRI -> {
                session.invulnerableTicks = 18;
                MochiEntity.zangiri(player);
            }
            case BODY -> {
                session.mochiBodyTicks = MochiEntity.BODY_TIME;
                MochiEntity.body(player);
                level.sendParticles(ParticleTypes.ITEM_SNOWBALL, player.getX(), player.getY() + 1, player.getZ(), 40, 0.5, 0.8, 0.5, 0.05);
            }
        }
        // chaque technique remplit un peu la lune ; la lune rouge la vide
        if (move.fruit == Fruit.LUNE) {
            session.moonCharge = move == Move.BLOODMOON ? 0 : Math.min(LunaEntity.FULL, session.moonCharge + 1);
            Powers.sync(player);
        }
        if (move.fruit != Fruit.GURA && move.fruit != Fruit.ITO && move.fruit != Fruit.OPE && move.fruit != Fruit.LUNE && move.fruit != Fruit.NEKO && move.fruit != Fruit.GOMU && move.fruit != Fruit.TSUCHI && move.fruit != Fruit.MORI && !ZoanForm.is(move.fruit) && move.fruit != Fruit.DOKU && move.fruit != Fruit.DORU && move.fruit != Fruit.SUBE && move.fruit != Fruit.HORO && !move.fruit.logia()) {
            level.playSound(null, player.blockPosition(), SoundEvents.SLIME_BLOCK_PLACE, SoundSource.PLAYERS, 0.8F, 1.3F);
        }
        int wait = GearForm.wait(player, move);
        session.readyAt[move.ordinal()] = now + wait;
        session.lastMove = move;
        session.lastMoveAt = now;
        if (!(player instanceof FakePlayer)) PacketDistributor.sendToPlayer(player, new Net.Cooldown(move.ordinal(), wait));
        return true;
    }

    /** Le corps se separe : petit bond sur le cote et une demi-seconde d'invulnerabilite. */
    private static void dodge(ServerPlayer player) {
        Vec3 look = Vec3.directionFromRotation(0, player.getYRot());
        // vers la ou le joueur regarde s'il s'accroupit, sinon en arriere
        Vec3 way = player.isShiftKeyDown() ? look : look.scale(-1);
        player.setDeltaMovement(way.x * 1.2, 0.35, way.z * 1.2);
        player.hurtMarked = true;
        Powers.session(player).invulnerableTicks = 12;
        player.serverLevel().sendParticles(ParticleTypes.POOF, player.getX(), player.getY() + 1, player.getZ(), 25, 0.5, 0.7, 0.5, 0.05);
    }

    /** Peut-on blesser cette cible ? */
    public static boolean canHit(Player owner, LivingEntity target) {
        if (target == owner || !target.isAlive() || target instanceof ArmorStand) return false;
        if (target instanceof OwnableEntity pet && owner.getUUID().equals(pet.getOwnerUUID())) return false;
        if (target instanceof Player other) return !other.isCreative() && !other.isSpectator() && owner.canHarmPlayer(other);
        return !owner.isAlliedTo(target);
    }

    /** La cible la plus proche du viseur, ou null. */
    public static LivingEntity aimedTarget(Player owner, double range) {
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle();
        List<LivingEntity> list = owner.level().getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(range), target -> {
            if (!canHit(owner, target) || !owner.hasLineOfSight(target)) return false;
            Vec3 to = target.getBoundingBox().getCenter().subtract(eye);
            return to.length() <= range && to.normalize().dot(look) > 0.9;
        });
        return list.stream().min(Comparator.comparingDouble(t -> 1 - t.getBoundingBox().getCenter().subtract(eye).normalize().dot(look))).orElse(null);
    }

    private Moves() {}
}
