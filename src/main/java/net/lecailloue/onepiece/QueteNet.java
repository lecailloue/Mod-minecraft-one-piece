package net.lecailloue.onepiece;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/** Ce que les habitants et les missions se disent a travers le reseau. */
public final class QueteNet {
    /** Serveur vers client : quelqu'un nous parle. missions : "id:etat", dans l'ordre ; gain : la mission dont on vient de toucher la recompense, ou "". */
    public record Dialogue(int entite, String phrase, boolean boutique, List<String> missions, String gain) implements CustomPacketPayload {
        public static final Type<Dialogue> TYPE = new Type<>(OnePieceMod.id("dialogue"));
        public static final StreamCodec<ByteBuf, Dialogue> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Dialogue::entite, ByteBufCodecs.STRING_UTF8, Dialogue::phrase, ByteBufCodecs.BOOL, Dialogue::boutique,
                ByteBufCodecs.STRING_UTF8.apply(ByteBufCodecs.list()), Dialogue::missions, ByteBufCodecs.STRING_UTF8, Dialogue::gain, Dialogue::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Serveur vers client : ou en sont ses missions (world/Quetes dit ce que veut dire chaque nombre). */
    public record Suivi(Map<String, Integer> etats) implements CustomPacketPayload {
        public static final Type<Suivi> TYPE = new Type<>(OnePieceMod.id("quetes"));
        public static final StreamCodec<ByteBuf, Suivi> CODEC = StreamCodec.composite(ByteBufCodecs.map(HashMap::new, ByteBufCodecs.STRING_UTF8, ByteBufCodecs.VAR_INT), Suivi::etats, Suivi::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Client vers serveur : ce qu'on repond. */
    public record Choix(int entite, String geste, String mission) implements CustomPacketPayload {
        public static final Type<Choix> TYPE = new Type<>(OnePieceMod.id("choix"));
        public static final StreamCodec<ByteBuf, Choix> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Choix::entite, ByteBufCodecs.stringUtf8(32), Choix::geste, ByteBufCodecs.stringUtf8(32), Choix::mission, Choix::new);
        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** Remplis par le client (client/QueteClient). */
    public static Consumer<Dialogue> surDialogue = d -> {};
    public static Consumer<Suivi> surSuivi = s -> {};

    static void register(PayloadRegistrar registrar) {
        registrar.playToClient(Dialogue.TYPE, Dialogue.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> surDialogue.accept(payload)));
        registrar.playToClient(Suivi.TYPE, Suivi.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> surSuivi.accept(payload)));
        registrar.playToServer(Choix.TYPE, Choix.CODEC, (payload, ctx) -> ctx.enqueueWork(() -> {
            if (ctx.player() instanceof ServerPlayer player) net.lecailloue.onepiece.world.Quetes.choisit(player, payload.entite(), payload.geste(), payload.mission());
        }));
    }

    private QueteNet() {}
}
