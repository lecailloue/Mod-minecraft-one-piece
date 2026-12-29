"""Les sols, l'eau, les grottes et les six coins de nature d'Elyshimasi. Chaque plante est tiree au hasard selon son coin ; les coins se melangent a leurs bords."""
from relief import *
R = np.random.default_rng(1102); pick = lambda *a: a[int(R.integers(len(a)))]
BIOMES = ["mer", "cerisiers", "oliveraie", "bambouseraie", "montagne", "prairie", "littoral"]
DENSITE = 1.55                 # la vegetation : 0.5 = deux fois moins d'arbres
FE = lambda n: f"o:feuilles_{n}[persistent=true]"; CER = "o:feuilles_cerisier_rose[persistent=true]"; CER2 = "cherry_leaves[persistent=true]"
C_, G_, M_ = "o:falaise_claire", "o:falaise_grise", "o:falaise_moussue"
# ------------------------------------------------------------------ 1. les coins
flou = .5*fbm(X, Z, 90, 1201)+.22*noise(X/17, Z/17, 1202)
poids = np.stack([1.05*gauss(330, -70, 170, 150)+1.5*gauss(560, 0, 150, 190)+1.0*gauss(-150, -120, 110, 80)+.9*gauss(170, 380, 110, 90)+.7*gauss(-430, -330, 70, 60)+.75*gauss(560, 260, 80), 1.2*gauss(-430, 60, 190, 190)+.8*gauss(-560, 300, 130, 90)+.6*gauss(400, 480, 90, 60),
    1.35*gauss(185, 60, 95, 90)+.75*gauss(-60, 470, 60, 55)+.8*gauss(560, -330, 80, 60), 1.15*smooth((H-104)/40)+.9*gauss(-360, -210, 130, 70)+.7*gauss(-600, -160, 90, 80)+.6*gauss(300, 300, 70, 50), .62+.4*gauss(-120, 330, 170, 120)+0*X])
