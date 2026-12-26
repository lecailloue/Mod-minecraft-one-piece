package net.lecailloue.onepiece.ship;

import io.netty.buffer.ByteBuf;
import java.util.function.Consumer;
import net.lecailloue.onepiece.OnePieceMod;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

/** Ce que le voilier et ceux qui sont a bord se disent. */
public final class ShipNet {
    /** Client vers serveur : les touches de celui qui tient la barre (voir ShipEntity.AHEAD), ou -1 quand il la lache. */
    public record Helm(int ship, int keys) implements CustomPacketPayload {
        public static final Type<Helm> TYPE = new Type<>(OnePieceMod.id("voilier_barre"));
        public static final StreamCodec<ByteBuf, Helm> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Helm::ship, ByteBufCodecs.VAR_INT, Helm::keys, Helm::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : un clic sur la barre, une porte, un coffre, une couchette, ou un coup sur la coque. */
    public record Use(int ship, int zone) implements CustomPacketPayload {
        public static final Type<Use> TYPE = new Type<>(OnePieceMod.id("voilier_clic"));
        public static final StreamCodec<ByteBuf, Use> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Use::ship, ByteBufCodecs.VAR_INT, Use::zone, Use::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : je suis a bord, a cet endroit du bateau (feet 1 : debout, 2 : accroche a une echelle) ; bateau -1 : je n'y suis plus. */
    public record Step(int ship, float x, float y, float z, int feet) implements CustomPacketPayload {
        public static final Type<Step> TYPE = new Type<>(OnePieceMod.id("voilier_place"));
        public static final StreamCodec<ByteBuf, Step> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Step::ship, ByteBufCodecs.FLOAT, Step::x,
                ByteBufCodecs.FLOAT, Step::y, ByteBufCodecs.FLOAT, Step::z, ByteBufCodecs.VAR_INT, Step::feet, Step::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : mets-toi a cet endroit du bateau. */
    public record Place(int ship, float x, float y, float z) implements CustomPacketPayload {
        public static final Type<Place> TYPE = new Type<>(OnePieceMod.id("voilier_range"));
        public static final StreamCodec<ByteBuf, Place> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Place::ship, ByteBufCodecs.FLOAT, Place::x,
                ByteBufCodecs.FLOAT, Place::y, ByteBufCodecs.FLOAT, Place::z, Place::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : un canon tire (son numero, a partir de 0), ou la figure de proue rugit (ROAR). */
    public record Cue(int ship, int what) implements CustomPacketPayload {
        public static final int ROAR = 100;
        public static final Type<Cue> TYPE = new Type<>(OnePieceMod.id("voilier_signal"));
        public static final StreamCodec<ByteBuf, Cue> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Cue::ship, ByteBufCodecs.VAR_INT, Cue::what, Cue::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client, pendant que le bateau avance : la place de tous les autres a bord, pour qu'ils ne glissent pas sur le pont. */
    public record Crew(int ship, int[] who, float[] at) implements CustomPacketPayload {
        public static final Type<Crew> TYPE = new Type<>(OnePieceMod.id("voilier_equipage"));
        public static final StreamCodec<ByteBuf, Crew> CODEC = StreamCodec.of((buf, crew) -> {
            ByteBufCodecs.VAR_INT.encode(buf, crew.ship);
            ByteBufCodecs.VAR_INT.encode(buf, crew.who.length);
            for (int i = 0; i < crew.who.length; i++) {
                ByteBufCodecs.VAR_INT.encode(buf, crew.who[i]);
                for (int k = 0; k < 3; k++) buf.writeFloat(crew.at[i * 3 + k]);
            }
        }, buf -> {
            int ship = ByteBufCodecs.VAR_INT.decode(buf), n = Math.min(256, ByteBufCodecs.VAR_INT.decode(buf));
            int[] who = new int[n];
            float[] at = new float[n * 3];
            for (int i = 0; i < n; i++) {
                who[i] = ByteBufCodecs.VAR_INT.decode(buf);
                for (int k = 0; k < 3; k++) at[i * 3 + k] = buf.readFloat();
            }
            return new Crew(ship, who, at);
        });
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : je paie le niveau suivant de cette amelioration (voir ShipRefit). */
    public record Refit(int ship, int what) implements CustomPacketPayload {
        public static final Type<Refit> TYPE = new Type<>(OnePieceMod.id("voilier_ameliore"));
        public static final StreamCodec<ByteBuf, Refit> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Refit::ship, ByteBufCodecs.VAR_INT, Refit::what, Refit::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Branches par le client (ShipClient). */
    public static Consumer<Place> onPlace = place -> { };
    public static Consumer<Crew> onCrew = crew -> { };
    public static Consumer<Cue> onCue = cue -> { };

    public static void register(PayloadRegistrar registrar) {
        registrar.playToServer(Helm.TYPE, Helm.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player && player.level().getEntity(payload.ship()) instanceof ShipEntity ship) ship.steer(player, payload.keys());
        }));
        registrar.playToServer(Use.TYPE, Use.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player && player.level().getEntity(payload.ship()) instanceof ShipEntity ship) ship.use(player, payload.zone());
        }));
        registrar.playToServer(Refit.TYPE, Refit.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player && player.level().getEntity(payload.ship()) instanceof ShipEntity ship) ShipRefit.buy(player, ship, payload.what());
        }));
        registrar.playToServer(Step.TYPE, Step.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (!(ctx.player() instanceof ServerPlayer player)) return;
            if (payload.ship() >= 0 && player.level().getEntity(payload.ship()) instanceof ShipEntity ship) ship.report(player, payload);
            else ShipDeck.rise(player);
        }));
        registrar.playToClient(Place.TYPE, Place.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> onPlace.accept(payload)));
        registrar.playToClient(Crew.TYPE, Crew.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> onCrew.accept(payload)));
        registrar.playToClient(Cue.TYPE, Cue.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> onCue.accept(payload)));
    }

    private ShipNet() {}
}
