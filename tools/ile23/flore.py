"""La nature de l'ile d'automne : les sols, l'eau, les arbres de cubes (bouleaux blancs, chenes sombres), les buissons, les herbes d'or, les lianes jaunes."""
from relief import *
o = lambda n: pid("o:"+n); R_ = np.random.default_rng(23010)
def choix(noms, k): t = np.array([pid("o:"+q if ":" not in q and q[:1] != "!" else q.strip("!")) for q in noms]); return t[np.clip((k*len(noms)).astype(int), 0, len(noms)-1)]
# ------------------------------------------------------------------ la couleur de la foret a chaque endroit : 0 rubis, 1 grenat, 2 ambre, 3 or, 4 olive
n_a, n_b, n_c = fbm(X, Z, 90, 2401), noise(X/31, Z/31, 2402), noise(X/9, Z/9, 2403)
chute = np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); monte = np.maximum.reduce([np.roll(H, d, a)-H for d in (-1, 1) for a in (0, 1)])
def sols():
    ter = S > 0; t = np.clip(.5+.42*n_a+.30*n_b+.18*n_c+.10*(rnd-.5), 0, .999)
    T[:] = choix(["gazon_or_roc", "gazon_roc", "gazon_feuilles_roc", "gazon_feuilles_roc", "litiere_orange_roc", "gazon_feuilles_roc", "litiere_rouge_roc", "gazon_roc", "gazon_feuilles_roc", "gazon_or_roc"], t); U[:] = o("roc_gris")
    nu = noise(X/5, Z/5, 2411)+.4*(rnd-.5); r = ROC & ter; T[r] = np.where(nu[r] > .22, o("roc_gris"), np.where(nu[r] > -.05, o("roc_moussu"), T[r])); q = r & (nu < -.3); T[q] = o("mousse_roc")
    U[:] = np.where(noise(X/6, Z/6, 2412)+.5*(rnd-.5) > .35, o("roc_moussu"), np.where(noise(X/13, Z/13, 2413) > .45, o("roc_sombre"), o("roc_gris")))
    pic = (H > 116+10*n_b) & ROC; T[pic] = np.where(nu[pic] > -.05, o("roc_gris"), T[pic]); U[H > 112] = np.where(rnd[H > 112] < .12, o("roc_sombre"), o("roc_gris"))
    mer = S <= 0; T[mer] = np.where(noise(X/9, Z/9, 2414)[mer] > .1, o("galets_automne"), o("sable_roux_humide")); U[mer] = o("roc_gris"); q = mer & ROC; T[q] = o("roc_gris"); q = mer & (S > -11) & (plage < .4); T[q] = o("roc_gris")
    q = (plage > .45) & (S < LAR+2.5*n_c) & (H < 70) & ~ROC; T[q] = np.where(GEN[q] == 2, o("galets_automne"), o("sable_roux")); U[q] = o("roc_gris"); q2 = q & (S < 2.6+1.2*n_c) & (GEN != 2); T[q2] = o("sable_roux_humide")
    q3 = q & (GEN != 2) & (S > LAR-7) & (nu > .1); T[q3] = np.where(rnd[q3] < .6, o("galets_automne"), o("herbe_or"))
    lit = WL > 0; T[lit] = np.where(nu[lit] > .1, o("galets_automne"), np.where(nu[lit] > -.25, o("roc_gris"), o("roc_moussu"))); near = (nd.maximum_filter(WL, 5) > 0) & ~lit & ~ROC & (S > 2); q = near & (nu > .05); T[q] = o("galets_automne")
    T[plats & ter] = np.where(rnd[plats & ter] < .5, o("herbe_feuilles"), o("herbe_automne")); T[dp < 3] = np.where(nu[dp < 3] > -.15, o("pave_feuilles"), o("pave_automne")); U[dp < 3] = o("roc_gris")
def eau():
    lit = WL > 0; ii, kk = np.nonzero(lit & (H < WL))
    for i, k in zip(ii, kk): V[i, k, H[i, k]+1:WL[i, k]+1] = 2
    haut = np.maximum.reduce([np.where(np.roll(lit, d, a), np.roll(WL, d, a), 0) for d in (-1, 1) for a in (0, 1)]); tomb = pid("water[level=8]"); q = lit & (haut > WL)
    for i, k in zip(*np.nonzero(q)): V[i, k, WL[i, k]+1:haut[i, k]+1] = tomb
    q = ~lit & (H < 62) & (haut > 63) & (S < 10)
    for i, k in zip(*np.nonzero(q)): V[i, k, 63:haut[i, k]+1] = tomb
    q = lit & (nd.maximum_filter(H, 3) > WL+1) & (nd.minimum_filter(np.where(lit, WL, 999), 5) < WL-3)   # le bord des chutes n'est pas un mur
    # l'ecume au pied des chutes et contre les rochers de la mer
    bou, ecu = o("bouillon_eau"), o("ecume")
    return q