poids[:5] += np.stack([np.roll(flou, 37*i, (0, 1)[i % 2]) for i in range(5)])*.38; BIO = (np.argmax(poids, 0)+1).astype(np.uint8); BIO[(S < 9) | (plage > .5) & (S < 24)] = 6; BIO[S < -96] = 0; del poids
BIO4 = BIO[2::4, 2::4].copy(); bio = lambda *n: np.isin(BIO, [BIOMES.index(q) for q in n])
# ------------------------------------------------------------------ 2. les sols
pente = np.maximum.reduce([np.abs(H-np.roll(H, d, a)) for d in (-1, 1) for a in (0, 1)]); chute = np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); a_terre = S > -96
T[a_terre] = pid("grass_block"); U[a_terre] = pid("dirt"); n1, n2 = noise(X/9, Z/9, 1210), noise(X/33, Z/33, 1211)
def sol(m, *noms): m = m & a_terre; T[m] = np.array([pid(q) for q in noms])[(rnd[m]*len(noms)).astype(int)]
sol(bio("oliveraie") & (n1 > .3), "coarse_dirt", "dirt_path" if 0 else "coarse_dirt", "grass_block"); sol(bio("bambouseraie") & (n1+n2 > .15), "moss_block", "moss_block", "podzol"); sol(bio("cerisiers") & (n1 > .42), "moss_block", "grass_block"); sol(bio("montagne") & (n1 > .3), "podzol", "coarse_dirt", "grass_block", G_)
roc = (chute >= 4) | (pente >= 7) | (chute >= 2) & (rnd < .55) | bio("montagne") & (n2 > .42) & (H > 118) | (H > 158); near = nd.maximum_filter(WL > 0, 9); mou = np.array([pid(q) for q in (M_, M_, G_, M_, C_)]); cl = np.array([pid(q) for q in (C_, C_, C_, G_, C_, C_, G_, M_)])
fac = np.where(near | bio("bambouseraie"), mou[(rnd*5).astype(int)], cl[np.clip((rnd*.35+.33+.5*noise(X/11, Z/11, 1212))*8, 0, 7).astype(int)]); T[roc & a_terre] = fac[roc & a_terre]; q = a_terre & ((chute >= 2) | roc); U[q] = fac[q]
neige = H+9*n2+5*n1 > 176; T[neige & (chute < 5)] = pid("snow_block")
sable = a_terre & ((S <= 0) | (plage > .45) & (S < 25+4*n1) & (H < 70) & (chute < 3) | (H <= 63) & (S < 14)); g = sable & galets & (S > -30); T[sable] = pid("sand"); U[sable] = pid("sandstone"); T[g] = np.where(rnd[g] < .8, pid("o:galets_blancs"), pid("gravel")); q = sable & (S < 0) & (n2 > .3) & ~g; T[q] = pid("gravel")
ilot = (S < -8) & (H >= 60); T[ilot] = fac[ilot]; U[ilot] = fac[ilot]; q = ilot & (H > 70) & (chute < 3); T[q] = pid("grass_block"); q = (S > -14) & (S <= 0) & (plage < .4); T[q] = fac[q]; U[q] = fac[q]
lit_ = WL > 0; T[lit_] = np.array([pid(q) for q in ("gravel", "sand", "gravel", M_, "clay", "gravel")])[(rnd[lit_]*6).astype(int)]; U[lit_] = pid("gravel")
# ------------------------------------------------------------------ 3. l'eau : les biefs, puis les chutes contre leurs voisins plus hauts
ii, kk = np.nonzero(lit_)
for i, k in zip(ii, kk): V[i, k, H[i, k]+1-Y0:WL[i, k]+1-Y0] = 2
haut = np.maximum.reduce([np.where(np.roll(lit_, d, a), np.roll(WL, d, a), 0) for d in (-1, 1) for a in (0, 1)]); q = lit_ & (haut > WL); tomb = pid("water[level=8]")
for i, k in zip(*np.nonzero(q)): V[i, k, WL[i, k]+1-Y0:haut[i, k]+1-Y0] = tomb
CHU = np.zeros((N, N), bool); CHU[:] = q
def rochers_eau():
    """Des rochers dans le courant et en travers des chutes, des pierres noyees."""
    n = noise(X/2.3, Z/2.3, 1255); g = noise(X/9, Z/9, 1256); rapide = nd.binary_dilation(CHU, iterations=5)
    for i, k in zip(*np.nonzero(lit_)):
        a, w = int(H[i, k]), int(WL[i, k]); t = .50 if rapide[i, k] else .60+.25*(g[i, k] < .1)+.09*max(0, w-a-3)
        if n[i, k] > t:
            sommet = w+(1 if n[i, k] > t+.12 else 0)
            if CHU[i, k]: sommet = min(int(haut[i, k])-1, w+1+int((n[i, k]-t)*26*(.4+rnd[i, k])))
            V[i, k, a+1-Y0:sommet+1-Y0] = pid((G_, M_, M_, C_)[int(rnd[i, k]*4)])
            if sommet > w and not CHU[i, k] and rnd[i, k] < .5: V[i, k, sommet+1-Y0] = pid(M_+"_dalle[type=bottom]" if rnd[i, k] < .3 else "o:verdure_a[facing=north]" if 0 else "moss_carpet")
for x, z, l, l2 in CHUTES:  # la ou l'eau arrive a la mer ou sur la plage
    pass
