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
    BISU("bisu"),
    MERA("mera"),
    HIE("hie"),
    MAGU("magu"),
    GORO("goro"),
    PIKA("pika"),
    OPE("ope"),
    SUNA("suna"),
    YUKI("yuki"),
    LUNE("lune"),
    NEKO("neko"),
    GOMU("gomu"),
    TSUCHI("tsuchi"),
    MORI("mori"),
    PHOENIX("phoenix"),
    KITSUNE("kitsune"),
    DOKU("doku"),
    DORU("doru"),
    SUBE("sube"),
    HORO("horo"),
    DRAGON("dragon"),
    PTERO("ptero"),
    SOLAR("solar"),
    JURA("jura");

    public final String key;

    /** Les Logia : leur corps est un element, les coups passent souvent au travers. */
    public boolean logia() { return this == MERA || this == HIE || this == MAGU || this == GORO || this == PIKA || this == SUNA || this == YUKI; }

    /** Les fruits divins : leur puissance vient du ciel (ici, la lune). */
    public boolean divine() { return this == LUNE || this == GOMU || this == TSUCHI; }

    Fruit(String key) { this.key = key; }

    public static Fruit byKey(String key) {
        for (Fruit fruit : values()) if (fruit.key.equals(key)) return fruit;
        return NONE;
    }
}
