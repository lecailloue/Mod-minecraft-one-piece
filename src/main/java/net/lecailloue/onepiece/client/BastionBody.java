package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.client.SuppleBody.Sink;

/**
 * Le Bastion gonfle : la forme ballon du fruit de caoutchouc. Une boule noire et cramoisie faite de facettes (un cube gonfle), le haut du skin
 * du joueur pose dessus comme un col, sa tete intacte, ses jambes et deux enormes mains de cristal qui s'ouvrent et se ferment. Que du
 * calcul, sans rien du jeu : BastionShow choisit les poses et dessine. Reperes : en seiziemes de bloc, avant -Z, droite du joueur +X, haut +Y.
 */
final class BastionBody {
    /** Les demi-largeurs de la boule, et a quelle hauteur est son bas. */
    static final float WIDE = 31, HIGH = 25.5F, DEEP = 30, LEGS = 5;
    private static final int CELLS = 20;
    /** La place des choses dans textures/entity/bastion.png (128 x 64). */
    private static final float SHEET_W = 128, SHEET_H = 64;
    static final float WHITE_U = 94 / SHEET_W, WHITE_V = 18 / SHEET_H;

    /** Une pose, qu'on peut melanger a une autre. */
    static final class Pose {
        /** Gonfle (0 : la taille d'un torse, 1 : la boule) ; tasse (positif) ou etire ; tremble, et ou en est la vague ; roule, penche ; saute. */
        static final int GROW = 0, SQUASH = 1, SHAKE = 2, WAVE = 3, ROLL = 4, LEAN = 5, LIFT = 6, STEP = 7, PACE = 8, HANDS = 9, HAND = 8, SIZE = 25;
        /** Pour chaque main (droite, gauche) : ou est son poignet, ses angles (pencher vers l'arriere, tourner vers la gauche, rouler vers la droite), fermee ou ouverte, ecartee. */
        static final int X = 0, Y = 1, Z = 2, PITCH = 3, YAW = 4, TILT = 5, CURL = 6, SPREAD = 7;
        final float[] v = new float[SIZE];

        Pose body(float grow, float squash) {
            v[GROW] = grow;
            v[SQUASH] = squash;
            return this;
        }

        /** side : 0 la droite, 1 la gauche ; x compte vers l'exterieur, les angles aussi : la meme pose des deux cotes avec les memes nombres. */
        Pose hand(int side, float x, float y, float z, float pitch, float yaw, float tilt, float curl, float spread) {
            int at = HANDS + side * HAND;
            float s = side == 0 ? 1 : -1;
            float[] n = {x * s, y, z, pitch, yaw * s, tilt * s, curl, spread};
            System.arraycopy(n, 0, v, at, HAND);
            return this;
        }

        Pose toward(Pose to, float t) {
            for (int i = 0; i < SIZE; i++) v[i] += (to.v[i] - v[i]) * t;
            return this;
        }
    }

    // ------------------------------------------------------------------ les poses

    private static float sin(double turns) { return (float) Math.sin(turns * Math.PI * 2); }

    /** Il respire : la main droite ouverte bien levee, le poing gauche en garde. */
    static Pose idle(float t) {
        float b = sin(t / 56), c = sin(t / 41);
        return new Pose().body(1 + 0.012F * b, 0.05F * b).hand(0, 28.5F, 41 + 0.8F * b, -19, 6 + 2 * c, -4, 22 + 2 * b, 0.05F + 0.05F * c, 1).hand(1, 29, 38 - 0.7F * b, -16, -6, -12, 14, 1, 0);
    }

    /** En garde : les deux paumes ouvertes devant lui. */
    static Pose guard(float t) {
        float b = sin(t / 30);
        return new Pose().body(1.02F, 0.14F + 0.02F * b).hand(0, 27, 34 + 0.5F * b, -28, 4, 12, 12, 0, 1.1F).hand(1, 27, 34 + 0.5F * b, -28, 4, 12, 12, 0, 1.1F);
    }

    /** En l'air : etire quand il file, les poings leves de chaque cote. "speed" : positif en montant. */
    static Pose air(float t, float speed) {
        float k = Math.max(-1, Math.min(1, speed)), up = 5 * Math.max(0, -k) + 1.2F * sin(t / 9);
        return new Pose().body(1, -0.22F * Math.abs(k)).hand(0, 36, 41 + up, -5, -8, -20, 34, 1, 0).hand(1, 36, 41 + up, -5, -8, -20, 34, 1, 0);
    }