# ------------------------------------------------------------------ les arbres
FE = [f"o:feuilles_{q}[persistent=true]" for q in ("rubis", "grenat", "ambre", "or", "olive")]
class Arbre:
    def __init__(s, g): s.r = np.random.default_rng(g); s.f, s.b = {}, {}
    def boule(s, x, y, z, rx, ry, rz=None, plat=.35, c=-1):
        """Une masse de feuillage : dome au-dessus, dessous presque plat, bords irreguliers."""
        rz = rz or rx; n = s.r.random((40, 40, 20))
        for i in range(-int(rx)-1, int(rx)+2):
            for k in range(-int(rz)-1, int(rz)+2):
                for j in range(-int(ry)-1, int(ry)+2):
                    d = (i/rx)**2+(k/rz)**2+(j/(ry if j >= 0 else max(.6, ry*plat)))**2
                    if d < .80+.42*n[i, k, j]: s.f[(int(round(x))+i, int(round(y))+j, int(round(z))+k)] = c
    def branche(s, a, b, m, gros=1):
        """Une branche en marches d'escalier, dans l'axe ou elle va le plus."""
        a, b = np.array(a, float), np.array(b, float); n = int(np.abs(b-a).max())+1; av = None
        for t in np.linspace(0, 1, n*2):
            p = np.rint(a+(b-a)*t+(0, .9*np.sin(np.pi*t), 0)).astype(int); d = np.abs(b-a); ax = "y" if d[1] >= max(d[0], d[2])*1.2 else "x" if d[0] >= d[2] else "z"
            for i in range(gros):
                for k in range(gros): s.b[(p[0]+i, p[1], p[2]+k)] = f"o:{m}[axis={ax}]"
            if av is not None and np.abs(p-av).sum() > 1: s.b[(p[0], av[1], p[2])] = f"o:{m}[axis={ax}]"
            av = p
    def coussin(s, x, y, z, R, h=2.4, c=-1):
        """Un nuage de feuilles, comme sur les images : le dessous plat, trois ou quatre bosses autour."""
        s.boule(x, y, z, R, h, plat=.22, c=c); r = s.r
        for i in range(int(3+R*.6)): a = r.random()*6.28; s.boule(x+np.cos(a)*R*.72, y-(r.random() < .4), z+np.sin(a)*R*.72, R*.38, h*.7, plat=.4, c=c)
    def souche(s, r0, h, m, racines=6, long_=3):
        """Un gros pied : un tronc rond qui s'evase, des racines qui courent."""
        for y in range(-2, h+1):
            q = r0*(1+.55*max(0, 1-(y+.5)/3.)**1.5)
            for i in range(-6, 7):
                for k in range(-6, 7):
                    if i*i+k*k <= q*q+.3: s.b[(i, y, k)] = f"o:{m}[axis=y]"
        for j in range(racines):
            a = j/racines*6.28+s.r.uniform(-.3, .3); L = long_*s.r.uniform(.8, 1.3)
            for t in np.arange(r0*.8, r0+L, .5): x, z = int(round(np.cos(a)*t)), int(round(np.sin(a)*t)); y1 = int(round(2.4*(1-(t-r0*.8)/(L+r0*.2)))); [s.b.setdefault((x, y, z), f"o:{m}[axis={'x' if abs(np.cos(a)) > .7 else 'z' if abs(np.sin(a)) > .7 else 'y'}]") for y in range(-2, y1+1)]
    def fini(s, pend=.22):
        # des feuilles qui pendent sous la couronne, et rien qui flotte
        for (x, y, z) in list(s.f):
            if (x, y-1, z) not in s.f and s.r.random() < pend and (x*x+z*z) > 3: s.f[(x, y-1, z)] = s.f[(x, y, z)]; s.r.random() < .25 and s.f.setdefault((x, y-2, z), s.f[(x, y, z)])
        s.f = {q: c for q, c in s.f.items() if q not in s.b}; f = np.array(sorted((*q, c) for q, c in s.f.items()), np.int16).reshape(-1, 4); b = [(k, v) for k, v in sorted(s.b.items())]; return f, b
def bouleau(g, h, R, n=5):
    s = Arbre(g); r = s.r; top = h+int(R*.75); s.branche((0, 0, 0), (0, top, 0), "tronc_bouleau"); s.boule(0, h+1.6, 0, R, R*.72)
    for i in range(n): a = i/n*6.28+r.random(); s.boule(np.cos(a)*R*.62, h+.5+r.random()*1.4, np.sin(a)*R*.62, R*.52, R*.42)
    s.boule(r.uniform(-.8, .8), h+R*.72, r.uniform(-.8, .8), R*.55, R*.5); a = r.random()*6.28; h > 5 and s.branche((0, h-1, 0), (np.cos(a)*2.4, h+1, np.sin(a)*2.4), "tronc_sombre"); return s.fini()
