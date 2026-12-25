package net.lecailloue.onepiece.client;

import net.lecailloue.onepiece.client.SuppleBody.Stance;

/**
 * Les poses de la seconde forme (planche "Surpression") : accroupi un poing au sol et l'autre main sur le genou, course rapide, dash, frappe
 * rapide, saut. Le temps est en ticks. Que du calcul, sans rien du jeu : SurgeBody les choisit et les melange.
 */
final class SuppleMoves {
    private static float sin(double turns) { return (float) Math.sin(turns * Math.PI * 2); }

    private static float cos(double turns) { return (float) Math.cos(turns * Math.PI * 2); }

    /** Une courbe qui passe par ces valeurs, regulierement espacees, et qui boucle. */
    private static float loop(float t, float... k) {
        t = (t - (float) Math.floor(t)) * k.length;
        int i = (int) t;
        float u = t - i, a = k[(i + k.length - 1) % k.length], b = k[i % k.length], c = k[(i + 1) % k.length], d = k[(i + 2) % k.length];
        return b + 0.5F * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)));
    }

    /** Accroupi, jambes ecartees : le poing droit au sol, la main gauche sur le genou. Il respire, tout son corps pompe. */
    static Stance rest(float t) {
        float breath = sin(t / 44), beat = sin(t / 22);
        return new Stance().set(Stance.HIPS, 0.4F, 7.8F + 0.3F * breath, 3.8F).set(Stance.LEAN, 40 - breath, 0, 4).set(Stance.WAIST, 30 - 2.2F * breath, -4, 8).set(Stance.HEAD, 16, 0, 5)
                .hand(0, 1.8F, 0.3F, -7.6F, 0, 8, 0, 1, 0.2F, 0.4F)
                .hand(1, -10.2F, 9.2F + 0.12F * beat, -3, -56, 24, 0, -1, 0.7F, 0.5F)
                .foot(0, 11, 0, -0.6F, 0, -36, 0, 0.35F, 1, -0.5F)
                .foot(1, -11, 0, -0.6F, 0, 36, 0, -0.35F, 1, -0.5F).longer(0.18F, 0.42F).grip(Stance.FRONT, Stance.OPEN);
    }

    /** Debout, les genoux souples et les poings serres. */
    static Stance stand(float t) {
        float breath = sin(t / 44), beat = sin(t / 22);
        return new Stance().set(Stance.HIPS, 0, 11 + 0.12F * beat, 1).set(Stance.LEAN, 5, -14, 0).set(Stance.WAIST, 9 - breath, 4, 0).set(Stance.HEAD, 4, 0, 0)
                .hand(0, 8.8F, 11.4F + 0.15F * breath, -1.6F, -24, 6, -6, 1, 0, 0.8F)
                .hand(1, -8.2F, 13 + 0.15F * breath, -6, -68, -14, 0, -1, -0.2F, 0.5F)
                .foot(0, 4.6F, 0, 3.6F, 0, -30, 0, 0.5F, 0.2F, -1)
                .foot(1, -4.2F, 0, -2.6F, 0, 10, 0, -0.3F, 0.2F, -1);
    }

    /** La garde de la Fulgurance : campe sur ses jambes, les deux poings de cristal le long du corps, pret a partir. */
    static Stance hero(float t) {
        float breath = sin(t / 48), beat = sin(t / 24);
        return new Stance().set(Stance.HIPS, 0, 11.7F + 0.1F * beat, 0.6F).set(Stance.LEAN, 4, 0, 0).set(Stance.WAIST, 7 - 1.2F * breath, 0, 0).set(Stance.HEAD, 4, 0, 0)
                .hand(0, 10.2F, 11.8F + 0.2F * breath, -2.6F, -20, 8, -12, 1, 0, 0.9F)
                .hand(1, -10.2F, 11.8F + 0.2F * breath, -2.6F, -20, -8, 12, -1, 0, 0.9F)
                .foot(0, 4.4F, 0, 0.8F, 0, -18, 0, 0.4F, 0.2F, -1)
                .foot(1, -4.4F, 0, 0.2F, 0, 18, 0, -0.4F, 0.2F, -1);
    }

    /** La course : p compte les tours (deux foulees), fast va du petit trot (0) a la course rapide (1). */
    static Stance run(float p, float fast) {
        float wide = 0.62F + 0.38F * fast, up = 0.62F + 0.38F * fast, slow = 1 - fast, sway = cos(p), bob = cos(2 * (p - 0.44F));
        Stance s = new Stance().set(Stance.HIPS, 0, 10.7F + (0.45F + 0.4F * fast) * bob, 1 + 1.6F * fast).set(Stance.LEAN, 9 + 13 * fast, 9 * sway, 2 * sway)
                .set(Stance.WAIST, 9 + 13 * fast, -22 * sway, 0).set(Stance.HEAD, 3 + 5 * fast, 0, 0).longer(0.04F, 0.1F * fast);
        for (int side = 0; side < 2; side++) {
            float x = side == 0 ? 1 : -1, q = p + side * 0.5F, swing = -cos(q);
            s.foot(side, x * (2 - 0.5F * fast), up * loop(q, 0.6F, 0, 0, 1.6F, 6, 8.6F, 7, 4), wide * loop(q, -8.4F, -2.5F, 4.5F, 11, 14, 9, -0.5F, -8),
                    wide * loop(q, -14, 0, 8, 42, 80, 72, 28, -8), 0, 0, x * 0.12F, 0.2F, -1);
            // le coude reste plie : le poing monte devant le menton, puis file derriere la hanche
            s.hand(side, x * (6.4F - 1.9F * swing), 15.9F + 2.4F * slow + 3.4F * wide * swing - 1.6F * (1 - swing * swing), -3.2F + 2.6F * slow - 9 * wide * swing,
                    -55 - 62 * wide * swing, x * 8 * swing, 0, x * 0.45F, -0.1F, 1);
        }
        return s;
    }

    /** Accroupi, il avance a petits pas. */
    static Stance prowl(float p) {
        float sway = cos(p);
        Stance s = new Stance().set(Stance.HIPS, 0, 8 + 0.25F * cos(2 * p), 2.4F).set(Stance.LEAN, 26, 7 * sway, 0).set(Stance.WAIST, 22, -14 * sway, 0).set(Stance.HEAD, 6, 0, 0).longer(0.04F, 0.1F);
        for (int side = 0; side < 2; side++) {
            float x = side == 0 ? 1 : -1, q = p + side * 0.5F, swing = -cos(q);
            s.foot(side, x * 4.4F, loop(q, 0, 0, 0, 0.4F, 1.8F, 2.2F, 1.8F, 0.8F), loop(q, -6, -3, 1, 4.5F, 6, 3, -2, -5.5F), loop(q, -6, 0, 0, 18, 30, 18, 4, -8), x * -14, 0, x * 0.5F, 0.4F, -1);
            s.hand(side, x * (7.4F - swing), 8.6F + 1.2F * swing, -6.5F - 3.5F * swing, -45 - 14 * swing, 0, 0, x, 0.1F, 0.7F);
        }
        return s;
    }

    /** Le dash : couche vers l'avant, un bras tendu derriere lui, l'autre en garde. */
    static Stance dash(float t) {
        float shake = 0.25F * sin(t / 3.1F);
        return new Stance().set(Stance.HIPS, 0, 9.4F + shake, 4.6F).set(Stance.LEAN, 40, -8, 0).set(Stance.WAIST, 22, 26, 0).set(Stance.HEAD, 10, 0, 0)
                .hand(0, 9.4F, 14.6F - shake, 8.6F, 78, -16, 0, 0.6F, 0.6F, -0.4F)
                .hand(1, -4.4F, 10.4F + shake, -11.4F, -78, -12, 0, -0.9F, -0.3F, 0.4F)
                .foot(0, 2.6F, 3.4F + shake, 17.4F, 72, 0, 0, 0.1F, -0.2F, -1)
                .foot(1, -2.6F, 1.4F, -6.4F, -4, 0, 0, -0.15F, 0.5F, -1).longer(0.16F, 0.16F);
    }

    /** Une frappe rapide du bras droit (mirror() pour le gauche) : t en ticks depuis le clic. Le poing part tout de suite, tient, puis revient. */
    static Stance strike(float t) {
        Stance load = new Stance().set(Stance.HIPS, 0.4F, 10, 2.4F).set(Stance.LEAN, 6, -22, 0).set(Stance.WAIST, 8, -30, 0).set(Stance.HEAD, 4, 0, 0)
                .hand(0, 8, 15, 3.4F, -60, -8, 0, 0.7F, 0.1F, 1).hand(1, -4.4F, 17, -10, -100, -10, 0, -0.8F, -0.6F, 0.3F)
                .foot(0, 4.4F, 0, 7, 8, -34, 0, 0.5F, 0.2F, -1).foot(1, -3.4F, 0, -4.4F, 0, 6, 0, -0.2F, 0.3F, -1);
        Stance hit = new Stance().set(Stance.HIPS, -0.4F, 8.6F, 0.4F).set(Stance.LEAN, 18, 20, 0).set(Stance.WAIST, 12, 34, 0).set(Stance.HEAD, 6, 0, 0)
                .hand(0, 0.6F, 17, -20.5F, -91, 6, 0, 0.8F, -0.5F, 0.2F).hand(1, -7.6F, 13.6F, 6.4F, -46, 14, 0, -0.6F, 0.1F, 1)
                .foot(0, 4.2F, 1.2F, 13, 44, -16, 0, 0.3F, 0, -1).foot(1, -3.2F, 0, -9, 0, 4, 0, -0.2F, 0.4F, -1).longer(0.34F, 0.14F).grip(Stance.BACK, Stance.FRONT);
        return load.toward(hit, SuppleBody.smooth(t / 1.6F));
    }

    /** En l'air : rise va de -1 (il tombe) a 1 (il bondit). */
    static Stance leap(float rise, float t) {
        float flap = sin(t / 7);
        Stance up = new Stance().set(Stance.HIPS, 0, 12.4F, 1.6F).set(Stance.LEAN, 14, 0, 0).set(Stance.WAIST, 14, 14, 0).set(Stance.HEAD, 0, 0, 0)
                .hand(0, 9.2F, 13.6F, 7, 34, -10, 0, 0.7F, 0.3F, 0.4F).hand(1, -5.4F, 21.6F, -11, -122, -8, 0, -0.8F, -0.5F, 0.2F)
                .foot(0, 2.6F, 6.6F, -3.4F, 16, 0, 0, 0.2F, 0.4F, -1).foot(1, -2.6F, 1.6F, 9, 52, 0, 0, -0.1F, 0, -1).longer(0.08F, 0.08F);
        Stance down = new Stance().set(Stance.HIPS, 0, 12.8F, 1).set(Stance.LEAN, 4, 0, 0).set(Stance.WAIST, 18, 0, 0).set(Stance.HEAD, 6, 0, 0)
                .hand(0, 13.4F, 20.4F + 0.7F * flap, -2.4F, -40, 0, -64, 0.2F, -0.4F, 1).hand(1, -13.4F, 20.4F + 0.7F * flap, -2.4F, -40, 0, 64, -0.2F, -0.4F, 1)
                .foot(0, 4, 3.6F, -3.6F, -6, -12, 0, 0.3F, 0.3F, -1).foot(1, -3.6F, 2.2F, 4.4F, 26, 10, 0, -0.3F, 0.2F, -1);
        return down.toward(up, SuppleBody.smooth(rise * 0.5F + 0.5F));
    }

    /** Assis sur sa monture. */
    static Stance sit(float t) {
        float breath = sin(t / 44);
        return new Stance().set(Stance.HIPS, 0, 12, 1).set(Stance.LEAN, 6, 0, 0).set(Stance.WAIST, 10 - breath, 0, 0)
                .hand(0, 5.6F, 14.6F, -8, -78, 6, 0, 1, -0.1F, 0.4F).hand(1, -5.6F, 14.6F, -8, -78, -6, 0, -1, -0.1F, 0.4F)
                .foot(0, 5.6F, 6, -8.4F, -24, -20, 0, 0.5F, 0.6F, -0.6F).foot(1, -5.6F, 6, -8.4F, -24, 20, 0, -0.5F, 0.6F, -0.6F);
    }

    /** Il nage le crawl : le corps droit (le jeu le couche), p compte les tours de bras. */
    static Stance swim(float p) {
        Stance s = new Stance().set(Stance.HIPS, 0, 12, 0).set(Stance.LEAN, 0, 8 * sin(p), 0).set(Stance.WAIST, 0, 14 * sin(p), 0);
        for (int side = 0; side < 2; side++) {
            float x = side == 0 ? 1 : -1, q = p + side * 0.5F, turn = (q - (float) Math.floor(q)), kick = sin(q * 3);
            float far = turn < 0.5F ? 9.6F : 9.6F - 2.4F * sin((turn - 0.5F));
            s.hand(side, x * 6.6F, 22 + far * cos(turn), -far * sin(turn), -180 + 360 * turn, 0, 0, x, 0, 0.3F);
            s.foot(side, x * 2.1F, 0.4F, 3.4F * kick, 58 + 14 * kick, 0, 0, 0, 0, -1);
        }
        return s;
    }

    /** Le joueur du jeu, tout droit : on part de la en entrant dans la forme, et on y revient. */
    static Stance plain() {
        return new Stance().set(Stance.HIPS, 0, 12, 0).hand(0, 6.1F, 12.2F, 0, 0, 0, 0, 0.2F, 0, 1).hand(1, -6.1F, 12.2F, 0, 0, 0, 0, -0.2F, 0, 1)
                .foot(0, 2, 0, 0, 0, 0, 0, 0.1F, 0, -1).foot(1, -2, 0, 0, 0, 0, 0, -0.1F, 0, -1);
    }

    /** Le poing droit va "reach" fois plus loin devant lui. */
    static Stance further(Stance s, float reach) {
        s.v[Stance.HANDS + 2] = -4 + (s.v[Stance.HANDS + 2] + 4) * reach;
        s.v[Stance.LONG] += (reach - 1) * 1.6F;
        return s;
    }

    /** L'energie monte : ramasse sur ses jambes, les coudes en arriere, les poings serres ; il tremble. */
    static Stance gather(float t) {
        float shake = 0.22F * sin(t / 2.3F);
        return new Stance().set(Stance.HIPS, shake, 9.6F, 1.6F).set(Stance.LEAN, 14, 0, 0).set(Stance.WAIST, 14, 0, 0).set(Stance.HEAD, 14, 0, 0)
                .hand(0, 8.6F + shake, 13, -5.4F, -86, -10, 0, 0.8F, -0.1F, 1).hand(1, -8.6F + shake, 13, -5.4F, -86, 10, 0, -0.8F, -0.1F, 1)
                .foot(0, 6.4F, 0, 0.6F, 0, -26, 0, 0.5F, 0.4F, -1).foot(1, -6.4F, 0, 0.6F, 0, 26, 0, -0.5F, 0.4F, -1).longer(0, 0.06F);
    }

    // ------------------------------------------------------------------ les grands bonds de la Fulgurance

    /** "t" ticks apres l'appui : il pousse sur la jambe droite, file couche, les jambes ecartees et les bras en arriere, puis tend l'autre pied vers le prochain nuage. */
    static Stance bound(float t) {
        float flap = 0.3F * sin(t / 6);
        Stance push = new Stance().set(Stance.HIPS, 0, 12.6F, 1).set(Stance.LEAN, 26, 0, 0).set(Stance.WAIST, 10, -14, 0).set(Stance.HEAD, 4, 0, 0)
                .hand(0, 6.4F, 19.6F, -9, -96, -10, 0, 0.7F, -0.2F, 0.6F).hand(1, -9.6F, 14.4F, 8, 52, 12, 0, -0.6F, 0.5F, -0.2F)
                .foot(0, 2.2F, -1.2F, 8.6F, 44, 0, 0, 0.15F, 0.2F, -1).foot(1, -2.6F, 6.8F, -4.6F, 4, 0, 0, -0.2F, 0.3F, -1).longer(0.08F, 0.2F);
        Stance fly = new Stance().set(Stance.HIPS, 0, 12.8F, 3.2F).set(Stance.LEAN, 44, 0, 0).set(Stance.WAIST, 14, 0, 0).set(Stance.HEAD, 8, 0, 0)
                .hand(0, 10.4F, 17.4F + flap, 9.6F, 78, -16, 0, 0.6F, 0.6F, -0.4F).hand(1, -10.4F, 17.4F - flap, 9.6F, 78, 16, 0, -0.6F, 0.6F, -0.4F)
                .foot(0, 2.4F, 6, 17, 82, 0, 0, 0.15F, -0.2F, -1).foot(1, -2.6F, 6.6F, -7.2F, -4, 0, 0, -0.2F, 0.4F, -1).longer(0.14F, 0.18F);
        Stance reach = new Stance().set(Stance.HIPS, 0, 12.4F, 1).set(Stance.LEAN, 12, 0, 0).set(Stance.WAIST, 10, 0, 0).set(Stance.HEAD, 4, 0, 0)
                .hand(0, 13.2F, 20 + flap, 1.6F, -30, 0, -60, 0.2F, -0.3F, 1).hand(1, -13.2F, 20 - flap, 1.6F, -30, 0, 60, -0.2F, -0.3F, 1)
                .foot(0, 2.8F, 5, 7, 48, 0, 0, 0.2F, 0.3F, -1).foot(1, -2.6F, 0.4F, -6.4F, -16, 0, 0, -0.2F, 0.2F, -1);
        return push.toward(fly, SuppleBody.smooth((t - 1.5F) / 4)).toward(reach, SuppleBody.smooth((t - 11) / 6));
    }

    /** Le nuage de vapeur ou il prend appui : combien de boules. */
    static final int LUMPS = 14;

    /** Une boule du nuage, "age" ticks apres : son milieu et sa demi-taille, en blocs. Ecrase par l'appui, il rebondit, s'etale, et ses boules s'en vont l'une apres l'autre. */
    static float[] cloud(int i, float age, float life) {
        float turn, wide, high, size;
        if (i == 0) {
            turn = wide = 0;
            high = 0;
            size = 0.52F;
        } else if (i < 9) {
            turn = i * 0.785F + 0.3F * hash(i);
            wide = 0.74F;
            high = -0.1F + 0.12F * hash(i + 20);
            size = 0.32F + 0.13F * hash(i + 7);
        } else {
            turn = i * 1.257F + 0.5F;
            wide = 0.38F;
            high = 0.2F + 0.1F * hash(i + 3);
            size = 0.33F + 0.12F * hash(i + 5);
        }
        float spring = (float) (Math.exp(-age / 3.2F) * Math.cos(age * 0.8F)), out = 1 + 0.4F * spring + 0.2F * age / life, end = life * (0.6F + 0.4F * hash(i + 11));
        return new float[]{(float) Math.cos(turn) * wide * out, high * (1 - 0.8F * spring) - 0.26F * (float) Math.exp(-age / 3.2F), (float) Math.sin(turn) * wide * out,
                size * Math.min(1, age / 1.5F) * (1 - 0.3F * spring) * SuppleBody.smooth((end - age) / (0.3F * life))};
    }

    private static float hash(float n) {
        double s = Math.sin(n * 127.1 + 311.7) * 43758.547;
        return (float) (s - Math.floor(s));
    }

    // ------------------------------------------------------------------ les rubans de vapeur de la Fulgurance

    static final int RIBBONS = 3;
    /** Ou commence la boucle qui termine un ruban, et de combien elle tourne, en radians. */
    private static final float CURL = 0.7F, CURL_TURN = 5;

    /** Le milieu d'un ruban, de son debut (0) a sa pointe (1) : une spirale autour de lui, puis une boucle de plus en plus serree. En blocs, depuis ses pieds. */
    static float[] ribbon(int kind, float s, float time, float start) {
        float[] p = spiral(kind, Math.min(s, CURL), time, start);
        if (s <= CURL) return p;
        float[] q = spiral(kind, CURL - 0.02F, time, start);
        float tx = p[0] - q[0], ty = p[1] - q[1], tz = p[2] - q[2], k = (float) Math.sqrt(tx * tx + ty * ty + tz * tz);
        tx /= k;
        ty /= k;
        tz /= k;
        // vers le haut et un peu vers dehors, en travers de son elan
        float ox = p[0], oz = p[2], o = (float) Math.sqrt(ox * ox + oz * oz), ux = 0.7F * ox / o, uy = 1, uz = 0.7F * oz / o, d = ux * tx + uy * ty + uz * tz;
        ux -= d * tx;
        uy -= d * ty;
        uz -= d * tz;
        k = (float) Math.sqrt(ux * ux + uy * uy + uz * uz);
        float a = (s - CURL) / (1 - CURL) * CURL_TURN, tight = 0.145F, sin = (float) Math.sin(a), cos = (float) Math.cos(a), size = kind == 0 ? 0.24F : 0.29F;
        float ahead = size * (sin - tight * (a * sin + cos - 1)), up = size * (1 - cos - tight * (sin - a * cos)) / k;
        return new float[]{p[0] + tx * ahead + ux * up, p[1] + ty * ahead + uy * up, p[2] + tz * ahead + uz * up};
    }

    private static float[] spiral(int kind, float s, float time, float start) {
        float round, wide, high;
        switch (kind) {
            // autour des jambes, dans un sens ; autour du torse et des bras, dans l'autre ; et de la poitrine jusqu'au-dessus de la tete
            case 0 -> {
                round = start + time * 0.12F + s * 6.6F;
                wide = 0.4F + 0.4F * s;
                high = 0.1F + 0.75F * s;
            }
            case 1 -> {
                round = start - time * 0.1F - s * 7.2F;
                wide = 0.58F + 0.24F * s;
                high = 0.7F + 0.75F * s;
            }
            default -> {
                // celui-la suit son dos, pour ne jamais passer devant son visage : de l'epaule gauche a la droite
                round = -1.05F + 0.28F * (float) Math.sin(time * 0.05F + start) + s * 5.8F;
                wide = 0.6F - 0.1F * s + 0.3F * s * s;
                high = 1.14F + 0.98F * s;
            }
        }
        high += 0.06F * (float) Math.sin(time * 0.17F + s * 9);
        return new float[]{(float) Math.cos(round) * wide, high, (float) Math.sin(round) * wide};
    }

    /** Sa demi-largeur : une pointe, un beau ventre, puis de plus en plus fin dans la boucle. */
    static float ribbonWidth(float s) { return 0.05F + 0.22F * (float) Math.pow(Math.sin(Math.PI * Math.pow(Math.min(1, Math.max(0, s)), 0.8)), 0.6); }

    /** Le bras droit vise plus haut ou plus bas (degres) : le coup part vers ce qu'on regarde. */
    static Stance aim(Stance s, float up) {
        float a = (float) Math.toRadians(up), y = s.v[Stance.HANDS + 1] - 19.5F, z = s.v[Stance.HANDS + 2] + 4;
        s.v[Stance.HANDS + 1] = 19.5F + (float) (y * Math.cos(a) - z * Math.sin(a));
        s.v[Stance.HANDS + 2] = -4 + (float) (z * Math.cos(a) + y * Math.sin(a));
        s.v[Stance.HANDS + 3] -= up;
        s.v[Stance.WAIST] -= up * 0.35F;
        return s;
    }

    /**
     * Par ses propres yeux, en pixels (l'oeil a l'origine, on regarde vers -Z) : l'epaule puis le poing d'un bras au repos (hit 0) ou qui frappe (1).
     * "side" : 1 pour le droit, -1 pour le gauche.
     */
    static float[] eyes(float hit, float drop, float side) {
        return new float[]{side * (13.5F - 3 * hit), -14.5F + 3 * hit - drop, 4 - 4 * hit, side * (9.4F - 7.6F * hit), -7.4F + 4.6F * hit - drop, -14.4F - 9.6F * hit};
    }

    /** Ce que fait la main droite avec un objet, par-dessus le reste du corps : le manger, se proteger, viser, armer un lancer. */
    enum Hold {MOUTH, SHIELD, BOW, THROW}

    static Stance hold(Stance s, Hold hold, float up) {
        return switch (hold) {
            case MOUTH -> s.hand(0, 1.6F, 20.6F, -9.4F, -128, 24, 0, 0.9F, -0.7F, 0.3F);
            case SHIELD -> s.hand(0, 2.6F, 16.4F, -10, -74, 36, 0, 0.8F, -0.8F, 0.2F);
            case THROW -> s.hand(0, 8.6F, 27.4F, 2.4F, -188, 0, 0, 0.7F, 0, 0.8F);
            case BOW -> aim(s.hand(0, 3, 19.4F, -13.4F, -92, 8, 0, 0.8F, -0.6F, 0.1F), up).hand(1, -1.6F, s.v[Stance.HANDS + 1] - 0.4F, -8.4F, -92, -34, 0, -1, -0.2F, 0.3F);
        };
    }
}
