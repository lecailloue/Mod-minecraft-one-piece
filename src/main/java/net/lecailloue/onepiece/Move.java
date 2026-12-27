package net.lecailloue.onepiece;

import java.util.Arrays;
import java.util.List;

/** Les techniques des fruits. L'ordre sert d'identifiant reseau. */
public enum Move {
    HO(Fruit.BARA, "ho", 30),
    CRAWL(Fruit.BARA, "crawl", 100),
    SENBEI(Fruit.BARA, "senbei", 80),
    FESTIVAL(Fruit.BARA, "festival", 240),
    CIRCUS(Fruit.BARA, "circus", 200),
    CAR(Fruit.BARA, "car", 20),
    DODGE(Fruit.BARA, "dodge", 50),
    DISARM(Fruit.BARA, "disarm", 160),
    FLOAT(Fruit.BARA, "float", 20),

    TSUKI(Fruit.MOCHI, "tsuki", 40),
    YAKI(Fruit.MOCHI, "yaki", 100),
    KAKU(Fruit.MOCHI, "kaku", 90),
    YANAGI(Fruit.MOCHI, "yanagi", 160),
    NAGARE(Fruit.MOCHI, "nagare", 200),
    DONUTS(Fruit.MOCHI, "donuts", 260),
    ZANGIRI(Fruit.MOCHI, "zangiri", 240),
    BODY(Fruit.MOCHI, "body", 400),

    DOS(Fruit.HANA, "dos", 80),
    CLUTCH(Fruit.HANA, "clutch", 200),
    SLAP(Fruit.HANA, "slap", 100),
    CIEN(Fruit.HANA, "cien", 240),
    GIGANTE(Fruit.HANA, "gigante", 300),
    WING(Fruit.HANA, "wing", 300),
    OJOS(Fruit.HANA, "ojos", 200),

    REPEL(Fruit.JIKI, "repel", 100),
    ATTRACT(Fruit.JIKI, "attract", 100),
    PISTOLS(Fruit.JIKI, "pistols", 80),
    GIBSON(Fruit.JIKI, "gibson", 160),
    CORNA(Fruit.JIKI, "corna", 200),
    ROTTEN(Fruit.JIKI, "rotten", 1100),
    DAMNED(Fruit.JIKI, "damned", 500),

    KUROUZU(Fruit.YAMI, "kurouzu", 160),
    BLACK_HOLE(Fruit.YAMI, "blackhole", 400),
    LIBERATION(Fruit.YAMI, "liberation", 240),
    ABSORB(Fruit.YAMI, "absorb", 240),
    DARK_FIST(Fruit.YAMI, "darkfist", 60),

    SPAR_CLAW(Fruit.SUPA, "sparclaw", 30),
    ATOMIC_SPAR(Fruit.SUPA, "atomicspar", 120),
    SPIRAL_HOLLOW(Fruit.SUPA, "spiralhollow", 160),
    ATOMIC_SPURT(Fruit.SUPA, "atomicspurt", 120),
    DAISY(Fruit.SUPA, "daisy", 300),
    SPIDER(Fruit.SUPA, "spider", 240),

    JIGOKU(Fruit.ZUSHI, "jigoku", 200),
    MOKO(Fruit.ZUSHI, "moko", 120),
    LIFT(Fruit.ZUSHI, "lift", 240),
    METEOR(Fruit.ZUSHI, "meteor", 600),
    ROCK(Fruit.ZUSHI, "rock", 100),
    GIANT(Fruit.ZUSHI, "giant", 800),

    PROMETHEUS(Fruit.SORU, "prometheus", 100),
    ZEUS(Fruit.SORU, "zeus", 100),
    NAPOLEON(Fruit.SORU, "napoleon", 100),
    GUARDIAN(Fruit.SORU, "guardian", 100),
    RECALL(Fruit.SORU, "recall", 20),

    KAISHIN(Fruit.GURA, "kaishin", 80),
    FISSURE(Fruit.GURA, "fissure", 200),
    QUAKE(Fruit.GURA, "quake", 400),
    TILT(Fruit.GURA, "tilt", 500),
    BUBBLE(Fruit.GURA, "bubble", 240),

    TAMAITO(Fruit.ITO, "tamaito", 40),
    GOSHIKI(Fruit.ITO, "goshiki", 80),
    OVERHEAT(Fruit.ITO, "overheat", 160),
    PARASITE(Fruit.ITO, "parasite", 300),
    BIRDCAGE(Fruit.ITO, "birdcage", 900),
    SEW(Fruit.ITO, "sew", 500),
    SWING(Fruit.ITO, "swing", 4),