def chene(g, h, R, n=4, gros=2):
    s = Arbre(g); r = s.r; s.branche((0, -1, 0), (0, h, 0), "tronc_sombre", gros); m = "tronc_sombre"
    for i in range(5 if gros > 1 else 3): a = i/(5 if gros > 1 else 3)*6.28+r.random(); x, z = int(round(np.cos(a)*(gros*.5+.9)+(gros-1)*.5)), int(round(np.sin(a)*(gros*.5+.9)+(gros-1)*.5)); [s.b.setdefault((x, y, z), f"o:{m}[axis=y]") for y in range(-1, 1+int(r.integers(0, gros+1)))]
    s.boule(.5, h+1.5, .5, R*.60, R*.40)
    for i in range(n): a = i/n*6.28+r.uniform(-.4, .4); L = R*r.uniform(.55, .72); y = h-r.uniform(.3, 2.6); q = (np.cos(a)*L, y+r.uniform(.5, 2), np.sin(a)*L); s.branche((0, y-1, 0), q, m); s.boule(q[0], q[1]+.8, q[2], R*r.uniform(.40, .52), R*.30)
    s.boule(r.uniform(-1, 1), h+R*.42, r.uniform(-1, 1), R*.42, R*.30); return s.fini(.26)
def tordu(g, h, R):
    """L'arbre des falaises : un tronc qui se tord, des plateaux de feuilles sous le vent."""
    s = Arbre(g); r = s.r; m = "tronc_sombre"; a = r.random()*6.28; p = [(0, -1, 0)]; x = z = 0.
    for i in range(3): x += np.cos(a)*r.uniform(1.2, 2.2); z += np.sin(a)*r.uniform(1.2, 2.2); a += r.uniform(-1.6, 1.6); p.append((x, (i+1)*h/3, z))
    for u, v in zip(p, p[1:]): s.branche(u, v, m)
    for i in range(3): b = r.random()*6.28; s.b.setdefault((int(round(np.cos(b)*1.2)), 0, int(round(np.sin(b)*1.2))), f"o:{m}[axis=y]")
    s.boule(p[-1][0], h+1.2, p[-1][2], R*.66, 1.9)
    for i in range(3): b = a+i*2.1; q = (p[2][0]+np.cos(b)*R*.62, p[2][1]+r.uniform(0, 1.6), p[2][2]+np.sin(b)*R*.62); s.branche(p[2], q, m); s.boule(q[0], q[1]+.8, q[2], R*.42, 1.6)
    return s.fini(.2)
def royal(g, h, R, gros=2, m="tronc_sombre", bras=4, geant=None):
    """Le grand arbre des images : un tronc trapu qui fourche, des bras noueux, des nuages de feuilles etages, bas sur les cotes, hauts au milieu."""
    s = Arbre(g); r = s.r; f0 = h*.52; col = (lambda i: geant[i % len(geant)]) if geant else (lambda i: -1); s.souche(gros*.62 if geant is None else gros, int(f0), m, 6 if geant is None else 9, 2.6 if geant is None else 5); a0 = r.random()*6.28; g2 = 2 if gros >= 2 else 1
    for i in range(bras):
        a = a0+i/bras*6.28+r.uniform(-.3, .3); c1 = (np.cos(a)*R*.30, f0+(h-f0)*.55, np.sin(a)*R*.30); L = R*r.uniform(.60, .74); e = (np.cos(a+.25)*L, h+r.uniform(.2, 3.2), np.sin(a+.25)*L); s.branche((0, f0-1, 0), c1, m, g2); s.branche(c1, e, m); s.coussin(e[0], e[1]+1.2, e[2], R*r.uniform(.29, .36), 2.4, col(i))
        if i % 2 == 0 or r.random() < .6: b = a+r.uniform(.5, .9); L2 = R*r.uniform(.86, 1.02); q = (np.cos(b)*L2, f0+r.uniform(.2, 1.8), np.sin(b)*L2); s.branche(c1, q, m); s.coussin(q[0], q[1]+.9, q[2], R*r.uniform(.21, .28), 1.8, col(i+1))
    t = (r.uniform(-1.5, 1.5), h+4.6, r.uniform(-1.5, 1.5)); s.branche((0, f0, 0), t, m, g2); s.coussin(t[0], t[1]+.8, t[2], R*.36, 2.8, col(2)); s.coussin(t[0]+r.uniform(-1.5, 1.5), t[1]+3, t[2]+r.uniform(-1.5, 1.5), R*.21, 1.9, col(0)); return s.fini(.16)
def bouleau_royal(g, h, R):
    """Le grand bouleau d'or : un fut blanc de deux blocs, des branches blanches a tous les etages."""
    s = Arbre(g); r = s.r; m = "tronc_bouleau"; s.souche(1.1, 1, m, 5, 1.4); s.branche((0, 0, 0), (0, h, 0), m, 2); a = r.random()*6.28; n = 8
    for i in range(n): t = i/(n-1); y = h*(.36+.56*t); L = R*(1.-.52*t)*r.uniform(.75, 1); q = (np.cos(a)*L, y+r.uniform(.6, 1.8), np.sin(a)*L); s.branche((0, y-1, 0), q, m); s.coussin(q[0], q[1]+.8, q[2], R*(.34-.08*t), 1.8); a += 2.4+r.uniform(-.3, .3)
    s.coussin(0, h+1, 0, R*.38, 2.6); return s.fini(.16)
