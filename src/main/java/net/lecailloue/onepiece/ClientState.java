package net.lecailloue.onepiece;

import java.util.HashMap;
import java.util.Map;

/** Ce que le client sait des joueurs (rempli par les paquets). Aucune classe client ici. */
public final class ClientState {
    /** Les 5 bits du bas donnent le fruit. */
    public static final int CAR = 32, FLOAT = 64, WING = 128, SKELETON = 512, BISCUIT = 1024, LIGHT_SWORD = 2048;
    /** Monet : fondue dans la neige, puis les trois pieces de son equipement de neige. */
    public static final int SNOW_MELD = 4096, SNOW_SWORD = 8192, SNOW_SHIELD = 16384, SNOW_ARMOR = 32768;
    /** Lune : les phases remplies (3 bits, de 0 a 7), la grande lame et la lune rouge. */
    public static final int MOON_SHIFT = 16, MOON_GROW = 1 << 19, MOON_BLOOD = 1 << 20;
    /** Leopard : la forme prise (2 bits : 0 homme, 1 hybride, 2 bete, 3 eveil). */
    public static final int FORM_SHIFT = 21;
    /** Caoutchouc : membres tendus (bits 0 a 3), scie qui tourne (4), seconde forme (5), decales de 23. */
    public static final int GUM_SHIFT = 23;
    /** Le sixieme bit du numero du fruit, et le mode fantome. */
    public static final int FRUIT_HIGH = 29, GHOST = 1 << 30;
    /** Caoutchouc : la Fulgurance elastique. */
    public static final int SNAKE = 1 << 31;
    private static final Map<Integer, Integer> FLAGS = new HashMap<>();
    /** Ticks de recharge restants des techniques du joueur local. */
    public static final int[] COOLDOWNS = new int[Move.values().length];
    /** Techniques debloquees par fruit (dans l'ordre des fruits). */
    /** Sa vision du futur (Haki), de 0 a 5. */
    public static int future;
    public static final int[] SKILLS = new int[Fruit.values().length];

    /** Niveaux d'amelioration : force puis recharge de chaque technique. */
    public static final int[] UPGRADES = new int[Move.values().length * 2];

    public static int upgrade(Move move, int kind) { return UPGRADES[move.ordinal() * 2 + kind]; }

    static { reset(); }

    private static void reset() {
        java.util.Arrays.fill(SKILLS, 1);
        future = 0;
        SKILLS[Fruit.NEKO.ordinal()] = 3;
    }

    /** Le joueur local peut-il lancer cette technique ? */
    public static boolean unlocked(Move move) { return Skills.order(move.fruit).indexOf(move) < SKILLS[move.fruit.ordinal()]; }

    /** Decoupe a l'epee : forme de la coupe et duree de l'animation. */
    public static final int CUT_WAIST = 0, CUT_NECK = 1, CUT_ARM = 2, SPLIT_TICKS = 30;
    /** Par joueur : {age en ticks, forme de la coupe}. */
    private static final Map<Integer, int[]> SPLITS = new HashMap<>();

    public static void split(int entityId, int cut) { SPLITS.put(entityId, new int[]{0, cut}); }

    public static int[] splitOf(int entityId) { return SPLITS.get(entityId); }

    public static void set(int entityId, int flags) {
        boolean before = zoan(entityId), coated = venom(entityId);
        int geared = gear(entityId);
        FLAGS.put(entityId, flags);
        if (gear(entityId) != geared) GEAR_SINCE.put(entityId, clock);
        if (!before && zoan(entityId)) ZOAN_SINCE.put(entityId, clock);
        if (!coated && venom(entityId)) VENOM_SINCE.put(entityId, clock);
        if (fruit(entityId) == Fruit.DOKU && ((flags >> FORM_SHIFT) & 3) == 2) VENOM_END.putIfAbsent(entityId, clock);
        else VENOM_END.remove(entityId);
    }

    public static boolean has(int entityId, int flag) { return (FLAGS.getOrDefault(entityId, 0) & flag) != 0; }

    /** Combien de phases la lune de ce joueur a remplies (7 : pleine). */
    public static int moonCharge(int entityId) { return (FLAGS.getOrDefault(entityId, 0) >> MOON_SHIFT) & 7; }

    /** Les membres tendus de ce joueur (bit 0 : bras droit, 1 : gauche, 2 : jambe droite, 3 : gauche), la scie (16), la seconde forme (32). */
    public static int gum(int entityId) { return fruit(entityId) == Fruit.GOMU ? (FLAGS.getOrDefault(entityId, 0) >> GUM_SHIFT) & 63 : 0; }

    /** Caoutchouc, troisieme forme : 0 non, 1 oui, 2 gonfle comme un ballon, 3 sur le point d'eclater (les memes bits que les formes). */
    public static int gear(int entityId) { return fruit(entityId) == Fruit.GOMU ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 3 : 0; }

    public static boolean snake(int entityId) { return fruit(entityId) == Fruit.GOMU && has(entityId, SNAKE); }

    /** Le moment ou cet aspect a change. */
    private static final Map<Integer, Integer> GEAR_SINCE = new HashMap<>();

    public static int gearAge(int entityId) { return clock - GEAR_SINCE.getOrDefault(entityId, clock - 10000); }

    /** Le geste du Colosse de chaque joueur : son numero (voir GearForm.Pose), et quand il a commence. */
    private static final Map<Integer, int[]> GEAR_POSES = new HashMap<>();

