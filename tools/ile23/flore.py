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
    def __init__(s, g): s.r = np.random.default_rng(g); s.f, s.b = set(), {}
    def boule(s, x, y, z, rx, ry, rz=None, plat=.35):
        """Une masse de feuillage : dome au-dessus, dessous presque plat, bords irreguliers."""
        rz = rz or rx; n = s.r.random((40, 40, 20))
        for i in range(-int(rx)-1, int(rx)+2):
            for k in range(-int(rz)-1, int(rz)+2):
                for j in range(-int(ry)-1, int(ry)+2):
                    d = (i/rx)**2+(k/rz)**2+(j/(ry if j >= 0 else max(.6, ry*plat)))**2
                    if d < .80+.42*n[i, k, j]: s.f.add((int(round(x))+i, int(round(y))+j, int(round(z))+k))
    def branche(s, a, b, m, gros=1):
        """Une branche en marches d'escalier, dans l'axe ou elle va le plus."""
        a, b = np.array(a, float), np.array(b, float); n = int(np.abs(b-a).max())+1; av = None
        for t in np.linspace(0, 1, n*2):
            p = np.rint(a+(b-a)*t+(0, .9*np.sin(np.pi*t), 0)).astype(int); d = np.abs(b-a); ax = "y" if d[1] >= max(d[0], d[2])*1.2 else "x" if d[0] >= d[2] else "z"
            for i in range(gros):
                for k in range(gros): s.b[(p[0]+i, p[1], p[2]+k)] = f"o:{m}[axis={ax}]"
            if av is not None and np.abs(p-av).sum() > 1: s.b[(p[0], av[1], p[2])] = f"o:{m}[axis={ax}]"
            av = p
    def fini(s, pend=.22):
        # des feuilles qui pendent sous la couronne, et rien qui flotte
        for (x, y, z) in list(s.f):
            if (x, y-1, z) not in s.f and s.r.random() < pend and (x*x+z*z) > 3: s.f.add((x, y-1, z)); s.r.random() < .25 and s.f.add((x, y-2, z))
        s.f -= set(s.b); f = np.array(sorted(s.f), np.int16).reshape(-1, 3); b = [(k, v) for k, v in sorted(s.b.items())]; return f, b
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
def buisson(g, R): s = Arbre(g); s.boule(0, R*.45, 0, R, R*.95, plat=.5); R > 1.6 and s.boule(s.r.uniform(-1.5, 1.5), .4, s.r.uniform(-1.5, 1.5), R*.7, R*.6); f, b = s.fini(0); return f[f[:, 1] >= 0], b
def tourne(t, k):
    f, b = t; f = f.copy(); x, z = f[:, 0].copy(), f[:, 2].copy(); f[:, 0], f[:, 2] = ((x, z), (-z, x), (-x, -z), (z, -x))[k]; o_ = []
    for (x, y, z), m in b: x, z = ((x, z), (-z, x), (-x, -z), (z, -x))[k]; o_.append((x, y, z, pid(m if k % 2 == 0 else m.replace("axis=x", "axis=w").replace("axis=z", "axis=x").replace("axis=w", "axis=z"))))
    return f, o_
def modeles():
    L = {"petit": [bouleau(100+i, 2+i % 3, 2.6+.25*(i % 3), 3) for i in range(6)], "moyen": [bouleau(200+i, 3+i % 4, 3.5+.3*(i % 4), 5) for i in range(9)], "haut": [bouleau(300+i, 6+i % 4, 4.2+.35*(i % 3), 6) for i in range(7)], "chene": [chene(400+i, 5+i % 3, 6.2+.6*(i % 3), 4, 1) for i in range(6)], "vieux": [chene(500+i, 7+i % 4, 8.2+.8*(i % 3), 5+i % 2) for i in range(6)], "tordu": [tordu(600+i, 5+i % 4, 5.4+.5*(i % 3)) for i in range(7)], "buisson": [buisson(700+i, 1.1+.35*(i % 5)) for i in range(10)]}
    return {n: [[tourne(t, k) for k in range(4)] for t in q] for n, q in L.items()}
MOD = {}
PRIS = np.zeros((N, N), bool)
def planter(genre, x, z, coul, k=None, y=None):
    """Pose un arbre au point (x, z) du repere de l'ile ; ne remplace jamais ce qui est deja bati."""
    MOD or MOD.update(modeles()); L = MOD[genre]; t = L[int(R_.integers(len(L)))][int(R_.integers(4)) if k is None else k]; i, j = I(x, z); y0 = (int(H[i, j]) if y is None else y)+1; f, b = t
    X_, Y_, Z_ = f[:, 0]+i, f[:, 1]+y0, f[:, 2]+j; q = (X_ > 0) & (X_ < N) & (Z_ > 0) & (Z_ < N) & (Y_ > 0) & (Y_ < NY); X_, Y_, Z_ = X_[q], Y_[q], Z_[q]; q = (V[X_, Z_, Y_] <= 1) & (Y_ > H[X_, Z_]); c = pid(FE[coul]); V[X_[q], Z_[q], Y_[q]] = c
    for a, h, e, m in b:
        a, e, h = a+i, e+j, h+y0
        if h > H[a, e] and (V[a, e, h] <= 1 or V[a, e, h] == c): V[a, e, h] = m