def bouleau_etage(g, h):
    """Le bouleau elance : un fut blanc, trois ou quatre nuages de chaque cote, un bouquet a la cime."""
    s = Arbre(g); r = s.r; m = "tronc_bouleau"; s.branche((0, -1, 0), (0, h, 0), m); a = r.random()*6.28; [s.b.setdefault((x, 0, z), f"o:{m}[axis=y]") for x, z in ((1, 0), (0, -1)) if r.random() < .5]
    for i in range(4): t = i/3; y = h*(.36+.44*t); L = 4.6*(1-.36*t); q = (np.cos(a)*L, y+1, np.sin(a)*L); s.branche((0, y, 0), q, m); s.coussin(q[0], q[1]+.4, q[2], 2.1-.4*t, 1.4); a += 2.6+r.uniform(-.4, .4)
    s.coussin(0, h+.6, 0, 2.6, 2.0); s.boule(0, h+2.6, 0, 1.6, 1.5); return s.fini(.14)
def penche(g, h, R, cap=0.):
    """L'arbre des falaises : il se couche vers la mer, son feuillage en longs plateaux."""
    s = Arbre(g); r = s.r; m = "tronc_sombre"; ca, sa = np.cos(cap), np.sin(cap); s.souche(1.2, 0, m, 5, 2.2); p = [(0, 0, 0)]; d = 0
    for i in range(4): d += r.uniform(1.0, 1.9); w = r.uniform(-1, 1); p.append((ca*d-sa*w, h*(i+1)/4, sa*d+ca*w))
    for i, (u, v) in enumerate(zip(p, p[1:])): s.branche(u, v, m, 2 if i < 2 else 1)
    for i, (t, w, y, k) in enumerate(((.15, 0, 1.6, .44), (.55, .32, .6, .36), (.62, -.38, 1.2, .36), (-.42, .25, 0, .34), (-.35, -.4, .8, .30), (.98, .05, -.6, .28), (.2, .1, 3.4, .30))): q = (p[-1][0]+ca*R*t-sa*R*w, h+y, p[-1][2]+sa*R*t+ca*R*w); s.branche(p[3 if i % 2 else 4], q, m); s.coussin(q[0], q[1]+.6, q[2], R*k, 1.7)
    return s.fini(.2)
def colonne(g, h, R=2.5):
    """L'arbre en colonne : un fuseau serre de feuilles rousses."""
    s = Arbre(g); s.branche((0, -1, 0), (0, h, 0), "tronc_sombre"); [s.b.setdefault(q, "o:tronc_sombre[axis=y]") for q in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)) if s.r.random() < .6]
    for y in np.arange(2.4, h+2.4, 1.): t = (y-2.4)/h; s.boule(s.r.uniform(-.3, .3), y, s.r.uniform(-.3, .3), max(.8, R*np.sin(np.pi*(.17+.80*t))**.8), 1.1, plat=1)
    return s.fini(.1)
def buisson(g, R): s = Arbre(g); s.boule(0, R*.45, 0, R, R*.95, plat=.5); R > 1.6 and s.boule(s.r.uniform(-1.5, 1.5), .4, s.r.uniform(-1.5, 1.5), R*.7, R*.6); f, b = s.fini(0); return f[f[:, 1] >= 0], b
def tourne(t, k):
    f, b = t; f = f.copy(); x, z = f[:, 0].copy(), f[:, 2].copy(); f[:, 0], f[:, 2] = ((x, z), (-z, x), (-x, -z), (z, -x))[k]; o_ = []
    for (x, y, z), m in b: x, z = ((x, z), (-z, x), (-x, -z), (z, -x))[k]; o_.append((x, y, z, pid(m if k % 2 == 0 else m.replace("axis=x", "axis=w").replace("axis=z", "axis=x").replace("axis=w", "axis=z"))))
    return f, o_
def modeles():
    L = {"petit": [bouleau(100+i, 2+i % 3, 2.6+.25*(i % 3), 3) for i in range(6)], "moyen": [bouleau(200+i, 3+i % 4, 3.5+.3*(i % 4), 5) for i in range(9)], "haut": [bouleau(300+i, 6+i % 4, 4.2+.35*(i % 3), 6) for i in range(7)], "chene": [chene(400+i, 5+i % 3, 6.2+.6*(i % 3), 4, 1) for i in range(6)], "vieux": [chene(500+i, 7+i % 4, 8.2+.8*(i % 3), 5+i % 2) for i in range(6)], "tordu": [tordu(600+i, 5+i % 4, 5.4+.5*(i % 3)) for i in range(7)], "buisson": [buisson(700+i, 1.1+.35*(i % 5)) for i in range(10)], "royal": [royal(800+i, 9+i % 3, 9.5+.8*(i % 4), 2, bras=3+i % 3) for i in range(8)], "royal_petit": [royal(820+i, 7+i % 2, 7.2+.5*(i % 3), 1, bras=3+i % 2) for i in range(6)], "bouleau_royal": [bouleau_royal(840+i, 13+i % 4, 7.6+.6*(i % 3)) for i in range(6)], "etage": [bouleau_etage(860+i, 10+i % 4) for i in range(7)], "penche": [penche(880+i, 6+i % 3, 7.5+.6*(i % 3)) for i in range(6)], "colonne": [colonne(890+i, 10+i % 5, 2.3+.25*(i % 3)) for i in range(6)],
        "geant": [royal(870+i, 15, 14.5, 3.3, bras=6, geant=q) for i, q in enumerate(((0, 2, 3, 4, 0), (2, 0, 4, 3, 1), (3, 0, 2, 0, 4)))]}
    return {n: [[tourne(t, k) for k in range(4)] for t in q] for n, q in L.items()}
