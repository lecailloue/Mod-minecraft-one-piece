package net.lecailloue.onepiece.ship;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;

/** Le registre des voiliers : ou est chacun, meme loin des joueurs. Celui qui dort a bord y renait, ou que soit alle le bateau. */
public final class ShipLog extends SavedData {
    public record Place(ResourceKey<Level> world, double x, double y, double z, float yaw, String kind) {}

    private final Map<UUID, Place> places = new HashMap<>();

    static ShipLog of(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(ShipLog::new, ShipLog::load), "onepiece_voiliers");
    }

    void write(ShipEntity ship) {
        places.put(ship.getUUID(), new Place(ship.level().dimension(), ship.getX(), ship.getY(), ship.getZ(), ship.getYRot(), ship.plan.name));
        setDirty();
    }

    void erase(UUID ship) { if (places.remove(ship) != null) setDirty(); }

    Place find(UUID ship) { return places.get(ship); }

    private static ShipLog load(CompoundTag tag, HolderLookup.Provider lookup) {
        ShipLog log = new ShipLog();
        ListTag list = tag.getList("bateaux", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag t = list.getCompound(i);
            log.places.put(t.getUUID("id"), new Place(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(t.getString("monde"))),
                    t.getDouble("x"), t.getDouble("y"), t.getDouble("z"), t.getFloat("cap"), t.contains("genre") ? t.getString("genre") : "voilier"));
        }
        return log;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider lookup) {
        ListTag list = new ListTag();
        places.forEach((id, place) -> {
            CompoundTag t = new CompoundTag();
            t.putUUID("id", id);
            t.putString("monde", place.world.location().toString());
            t.putDouble("x", place.x);
            t.putDouble("y", place.y);
            t.putDouble("z", place.z);
            t.putFloat("cap", place.yaw);
            t.putString("genre", place.kind);
            list.add(t);
        });
        tag.put("bateaux", list);
        return tag;
    }
}
