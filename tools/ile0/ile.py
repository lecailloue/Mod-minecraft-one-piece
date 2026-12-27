"""Construit l'ile 0 : le relief, les quatre villes, les routes. Ecrit src/main/resources/onepiece_ile0.bin.gz (lu par world/Town.java).

Usage : g++ -O3 -march=native -ffast-math -shared -fPIC -fopenmp tools/ile0/rendu.cpp -o /tmp/ile/rendu.so   (seulement pour les apercus)
        python3 tools/ile0/ile.py [--vues]
"""
import sys
from batiments import *
from maisons import *
from manoir import interieur
from rues import *
from verif import *
from nature import natural, noise, fbm, smooth, mix
a_ = np.arange(N, dtype=float); X, Z = np.meshgrid(a_+X0, a_+Z0, indexing="ij"); F, D = natural(X, Z); F0 = F.copy(); W = np.zeros((N, N), bool); G = "o:aube_soil"; rnd = R.random((N, N))
def dr(x0, z0, x1, z1): return np.hypot(np.maximum(np.maximum(x0-X, X-x1), 0), np.maximum(np.maximum(z0-Z, Z-z1), 0))
def fond(d, t, b): global F; k = smooth(1-d/b); F = mix(F, t, k)
def I(x, z): return int(x)-X0, int(z)-Z0
def zone(m, top=None, under=None):
    W[m] = True
    if top: T[m] = pid(top)
    if under: U[m] = pid(under)
# ------------------------------------------------------------------ 1. le relief
C1 = dr(-652, -582, -348, -298); fond(C1, 84.9, 10+42*smooth((.93-D)/.25))
q1 = dr(-708, -478, -655, -342); F = np.where(q1 == 0, 66.9, np.where((q1 < 6) & (X < -652), np.minimum(F, 66.9+q1*3), F)); b1 = dr(-900, -500, -709, -320); F = np.where((b1 < 14) & (X < -708), np.minimum(F, 52+b1*1.1), F)
rk = np.hypot(X+752, Z+508); F = np.where(rk < 20, np.maximum(F, 72.9-np.maximum(0, rk-7)*1.9), F)
C2 = dr(352, -520, 704, -192); nz = np.where(Z >= -296, np.floor((Z+296)/26)+1, 0); nx = np.where(X < 400, np.minimum(2, np.floor((399-X)/26)+1), 0); nz = np.minimum(nz, 4)
fond(np.where((Z < -322) & (X > 452), 400, dr(352, -484, 704, -192)), 66.9+6*np.maximum(nz, nx), 46); rv = np.hypot(X-560, Z+150); F = np.where(Z >= -192, np.maximum(F, np.where(rv < 105, 113.9-.62*np.maximum(0, rv-10)-2*noise(X/11, Z/11, 31)*(rv > 14), 0)), F)
b2 = np.maximum(dr(452, -900, 672, -323), 0); F = np.where(b2 < 10, np.minimum(F, np.where(b2 == 0, 50+4*noise(X/23, Z/23, 41), 52+b2*1.5)), F); F = np.where((b2 < 10) & (b2 > 0) & ((X < 452) | (Z > -323)) & (Z > -486), 66.9+6*np.maximum(nz, nx), F)
bh = dr(652, -372, 706, -318); F = np.where((bh < 22) & (Z < -318) & (X < 706), np.maximum(F, 61.5-bh*.55), F); F = np.where((bh < 1), 61.5+np.clip((Z+372)/50, 0, 1)*5.4+.6*noise(X/9, Z/9, 5), F)
rl = np.hypot(X-722, Z+428)*(1+.13*noise(X/15, Z/15, 61)); F = np.where(rl < 50, np.maximum(F, np.select([rl < 25, rl < 31, rl < 37, rl < 43], [92.9, 85.9, 77.9, 70.9], 50)), F)
m3 = smooth((.9-D)/.1)*smooth(1-dr(-600, 210, -200, 560)/90); F = mix(F, 72.4+4.5*fbm(X, Z, 130, 77), m3*.92)
MILLS = [(-575, 250, 88), (-500, 465, 84), (-245, 262, 87), (-300, 415, 86)]
for x, z, y in MILLS: r = np.hypot(X-x, Z-z); F = np.maximum(F, y+.9-np.maximum(0, r-13)*.55)
HC = (390, 360); rc = np.hypot(X-HC[0], Z-HC[1])*(1+.10*noise(X/60, Z/60, 91)+.04*noise(X/17, Z/17, 92)); st = [(58, 118), (94, 110), (128, 102), (160, 95), (192, 88), (222, 81)]
lev = np.select([rc < r for r, _ in st], [y+.9 for _, y in st], 74.9); F = np.where(rc < 222, np.maximum(lev, F*0+lev), mix(F, 76, smooth(1-(rc-222)/50)*(D < .9)))
RV = [(850, 196), (740, 200), (640, 188), (560, 196), (500, 178), (462, 168)]
def seg(pts):
    best = np.full(X.shape, 1e9); s = np.zeros(X.shape); L = 0.
    for (a, b), (c, d) in zip(pts, pts[1:]): l = np.hypot(c-a, d-b); t = np.clip(((X-a)*(c-a)+(Z-b)*(d-b))/l/l, 0, 1); q = np.hypot(X-a-t*(c-a), Z-b-t*(d-b)); m = q < best; best[m] = q[m]; s[m] = L+t[m]*l; L += l
    return best, s, L
rr, _, _ = seg(RV); rr = rr+2.5*noise(X/19, Z/19, 71); F = np.where(rr < 40, np.minimum(F, np.where(rr < 7, 57+rr*.7, 64.3+np.maximum(0, rr-8)*.62)), F)
loin = np.minimum.reduce([dr(352, -520, 704, -192)-110, q1-45, C1-12, rr-45, np.hypot(X, Z-757)-75, np.hypot(X-648, Z-424)-45, np.hypot(X+385, Z-495)-60]); ed = D+.022*noise(X/24, Z/24, 201)+.008*noise(X/7, Z/7, 202); FAL = (loin > 0) & (noise(X/150, Z/150, 203) > -.28); pic = 2.5*noise(X/3.3, Z/3.3, 204)
doux_ = smooth((ed-.70)/.17)*smooth((noise(X/150, Z/150, 203)+.28)/.18)*smooth(loin/30); F = np.where(FAL & (ed < .95), np.maximum(F, 62+doux_*(9+5*noise(X/45, Z/45, 205)+3*smooth((.95-ed)/.1))), F); F = np.where(FAL & (ed >= .95) & (ed < .972), np.maximum(F, 67.5+pic+4*(.972-ed)/.022), F); F = np.where(FAL & (ed >= .972) & (ed < .982) & (pic > .6), np.maximum(F, 65+pic), F)
H[:] = np.ceil(F).astype(np.int16)-1
in1, in2 = dr(-652, -582, -348, -298) == 0, (dr(352, -484, 704, -192) == 0) & ~((X > 452) & (Z < -322)); zone(C1 < 44, G, "stone"); zone(in1); zone(q1 == 0, "o:pave_gris", "stone_bricks"); zone((q1 < 8) & (X < -652), None, "stone")
zone(dr(330, -484, 730, -192) < 25, G, "stone"); zone(in2, G, "stone_bricks"); zone(rv < 95, G, "stone"); zone(rl < 50, "o:roche_blanche", "o:roche_blanche"); zone((rl < 23), G, "o:roche_blanche"); zone((bh < 4) & (rl > 45), "sand", "sandstone"); zone(rk < 14, "stone", "stone"); zone(rc < 235, G, "stone"); zone(rr < 22, G, "dirt")
zone((rr < 9), "gravel", "gravel"); W[(H < 62) & (T != pid("gravel"))] = False
zone(FAL & (ed < .955) & (ed > .85), G, "stone"); zone(FAL & (ed >= .95) & (ed < .982) & (H > 63), "stone", "stone")
ELL = np.hypot((X+400)/345, (Z-345)/285)*(1+.2*noise(X/110, Z/110, 301)); zone((ELL < 1.03) & (D < .93) & (ed < .945) & (H > 64), G, "dirt")
for x, z, _ in MILLS: zone(np.hypot(X-x, Z-z) < 30, G, "stone")
W &= ~((D > 1.0) & (H < 60)); q = W & (U == pid("stone")); U[q] = np.array([pid(m) for m in ("stone", "stone", "andesite", "cobblestone", "stone", "mossy_cobblestone", "tuff")])[(rnd[q]*7).astype(int)]; q = T == pid("stone"); T[q] = np.where(rnd[q] < .35, pid("cobblestone"), np.where(rnd[q] < .55, pid("andesite"), pid("stone"))); T[~W] = 0; T[W & (H < 62) & (T == pid(G))] = pid("sand"); U[(U == 0) & W] = pid("dirt"); T[W & (T == pid(G)) & (H <= 65) & (D > .93)] = pid("sand")
SLABS = {}
# ------------------------------------------------------------------ 2. les outils de ville
def trace(pts, step=1.):
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):  # une courbe souple qui passe par les points
        p0 = pts[max(0, i-1)]; p3 = pts[min(len(pts)-1, i+2)]; n = max(2, int(np.hypot(b[0]-a[0], b[1]-a[1])/step))
        for t in np.arange(n)/n: out.append([.5*(2*a[k]+(b[k]-p0[k])*t+(2*p0[k]-5*a[k]+4*b[k]-p3[k])*t*t+(3*a[k]-p0[k]-3*b[k]+p3[k])*t**3) for k in (0, 1)])
    out.append(list(pts[-1][:2])); return np.array(out)