MOD = {}
PRIS = np.zeros((N, N), bool); GEANTS = []; CLAIRIERE = np.zeros((N, N), bool)   # la ou aucun grand arbre ne doit pousser
def planter(genre, x, z, coul, k=None, y=None):
    """Pose un arbre au point (x, z) du repere de l'ile ; ne remplace jamais ce qui est deja bati."""
    MOD or MOD.update(modeles()); L = MOD[genre]; t = L[int(R_.integers(len(L)))][int(R_.integers(4)) if k is None else k]; i, j = I(x, z); y0 = (int(H[i, j]) if y is None else y)+1; f, b = t
    X_, Y_, Z_ = f[:, 0]+i, f[:, 1]+y0, f[:, 2]+j; q = (X_ > 0) & (X_ < N) & (Z_ > 0) & (Z_ < N) & (Y_ > 0) & (Y_ < NY); X_, Y_, Z_, co_ = X_[q], Y_[q], Z_[q], f[q, 3]; q = (V[X_, Z_, Y_] <= 1) & (Y_ > H[X_, Z_]); ids_ = np.array([pid(n_) for n_ in FE]); c = ids_[coul]; V[X_[q], Z_[q], Y_[q]] = np.where(co_[q] < 0, c, ids_[co_[q]]); toutes = set(ids_.tolist())
    for a, h, e, m in b:
        a, e, h = a+i, e+j, h+y0
        if h > H[a, e] and (V[a, e, h] <= 1 or int(V[a, e, h]) in toutes): V[a, e, h] = m
def couleur(i, j):
    v = n_a[i, j]*.9+n_b[i, j]*.7+R_.normal(0, .42); return 0 if v < -.28 else 2 if v < -.02 else 1 if v < .22 else 3 if v < .72 else 4 if R_.random() < .5 else 2
def foret(dens=1.):
    """Un semis serre et regulier ; les grands d'abord, le reste dans les trous."""
    ch_ = nd.binary_dilation((WL > 0) & (nd.maximum_filter(WL, 3) > WL+3), iterations=9)   # rien ne cache les chutes
    libre = ~ch_ & ~CLAIRIERE & (S > 5) & (WL == 0) & ~plats & ~USED & ~((plage > .45) & (S < LAR+2)); du = nd.distance_transform_edt(~(USED | plats)); pris = np.zeros((N, N), bool); cl = nd.maximum_filter(chute, 3); n = {}
    def semer(genre, pas, prob, ecart, cond, garde):
        c = 0
        for i0 in range(8, N-8, pas):
            for j0 in range(8, N-8, pas):
                if R_.random() > prob: continue
                i, j = i0+int(R_.integers(0, pas)), j0+int(R_.integers(0, pas))
                if i >= N-9 or j >= N-9 or not (libre[i, j] and cond[i, j] and du[i, j] > garde) or pris[i-ecart:i+ecart+1, j-ecart:j+ecart+1].any(): continue
                planter(genre, i+X0, j+Z0, couleur(i, j)); pris[i, j] = True; c += 1
        n[genre] = c
    bois = smooth((fbm(X, Z, 80, 2421)+.42)/.5); calme = cl < 3; bord = (S < 26) | (cl >= 3); h_ = H < 138
    for a, b_ in ((-300, 118), (-60, -176), (60, 212), (296, -196), (-206, 330), (300, 300), (-392, -190), (166, 38), (-110, 330), (396, -230)):   # les vieux geants, chacun sur son tas de rochers
        L = [(i, j) for i in range(I(a, b_)[0]-26, I(a, b_)[0]+27, 2) for j in range(I(a, b_)[1]-26, I(a, b_)[1]+27, 2) if libre[i-6:i+7, j-6:j+7].all() and du[i, j] > 13 and H[i-6:i+7, j-6:j+7].max()-H[i-6:i+7, j-6:j+7].min() <= 5]
        if not L: continue
        i, j = L[int(R_.integers(len(L)))]; H0 = int(H[i, j])
        for _ in range(150):
            an, d = R_.random()*6.28, 3.4+5.2*R_.random()**1.3; u, v = i+int(round(np.cos(an)*d)), j+int(round(np.sin(an)*d)); hh = int(round(max(0, (8.4-d)*.62)*R_.random()+.4)); [V.__setitem__((u, v, y), o(["roc_gris", "roc_moussu", "roc_gris"][int(R_.integers(3))]) if y < H0+hh else o(["mousse_roc", "gazon_feuilles_roc", "roc_moussu"][int(R_.integers(3))])) for y in range(int(H[u, v])+1, H0+hh+1)]
        planter("geant", i+X0, j+Z0, 0, y=H0); pris[i-7:i+8, j-7:j+8] = True; GEANTS.append((int(i+X0), H0+1, int(j+Z0)))
    semer("royal", 26, .72*dens, 9, calme & (bois > .42) & (H < 118) & (S > 16), 11); semer("bouleau_royal", 27, .55*dens, 8, calme & (H < 122) & (S > 12), 9); semer("royal_petit", 19, .55*dens, 7, calme & (bois > .3) & (H < 122) & (S > 12), 8); semer("penche", 15, .55*dens, 7, bord & h_ & (S > 6) & (S < 46) & (chute < 5), 7); semer("vieux", 26, .35*dens, 7, calme & (bois > .5) & (H < 116) & (S > 14), 8); semer("tordu", 14, .45*dens, 6, bord & h_ & (S > 6) & (chute < 5), 5); semer("colonne", 34, .5*dens, 4, (noise(X/70, Z/70, 2471) > -.2) & (cl < 4) & (H < 130), 4); semer("etage", 17, .62*dens, 5, calme & h_ & (S > 10), 4); semer("chene", 16, .4*dens, 5, calme & (H < 122) & (bois > .3), 6); semer("haut", 12, .58*dens, 4, calme & h_ & (bois > .35) & (S > 12), 5); semer("moyen", 8, .66*dens, 4, (chute < 5) & h_ & (bois > .12), 4); semer("petit", 7, .55*dens, 3, (chute < 6) & (H < 150), 3)
    global PRIS; PRIS = pris; ouvert = (libre | CLAIRIERE & ~USED & (WL == 0) & (S > 5)) & ~pris; c = 0
    for _ in range(int(15000*dens)):
        i, j = R_.integers(8, N-8, 2)
        if ouvert[i, j] and du[i, j] > 1.6 and chute[i, j] < 5 and H[i, j] < 146 and V[i, j, H[i, j]+1] <= 1 and (noise((i+X0)/17., (j+Z0)/17., 2425) if 0 else n_c[i, j]) > -.35: planter("buisson", i+X0, j+Z0, couleur(i, j) if R_.random() < .45 else int(R_.integers(0, 2))); c += 1
    n["buisson"] = c; print("arbres", n)