def couleur(i, j):
    v = n_a[i, j]*.9+n_b[i, j]*.7+R_.normal(0, .42); return 0 if v < -.28 else 2 if v < -.02 else 1 if v < .22 else 3 if v < .72 else 4 if R_.random() < .5 else 2
def foret(dens=1.):
    """Un semis serre et regulier ; les grands d'abord, le reste dans les trous."""
    ch_ = nd.binary_dilation((WL > 0) & (nd.maximum_filter(WL, 3) > WL+3), iterations=9)   # rien ne cache les chutes
    libre = ~ch_ & (S > 5) & (WL == 0) & ~plats & ~USED & ~((plage > .45) & (S < LAR+2)); du = nd.distance_transform_edt(~(USED | plats)); pris = np.zeros((N, N), bool); cl = nd.maximum_filter(chute, 3); n = {}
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
    semer("vieux", 22, .50*dens, 7, calme & (bois > .5) & (H < 116) & (S > 14), 8); semer("tordu", 13, .55*dens, 6, bord & h_ & (S > 6) & (chute < 5), 5); semer("chene", 15, .55*dens, 5, calme & (H < 122) & (bois > .3), 6); semer("haut", 11, .62*dens, 4, calme & h_ & (bois > .35) & (S > 12), 5); semer("moyen", 8, .72*dens, 4, (chute < 5) & h_ & (bois > .12), 4); semer("petit", 7, .55*dens, 3, (chute < 6) & (H < 150), 3)
    global PRIS; PRIS = pris; ouvert = libre & ~pris; c = 0
    for _ in range(int(15000*dens)):
        i, j = R_.integers(8, N-8, 2)
        if ouvert[i, j] and du[i, j] > 1.6 and chute[i, j] < 5 and H[i, j] < 146 and V[i, j, H[i, j]+1] <= 1 and (noise((i+X0)/17., (j+Z0)/17., 2425) if 0 else n_c[i, j]) > -.35: planter("buisson", i+X0, j+Z0, couleur(i, j) if R_.random() < .45 else int(R_.integers(0, 2))); c += 1
    n["buisson"] = c; print("arbres", n)
def sousbois():
    """Les herbes d'or dressees, les fleurs, les feuilles tombees, les massettes des rives, les lianes jaunes des parois."""
    vu = (S > 1) & (WL == 0) & ~USED; i, j = np.nonzero(vu); y = H[i, j]+1; vide = V[i, j, y] == 0; i, j, y = i[vide], j[vide], y[vide]; r = R_.random(len(i)); r2 = R_.random(len(i)); t = T[i, j]; am = noise(X/11, Z/11, 2431)[i, j]+.5*noise(X/4, Z/4, 2432)[i, j]; sable = np.isin(t, [o("sable_roux"), o("sable_roux_humide"), o("galets_automne")]); roc = np.isin(t, [o("roc_gris"), o("roc_moussu"), o("roc_sombre")]); demi = DEMI[i, j] & False; pl = plats[i, j]; pave = np.isin(t, [o("pave_feuilles"), o("pave_automne")])
    eau_ = nd.distance_transform_edt(WL == 0)[i, j]; ou = np.zeros(len(i), np.uint16); d = .13+.30*smooth((am+.15)/.6); ok = ~sable & ~roc & ~demi & ~pave
    q = ok & (r < d); ou[q] = choix(["touffe_olive", "touffe_olive_basse", "touffe_or", "touffe_olive", "touffe_olive_basse", "touffe_olive_basse", "touffe_or"], r2[q]); q = ok & (r > .93); ou[q] = choix(["fleurs_braise", "fleurs_corail", "fleurs_braise", "touffe_olive_basse"], r2[q]); q = ok & (r > .74) & (r <= .93); ou[q] = choix([f"feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")], r2[q])
    q = roc & ~demi & (r < .16); ou[q] = choix([f"feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")], r2[q]); q = roc & (r > .96); ou[q] = choix(["touffe_olive_basse", "touffe_or"], r2[q])
    q = sable & (S[i, j] > 5) & (GEN[i, j] != 2) & (r < .05+.35*(S[i, j] > LAR[i, j]-5)); ou[q] = choix(["touffe_or", "touffe_or", f"feuilles_tombees_1[facing=north]"], r2[q])
    rive = (eau_ < 3.2) & ~roc & ~demi & ~pave & (S[i, j] > 3) & (am > -.05) & (r < .55); ou[rive] = choix(["massette", "touffe_or", "touffe_olive", "massette"], r2[rive]); hau = rive & (ou == o("massette")) & (V[i, j, np.minimum(y+1, NY-1)] == 0) & (r2 < .16); ou[hau] = o("massette_bas"); V[i[hau], j[hau], y[hau]+1] = o("massette")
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
