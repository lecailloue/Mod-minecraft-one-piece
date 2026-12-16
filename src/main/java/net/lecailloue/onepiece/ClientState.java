package net.lecailloue.onepiece;

import java.util.HashMap;
import java.util.Map;

/** Ce que le client sait des joueurs (rempli par les paquets). Aucune classe client ici. */
public final class ClientState {
    /** Les 4 bits du bas donnent le fruit. */
    public static final int CAR = 16, FLOAT = 32;
    private static final Map<Integer, Integer> FLAGS = new HashMap<>();
    /** Ticks de recharge restants des techniques du joueur local. */
    public static final int[] COOLDOWNS = new int[Move.values().length];

    public static void set(int entityId, int flags) { FLAGS.put(entityId, flags); }

    public static boolean has(int entityId, int flag) { return (FLAGS.getOrDefault(entityId, 0) & flag) != 0; }

    public static Fruit fruit(int entityId) {
        int id = FLAGS.getOrDefault(entityId, 0) & 15;
        return id < Fruit.values().length ? Fruit.values()[id] : Fruit.NONE;
    }

    public static void tickCooldowns() {
        for (int i = 0; i < COOLDOWNS.length; i++) if (COOLDOWNS[i] > 0) COOLDOWNS[i]--;
    }

    public static void clear() {
        FLAGS.clear();
        java.util.Arrays.fill(COOLDOWNS, 0);
    }

    private ClientState() {}
}