def mares(n=30):
    """De petites mares dans la foret : l'eau au ras de l'herbe, quelques rochers, des massettes et des nenuphars (poses par sousbois)."""
    libre = (S > 24) & (WL == 0) & ~plats & ~USED & ~ROC; du = nd.distance_transform_edt(~(USED | plats | (WL > 0))); c = 0; L = []
    for i, j in R_.permutation(np.argwhere(libre & (du > 13)))[:30000]:
        if c >= n: break
        if any(np.hypot(i-a, j-b) < 62 for a, b in L): continue
        r = 3.2+2.6*R_.random(); q = int(r+3); h = H[i-q:i+q+1, j-q:j+q+1]
        if h.max()-h.min() > 2: continue
        L.append((i, j)); c += 1; y = int(h.min()); a, b = np.mgrid[-q:q+1, -q:q+1]; d = np.hypot(a, b*1.15)*(1+.22*noise((a+i)/3., (b+j)/3., 2451)); eau_ = d < r; s_ = (slice(i-q, i+q+1), slice(j-q, j+q+1)); H[s_] = np.where(eau_, y-1-(d < r*.6), np.where(d < r+1.6, y, H[s_])); WL[s_] = np.where(eau_, y, WL[s_]); T[s_] = np.where(eau_, np.where(rnd[s_] < .6, o("galets_automne"), o("roc_moussu")), np.where(d < r+1.4, np.where(rnd[s_] < .35, o("galets_automne"), o("gazon_roc")), T[s_])); DEMI[s_] &= d > r+2
        for u, v in np.argwhere(eau_): e, f = i-q+u, j-q+v; V[e, f, H[e, f]+1:y+1] = 2
        for _ in range(7): t = R_.random()*6.28; e, f = i+int(round(np.cos(t)*(r+.6))), j+int(round(np.sin(t)*(r+.6))); k = 1+int(R_.random() < .4); V[e, f, H[e, f]+1:y+k] = o("roc_gris"); V[e, f, y+k] = o(["mousse_roc", "roc_gris", "roc_moussu"][int(R_.integers(3))]); ROC[e, f] = True
    print("mares", c)