# les parois : des strates et des taches de pierres melangees sur chaque face visible, puis des corniches et des surplombs qui debordent
def bruit3(x, y, z, g): return noise(x+.37*y, z-.29*y, g)*.62+noise(y*1.31+.21*x, z*.83+x*.4, g+1)*.62
ROCS = np.array([pid(q) for q in (M_, G_, G_, C_, C_, "o:falaise_ocre", C_, C_)])
def parois():
    v4 = np.minimum.reduce([np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); q = a_terre & (H-v4 >= 2) & (S > -20); i, k = np.nonzero(q); n = np.clip(H[i, k]-np.maximum(v4[i, k], Y0+2), 0, 60).astype(int); ii, kk = np.repeat(i, n), np.repeat(k, n); y = np.concatenate([np.arange(1, m+1) for m in n])
    yy = np.repeat(v4[i, k], n)+y; yy = np.minimum(yy, H[ii, kk]); haut = yy == H[ii, kk]; x_, z_ = ii*1., kk*1.; b = bruit3(x_/7, yy/3.4, z_/7, 1260)+.35*bruit3(x_/2.6, yy/2.2, z_/2.6, 1262); hum = (near[ii, kk] | (BIO[ii, kk] == 3))*.35
    m = ROCS[np.clip((b-hum+.62)/1.24*8, 0, 7).astype(int)]; w = (V[ii, kk, yy-Y0] == 0) & ~haut; V[ii[w], kk[w], yy[w]-Y0] = m[w]; q = haut & roc[ii, kk]; T[ii[q], kk[q]] = m[q]; print("faces de roche", int(w.sum()))
def surplombs(n=3):
    """Devant les parois hautes d'au moins 5 blocs, la roche deborde par paquets : corniches, surplombs, blocs coinces."""
    v = np.maximum.reduce([np.roll(H, (a, b), (0, 1)) for a in range(-n, n+1) for b in range(-n, n+1) if 0 < a*a+b*b <= n*n+1]); q = a_terre & (v-H >= 5) & (S > -12) & ~plats_ & (nd.maximum_filter(WL, 7) == 0) & (H < 190); i, k = np.nonzero(q); tot = 0
    dist = np.full((N, N), 9., np.float32)
    for a in range(-n, n+1):
        for b in range(-n, n+1):
            d = np.hypot(a, b)
            if 0 < d <= n+.5: h2 = np.roll(H, (a, b), (0, 1)); dist = np.where((h2-H >= 5) & (d < dist), d, dist)
    hv = v[i, k]; m = np.minimum(hv-H[i, k], 40).astype(int); ii, kk = np.repeat(i, m), np.repeat(k, m); y = np.concatenate([np.arange(1, a+1) for a in m]); yy = H[ii, kk]+y; f = y/np.repeat(m, m); d = dist[ii, kk]
    b = bruit3(ii/6.5, yy/3.6, kk/6.5, 1270)+.4*bruit3(ii/2.8, yy/2., kk/2.8, 1272); w = (b*3.6-1.15 > d-1+1.4*np.clip(f-.86, 0, 1)*7) & (V[ii, kk, yy-Y0] == 0) & (f < .97)
    b2 = bruit3(ii/7., yy/3.4, kk/7., 1260); V[ii[w], kk[w], yy[w]-Y0] = ROCS[np.clip((b2+.62)/1.24*8, 0, 7).astype(int)][w]; print("surplombs", int(w.sum()))
parois(); surplombs(); rochers_eau()
# ------------------------------------------------------------------ 4. les grottes
def creuse(m, y0, y1, eau=MER-1, paroi=True):
    """m : masque ; y0, y1 : cartes du bas et du haut du vide."""
    for i, k in zip(*np.nonzero(m)):
        a, b = max(Y0+1, int(y0[i, k])), min(int(y1[i, k]), Y0+NY-2)
        if b < a: continue
        c = V[i, k]; h = int(H[i, k])
        for y in range(a, min(b, h)+1): c[y-Y0] = 2 if y <= eau else 1
        if paroi and b < h: c[b+1-Y0:min(h, b+3)+1-Y0] = fac[i, k]
        if paroi: c[a-2-Y0:a-Y0] = pid("sand") if a <= eau else fac[i, k]
def grotte(x, z, dx, dz, L, r, haut=11, bas=55, eau=MER-1, bouche=None):
    l = np.hypot(dx, dz); dx /= l; dz /= l; u = (X-x)*dx+(Z-z)*dz; v = (X-x)*dz-(Z-z)*dx+3.5*np.sin(u/11+x); rr = r*(1-.45*np.clip(u/L, 0, 1)+.22*noise(X/8, Z/8, int(abs(x)+abs(z)))); d = np.abs(v)/rr; m = (u > -26) & (u < L) & (d < 1) & a_terre; k = np.sqrt(np.clip(1-d*d, 0, 1))
    y1 = eau+1+haut*k*(1-.35*np.clip(u/L, 0, 1))+1.5*noise(X/4, Z/4, 1220); y0 = np.maximum(bas, eau+1-(eau+1-bas)*k*(1-.75*np.clip(u/L, 0, 1)))
    large = nd.binary_dilation(m, iterations=3) & ~m & (H > eau+1); creuse(m, y0, y1, eau)
    for i, kz in zip(*np.nonzero(large)): c = V[i, kz]; h = int(H[i, kz]); s = slice(bas-3-Y0, min(h-1, int(eau+haut+4))+1-Y0); w = c[s]; w[w == 0] = fac[i, kz]
GROTTES = []
def cherche(n, dist=150):
    """Des entrees de grottes marines au pied des plus hautes falaises, reparties autour de l'ile."""
    gx, gz = np.gradient(nd.gaussian_filter(S, 6)); hh = nd.maximum_filter(np.where((S > 8) & (S < 26), H, 0), 21); c = np.argwhere((S > 0) & (S < 1.5) & (plage < .2) & (hh > 80)); c = c[R.permutation(len(c))]; c = c[np.argsort(-hh[c[:, 0], c[:, 1]]//4, kind="stable")]
    for i, k in c:
        if len(GROTTES) >= n: break
        if all(np.hypot(i-a, k-b) > dist for a, b in GROTTES): GROTTES.append((i, k)); grotte(i+X0, k+Z0, gx[i, k], gz[i, k], R.uniform(34, 62), R.uniform(6, 11), R.uniform(9, 15))
cherche(11)
def derriere_la_chute():
    """La grotte cachee derriere la grande cascade : on y entre en longeant la paroi."""
    p = P(28, 130, -279); p.box(-9, 1, -13, 9, 6, 0, "air"); p.box(-9, 0, -13, 9, 0, 0, M_); p.box(-1, 1, 0, 1, 3, 7, "air"); p.box(-1, 0, 0, 1, 0, 8, M_); p.box(-1, 1, 8, 1, 3, 8, "air"); [p.box(a, 1, b, a, 3, b, "water[level=8]") for a in range(-3, 4) for b in range(8, 13) if p.get(a, 5, b) == tomb]; p.box(-10, 0, -14, 10, 7, -14, G_); [p.box(a, 0, -14, a, 7, -2, G_) for a in (-10, 10)]; p.box(-10, 7, -14, 10, 8, -1, G_); [p.box(a, 1, b, a, 6, b, M_) for a, b in ((-6, -9), (6, -9), (-7, -4), (7, -4))]
    p.box(-3, 1, -12, 3, 1, -10, "o:marbre_dalle[type=bottom]"); p.set(0, 1, -12, "@chest"); [p.set(a, 1, -12, "o:lanterne_pierre[facing=south]") for a in (-3, 3)]; [p.set(a, 2, -12, "o:lanterne_pierre_haut[facing=south]") for a in (-3, 3)]; [p.set(a, 1, b, "o:brasero[facing=south]") for a, b in ((-5, -5), (5, -5))]; [p.libre(int(a), 6, int(b), "o:glycine_lilas[facing=north]") for a, b in zip(R.integers(-8, 9, 14), R.integers(-12, -1, 14))]
if X0 < 0 < X0+N and Z0 < -320 and Z0+N > -240: derriere_la_chute()
# ------------------------------------------------------------------ 5. les arbres : des modeles tires une fois, puis tournes et poses
import arbres as A_
from arbres import Arbre
def bambous(n):
    t = Arbre(); S_ = "o:bambou_geant"; pieds = []
    while len(pieds) < n:
        x, z = (int(v) for v in np.rint(R.normal(0, 1.9, 2)))
        if all(abs(x-a)+abs(z-b) > 1 for a, b in pieds): pieds.append((x, z))
    for x, z in pieds:
        h = int(R.integers(9, 19)); [t.bloc(x, y, z, S_, True) for y in range(h)]
        for y in range(int(h*.45), h+2):
            for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                if R.random() < (.05+.5*(y-h*.45)/(h*.55)**1.05)*(1 if abs(i)+abs(k) < 2 else .4): t.bloc(x+i, y, z+k, FE("bambou"))
        t.bloc(x, h, z, FE("bambou"))
    return t.fini()
def buisson(n, r=1.4): t = Arbre(); t.nuage((0, .3, 0), r, r*.9, n, None, 0, 0, .14); return t.fini()
print("arbres..."); fois = lambda n, *f: [g() for g in f for _ in range(n)]
MOD = dict(cer_p=fois(4, A_.c_jeune, A_.c_vase), cer_m=fois(4, A_.c_boule, A_.c_parasol, A_.c_penche, A_.c_double, A_.c_etage, A_.c_vase), cer_g=fois(3, A_.c_ancien, A_.c_rampant, A_.c_pleureur), oli=[A_.olivier(g) for g in R.uniform(.8, 1.35, 12)], oli_g=[A_.olivier(g) for g in (1.7, 1.9, 2.1)],
    pin_p=[A_.pin(h) for h in R.uniform(5, 9, 8)], pin=[A_.pin(h) for h in R.uniform(10, 18, 12)]+[A_.pin_couche(h) for h in (6, 8)], cyp=[A_.cypres(h, 1.1+h*.05, i % 4 == 0, i % 5 == 2) for i, h in enumerate(R.uniform(8, 20, 14))], bam=[bambous(int(n)) for n in R.integers(3, 8, 12)], aza=[buisson(FE("azalee"), q) for q in (1.1, 1.5, 2.1)], vert=[buisson("azalea_leaves[persistent=true]", q) for q in (1.1, 1.6)], feu=[buisson("oak_leaves[persistent=true]", q) for q in (1.2, 1.8, 2.3)])
OCC = np.zeros((N, N), bool); ARBRES = []
def pose(t, x, z, y=None, serre=.6):
    """Pose un modele au sol ; rend faux s'il gene."""
    i, k = I(x, z); e = max(1, int(t.r*serre))
    if not (30 < i < N-30 and 30 < k < N-30) or OCC[i-e:i+e+1, k-e:k+e+1].any() or USED[i-e-1:i+e+2, k-e-1:k+e+2].any() or WL[i-1:i+2, k-1:k+2].any(): return False
    y = int(H[i, k])+1 if y is None else y; r = int(R.integers(4)); a, b = t.p[:, 0], t.p[:, 2]; a, b = ((a, b), (-b, a), (-a, -b), (b, -a))[r]; ii, kk, yy = i+a, k+b, y+t.p[:, 1]-Y0; m = (yy > 0) & (yy < NY); ii, kk, yy, v = ii[m], kk[m], yy[m], t.v[m]; m = (V[ii, kk, yy] <= 1) & (yy+Y0 > H[ii, kk]) & ~USED[ii, kk]; V[ii[m], kk[m], yy[m]] = v[m]; OCC[i-e:i+e+1, k-e:k+e+1] = True; ARBRES.append((i, k, t.r)); return True
PLAN = {"cerisiers": (("cer_g", .035), ("cer_m", .20), ("cer_p", .15), ("aza", .10), ("vert", .08), ("pin_p", .02), ("cyp", .015)), "oliveraie": (("oli_g", .012), ("oli", .12), ("cyp", .025), ("vert", .05), ("feu", .03)), "bambouseraie": (("bam", .80), ("vert", .05), ("cer_p", .02)), "montagne": (("pin", .22), ("pin_p", .16), ("cyp", .08), ("feu", .10), ("vert", .06), ("cer_p", .012)), "prairie": (("oli", .022), ("cyp", .010), ("cer_m", .010), ("pin", .012), ("feu", .06), ("vert", .05), ("aza", .02)), "littoral": (("pin_p", .03), ("oli", .02), ("feu", .04))}
def forets():
    pas = 7; c = [(x, z) for x in range(-840, 841, pas) for z in range(-840, 841, pas)]
    for n in R.permutation(len(c)):
        x, z = c[n][0]+R.uniform(-3, 3), c[n][1]+R.uniform(-3, 3); i, k = I(x, z)
        if not (0 <= i < N and 0 <= k < N): continue
        if S[i, k] < 5 or pente[i, k] > 3 or T[i, k] == pid("sand") or T[i, k] == pid("snow_block") or H[i, k] > 172 or (plage[i, k] > .5 and S[i, k] < 26): continue
        b = BIOMES[BIO[i, k]]; u = R.random()/DENSITE*(1 if b == "bambouseraie" else .72+.7*(noise(np.array(x/38), np.array(z/38), 1230) < 0))
        for kind, pr in PLAN[b]:
            if u < pr: pose(MOD[kind][int(R.integers(len(MOD[kind])))], x, z, serre=.38 if kind == "bam" else .55); break
            u -= pr
    for _ in range(int(5200*DENSITE)):  # la bambouseraie est bien plus serree que les autres bois
        x, z = R.uniform(-840, 840, 2); i, k = I(x, z)
        if 0 <= i < N and 0 <= k < N and BIO[i, k] == 3 and S[i, k] > 5 and pente[i, k] <= 3: pose(MOD["bam"][int(R.integers(len(MOD["bam"])))], x, z, serre=.2)
# ------------------------------------------------------------------ 6. au ras du sol
def rochers(n):
    for _ in range(n):
        x, z = R.uniform(-800, 800, 2); i, k = I(x, z)
        if not (5 < i < N-5 and 5 < k < N-5): continue
        if S[i, k] < 3 or USED[i-3:i+4, k-3:k+4].any() or WL[i-2:i+3, k-2:k+3].any() or OCC[i, k]: continue
        r = R.uniform(1, 2.7); e = int(r+1); mats = (M_, M_, G_) if BIO[i, k] in (1, 3) else (C_, G_, C_, M_)
        for a in range(-e, e+1):
            for b in range(-e, e+1):
                d = np.hypot(a, b)/r*(1+.3*(R.random()-.5))
                if d < 1: h = max(1, int(round((1-d*d)*r*1.25))); y = H[i+a, k+b]+1-Y0; c = V[i+a, k+b, y:y+h]; c[c <= 1] = pid(pick(*mats))
PETITES = {"cerisiers": ("short_grass", "short_grass", "fern", "fern", "o:bruyere", "o:lys_blanc", "o:marguerites", "pink_petals[facing=north,flower_amount=4]", "pink_petals[facing=east,flower_amount=3]", "o:buisson_rose[facing=north]", "o:buisson_ely[facing=east]"), "oliveraie": ("o:herbe_seche",)*5+("o:lavande", "o:genet", "short_grass", "o:bruyere"), "bambouseraie": ("fern", "fern", "fern", "short_grass", "moss_carpet"), "montagne": ("fern", "short_grass", "short_grass", "o:bruyere", "o:genet", "o:marguerites"), "prairie": ("short_grass",)*4+("o:herbe_seche", "o:marguerites", "o:genet", "o:bruyere", "o:marguerites", "o:genet", "o:lys_blanc"), "littoral": ("short_grass", "o:herbe_seche", "o:herbe_dune")}
def tapis():
    sol_ = np.take_along_axis(V, np.clip(H+1-Y0, 0, NY-1)[..., None].astype(np.int64), 2)[..., 0]; libre = (sol_ == 0) & ~USED & ~lit_ & (H >= MER); r2 = R.random((N, N)); r3 = R.random((N, N)); q = np.zeros((N, N), np.uint16)
    herbe = np.isin(T, [pid(n) for n in ("grass_block", "moss_block", "podzol", "coarse_dirt")]); touffes = .30+.30*noise(X/14, Z/14, 1240)
    for b, l in PETITES.items(): m = libre & herbe & bio(b) & (r2 < touffes); q[m] = np.array([pid(n) for n in l])[(r3[m]*len(l)).astype(int)]
    lav = libre & herbe & (bio("oliveraie", "prairie")) & (fbm(X, Z, 60, 1241) > .30) & (r2 < .82); q[lav] = np.where(r3[lav] < .9, pid("o:lavande"), pid("o:bruyere"))
    fle = libre & herbe & bio("prairie") & (fbm(X, Z, 45, 1242) > .28) & ~lav & (r2 < .6); q[fle] = np.array([pid(n) for n in ("o:marguerites", "o:marguerites", "o:genet", "o:herbe_seche")])[(r3[fle]*4).astype(int)]
    pet = np.zeros((N, N), bool); [pet.__setitem__((slice(i-rr, i+rr+1), slice(k-rr, k+rr+1)), True) for i, k, rr in ARBRES if V[i, k, H[i, k]+1-Y0] == pid("cherry_wood[axis=y]")]; m = pet & libre & herbe & (r2 < .42); q[m] = np.array([pid(f"pink_petals[facing={f},flower_amount={a}]") for f in NSEW for a in (2, 4)])[(r3[m]*8).astype(int)]
    dune = libre & (T == pid("sand")) & (S > 7) & (r2 < .10+.10*n1); q[dune] = pid("o:herbe_dune"); coq = libre & np.isin(T, [pid("sand"), pid("o:galets_blancs")]) & (S > 1) & (S < 12) & (r3 < .006); q[coq] = pid("o:coquillages[facing=north]")
    bord = libre & nd.maximum_filter(lit_, 3) & (r2 < .20); q[bord] = pid("o:roseau"); neige_ = libre & (T == pid("snow_block")) & (chute < 3); q[neige_ & (r2 < .8)] = pid("snow[layers=1]"); q[neige_ & (r2 < .3)] = pid("snow[layers=2]")
    mer_ = a_terre & (H < 60) & (H > Y0+1) & (V[np.arange(N)[:, None], np.arange(N)[None, :], np.clip(H+1-Y0, 0, NY-1)] == 0) & np.isin(T, [pid("sand")]) & (r2 < np.clip(.5*noise(X/21, Z/21, 1243), 0, .4)); q[mer_] = pid("seagrass"); i, k = np.nonzero(q); V[i, k, H[i, k]+1-Y0] = q[i, k]
    calme = lit_ & (WL == nd.minimum_filter(np.where(lit_, WL, 999), 9)) & (nd.maximum_filter(WL, 9) == WL) & (WL-H >= 2); i, k = np.nonzero(calme & (r2 < np.clip(.10+.22*noise(X/11, Z/11, 1244), 0, .3))); l = [pid(n) for n in ("lily_pad", "lily_pad", "o:lotus[facing=north]", "o:lotus[facing=east]", "o:nenuphar_fleuri[facing=south]")]; V[i, k, WL[i, k]+1-Y0] = np.array(l)[(r3[i, k]*5).astype(int)]
def lianes():
    """Le lierre et la glycine pendent des parois."""
    n = 0
    for f, (dx, dz) in D4.items():
        hv = np.roll(H, (-dx, -dz), (0, 1)); q = (hv-H >= 4) & (S > 1) & ~USED & (noise(X/23, Z/23, 1250) > .02+.25*(BIO == 4)) & (R.random((N, N)) < .34) & (H < 160); nom = OPP_[f]
        q[[0, -1]] = False; q[:, [0, -1]] = False
        for i, k in zip(*np.nonzero(q)):
            top = int(hv[i, k]); L = int(R.integers(2, 9)); v = pid(pick("o:lierre", "o:lierre", "o:lierre", "o:lierre_fleuri" if BIO[i, k] == 1 else "o:lierre", "o:glycine_rose" if BIO[i, k] == 1 else "o:lierre")+f"[facing={nom}]")
            if R.random() < .42 and H[i, k] < 150:   # un paquet de verdure en relief, au bord de la corniche
                nom3 = nom; f3 = BIO[i, k] == 1 and R.random() < .4
                for j in range(int(R.integers(1, 4))):
                    y = top-j
                    if y > H[i, k] and V[i, k, y-Y0] == 0: V[i, k, y-Y0] = pid(("o:glycine_cascade" if f3 and j else "o:verdure_fleurie" if BIO[i, k] in (1, 5) and R.random() < .4 else ("o:verdure_a", "o:verdure_b")[min(1, j)])+f"[facing={nom3}]"); n += 1
                continue
            for y in range(max(int(H[i, k])+1, top-L), top+1):
                if V[i, k, y-Y0] == 0 and V[i+dx, k+dz, y-Y0] == 0: V[i, k, y-Y0] = v; n += 1
    print("lianes", n)
OPP_ = {"north": "south", "south": "north", "east": "west", "west": "east"}
def bassins(n):
    """Des bassins naturels dans les rochers du rivage, a maree basse."""
    c = np.argwhere((S > 1) & (S < 7) & (H >= 63) & (H < 67) & (WL == 0) & ~nd.binary_dilation(USED, iterations=9)); f = []
    for i, k in c[R.permutation(len(c))]:
        if len(f) >= n: break
        if not (6 < i < N-6 and 6 < k < N-6) or any(np.hypot(i-a, k-b) < 40 for a, b in f): continue
        f.append((i, k)); r = U_(1.7, 3.4); y = int(H[i, k])
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = np.hypot(a, b*1.2)*(1+.3*np.sin(np.arctan2(b, a)*3+i)); q = V[i+a, k+b]
                if d < r: H[i+a, k+b] = y-2; q[y-1-Y0:y+1-Y0] = 2; q[y+1-Y0:y+5-Y0] = 0; T[i+a, k+b] = pid(pick("gravel", M_, "sand"))
                elif d < r+1.3: H[i+a, k+b] = y; T[i+a, k+b] = pid(pick(G_, M_, C_)); U[i+a, k+b] = pid(G_); q[:] = 0; R.random() < .4 and q.__setitem__(y+1-Y0, pid(pick(G_, M_+"_dalle[type=bottom]", G_+"_dalle[type=bottom]")))
U_ = R.uniform
def bois_flotte(n):
    c = np.argwhere((plage > .5) & (S > 3) & (S < 11) & ~nd.binary_dilation(USED, iterations=7)); c = c[((c > 8) & (c < N-8)).all(1)]; 
    for i, k in c[R.permutation(len(c))[:n]]:
        ax = pick("x", "z"); L = int(R.integers(2, 6)); [V.__setitem__((i+(j if ax == "x" else 0), k+(0 if ax == "x" else j), H[i+(j if ax == "x" else 0), k+(0 if ax == "x" else j)]+1-Y0), pid(f"stripped_oak_log[axis={ax}]")) for j in range(L)]
def planter(): bassins(26); rochers(1500); forets(); bois_flotte(26); lianes(); tapis(); print("arbres et buissons", len(ARBRES))
