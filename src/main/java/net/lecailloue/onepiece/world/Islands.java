package net.lecailloue.onepiece.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** La table des iles de Grand Line, ecrite par tools/world.py. */
public final class Islands {
    public record Island(int index, String id, String key, int x, int z, int radius, String relief, String sound,
                         int flowerLight, int leafLight, List<String> extraLeaves, String forest, int color) {}

    public static final List<Island> ALL = load();

    private static List<Island> load() {
        List<Island> islands = new ArrayList<>();
        try (Reader reader = new InputStreamReader(Objects.requireNonNull(
                Islands.class.getResourceAsStream("/onepiece_islands.json")), StandardCharsets.UTF_8)) {
            for (JsonElement element : JsonParser.parseReader(reader).getAsJsonArray()) {
                JsonObject o = element.getAsJsonObject();
                islands.add(new Island(islands.size(), o.get("id").getAsString(), o.get("key").getAsString(),
                        o.get("x").getAsInt(), o.get("z").getAsInt(), o.get("radius").getAsInt(), o.get("relief").getAsString(),
                        o.get("sound").getAsString(), o.get("flowerLight").getAsInt(), o.get("leafLight").getAsInt(),
                        o.get("extraLeaves").getAsJsonArray().asList().stream().map(JsonElement::getAsString).toList(),
                        o.get("forest").getAsString(),
                        Integer.parseInt(o.get("color").getAsString(), 16)));
            }
        } catch (java.io.IOException e) {
            throw new IllegalStateException("table des iles illisible", e);
        }
        return List.copyOf(islands);
    }

    public static Island byId(String id) {
        for (Island island : ALL) if (island.id().equals(id)) return island;
        return null;
    }

    private Islands() {}
}