    /** Pas encore gonfle : les poings serres contre lui. */
    static Pose small() { return new Pose().body(0, 0).hand(0, 19, 25, -7, 0, -10, 10, 1, 0).hand(1, 19, 25, -7, 0, -10, 10, 1, 0); }

    /** Le poing droit qui part tout droit (side 1 : le gauche), par-dessus une autre pose. */
    static Pose punch(Pose s, int side, float up) {
        double a = Math.toRadians(up);
        s.hand(side, 7, 40 + 44 * (float) Math.sin(a), -18 - 44 * (float) Math.cos(a), -90 + up, 0, 0, 1, 0);
        s.v[Pose.ROLL] += side == 0 ? -4 : 4;
        return s;
    }

    // ------------------------------------------------------------------ la boule

    private final float[] v;
    private final float grow, sx, sy, sz, cy;
    private final float[] body, xyz = new float[12], uvs = new float[8], n = new float[3];

    BastionBody(Pose pose) {
        v = pose.v;
        // petit, il a la taille du torse du Colosse
        grow = v[Pose.GROW];
        float s = v[Pose.SQUASH], g = Math.min(1, Math.max(0, grow)), over = Math.max(0, grow - 1);
        sx = (13 + (WIDE - 13) * g) * (1 + over) * (1 + 0.55F * s);
        sz = (9 + (DEEP - 9) * g) * (1 + over) * (1 + 0.55F * s);
        sy = (13 + (HIGH - 13) * g) * (1 + over) * (1 - s);
        cy = 11 + (LEGS - 11) * g + sy + v[Pose.LIFT];
        body = SuppleBody.times(SuppleBody.turn(0, 0, 1, -v[Pose.ROLL]), SuppleBody.turn(1, 0, 0, -v[Pose.LEAN]));
    }

    /** Le point de la boule dans cette direction (de longueur un), "out" pixels au-dessus. */
    float[] at(float x, float y, float z, float out) {
        float k = 1 + v[Pose.SHAKE] * (sin(y * 0.9F + v[Pose.WAVE]) + 0.5F * sin(x * 0.7F - v[Pose.WAVE] * 1.3F));
        float[] p = SuppleBody.spin(body, x * (sx * k + out), y * (sy * (2 - k) + out), z * (sz * k + out));
        p[1] += cy;
        return p;
    }

    /** Un point de la boule vu d'en haut, a cette distance de l'axe ; pour poser le col et la tete. */
    private float[] top(float x, float z, float out) {
        float a = x / sx, b = z / sz, h = (float) Math.sqrt(Math.max(0.02F, 1 - a * a - b * b));
        return at(a, h, b, out);
    }

    /** Toute la boule, "out" pixels au-dessus de sa peau : une facette par case. flat : sans l'image (un lisere, un voile). */
    void ball(float out, int step, boolean flat, Sink sink) {
        for (int face = 0; face < 6; face++) for (int i = 0; i < CELLS; i += step) for (int j = 0; j < CELLS; j += step) {
            // haut gauche, bas gauche, bas droite, haut droite, vus de dehors
            cell(face, i, j, out, 0);
            cell(face, i, j + step, out, 1);
            cell(face, i + step, j + step, out, 2);
            cell(face, i + step, j, out, 3);
            float u = (face % 3 * CELLS + i + 0.5F * step) / SHEET_W, w = (face / 3 * CELLS + j + 0.5F * step) / SHEET_H;
            put(sink, flat ? WHITE_U : u, flat ? WHITE_V : w, 0, 0);
        }
    }

    /** Une bulle de ce rayon autour de lui. */
    void dome(float radius, Sink sink) {
        for (int face = 0; face < 6; face++) for (int i = 0; i < CELLS; i += 2) for (int j = 0; j < CELLS; j += 2) {
            for (int k = 0; k < 4; k++) {
                cell(face, i + (k > 1 ? 2 : 0), j + (k == 1 || k == 2 ? 2 : 0), 0, k);
                // la meme direction, mais sur une sphere bien ronde
                float x = xyz[k * 3] / sx, y = (xyz[k * 3 + 1] - cy) / sy, z = xyz[k * 3 + 2] / sz, l = radius / (float) Math.sqrt(x * x + y * y + z * z);
                xyz[k * 3] = x * l;
                xyz[k * 3 + 1] = cy + y * l;
                xyz[k * 3 + 2] = z * l;
            }
            put(sink, WHITE_U, WHITE_V, 0, 0);
        }
    }