    HITODAMA(Fruit.YOMI, "hitodama", 60),
    SLASH(Fruit.YOMI, "slash", 100),
    LULLABY(Fruit.YOMI, "lullaby", 400),
    PARADE(Fruit.YOMI, "parade", 700),
    SOUL(Fruit.YOMI, "soul", 400),

    SOLDIER(Fruit.BISU, "soldier", 600),
    ARMY(Fruit.BISU, "army", 1200),
    ARMOR(Fruit.BISU, "armor", 500),
    PRETZEL(Fruit.BISU, "pretzel", 120),
    DISCS(Fruit.BISU, "discs", 50),
    SNACK(Fruit.BISU, "snack", 1200),

    HIGAN(Fruit.MERA, "higan", 50),
    HIKEN(Fruit.MERA, "hiken", 120),
    HOTARUBI(Fruit.MERA, "hotarubi", 200),
    HIBASHIRA(Fruit.MERA, "hibashira", 300),
    ENTEI(Fruit.MERA, "entei", 700),

    PARTISAN(Fruit.HIE, "partisan", 50),
    PHEASANT(Fruit.HIE, "pheasant", 160),
    ICE_TIME(Fruit.HIE, "ice_time", 200),
    ICE_AGE(Fruit.HIE, "ice_age", 600),

    DAIFUNKA(Fruit.MAGU, "daifunka", 140),
    MEIGO(Fruit.MAGU, "meigo", 90),
    INUGAMI(Fruit.MAGU, "inugami", 200),
    RYUSEI(Fruit.MAGU, "ryusei", 600),

    KARI(Fruit.GORO, "kari", 40),
    RAIKYU(Fruit.GORO, "raikyu", 80),
    HODEN(Fruit.GORO, "hoden", 100),
    RAIUN(Fruit.GORO, "raiun", 200),
    RAIRYU(Fruit.GORO, "rairyu", 240),
    RAIGO(Fruit.GORO, "raigo", 500),
    MAMARAGAN(Fruit.GORO, "mamaragan", 600),
    MAXIM(Fruit.GORO, "maxim", 1200),

    LASER(Fruit.PIKA, "laser", 40),
    YATA(Fruit.PIKA, "yata", 100),
    LIGHT_KICK(Fruit.PIKA, "light_kick", 140),
    YASAKANI(Fruit.PIKA, "yasakani", 300),
    MURAKUMO(Fruit.PIKA, "murakumo", 60),

    ROOM(Fruit.OPE, "room", 40),
    SHAMBLES(Fruit.OPE, "shambles", 60),
    TAKT(Fruit.OPE, "takt", 200),
    AMPUTATE(Fruit.OPE, "amputate", 160),
    MES(Fruit.OPE, "mes", 400),
    GAMMA_KNIFE(Fruit.OPE, "gamma_knife", 200),

    SPADA(Fruit.SUNA, "spada", 50),
    SABLES(Fruit.SUNA, "sables", 240),
    GIRASOLE(Fruit.SUNA, "girasole", 300),
    GRANDE_ESPADA(Fruit.SUNA, "grande_espada", 200),
    GROUND_DEATH(Fruit.SUNA, "ground_death", 100),

    SNOWBALLS(Fruit.YUKI, "snowballs", 50),
    SNOWSTEP(Fruit.YUKI, "snowstep", 10),
    SNOWQUAKE(Fruit.YUKI, "snowquake", 120),
    SNOWFIELD(Fruit.YUKI, "snowfield", 600),
    SNOWMEN(Fruit.YUKI, "snowmen", 100),
    SNOWGEAR(Fruit.YUKI, "snowgear", 160),
    BLIZZARD(Fruit.YUKI, "blizzard", 400),
    WHITEOUT(Fruit.YUKI, "whiteout", 900),

    MOONRIFT(Fruit.LUNE, "moonrift", 600),
    MOONSLASH(Fruit.LUNE, "moonslash", 50),
    MOONGROW(Fruit.LUNE, "moongrow", 360),
    MOONPIERCE(Fruit.LUNE, "moonpierce", 140),
    MOONBLADES(Fruit.LUNE, "moonblades", 120),
    MOONDASH(Fruit.LUNE, "moondash", 240),
    MOONFALL(Fruit.LUNE, "moonfall", 600),
    BLOODMOON(Fruit.LUNE, "bloodmoon", 2400),

