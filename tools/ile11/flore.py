"""Les sols, l'eau, les grottes et les six coins de nature d'Elyshimasi. Chaque plante est tiree au hasard selon son coin ; les coins se melangent a leurs bords."""
from relief import *
R = np.random.default_rng(1102); pick = lambda *a: a[int(R.integers(len(a)))]
BIOMES = ["mer", "cerisiers", "oliveraie", "bambouseraie", "montagne", "prairie", "littoral"]
DENSITE = 1.55                 # la vegetation : 0.5 = deux fois moins d'arbres
FE = lambda n: f"o:feuilles_{n}[persistent=true]"; CER = "o:feuilles_cerisier_rose[persistent=true]"; CER2 = "cherry_leaves[persistent=true]"
C_, G_, M_ = "o:falaise_claire", "o:falaise_grise", "o:falaise_moussue"
# ------------------------------------------------------------------ 1. les coins
flou = .5*fbm(X, Z, 90, 1201)+.22*noise(X/17, Z/17, 1202)
poids = np.stack([1.25*gauss(300, -120, 165, 130)+.95*gauss(180, 370, 95, 80)+.8*gauss(-440, -340, 70, 60)+.45*gauss(505, -70, 60, 50), 1.2*gauss(-430, 60, 190, 190)+.8*gauss(-560, 300, 130, 90)+.7*gauss(400, 480, 90, 60)+1.15*gauss(560, 150, 130, 90)+.7*gauss(610, -230, 90, 70),
    1.35*gauss(185, 60, 95, 90)+.75*gauss(-60, 470, 60, 55)+.8*gauss(560, -330, 80, 60), 1.15*smooth((H-104)/40)+.9*gauss(-360, -210, 130, 70)+.7*gauss(-600, -160, 90, 80)+.6*gauss(300, 300, 70, 50)+.7*gauss(455, -20, 60, 90), .66+.4*gauss(-120, 330, 170, 120)+0*X])
poids[:5] += np.stack([np.roll(flou, 37*i, (0, 1)[i % 2]) for i in range(5)])*.38; BIO = (np.argmax(poids, 0)+1).astype(np.uint8); BIO[(S < 9) | (plage > .5) & (S < 24)] = 6; BIO[S < -96] = 0
q = np.exp(np.clip(poids[:, 2::4, 2::4]*9, -20, 20)); PZ = (q/q.sum(0)).astype(np.float32); del poids, q   # la part de chaque coin, tous les 4 blocs : les especes se melangent aux lisieres
BIO4 = BIO[2::4, 2::4].copy(); bio = lambda *n: np.isin(BIO, [BIOMES.index(q) for q in n])
# ------------------------------------------------------------------ 2. les sols
pente = np.maximum.reduce([np.abs(H-np.roll(H, d, a)) for d in (-1, 1) for a in (0, 1)]); chute = np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); a_terre = S > -96
T[a_terre] = pid("grass_block"); U[a_terre] = pid("dirt"); n1, n2 = noise(X/9, Z/9, 1210), noise(X/33, Z/33, 1211)
_sn = noise(X/3.7, Z/3.7, 1214)+.45*noise(X/1.7, Z/1.7, 1215)
def sol(m, *noms):
    """Les sols d'un milieu, par petites plaques et non case par case."""
    m = m & a_terre; T[m] = np.array([pid(q) for q in noms])[np.clip((.5+.62*_sn[m]+.10*(rnd[m]-.5))*len(noms), 0, len(noms)-1).astype(int)]
n3 = noise(X/5.5, Z/5.5, 1213)
sol(bio("oliveraie") & (n1+.5*n3 > .12), "o:terre_seche", "o:terre_seche", "coarse_dirt", "o:herbe_rase"); sol(bio("oliveraie") & (n1+.5*n3 <= .12) & (n2+.4*n3 > -.1), "o:herbe_rase", "o:herbe_rase", "grass_block"); sol(bio("oliveraie") & (n1-.6*n3 > .62), "o:terre_seche", "gravel", "o:terre_seche")
sol(bio("bambouseraie") & (n1+n2 > -.1), "moss_block", "moss_block", "o:litiere_bambou"); sol(bio("bambouseraie") & (n1+.6*n3 > .38), "podzol", "rooted_dirt", "o:litiere_bambou")
sol(bio("cerisiers") & (n1+.4*n3 > .30), "moss_block", "moss_block", "grass_block"); sol(bio("cerisiers") & (n1-.5*n3 < -.42), "rooted_dirt", "podzol", "o:herbe_petales"); sol(bio("cerisiers") & (n2+.5*n3 > .42), "o:herbe_petales", "o:herbe_petales", "grass_block")
sol(bio("montagne") & (n1+.4*n3 > .22), "podzol", "coarse_dirt", "grass_block", "gravel"); sol(bio("montagne") & (n1-.4*n3 < -.40), "o:herbe_rase", "coarse_dirt", G_); sol(bio("prairie") & (n1+.5*n3 > .62), "o:herbe_rase", "coarse_dirt", "o:herbe_rase"); sol(bio("prairie") & (n2-.4*n3 < -.25), "o:herbe_rase", "grass_block"); sol(bio("littoral") & (n1+.4*n3 > .05), "o:herbe_rase", "sand", "coarse_dirt", "gravel")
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
# ------------------------------------------------------------------ 5. la vegetation : vegetation.py
if __name__ != "vegetation": from vegetation import *
