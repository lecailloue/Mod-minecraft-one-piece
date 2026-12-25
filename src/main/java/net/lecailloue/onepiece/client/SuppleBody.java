package net.lecailloue.onepiece.client;

/**
 * Le corps souple : le joueur, avec son propre skin, mais avec des coudes, des genoux, des chevilles et une taille qui plient. Chaque pixel du
 * skin est une facette d'un maillage : rien n'est repeint, les proportions sont celles du jeu, seuls les bras et les epaules sont un peu plus
 * muscles. On donne une pose (ou sont les hanches, les pieds et les mains : voir Stance) et le reste suit. Que du calcul, sans rien du jeu.
 * Reperes : en pixels du skin (le joueur en fait 32 de haut), l'avant est -Z, la droite du joueur +X, le haut +Y, les pieds a zero.
 */
final class SuppleBody {
    static final int HEAD = 0, TORSO = 1, RIGHT_ARM = 2, LEFT_ARM = 3, RIGHT_LEG = 4, LEFT_LEG = 5, PARTS = 6;
    private static final int ROWS = 12;
    /** Le pivot, le milieu du pli et le poignet (ou la cheville), en rangees depuis le haut du membre ; et la demi-longueur du pli. */
    private static final float SHOULDER = 2, ELBOW = 6, WRIST = 9.6F, HIP = 0.4F, KNEE = 6, ANKLE = 9.4F, FOLD = 2.1F;
    /** Jusqu'ou un membre de caoutchouc s'allonge pour atteindre son but. */
    private static final float STRETCH = 1.3F;

    /** De combien chaque rangee est plus large que dans le jeu : cote, avant-arriere, et decalage vers l'avant. */
    private static final float[][] ARM = {
            {0.70F, 1.10F, 1.25F, 1.27F, 1.21F, 1.08F, 1.00F, 1.12F, 1.15F, 1.04F, 0.97F, 1.10F, 1.04F},
            {0.72F, 1.12F, 1.25F, 1.27F, 1.26F, 1.13F, 1.02F, 1.14F, 1.17F, 1.05F, 0.97F, 1.12F, 1.06F},
            {0, 0, 0, 0.10F, 0.20F, 0.12F, 0, 0, 0, 0, 0, 0, 0}},
            CHEST = {
            {0.93F, 1.05F, 1.09F, 1.09F, 1.07F, 1.04F, 1.00F, 0.97F, 0.95F, 0.95F, 0.97F, 1.00F, 0.98F},
            {0.84F, 1.10F, 1.20F, 1.24F, 1.22F, 1.13F, 1.05F, 1.00F, 0.98F, 0.98F, 1.00F, 1.03F, 0.98F},
            {0, 0, 0.10F, 0.16F, 0.14F, 0.06F, 0, 0, 0, 0, 0, 0, 0}},
            LEG = {
            {0.94F, 1.05F, 1.09F, 1.09F, 1.06F, 1.02F, 1.00F, 1.02F, 1.04F, 1.01F, 1.02F, 1.08F, 1.08F},
            {0.94F, 1.06F, 1.10F, 1.10F, 1.07F, 1.03F, 1.02F, 1.05F, 1.06F, 1.02F, 1.08F, 1.20F, 1.20F},
            {0, 0, 0.05F, 0.06F, 0.05F, 0, 0, -0.08F, -0.08F, 0, 0.16F, 0.36F, 0.36F}};

    /** Ou sont les membres dans le skin : coin de la peau, coin de la couche du dessus. */
    private static final int[][] SKIN = {{0, 0, 32, 0}, {16, 16, 16, 32}, {40, 16, 40, 32}, {32, 48, 48, 48}, {0, 16, 0, 32}, {16, 48, 0, 48}};
    /** Les memes dans une texture d'armure (la gauche y est la droite retournee). */
    private static final int[][] PLATE = {{0, 0}, {16, 16}, {40, 16}, {40, 16}, {0, 16}, {0, 16}};

    /** Recoit les facettes : quatre coins (x, y, z), leurs places dans la texture (0 a 1), et vers ou regarde la facette. Les tableaux resservent. */
    interface Sink { void quad(float[] xyz, float[] uv, float nx, float ny, float nz); }

    /**
     * Une pose. Hanches (ou, et tournees comment), taille (de combien le haut du dos s'incline en plus), tete ; puis pour chaque main et chaque
     * pied (droite, gauche) : ou est son bout, comment il est tourne, et vers ou pointe le coude ou le genou. Les angles sont en degres : pencher
     * (positif : vers l'avant), tourner (positif : vers la gauche du joueur), rouler (positif : vers sa droite). Enfin de combien les bras et les
     * jambes s'allongent (c'est du caoutchouc ; 0 : pas du tout), et ce que font les mains : FRONT, BACK ou OPEN.
     */
    static final class Stance {
        static final int HIPS = 0, LEAN = 3, WAIST = 6, HEAD = 9, HANDS = 12, FEET = 30, LONG = 48, GRIP = 50, SIZE = 52;
        /** Le poing ferme, doigts replies vers l'avant du bras ou vers l'arriere (la paume d'un coup de poing regarde le sol) ; la main ouverte. */
        static final int FRONT = 0, BACK = 1, OPEN = 2;
        final float[] v = new float[SIZE];

        Stance set(int at, float x, float y, float z) {
            v[at] = x;
            v[at + 1] = y;
            v[at + 2] = z;
            return this;
        }

