"""La bibliotheque d'arbres : chaque forme est dessinee (tronc, charpente, volumes de la couronne), puis les rameaux poussent vers la lumiere
comme de vraies branches (colonisation de l'espace), s'affinent, et portent leurs bouquets au bout. Resultat : des cases de branche (vers quelle case
elles tiennent, leur grosseur), des cases de bouquet, et des racines qui epousent le terrain au moment de planter."""
import numpy as np
RAD = np.array([.055, .08, .115, .16, .23, .32, .44, .60, .80, 1.05, 1.35, 1.75, 2.25, 2.9])
def code(d): return int((d[1]+1)*9+(d[2]+1)*3+d[0]+1)
def sens(k): return k % 3-1, k//9-1, k//3 % 3-1
def courbe(pts, pas=.7):
    """Une courbe douce qui passe par les points."""
    P = np.asarray(pts, float); P = np.concatenate([[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]); o = [P[1]]
    for i in range(1, len(P)-2):
        n = max(1, int(np.ceil(np.linalg.norm(P[i+1]-P[i])/pas))); t = np.arange(1, n+1)[:, None]/n; a, b, c, d = P[i-1:i+3]; o.extend(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.array(o)
class Arbre:
    def __init__(s, ess, feu, graine, r_bout=.055, e=2.35): s.ess, s.feu, s.R, s.p, s.par, s.rmin, s.rb, s.e, s.rac, s.libre = ess, feu, np.random.default_rng(graine), [], [], [], r_bout, e, [], []
    def noeud(s, p, par, r=0): s.p.append(np.asarray(p, float)); s.par.append(par); s.rmin.append(r); return len(s.p)-1
    def tige(s, pts, r0, r1, depuis=-1, puis=1.):
        """Un membre dessine : il passe par pts et s'affine de r0 a r1. Rend ses noeuds."""
        c = courbe(pts); l = []; par = depuis
        for i, q in enumerate(c if depuis < 0 else c[1:]): t = (i+(depuis >= 0))/max(1, len(c)-1); par = s.noeud(q, par, r0+(r1-r0)*t**puis); l.append(par)
        return l
    def pousse(s, cibles, depuis, di=7., dk=1.7, pas=.85, haut=0., tours=60, mou=.16):
        """Les rameaux poussent vers les cibles les plus proches ; une cible atteinte disparait."""
        C = np.asarray(cibles, float); s.cib = getattr(s, "cib", [])+[C]; actifs = list(depuis); neuf = []
        for _ in range(tours):
            if not len(C): break
            P = np.array([s.p[i] for i in actifs]); d2 = ((C[:, None]-P[None])**2).sum(2); j = d2.argmin(1); m = d2[np.arange(len(C)), j]; ok = m < di*di
            if not ok.any(): di *= 1.35; continue
            crois = {}
            for c, k in zip(C[ok], j[ok]): crois.setdefault(k, []).append(c)
            bouge = False
            for k, l in crois.items():
                v = np.array(l)-P[k]; v = (v/np.maximum(1e-6, np.linalg.norm(v, axis=1))[:, None]).mean(0)+(0, haut, 0)+s.R.normal(0, mou, 3); n = np.linalg.norm(v)
                if n < .05: continue
                q = P[k]+v/n*pas
                if np.min(((P-q)**2).sum(1)) < (pas*.45)**2: continue
                i = s.noeud(q, actifs[k]); actifs.append(i); neuf.append(i); bouge = True
            P = np.array([s.p[i] for i in actifs]); d2 = ((C[:, None]-P[None])**2).sum(2).min(1); C = C[d2 > dk*dk]
            if not bouge: break
        return neuf
    def nuage(s, c, r, n, coque=.35):
        """n cibles dans un volume bossele autour de c, plutot vers le bord."""
        d = s.R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; return np.asarray(c)+d*np.asarray(r)*(coque+(1-coque)*s.R.random((n, 1))**.5)*(1+.18*np.sin(d[:, :1]*5+d[:, 2:]*4+s.R.random()*6))
    def racines(s, n, L, r, a0=None):
        a0 = s.R.random()*6.28 if a0 is None else a0
        for i in range(n):
            a = a0+6.283*i/n+s.R.uniform(-.4, .4); l = L*s.R.uniform(.6, 1.2); c = [(0, 0)]; x = z = 0.
            for k in range(int(l/.8)): a += s.R.uniform(-.35, .35); x += np.cos(a)*.8; z += np.sin(a)*.8; c.append((x, z))
            s.rac.append((np.array(c), r*s.R.uniform(.75, 1.1)))
    def deforme(s, f, depuis=0): s.p = [f(q) if i >= depuis else q for i, q in enumerate(s.p)]; return s
    def fini(s, esp=1.25, rf=.12, garde=.9, haut=.35, plus=(), extra=None, touffu=0.):
        """Les grosseurs (chaque branche porte la somme de ses filles), les cases, puis les bouquets au bout des rameaux."""
        n = len(s.p); r = np.zeros(n); fils = [[] for _ in range(n)]; [fils[p].append(i) for i, p in enumerate(s.par) if p >= 0]; ordre = []; pile = [i for i in range(n) if s.par[i] < 0]
        while pile: i = pile.pop(); ordre.append(i); pile += fils[i]
        for i in reversed(ordre): r[i] = max(s.rmin[i], (sum(r[j]**s.e for j in fils[i]))**(1/s.e) if fils[i] else s.rb)
        r *= [1+.22*np.exp(-max(0, s.p[i][1])/(.3+r[i]*.6))*(s.rmin[i] > .2) for i in range(n)]; s.r_ = r; cell = {}; der = {}; bouts = []
        for i in ordre:
            q = np.floor(s.p[i]+.5).astype(int); p = s.par[i]; k = int(np.abs(RAD-r[i]).argmin())
            if p < 0: cell.setdefault(tuple(q), [None, k]); der[i] = tuple(q); continue
            a = np.array(der[p]); m = int(np.abs(q-a).max()); prev = tuple(a)
            for j in range(1, m+1):
                c = tuple(int(v) for v in np.floor(a+(q-a)*j/m+.5))
                if c == prev: continue
                if c in cell: cell[c][1] = max(cell[c][1], k) if cell[c][0] == prev else cell[c][1]
                else: cell[c] = [prev, k]
                prev = c
            der[i] = prev
        s.cell = cell; s.corps = set()   # l'interieur des gros troncs arrete le joueur
        for c, (p, k) in cell.items():
            if RAD[k] > .7:
                e = int(RAD[k]); [s.corps.add((c[0]+x, c[1], c[2]+z)) for x in range(-e, e+1) for z in range(-e, e+1) if np.hypot(x, z) < RAD[k]-.35 and (c[0]+x, c[1], c[2]+z) not in cell]
        F = {}; cand = [i for i in ordre if r[i] <= rf and s.par[i] >= 0 and s.rmin[i] == 0]; cand.sort(key=lambda i: (len(fils[i]) > 0, s.R.random())); mil = np.mean([s.p[i] for i in cand], 0) if cand else np.zeros(3)
        occ = lambda c: c in cell or c in F
        def met(t, nom):
            b = np.floor(t+.5).astype(int); best = None
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    for z in (-1, 0, 1):
                        c = (int(b[0]+x), int(b[1]+y), int(b[2]+z))
                        if occ(c) or c in s.corps: continue
                        d = ((np.array(c)-t)**2).sum()
                        if d < 1.6 and (best is None or d < best[0]): best = (d, c)
            if best and all((best[1][0]-a)**2+(best[1][1]-b_)**2+(best[1][2]-c)**2 >= esp*esp for a, b_, c in F): F[best[1]] = nom; return True
        for i in cand:
            if s.R.random() > garde: continue
            d = s.p[i]-s.p[s.par[i]]; t = s.p[i]+d/max(1e-6, np.linalg.norm(d))*(.7 if not fils[i] else .1)+(0, haut, 0); met(t, s.feu if not callable(s.feu) else s.feu(s.R))
        if touffu and cand:   # la couronne se remplit : des bouquets partout ou un rameau est tout pres
            Q = np.array([s.p[i] for i in cand])
            for q in np.concatenate(s.cib):
                if s.R.random() < touffu and np.min(((Q-q)**2).sum(1)) < 1.6: met(q+(0, .1, 0), s.feu if not callable(s.feu) else s.feu(s.R))
        for t, nom in plus: met(np.asarray(t, float), nom)
        extra and extra(s, F, cell); s.F = F; s.r = max(max(abs(c[0]), abs(c[2])) for c in list(cell)+list(F)); s.n = (len(cell), len(F)); return s
# ================================================================ les cerisiers : quinze dessins
def cerisier(g, tr, r0, r1, lobes, n, rac=None, charp=(), retombe=0., esp=1.02, garde=.97, puis=.8, tors=None, coque=.35, dk=1.7, feu="fe_cerisier"):
    """tr : les points du tronc ; charp : les branches maitresses (depuis quelle fraction du tronc, points, grosseur) ; lobes : (centre, rayons, poids)."""
    t = Arbre("cerisier", feu, g); T_ = t.tige(tr, r0, r1, puis=puis); src = T_[int(len(T_)*.72):]
    for f, pts, r in charp: k = T_[min(len(T_)-1, int(f*len(T_)))]; b = t.tige([t.p[k]]+[t.p[k]+np.asarray(q, float) for q in pts], r, r*.42, k); src += b[len(b)//3:]
    S = sum(l[2] for l in lobes); t.pousse(np.concatenate([t.nuage(c, r, int(n*1.35*w/S), coque) for c, r, w in lobes]), src, dk=dk); top = np.array(tr[-1], float)
    if retombe: R_ = max(np.hypot(p[0]-top[0], p[2]-top[2]) for p in t.p); t.deforme(lambda q: q-(0, retombe*np.clip((np.hypot(q[0]-top[0], q[2]-top[2])/R_-.45)/.55, 0, 1)**1.7, 0), len(T_))
    rac and t.racines(rac[0], rac[1]*1.1, rac[2]*1.25); return t.fini(esp, garde=garde, touffu=.62)
CERISIERS = dict(
    # quatre petits
    cer_p=[lambda: cerisier(11, [(0, 0, 0), (.1, 1.5, 0), (-.2, 3, .2)], .30, .17, [((-.6, 4.8, .3), (2., 1.7, 1.9), 3), ((1.3, 4., -.5), (1.4, 1., 1.3), 1.5)], 85, (3, 1.4, .13)),
        lambda: cerisier(12, [(0, 0, 0), (.4, 1.4, .1), (.3, 2.6, -.2), (1., 3.8, 0)], .34, .17, [((1.8, 5., .2), (2.3, 1.4, 1.9), 3), ((-.9, 4.3, .8), (1.4, 1.1, 1.4), 1.6)], 100, (4, 1.7, .15), [(.45, [(-.9, .9, .5), (-1.3, 1.8, .9)], .15)], .5),
        lambda: cerisier(13, [(0, 0, 0), (-.3, 1.1, .3), (.3, 2.3, .4), (.2, 3.4, -.2)], .32, .17, [((.2, 5.6, -.2), (1.5, 2., 1.5), 3), ((1.7, 3.9, 1.), (1.2, .9, 1.2), 1.2), ((-1.6, 4.1, -.7), (1.3, .9, 1.2), 1.2)], 95, (3, 1.5, .14)),
        lambda: cerisier(14, [(0, 0, 0), (.5, .9, .2), (1.4, 1.8, .3), (2.5, 2.7, 0)], .36, .17, [((3.4, 3.7, -.1), (2.2, 1.1, 1.7), 3), ((.9, 3.8, .7), (1.5, 1., 1.4), 1.6)], 95, (4, 1.9, .16), (), .9)],
    # quatre moyens
    cer_m=[lambda: cerisier(21, [(0, 0, 0), (.5, 1.6, .1), (-.1, 3.4, .6), (.6, 5., .5)], .62, .30, [((1.8, 7.4, .9), (3.2, 1.7, 2.8), 3.4), ((-2.6, 6.2, 1.6), (2., 1.2, 1.9), 1.6), ((1.2, 6.2, -2.9), (2.2, 1.2, 1.7), 1.6)], 190, (5, 2.7, .26), [(.6, [(-1.4, .9, .7), (-2.7, 1.9, .8)], .24), (.75, [(.5, .8, -1.5), (.9, 1.6, -2.9)], .22)], 1.),
        lambda: cerisier(22, [(0, 0, 0), (-.7, 1.5, .4), (-.5, 3.1, 1.2), (-1.5, 4.6, 1.5), (-1.6, 6.2, 1.1)], .66, .28, [((-2., 8.4, 1.), (2.7, 1.7, 2.5), 3), ((1.7, 6.3, .9), (2.4, 1.2, 1.9), 1.8), ((-4., 6., -.9), (1.9, 1., 1.8), 1.3), ((-1.2, 6.3, 3.7), (1.9, 1.1, 1.6), 1.2)], 200, (5, 2.9, .28), [(.5, [(1.2, .8, -.3), (2.6, 1.6, 0)], .26), (.68, [(-1.4, .5, -1.3), (-2.3, .9, -2.3)], .21)], .8),
        lambda: cerisier(23, [(0, 0, 0), (.9, 1.2, -.2), (2.2, 2.5, -.1), (3.2, 4., .6)], .70, .30, [((4.6, 6., .8), (3.4, 1.6, 2.7), 3.3), ((.4, 6.1, -1.5), (2.4, 1.3, 2.1), 2), ((3., 5.2, 3.7), (2., 1.1, 1.5), 1.2)], 190, (6, 3.1, .30), [(.42, [(-.9, 1.4, -.6), (-1., 3., -1.1)], .27)], 1.6),
        lambda: cerisier(24, [(0, 0, 0), (.1, 1., .2), (-.3, 2.2, .1)], .72, .55, [((-3.2, 6.6, .9), (2.4, 1.6, 2.2), 2.2), ((2.5, 7.2, -.5), (2.5, 1.7, 2.3), 2.4), ((.2, 6.4, 3.), (2., 1.3, 1.7), 1.4), ((.3, 5.7, -3.2), (1.8, 1.1, 1.6), 1.1)], 210, (6, 2.8, .28), [(.9, [(-1.2, 1.5, .3), (-1.5, 3.2, .4), (-2.4, 4.3, .7)], .36), (.95, [(1.3, 1.4, -.3), (1.7, 3.2, -.2), (2.4, 4.6, -.5)], .38), (.85, [(.2, 1.4, 1.2), (.5, 2.9, 2.2)], .26)], .7)],
    # quatre grands
    cer_g=[lambda: cerisier(31, [(0, 0, 0), (.9, 1.8, .2), (.4, 3.7, 1.), (1.9, 5.3, 1.1), (2.6, 7., .4)], 1.12, .5, [((3.2, 10.2, .4), (4.4, 2.1, 3.8), 3.6), ((-3.6, 8.3, 1.9), (3.3, 1.5, 2.8), 2.2), ((7., 7.2, -1.5), (2.8, 1.3, 2.4), 1.6), ((1.7, 8.1, -4.7), (3., 1.4, 2.2), 1.7), ((1.6, 8., 5.3), (2.8, 1.4, 2.), 1.4)], 400, (7, 4.6, .46), [(.52, [(-1.9, 1.2, .5), (-3.8, 2.2, .4), (-5.4, 3.4, .9)], .44), (.72, [(2., .5, -.8), (4., 1.1, -1.7)], .36), (.66, [(-.3, 1.2, -2.1), (.1, 2.2, -4.1)], .34), (.74, [(-.3, .9, 1.8), (-.4, 1.7, 3.7)], .32)], 1.9),
        lambda: cerisier(32, [(0, 0, 0), (-1.2, 1.5, .3), (-2.5, 3.3, -.3), (-2.4, 5.3, -1.), (-3.6, 7., -.9)], 1.15, .5, [((-4.6, 10., -1.), (4.2, 2.1, 3.7), 3.4), ((2., 7.6, .4), (3.6, 1.6, 2.8), 2.4), ((-8.6, 7.2, .8), (2.8, 1.3, 2.4), 1.5), ((-2.8, 8., 4.3), (2.9, 1.5, 2.2), 1.7)], 390, (7, 4.8, .48), [(.42, [(1.7, 1.4, .3), (3.6, 2.5, .3), (5.6, 3.3, .7)], .46), (.78, [(-2.1, .2, .7), (-4.2, .5, 1.3)], .34), (.62, [(0, 1.3, 2.), (-.4, 2.4, 4.)], .34)], 2.2),
        lambda: cerisier(33, [(0, 0, 0), (.3, 2., -.4), (-.4, 4., -.2), (.3, 6.2, .5), (0, 8.6, .8)], 1.05, .42, [((.2, 11.6, .8), (3.4, 2.1, 3.2), 2.8), ((4., 9., -.6), (2.8, 1.3, 2.4), 1.6), ((-4.2, 8.2, -1.2), (2.9, 1.3, 2.5), 1.7), ((.8, 7.6, 4.8), (2.7, 1.3, 2.2), 1.5), ((-.9, 6.6, -4.8), (2.6, 1.2, 2.2), 1.3)], 400, (6, 4., .42), [(.45, [(.1, .9, -2.1), (-.4, 1.8, -4.)], .34), (.52, [(-2., 1.1, -.5), (-3.8, 2.2, -.8)], .36), (.58, [(.5, .8, 2.), (.6, 1.6, 4.)], .33), (.7, [(1.9, .9, -.6), (3.6, 1.9, -1.1)], .32)], 1.3),
        lambda: cerisier(34, [(0, 0, 0), (.2, 1.5, .2), (.8, 2.8, -.1)], 1.25, .85, [((-4., 8.8, 1.2), (3.6, 1.9, 3.), 2.6), ((4.4, 9.8, -.6), (3.8, 2., 3.2), 2.9), ((.6, 9., -4.6), (3., 1.6, 2.3), 1.7), ((1.6, 8.4, 4.8), (3., 1.6, 2.3), 1.7)], 410, (8, 4.7, .5), [(.85, [(-1.7, 1.7, .5), (-2.4, 3.8, .4), (-4., 5.3, 1.1)], .58), (.95, [(1.6, 1.9, -.5), (1.7, 4.2, -.2), (3.2, 6., -.6)], .62), (.9, [(-.2, 1.9, -1.5), (.1, 3.9, -3.3)], .44), (.9, [(.4, 1.8, 1.7), (.8, 3.6, 3.6)], .42)], 1.5)],
    # deux anciens
    cer_a=[lambda: cerisier(41, [(0, 0, 0), (1.3, 1.9, .3), (2.9, 3.6, -.2), (2.6, 5.8, .6), (3.9, 7.6, 1.)], 1.95, .85, [((4.8, 11.4, 1.), (5.6, 2.3, 4.8), 3.8), ((-4.2, 9.2, 2.2), (4.4, 1.8, 3.5), 2.8), ((10.4, 7.8, -1.2), (3.6, 1.6, 3.1), 2), ((2.6, 9., -6.6), (4., 1.7, 2.9), 2.2), ((3., 8.8, 7.4), (3.7, 1.6, 2.6), 1.9)], 620, (10, 7.4, .82), [(.5, [(-2.1, 1.5, .6), (-4.4, 2.2, .3), (-7., 3.7, 1.2)], .74), (.74, [(2.6, .4, -.7), (5., .3, -1.8), (7., .9, -2.4)], .60), (.62, [(-.5, 1.3, -2.5), (.2, 2.3, -5.4)], .56), (.72, [(-.6, .9, 2.4), (-.2, 1.9, 5.4)], .52)], 2.6, 1.35),
        lambda: cerisier(42, [(0, 0, 0), (-.7, 1.6, -.4), (-.2, 3.4, -.9), (-1.2, 5., -.6)], 2.1, 1.25, [((-1.6, 11., -.6), (5., 2.5, 4.5), 3.4), ((6.2, 7.6, 1.2), (4.4, 1.7, 3.4), 2.6), ((-8., 8.6, .6), (4., 1.7, 3.3), 2.4), ((.6, 7.4, 7.), (4., 1.7, 2.8), 2.1), ((-2., 8., -7.4), (4., 1.7, 2.8), 2.1)], 640, (11, 7.8, .86), [(.6, [(2.6, .9, .8), (5., .9, .4), (7.6, 2.4, 1.6)], .78), (.85, [(-2.4, 1.1, .3), (-4.4, 1.3, 1.1), (-6.4, 2.6, .8)], .70), (.7, [(.7, .8, 2.7), (1.2, 1.5, 5.6)], .60), (.8, [(-.3, 1.2, -2.6), (-.9, 1.9, -5.4)], .60), (.98, [(.3, 2.4, .3), (-.5, 4.6, 0)], .72)], 2.4, 1.35)],
    # le monumental
    cer_x=[lambda: cerisier(51, [(0, 0, 0), (1.1, 2.7, .5), (.4, 5.6, -.4), (1.6, 8.6, .4), (1., 11.6, .8)], 2.9, 1.35, [((1.2, 18.6, .8), (7.6, 3.4, 7.), 4), ((-9.4, 14.2, 2.6), (6., 2.5, 5.), 3.2), ((11.6, 13.4, -1.6), (6., 2.4, 5.), 3.2), ((2.2, 13., -10.8), (5.8, 2.4, 4.4), 2.9), ((-.4, 12.6, 11.4), (5.8, 2.4, 4.4), 2.9), ((-7.6, 10.6, -7.6), (3.9, 1.7, 3.4), 1.5), ((8.6, 10.4, 8.), (3.9, 1.7, 3.4), 1.5)], 1250, (14, 11.5, 1.2), [(.5, [(-3.2, 2.1, .8), (-6.4, 3.1, .6), (-9.8, 5.2, 2.)], 1.05), (.6, [(3.3, 1.3, -.7), (6.8, 1.6, -1.6), (9.8, 3.4, -1.8)], 1.0), (.66, [(.3, 1.6, -3.4), (.5, 2.2, -7.), (1., 3.2, -10.)], .92), (.7, [(-.8, 1.2, 3.4), (-1.6, 1.6, 7.), (-1.4, 2.4, 10.4)], .92), (.42, [(-2.4, 1.6, -2.3), (-4.8, 2.8, -4.9)], .62), (.48, [(2.5, 1.2, 2.4), (5.2, 2.2, 5.2)], .62)], 3.4, 1.42)])
# ================================================================ les oliviers : huit dessins, jeunes, adultes, anciens
def olivier(g, brins, tr, r0, r1, lobes, n, rac, charp=(), ouvre=.5, tour=1., esp=1.05, garde=.95):
    """brins : le tronc est fait de plusieurs brins qui s'enroulent, parfois ecartes au pied (tronc creux) ; ils se rejoignent sous la charpente."""
    t = Arbre("olivier", lambda R: "fe_olivier", g); C = courbe(tr, .9); m = len(C); prin = None
    for b in range(brins):
        a = 6.283*b/brins; pts = [q+np.array((np.cos(a+tour*i/m*3.2), 0, np.sin(a+tour*i/m*3.2)))*ouvre*(1.35-1.0*i/(m-1) if brins > 1 else 0) for i, q in enumerate(C)]; l = t.tige(pts, r0*(1 if b == 0 else .85), r1*(1 if b == 0 else .7)); prin = prin or l
    src = prin[int(len(prin)*.75):]
    for f, pts, r in charp: k = prin[min(len(prin)-1, int(f*len(prin)))]; b = t.tige([t.p[k]]+[t.p[k]+np.asarray(q, float) for q in pts], r, r*.4, k); src += b[len(b)//3:]
    S = sum(l[2] for l in lobes); t.pousse(np.concatenate([t.nuage(c, r, int(n*w/S), .3) for c, r, w in lobes]), src, dk=1.6, mou=.26); t.racines(*rac); return t.fini(esp, garde=garde, haut=.2, touffu=.5)
OLIVIERS = dict(
    oli_j=[lambda: olivier(61, 1, [(0, 0, 0), (.3, 1.2, .1), (0, 2.3, .3)], .26, .16, [((.2, 3.9, .3), (1.6, 1.4, 1.5), 3), ((1.4, 3.1, -.6), (1., .8, 1.), 1)], 70, (4, 1.4, .13)), lambda: olivier(62, 2, [(0, 0, 0), (-.3, 1., .3), (-.9, 2.1, .2)], .24, .17, [((-1.7, 3.6, .4), (1.6, 1.2, 1.5), 2.4), ((.6, 3.5, -.3), (1.4, 1.1, 1.3), 1.8)], 80, (4, 1.6, .14), [(.7, [(.8, .7, -.2), (1.3, 1.4, -.4)], .13)], .22)],
    oli=[lambda: olivier(63, 3, [(0, 0, 0), (.3, 1.2, .2), (.1, 2.6, .1)], .42, .34, [((-1.9, 5., .6), (2., 1.4, 1.8), 2), ((2., 5.3, -.3), (2.2, 1.5, 1.9), 2.4), ((.3, 4.7, 2.2), (1.6, 1.1, 1.5), 1.3), ((.1, 4.6, -2.3), (1.6, 1.1, 1.4), 1.2)], 170, (7, 2.7, .26), [(.85, [(-1.1, 1., .4), (-1.7, 2., .5)], .27), (.9, [(1., 1.1, -.2), (1.7, 2.3, -.3)], .29), (.9, [(.1, .9, 1.1), (.3, 1.7, 1.9)], .20)], .27, 1.),
        lambda: olivier(64, 3, [(0, 0, 0), (-.5, 1., .2), (-1.5, 2.1, .5), (-1.7, 3.3, .3)], .44, .33, [((-2.7, 5.5, .3), (2.4, 1.5, 2.1), 2.6), ((1.1, 4.4, .5), (2.1, 1.2, 1.8), 1.9), ((-1.6, 4.7, -2.5), (1.8, 1.1, 1.4), 1.3)], 170, (7, 2.9, .27), [(.55, [(1.2, .8, 0), (2.3, 1.7, .1)], .28), (.85, [(-.2, .7, -1.2), (0, 1.3, -2.1)], .20)], .28, 1.2),
        lambda: olivier(65, 2, [(0, 0, 0), (.2, .9, 0), (0, 1.7, .2)], .50, .42, [((-2.3, 4.6, -.6), (2., 1.4, 1.8), 2), ((1.9, 4.9, .9), (2.1, 1.5, 1.9), 2.2), ((0, 5.8, 0), (1.6, 1., 1.5), 1.1)], 165, (6, 2.6, .27), [(.9, [(-1.1, 1.2, -.3), (-1.4, 2.5, -.4)], .31), (.95, [(1., 1.3, .4), (1.4, 2.7, .7)], .32)], .40, .8)],
    oli_g=[lambda: olivier(66, 5, [(0, 0, 0), (.5, 1.5, .3), (.1, 3.2, .1), (.5, 4.2, .2)], .72, .50, [((-3.6, 6.6, .8), (3.1, 1.8, 2.6), 2.6), ((3.8, 7.1, -.5), (3.2, 1.9, 2.7), 2.8), ((.4, 8.2, .3), (2.6, 1.4, 2.4), 1.6), ((.6, 6.1, 3.9), (2.5, 1.4, 2.), 1.7), ((-.2, 6., -3.9), (2.5, 1.4, 2.), 1.7)], 380, (10, 5.2, .52), [(.72, [(-1.7, 1., .5), (-3.2, 2.4, .5)], .46), (.8, [(1.7, 1.1, -.4), (3., 2.7, -.3)], .48), (.78, [(.2, .9, 1.7), (.5, 2., 3.3)], .36), (.78, [(-.2, .8, -1.7), (-.4, 1.9, -3.3)], .36)], .74, 1.1),
        lambda: olivier(67, 4, [(0, 0, 0), (-.7, 1.3, .3), (-2., 2.6, .2), (-2.7, 4.1, .7)], .74, .48, [((-4.6, 6.9, .8), (3.3, 1.8, 2.8), 3), ((1.6, 5.9, -.4), (3., 1.6, 2.4), 2.4), ((-2.4, 6.1, 4.), (2.5, 1.4, 2.), 1.6), ((-3., 6., -3.1), (2.4, 1.3, 1.9), 1.5)], 370, (10, 5.4, .54), [(.5, [(1.7, 1., -.3), (3.4, 2.4, -.5)], .48), (.82, [(.1, .9, 1.8), (.2, 1.8, 3.3)], .36), (.82, [(-.3, .8, -1.7), (-.2, 1.6, -3.)], .34)], .76, 1.3),
        # l'ancien fendu : deux moities ecartees qu'un creux traverse
        lambda: olivier(68, 2, [(0, 0, 0), (0, 1.4, 0), (.2, 2.8, .2), (0, 3.9, .1)], 1.05, .66, [((-4., 6.6, -.4), (3.1, 1.8, 2.7), 2.7), ((3.9, 6.8, .6), (3.2, 1.8, 2.7), 2.7), ((.1, 7.7, -.3), (2.5, 1.4, 2.4), 1.6), ((.3, 5.9, 3.7), (2.4, 1.3, 1.9), 1.4)], 360, (11, 5.6, .58), [(.8, [(-1.8, 1.1, -.2), (-3.4, 2.5, -.3)], .50), (.86, [(1.8, 1.1, .3), (3.4, 2.6, .5)], .50), (.8, [(.1, .8, 1.7), (.2, 1.8, 3.1)], .34)], 1.0, .5)])
# ================================================================ les pins japonais : le tronc sinue, chaque branche porte des coussins d'aiguilles
def pin(g, tr, r0, r1, cous, rac, esp=.98, ess="pin", feu="fe_pin", dens=15, plat=.30, souple=.2):
    """cous : (fraction du tronc, bout de la branche par rapport au tronc, rayon du coussin, petits coussins autour)."""
    t = Arbre(ess, feu, g, .06); tr = [(x, y*(1.32 if feu == "fe_pin" and tr[-1][1] > 6 else 1.12), z) for x, y, z in tr]; T_ = t.tige(tr, r0, r1, puis=.75); R = t.R; pads = []
    for f, v, rc, nb in cous:
        k = T_[min(len(T_)-1, int(f*len(T_)))]; v = np.asarray(v, float); o = t.p[k]; L = np.linalg.norm(v); a = R.normal(0, L*.10, 3)*(1, .7, 1); m = [o, o+v*.35+a+(0, -.08*L, 0), o+v*.72-a*.6, o+v]; r = .11+.030*L+.022*rc
        l = t.tige(m, r*1.25, r*.62, k) if L > .8 else [k]; c0 = o+v; C = [(c0, rc)]+[(c0+np.array((np.cos(q), R.uniform(-.25, .35), np.sin(q)))*rc*R.uniform(.7, .95), rc*R.uniform(.45, .68)) for q in R.uniform(0, 6.28)+np.arange(nb)*6.28/max(1, nb)+R.uniform(-.5, .5, nb)]
        yp = int(np.floor(c0[1]+.9)); pads += [(c0, rc*1.12, yp)]+[(c, q*1.08, yp+(i == 2)) for i, (c, q) in enumerate(C[1:])]
        for c, q in C: n = int(dens*.40*q**1.5)+3; w = R.random(n)*6.28; e = np.sqrt(R.random(n))*q*(1+.22*np.sin(w*3+g)); t.pousse(np.stack([c[0]+np.cos(w)*e, np.full(n, yp-.62)+R.normal(0, .15, n), c[2]+np.sin(w)*e], 1), l[-3:], di=q*2+3, dk=.95, pas=.8, haut=.05, mou=souple)
    t.racines(*rac)
    def plateaux(s, F, cell):
        """Chaque etage est une galette plate, nette dessous, un peu bombee dessus : les nuages des pins japonais."""
        for c, q, y in pads:
            f = R.random(3)*6.28; e = int(q)+2
            for h, k in ((0, 1.), (1, .60 if q > 1.5 else .42 if feu != "fe_pin" else 0)):
                for x in range(-e, e+1):
                    for z in range(-e, e+1):
                        m = (int(np.floor(c[0]+.5))+x, y+h, int(np.floor(c[2]+.5))+z); d = np.hypot(m[0]-c[0], m[2]-c[2]); w = np.arctan2(m[2]-c[2], m[0]-c[0])
                        if d < q*k*(1+.16*np.sin(2*w+f[0])+.12*np.sin(3*w+f[1]))+.12 and m not in s.corps and (m not in cell or RAD[cell[m][1]] < .13 and m not in {tuple(v[0]) for v in cell.values() if v[0]}): cell.pop(m, None); F[m] = feu
    return t.fini(esp, garde=0, haut=.2, rf=.10, touffu=0, extra=plateaux)
PINS = dict(
    pin_p=[lambda: pin(71, [(0, 0, 0), (.7, 1., .2), (.3, 2.1, .6), (1., 3.2, .5)], .36, .16, [(1, (0, .5, 0), 1.5, 2), (.5, (-1.7, .4, -.5), 1.2, 1), (.7, (1.6, .1, -1.1), 1.1, 1)], (5, 2., .18)), lambda: pin(72, [(0, 0, 0), (-.8, .8, .1), (-1.9, 1.7, -.3), (-2.4, 2.9, .2)], .38, .16, [(1, (-.3, .4, 0), 1.6, 2), (.55, (1.6, .8, .3), 1.2, 1), (.8, (-1.5, -.3, -1.4), 1.1, 1)], (5, 2.2, .2)),
        lambda: pin(73, [(0, 0, 0), (.2, 1.3, -.3), (-.4, 2.6, .1), (.3, 3.9, .4), (0, 5., .2)], .38, .15, [(1, (0, .5, 0), 1.3, 1), (.42, (1.8, .3, .4), 1.2, 1), (.6, (-1.7, .3, -.7), 1.2, 1), (.8, (.3, .2, 1.6), 1., 1)], (5, 2., .18))],
    pin=[lambda: pin(74, [(0, 0, 0), (1.3, 1.6, .2), (.6, 3.4, .8), (-.7, 5.2, .5), (-.3, 7.2, -.2), (.8, 8.8, -.1)], .92, .26, [(1, (.4, .8, 0), 2.5, 4), (.34, (4., .6, .8), 2.4, 3), (.52, (-3.8, .7, .9), 2.3, 3), (.66, (1.9, .4, -3.2), 2.1, 3), (.78, (-3., .8, -1.1), 2., 3), (.6, (.7, .2, 3.4), 1.8, 2)], (8, 4.4, .42)),
        lambda: pin(75, [(0, 0, 0), (-1.1, 1.8, -.3), (-2.7, 3.2, .1), (-3., 5.2, .9), (-1.8, 7., 1.1), (-2.2, 8.8, .5)], .96, .26, [(1, (-.2, .8, 0), 2.6, 4), (.4, (-3.6, .3, -.9), 2.3, 3), (.5, (4., 1.3, .3), 2.5, 3), (.7, (-3.2, .6, 1.3), 2., 3), (.8, (3., .5, .8), 2., 3), (.62, (-.4, .4, -3.3), 1.9, 2)], (8, 4.6, .44)),
        lambda: pin(76, [(0, 0, 0), (.5, 2.2, .4), (-.3, 4.4, .2), (.5, 6.6, -.4), (0, 8.8, 0), (.6, 11., .3)], .86, .22, [(1, (0, .8, 0), 2., 3), (.36, (3.2, .3, 1.2), 1.9, 2), (.46, (-3.2, .4, -.6), 2., 3), (.58, (.8, .4, -3.1), 1.9, 2), (.68, (-.8, .5, 3.), 1.8, 2), (.78, (2.6, .5, -.5), 1.7, 2), (.88, (-2.3, .5, .5), 1.6, 2)], (7, 4., .38)),
        lambda: pin(77, [(0, 0, 0), (.4, 1.2, .1), (1.6, 2.4, .5), (1.4, 4., 1.2)], .88, .42, [(1, (-1.2, 2.2, .3), 2.6, 4), (1, (2.4, 1.3, .4), 2.4, 3), (.6, (-3., 1.1, -.5), 2.1, 3), (.75, (.9, .7, -3.1), 2., 3)], (8, 4.4, .42))],
    # tordus par le vent, pour les falaises : tout part du meme cote
    pin_v=[lambda: pin(78, [(0, 0, 0), (1.3, 1., .2), (3.1, 1.9, 0), (5.2, 2.5, .5), (7., 3.6, .4)], .82, .26, [(1, (1.5, .6, 0), 2.3, 3), (.5, (1.6, 1.5, -1.5), 1.9, 2), (.68, (2.3, .9, 2.), 1.9, 2), (.82, (2.3, .4, -1.9), 1.8, 2)], (9, 4.6, .44, 2.2)), lambda: pin(79, [(0, 0, 0), (.5, 1.5, -.2), (1.9, 2.6, 0), (4., 3.2, -.4), (5.7, 4.7, -.2)], .74, .24, [(1, (1.3, .6, .2), 2.1, 3), (.55, (2.5, .2, 1.5), 1.8, 2), (.75, (2.1, 1.1, -1.7), 1.8, 2)], (8, 4.2, .4, 2.4)),
        lambda: pin(80, [(0, 0, 0), (.9, .3, .1), (2.2, -.3, .2), (3.7, -.2, 0), (4.7, .9, .2)], .56, .22, [(1, (.8, .7, 0), 1.7, 2), (.6, (.9, 1.3, 1.1), 1.4, 1), (.8, (1.5, .1, -1.3), 1.4, 1)], (7, 3.4, .32, 2.6))],
    parasol=[lambda: pin(81, [(0, 0, 0), (.3, 2.6, .1), (-.3, 5.4, .2), (.4, 8.2, 0), (.3, 9.8, .1)], .74, .46, [(1, (0, 2.4, 0), 2.7, 5), (.95, (3.3, 1.9, .4), 2.3, 3), (.95, (-3.1, 2., -.9), 2.3, 3), (.93, (.5, 1.9, 3.3), 2.2, 3), (.93, (-.3, 1.8, -3.4), 2.2, 3)], (6, 3.2, .34), ess="pin", feu="fe_parasol", plat=.42), lambda: pin(82, [(0, 0, 0), (-.8, 2.1, .1), (-1.2, 4.6, .4), (-2.1, 7., .3)], .66, .42, [(1, (-.2, 2.2, 0), 2.5, 5), (.95, (2.9, 1.8, .3), 2.1, 3), (.95, (-2.9, 1.7, -.6), 2.1, 3), (.93, (.2, 1.7, 2.9), 2., 3)], (6, 3., .32), ess="pin", feu="fe_parasol", plat=.42), lambda: pin(83, [(0, 0, 0), (.2, 1.8, 0), (.6, 3.6, .3)], .44, .30, [(1, (0, 1.6, 0), 1.9, 4), (.95, (1.9, 1.2, .5), 1.5, 2), (.95, (-1.8, 1.3, -.4), 1.5, 2)], (5, 2.2, .22), ess="pin", feu="fe_parasol", plat=.42)])
# ================================================================ les autres : cypres, erables, figuiers, lauriers, bosquets, bambous, glycines
def cypres(g, h, w, penche=0., bosse=.09):
    """Une flamme : le coeur est plein et sombre, le bord est fait de rameaux dresses, plus ou moins serres."""
    t = Arbre("cypres", "fe_cypres", g); R = t.R; a, f0 = R.random()*6.28, R.random()*6.28; ax = lambda y: np.array((np.cos(a), 0, np.sin(a)))*penche*(y/h)**2+(0, y, 0); t.tige([ax(y) for y in np.linspace(0, h*.86, 6)], .14+h*.016, .10)
    prof = lambda q: np.interp(q, (0, .08, .22, .45, .75, .92, 1), (.35, .72, .95, 1, .70, .34, .08))
    def rameaux(s, F, cell):
        for y in np.arange(1.2, h+1, .92):
            q = (y-1)/h; r = w*prof(q)*(1+bosse*np.sin(y*1.1+f0)+.05*np.sin(y*2.7)); n = max(1, int(6.283*r/1.12)); c = ax(y)
            for i in range(n):
                b = 6.283*i/n+y*.9; k = r*(1+bosse*np.sin(b*2+y*.5+f0))*R.uniform(.88, 1.1)-.25; p = c+(np.cos(b)*k, R.uniform(-.2, .2), np.sin(b)*k); e = tuple(int(v) for v in np.floor(p+.5)); e not in cell and F.setdefault(e, "fe_cypres")
            e = int(r)
            for x in range(-e, e+1):
                for z in range(-e, e+1):
                    m = tuple(int(v) for v in np.floor(c+(x, 0, z)+.5))
                    if np.hypot(x, z) < r-.95 and m not in cell: F[m] = "fe_cypres"
        for y in np.arange(h*.80, h+1.2, .5): e = tuple(int(v) for v in np.floor(ax(y)+.5)); e not in cell and F.setdefault(e, "fe_cypres")
    t.racines(4, 1.3+h*.05, .16); return t.fini(extra=rameaux)
CYPRES = dict(cyp=[lambda: cypres(91, 9, 1.0), lambda: cypres(92, 13, 1.25, .7), lambda: cypres(93, 17, 1.7), lambda: cypres(94, 21, 1.95, 1.2, .14), lambda: cypres(95, 15, 2.2, 0, .26), lambda: cypres(96, 7, 1.25, .5, .28), lambda: cypres(97, 19, 1.35, 1.8, .2)])
def rameux(g, ess, feu, tr, r0, r1, lobes, n, rac, charp=(), esp=1.03, garde=.95, dk=1.55, haut=.0, mou=.18, troncs=(), h_=.3):
    """Un arbre d'une autre essence : meme methode que les cerisiers ; troncs : d'autres pieds a cote du premier."""
    t = Arbre(ess, feu, g); T_ = t.tige(tr, r0, r1, puis=.8); src = T_[int(len(T_)*.6):]
    for q in troncs: l = t.tige(q, r0*.8, r1*.8); src += l[len(l)//2:]
    for f, pts, r in charp: k = T_[min(len(T_)-1, int(f*len(T_)))]; b = t.tige([t.p[k]]+[t.p[k]+np.asarray(q, float) for q in pts], r, r*.42, k); src += b[len(b)//3:]
    S = sum(l[2] for l in lobes); t.pousse(np.concatenate([t.nuage(c, r, int(n*w/S), .3) for c, r, w in lobes]), src, dk=dk, haut=haut, mou=mou); rac and t.racines(*rac); return t.fini(esp, garde=garde, haut=h_, touffu=.55)
def erable(g, feu, k=1.): R = np.random.default_rng(g); a = R.random()*6.28; q = lambda f, d, y: (np.cos(a+f)*d*k, y*k, np.sin(a+f)*d*k); return rameux(g, "erable", feu, [(0, 0, 0), q(0, .4, 1.3), q(1, .3, 2.6), q(.4, .8, 3.8)], .42*k, .22*k, [(q(0, 2.8, 5.), (2.1*k, .75*k, 1.9*k), 2), (q(2.2, 2.7, 4.3), (2.*k, .7*k, 1.8*k), 1.8), (q(4.2, 2.6, 5.6), (2.*k, .75*k, 1.8*k), 1.8), (q(1, .3, 7.), (1.9*k, .9*k, 1.8*k), 1.8)], int(190*k*k), (5, 2.4*k, .22*k), [(.5, [q(2.2, 1.2, .7), q(2.2, 2.4, 1.4)], .2*k), (.62, [q(4.2, 1.1, .9), q(4.2, 2.3, 2.)], .2*k)], 1.15, .9)
def figuier(g): R = np.random.default_rng(g); a = R.random()*6.28; q = lambda f, d, y: (np.cos(a+f)*d, y, np.sin(a+f)*d); return rameux(g, "figuier", "fe_figuier", [(0, 0, 0), q(0, .7, 1.1), q(.2, 1.8, 2.2)], .40, .24, [(q(0, 2.9, 3.9), (2., 1.2, 1.9), 2), (q(2.1, 2.7, 3.7), (2., 1.2, 1.9), 2), (q(4.2, 2.5, 3.5), (1.9, 1.1, 1.8), 1.8), (q(1, .3, 4.9), (1.7, .9, 1.6), 1.2)], 130, (5, 2., .22), troncs=([(0, 0, 0), q(2.1, .8, 1.), q(2.2, 1.7, 2.2)], [(0, 0, 0), q(4.2, .7, .9), q(4.1, 1.5, 2.)]), esp=1.3)
def laurier(g, k=1., feu="fe_laurier", n=95): R = np.random.default_rng(g); a = R.random()*6.28; q = lambda f, d, y: (np.cos(a+f)*d*k, y*k, np.sin(a+f)*d*k); return rameux(g, "figuier", feu, [(0, 0, 0), q(0, .2, 1.), q(.5, .5, 2.)], .20*k, .13*k, [(q(0, .3, 2.6), (1.5*k, 1.7*k, 1.4*k), 3), (q(2.5, 1., 1.6), (1.1*k, 1.*k, 1.*k), 1)], int(n*k*k), (3, 1.2, .1), troncs=([(0, 0, 0), q(2.3, .5, .8), q(2.3, .9, 1.6)], [(0, 0, 0), q(4.3, .5, .9), q(4.4, .8, 1.9)]), esp=1.1, dk=1.3)
def chene(g, k=1.): R = np.random.default_rng(g); a = R.random()*6.28; q = lambda f, d, y: (np.cos(a+f)*d*k, y*k, np.sin(a+f)*d*k); return rameux(g, "figuier", "fe_bosquet", [(0, 0, 0), q(0, .3, 1.5), q(2, .5, 3.1), q(1, .4, 4.3)], .55*k, .28*k, [(q(0, 1.8, 6.), (2.5*k, 1.9*k, 2.3*k), 3), (q(2.4, 2.3, 5.2), (2.1*k, 1.5*k, 2.*k), 2), (q(4.4, 2.2, 4.9), (2.*k, 1.4*k, 1.9*k), 1.8)], int(210*k*k), (6, 2.8*k, .28*k), [(.6, [q(2.4, 1.2, .9), q(2.4, 2.2, 1.9)], .24*k)], 1.2)
def bambous(g, n, h0, h1, etal=1.7):
    """Un bosquet de cannes legerement inclinees, des etoiles de feuilles en haut et sur les cotes."""
    t = Arbre("bambou", "fe_bambou", g); R = t.R; pieds = []; plus = []
    for _ in range(400):
        x, z = (int(v) for v in np.rint(R.normal(0, etal, 2)))
        if len(pieds) < n and all(abs(x-a)+abs(z-b) > 1 for a, b in pieds): pieds.append((x, z))
    for x, z in pieds:
        h = R.uniform(h0, h1); a, d = R.random()*6.28, R.uniform(.1, h*.085); r = (.115, .16, .16, .23)[int(R.integers(4))] if h > 7 else .08; v = lambda y: np.array((x, y, z), float); t.tige([v(0), v(h*.35), v(h*.7), v(h)], r, r*.72); plus.append((v(h)+(0, .9, 0), "fe_bambou"))
        for y in np.arange(h*.42, h, .85):
            if R.random() < .45+.75*(y/h)**2: b = R.random()*6.28; plus.append((v(y)+(np.cos(b)*1.0, .1, np.sin(b)*1.0), "fe_bambou"))
    return t.fini(esp=1.0, plus=plus, rf=0)
def glycine_arbre(g):
    t = cerisier(g, [(0, 0, 0), (.8, 1.4, .2), (-.1, 2.9, .6), (.6, 4.3, .2)], .78, .36, [((3., 5.6, .4), (2.6, .7, 2.4), 2), ((-2.6, 5.4, 1.6), (2.4, .7, 2.2), 2), ((.4, 5.5, -3.), (2.4, .7, 2.), 1.8), ((.4, 6.2, .3), (2.2, .8, 2.), 1.2)], 190, (6, 3., .32), [(.8, [(1.2, .6, .1), (2.8, 1., .3)], .27), (.75, [(-1.2, .7, .4), (-2.6, 1.2, 1.1)], .27), (.8, [(0, .7, -1.4), (0, 1.1, -2.9)], .24)], .5, 1.2, .95, feu="fe_bosquet"); R = t.R
    for c in list(t.F):
        for j in range(1, int(R.integers(1, 5))):
            e = (c[0], c[1]-j, c[2])
            if e in t.F or e in t.cell or e[1] < 2: break
            if j == 1 or R.random() < .7: t.F[e] = "glycine_libre"
    return t
AUTRES = dict(era=[lambda g=g, k=k: erable(g, "fe_erable", k) for g, k in ((101, .8), (102, 1.), (103, 1.15), (104, 1.3))], era_v=[lambda g=g, k=k: erable(g, "fe_erable_vert", k) for g, k in ((105, .8), (106, 1.05), (107, 1.25))], fig=[lambda g=g: figuier(g) for g in (111, 112, 113)], lau=[lambda g=g, k=k: laurier(g, k) for g, k in ((121, .75), (122, 1.), (123, 1.25))], chn=[lambda g=g, k=k: chene(g, k) for g, k in ((131, .7), (132, .95), (133, 1.15), (134, 1.35))],
    buis=[lambda g=g, k=k: laurier(g, k, "fe_bosquet", 80) for g, k in ((141, .55), (142, .7), (143, .9))], bam=[lambda g=g, n=n, a=a, b=b: bambous(g, n, a, b) for g, n, a, b in ((151, 5, 9, 14), (152, 7, 10, 17), (153, 9, 11, 18), (154, 4, 12, 19), (155, 6, 8, 13), (156, 8, 12, 20))], bam_p=[lambda g=g, n=n: bambous(g, n, 2.2, 4.5, 1.1) for g, n in ((157, 3), (158, 4), (159, 2))], gly=[lambda g=g: glycine_arbre(g) for g in (161, 162)])
TOUS = {**CERISIERS, **OLIVIERS, **PINS, **CYPRES, **AUTRES}
def bibliotheque(noms=None): return {k: [f() for f in l] for k, l in TOUS.items() if noms is None or k in noms}
if __name__ == "__main__":
    import time; t0 = time.time(); B = bibliotheque(); print({k: [t.n for t in l] for k, l in B.items()}); print(round(time.time()-t0, 1), "s")
