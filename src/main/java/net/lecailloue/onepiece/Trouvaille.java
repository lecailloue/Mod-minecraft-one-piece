package net.lecailloue.onepiece;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

import java.util.Optional;
import java.util.UUID;

/** Un objet de mission pose quelque part sur l'ile (world/Quetes) : il flotte, il luit, et seul celui qui le cherche le voit. Passer a cote suffit. */
public class Trouvaille extends Entity {
    private static final EntityDataAccessor<ItemStack> OBJET = SynchedEntityData.defineId(Trouvaille.class, EntityDataSerializers.ITEM_STACK);
    private static final EntityDataAccessor<Optional<UUID>> QUI = SynchedEntityData.defineId(Trouvaille.class, EntityDataSerializers.OPTIONAL_UUID);

    public Trouvaille(EntityType<? extends Trouvaille> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
    }

    public void pose(ItemStack objet, UUID qui) {
        entityData.set(OBJET, objet);
        entityData.set(QUI, Optional.of(qui));
    }

    public ItemStack objet() { return entityData.get(OBJET); }

    public boolean pour(Player p) { return entityData.get(QUI).filter(p.getUUID()::equals).isPresent(); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(OBJET, ItemStack.EMPTY);
        builder.define(QUI, Optional.empty());
    }

    @Override public boolean shouldBeSaved() { return false; }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    @Override public boolean isPickable() { return false; }
}