    private void cell(int face, int i, int j, float out, int corner) {
        double a = Math.tan((2.0 * i / CELLS - 1) * Math.PI / 4), b = Math.tan((2.0 * j / CELLS - 1) * Math.PI / 4), k = 1 / Math.sqrt(1 + a * a + b * b);
        float p = (float) (a * k), q = (float) (b * k), r = (float) k;
        // le meme ordre que dans tools/bastion.py : +X -X +Y -Y +Z -Z
        float[] c = switch (face) {
            case 0 -> at(r, -q, -p, out);
            case 1 -> at(-r, -q, p, out);
            case 2 -> at(p, r, q, out);
            case 3 -> at(p, -r, -q, out);
            case 4 -> at(p, -q, r, out);
            default -> at(-p, -q, -r, out);
        };
        System.arraycopy(c, 0, xyz, corner * 3, 3);
    }

    /** Donne la facette rangee dans xyz ; ses coins vont de (u, w) a (u + du, w + dw). */
    private void put(Sink sink, float u, float w, float du, float dw) {
        float x1 = xyz[6] - xyz[0], y1 = xyz[7] - xyz[1], z1 = xyz[8] - xyz[2], x2 = xyz[9] - xyz[3], y2 = xyz[10] - xyz[4], z2 = xyz[11] - xyz[5];
        n[0] = y1 * z2 - z1 * y2;
        n[1] = z1 * x2 - x1 * z2;
        n[2] = x1 * y2 - y1 * x2;
        float l = (float) Math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
        if (l < 1e-5F) return;
        uvs[0] = uvs[2] = u;
        uvs[4] = uvs[6] = u + du;
        uvs[1] = uvs[7] = w;
        uvs[3] = uvs[5] = w + dw;
        sink.quad(xyz, uvs, n[0] / l, n[1] / l, n[2] / l);
    }

    // ------------------------------------------------------------------ ce qui vient du skin

    /** La taille d'un pixel du col, et combien de rangees du torse il montre devant, dessus et derriere. */
    private static final float PATCH = 1.6F;
    private static final int FRONT = 10, TOP = 4, BACK = 9;

    /** Le haut du skin, pose sur la boule : la manche droite, le torse, la manche gauche, devant, dessus et derriere. */
    void yoke(boolean slim, boolean[] seen, Sink sink) {
        int rows = FRONT + TOP + BACK;
        // tant qu'il est petit, le col est plus serre
        float size = PATCH * (0.42F + 0.58F * Math.min(1, sx / WIDE));
        for (int i = 0; i < 16; i++) for (int j = 0; j < rows; j++) {
            float x0 = (8 - i) * size, x1 = x0 - size, z0 = (j - FRONT - TOP / 2F) * size, z1 = z0 + size;
            // sous la tete, on ne voit rien
            if (Math.max(Math.abs(x0), Math.abs(x1)) < 3.4F && Math.max(Math.abs(z0), Math.abs(z1)) < 3.4F) continue;
            // les manches descendent moins bas que le torse : le bord fait des marches
            int down = j < FRONT ? FRONT - 1 - j : j - FRONT - TOP, side = Math.min(i, 15 - i), most = side < 4 ? 3 + side : side == 4 ? 7 : 9;
            if (down > most || side == 0 && down > 1 && j >= FRONT + TOP) continue;
            int[] uv = shirt(i, j, slim, seen);
            corner(x0, z0, 0);
            corner(x1, z0, 1);
            corner(x1, z1, 2);
            corner(x0, z1, 3);
            put(sink, (uv[0] + 0.5F) / 64, (uv[1] + 0.5F) / 64, 0, 0);
        }
    }

    private void corner(float x, float z, int k) { System.arraycopy(top(x, z, 0.4F), 0, xyz, k * 3, 3); }

