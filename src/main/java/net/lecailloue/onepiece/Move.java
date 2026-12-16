package net.lecailloue.onepiece;

/** Les techniques du Bara Bara no Mi. L'ordre sert d'identifiant reseau. */
public enum Move {
    HO("ho", 30),
    CRAWL("crawl", 100),
    SENBEI("senbei", 80),
    FESTIVAL("festival", 240),
    CIRCUS("circus", 200),
    CAR("car", 20),
    DODGE("dodge", 50),
    DISARM("disarm", 160),
    FLOAT("float", 20);

    public final String key;
    /** Temps de recharge en ticks (20 = 1 seconde). */
    public final int cooldown;

    Move(String key, int cooldown) {
        this.key = key;
        this.cooldown = cooldown;
    }

    public String translationKey() { return "onepiecemod.move." + key; }

    public static Move byId(int id) { return id >= 0 && id < values().length ? values()[id] : HO; }
}