def tapis_du_bois():
    """Les buissons a baies, les buissons de feu, les fougeres d'or, les champignons, les troncs creux, les hautes herbes et le lierre qui coule des rochers."""
    vide = lambda i, k: V[i, k, H[i, k]+1] == 0 and V[i, k, H[i, k]+2] <= 1; ok = (S > 8) & (WL == 0) & ~USED & ~ROC & ~(DEMI & (nd.distance_transform_edt(~(USED | plats)) < 8)) & (H < 140) & ~((plage > .45) & (S < LAR+1)); g = np.argwhere(ok); g = R_.permutation(g); n = {}; F4 = ("north", "east", "south", "west"); z1, z2 = noise(X/26, Z/26, 2461), noise(X/17, Z/17, 2462); tr = np.zeros((N, N), bool); td = o("tronc_sombre[axis=y]"), o("tronc_bouleau[axis=y]"); tr = np.isin(np.take_along_axis(V, (H.astype(int)+1)[..., None], 2)[..., 0], td); dt = nd.distance_transform_edt(~tr); vu = np.zeros((N, N), bool)
    def mettre(nom, noms, combien, ecart, cond, dessus=None):
        c = 0
        for i, k in g:
            if c >= combien: break
            if not cond[i, k] or i < 8 or k < 8 or i > N-9 or k > N-9 or vu[i-ecart:i+ecart+1, k-ecart:k+ecart+1].any() or not vide(i, k): continue
            m = noms[int(R_.integers(len(noms)))]; V[i, k, H[i, k]+1] = o(f"{m}[facing={F4[int(R_.integers(4))]}]" if m not in PLATES else m); vu[i, k] = True; c += 1
            if dessus: V[i, k, H[i, k]+2] = o(dessus)
        n[nom] = c
    plat_ = (chute < 2) & (monte < 2)
    c = 0
    for i, k in g:   # les troncs creux, longs de trois blocs
        if c >= 70: break
        if not plat_[i, k] or i < 8 or k < 8 or i > N-9 or k > N-9 or H[i-2:i+3, k-2:k+3].max() != H[i-2:i+3, k-2:k+3].min() or tr[i-3:i+4, k-3:k+4].any() or USED[i-3:i+4, k-3:k+4].any() or vu[i-14:i+15, k-14:k+15].any(): continue
        f = F4[int(R_.integers(4))]; y = H[i, k]+1; V[i, k, y] = o(f"tronc_creux[facing={f}]"); ax = (1, 0) if f in ("north", "south") else (0, 1); [V.__setitem__((i+s*ax[0], k+s*ax[1], y), pid("light[level=0]")) for s in (-1, 1)]; vu[i-1:i+2, k-1:k+2] = True; c += 1
        for _ in range(3): e, h_ = i+int(R_.integers(-3, 4)), k+int(R_.integers(-3, 4)); V[e, h_, H[e, h_]+1] == 0 and not vu[e, h_] and V[e, h_].__setitem__(H[e, h_]+1, o(["champignons_beiges[facing=north]", "champignons_rouges[facing=east]", "fougere_olive_b[facing=south]"][int(R_.integers(3))]))
    n["troncs creux"] = c
    mettre("grands champignons", ["grand_champignon"], 130, 5, plat_ & (dt < 7) & (dt > 1.5) & (z1 > -.1)); mettre("champignons rouges", ["champignons_rouges"], 620, 2, (dt < 6) & (z1 > -.25)); mettre("champignons beiges", ["champignons_beiges"], 420, 2, (dt < 6) & (z1 < .3))
    mettre("buissons a baies", ["buisson_baies_1", "buisson_baies_2"], 1500, 2, (chute < 3) & (z2 > -.25)); mettre("buissons de feu", ["buisson_flamme_1", "buisson_flamme_2"], 1500, 2, (chute < 3) & (z2 < .35)); mettre("fougeres d'or", ["fougere_or_a", "fougere_or_a", "fougere_or_b"], 2100, 1, (chute < 3) & (z1 > -.3)); mettre("fougeres olive", ["fougere_olive_a", "fougere_olive_b", "fougere_olive_b"], 2400, 1, (chute < 3) & (z1 < .4))
    prairie = (noise(X/22, Z/22, 2463) > .30) & (dt > 2); mettre("hautes herbes d'or", ["herbe_or_pied"], 7500, 0, prairie & (rnd < .55), "herbe_or_tete"); mettre("herbes rouges", ["touffe_rubis"], 3200, 0, noise(X/14, Z/14, 2464) > .30); mettre("marguerites", ["marguerites_or"], 2600, 0, noise(X/15, Z/15, 2465) > .34); mettre("fleurs blanches", ["fleurs_neige"], 2600, 0, noise(X/15, Z/15, 2466) > .34); print("sous-bois", n)
PLATES = {"herbe_or_pied", "touffe_rubis", "marguerites_or", "fleurs_neige"}
def lierre_couche():
    """Le lierre d'or deborde du haut des rochers la ou des lianes pendent."""
    li = {i for i, n in enumerate(PAL) if n.startswith("o:liane_or[")}; c = 0; m = np.zeros(65536, bool); m[list(li)] = True
    for x in range(1, N-1):
        if not m[V[x]].any(): continue
        for z in np.flatnonzero(m[V[x]].any(1)):
            y = int(np.flatnonzero(m[V[x, z]]).max()); f = next(q for q in ("north", "south", "east", "west") if f"facing={q}" in PAL[V[x, z, y]]); dx, dz = D4[f]; a, b = x-dx, z-dz
            for s in range(2):
                e, h_ = a-dx*s, b-dz*s
                if 0 < e < N and 0 < h_ < N and H[e, h_] == y and V[e, h_, y+1] < 2 and not USED[e, h_]: V[e, h_, y+1] = o(f"lierre_couche[facing={f}]"); c += 1
    print("lierre couche", c)
