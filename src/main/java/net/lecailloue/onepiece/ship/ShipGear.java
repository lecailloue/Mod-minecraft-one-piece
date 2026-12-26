package net.lecailloue.onepiece.ship;

import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.util.RandomSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.CraftingMenu;
import net.minecraft.world.inventory.MerchantMenu;
import net.minecraft.world.inventory.SmokerMenu;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.item.crafting.SmokingRecipe;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Les engins des bateaux, cote serveur : l'ancre et le canot de l'Hirondelle ; la terrasse, le four, l'ilot de cuisine et les pinces du Crabe Rouge ; la
 * grue, les etals, le comptoir et la canne de la Tortue d'Ambre. Leur place est dans le plan du bateau (ShipPlan.gears).
 */
public final class ShipGear {
    /** Leurs etats, que tout le monde voit : des bits de ShipEntity.open(), apres ceux des portes. */
    public static final int TERRACE = 20, ANCHOR = 21, CANOE = 22, HOOK = 23, ARM = 24, FIRE = 25, LINE = 26, BITE = 27;
    /** Ceux qui restent d'une partie a l'autre. */
    static final int KEPT = 1 << TERRACE | 1 << ANCHOR | 1 << CANOE;
    /** Ou la grue pose sa caisse, et ou flotte le canot : dans le repere du bateau. */
    private static final Vec3 QUAY = new Vec3(6.85, 4.5, -17.3), STERN = new Vec3(0, 0, 17.75);

    private final ShipEntity ship;
    /** Le temps qu'il reste a la terrasse, a l'ancre et au canot pour finir leur mouvement. */
    private int folding, mooring, hoisting;
    private int lowering, crane = -1, loaded;
    private UUID canoe, angler;
    private int wait, bite, rest, snap;
    private ServerPlayer snapper;
    private final Stove stove = new Stove();
    private final Stall[] stalls;

    ShipGear(ShipEntity ship) {
        this.ship = ship;
        stalls = new Stall[ship.plan.gears.length];
    }

    private ServerLevel level() { return (ServerLevel) ship.level(); }

    private boolean is(int state) { return ship.state(state); }

    private Vec3 middle(int i) {
        double[] z = ship.plan.gears[i];
        return ship.toWorld((z[0] + z[3]) / 2, (z[1] + z[4]) / 2, (z[2] + z[5]) / 2);
    }

    private boolean near(Player player, int i) { return !ship.isRemoved() && player.isAlive() && player.level() == ship.level() && player.distanceToSqr(middle(i)) < 100; }

