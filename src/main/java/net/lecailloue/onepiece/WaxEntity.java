package net.lecailloue.onepiece;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;

/**
 * La cire de Mr. 3 qui prend forme : harpon, entrave, mur, doubles, gateau, statues et eclaboussures. WaxForm la deplace et fait les
 * degats ; elle ne fait que se montrer, puis s'en va a son heure. Le dessin est dans WaxRenderer.
 */
public class WaxEntity extends PowerEntity {
    public enum Kind { HARPOON, LOCK, WALL, TWIN, CAKE, STATUE, SPLASH }

    /** En ticks : le vol de la cire avant l'entrave, puis combien de temps reste chaque chose. */
    public static final int FLY = 6, LOCK_TIME = 88, WALL_TIME = 300, TWIN_TIME = 200, CAKE_TIME = 170, SPLASH_TIME = 12, BURST = 10;

    private int end;
    /** Cote client : quand chaque bloc du mur est apparu, quand il a disparu, et quand ce double a eclate. */
    public final Map<BlockPos, Integer> born = new HashMap<>(), gone = new HashMap<>();
    public int burstAt = -1;

    public WaxEntity(EntityType<? extends WaxEntity> type, Level level) { super(type, level); }

    /**
     * "value" : la taille (eclaboussure), la portee (gateau) ou la demi-largeur (mur). "aux" : la cible (entrave, statue), l'angle en
     * milliemes de degre (mur), ou 1 quand un double eclate.
     */
    static WaxEntity show(ServerPlayer owner, Kind kind, Vec3 pos, Vec3 direction, float value, int aux, int time) {
        WaxEntity wax = new WaxEntity(OnePieceMod.WAX.get(), owner.level());
        wax.init(owner, kind.ordinal(), pos, direction);
        wax.setValue(value);
        wax.setAux(aux);
        wax.end = time;
        owner.level().addFreshEntity(wax);
        return wax;
    }

    /** La cire gicle et retombe. */
    static void splash(ServerPlayer owner, Vec3 pos, float size) { show(owner, Kind.SPLASH, pos, new Vec3(0, 0, 1), size, 0, SPLASH_TIME); }

    public Kind kind() { return Kind.values()[kindId()]; }

    void at(Vec3 pos) { setPos(pos.x, pos.y, pos.z); }

    /** Le double eclate, et disparait quand ses morceaux sont retombes. */
    void burst() {
        setAux(1);
        end = tickCount + BURST;
    }

    @Override
    protected boolean detached() { return true; }

    @Override
    protected void act() { if (tickCount > end) discard(); }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        if (kind() == Kind.TWIN && aux() == 1 && burstAt < 0) burstAt = tickCount;
        if (kind() == Kind.WALL) watch();
    }

    /** Cote client : quels blocs de cire du mur sont debout ? Les memes colonnes que dans WaxForm. */
    private void watch() {
        Vec3 dir = Vec3.directionFromRotation(0, aux() / 1000F), side = new Vec3(-dir.z, 0, dir.x);
        int floor = Mth.floor(getY());
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (double u = -value(); u <= value(); u += 0.5) {
            Vec3 p = position().add(dir.scale(WaxForm.WALL_AHEAD)).add(side.scale(u));
            for (int k = 0; k < 4; k++) {
                // un arrondi pres
                int x = Mth.floor(p.x + ((k & 1) == 0 ? -0.02 : 0.02)), z = Mth.floor(p.z + (k < 2 ? -0.02 : 0.02));
                for (int y = floor - 7; y <= floor + 12; y++) {
                    pos.set(x, y, z);
                    if (level().getBlockState(pos).is(WaxForm.WAX.getBlock())) {
                        born.putIfAbsent(pos.immutable(), tickCount);
                        gone.remove(pos);
                    } else if (born.containsKey(pos)) gone.putIfAbsent(pos.immutable(), tickCount);
                }
            }
        }
    }
}
