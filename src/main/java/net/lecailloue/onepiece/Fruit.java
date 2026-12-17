package net.lecailloue.onepiece;

/** Les fruits du demon du mod. L'ordre sert d'identifiant reseau. */
public enum Fruit {
    NONE(""),
    BARA("bara"),
    MOCHI("mochi"),
    HANA("hana"),
    JIKI("jiki"),
    YAMI("yami"),
    SUPA("supa"),
    ZUSHI("zushi"),
    SORU("soru"),
    GURA("gura"),
    ITO("ito"),
    YOMI("yomi"),
    BISU("bisu");

    public final String key;

    Fruit(String key) { this.key = key; }

    public static Fruit byKey(String key) {
        for (Fruit fruit : values()) if (fruit.key.equals(key)) return fruit;
        return NONE;
    }
}