    /** Le pixel du skin (64 x 64) pour cette case du col : i de sa droite vers sa gauche, j de l'avant vers l'arriere. */
    private static int[] shirt(int i, int j, boolean slim, boolean[] seen) {
        boolean right = i < 4, left = i > 11;
        // un bras fin n'a que trois colonnes
        int col = right ? i : left ? i - 12 : i - 4, w = right || left ? slim ? 3 : 4 : 8;
        if (slim && (right || left)) col = col * 3 / 4;
        int u, v0 = 0, part = right ? 0 : left ? 1 : 2;
        int[] base = {40, 32, 16}, baseV = {16, 48, 16}, over = {40, 48, 16}, overV = {32, 48, 32};
        if (j < FRONT) {
            u = 4 + col;
            v0 = 4 + sleeve(FRONT - 1 - j, right || left);
        } else if (j < FRONT + TOP) {
            u = 4 + col;
            v0 = 3 - (j - FRONT);
        } else {
            // le dos se lit de l'autre cote
            u = 4 + w + 4 + (w - 1 - col);
            v0 = 4 + sleeve(j - FRONT - TOP, right || left);
        }
        int ou = over[part] + u, ov = overV[part] + v0;
        return seen != null && seen[ov * 64 + ou] ? new int[]{ou, ov} : new int[]{base[part] + u, baseV[part] + v0};
    }

    /** Plus bas que la quatrieme rangee, un bras est souvent nu : on reste sur la manche. */
    private static int sleeve(int row, boolean arm) { return arm ? Math.min(3, row) : row; }

    /** Ou est posee la tete : le milieu de son cou. */
    float[] neck() { return top(0, 0, -0.6F); }

    /** Les jambes : le bas du pantalon et les chaussures du skin, qui marchent sous la boule. */
    void legs(boolean[] seen, float out, Sink sink) {
        float wave = v[Pose.STEP], pace = v[Pose.PACE], g = Math.min(1, sx / WIDE);
        for (int side = 0; side < 2; side++) {
            float s = side == 0 ? 1 : -1, a = sin(wave + side * 0.5F), x = s * (4 + 9 * g), z = -7 * pace * a, y = v[Pose.LIFT] + Math.max(0, sin(wave + side * 0.5F + 0.25F)) * 3.2F * pace, half = 3.3F + out, tall = 7.4F + 5 * (1 - g);
            int u0 = side == 0 ? 0 : 16, v0 = side == 0 ? 16 : 48, ou = 0, ov = side == 0 ? 32 : 48;
            // cinq rangees de quatre pixels sur chaque cote : droite, devant, gauche, dos
            for (int f = 0; f < 4; f++) for (int i = 0; i < 4; i++) for (int r = 0; r < 5; r++) {
                float p0 = -1 + 0.5F * i, p1 = p0 + 0.5F, y0 = y + tall * (5 - r) / 5, y1 = y + tall * (4 - r) / 5;
                foot(f, p0, y0, x, z, half, 0);
                foot(f, p0, y1, x, z, half, 1);
                foot(f, p1, y1, x, z, half, 2);
                foot(f, p1, y0, x, z, half, 3);
                int u = f * 4 + i, w = 4 + 7 + r;
                boolean cloth = seen != null && seen[(ov + w) * 64 + ou + u];
                put(sink, ((cloth ? ou : u0) + u + 0.5F) / 64, ((cloth ? ov : v0) + w + 0.5F) / 64, 0, 0);
            }
        }
    }

    /** Le tour d'une jambe : la face (droite, devant, gauche, dos) et ou sur elle, de -1 a 1. */
    private void foot(int f, float p, float y, float x, float z, float half, int k) {
        float a = f == 0 ? 1 : f == 1 ? -p : f == 2 ? -1 : p, b = f == 0 ? -p : f == 1 ? -1 : f == 2 ? p : 1;
        xyz[k * 3] = x + a * half;
        xyz[k * 3 + 1] = y;
        xyz[k * 3 + 2] = z + b * half;
    }

    // ------------------------------------------------------------------ les mains

    /** Elles sont enormes : une fois et quart ces mesures. */
    static final float HUGE = 1.26F;
    private static final float FINGER = 3.1F, LONG = 5.4F;
    /** La taille des mains, et de combien descendre dans l'image pour n'avoir que les aretes (fulgur.png). */
    private float size = HUGE, down;

    /** Le repere d'une main : ou est son poignet, et sa rotation (les doigts vers +Y, la paume vers -Z). */
    private float[] wrist(int side) {
        int at = Pose.HANDS + side * Pose.HAND;
        return new float[]{v[at], v[at + 1] + v[Pose.LIFT], v[at + 2]};
    }