def rue(pts, w=5, mats=("dirt_path", "dirt_path", "coarse_dirt", "gravel"), pente=.42, lampes=22, talus=14, ends=(None, None), respecte=True):
    """Une route qui suit le terrain en adoucissant les pentes ; talus de chaque cote ; marches en dalles."""
    c = trace(pts); n = len(c); ys = np.array([float(H[I(x, z)]) for x, z in c]); ys = np.maximum(ys, 64)
    if ends[0] is not None: ys[0] = ends[0]
    if ends[1] is not None: ys[-1] = ends[1]
    ys[1:-1] = np.convolve(np.pad(ys, 8, mode="edge"), np.ones(17)/17, "valid")[1:-1]
    for _ in range(6):
        for i in range(1, n): ys[i] = np.clip(ys[i], ys[i-1]-pente, ys[i-1]+pente)
        if ends[1] is not None: ys[-1] = ends[1]
        for i in range(n-2, -1, -1): ys[i] = np.clip(ys[i], ys[i+1]-pente, ys[i+1]+pente)
        if ends[0] is not None: ys[0] = ends[0]
    x0, z0 = I(*(c.min(0)-talus-3)); x1, z1 = I(*(c.max(0)+talus+3)); s = (slice(max(0, x0), x1), slice(max(0, z0), z1)); XX, ZZ = X[s], Z[s]; best = np.full(XX.shape, 1e9); yy = np.zeros(XX.shape)
    for (x, z), y in zip(c, ys):
        i, k = I(x, z); i -= s[0].start; k -= s[1].start; e = talus+w; t = (slice(max(0, i-e), i+e+1), slice(max(0, k-e), k+e+1)); d = np.hypot(XX[t]-x, ZZ[t]-z); m = d < best[t]; best[t][m] = d[m]; yy[t][m] = y
    e = best-w/2; h = H[s]; free = ~USED[s] if respecte else np.ones(h.shape, bool); road = (e <= 0) & free; h2 = np.rint(np.clip(h, yy-np.maximum(e, 0)*.9, yy+np.maximum(e, 0)*.9)).astype(np.int16); ch = (e < talus) & free & (h2 != h) & ~road; W[s] |= ch | road; h[ch] = h2[ch]; T[s][ch] = np.where(T[s][ch] == 0, pid(G), T[s][ch]); T[s][ch & (h < 62)] = pid("sand"); U[s][ch & (U[s] == 0)] = pid("dirt")
    h[road] = np.floor(yy[road]+1e-6).astype(np.int16); half = road & (yy-np.floor(yy+1e-6) >= .5); r = rnd[s]; T[s][road] = np.array([pid(m) for m in mats])[(r[road]*len(mats)).astype(int)]; U[s][road] = pid("dirt"); USED[s][road] = True; paved = "pave" in mats[0]; sl = pid("o:pave_clair_dalle[type=bottom]" if paved else "spruce_slab[type=bottom]" if 0 else "mud_brick_slab[type=bottom]"); ii, kk = np.nonzero(half)
    for i, k in zip(ii, kk):
        i += s[0].start; k += s[1].start; T[i, k] = pid("coarse_dirt") if not paved else T[i, k]; V[i, k, H[i, k]+1-Y0] = sl
    if lampes:
        for i in range(lampes//2, n-4, lampes):
            dx, dz = c[min(n-1, i+2)]-c[i-2]; l = max(.1, np.hypot(dx, dz)); sd = 1 if (i//lampes) % 2 else -1; x, z = c[i][0]-dz/l*(w/2+1.6)*sd, c[i][1]+dx/l*(w/2+1.6)*sd; g = I(x, z)
            if not USED[g] and H[g] > 62: P(int(x), int(H[g]), int(z)).lampe(0, 0); USED[g] = True
    return c, ys
def talus(p, w, d, e=8):
    """Apres un batiment pose sur une pente, on adoucit le terrain autour."""
    i, k = p.rect(-e, -e, w-1+e, d-1+e); a, b = p.rect(0, 0, w-1, d-1); q = np.hypot(np.maximum(np.maximum(a.start-(X[i, k]-X0), X[i, k]-X0-a.stop+1), 0), np.maximum(np.maximum(b.start-(Z[i, k]-Z0), Z[i, k]-Z0-b.stop+1), 0)); f = ~USED[i, k] & (q > 0); h = H[i, k]; h2 = np.clip(h, p.y-np.maximum(0, q-1), p.y+np.maximum(0, q-1)).astype(np.int16); ch = f & (h2 != h); h[ch] = h2[ch]; W[i, k] |= ch; t = T[i, k]; t[ch & (t == 0)] = pid(G); T[i, k] = t; u = U[i, k]; u[ch & (u == 0)] = pid("dirt")
def rangee(x, z, r, L, ws=(7, 8, 9, 10, 11, 12, 13, 14), ds=(9, 10, 11), fls=(2, 2, 3), murs=None, toits=("o:tuile_rouge",), trou=.12, plat=True, **k):
    q = P(x, 0, z, r); a = 0; FACADES.append((x, z, r, L))
    while a < L-6:
        w, d = pick(*ws), pick(*ds); g = I(*q.at(a+w//2, 0)); p = P(*[q.at(a, 0)[0], int(H[g]), q.at(a, 0)[1]], r)
        if a+w > L or not p.libre_sol(0, 0, w-1, d-1) or (plat and np.ptp(H[p.rect(0, 0, w-1, d-1)])): a += 1; continue
        villa(p, w, d, pick(*fls), pick(*murs), pick(*toits), boutique=k.get("boutique", R.random() < .25), murs=murs); W[p.rect(0, 0, w-1, d-1)] = True; a += w
        if R.random() < trou: a += pick(2, 3)
def allee(p, w):
    """Du seuil jusqu'a la route : un sentier sans marche a sauter."""
    y = p.y
    for b in range(1, 30):
        g = [I(*p.at(w//2+j, -b)) for j in (-1, 0, 1)]
        if all(USED[q] for q in g): break
        cible = int(np.median([H[q] for q in g])); y = int(np.clip(cible, y-1, y+1))
        for q in g:
            if not USED[q]: H[q] = y; T[q] = pid("dirt_path"); W[q] = True; U[q] = pid("dirt"); V[q][y+1-Y0:y+5-Y0] = 0
def bord(pts, n, fn, w, d, recul=(4, 7), pente=5, essais=40, vus=None):
    """Pose n batiments le long d'une route, tournes vers elle."""
    c = trace(pts); done = 0
    for _ in range(n*essais):
        if done >= n: break
        i = int(R.integers(3, len(c)-3)); dx, dz = c[i+3]-c[i-3]; s = pick(-1, 1); nx_, nz_ = -dz*s, dx*s; r = (2 if nz_ < 0 else 0) if abs(nz_) > abs(nx_) else (1 if nx_ < 0 else 3); l = np.hypot(dx, dz); e = R.uniform(*recul); fx, fz = c[i][0]+nx_/l*e, c[i][1]+nz_/l*e; q = P(int(fx), 0, int(fz), r); x, z = q.at(-(w//2), 0); g = I(*q.at(0, 0)); y = int(np.median(H[P(x, 0, z, r).rect(0, 0, w-1, d-1)])); y = int(np.clip(y, H[g]-1, H[g]+1)); p = P(x, y, z, r); m = p.rect(0, 0, w-1, d-1)
        if not p.libre_sol(-2, -1, w+1, d+1) or np.ptp(H[m]) > pente or H[m].min() < 65: continue
        fn(p); W[m] = True; talus(p, w, d); done += 1; allee(p, w)
    return done
def sol_zone(x0, z0, x1, z1, mats, use=False, y=None):
    s = (slice(x0-X0, x1-X0+1), slice(z0-Z0, z1-Z0+1)); m = ~USED[s]; T[s][m] = np.array([pid(q) for q in mats])[(rnd[s][m]*len(mats)).astype(int)]; W[s] = True
    if use: USED[s] = True
def damier(x0, z0, x1, z1):
    s = (slice(x0-X0, x1-X0+1), slice(z0-Z0, z1-Z0+1)); k = ((np.floor(X[s]/3)+np.floor(Z[s]/3)) % 2 == 0); T[s] = np.where(k, pid("o:pave_clair"), pid("o:pave_gris")); USED[s] = True; W[s] = True
MARCHES = np.zeros((N, N), bool)
def montee(p, w, n, h, m="stone_bricks"):
    """Un escalier de n blocs de long vers le fond (z) qui monte de h."""
    ESCALIERS.append(("escalier", (*p.at(w//2, -2),), (*p.at(w//2, n+1),))); a_, b_ = ESCALIERS.pop()[1:]; ESCALIERS.append(("escalier", (a_[0], p.y, a_[1]), (b_[0], p.y+h, b_[1])))
    for b in range(n):
        y = int((b+1)*h/n+1e-6); y0 = int(b*h/n+1e-6); p.box(0, -2, b, w-1, y, b, m); p.box(0, y+1, b, w-1, y+9, b, "air"); y > y0 and p.box(0, y, b, w-1, y, b, esc(m, "south")); [p.box(a, -2, b, a, y+1, b, m) for a in (-1, w)]; i, k = p.rect(-1, b, w, b); USED[i, k] = True; H[i, k] = np.minimum(H[i, k], p.y+y); W[i, k] = True; T[i, k] = pid(m); U[i, k] = pid(m); MARCHES[i, k] = True
    [(p.set(a, h*b//n+2+(b > 0), min(b, n-1), "stone_brick_wall"), p.set(a, h*b//n+3+(b > 0), min(b, n-1), "lantern[hanging=false]")) for a in (-1, w) for b in range(0, n+1, 8)]
E_ = ("o:crepi_creme", "o:crepi_creme", "o:crepi_jaune", "o:crepi_rose", "o:crepi_blanc", CAL); PM = ("o:crepi_jaune", "o:crepi_turquoise", "o:crepi_bleu", "o:crepi_blanc", "o:crepi_blanc", "o:crepi_rose")
# ------------------------------------------------------------------ 3. la ville commercante
def commerce():
    Y = 84; sol_zone(-645, -575, -355, -305, ("o:pave_clair", "o:pave_clair", "o:pave_gris", "gravel", G)); damier(-456, -445, -355, -435); damier(-541, -482, -457, -398); sol_zone(-352, -446, -330, -434, ("o:pave_gris", "o:pave_clair"))
    for x0, z0, x1, z1 in ((-634, -564, -366, -561), (-634, -319, -366, -316), (-634, -564, -631, -316), (-369, -564, -366, -316), (-630, -529, -370, -525), (-630, -355, -370, -351), (-420, -560, -416, -447), (-420, -433, -416, -320), (-598, -560, -594, -320), (-548, -524, -544, -484), (-548, -396, -544, -356), (-593, -404, -549, -400), (-593, -480, -549, -476), (-640, -403, -599, -397), (-540, -501, -421, -498), (-540, -382, -421, -379), (-500, -560, -497, -530), (-500, -350, -497, -320)): sol_zone(x0, z0, x1, z1, ("o:pave_gris", "o:pave_gris", "o:pave_clair", "cobblestone"), True)
    g = P(-355, Y, -440, 1); grande_porte(g); damier(-368, -445, -356, -435)
    for n, z in ((121, -575), (121, -425)): rempart(P(-355, Y, z, 1), n)
    rempart(P(-645, Y, -575, 0), 290); rempart(P(-355, Y, -305, 2), 290); rempart(P(-645, Y, -305, 3), 270)
    for x, z in ((-650, -580), (-360, -580), (-650, -310), (-360, -310)): tour(P(x, Y, z), 0, 0, 10, 10, 19, CAL, None, True, "stone_bricks"); P(x, Y, z).pyramide(1, 1, 9, 9, 20, "o:tuile_rouge", 1); W[P(x, Y, z).rect(0, 0, 10, 10)] = True
    for x, z in ((-575, -579), (-505, -579), (-435, -579), (-575, -309), (-505, -309), (-435, -309), (-649, -520), (-649, -460), (-649, -350)): p = P(x, Y, z); tour(p, 0, 0, 8, 8, 16, CAL, None, True, "stone_bricks"); W[p.rect(0, 0, 8, 8)] = True
    s = P(-645, Y, -396, 3)  # la porte de la mer
    s.box(-3, 1, -1, 11, 15, 5, "air") if 0 else None; s.box(-3, 1, -1, 11, 14, 4, CAL); s.box(-3, 0, 0, 11, 0, 5, "stone_bricks"); s.arche(1, 7, 1, 8, -1, 4, CAL); creneaux(s, -3, -1, 11, 4, 15, CAL); etendard(s, -1, 12, -1, 6); etendard(s, 9, 12, -1, 6); s.box(1, 0, -7, 7, 0, 6, "stone_bricks"); s.sol(-1, -7, 9, -1, "stone_bricks", "stone_bricks"); q = P(-671, 66, -404, 3); q = P(-671, 66, -397, 3)
    q.sol(-1, 0, 7, 17, "stone_bricks", "stone_bricks", y=0); q.sol(-1, 18, 7, 18, "stone_bricks", "stone_bricks", y=18); q.box(-1, 19, 18, 7, 26, 18, "air"); montee(q, 7, 18, 18); hotel(P(-549, Y, -440, 1, True)); galerie(P(-464, Y, -483, 2), 14); galerie(P(-534, Y, -397, 0), 14); p = P(-499, Y, -440); fontaine(p, 6)
    for i, x in enumerate(range(-532, -466, 9)):
        for z, r in ((-470, 2), (-462, 0), (-421, 2), (-413, 0)):
            if abs(x+499) > 5 or 1: q = P(x+(4 if r == 2 else 0), Y, z, r); etal(q, pick("rouge", "bleue", "jaune"), tuple(pick("poisson", "pomme", "legume", "pain", "fromage") for _ in range(3)))
    for x in (-520, -478):
        for z in (-449, -434): bac(P(x, Y, z), -2, -1, 5, 3, 8)
    for x in range(-448, -372, 16): lampadaire(P(x, Y, -444)); lampadaire(P(x, Y, -436))
    for x, z in ((-540, -481), (-458, -481), (-540, -399), (-458, -399), (-511, -452), (-487, -452), (-511, -428), (-487, -428)): lampadaire(P(x, Y, z))
    for x, z, r, L in ((-370, -446, 2, 46), (-421, -446, 2, 35), (-455, -434, 0, 35), (-415, -434, 0, 46), (-456, -488, 1, 40), (-456, -432, 1, 34), (-370, -530, 2, 260), (-630, -524, 0, 260), (-370, -356, 2, 260), (-630, -350, 0, 260), (-630, -560, 0, 260), (-370, -320, 2, 260), (-541, -497, 0, 0), (-421, -502, 2, 118), (-540, -378, 0, 118), (-421, -560, 1, 30), (-415, -447, 3, 108), (-415, -320, 3, 110), (-421, -520, 1, 70), (-421, -430, 1, 70), (-599, -560, 1, 155), (-599, -396, 1, 76), (-593, -320, 3, 76), (-593, -482, 3, 76), (-630, -320, 3, 74), (-630, -405, 3, 155), (-370, -565, 1, 118), (-370, -433, 1, 115)): rangee(x, z, r, L, murs=E_, fls=(2, 3, 3) if abs(z+440) < 12 else (1, 2, 2, 2, 3), boutique=True if abs(z+440) < 12 else R.random() < .3)
    for x, z, r, n in ((-416, -468, 2, 5), (-416, -545, 2, 5), (-420, -412, 0, 5), (-420, -340, 0, 5), (-594, -540, 2, 5), (-598, -340, 0, 5)): pont_ruelle(P(x, Y, z, r), n)
    for x in range(-450, -372, 12): g = P(x, Y, -445, 0); [g.libre(0, 8, b, "o:fanions[facing=east]") for b in range(0, 11)]; [g.libre(0, 7, b, "lantern[hanging=true]") for b in (0, 10)] if 0 else None
    for x, z in ((-520, -466), (-520, -417), (-476, -466), (-476, -417)): banc(P(x, Y, z+4))
    # les vides deviennent des jardinets
    i, k = np.nonzero(~USED[-640-X0:-360-X0, -570-Z0:-310-Z0]); pos = list(zip(i+(-640), k+(-570)))
    for j in R.permutation(len(pos))[:2600]:
        x, z = pos[j]; g = I(x, z)
        if USED[g[0]-1:g[0]+2, g[1]-1:g[1]+2].any() or V[g[0], g[1], Y+1-Y0:Y+9-Y0].any(): continue
        p = P(x, Y, z); c = R.random()
        if c < .10: T[g] = pid(G); cypres(p, 0, 0, 1, int(R.integers(7, 11))); USED[g] = True
        elif c < .14: p.set(0, 1, 0, pick("barrel[facing=up]", "o:caisse", "hay_block[axis=y]", "composter"))
        elif c < .40: T[g] = pid("grass_block[snowy=false]"); p.set(0, 1, 0, pick("poppy", "allium", "pink_tulip", "oxeye_daisy", "short_grass", "fern"))
    # le port sous la falaise
    Q = 66
    for z in (-460, -425, -365): ponton(P(-709, Q, z, 3), 46)
    voilier(P(-738, 62, -444, 3), 34); voilier(P(-734, 62, -378, 3), 28, 1, "white_wool", "red_wool"); grue(P(-706, Q, -408, 3)); entrepot(P(-684, Q, -462, 3) if 0 else P(-672, Q, -350, 3) if 0 else P(-690, Q, -474, 2) if 0 else P(-668, Q, -474, 1) if 0 else P(-694, Q, -476, 0), 15, 20)
    for x, z in ((-680, -386), (-690, -386)): etal_poisson(P(x, Q, z, 0), pick("bleue", "rouge"))
    rangee(-664, -346, 3, 40, murs=E_, ds=(8, 9)); [P(-708, Q, z).lampe(0, 0) for z in range(-474, -344, 18)]; phare(P(-752, int(H[I(-752, -508)]), -508), 16, True)
    for _ in range(26): x, z = int(R.integers(-704, -660)), int(R.integers(-474, -346)); not USED[I(x, z)] and V[I(x, z)][Q+1-Y0] == 0 and [P(x, Q, z).set(0, y, 0, pick("o:caisse", "barrel[facing=up]", "o:caisse_poisson")) for y in range(1, 1+pick(1, 1, 2))]
# ------------------------------------------------------------------ 4. le village portuaire
def port():
    Q = 66; PV = ("o:pave_gris", "stone_bricks", "o:pave_gris", "o:pave_clair", "andesite"); sol_zone(436, -322, 652, -311, PV, True); sol_zone(436, -484, 451, -323, PV, True); sol_zone(400, -330, 440, -311, PV, False)
    for i in range(4): z = -296+26*i; sol_zone(400-26*min(2, i+1), z, 700, z+4, PV, True)
    for i in range(2): x = 399-26*i; sol_zone(x-4, -484, x, -297+26*i, PV, True)
    mur = pid("stone_brick_wall")
    for i in range(4):
        for x in range(400-26*min(2, i+1), 701): g = I(x, -296+26*i); H[g[0], g[1]-1] <= H[g]-2 and V.__setitem__((*g, int(H[g])+1-Y0), mur)
    for i in range(2):
        for z in range(-484, -296+26*i): g = I(399-26*i, z); H[g[0]+1, g[1]] <= H[g]-2 and V.__setitem__((*g, int(H[g])+1-Y0), mur)
    # chaque escalier a son allee, de la rue du bas jusqu'a la premiere marche, et une ouverture dans le parapet du haut
    PA = ("o:pave_clair", "o:pave_gris", "stone_bricks")
    for i, x, w in ((0, 556, 7), (1, 556, 7), (2, 556, 7), (3, 556, 7), (0, 470, 3), (1, 500, 3), (2, 455, 3), (0, 645, 3), (1, 625, 3), (2, 650, 3), (3, 610, 3), (3, 420, 3)):
        sol_zone(x-1, -310 if i == 0 else -317+26*i, x+w, -303+26*i, PA, True); montee(P(x, Q+6*i, -302+26*i, 0), w, 6, 6); V[I(x, 0)[0]:I(x+w, 0)[0], I(0, -296+26*i)[1], Q+6*(i+1)+1-Y0:Q+6*(i+1)+4-Y0] = 1
    for i, z in ((0, -430), (1, -410), (0, -345), (1, -350)):
        sol_zone(406-26*i, z-1, 435 if i == 0 else 394, z+4, PA, True); montee(P(405-26*i, Q+6*i, z, 1), 4, 6, 6); V[I(399-26*i, 0)[0], I(0, z)[1]:I(0, z+4)[1], Q+6*(i+1)+1-Y0:Q+6*(i+1)+4-Y0] = 1
    H[(Z == -192) & (np.abs(X-560) <= 7)] = 90; sol_zone(553, -192, 567, -192, PA, True); hv = int(H[I(560, -150)]); zz = (Z >= -162) & (Z <= -143) & (np.abs(X-560) <= 7); H[zz] = hv; W[zz] = True; montee(P(556, 90, -191, 0), 7, 29, hv-90); vg = P(560, int(H[I(560, -150)]), -150, 0); vigie(vg); sol_zone(553, -162, 567, -143, ("o:pave_clair", G))
    # les quais
    for x in (482, 540, 600): ponton(P(x, Q, -323, 0), 66 if x == 540 else 52)
    ponton(P(452, Q, -400, 1), 40); ponton(P(452, Q, -462, 1), 34, 7); voilier(P(513, 62, -352), 40); voilier(P(572, 62, -356), 34, 2, "white_wool", "light_blue_wool"); voilier(P(478, 62, -388, 1), 24, 1); grue(P(520, Q, -319)); [barque(P(x, 62, z)) for x, z in ((610, -340), (618, -352), (636, -345))]
    entrepot(P(435, Q, -412, 1)); entrepot(P(435, Q, -384, 1)); chantier(P(435, Q, -462, 1)); voilier(P(486, 62, -430, 1), 20, 1)
    for x in (462, 476, 490, 532, 578, 592, 606, 620): (etal_poisson if x % 4 else etal)(P(x+4, Q, -319, 2), pick("rouge", "bleue"))
    for x in range(456, 650, 14): P(x, Q, -312).lampe(0, 0, 1, 4)
    rangee(436, -310, 0, 119, murs=PM, ds=(8, 9), boutique=True); rangee(564, -310, 0, 90, murs=PM, ds=(8, 9), boutique=True)
    for i in range(4):
        z, x0 = -291+26*i, 400-26*min(2, i+1)+6; rangee(x0, z, 0, 555-x0, murs=PM, trou=.6, ds=(8, 9, 9), fls=(1, 2, 2)); rangee(564, z, 0, 130, murs=PM, trou=.6, ds=(8, 9, 9), fls=(1, 2, 2)); [P(x, Q+6*(i+1), z-3).lampe(0, 0) for x in range(x0+4, 700, 21) if not 552 < x < 566]
    for x, L, y in ((394, 150, 0), (368, 160, 0)): rangee(x, -478, 1, L, murs=PM, trou=.3, ds=(8, 9, 10))
    rangee(435, -355, 1, 34, murs=PM, ds=(9, 10)); rangee(435, -425, 1, 13, murs=PM, ds=(9, 10))
    vie(436, -322, 652, -311, {cargaison: 8, filets: 4}, ("o:pave_gris", "stone_bricks", "o:pave_clair", "andesite")); vie(400, -484, 452, -323, {cargaison: 8, filets: 3}, ("o:pave_gris", "stone_bricks", "o:pave_clair", "andesite"))
    # la pointe du phare
    y = int(H[I(722, -428)]); p = P(722, y, -432); phare(p); sol_zone(716, -424, 728, -405, ("o:pave_clair", "stone_bricks")); q = P(712, y, -409, 2); q = P(706, y, -424, 1); villa(P(708, y, -424, 1), 8, 8, 1, "o:crepi_blanc")
    lx = [(int(722+24*np.cos(t)), int(-428+24*np.sin(t))) for t in np.linspace(0, 6.28, 200)]; [V.__setitem__((*I(x, z), int(H[I(x, z)])+1-Y0), pid("spruce_fence")) for x, z in lx if H[I(x, z)] == y and not (716 < x < 730 and z > -420)]
    rue([(650, -314), (690, -300), (736, -322), (752, -362), (728, -388), (722, -412)], 5, ("o:pave_clair", "stone_bricks", "o:pave_gris"), .5, 16, 6, (66, y), False)
    # la plage
    cabane(P(664, int(H[I(668, -324)]), -326, 0)); [barque(P(x, int(H[I(x, z)])+1, z)) for x, z in ((680, -345), (690, -352))]
    for _ in range(70):
        x, z = int(R.integers(655, 706)), int(R.integers(-362, -300)); g = I(x, z)
        if not USED[g[0]-3:g[0]+4, g[1]-3:g[1]+4].any() and H[g] >= 64: palmier(P(x, int(H[g]), z), 0, 0); USED[g[0]-1:g[0]+2, g[1]-1:g[1]+2] = True
    for _ in range(420):
        a, r = R.random()*6.28, 14+R.random()*80; x, z = int(560+r*np.cos(a)), int(-150+r*np.sin(a)); g = I(x, z)
        if z > -190 and not USED[g[0]-3:g[0]+4, g[1]-3:g[1]+4].any(): palmier(P(x, int(H[g]), z), 0, 0); USED[g[0]-2:g[0]+3, g[1]-2:g[1]+3] = True
    for x in range(352, 704, 5):
        for z in range(-484, -196, 5):
            x2, z2 = x+int(R.integers(0, 4)), z+int(R.integers(0, 4)); g = I(x2, z2)
            if not USED[g[0]-2:g[0]+3, g[1]-2:g[1]+3].any() and R.random() < .35 and H[g] > 65 and np.ptp(H[g[0]-1:g[0]+2, g[1]-1:g[1]+2]) == 0 and V[g][int(H[g])+1-Y0:int(H[g])+8-Y0].max() <= 1: palmier(P(x2, int(H[g]), z2), 0, 0)
# ------------------------------------------------------------------ 5. le village des moulins
VM = [(-140, 130), (-215, 205), (-310, 285), (-400, 340)]; VMS = [(-400, 340), (-430, 400), (-420, 445), (-392, 486)]; VMO = [(-400, 340), (-470, 315), (-540, 290), (-575, 268)]; VMP = [(-430, 400), (-470, 430), (-500, 448)]; VME = [(-310, 285), (-275, 280), (-245, 278)]; VMQ = [(-400, 340), (-350, 380), (-300, 398)]
SEMIS = ("ble", "pre", "ble", "carrots", "lavande", "tournesol", "melange", "foin", "vigne", "ble", "jachere", "citrouille", "potatoes", "pre", "o:tomates", "ble", "lavande", "melange", "beetroots", "tournesol", "foin", "verger")
def moulins():
    p = P(-399-12, int(H[I(-400, 352)]), 356, 0); taverne(p); talus(p, 27, 17, 14); W[p.rect(-3, -7, 28, 18)] = True
    s = np.hypot(X+400, Z-338) < 13+2*noise(X/6, Z/6, 7); T[s & ~USED] = np.where(rnd[s & ~USED] < .7, pid("dirt_path"), np.where(rnd[s & ~USED] < .85, pid("coarse_dirt"), pid("gravel"))); y = int(np.median(H[s])); H[s & ~USED] = y; USED[s] = True; W[s] = True; q = P(-400, y, 338); puits(q); [q.lampe(a, b) for a, b in ((-10, -5), (10, -5), (-11, 6), (11, 6))]; charrette(P(-409, y, 335)); etal(P(-394, y, 331, 1), "jaune", ("pain", "fromage", "legume")); etal(P(-410, y, 343, 3), "rouge", ("pomme", "legume", "pomme")); banc(P(-404, y, 329)); [[P(-400+i, y, 332).libre(0, 5, 0, "o:fanions[facing=south]") for i in range(-9, 10)]]
    for x, z, y in MILLS:
        r = {(-575): 1, (-500): 3, (-245): 3, (-300): 0}[x]; p = P(x, int(H[I(x, z)]), z, r); moulin(p); W[p.rect(-10, -13, 10, 10)] = True; talus(P(x-10, p.y, z-10), 21, 21, 8)
    for pts in (VM, VMO, VMS, VMP, VME, VMQ): rue(pts, 5 if pts in (VM, VMS) else 4, ("dirt_path", "dirt_path", "coarse_dirt", "gravel", "packed_mud"))
    n = sum(bord(q, m, rurale, 20, 17, (5, 16), 7, 260) for q, m in ((VM, 6), (VMO, 5), (VMS, 4), (VMQ, 3), (VME, 2), (VMP, 2))); g = sum(bord(q, 1, grange, 15, 19, (6, 18), 7, 400) for q in (VM, VMO, VMS)); print("fermes", n, "granges", g)
    x, z = -385, 486
    while H[I(x, z)] > 63 and z < 600: z += 1
    ponton(P(x+2, 65, z-3, 2), 34); barque(P(x+7, 62, z+16)); voilier(P(x-9, 62, z+20), 20, 1); bord(VMS[2:], 1, cabane, 9, 7, (6, 9), 9); print("anse", x, z)
    vie(-560, 200, -230, 470, {puits: 5, bois_coupe: 14, ruches: 7, corde: 12, poulailler: 8, charrette: 12, banc: 10, rocher: 14, pique_nique: 6, cargaison: 10})
def champs_moulins():
    lib = ~nd.binary_dilation(USED, iterations=2); m = (ELL < 1) & (D < .915) & (ed < .935) & (H > 65) & lib & (T == pid(G)) & (nd.maximum_filter(H, 3)-nd.minimum_filter(H, 3) <= 2); print("champs", parcelles(m, 31, SEMIS, 11, garde=.9))
def champs_collines():
    lib = ~nd.binary_dilation(USED, iterations=2); m = (rc < 225) & (rc > 60) & (H > 65) & lib & (T == pid(G)) & (nd.maximum_filter(H, 5)-nd.minimum_filter(H, 5) <= 1); print("terrasses", parcelles(m, 24, ("ble", "verger", "melange", "carrots", "pre", "verger", "lavande", "o:tomates", "jachere", "vigne"), 23, garde=.72, mini=45))
TAILLE = {puits: (5, 5), bois_coupe: (6, 3), ruches: (7, 5), corde: (9, 3), poulailler: (9, 7), charrette: (5, 7), banc: (6, 2), rocher: (4, 4), pique_nique: (6, 4), cargaison: (3, 3), filets: (6, 3)}
CENTRE = {puits: (2, 2), ruches: (1, 2), corde: (0, 1), charrette: (1, 2), banc: (1, 0), rocher: (1, 1), pique_nique: (0, 1), filets: (0, 1)}
def vie(x0, z0, x1, z1, quoi, sols=(G,), pente=1):
    """Eparpille de petites scenes de village sur les places libres, de preference pres des maisons."""
    n = 0; pres = nd.binary_dilation(USED[x0-X0:x1-X0, z0-Z0:z1-Z0], iterations=9); ok = {pid(t) for t in sols}
    for fn, combien in quoi.items():
        w, d = TAILLE[fn]; c = 0
        for _ in range(combien*160):
            if c >= combien: break
            x, z = int(R.integers(x0, x1)), int(R.integers(z0, z1))
            if not pres[x-x0, z-z0]: continue
            p = P(x, int(H[I(x, z)]), z, int(R.integers(4))); m = p.rect(-1, -1, w, d)
            if USED[m].any() or np.ptp(H[m]) > pente or H[m].min() < 64 or not set(np.unique(T[m])) <= ok or (V[m][:, :, p.y+1-Y0:p.y+7-Y0] > 1).any(): continue
            a, b = CENTRE.get(fn, (0, 0)); fn(p.sub(a, 0, b)); H[m] = p.y; USED[m] = True; W[m] = True; c += 1
        n += c
    print("scenes", n)
def trottoirs(x0, z0, x1, z1, y, dens):
    """Le long des facades : tonneaux fleuris, caisses, bancs, sacs ; jamais devant une porte."""
    portes = np.array(["door" in n and "trap" not in n for n in PAL]); a, b = x0-X0, z0-Z0; q = V[a:x1-X0, b:z1-Z0, y+1-Y0]; pl = (q > 3) & np.array([not OPAQUE_NO.search(n) for n in PAL])[q]; pr = nd.binary_dilation(portes[q], np.ones((5, 5))); fr = nd.binary_dilation(pl, nd.generate_binary_structure(2, 1)) & ~pl & ~DEDANS[a:x1-X0, b:z1-Z0] & (q <= 1) & ~pr & (V[a:x1-X0, b:z1-Z0, y+2-Y0] <= 1) & (H[a:x1-X0, b:z1-Z0] == y) & np.isin(T[a:x1-X0, b:z1-Z0], [pid(t) for t in ("o:pave_gris", "o:pave_clair", "cobblestone", "stone_bricks", "andesite", "gravel", G)]); n = 0
    for i, k in np.argwhere(fr & (rnd[a:x1-X0, b:z1-Z0] < dens)): p = P(i+x0, y, k+z0); t = pick("o:tonneau_rouge", "o:tonneau_violet", "o:tonneau_rouge", "o:tonneau_violet", "barrel[facing=up]", "o:caisse", "o:sac", "o:caisse_pomme", "o:caisse_legume", "o:caisse_pain"); p.libre(0, 1, 0, t); t in ("o:caisse", "barrel[facing=up]") and R.random() < .4 and p.libre(0, 2, 0, pick("lantern[hanging=false]", "o:caisse_pomme", "o:tonneau_violet")); n += 1
    print("trottoirs", n)
def betes(x0, z0, x1, z1, y, kind, n):
    for _ in range(n*60):
        if n <= 0: break
        x, z = int(R.integers(x0, x1)), int(R.integers(z0, z1)); g = I(x, z)
        if H[g] == y and T[g] and not DEDANS[g] and (V[g][y+1-Y0:y+3-Y0] <= 1).all() and (V[g][y+1-Y0:y+12-Y0] <= 1).all(): P(x, y, z).bete(0, 0, kind); n -= 1
def lierres():
    """Du lierre et des mousses pendent aux falaises et aux murs de terrasse."""
    n = 0
    for f, (dx, dz) in D4.items():
        haut = np.roll(H, (dx, dz), (0, 1)); m = W & (haut-H >= 3) & (V[:, :, 0] == 0) & (noise(X/13, Z/13, 401) > .05) & (rnd < .55) & (H >= 63) & (T != 0)
        for i, k in np.argwhere(m):
            top = int(haut[i, k]); lo = max(int(H[i, k])+1, top-int(R.integers(1, 7)))
            for y in range(lo, top+1):
                if y-Y0 < NY and V[i, k, y-Y0] == 0: V[i, k, y-Y0] = pid(f"o:lierre{'_fleuri' if R.random() < .15 else ''}[facing={f}]"); n += 1
    print("lierres", n)
# ------------------------------------------------------------------ 6. le village des collines
VC = [(140, 130), (205, 190), (262, 222), (330, 196), (400, 214), (470, 246), (532, 290), (556, 366), (520, 446), (442, 502), (350, 506), (270, 466), (232, 392), (240, 318), (282, 262)]; VC2 = [(400, 214), (392, 240), (390, 272)]; VC3 = [(556, 366), (600, 396), (632, 420)]; VC4 = [(282, 262), (330, 262), (390, 258), (450, 288), (478, 350), (460, 420), (400, 448), (330, 436), (294, 380), (300, 320)]
def esplanade(y):
    """La grande place devant le manoir : 77 x 52, plus la cour entre les ailes. q : a=38 est l'axe, b=0 le bord nord."""
    for c in (dr(352, 290, 428, 341) == 0, dr(377, 342, 403, 353) == 0):
        c = c & ~USED; k = (np.floor((X-352)/4)+np.floor((Z-290)/4)) % 2; axe = np.abs(X-390) <= 5; bande = (np.abs(X-390) == 6) | (np.abs(Z-316) == 13) & (np.abs(X-390) < 26); T[c] = np.where(bande, pid(LIS), np.where(axe, np.where((X+Z) % 2 == 0, pid("o:pave_clair"), pid(CAL)), np.where(k == 0, pid("o:pave_gris"), pid("stone_bricks"))))[c]; H[c] = y; U[c] = pid("stone_bricks"); W[c] = True; USED[c] = True; v = V[c]; v[:, :y+1-Y0] = 0; V[c] = v
    q = P(352, y, 290); PV_ = "stone_brick_wall"
    for a in range(77):  # balustrade du bord nord, plots et lanternes ; ouverte au droit de l'escalier
        if abs(a-38) > 6: q.set(a, 1, 0, PV_); a % 9 == 2 and (q.set(a, 1, 0, "stone_bricks"), q.set(a, 2, 0, pick("lantern[hanging=false]", "o:tonneau_violet")))
    for b in range(52):
        for a, s_ in ((0, -1), (76, 1)):
            x, z = q.at(a+s_, b); haut = H[x-X0, z-Z0] <= y-2
            if haut or b % 13 not in (5, 6, 7, 8): q.set(a, 1, b, PV_); b % 13 == 0 and (q.set(a, 1, b, "stone_bricks"), q.set(a, 2, b, "lantern[hanging=false]"))
    m = P(390, y, 316); [T.__setitem__(I(390+i, 316+k), pid(LIS if 9.4 < np.hypot(i, k) else "o:tuile_violette" if 8.4 < np.hypot(i, k) else CAL)) for i in range(-10, 11) for k in range(-10, 11) if np.hypot(i, k) <= 10.4]; fontaine(m, 7)
    for i, k in ((3, 0), (-3, 0), (0, 3), (0, -3)): m.set(i, 1, k, CAL); m.set(i, 2, k, "o:tonneau_violet")
    def parterre(p, w, d):  # un jardin a la francaise : haie, allees de fleurs, if au milieu
        p.box(0, 0, 0, w-1, 0, d-1, "grass_block[snowy=false]"); L = "oak_leaves[persistent=true,distance=7]"; p.murs(0, 1, 0, w-1, 1, d-1, L); p.coins(0, 2, 0, w-1, 2, d-1, "flowering_azalea_leaves[persistent=true,distance=7]")
        for a in range(1, w-1):
            for b in range(1, d-1): e = min(a, w-1-a, b, d-1-b); f = "o:lavande" if e == 1 else "allium" if e == 2 else "white_tulip" if e == 3 else "pink_tulip"; p.set(a, 1, b, f)
        cypres(p, w//2, d//2, 1, 9)
    for a, b in ((11, 4), (52, 4), (11, 36), (52, 36)): parterre(q.sub(a, 0, b), 14, 11)
    for a in (2, 65): pergola(q.sub(a+1, 0, 21), 9)
    for a in (3, 66): [q.set(a+j, 1, 23, esc(BOIS, "south")) for j in (1, 2, 5, 6)]
    for b in (3, 12, 38, 47):  # l'axe : lampadaires a deux lanternes et etendards violets
        for a in (30, 46): lampadaire(q.sub(a, 0, b)); q.set(a, 3, b-1, "air"); q.libre(a, 3, b-1, "o:etendard_violet_bas[facing=north]")
    for a in (28, 48):
        for b in (7, 8, 42, 43): q.set(a, 1, b, esc(BOIS, "west" if a < 38 else "east"))
        for b in (6, 9, 41, 44): q.set(a, 1, b, "o:tonneau_violet")
    for a in (20, 56):  # deux bassins
        for i in range(-3, 4):
            for k in range(-2, 3): e = abs(i) == 3 or abs(k) == 2; q.set(a+i, 1, 26+k, CAL if e else "water[level=0]"); q.set(a+i, 0, 26+k, LIS); not e and R.random() < .3 and q.set(a+i, 2, 26+k, "lily_pad")
        [q.set(a+i, 2, 26+k, "lantern[hanging=false]") for i in (-3, 3) for k in (-2, 2)]
    charrette(q.sub(5, 0, 44)); s_cafe(q.sub(70, 0, 47)); s_cafe(q.sub(70, 0, 41)); s_fleuriste(q.sub(3, 0, 38))
    c = P(377, y, 342)  # la cour entre les ailes : l'allee du porche et deux massifs
    for a0 in (0, 19): c.box(a0, 0, 0, a0+7, 0, 7, "grass_block[snowy=false]"); c.murs(a0, 1, 0, a0+7, 1, 7, "oak_leaves[persistent=true,distance=7]"); [c.set(a, 1, b, pick("allium", "o:lavande", "allium", "o:lavande", "white_tulip", "pink_tulip")) for a in range(a0+1, a0+7) for b in range(1, 7)]; arbre(c, a0+4, 3, 1, "azalee")
    [(lampadaire(c.sub(a, 0, 3)), c.set(a, 3, 2, "air"), c.libre(a, 3, 2, "o:etendard_violet_bas[facing=north]")) for a in (9, 17)]
    y0 = int(H[I(390, 272)]); n = 2*(y-y0); montee(P(385, y0, 290-n, 0), 11, n, y-y0); PIED.append((390, 288-n, y0))
PIED = []
def collines():
    y = 118; p = P(390, y, 342, 0); s = rc < 56; T[s] = pid(G); manoir(p); interieur(p); W[p.rect(-26, 0, 26, 26)] = True; esplanade(y); lierre(P(352, y, 290), 1, 75, -8, 0, -1, dens=.45)
    rue(VC[:3], 6, ends=(None, None)); rue(VC[2:], 5); rue(VC4, 4); rue([(400, 214), (392, 240), PIED[0][:2]], 5, ends=(None, PIED[0][2])); rue(VC3, 4); rue([(442, 502), (446, 470), (400, 448)], 3, lampes=0)
    ru = lambda p: rurale(p, "o:chaume", pick("o:crepi_blanc", "o:crepi_blanc", "o:crepi_creme")); n = bord(VC[2:], 22, ru, 20, 17, (5, 14), 9, 200)+bord(VC4, 9, ru, 20, 17, (5, 14), 9, 200)+bord(VC[2:], 14, lambda p: chaumiere(p, 9, 8), 9, 8, (6, 9), 7)+bord(VC3, 2, ru, 20, 17, (5, 14), 9, 200); print("chaumieres", n)
    vie(180, 150, 620, 560, {puits: 5, bois_coupe: 14, ruches: 8, corde: 10, poulailler: 6, charrette: 9, banc: 10, rocher: 24, pique_nique: 6, cargaison: 6})
    x, z = 632, 424
    while H[I(x, z)] > 63 and x < 800: x += 1
    ponton(P(x-3, 65, z, 1), 36); voilier(P(x+20, 62, z+12, 1), 24, 1, "white_wool", "purple_wool"); g = I(x-16, z-14); phare(P(x-16, int(H[g]), z-14), 18, True); talus(P(x-20, int(H[g]), z-18), 9, 9, 8); print("cote est", x)
# ------------------------------------------------------------------ 7. routes, place du milieu, debarcadere
ROUTES = (([(-8, -8), (-90, -110), (-160, -250), (-245, -390), (-290, -432), (-333, -440)], 7), ([(8, -7), (110, -70), (220, -150), (320, -240), (385, -300), (410, -318)], 7), ([(-8, 8), (-70, 70), (-140, 130)], 6), ([(8, 8), (70, 60), (140, 130)], 6), ([(0, 14), (30, 150), (-20, 320), (12, 480), (0, 620), (4, 740)], 5))
def cadre(p, w, y0, h):
    """Les poteaux et le toit ; la face se lit du nord avant la rotation, la gauche du lecteur est du cote des x hauts."""
    for a, c in ((w, "gauche"), (-w, "droite")): p.box(a, y0, 0, a, y0+h-1, 0, f"o:panneau_poteau_{c}[facing=north]"); p.set(a, y0+h, 0, f"o:panneau_toit_{c}[facing=north]")
    p.box(1-w, y0+h, 0, w-1, y0+h, 0, "o:panneau_toit[facing=north]")
def panneau(p, noms):
    p.box(-3, 1, -1, 3, 6, 1, "air"); cadre(p, 2, 2, 3); [p.set(a, 1, 0, f"o:panneau_pied_{c}[facing=north]") for a, c in ((2, "gauche"), (-2, "droite"))]; p.box(-1, 1, 0, 1, 1, 0, "o:panneau_traverse[facing=north]")
    for l, n in enumerate(noms): [p.set(1-i, 4-l, 0, f"o:fleche_{n}{i}[facing=north]") for i in range(3)]
def routes():
    RT = ("dirt_path", "dirt_path", "coarse_dirt", "gravel"); m = np.hypot(X, Z) < 15; y = int(np.median(H[m])); m2 = np.hypot(X, Z); q = m2 < 40; H[q] = np.clip(H[q], y-np.maximum(0, m2[q]-15)*.7, y+np.maximum(0, m2[q]-15)*.7); W[q & (m2 < 30)] = True; T[q & (m2 < 30)] = pid(G); U[q & (m2 < 30) & (U == 0)] = pid("dirt"); T[m] = np.where((np.floor(m2[m]) % 4 == 0), pid("o:pave_clair"), pid("o:pave_gris")); H[m] = y; USED[m] = True; p = P(0, y, 0); fontaine(p, 4); [p.lampe(a, b, 1, 4) for a in (-10, 10) for b in (-10, 10)]
    # chaque panneau est lu de la place : g a gauche, d a droite, h tout droit, b derriere le lecteur
    panneau(P(0, y, -12, 2), ("marche_g", "port_d", "ponton_b")); panneau(P(12, y, 0, 3), ("port_g", "collines_d", "ponton_d")); panneau(P(-12, y, 0, 1), ("marche_d", "moulins_g", "ponton_g")); panneau(P(-6, y, 12, 0), ("ponton_h", "moulins_d", "collines_g"))
    rue([(-8, -8), (-90, -110), (-160, -250), (-245, -390), (-290, -432), (-333, -440)], 7, ends=(y, 84)); sol_zone(-340, -445, -326, -435, ("dirt_path", "o:pave_gris")); rue([(8, -7), (110, -70), (220, -150), (320, -240), (385, -300), (410, -318), (436, -318)], 7, ends=(y, 66), pente=.5)
    rue([(-8, 8), (-70, 70), VM[0]], 6, ends=(y, None)); rue([(8, 8), (70, 60), VC[0]], 6, ends=(y, None)); z = 700
    while H[I(4, z)] > 63: z += 1
    rue([(0, 14), (30, 150), (-20, 320), (12, 480), (0, 620), (4, z-6)], 5, ends=(y, 65)); ponton(P(6, 65, z-4, 2), 40, 5); barque(P(12, 62, z+14)); print("debarcadere", z)
    rue([(-400, 326), (-440, 220), (-400, 60), (-330, -120), (-250, -300), (-262, -405)], 5, lampes=30); rue([(400, -190), (330, -110), (380, 0), (470, 90), (560, 150), (562, 178)], 5, lampes=30, ends=(None, 64)); g = P(560, 63, 209, 0); pont_bois(g, 27, 5); W[g.rect(0, -27, 4, 1)] = True; rue([(562, 211), (556, 250), (532, 290)], 5, ends=(64, None))
# ------------------------------------------------------------------ 8. arbres et herbes dans les villes
def adoucir():
    """Partout ou l'on marche, une marche d'un bloc recoit une dalle ou un escalier : on ne doit jamais avoir a sauter."""
    dur = [pid(m) for m in ("o:pave_gris", "o:pave_clair", "stone_bricks", "andesite", "polished_andesite", "cobblestone", "mossy_cobblestone", "cracked_stone_bricks", "mossy_stone_bricks")]; mou = [pid(m) for m in ("dirt_path", "coarse_dirt", "gravel", "packed_mud")]; ch = np.isin(T, dur+mou) & W & ~MARCHES & (USED | (T == pid("dirt_path"))); n = 0
    k_ = np.clip(H-Y0+1, 0, NY-3)[..., None]; vide = (np.take_along_axis(V, k_, 2)[..., 0] <= 1) | np.isin(np.take_along_axis(V, k_, 2)[..., 0], [pid(m) for m in ("short_grass", "moss_carpet", "pink_petals[facing=north,flower_amount=2]", "pink_petals[facing=east,flower_amount=4]", "mud_brick_slab[type=bottom]")]); vide &= np.take_along_axis(V, k_+1, 2)[..., 0] <= 1
    for f, (dx, dz) in D4.items():
        haut = np.roll(H, (-dx, -dz), (0, 1)); bas = np.roll(H, (dx, dz), (0, 1)); route = np.roll(ch, (-dx, -dz), (0, 1)); m = ch & route & vide & (haut == H+1)
        for i, k in np.argwhere(m):
            y = int(H[i, k])+1-Y0
            if V[i, k, y] > 1 and "slab" not in PAL[V[i, k, y]] and "grass" not in PAL[V[i, k, y]] and "carpet" not in PAL[V[i, k, y]] and "petals" not in PAL[V[i, k, y]]: continue
            a = T[i, k] in dur; b = "stone_bricks" if a else "mud_bricks"; raide = H[i, k] > bas[i, k] or V[i+dx, k+dz, y+1] > 1; V[i, k, y] = pid((stem_(b)+"_stairs[facing=%s,half=bottom,shape=straight]" % f) if raide else stem_(b)+"_slab[type=bottom]"); n += 1
    print("marches adoucies", n)
stem_ = lambda b: {"stone_bricks": "stone_brick", "mud_bricks": "mud_brick"}[b]
def verdure():
    m = W & ~USED & (T == pid(G)); i, k = np.nonzero(m); print("herbe", len(i)); vide = lambda g, h: V[g][h+1-Y0:h+12-Y0].max() <= 1
    for j in R.permutation(len(i))[:16000]:
        g = (i[j], k[j]); h = int(H[g]); x, z = g[0]+X0, g[1]+Z0
        if h < 65 or -660 < x < -340 and -590 < z < -290 or USED[g[0]-4:g[0]+5, g[1]-4:g[1]+5].any() or not vide(g, h) or np.ptp(H[g[0]-1:g[0]+2, g[1]-1:g[1]+2]) > 2: continue
        if R.random() < (.28 if x < 0 and z > 100 else .2 if z > 0 else .5): arbre(P(x, h, z), 0, 0, 1, pick("oak", "oak", "birch") if x < 100 else pick("oak", "pomme", "oak")) if x > -330 or z > 0 else cypres(P(x, h, z), 0, 0, 1, int(R.integers(7, 12))); USED[g[0]-2:g[0]+3, g[1]-2:g[1]+3] = True
    n1 = noise(X/17, Z/17, 71); fl = ["allium", "poppy", "pink_tulip", "oxeye_daisy", "allium", "dandelion", "cornflower", "azure_bluet", "red_tulip", "lilac", "allium", "peony", "o:lavande"]; r2 = R.random((N, N)); h = H[i, k]-Y0+1; ok = (V[i, k, h] == 0) & (V[i, k, h-1] == 0) & (H[i, k] > 63); f = n1[i, k] > .12; s = r2[i, k]; bl = np.zeros(len(i), np.uint16); g = s < np.where(f, .42, .28); bl[g] = pid("short_grass"); g2 = f & (s > .74); t = ((np.floor(X[i, k]/5)*7+np.floor(Z[i, k]/5)*13) % len(fl)).astype(int); bl[g2] = np.array([pid(q+"[half=lower]" if q in ("lilac", "peony") else q) for q in fl])[t[g2]]; bl[(s > .55) & (s < .57)] = pid("fern"); q = ok & (bl > 0); V[i[q], k[q], h[q]] = bl[q]
    for n in ("lilac", "peony"): d = q & (bl == pid(n+"[half=lower]")); V[i[d], k[d], h[d]+1] = pid(n+"[half=upper]")
if __name__ == "__main__":
    commerce(); [medaillon(x, -440, 4) for x in (-436, -412, -388)]; [medaillon(x, z, 5) for x in (-528, -470) for z in (-440,)]; CV = (-645, -575, -355, -305); CP = (340, -490, 704, -190)
    devantures(CV, VILLE); cordes(CV); trottoirs(-640, -570, -360, -310, 84, .16); betes(-630, -560, -370, -320, 84, "cat", 9); port(); devantures(CP, PORT); cordes(CP); terrasses_port(); trottoirs(395, -484, 704, -297, 66, .16); [trottoirs(340, -484, 704, -190, 66+6*i, .16) for i in (1, 2, 3, 4)]; [betes(436, -322, 652, -300, 66, "cat", 6), betes(400, -300, 700, -200, 72, "cat", 3), betes(400, -300, 700, -200, 72, "chicken", 6)]
    paves(-640, -570, -360, -310); paves(340, -486, 704, -190); collines(); moulins(); routes(); print("bords de chemin", sum(chemin(q, w, trace) for q, w in ((VM, 5), (VMO, 4), (VMS, 5), (VMP, 4), (VME, 4), (VMQ, 4), (VC[:3], 6), (VC[2:], 5), (VC4, 4), (VC2, 5), (VC3, 4)))+sum(chemin(q, w, trace, .5) for q, w in ROUTES)); adoucir(); champs_moulins(); champs_collines(); verdure(); lierres(); T[~W & (V.max(2) <= 0)] = 0; T[W & (T == 0)] = pid(G); U[(T > 0) & (U == 0)] = pid("dirt"); import interieurs, json as js; print(interieurs.STATS); js.dump(interieurs.VUES, open("/tmp/ile/vues.json", "w")); finir(); verifier()
    if "--vues" not in sys.argv: d = np.where(T > 0, H+.9, F); ecrire("src/main/resources/onepiece_ile0.bin.gz", d)
    from PIL import Image
    if "--vues" in sys.argv:
        import json; q = json.loads(sys.argv[sys.argv.index("--vues")+1])
        for n, (cam, to, *o) in q.items(): vue(f"/tmp/ile/{n}.png", cam, to, *(o or (1400, 700, 65)))
