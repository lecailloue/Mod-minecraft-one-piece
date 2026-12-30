package net.lecailloue.onepiece.world;

import com.google.gson.JsonObject;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * Les arbres sculptes d'Elyshimasi (tools/vege/sculpte.py). Un arbre est coupe en morceaux d'un bloc ; chaque morceau garde ses petites faces, d'un quart de bloc au moins.
 * onepiece_arbres.bin.gz : pour chaque arbre son nom et ses morceaux ; pour chaque morceau sa boite, puis trois octets par face (cote et plan, rectangle, matiere et ton).
 */
public final class Arbres {
    /** faces : trois octets par face. boite : x0 x1 y0 y1 z0 z1 en quarts de bloc. dur : du bois, on s'y cogne. */
    public record Morceau(byte[] faces, byte[] boite, boolean dur) {}

    private static Map<String, Morceau[]> tous;

    public static synchronized Morceau[] de(String nom) {
        if (tous == null) {
            Map<String, Morceau[]> m = new HashMap<>();
            try (var file = Arbres.class.getResourceAsStream("/onepiece_arbres.bin.gz"); var in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(file)))) {
                for (int n = in.readInt(); n > 0; n--) {
                    String s = in.readUTF();
                    Morceau[] l = new Morceau[in.readInt()];
                    for (int i = 0; i < l.length; i++) {
                        byte[] b = new byte[6];
                        in.readFully(b);
                        boolean dur = in.readBoolean();
                        byte[] f = new byte[in.readUnsignedShort() * 3];
                        in.readFully(f);
                        l[i] = new Morceau(f, b, dur);
                    }
                    m.put(s, l);
                }
            } catch (IOException e) {
                throw new IllegalStateException("onepiece_arbres.bin.gz illisible", e);
            }
            tous = m;
        }
        return tous.get(nom);
    }

    /** Un bloc = 256 morceaux au plus d'un arbre, tournes de zero a trois quarts de tour. */
    public static final class Bloc extends Block {
        private static final IntegerProperty A = IntegerProperty.create("a", 0, 15);
        private static final Map<Integer, IntegerProperty> B = new HashMap<>(), TOUR = new HashMap<>();
        /** Le constructeur de Block demande les proprietes avant que les champs existent. */
        private static IntegerProperty enB, enTour;
        private static boolean enEau;

        public final String arbre;
        public final int debut;
        private final IntegerProperty b, tour;
        private final Morceau[] tout;
        private final VoxelShape[] formes;

        private Bloc(Properties properties, JsonObject o, IntegerProperty b, IntegerProperty tour) {
            super(properties);
            arbre = o.get("arbre").getAsString();
            debut = o.get("debut").getAsInt();
            this.b = b;
            this.tour = tour;
            tout = de(arbre);
            formes = new VoxelShape[1024];
            if (defaultBlockState().hasProperty(BlockStateProperties.WATERLOGGED)) registerDefaultState(defaultBlockState().setValue(BlockStateProperties.WATERLOGGED, false));
        }

        static synchronized Bloc cree(Properties properties, JsonObject o) {
            int n = o.get("nombre").getAsInt(), t = o.get("tours").getAsInt();
            enB = B.computeIfAbsent(Math.max(1, (n - 1) / 16), k -> IntegerProperty.create("b", 0, k));
            enTour = t == 1 ? null : TOUR.computeIfAbsent(t, k -> IntegerProperty.create("tour", 0, k - 1));
            enEau = o.get("eau").getAsBoolean();
            return new Bloc(properties, o, enB, enTour);
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(A, enB);
            if (enTour != null) builder.add(enTour);
            if (enEau) builder.add(BlockStateProperties.WATERLOGGED);
        }

        /** Les vestiges engloutis (temples en ruine) : l'eau remplit ce que la pierre laisse vide. */
        @Override
        protected FluidState getFluidState(BlockState state) {
            return state.hasProperty(BlockStateProperties.WATERLOGGED) && state.getValue(BlockStateProperties.WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(state);
        }

        public int tour(BlockState state) { return tour == null ? 0 : state.getValue(tour); }

        public Morceau morceau(BlockState state) {
            int i = debut + state.getValue(b) * 16 + state.getValue(A);
            return i < tout.length ? tout[i] : null;
        }

        private VoxelShape forme(BlockState state) {
            int i = (state.getValue(b) * 16 + state.getValue(A)) * 4 + tour(state);
            VoxelShape f = formes[i];
            if (f == null) {
                Morceau m = morceau(state);
                if (m == null) f = Shapes.block();
                else {
                    double x0 = m.boite[0] / 4D, x1 = m.boite[1] / 4D, z0 = m.boite[4] / 4D, z1 = m.boite[5] / 4D;
                    for (int t = tour(state); t > 0; t--) {   // un quart de tour : (x, z) devient (1 - z, x)
                        double a = 1 - z1, c = 1 - z0;
                        z0 = x0;
                        z1 = x1;
                        x0 = a;
                        x1 = c;
                    }
                    f = Shapes.box(x0, m.boite[2] / 4D, z0, x1, m.boite[3] / 4D, z1);
                }
                formes[i] = f;
            }
            return f;
        }

        @Override
        protected BlockState rotate(BlockState state, Rotation rotation) { return tour == null || tour.getPossibleValues().size() < 4 ? state : state.setValue(tour, (state.getValue(tour) + rotation.ordinal()) % 4); }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return forme(state); }

        @Override
        protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            Morceau m = morceau(state);
            return m != null && m.dur ? forme(state) : Shapes.empty();
        }

        @Override
        protected int getLightBlock(BlockState state, BlockGetter level, BlockPos pos) { return 0; }

        @Override
        protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) { return 1; }

        @Override
        protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) { return true; }
    }

    private Arbres() {}
}