    NEKOHYBRID(Fruit.NEKO, "neko_hybrid", 40),
    NEKOBEAST(Fruit.NEKO, "neko_beast", 40),
    NEKOAWAKE(Fruit.NEKO, "neko_awake", 100),
    NEKOBITE(Fruit.NEKO, "neko_bite", 60),
    NEKOBACHI(Fruit.NEKO, "neko_bachi", 60),
    NEKOOUREN(Fruit.NEKO, "neko_ouren", 160),
    NEKOKAMISORI(Fruit.NEKO, "neko_kamisori", 160),
    NEKOHYOUBI(Fruit.NEKO, "neko_hyoubi", 140),
    NEKOTAIL(Fruit.NEKO, "neko_tail", 240),
    NEKOGAICHOU(Fruit.NEKO, "neko_gaichou", 240),
    NEKOTEKKAI(Fruit.NEKO, "neko_tekkai", 300),
    NEKOMADARA(Fruit.NEKO, "neko_madara", 240),
    NEKOROKUOGAN(Fruit.NEKO, "neko_rokuogan", 240),
    NEKOFLUID(Fruit.NEKO, "neko_fluid", 700),
    NEKOSAIDAI(Fruit.NEKO, "neko_saidai", 600),

    GUMPISTOL(Fruit.GOMU, "gum_pistol", 30),
    GUMROCKET(Fruit.GOMU, "gum_rocket", 100),
    GUMGATLING(Fruit.GOMU, "gum_gatling", 160),
    GUMWHIP(Fruit.GOMU, "gum_whip", 120),
    GUMTORNADO(Fruit.GOMU, "gum_tornado", 200),
    GUMGEAR(Fruit.GOMU, "gum_gear", 60),
    GUMCATAPULT(Fruit.GOMU, "gum_catapult", 160),
    GUMRAM(Fruit.GOMU, "gum_ram", 120),
    GUMSAW(Fruit.GOMU, "gum_saw", 300),
    GUMCLAP(Fruit.GOMU, "gum_clap", 260),
    GUMGIANT(Fruit.GOMU, "gum_giant", 600),
    GUMGEAR3(Fruit.GOMU, "gum_gear3", 60),
    GUMVOLLEY(Fruit.GOMU, "gum_volley", 240),
    GUMCANNON(Fruit.GOMU, "gum_cannon", 200),
    GUMSTOMP(Fruit.GOMU, "gum_stomp", 260),
    GUMHUNT(Fruit.GOMU, "gum_hunt", 280),
    GUMSWEEP(Fruit.GOMU, "gum_sweep", 400),
    GUMBALLOON(Fruit.GOMU, "gum_balloon", 1200),
    GUMSNAKE(Fruit.GOMU, "gum_snake", 60),
    GUMLUNGE(Fruit.GOMU, "gum_lunge", 60),
    GUMBROKEN(Fruit.GOMU, "gum_broken", 160),
    GUMFLURRY(Fruit.GOMU, "gum_flurry", 260),
    GUMSIDES(Fruit.GOMU, "gum_sides", 160),
    GUMBLINK(Fruit.GOMU, "gum_blink", 240),
    GUMLEAP(Fruit.GOMU, "gum_leap", 200),
    GUMRICOCHET(Fruit.GOMU, "gum_ricochet", 900),

    EARTHROCK(Fruit.TSUCHI, "earth_rock", 80),
    EARTHWAVE(Fruit.TSUCHI, "earth_wave", 120),
    EARTHCRUSH(Fruit.TSUCHI, "earth_crush", 200),
    EARTHCLAP(Fruit.TSUCHI, "earth_clap", 240),
    EARTHARENA(Fruit.TSUCHI, "earth_arena", 700),
    EARTHLAND(Fruit.TSUCHI, "earth_land", 600),
    EARTHMAX(Fruit.TSUCHI, "earth_max", 500),

    FORESTROOTS(Fruit.MORI, "forest_roots", 140),
    FORESTBIND(Fruit.MORI, "forest_bind", 220),
    FORESTTREE(Fruit.MORI, "forest_tree", 300),
    FORESTOAKS(Fruit.MORI, "forest_oaks", 400),
    FORESTSKY(Fruit.MORI, "forest_sky", 900),
    FORESTVINE(Fruit.MORI, "forest_vine", 100),
    FORESTLEAVES(Fruit.MORI, "forest_leaves", 160),
    FORESTSEED(Fruit.MORI, "forest_seed", 260),
    FORESTGROVE(Fruit.MORI, "forest_grove", 500),

    PHOENIXFORM(Fruit.PHOENIX, "phoenix_form", 40),
    PHOENIXFEATHERS(Fruit.PHOENIX, "phoenix_feathers", 110),
    PHOENIXDIVE(Fruit.PHOENIX, "phoenix_dive", 140),
    PHOENIXCHAINS(Fruit.PHOENIX, "phoenix_chains", 260),
    PHOENIXTWISTER(Fruit.PHOENIX, "phoenix_twister", 340),
    PHOENIXLIFE(Fruit.PHOENIX, "phoenix_life", 600),
    PHOENIXREBIRTH(Fruit.PHOENIX, "phoenix_rebirth", 2400),
    KITSUNEFORM(Fruit.KITSUNE, "kitsune_form", 40),