def sousbois():
    """Les herbes d'or dressees, les fleurs, les feuilles tombees, les massettes des rives, les lianes jaunes des parois."""
    vu = (S > 1) & (WL == 0) & ~USED; i, j = np.nonzero(vu); y = H[i, j]+1; vide = V[i, j, y] == 0; i, j, y = i[vide], j[vide], y[vide]; r = R_.random(len(i)); r2 = R_.random(len(i)); t = T[i, j]; am = noise(X/11, Z/11, 2431)[i, j]+.5*noise(X/4, Z/4, 2432)[i, j]; sable = np.isin(t, [o("sable_roux"), o("sable_roux_humide"), o("galets_automne")]); roc = np.isin(t, [o("roc_gris"), o("roc_moussu"), o("roc_sombre")]); demi = DEMI[i, j] & False; pl = plats[i, j]; pave = np.isin(t, [o("pave_feuilles"), o("pave_automne")])
    eau_ = nd.distance_transform_edt(WL == 0)[i, j]; ou = np.zeros(len(i), np.uint16); d = .13+.30*smooth((am+.15)/.6); ok = ~sable & ~roc & ~demi & ~pave
    q = ok & (r < d); ou[q] = choix(["touffe_olive", "touffe_olive_basse", "touffe_or", "touffe_olive", "touffe_olive_basse", "touffe_olive_basse", "touffe_or"], r2[q]); q = ok & (r > .93); ou[q] = choix(["fleurs_braise", "fleurs_corail", "fleurs_braise", "touffe_olive_basse"], r2[q]); q = ok & (r > .74) & (r <= .93); ou[q] = choix([f"feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")], r2[q])
    q = roc & ~demi & (r < .16); ou[q] = choix([f"feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")], r2[q]); q = roc & (r > .96); ou[q] = choix(["touffe_olive_basse", "touffe_or"], r2[q])
    q = sable & (S[i, j] > 5) & (GEN[i, j] != 2) & (r < .05+.35*(S[i, j] > LAR[i, j]-5)); ou[q] = choix(["touffe_or", "touffe_or", f"feuilles_tombees_1[facing=north]"], r2[q])
    rive = (eau_ < 3.2) & ~roc & ~demi & ~pave & (S[i, j] > 3) & (am > -.05) & (r < .55); ou[rive] = choix(["massette", "touffe_or", "touffe_olive", "roseau_tete", "massette"], r2[rive]); hau = rive & np.isin(ou, [o("massette"), o("roseau_tete")]) & (V[i, j, np.minimum(y+1, NY-1)] == 0) & ((r2 < .16) | (ou == o("roseau_tete"))); ou[hau] = o("massette_bas"); V[i[hau], j[hau], y[hau]+1] = o("roseau_tete")
    q = ou > 0; V[i[q], j[q], y[q]] = ou[q]
    # au bord de l'eau et dedans : nenuphars
    q = np.argwhere((WL > 0) & (WL-H < 6) & (nd.minimum_filter(WL, 7) == WL) & (noise(X/13, Z/13, 2433) > .25) & (rnd < .16))
    for a, b in q: V[a, b, WL[a, b]+1] = V[a, b, WL[a, b]+1] or choix(["nenuphars_ely", "nenuphars_ely", "lotus_ely", "!lily_pad"], R_.random(1))[0]
    # les lianes et le lierre jaune sur les parois
    c = 0
    for f, (dx, dz) in D4.items():   # la paroi est du cote oppose au regard
        m = np.roll(H, (dx, dz), (0, 1)); g = np.argwhere((m-H >= 2) & (S > 1) & (rnd < .5) & (noise(X/6, Z/6, 2434+dx+2*dz) > .12) & ~plats & (WL < m))
        for a, b in g:
            h0, h1 = int(H[a, b])+1, int(m[a, b]); L = min(h1-h0+1, int(R_.integers(1, 7))); lg = L > 2 and R_.random() < .45
            for k in range(L):
                y_ = h1-k
                if V[a, b, y_] == 0 and y_ > WL[a, b]: V[a, b, y_] = pid(f"o:{('liane_or' if k < L-1 else 'liane_or_bout') if lg else ('lierre_dore_long' if k < L-1 else 'lierre_dore')}[facing={f}]"); c += 1
    print("lianes", c)
def demis():
    """Les demi-marches du sol : une dalle du meme gazon."""
    m = {o("gazon_roc"): "herbe_automne", o("gazon_feuilles_roc"): "herbe_feuilles", o("gazon_or_roc"): "herbe_or", o("litiere_rouge_roc"): "litiere_rouge", o("litiere_orange_roc"): "litiere_orange", o("herbe_automne"): "herbe_automne", o("herbe_feuilles"): "herbe_feuilles", o("terre_automne"): "terre_automne", o("pave_feuilles"): "pave_feuilles", o("pave_automne"): "pave_automne", o("sable_roux"): "sable_roux", o("galets_automne"): "galets_automne", o("sable_roux_humide"): "sable_roux_humide"}; n = 0
    pres = nd.distance_transform_edt(~(USED | plats)) < 7   # seulement pres des chemins, des maisons et sur les plages
    for a, b in np.argwhere(DEMI & (pres | (plage > .5))):
        if V[a, b, H[a, b]+1] == 0: V[a, b, H[a, b]+1] = pid(f"o:{m.get(int(T[a, b]), 'herbe_feuilles')}_dalle[type=bottom]"); n += 1
    print("demi-marches", n)