    private void sound(SoundEvent sound, Vec3 at, float volume, float pitch) { ship.level().playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.BLOCKS, volume, pitch); }

    private static void tell(Player player, String what, Object... with) { player.displayClientMessage(Component.translatable("onepiecemod.bateau." + what, with), true); }

    // ------------------------------------------------------------------ un clic

    void use(ServerPlayer player, int i) {
        String name = ship.plan.gearNames[i];
        Vec3 at = middle(i);
        switch (name) {
            case "terrasse" -> {
                if (folding > 0) return;
                ship.state(TERRACE, !is(TERRACE));
                folding = 60;
                sound(SoundEvents.CHAIN_PLACE, at, 1.4F, 0.6F);
                sound(SoundEvents.WOODEN_TRAPDOOR_OPEN, at, 1.2F, 0.6F);
            }
            case "ancre" -> {
                if (mooring > 0) return;
                ship.state(ANCHOR, !is(ANCHOR));
                mooring = 70;
                sound(SoundEvents.CHAIN_BREAK, at, 1.4F, 0.5F);
                tell(player, is(ANCHOR) ? "ancre_jetee" : "ancre_levee");
            }
            case "canot" -> canoe(player);
            case "four" -> player.openMenu(new SimpleMenuProvider((id, inventory, who) -> new SmokerMenu(id, inventory, stove, stove.data), Component.translatable("onepiecemod.bateau.four")));
            case "ilot" -> player.openMenu(new SimpleMenuProvider((id, inventory, who) -> new CraftingMenu(id, inventory, ContainerLevelAccess.create(ship.level(), BlockPos.containing(at))) {
                @Override
                public boolean stillValid(Player player) { return near(player, i); }
            }, Component.translatable("onepiecemod.bateau.ilot")));
            case "etal_1", "etal_2", "comptoir" -> {
                if (stalls[i] == null) stalls[i] = new Stall(name);
                Stall stall = stalls[i];
                if (stall.client != null && stall.client != player && near(stall.client, i)) {
                    tell(player, "etal_pris");
                    return;
                }
                stall.fill(level());
                player.openMenu(new SimpleMenuProvider((id, inventory, who) -> {
                    stall.client = who;
                    return new MerchantMenu(id, inventory, stall) {
                        /** Quand on prend tout d'un coup, le jeu fait parler le marchand : il n'y en a pas ici. */
                        @Override
                        public ItemStack quickMoveStack(Player player, int slot) {
                            stall.mute = true;
                            try {
                                return super.quickMoveStack(player, slot);
                            } finally {
                                stall.mute = false;
                            }
                        }
                    };
                }, Component.translatable("onepiecemod.bateau." + name))).ifPresent(id -> player.sendMerchantOffers(id, stall.offers, 1, 0, false, false));
            }
            case "canne" -> fish(player, at);
            case "grue" -> {
                if (crane >= 0) return;
                crane = 0;
                loaded = 0;
                sound(SoundEvents.CHAIN_PLACE, at, 1.4F, 0.7F);
            }
            default -> { }
        }
    }

    // ------------------------------------------------------------------ a chaque tick

    void tick() {
        if (folding > 0) folding--;
        if (mooring > 0) mooring--;
        if (hoisting > 0) hoisting--;
        if (lowering > 0 && --lowering == 0) float_();
        if (crane >= 0) crane();
        if (is(LINE)) line();
        if (rest > 0) rest--;
        if (snap > 0 && --snap == 0) bite();
        if (ship.tickCount % 20 == 0) for (int i = 0; i < stalls.length; i++) {
            if (stalls[i] != null && stalls[i].client instanceof ServerPlayer client && !near(client, i)) {
                stalls[i].client = null;
                client.closeContainer();
            }
        }
        stove.tick();
    }

    // ------------------------------------------------------------------ le canot

    private void canoe(ServerPlayer player) {
        if (hoisting > 0) return;
        Vec3 stern = ship.toWorld(STERN.add(0, ship.plan.draft, 0));
        if (!is(CANOE)) {
            ship.state(CANOE, true);
            hoisting = 74;
            lowering = 68;
            sound(SoundEvents.CHAIN_PLACE, stern, 1.4F, 0.8F);
            return;
        }
        Entity boat = canoe == null ? null : level().getEntity(canoe);
        if (boat != null && boat.distanceToSqr(stern) < 144 && boat.getPassengers().isEmpty()) boat.discard();
        else if (boat == null && player.getMainHandItem().getItem() instanceof BoatItem) player.getMainHandItem().consume(1, player);
        else {
            tell(player, boat == null ? "canot_perdu" : "canot_loin");
            return;
        }
        canoe = null;
        ship.state(CANOE, false);
        hoisting = 78;
        sound(SoundEvents.CHAIN_PLACE, stern, 1.4F, 0.7F);
    }

    /** Il touche l'eau : c'est maintenant une vraie barque. */
    private void float_() {
        Vec3 at = ship.toWorld(STERN);
        Boat boat = new Boat(ship.level(), at.x, ship.getY() + ship.plan.draft - 0.3, at.z);
        boat.setVariant(Boat.Type.SPRUCE);
        boat.setYRot(ship.getYRot() + 90);
        level().addFreshEntity(boat);
        canoe = boat.getUUID();
        sound(SoundEvents.GENERIC_SPLASH, boat.position(), 0.7F, 1);
    }

    // ------------------------------------------------------------------ la grue

    /** Elle pivote vers tribord, descend sa caisse, ramasse ce qui traine autour, remonte et revient : tout finit dans les coffres du bord. */
    private void crane() {
        Vec3 at = ship.toWorld(QUAY);
        switch (crane++) {
            case 0 -> ship.state(ARM, true);
            case 66 -> {
                ship.state(HOOK, true);
                sound(SoundEvents.CHAIN_PLACE, at, 1.4F, 0.7F);
            }
            case 142 -> {
                AABB around = new AABB(at, at).inflate(7, 7, 7);
                for (ItemEntity item : level().getEntitiesOfClass(ItemEntity.class, around, e -> !e.getItem().isEmpty())) {
                    Vec3 where = ship.toLocal(item.position());
                    if (ship.plan.aboard(where.x, where.y, where.z)) continue;
                    ItemStack left = ship.store(item.getItem());
                    loaded += item.getItem().getCount() - left.getCount();
                    if (left.isEmpty()) item.discard();
                    else item.setItem(left);
                }
                sound(SoundEvents.BARREL_CLOSE, at, 1.2F, 0.8F);
            }
            case 156 -> {
                ship.state(HOOK, false);
                sound(SoundEvents.CHAIN_PLACE, at, 1.4F, 0.6F);
            }
            case 236 -> ship.state(ARM, false);
            case 302 -> {
                crane = -1;
                Vec3 deck = ship.toWorld(2.5, 10.25, -13.75);
                for (Player player : level().players()) if (player.distanceToSqr(deck) < 1600) tell(player, loaded > 0 ? "grue_chargee" : "grue_vide", loaded);
            }
            default -> { }
        }
    }

    // ------------------------------------------------------------------ la canne a peche

    private void fish(ServerPlayer player, Vec3 at) {
        if (is(BITE)) {
            ship.state(BITE, false);
            ship.state(LINE, false);
            LootParams luck = new LootParams.Builder(level()).withParameter(LootContextParams.ORIGIN, at).withParameter(LootContextParams.TOOL, new ItemStack(Items.FISHING_ROD))
                    .withLuck(player.getLuck()).create(LootContextParamSets.FISHING);
            for (ItemStack caught : level().getServer().reloadableRegistries().getLootTable(BuiltInLootTables.FISHING).getRandomItems(luck)) {
                player.displayClientMessage(Component.translatable("onepiecemod.bateau.prise", caught.getHoverName()), true);
                if (!player.getInventory().add(caught)) player.drop(caught, false);
            }
            player.giveExperiencePoints(1 + ship.level().random.nextInt(6));
            player.awardStat(Stats.FISH_CAUGHT);
            sound(SoundEvents.FISHING_BOBBER_RETRIEVE, at, 1, 1);
        } else if (is(LINE)) {
            ship.state(LINE, false);
            tell(player, "ligne_remontee");
            sound(SoundEvents.FISHING_BOBBER_RETRIEVE, at, 1, 0.8F);
        } else {
            ship.state(LINE, true);
            angler = player.getUUID();
            wait = 80 + ship.level().random.nextInt(260);
            tell(player, "ligne_jetee");
            sound(SoundEvents.FISHING_BOBBER_THROW, at, 1, 0.5F);
        }
    }

    private void line() {
        RandomSource random = ship.level().random;
        Vec3 float_ = ship.toWorld(-2.75, ship.plan.draft, 25);
        if (!(ship.level().getPlayerByUUID(angler) instanceof ServerPlayer player) || player.distanceToSqr(ship.toWorld(-2.5, 9.25, 20.6)) > 36) {
            ship.state(BITE, false);
            ship.state(LINE, false);
        } else if (is(BITE)) {
            if (bite % 6 == 0) level().sendParticles(ParticleTypes.SPLASH, float_.x, float_.y, float_.z, 8, 0.2, 0.05, 0.2, 0.1);
            if (--bite > 0) return;
            ship.state(BITE, false);
            tell(player, "decroche");
            wait = 80 + random.nextInt(260);
        } else if (--wait <= 0) {
            ship.state(BITE, true);
            bite = 45;
            tell(player, "ca_mord");
            sound(SoundEvents.FISHING_BOBBER_SPLASH, player.position(), 0.6F, 1);
        } else if (wait % 20 == 0) level().sendParticles(ParticleTypes.BUBBLE, float_.x, float_.y, float_.z, 2, 0.1, 0, 0.1, 0);
    }

    // ------------------------------------------------------------------ les pinces

    /** Celui qui tient la barre du Crabe Rouge fait claquer ses pinces, a l'avant. */
    void snap(ServerPlayer player) {
        if (rest > 0 || ship.pilot() != player.getId()) return;
        rest = 40;
        snap = 7;
        snapper = player;
        ship.clap();
    }

    private void bite() {
        Vec3 at = ship.toWorld(0, 5, -22);
        sound(SoundEvents.EVOKER_FANGS_ATTACK, at, 2, 0.6F);
        for (LivingEntity prey : level().getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(11, 9, 11))) {
            Vec3 where = ship.toLocal(prey.getBoundingBox().getCenter());
            double r = prey.getBbWidth() / 2;
            if (prey == snapper || Math.abs(where.x) > 6.5 + r || where.z > -16.5 + r || where.z < -28 - r || where.y < -3 || where.y > 12 + r || ship.plan.aboard(where.x, where.y, where.z)) continue;
            prey.hurt(snapper == null ? level().damageSources().generic() : level().damageSources().playerAttack(snapper), 16);
            Vec3 push = ship.toWorld(0, 0, -1).subtract(ship.position());
            prey.push(push.x * 0.9, 0.3, push.z * 0.9);
        }
    }

    // ------------------------------------------------------------------ le four

    /** Un fumoir comme celui du jeu : il cuit pendant que le bateau avance, et sa cheminee fume. */
    private final class Stove extends SimpleContainer {
        int burn, full, cook, total = 100;
        final ContainerData data = new ContainerData() {
            @Override
            public int get(int i) { return i == 0 ? burn : i == 1 ? full : i == 2 ? cook : total; }

            @Override
            public void set(int i, int value) { }

            @Override
            public int getCount() { return 4; }
        };

        Stove() { super(3); }

        @Override
        public boolean stillValid(Player player) {
            for (int i = 0; i < ship.plan.gears.length; i++) if (ship.plan.gearNames[i].equals("four")) return near(player, i);
            return false;
        }

        void tick() {
            if (burn > 0) burn--;
            ItemStack raw = getItem(0), fuel = getItem(1);
            RecipeHolder<SmokingRecipe> recipe = raw.isEmpty() || burn == 0 && fuel.isEmpty() ? null
                    : ship.level().getRecipeManager().getRecipeFor(RecipeType.SMOKING, new SingleRecipeInput(raw), ship.level()).orElse(null);
            ItemStack done = recipe == null ? ItemStack.EMPTY : recipe.value().getResultItem(ship.level().registryAccess()), out = getItem(2);
            boolean can = !done.isEmpty() && (out.isEmpty() || ItemStack.isSameItemSameComponents(out, done) && out.getCount() + done.getCount() <= out.getMaxStackSize());
            if (can && burn == 0) {
                burn = full = fuel.getBurnTime(RecipeType.SMOKING) / 2;
                if (burn > 0) {
                    ItemStack rest = fuel.getCraftingRemainingItem();
                    fuel.shrink(1);
                    if (fuel.isEmpty()) setItem(1, rest);
                }
            }
            if (can && burn > 0) {
                total = recipe.value().getCookingTime();
                if (++cook >= total) {
                    cook = 0;
                    if (out.isEmpty()) setItem(2, done.copy());
                    else out.grow(done.getCount());
                    raw.shrink(1);
                }
            } else cook = Math.max(0, cook - 2);
            if (is(FIRE) != burn > 0) ship.state(FIRE, burn > 0);
        }
    }

    // ------------------------------------------------------------------ les etals

    /** Un marchand sans marchand : des echanges qui se renouvellent chaque jour. */
    private static final class Stall implements Merchant {
        private final String name;
        private MerchantOffers offers = new MerchantOffers();
        private long day = -1;
        private Player client;
        private boolean mute;

        Stall(String name) { this.name = name; }

        private void sell(int emeralds, ItemLike what, int count, int times) { offers.add(new MerchantOffer(new ItemCost(Items.EMERALD, emeralds), new ItemStack(what, count), times, 1, 0.05F)); }

        private void buy(ItemLike what, int count, int emeralds, int times) { offers.add(new MerchantOffer(new ItemCost(what, count), new ItemStack(Items.EMERALD, emeralds), times, 1, 0.05F)); }

        void fill(ServerLevel level) {
            long now = level.getServer().overworld().getDayTime() / 24000;
            if (now == day) return;
            day = now;
            offers = new MerchantOffers();
            switch (name) {
                case "etal_1" -> {
                    // les vivres
                    buy(Items.WHEAT, 20, 1, 16);
                    buy(Items.KELP, 32, 1, 16);
                    sell(1, Items.BREAD, 5, 16);
                    sell(1, Items.APPLE, 6, 16);
                    sell(2, Items.COOKED_COD, 8, 16);
                    sell(3, Items.COOKED_BEEF, 6, 12);
                    sell(4, Items.GOLDEN_CARROT, 4, 12);
                    sell(7, Items.GOLDEN_APPLE, 1, 4);
                }
                case "etal_2" -> {
                    // le materiel du marin
                    buy(Items.STRING, 20, 1, 16);
                    buy(Items.PRISMARINE_SHARD, 8, 1, 16);
                    sell(1, Items.LANTERN, 2, 16);
                    sell(2, Items.LEAD, 2, 12);
                    sell(2, Items.OAK_BOAT, 1, 6);
                    sell(3, Items.FISHING_ROD, 1, 6);
                    sell(4, Items.COMPASS, 1, 6);
                    sell(6, Items.SPYGLASS, 1, 4);
                }
                default -> {
                    // les tresors du comptoir
                    buy(Items.GOLD_INGOT, 3, 1, 16);
                    buy(Items.DIAMOND, 1, 2, 12);
                    sell(3, Items.ENDER_PEARL, 1, 12);
                    sell(5, Items.NAUTILUS_SHELL, 1, 8);
                    sell(3, Items.EXPERIENCE_BOTTLE, 2, 12);
                    sell(8, Items.NAME_TAG, 1, 4);
                    sell(12, Items.SADDLE, 1, 2);
                    sell(32, Items.HEART_OF_THE_SEA, 1, 1);
                }
            }
        }

        @Override
        public void setTradingPlayer(Player player) { client = player; }

        @Override
        public Player getTradingPlayer() { return client; }

        @Override
        public MerchantOffers getOffers() { return offers; }

        @Override
        public void overrideOffers(MerchantOffers other) { }

        @Override
        public void notifyTrade(MerchantOffer offer) { offer.increaseUses(); }

        @Override
        public void notifyTradeUpdated(ItemStack stack) { }

        @Override
        public int getVillagerXp() { return 0; }

        @Override
        public void overrideXp(int xp) { }

        @Override
        public boolean showProgressBar() { return false; }

        @Override
        public SoundEvent getNotifyTradeSound() { return SoundEvents.VILLAGER_YES; }

        @Override
        public boolean isClientSide() { return mute; }
    }

    // ------------------------------------------------------------------ sauver, casser

    void save(CompoundTag tag) {
        if (!stove.isEmpty() || stove.burn > 0) {
            CompoundTag one = ContainerHelper.saveAllItems(new CompoundTag(), stove.getItems(), ship.registryAccess());
            one.putIntArray("feu", new int[]{stove.burn, stove.full, stove.cook});
            tag.put("Four", one);
        }
        if (canoe != null) tag.putUUID("Canot", canoe);
    }

    void load(CompoundTag tag) {
        if (tag.contains("Four", Tag.TAG_COMPOUND)) {
            CompoundTag one = tag.getCompound("Four");
            ContainerHelper.loadAllItems(one, stove.getItems(), ship.registryAccess());
            int[] fire = one.getIntArray("feu");
            if (fire.length == 3) {
                stove.burn = fire[0];
                stove.full = fire[1];
                stove.cook = fire[2];
            }
        }
        if (tag.hasUUID("Canot")) canoe = tag.getUUID("Canot");
    }

    void drop() { Containers.dropContents(ship.level(), BlockPos.containing(ship.getX(), ship.getY() + ship.plan.draft, ship.getZ()), stove); }

    /** Pour les essais. */
    void cook(ItemStack raw, ItemStack fuel) {
        stove.setItem(0, raw);
        stove.setItem(1, fuel);
    }

    ItemStack cooked() { return stove.getItem(2); }

    List<MerchantOffer> offers(int i) { return stalls[i] == null ? List.of() : stalls[i].offers; }
}