        Stance add(int at, float x, float y, float z) { return set(at, v[at] + x, v[at + 1] + y, v[at + 2] + z); }

        /** side : 0 la droite, 1 la gauche. */
        Stance hand(int side, float x, float y, float z, float pitch, float yaw, float roll, float elbowX, float elbowY, float elbowZ) {
            int at = HANDS + side * 9;
            return set(at, x, y, z).set(at + 3, pitch, yaw, roll).set(at + 6, elbowX, elbowY, elbowZ);
        }

        Stance foot(int side, float x, float y, float z, float pitch, float yaw, float roll, float kneeX, float kneeY, float kneeZ) {
            int at = FEET + side * 9;
            return set(at, x, y, z).set(at + 3, pitch, yaw, roll).set(at + 6, kneeX, kneeY, kneeZ);
        }

        Stance longer(float arms, float legs) {
            v[LONG] = arms;
            v[LONG + 1] = legs;
            return this;
        }

        Stance grip(int right, int left) {
            v[GRIP] = right;
            v[GRIP + 1] = left;
            return this;
        }

        /** Avance vers cette autre pose (0 : rien, 1 : tout a fait). */
        Stance toward(Stance to, float t) {
            for (int i = 0; i < SIZE; i++) v[i] += (to.v[i] - v[i]) * t;
            return this;
        }

        /** Seulement le haut du corps : la taille, la tete et les bras. */
        Stance upper(Stance to, float t) {
            for (int i = WAIST; i < FEET; i++) v[i] += (to.v[i] - v[i]) * t;
            for (int i : new int[]{LONG, GRIP, GRIP + 1}) v[i] += (to.v[i] - v[i]) * t;
            return this;
        }

        /** La meme pose, vue dans un miroir : la droite devient la gauche. */
        Stance mirror() {
            Stance m = new Stance();
            System.arraycopy(v, LONG, m.v, LONG, 2);
            m.v[GRIP] = v[GRIP + 1];
            m.v[GRIP + 1] = v[GRIP];
            for (int i = 0; i < LONG; i += 3) {
                int from = i < HANDS ? i : i < FEET ? HANDS + (i - HANDS + 9) % 18 : FEET + (i - FEET + 9) % 18, kind = i < HANDS ? i / 3 : (i - HANDS) / 3 % 3 == 1 ? 1 : 0;
                boolean angles = i < HANDS ? kind > 0 : kind == 1;
                m.v[i] = angles ? v[from] : -v[from];
                m.v[i + 1] = angles ? -v[from + 1] : v[from + 1];
                m.v[i + 2] = angles ? -v[from + 2] : v[from + 2];
            }
            return m;
        }
    }

    // ------------------------------------------------------------------ rotations (x, y, z, w)

    static float[] turn(float x, float y, float z, float degrees) {
        double a = Math.toRadians(degrees) / 2, s = Math.sin(a);
        return new float[]{(float) (x * s), (float) (y * s), (float) (z * s), (float) Math.cos(a)};
    }

