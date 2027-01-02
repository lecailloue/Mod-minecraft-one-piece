package net.lecailloue.onepiece;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

public final class Net {
    /** Client vers serveur : lancer une technique. */
    public record UseMove(int move) implements CustomPacketPayload {
        public static final Type<UseMove> TYPE = new Type<>(OnePieceMod.id("use_move"));
        public static final StreamCodec<ByteBuf, UseMove> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, UseMove::move, UseMove::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : la touche d'une technique chargee est relachee. */
    public record Release() implements CustomPacketPayload {
        public static final Type<Release> TYPE = new Type<>(OnePieceMod.id("release"));
        public static final StreamCodec<ByteBuf, Release> CODEC = StreamCodec.unit(new Release());
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : etat d'un joueur (fruit, voiture, flottaison). */
    public record State(int entity, int flags) implements CustomPacketPayload {
        public static final Type<State> TYPE = new Type<>(OnePieceMod.id("state"));
        public static final StreamCodec<ByteBuf, State> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, State::entity, ByteBufCodecs.VAR_INT, State::flags, State::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : temps de recharge d'une technique. */
    public record Cooldown(int move, int ticks) implements CustomPacketPayload {
        public static final Type<Cooldown> TYPE = new Type<>(OnePieceMod.id("cooldown"));
        public static final StreamCodec<ByteBuf, Cooldown> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Cooldown::move, ByteBufCodecs.VAR_INT, Cooldown::ticks, Cooldown::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : ameliorer une technique (kind 0 = force, 1 = recharge). */
    public record Upgrade(int move, int kind) implements CustomPacketPayload {
        public static final Type<Upgrade> TYPE = new Type<>(OnePieceMod.id("upgrade"));
        public static final StreamCodec<ByteBuf, Upgrade> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Upgrade::move, ByteBufCodecs.VAR_INT, Upgrade::kind, Upgrade::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : les niveaux d'amelioration de toutes les techniques. */
    public record UpgradeSync(java.util.List<Integer> levels) implements CustomPacketPayload {
        public static final Type<UpgradeSync> TYPE = new Type<>(OnePieceMod.id("upgrades"));
        public static final StreamCodec<ByteBuf, UpgradeSync> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), UpgradeSync::levels, UpgradeSync::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : payer le niveau suivant de la vision du futur. */
    public record LearnHaki() implements CustomPacketPayload {
        public static final Type<LearnHaki> TYPE = new Type<>(OnePieceMod.id("learn_haki"));
        public static final StreamCodec<ByteBuf, LearnHaki> CODEC = StreamCodec.unit(new LearnHaki());
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : debloquer la technique suivante de l'arbre de competences. */
    public record Unlock() implements CustomPacketPayload {
        public static final Type<Unlock> TYPE = new Type<>(OnePieceMod.id("unlock"));
        public static final StreamCodec<ByteBuf, Unlock> CODEC = StreamCodec.unit(new Unlock());
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : combien de techniques sont debloquees pour chaque fruit. */
    public record SkillSync(java.util.List<Integer> counts) implements CustomPacketPayload {
        public static final Type<SkillSync> TYPE = new Type<>(OnePieceMod.id("skills"));
        public static final StreamCodec<ByteBuf, SkillSync> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), SkillSync::counts, SkillSync::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : ce joueur vient d'etre tranche. */
    public record Split(int entity, int cut) implements CustomPacketPayload {
        public static final Type<Split> TYPE = new Type<>(OnePieceMod.id("split"));
        public static final StreamCodec<ByteBuf, Split> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Split::entity, ByteBufCodecs.VAR_INT, Split::cut, Split::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : le pilote du Titan vient de frapper a la main, un poing part (le gauche ou le droit). */
    public record TitanPunch(boolean left) implements CustomPacketPayload {
        public static final Type<TitanPunch> TYPE = new Type<>(OnePieceMod.id("titan_punch"));
        public static final StreamCodec<ByteBuf, TitanPunch> CODEC = StreamCodec.composite(ByteBufCodecs.BOOL, TitanPunch::left, TitanPunch::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : le geste que fait le Colosse de ce joueur (voir GearForm.Pose), ou le poing que lance son Titan (1 : gauche, 2 : droit). */
    /** La seconde forme du caoutchouc : deux appuis sur une direction (0 devant, 1 a gauche, 2 derriere, 3 a droite). */
    public record GumDash(int way) implements CustomPacketPayload {
        public static final Type<GumDash> TYPE = new Type<>(OnePieceMod.id("gum_dash"));
        public static final StreamCodec<ByteBuf, GumDash> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, GumDash::way, GumDash::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** La troisieme forme du caoutchouc : saut presse en l'air ; ou poussent les touches (devant et a gauche, -1, 0 ou 1). */
    public record GumHop(int ahead, int left) implements CustomPacketPayload {
        public static final Type<GumHop> TYPE = new Type<>(OnePieceMod.id("gum_hop"));
        public static final StreamCodec<ByteBuf, GumHop> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, GumHop::ahead, ByteBufCodecs.VAR_INT, GumHop::left, GumHop::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    public record GearPose(int entity, int pose) implements CustomPacketPayload {
        public static final Type<GearPose> TYPE = new Type<>(OnePieceMod.id("gear_pose"));
        public static final StreamCodec<ByteBuf, GearPose> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, GearPose::entity, ByteBufCodecs.VAR_INT, GearPose::pose, GearPose::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    public static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        net.lecailloue.onepiece.ship.ShipNet.register(registrar);
        QueteNet.register(registrar);
        registrar.playToServer(UseMove.TYPE, UseMove.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player) Moves.use(player, Move.byId(payload.move()));
        }));
        registrar.playToServer(Release.TYPE, Release.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player) Moves.release(player);
        }));
        registrar.playToServer(LearnHaki.TYPE, LearnHaki.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player) Haki.buy(player);
        }));
        registrar.playToServer(Unlock.TYPE, Unlock.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player) Skills.unlockNext(player);
        }));
        registrar.playToServer(Upgrade.TYPE, Upgrade.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            Move[] all = Move.values();
            if (ctx.player() instanceof ServerPlayer player && payload.move() >= 0 && payload.move() < all.length
                    && (payload.kind() == Skills.FORCE || payload.kind() == Skills.COOLDOWN)) {
                Skills.upgrade(player, all[payload.move()], payload.kind());
            }
        }));
        registrar.playToClient(UpgradeSync.TYPE, UpgradeSync.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            for (int i = 0; i < payload.levels().size() && i < ClientState.UPGRADES.length; i++) ClientState.UPGRADES[i] = payload.levels().get(i);
        }));
        registrar.playToClient(SkillSync.TYPE, SkillSync.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            for (int i = 0; i < payload.counts().size() && i < ClientState.SKILLS.length; i++) ClientState.SKILLS[i] = payload.counts().get(i);
            if (payload.counts().size() > ClientState.SKILLS.length) ClientState.future = payload.counts().get(ClientState.SKILLS.length);
        }));
        registrar.playToClient(State.TYPE, State.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> ClientState.set(payload.entity(), payload.flags())));
        registrar.playToServer(TitanPunch.TYPE, TitanPunch.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof net.minecraft.server.level.ServerPlayer player) TitanForm.punch(player, payload.left());
        }));
        registrar.playToServer(GumHop.TYPE, GumHop.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof net.minecraft.server.level.ServerPlayer player) GearForm.hop(player, payload.ahead(), payload.left());
        }));
        registrar.playToServer(GumDash.TYPE, GumDash.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof net.minecraft.server.level.ServerPlayer player) GumForm.dash(player, payload.way());
        }));
        registrar.playToClient(GearPose.TYPE, GearPose.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> ClientState.gearPose(payload.entity(), payload.pose())));
        registrar.playToClient(Split.TYPE, Split.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> ClientState.split(payload.entity(), payload.cut())));
        registrar.playToClient(Cooldown.TYPE, Cooldown.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (payload.move() >= 0 && payload.move() < ClientState.COOLDOWNS.length) ClientState.COOLDOWNS[payload.move()] = payload.ticks();
        }));
    }

    private Net() {}
}