    public static void gearPose(int entityId, int pose) { GEAR_POSES.put(entityId, new int[]{pose, clock}); }

    public static GearForm.Pose gearPose(int entityId) {
        int[] made = GEAR_POSES.get(entityId);
        return made == null || made[0] < 0 || made[0] >= GearForm.Pose.values().length ? GearForm.Pose.REST : GearForm.Pose.values()[made[0]];
    }

    /** Le numero du dernier geste recu, tel quel (0 : aucun). */
    public static int gesture(int entityId) { return GEAR_POSES.containsKey(entityId) ? GEAR_POSES.get(entityId)[0] : 0; }

    /** Quand le dernier geste a ete recu : deux gestes pareils de suite n'ont pas la meme heure. */
    public static int gearPoseAt(int entityId) { return GEAR_POSES.containsKey(entityId) ? GEAR_POSES.get(entityId)[1] : -1; }

    public static int gearPoseAge(int entityId) { return GEAR_POSES.containsKey(entityId) ? clock - GEAR_POSES.get(entityId)[1] : 10000; }

    /** La forme de leopard de ce joueur (0 : homme). */
    public static int form(int entityId) { return fruit(entityId) == Fruit.NEKO ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 3 : 0; }

    /** Le moment (en ticks du client) ou chaque joueur a pris sa forme de phoenix, de kitsune ou de dragon. */
    private static final Map<Integer, Integer> ZOAN_SINCE = new HashMap<>();
    private static int clock;

    /** Ce joueur est-il change en phoenix, en kitsune ou en dragon ? */
    public static boolean zoan(int entityId) {
        Fruit fruit = fruit(entityId);
        return ZoanForm.is(fruit) && ((FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 15) != 0;
    }

    /** La forme de dragon de ce joueur (0 : homme), avec l'attaque en cours : voir DragonForm. */
    public static int dragon(int entityId) { return fruit(entityId) == Fruit.DRAGON ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 3 : 0; }

    /** La forme de pterosaure de ce joueur (0 : homme), avec l'attaque en cours : voir PteroForm. */
    public static int ptero(int entityId) { return fruit(entityId) == Fruit.PTERO ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 15 : 0; }

    /** La forme de titan solaire de ce joueur (0 : homme), avec l'attaque en cours : voir SolarForm. Trois bits : seul le caoutchouc se sert aussi du dernier. */
    public static int solar(int entityId) { return fruit(entityId) == Fruit.SOLAR ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 7 : 0; }

    /** Ce que fait le phenix de ce joueur (voir PhoenixForm) ; 0 : il est homme. */
    public static int phoenix(int entityId) { return fruit(entityId) == Fruit.PHOENIX ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 7 : 0; }

    /** La forme de predateur jurassique de ce joueur (0 : homme), avec l'attaque en cours : voir JuraForm. */
    public static int jura(int entityId) { return fruit(entityId) == Fruit.JURA ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 15 : 0; }

    /** Le Titan magnetique de ce joueur (0 : a pied), avec l'attaque en cours : voir TitanForm. */
    public static int titan(int entityId) { return fruit(entityId) == Fruit.JIKI ? (FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 3 : 0; }

    /** Le moment ou chaque joueur s'est couvert de poison. */
    private static final Map<Integer, Integer> VENOM_SINCE = new HashMap<>();

    /** Ce joueur porte-t-il le corps venimeux ? (les memes bits que les formes, avec le fruit du poison) */
    public static boolean venom(int entityId) { return fruit(entityId) == Fruit.DOKU && ((FLAGS.getOrDefault(entityId, 0) >> FORM_SHIFT) & 3) != 0; }

    /** Le moment ou le poison de chaque joueur a commence a se retirer. */
    private static final Map<Integer, Integer> VENOM_END = new HashMap<>();

    /** Depuis combien de ticks le poison se retire (0 : pas encore). */
    public static int venomLeaving(int entityId) { return clock - VENOM_END.getOrDefault(entityId, clock); }

    public static int venomAge(int entityId) { return clock - VENOM_SINCE.getOrDefault(entityId, clock - 10000); }

    /** Depuis combien de ticks il a pris cette forme. */
    public static int zoanAge(int entityId) { return clock - ZOAN_SINCE.getOrDefault(entityId, clock - 10000); }

    public static Fruit fruit(int entityId) {
        int flags = FLAGS.getOrDefault(entityId, 0), id = (flags & 31) | ((flags >> FRUIT_HIGH & 1) << 5);
        return id < Fruit.values().length ? Fruit.values()[id] : Fruit.NONE;
    }

    public static void tickCooldowns() {
        clock++;
        SPLITS.values().removeIf(split -> ++split[0] >= SPLIT_TICKS);
        for (int i = 0; i < COOLDOWNS.length; i++) if (COOLDOWNS[i] > 0) COOLDOWNS[i]--;
    }

    public static void clear() {
        FLAGS.clear();
        ZOAN_SINCE.clear();
        GEAR_SINCE.clear();
        GEAR_POSES.clear();
        VENOM_SINCE.clear();
        VENOM_END.clear();
        SPLITS.clear();
        java.util.Arrays.fill(COOLDOWNS, 0);
        reset();
        java.util.Arrays.fill(UPGRADES, 0);
    }

    private ClientState() {}
}