    private float[] facing(int side) {
        int at = Pose.HANDS + side * Pose.HAND;
        return SuppleBody.angles(-v[at + Pose.PITCH], v[at + Pose.YAW], v[at + Pose.TILT]);
    }

    /** Une main : la paume, quatre doigts a deux phalanges et le pouce. */
    void hand(int side, float out, boolean flat, Sink sink) {
        int at = Pose.HANDS + side * Pose.HAND;
        fist(wrist(side), facing(side), side, v[at + Pose.CURL], v[at + Pose.SPREAD], out, flat, sink);
    }

    /** Un poing de cristal n'importe ou : son repere (les doigts vers +Y, la paume vers -Z), sa taille ; "edges" : seulement ses aretes. */
    void fist(float[] o, float[] q, int side, float size, boolean edges, float out, boolean flat, Sink sink) {
        this.size = size;
        down = edges ? 24 / SHEET_H : 0;
        fist(o, q, side, 1, 0, out, flat, sink);
        this.size = HUGE;
        down = 0;
    }

    private void fist(float[] o, float[] q, int side, float curl, float spread, float out, boolean flat, Sink sink) {
        curl = Math.max(0, Math.min(1, curl));
        float in = side == 0 ? -1 : 1;
        block(o, q, 0, 5.2F, 0, 6 + out, 5.4F + out, 2.9F + out, 1, flat, sink);
        // le talon de la main, un peu plus large
        block(o, q, 0, 1.2F, 0.2F, 5 + out, 2.2F + out, 3.3F + out, 3, flat, sink);
        for (int i = 0; i < 4; i++) {
            // du cote du pouce vers le petit doigt
            float x = in * (4.6F - 3.05F * i), far = i == 0 ? 0.93F : i == 3 ? 0.84F : i == 1 ? 1.04F : 1, fan = (in * (1.4F - i)) * 14 * spread * (1 - curl);
            float[] turn = SuppleBody.times(q, SuppleBody.times(SuppleBody.turn(0, 0, 1, -fan), SuppleBody.turn(1, 0, 0, -88 * curl - 6)));
            float[] root = add(o, SuppleBody.spin(q, size * x, size * 10.4F, size * -0.4F)), second = add(root, SuppleBody.spin(turn, 0, size * LONG * far, 0));
            float[] bend = SuppleBody.times(turn, SuppleBody.turn(1, 0, 0, -96 * curl - 8));
            block(root, turn, 0, LONG * far * 0.5F, 0, FINGER / 2 + out, LONG * far * 0.54F + out, 1.75F + out, i & 1, flat, sink);
            block(second, bend, 0, LONG * far * 0.46F, 0, FINGER / 2 - 0.12F + out, LONG * far * 0.52F + out, 1.62F + out, 2 + (i & 1), flat, sink);
        }
        // le pouce part du cote de l'interieur, et se couche sur les doigts quand le poing se ferme
        float[] turn = SuppleBody.times(q, SuppleBody.times(SuppleBody.turn(0, 0, 1, -in * (52 - 22 * curl)), SuppleBody.turn(1, 0, 0, -20 - 45 * curl)));
        float[] root = add(o, SuppleBody.spin(q, size * in * 5.2F, size * 3.6F, size * -1.4F)), second = add(root, SuppleBody.spin(turn, 0, size * 5.2F, 0)), bend = SuppleBody.times(turn, SuppleBody.times(SuppleBody.turn(0, 0, 1, in * (18 + 58 * curl)), SuppleBody.turn(1, 0, 0, -10)));
        block(root, turn, 0, 2.4F, 0, 1.8F + out, 3 + out, 1.9F + out, 0, flat, sink);
        block(second, bend, 0, 2, 0, 1.65F + out, 2.5F + out, 1.75F + out, 3, flat, sink);
    }