    static float[] times(float[] a, float[] b) {
        return new float[]{a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
                a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]};
    }

    static float[] spin(float[] q, float x, float y, float z) {
        float tx = 2 * (q[1] * z - q[2] * y), ty = 2 * (q[2] * x - q[0] * z), tz = 2 * (q[0] * y - q[1] * x);
        return new float[]{x + q[3] * tx + q[1] * tz - q[2] * ty, y + q[3] * ty + q[2] * tx - q[0] * tz, z + q[3] * tz + q[0] * ty - q[1] * tx};
    }

    static float[] between(float[] a, float[] b, float t) {
        float dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], s = dot < 0 ? -1 : 1, n = 0;
        // presque pareilles : un simple melange suffit ; sinon on suit l'arc
        double w0 = 1 - t, w1 = t, c = Math.abs(dot);
        if (c < 0.995) {
            double a0 = Math.acos(c), sin = Math.sin(a0);
            w0 = Math.sin((1 - t) * a0) / sin;
            w1 = Math.sin(t * a0) / sin;
        }
        float[] q = new float[4];
        for (int i = 0; i < 4; i++) {
            q[i] = (float) (a[i] * w0 + s * b[i] * w1);
            n += q[i] * q[i];
        }
        n = (float) (1 / Math.sqrt(n));
        for (int i = 0; i < 4; i++) q[i] *= n;
        return q;
    }

    /** Pencher vers l'avant, tourner vers la gauche, rouler vers la droite. */
    static float[] angles(float pitch, float yaw, float roll) { return times(turn(0, 1, 0, yaw), times(turn(0, 0, 1, -roll), turn(1, 0, 0, -pitch))); }

    /** La rotation dont voici les axes (a angle droit). */
    static float[] basis(float[] x, float[] y, float[] z) {
        float t = x[0] + y[1] + z[2], s;
        if (t > 0) {
            s = (float) Math.sqrt(t + 1) * 2;
            return new float[]{(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4};
        }
        if (x[0] > y[1] && x[0] > z[2]) {
            s = (float) Math.sqrt(1 + x[0] - y[1] - z[2]) * 2;
            return new float[]{s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s};
        }
        if (y[1] > z[2]) {
            s = (float) Math.sqrt(1 + y[1] - x[0] - z[2]) * 2;
            return new float[]{(y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s};
        }
        s = (float) Math.sqrt(1 + z[2] - x[0] - y[1]) * 2;
        return new float[]{(z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s};
    }

    private static float dot(float[] a, float[] b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

    private static float[] cross(float[] a, float[] b) { return new float[]{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; }

    private static float[] unit(float x, float y, float z) {
        float n = (float) Math.sqrt(x * x + y * y + z * z);
        return n < 1e-5F ? new float[]{0, -1, 0} : new float[]{x / n, y / n, z / n};
    }

    static float smooth(float x) {
        x = Math.max(0, Math.min(1, x));
        return x * x * (3 - 2 * x);
    }

    // ------------------------------------------------------------------ poser le corps

    /** Chaque morceau : le centre et la rotation de ses rangees, de haut en bas. */
    final float[][][] at = new float[PARTS][ROWS + 1][3], turned = new float[PARTS][ROWS + 1][4];
    private final boolean slim;
    /** De combien les mains et les pieds sont plus gros : un poing geant au bout d'un bras qui s'evase depuis l'epaule. */
    private float thick = 1;
    /** De combien les muscles ressortent : 1 pour la seconde forme, plus pour la Fulgurance. */
    float bulk = 1;

    /** slim : un skin a bras fins (trois pixels). "look" : ou regarde la tete par rapport au corps (tourner a gauche, lever), en degres. */
    SuppleBody(Stance pose, boolean slim, float lookYaw, float lookPitch) {
        this.slim = slim;
        float[] v = pose.v, hips = angles(v[3], v[4], v[5]), waist = angles(v[6], v[7], v[8]);
        // le dos, des hanches a la nuque
        float[] c = {v[0], v[1], v[2]};
        for (int row = ROWS; row >= 0; row--) {
            float[] q = times(hips, between(new float[]{0, 0, 0, 1}, waist, smooth((ROWS - row) / 9F)));
            if (row < ROWS) {
                float[] up = spin(q, 0, 1, 0);
                for (int k = 0; k < 3; k++) c[k] += up[k];
            }
            at[TORSO][row] = c.clone();
            turned[TORSO][row] = q;
        }
        // la tete regarde ou regarde le joueur, quel que soit le dos
        at[HEAD][0] = add(at[TORSO][0], spin(turned[TORSO][0], 0, -0.7F, 0));
        turned[HEAD][0] = times(turn(0, 1, 0, lookYaw + v[10]), times(turn(0, 0, 1, -v[11]), turn(1, 0, 0, lookPitch - v[9])));
        for (int side = 0; side < 2; side++) {
            float s = side == 0 ? 1 : -1, half = slim ? 1.5F : 2;
            int h = Stance.HANDS + side * 9, f = Stance.FEET + side * 9;
            grip[side] = Math.round(v[Stance.GRIP + side]);
            limb(RIGHT_ARM + side, add(at[TORSO][2], spin(turned[TORSO][2], s * (4.1F + half), 0.2F, 0)), v, h, SHOULDER, ELBOW, WRIST, -1, 1 + v[Stance.LONG]);
            limb(RIGHT_LEG + side, add(at[TORSO][ROWS], spin(turned[TORSO][ROWS], s * 2, 0.4F, 0)), v, f, HIP, KNEE, ANKLE, 1, 1 + v[Stance.LONG + 1]);
        }
    }

    /** Un seul membre, accroche a "root" ; son bout est celui de la pose. */
    SuppleBody(Stance pose, boolean slim, float thick, int part, float... root) {
        this.slim = slim;
        this.thick = thick;
        boolean arm = part < RIGHT_LEG;
        int side = part - (arm ? RIGHT_ARM : RIGHT_LEG);
        grip[side] = Math.round(pose.v[Stance.GRIP + side]);
        if (arm) limb(part, root, pose.v, Stance.HANDS + side * 9, SHOULDER, ELBOW, WRIST, -1, 1 + pose.v[Stance.LONG]);
        else limb(part, root, pose.v, Stance.FEET + side * 9, HIP, KNEE, ANKLE, 1, 1 + pose.v[Stance.LONG + 1]);
    }

    /** Un bras ou une jambe, de l'origine jusqu'a ce point, le poing ou le pied dans le prolongement et "thick" fois plus gros ; "bend" : de combien il reste plie. */
    static SuppleBody stretched(int part, boolean slim, float x, float y, float z, float thick, float bend) {
        boolean arm = part < RIGHT_LEG;
        int side = part - (arm ? RIGHT_ARM : RIGHT_LEG);
        float far = Math.max(1, (float) Math.sqrt(x * x + y * y + z * z)), pitch = -90 - (float) Math.toDegrees(Math.asin(Math.max(-1, Math.min(1, y / far)))), turn = (float) Math.toDegrees(Math.atan2(-x, -z));
        Stance s = new Stance().grip(Stance.BACK, Stance.BACK);
        if (arm) s.hand(side, x, y, z, pitch, turn, 0, side == 0 ? 0.4F : -0.4F, -1, 0.1F).longer(Math.max(-0.7F, (far - (ROWS - WRIST) * thick) / (WRIST - SHOULDER) - 1 + bend), 0);
        else s.foot(side, x, y, z, pitch, turn, 0, 0, 1, 0).longer(0, Math.max(-0.7F, (far - (ROWS - ANKLE) * thick) / (ANKLE - HIP) - 1 + bend));
        return new SuppleBody(s, slim, thick, part, 0, 0, 0);
    }

    private static float[] add(float[] a, float[] b) { return new float[]{a[0] + b[0], a[1] + b[1], a[2] + b[2]}; }

    /** De combien le membre a plie a cette rangee, pour un pli de "bend" radians. */
    private static double fold(float row, float joint, double bend) { return bend * smooth((row - joint + FOLD) / (2 * FOLD)); }

    /** Le bout du membre depuis son pivot, dans son plan : vers le pli, et vers le bas. */
    private static double[] reach(float from, float joint, float to, double bend) {
        double f = 0, d = 0;
        for (float r = from; r < to - 1e-3F; r += 0.4F) {
            float step = Math.min(0.4F, to - r);
            double a = fold(r + step / 2, joint, bend);
            f += Math.sin(a) * step;
            d += Math.cos(a) * step;
        }
        return new double[]{f, d};
    }

    /** Un bras (sense -1 : il plie vers l'avant) ou une jambe (1 : vers l'arriere) dont le bout va ou on le demande ; coude ou genou vers "pole". */
    private void limb(int part, float[] root, float[] v, int o, float pivot, float joint, float wrist, int sense, float length) {
        float[] end = angles(v[o + 3], v[o + 4], v[o + 5]), tip = {v[o], v[o + 1], v[o + 2]}, to = add(tip, spin(end, 0, (ROWS - wrist) * thick, 0));
        float[] way = {to[0] - root[0], to[1] - root[1], to[2] - root[2]};
        float far = (float) Math.sqrt(dot(way, way)) / length, straight = wrist - pivot, stretch = length * Math.max(1, Math.min(STRETCH, far / straight));
        way = unit(way[0], way[1], way[2]);
        // le pli qui donne la bonne distance
        double low = 0, high = Math.toRadians(168), bend = 0;
        if (far < straight) {
            for (int i = 0; i < 14; i++) {
                bend = (low + high) / 2;
                double[] e = reach(pivot, joint, wrist, bend);
                if (Math.hypot(e[0], e[1]) > far) low = bend;
                else high = bend;
            }
        }
        double[] e = reach(pivot, joint, wrist, bend);
        double tilt = Math.atan2(e[0], e[1]), cos = Math.cos(tilt), sin = Math.sin(tilt);
        // le cote ou le membre se replie : a l'oppose du coude
        float along = v[o + 6] * way[0] + v[o + 7] * way[1] + v[o + 8] * way[2];
        float[] in = unit(way[0] * along - v[o + 6], way[1] * along - v[o + 7], way[2] * along - v[o + 8]);
        if (Math.abs(dot(in, way)) > 0.5F) in = unit(0, 0, sense);
        float[] down = new float[3], fore = new float[3];
        for (int k = 0; k < 3; k++) {
            down[k] = (float) (way[k] * cos - in[k] * sin);
            fore[k] = (float) (in[k] * cos + way[k] * sin);
        }
        float[][] places = at[part], turns = turned[part];
        float[] c = root.clone(), last = null;
        // de combien la main est tournee sur elle-meme : tout l'avant-bras le partage
        float twist = 0;
        for (int pass = 0; pass < 2; pass++) {
            c = root.clone();
            float r = pivot;
            for (int row = (int) Math.ceil(pivot); row <= ROWS; row++) {
                while (r < row - 1e-3F && r < wrist - 1e-3F) {
                    float step = Math.min(Math.min(0.4F, row - r), wrist - r);
                    double a = fold(r + step / 2, joint, bend);
                    for (int k = 0; k < 3; k++) c[k] += (float) (down[k] * Math.cos(a) + fore[k] * Math.sin(a)) * step * stretch;
                    r += step;
                }
                float[] q = frame(down, fore, fold(Math.min(row, wrist), joint, bend), sense);
                if (row <= wrist) {
                    q = times(q, turn(0, 1, 0, twist * smooth((row - joint) / (wrist - joint))));
                    last = q;
                } else {
                    float[] hand = between(times(frame(down, fore, fold(wrist, joint, bend), sense), turn(0, 1, 0, twist)), end, smooth((row - wrist + 0.4F) / 1.5F));
                    float[] d = spin(hand, 0, -1, 0);
                    float step = (row - Math.max(wrist, row - 1)) * thick;
                    for (int k = 0; k < 3; k++) c[k] += d[k] * step;
                    q = hand;
                }
                places[row] = c.clone();
                turns[row] = q;
            }
            if (pass == 0) {
                float[] low1 = frame(down, fore, fold(wrist, joint, bend), sense), x = spin(low1, 1, 0, 0), z = spin(low1, 0, 0, 1), want = spin(end, 1, 0, 0);
                twist = (float) Math.toDegrees(Math.atan2(-dot(want, z), dot(want, x)));
            }
        }
        // au-dessus du pivot : l'epaule
        float[] q = frame(down, fore, 0, sense), up = spin(q, 0, 1, 0);
        for (int row = 0; row < pivot; row++) {
            places[row] = new float[]{root[0] + up[0] * (pivot - row), root[1] + up[1] * (pivot - row), root[2] + up[2] * (pivot - row)};
            turns[row] = q;
        }
        // le petit ecart qui reste au bout se partage sur la main
        if (far <= straight * STRETCH) {
            float[] gap = {tip[0] - places[ROWS][0], tip[1] - places[ROWS][1], tip[2] - places[ROWS][2]};
            for (int row = (int) joint; row <= ROWS; row++) {
                float part1 = smooth((row - joint) / (ROWS - joint));
                for (int k = 0; k < 3; k++) places[row][k] += gap[k] * part1;
            }
        }
    }

    private static float[] frame(float[] down, float[] fore, double a, int sense) {
        float[] y = new float[3], z = new float[3];
        for (int k = 0; k < 3; k++) {
            y[k] = (float) -(down[k] * Math.cos(a) + fore[k] * Math.sin(a));
            z[k] = (float) (fore[k] * Math.cos(a) - down[k] * Math.sin(a)) * sense;
        }
        return basis(cross(y, z), y, z);
    }

    // ------------------------------------------------------------------ la surface

    /** Pour chaque rangee : ses trois axes (la droite, le haut, l'arriere), a plat. */
    private final float[][][] axes = new float[PARTS][ROWS + 1][];
    /** Le meme quadrilatere sert a toutes les facettes : le receveur doit le lire tout de suite. */
    private final float[] xyz = new float[12], uvs = new float[8];
    private static final int RING = 24;
    private final float[] grid = new float[(ROWS + 1) * (RING + 1) * 3];

    private float width(int part) { return part == TORSO ? 4 : part < RIGHT_LEG && slim ? 1.5F : 2; }

    private float[] axes(int part, int row) {
        if (axes[part][row] == null) {
            float[] q = turned[part][row], x = spin(q, 1, 0, 0), y = spin(q, 0, 1, 0), z = spin(q, 0, 0, 1);
            axes[part][row] = new float[]{x[0], x[1], x[2], y[0], y[1], y[2], z[0], z[1], z[2]};
        }
        return axes[part][row];
    }

    /** De combien cette rangee est plus grosse : l'epaule reste normale. */
    private float fat(int part, int row) { return thick == 1 || part < RIGHT_ARM ? 1 : 1 + (thick - 1) * smooth(row / (part < RIGHT_LEG ? WRIST : ANKLE)); }

    /** Le coin d'une section : x et z vont de -1 a 1 (la droite, l'arriere), "out" pixels hors de la peau ; range a partir de "to". */
    private void corner(int part, int row, float x, float z, float out, float[] to, int i) {
        float[][] shape = part == TORSO ? CHEST : part < RIGHT_LEG ? ARM : LEG;
        // les aretes sont adoucies : plus rond aux bras qu'au torse
        float round = 1 - (part == TORSO ? 0.09F : part < RIGHT_LEG ? 0.17F : 0.13F) * x * x * z * z, fat = fat(part, row);
        if (fat != 1) out *= (float) Math.pow(fat, 0.7);
        float side = shape[0][row], deep = shape[1][row];
        if (bulk != 1 && part < RIGHT_LEG) {
            side = 1 + (side - 1) * bulk;
            deep = 1 + (deep - 1) * bulk;
        }
        place(part, row, x * (width(part) * side * fat + out) * round, row == 0 ? out : row == ROWS ? -out : 0, z * (2 * deep * fat + out) * round - shape[2][row] * fat, to, i);
    }

    private void place(int part, int row, float x, float y, float z, float[] to, int i) {
        float[] a = axes(part, row), c = at[part][row];
        for (int k = 0; k < 3; k++) to[i + k] = c[k] + a[k] * x + a[3 + k] * y + a[6 + k] * z;
    }

    /** Un point d'un morceau, entre deux rangees. */
    float[] point(int part, float row, float x, float z, float out) {
        int r = Math.max(0, Math.min(ROWS - 1, (int) row));
        float t = Math.max(0, Math.min(1, row - r));
        float[] p = new float[6];
        corner(part, r, x, z, out, p, 0);
        corner(part, r + 1, x, z, out, p, 3);
        return new float[]{p[0] + (p[3] - p[0]) * t, p[1] + (p[4] - p[1]) * t, p[2] + (p[5] - p[2]) * t};
    }

    // ------------------------------------------------------------------ facettes

    /**
     * Donne toutes les facettes de ce morceau. "layer" : la couche du dessus du skin (veste, manches...), "out" pixels hors du corps. "seen" : les
     * pixels du skin (64 x 64) qui ne sont pas transparents, pour ne pas dessiner les autres ; null si on ne sait pas.
     */
    void skin(int part, boolean layer, float out, boolean[] seen, Sink sink) { skin(part, layer, out, ROWS, seen, sink); }

    /** Seulement jusqu'a cette rangee. */
    void skin(int part, boolean layer, float out, int to, boolean[] seen, Sink sink) {
        int[] uv = SKIN[part];
        part(part, uv[layer ? 2 : 0], uv[layer ? 3 : 1], 64, false, out, 0, to, layer ? seen : null, sink);
    }

    /** Quels morceaux ont quelque chose sur la couche du dessus : un chapeau, une veste, des manches... */
    static boolean[] worn(boolean[] seen) {
        boolean[] worn = new boolean[PARTS];
        for (int part = 0; part < PARTS; part++) {
            int u0 = SKIN[part][2], v0 = SKIN[part][3], w = part == HEAD ? 32 : part == TORSO ? 24 : 16, h = 16, count = 0;
            for (int v = v0; v < v0 + h; v++) for (int u = u0; u < u0 + w; u++) if (seen[v * 64 + u]) count++;
            worn[part] = count > 24;
        }
        return worn;
    }

    /** La meme chose avec une texture d'armure : la gauche est la droite retournee. */
    void plate(int part, int u, int v, float out, int from, int to, Sink sink) {
        part(part, u, v, 32, part == LEFT_ARM || part == LEFT_LEG, out, from, to, null, sink);
    }

    void plate(int part, float out, int from, int to, Sink sink) { plate(part, PLATE[part][0], PLATE[part][1], out, from, to, sink); }

    private void part(int part, int u0, int v0, float high, boolean mirror, float out, int from, int to, boolean[] seen, Sink sink) {
        if (part == HEAD) {
            head(u0, v0, high, out, seen, sink);
            return;
        }
        // une armure garde ses bras de quatre pixels, meme sur un skin fin
        int w = part == TORSO ? 8 : high == 64 && part < RIGHT_LEG && slim ? 3 : 4, d = 4, around = 2 * (w + d), line = (RING + 1) * 3;
        float m = mirror ? -1 : 1;
        for (int row = from; row <= to; row++) for (int s = 0; s <= around; s++) {
            // le tour d'une section, pixel par pixel : le cote droit de l'arriere vers l'avant, le devant, le cote gauche, le dos
            float x = s <= d ? 1 : s <= d + w ? 1 - 2F * (s - d) / w : s <= 2 * d + w ? -1 : -1 + 2F * (s - 2 * d - w) / w;
            float z = s <= d ? 1 - 2F * s / d : s <= d + w ? -1 : s <= 2 * d + w ? -1 + 2F * (s - d - w) / d : 1;
            corner(part, row, x * m, z, out, grid, row * line + s * 3);
        }
        for (int row = from; row < to; row++) for (int s = 0; s < around; s++) {
            if (seen != null && !seen[(v0 + d + row) * 64 + u0 + s]) continue;
            int a = row * line + s * 3, b = a + line;
            quad(sink, mirror, grid, a, grid, b, grid, b + 3, grid, a + 3, (u0 + s) / 64F, (v0 + d + row) / high, 1 / 64F, 1 / high);
        }
        float[] p = new float[12];
        for (int cap = 0; cap < 2; cap++) {
            int row = cap == 0 ? 0 : ROWS;
            if (cap == 0 ? from > 0 : to < ROWS) continue;
            for (int i = 0; i < w; i++) for (int j = 0; j < d; j++) {
                int u = u0 + d + cap * w + i, v = v0 + j;
                if (seen != null && !seen[v * 64 + u]) continue;
                float x0 = m * (1 - 2F * i / w), x1 = m * (1 - 2F * (i + 1) / w), z0 = 1 - 2F * j / d, z1 = 1 - 2F * (j + 1) / d;
                corner(part, row, x0, z0, out, p, 0);
                corner(part, row, x0, z1, out, p, 3);
                corner(part, row, x1, z1, out, p, 6);
                corner(part, row, x1, z0, out, p, 9);
                quad(sink, mirror != (cap == 1), p, 0, p, 3, p, 6, p, 9, u / 64F, v / high, 1 / 64F, 1 / high);
            }
        }
    }

    /** Les six faces de la tete : trois coins de chacune (en haut a gauche de l'image, en haut a droite, en bas a gauche), en signes, et sa place. */
    private static final int[][] FACES = {{1, 1, -1, -1, 1, -1, 1, -1, -1, 8, 8}, {-1, 1, 1, 1, 1, 1, -1, -1, 1, 24, 8}, {1, 1, 1, 1, 1, -1, 1, -1, 1, 0, 8},
            {-1, 1, -1, -1, 1, 1, -1, -1, -1, 16, 8}, {1, 1, 1, -1, 1, 1, 1, 1, -1, 8, 0}, {1, -1, 1, -1, -1, 1, 1, -1, -1, 16, 0}};

    /** La tete reste le cube du jeu ; quand on connait ses pixels, on ne donne que ceux qui se voient. */
    private void head(int u0, int v0, float high, float out, boolean[] seen, Sink sink) {
        float h = 4 + out;
        int n = seen == null ? 1 : 8;
        float[] p = new float[12];
        for (int f = 0; f < 6; f++) {
            int[] c = FACES[f];
            for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
                int u = u0 + c[9] + i, v = v0 + c[10] + j;
                if (seen != null && !seen[v * 64 + u]) continue;
                for (int k = 0; k < 4; k++) {
                    // haut gauche, bas gauche, bas droite, haut droite
                    float r = (i + (k > 1 ? 1 : 0)) / (float) n, b = (j + (k == 1 || k == 2 ? 1 : 0)) / (float) n;
                    float x = c[0] + (c[3] - c[0]) * r + (c[6] - c[0]) * b, y = c[1] + (c[4] - c[1]) * r + (c[7] - c[1]) * b, z = c[2] + (c[5] - c[2]) * r + (c[8] - c[2]) * b;
                    place(HEAD, 0, x * h, 4 + y * h, z * h, p, k * 3);
                }
                quad(sink, f == 5, p, 0, p, 3, p, 6, p, 9, u / 64F, v / high, 8F / n / 64, 8F / n / high);
            }
        }
    }

    /** Ce que fait la main au bout de ce bras. */
    private final int[] grip = new int[2];

    /** Les quatre doigts et le pouce, a la couleur des pixels de la main (ou du gant de la couche du dessus). */
    void fingers(int part, float out, boolean[] seen, Sink sink) {
        int side = part - RIGHT_ARM, hold = grip[side], w = slim ? 3 : 4, face = hold == Stance.BACK ? 1 : -1;
        float half = width(part) * ARM[0][11], deep = 2 * ARM[1][11];
        for (int i = 0; i < 4; i++) {
            // de droite a gauche du joueur, comme les pixels du devant ; les doigts du milieu depassent un peu
            float x = half * (0.75F - 0.5F * i), wide = half * 0.232F + out, far = i == 1 || i == 2 ? 0.62F : 0.48F, col = 4 + (i + 0.12F) * w / 4, wide1 = 0.76F * w / 4;
            if (hold == Stance.OPEN) {
                bone(part, x, wide, -1.5F - far - out, 0.3F, -deep * 0.42F - out, deep * 0.42F + out, col, 14.4F, wide1, 1.4F, seen, sink);
                bone(part, x, wide * 0.94F, -2.7F - far * 1.4F - out, -1.5F - far, -deep * 0.2F - out, deep * 0.56F + out, col, 13, wide1, 1.3F, seen, sink);
            } else {
                // le bout du poing, puis les doigts replies sur la paume
                bone(part, x, wide, -0.45F - out, 1.2F, face > 0 ? -deep * 0.6F : -deep - far - out, face > 0 ? deep + far + out : deep * 0.6F, col, 14.6F, wide1, 1.3F, seen, sink);
                bone(part, x, wide * 0.97F, 1.28F, 2.75F + out, face > 0 ? deep * 0.8F : -deep - far * 0.78F - out, face > 0 ? deep + far * 0.78F + out : -deep * 0.8F, col, 13.1F, wide1, 1.3F, seen, sink);
            }
        }
        // derriere les doigts, la main : on ne voit pas a travers
        if (hold != Stance.OPEN) bone(part, 0, half * 0.95F, -0.2F, 2.6F, face > 0 ? -deep * 0.5F : -deep - 0.26F, face > 0 ? deep + 0.26F : deep * 0.5F, 4.2F, 13.6F, w - 0.4F, 1.2F, seen, sink);
        float in = (part == RIGHT_ARM ? -1 : 1) * half, col = part == RIGHT_ARM ? 4 + w - 0.9F : 4.1F;
        if (hold == Stance.OPEN) bone(part, in * 1.12F, 0.5F + out, -0.6F - out, 2.6F, -deep * 0.5F - out, deep * 0.1F + out, col, 13.2F, 0.8F, 2, seen, sink);
        else bone(part, in * 1.03F, 0.42F + out, 0.7F, 2.9F + out, face > 0 ? -0.2F : -deep * 0.85F - out, face > 0 ? deep * 0.85F + out : 0.2F, col, 13.1F, 0.8F, 2, seen, sink);
    }

    // ------------------------------------------------------------------ les gants et les bottes de cristal

    /** Chaque anneau : sa rangee, sa demi-largeur et sa demi-profondeur. */
    private static final float[][] GLOVE = {{5, 2.5F, 2.5F}, {6, 3.05F, 3}, {8, 3, 3}, {10, 2.45F, 2.45F}}, BOOT = {{5, 2.6F, 2.6F}, {6, 3.1F, 3.2F}, {8, 3, 3.25F}, {10, 2.45F, 2.55F}};
    /** Ou commence ce qu'ils cachent du skin, et la taille du poing. */
    static final int COVERED = 6;
    private static final float FIST = 0.35F;
    private static final BastionBody HANDS = new BastionBody(new BastionBody.Pose());

    /**
     * Du coude au poing, ou du genou au bout du pied, dans l'image fulgur.png. "grow" : de 0 (il sort a peine de la peau) a 1. edges : seulement
     * les aretes vives ; flat : tout uni, "out" pixels au-dessus, pour un lisere.
     */
    void crystal(int part, float grow, float out, boolean edges, boolean flat, Sink sink) {
        boolean arm = part < RIGHT_LEG;
        float[][] rings = arm ? GLOVE : BOOT;
        float k = (0.7F + 0.3F * grow) * (arm && slim ? 0.92F : 1);
        for (int r = 0; r + 1 < rings.length; r++) for (int i = 0; i < 8; i++) {
            facet(part, rings[r], i + 1, k, out, 0);
            facet(part, rings[r + 1], i + 1, k, out, 1);
            facet(part, rings[r + 1], i, k, out, 2);
            facet(part, rings[r], i, k, out, 3);
            // surtout du noir a filet, quelques facettes rougeoyantes, de rares vives
            int pick = (i * 5 + r * 7 + part * 3) % 11, kind = pick < 4 ? 0 : pick < 7 ? 1 : pick < 10 ? 2 : 3;
            if (flat) quad(sink, false, grid, 0, grid, 3, grid, 6, grid, 9, BastionBody.WHITE_U, BastionBody.WHITE_V, 0, 0);
            else quad(sink, false, grid, 0, grid, 3, grid, 6, grid, 9, kind * 6 / 128F, (edges ? 8 : 0) / 64F, 6 / 128F, 6 / 64F);
        }
        if (arm) {
            int side = part - RIGHT_ARM;
            boolean back = grip[side] == Stance.BACK;
            // le poing du Bastion a les doigts vers le haut et la paume devant lui
            float[] q = times(turned[part][ROWS], back ? new float[]{1, 0, 0, 0} : new float[]{0, 0, 1, 0});
            HANDS.fist(at[part][9], q, back ? side : 1 - side, FIST * k * thick, edges, out / (FIST * thick), flat, sink);
            return;
        }
        gem(part, 2.75F * k + out, -0.15F - out, 2.7F + out, -2.7F * k - out, 2.75F * k + out, 0, edges, flat, sink);
        gem(part, 2.5F * k + out, -0.15F - out, 1.75F + out, -4.4F * k - out, -2.6F * k, 1, edges, flat, sink);
    }

    /** Un coin d'un anneau a huit pans, un peu carre. */
    private void facet(int part, float[] ring, int i, float k, float out, int to) {
        double a = Math.PI / 4 * (i + 0.5);
        float c = (float) Math.cos(a), s = (float) Math.sin(a), fat = fat(part, (int) ring[0]), square = (float) Math.pow(Math.max(Math.abs(c), Math.abs(s)), -0.4);
        place(part, (int) ring[0], c * square * (ring[1] * k * fat + out), 0, s * square * (ring[2] * k * fat + out) - (part < RIGHT_LEG ? 0 : LEG[2][(int) ring[0]]), grid, to * 3);
    }

    /** Un bloc du pied : sa demi-largeur, de y0 a y1 au-dessus de la semelle, de z0 a z1. */
    private void gem(int part, float wide, float y0, float y1, float z0, float z1, int kind, boolean edges, boolean flat, Sink sink) {
        for (int i = 0; i < 8; i++) place(part, ROWS, ((i & 1) == 0 ? wide : -wide) * thick, ((i & 2) == 0 ? y1 : y0) * thick, ((i & 4) == 0 ? z0 : z1) * thick, grid, i * 3);
        for (int[] q : BLOCK) {
            if (flat) quad(sink, false, grid, q[0], grid, q[1], grid, q[2], grid, q[3], BastionBody.WHITE_U, BastionBody.WHITE_V, 0, 0);
            else quad(sink, false, grid, q[0], grid, q[1], grid, q[2], grid, q[3], (64 + (kind & 1) * 12) / 128F, (edges ? 24 : 0) / 64F, 12 / 128F, 12 / 64F);
        }
    }

    /** Un seul bloc autour de tout le poing, pour son lisere. */
    void mitt(int part, float out, Sink sink) {
        int hold = grip[part - RIGHT_ARM];
        if (thick > 1) out *= (float) Math.pow(thick, -0.3);
        float half = width(part) * ARM[0][11] + out, deep = 2 * ARM[1][11] + out, far = hold == Stance.OPEN ? 0 : 0.62F;
        bone(part, 0, half, hold == Stance.OPEN ? -3.4F - out : -0.45F - out, 2.4F, hold == Stance.FRONT ? -deep - far : -deep, hold == Stance.BACK ? deep + far : deep, 4, 14, 1, 1, null, sink);
    }

    /** Un petit bloc de la main : "x" son milieu et "wide" sa demi-largeur, de y0 a y1 au-dessus du bout du bras, de z0 a z1 ; sa couleur dans le skin. */
    private void bone(int part, float x, float wide, float y0, float y1, float z0, float z1, float u, float v, float du, float dv, boolean[] seen, Sink sink) {
        int[] uv = SKIN[part];
        boolean glove = seen != null && seen[(uv[3] + (int) (v + dv / 2)) * 64 + uv[2] + (int) (u + du / 2)];
        u += uv[glove ? 2 : 0];
        v += uv[glove ? 3 : 1];
        for (int i = 0; i < 8; i++) place(part, ROWS, (x + ((i & 1) == 0 ? wide : -wide)) * thick, ((i & 2) == 0 ? y1 : y0) * thick, ((i & 4) == 0 ? z0 : z1) * thick, grid, i * 3);
        for (int[] q : BLOCK) quad(sink, false, grid, q[0], grid, q[1], grid, q[2], grid, q[3], u / 64F, v / 64F, du / 64F, dv / 64F);
    }

    private static final int[][] BLOCK = {{0, 6, 9, 3}, {12, 18, 6, 0}, {3, 9, 21, 15}, {12, 0, 3, 15}, {21, 9, 6, 18}, {15, 21, 18, 12}};

    /** Quatre coins : haut gauche, bas gauche, bas droite, haut droite de l'image, vus de dehors (ou l'inverse si "flip"). */
    private void quad(Sink sink, boolean flip, float[] a, int i, float[] b, int j, float[] c, int k, float[] d, int l, float u, float v, float du, float dv) {
        float x1 = c[k] - a[i], y1 = c[k + 1] - a[i + 1], z1 = c[k + 2] - a[i + 2], x2 = d[l] - b[j], y2 = d[l + 1] - b[j + 1], z2 = d[l + 2] - b[j + 2];
        float nx = y1 * z2 - z1 * y2, ny = z1 * x2 - x1 * z2, nz = x1 * y2 - y1 * x2, n = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
        if (n < 1e-6F) return;
        n = (flip ? -1 : 1) / n;
        set(flip ? 3 : 0, a, i, u, v);
        set(flip ? 2 : 1, b, j, u, v + dv);
        set(flip ? 1 : 2, c, k, u + du, v + dv);
        set(flip ? 0 : 3, d, l, u + du, v);
        sink.quad(xyz, uvs, nx * n, ny * n, nz * n);
    }

    private void set(int at, float[] p, int i, float u, float v) {
        xyz[at * 3] = p[i];
        xyz[at * 3 + 1] = p[i + 1];
        xyz[at * 3 + 2] = p[i + 2];
        uvs[at * 2] = u;
        uvs[at * 2 + 1] = v;
    }
}