    POISONSHOT(Fruit.DOKU, "poison_shot", 50),
    POISONCLOUD(Fruit.DOKU, "poison_cloud", 240),
    POISONPOOL(Fruit.DOKU, "poison_pool", 300),
    POISONSKIN(Fruit.DOKU, "poison_skin", 500),
    POISONHYDRA(Fruit.DOKU, "poison_hydra", 400),
    POISONGIANT(Fruit.DOKU, "poison_giant", 1000),

    WAXSHOT(Fruit.DORU, "wax_shot", 50),
    WAXLOCK(Fruit.DORU, "wax_lock", 180),
    WAXWALL(Fruit.DORU, "wax_wall", 240),
    WAXTWINS(Fruit.DORU, "wax_twins", 400),
    WAXARMOR(Fruit.DORU, "wax_armor", 900),
    WAXCAKE(Fruit.DORU, "wax_cake", 900),

    SLIPDASH(Fruit.SUBE, "slip_dash", 60),
    SLIPSPIN(Fruit.SUBE, "slip_spin", 140),
    SLIPHANDS(Fruit.SUBE, "slip_hands", 240),
    SLIPFLOOR(Fruit.SUBE, "slip_floor", 360),
    SLIPSKIN(Fruit.SUBE, "slip_skin", 600),
    SLIPPUCK(Fruit.SUBE, "slip_puck", 400),

    HOROSHOT(Fruit.HORO, "horo_shot", 160),
    HOROTRIO(Fruit.HORO, "horo_trio", 160),
    HOROBIG(Fruit.HORO, "horo_big", 500),
    HOROGIANT(Fruit.HORO, "horo_giant", 1200),
    HOROGHOST(Fruit.HORO, "horo_ghost", 200),

    DRAGONFORM(Fruit.DRAGON, "dragon_form", 60),
    DRAGONBREATH(Fruit.DRAGON, "dragon_breath", 200),
    DRAGONDIVE(Fruit.DRAGON, "dragon_dive", 140),
    DRAGONSTORM(Fruit.DRAGON, "dragon_storm", 440),

    TITANSTRIKE(Fruit.JIKI, "titan_strike", 70),
    TITANWAVE(Fruit.JIKI, "titan_wave", 180),

    PTEROFORM(Fruit.PTERO, "ptero_form", 60),
    PTEROBREATH(Fruit.PTERO, "ptero_breath", 160),
    PTERODIVE(Fruit.PTERO, "ptero_dive", 140),
    PTEROBLADES(Fruit.PTERO, "ptero_blades", 110),
    PTEROGRAB(Fruit.PTERO, "ptero_grab", 220),
    PTEROEMBERS(Fruit.PTERO, "ptero_embers", 280),
    PTEROTWISTER(Fruit.PTERO, "ptero_twister", 360),
    PTEROFLOCK(Fruit.PTERO, "ptero_flock", 440),
    PTEROVOLCANO(Fruit.PTERO, "ptero_volcano", 900),

    SOLARFORM(Fruit.SOLAR, "solar_form", 80),
    SOLARPALM(Fruit.SOLAR, "solar_palm", 160),
    SOLARPUNCH(Fruit.SOLAR, "solar_punch", 140),
    SOLARWAVE(Fruit.SOLAR, "solar_wave", 200),
    SOLARGUARD(Fruit.SOLAR, "solar_guard", 400),

    JURAFORM(Fruit.JURA, "jura_form", 60),
    JURABITE(Fruit.JURA, "jura_bite", 100),
    JURATAIL(Fruit.JURA, "jura_tail", 130),
    JURACHARGE(Fruit.JURA, "jura_charge", 170),
    JURAROAR(Fruit.JURA, "jura_roar", 240),
    JURACLAW(Fruit.JURA, "jura_claw", 120),
    JURAQUAKE(Fruit.JURA, "jura_quake", 260),
    JURACAGE(Fruit.JURA, "jura_cage", 360),
    JURAPACK(Fruit.JURA, "jura_pack", 500),
    JURAMETEOR(Fruit.JURA, "jura_meteor", 900);

    public final Fruit fruit;
    public final String key;
    /** Temps de recharge en ticks (20 = 1 seconde). */
    public final int cooldown;

    Move(Fruit fruit, String key, int cooldown) {
        this.fruit = fruit;
        this.key = key;
        this.cooldown = cooldown;
    }

    public String translationKey() { return "onepiecemod.move." + key; }

    /** Technique qu'on charge en maintenant la touche. */
    public boolean held() { return this == GIANT || this == SWING; }

    public static List<Move> of(Fruit fruit) { return Arrays.stream(values()).filter(m -> m.fruit == fruit).toList(); }

    public static Move byId(int id) { return id >= 0 && id < values().length ? values()[id] : HO; }
}