    /** Le bras : de la boule (ou d'ailleurs, si "from" n'est pas null) au poignet, avec un anneau a chaque bout ; il s'allonge autant qu'il faut. */
    void arm(int side, float out, boolean flat, float[] from, Sink sink) {
        float s = side == 0 ? 1 : -1;
        if (from == null) from = at(s * 0.80F, 0.52F, -0.29F, -2);
        float[] to = wrist(side), q = facing(side), down = SuppleBody.spin(q, 0, -1, 0);
        // il arrive au poignet dans l'axe de la main
        float[] elbow = {to[0] + down[0] * 5, to[1] + down[1] * 5, to[2] + down[2] * 5};
        int steps = 7;
        float[] last = null, lastX = null, lastY = null;
        for (int k = 0; k <= steps; k++) {
            float t = k / (float) steps, a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t;
            float[] p = {from[0] * a + elbow[0] * b + to[0] * c, from[1] * a + elbow[1] * b + to[1] * c, from[2] * a + elbow[2] * b + to[2] * c};
            float[] way = {2 * ((1 - t) * (elbow[0] - from[0]) + t * (to[0] - elbow[0])), 2 * ((1 - t) * (elbow[1] - from[1]) + t * (to[1] - elbow[1])), 2 * ((1 - t) * (elbow[2] - from[2]) + t * (to[2] - elbow[2]))};
            float[] x = cross(way, new float[]{0.13F, 0.2F, 1}), y = cross(way, x);
            float r = (k == 0 ? 6.4F : k == 1 ? 6 : k == steps ? 5.2F : k == steps - 1 ? 4.9F : 3.9F) + out;
            scale(x, r);
            scale(y, r);
            if (k > 0) ring(last, lastX, lastY, p, x, y, k == 1 || k == steps ? 0 : 1, flat, sink);
            last = p;
            lastX = x;
            lastY = y;
        }
    }

    /** Un troncon de bras a huit pans. */
    private void ring(float[] a, float[] ax, float[] ay, float[] b, float[] bx, float[] by, int kind, boolean flat, Sink sink) {
        for (int i = 0; i < 8; i++) {
            double e = Math.PI / 4 * (i + 0.5), f = e + Math.PI / 4;
            around(b, bx, by, e, 0);
            around(a, ax, ay, e, 1);
            around(a, ax, ay, f, 2);
            around(b, bx, by, f, 3);
            float u = kind == 0 ? 64 + (i & 1) * 12 : 88, w = (kind == 0 ? 12 : 0) + down * SHEET_H;
            if (flat) put(sink, WHITE_U, WHITE_V, 0, 0);
            else put(sink, (u + 0.1F) / SHEET_W, (w + 0.1F) / SHEET_H, 11.8F / SHEET_W, 11.8F / SHEET_H);
        }
    }

    private void around(float[] c, float[] x, float[] y, double a, int k) { for (int i = 0; i < 3; i++) xyz[k * 3 + i] = c[i] + x[i] * (float) Math.cos(a) + y[i] * (float) Math.sin(a); }

    private static final int[][] FACES = {{0, 2, 3, 1}, {5, 7, 6, 4}, {4, 6, 2, 0}, {1, 3, 7, 5}, {4, 0, 1, 5}, {2, 6, 7, 3}};

    /** Un bloc de cristal : son repere, son milieu, ses demi-tailles, et laquelle des quatre images. */
    private void block(float[] o, float[] q, float x, float y, float z, float hx, float hy, float hz, int kind, boolean flat, Sink sink) {
        float[][] p = new float[8][];
        for (int i = 0; i < 8; i++) p[i] = add(o, SuppleBody.spin(q, size * (x + ((i & 1) == 0 ? hx : -hx)), size * (y + ((i & 2) == 0 ? hy : -hy)), size * (z + ((i & 4) == 0 ? -hz : hz))));
        float u = (64 + (kind & 1) * 12) / SHEET_W, w = (kind >> 1) * 12 / SHEET_H + down;
        for (int[] f : FACES) {
            for (int k = 0; k < 4; k++) System.arraycopy(p[f[k]], 0, xyz, k * 3, 3);
            put(sink, flat ? WHITE_U : u, flat ? WHITE_V : w, flat ? 0 : 12 / SHEET_W, flat ? 0 : 12 / SHEET_H);
        }
    }

    private static float[] add(float[] a, float[] b) { return new float[]{a[0] + b[0], a[1] + b[1], a[2] + b[2]}; }

    private static float[] cross(float[] a, float[] b) { return new float[]{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; }

    private static void scale(float[] a, float to) {
        float n = (float) Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
        for (int i = 0; i < 3; i++) a[i] *= n < 1e-5F ? 0 : to / n;
    }
}
