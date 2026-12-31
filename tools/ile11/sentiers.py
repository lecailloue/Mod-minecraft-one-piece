"""Les sentiers d'Elyshimasi : un reseau de chemins de terre qui part de la cite et relie chaque coin de l'ile.
Le trace est cherche une fois sur l'ile entiere (le moins de pente possible) et garde dans sentiers.json ; ici on creuse : pente douce, demi-marches, pierres, lanternes, passerelles."""
import json, os
from flore import *
FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sentiers.json")
# les lieux a relier, dans l'ordre : chacun rejoint le reseau deja trace
LIEUX = [("cite", 474, 14), ("bambous", 218, 88), ("cerisiers", 205, 372), ("pepiniere", 184, 408), ("prairie", -120, 330), ("oliviers", -430, 60), ("lac", -292, -176), ("plage sud", 352, 520), ("plage ouest", -266, 512), ("grande chute", 40, -232), ("crique", -655, 92), ("bosquet est", 560, 190), ("foret haute", 330, -40), ("lande nord", 470, -330), ("cap nord", -270, -500), ("plage du torrent", 90, 590)]
R3 = np.random.default_rng(1104)
SOUS = np.zeros((N, N), np.float32)   # sous une grande terrasse, la hauteur du sol d'origine : le sentier y passe en galerie
def cherche_reseau():
    import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra
    g = 4; n = N//g; h = H[g//2::g, g//2::g].astype(float); s = S[g//2::g, g//2::g]; eau = nd.maximum_filter(WL, 5)[g//2::g, g//2::g] > 0; pris = nd.maximum_filter(USED, 5)[g//2::g, g//2::g]; ru = nd.maximum_filter(np.abs(H-nd.uniform_filter(H.astype(np.float32), 5)), 5)[g//2::g, g//2::g]
    lieu = 1+.5*np.clip(ru-1, 0, 8)+7*eau+30*(s < 5)+1e5*(s < 1)+400*pris; fait = np.zeros((n, n), bool); idx = np.arange(n*n).reshape(n, n); routes = []; net = [(int((LIEUX[0][1]-X0)/g), int((LIEUX[0][2]-Z0)/g))]
    for nom, x, z in LIEUX[1:]:
        I_, J_, C_ = [], [], []; c = lieu*np.where(fait, .30, 1)
        for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
            u = idx[:n-a, max(0, -b):n-max(0, b)]; v = idx[a:, max(0, b):n+min(0, b)] if b >= 0 else idx[a:, :n+b]; l = np.hypot(a, b); p = np.abs(h.ravel()[u]-h.ravel()[v])/(l*g); w = l*(1+14*p*p+60*np.clip(p-.55, 0, 9)**2)*(c.ravel()[u]+c.ravel()[v])/2; I_.append(u.ravel()); J_.append(v.ravel()); C_.append(w.ravel())
        G = sp.coo_matrix((np.concatenate(C_), (np.concatenate(I_), np.concatenate(J_))), (n*n, n*n)).tocsr(); d = (int((x-X0)/g), int((z-Z0)/g)); D, pred = dijkstra(G, directed=False, indices=idx[d], return_predecessors=True)
        a = min(net, key=lambda q: D[idx[q]]); chemin = [a]; k = idx[a]
        while k != idx[d]: k = pred[k]; chemin.append((int(k//n), int(k % n)))
        net += chemin; [fait.__setitem__(q, True) for q in chemin]; P_ = np.array(chemin, float)*g+g/2+(X0, Z0); m = 2.2; q = np.pad(P_, ((6, 6), (0, 0)), "edge"); P_ = np.stack([nd.gaussian_filter1d(q[:, i], m) for i in range(2)], 1)[6:-6]; P_[0] = np.array(chemin[0])*g+g/2+(X0, Z0); P_[-1] = (x, z); routes.append([nom, [[round(float(a), 1), round(float(b), 1)] for a, b in P_]]); print("  sentier", nom, len(chemin)*g, "blocs")
    json.dump(routes, open(FICHIER, "w"), separators=(",", ":"))
def galerie(i, j, d, haut):
    """Le sentier passe sous une terrasse : une voute de vieux marbre, des torches au bord."""
    from ruines import dal, usee, MA; m = (SOUS[i, j] > 0) & (d < 2.75); torche = pid("o:torche_eteinte[facing=north,lit=true]"); n_ = 0
    for x, z, e, h in zip(i[m], j[m], d[m], haut[m]):
        L = np.rint(h*2)/2; n = int(np.floor(L))-1; demi = L % 1 > 0; c = V[x, z]; sous = H[x, z] > SOUS[x, z]+6; ht = 8 if not sous else 6 if e < 1.2 else 5 if e < 2.1 else 4; c[n+1-Y0:n+1+ht-Y0] = 1 if sous else 0
        if not sous: H[x, z] = n; DEMI[x, z] = demi; T[x, z] = pid(usee(x, z)); continue
        c[n-Y0] = pid("o:roche_dallee") if e < 1.7 and (x*7+z*3) % 5 else pid(usee(x, z)); c[n-1-Y0] = pid(MA) if c[n-1-Y0] == 1 else c[n-1-Y0]
        if demi: c[n+1-Y0] = pid(dal(MA))
        elif e > 2.0 and (x*3+z*5) % 6 == 0: c[n+1-Y0] = torche; n_ += 1
    print("  galerie", int(m.sum()), "cases,", n_, "torches")
def creuse_sentier(P_, large=1.7, nippon=False):
    from scipy.spatial import cKDTree
    P_ = np.array(P_); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; t = np.arange(0, l[-1], .5); C = np.stack([np.interp(t, l, P_[:, i]) for i in range(2)], 1); C += np.stack([noise(C[:, 0]/13, C[:, 1]/13, 1700), noise(C[:, 0]/13, C[:, 1]/13, 1701)], 1)*1.5*np.clip(np.minimum(t, t[-1]-t)/12, 0, 1)[:, None]
    ii, kk = np.rint(C[:, 0]).astype(int)-X0, np.rint(C[:, 1]).astype(int)-Z0; d_ = (ii > 9) & (kk > 9) & (ii < N-9) & (kk < N-9)
    if d_.sum() < 4: return
    a, b = np.clip(ii, 0, N-1), np.clip(kk, 0, N-1); sous = SOUS[a, b] > 0; haut = np.where(sous, SOUS[a, b]+1, H[a, b]+1+.5*DEMI[a, b]); w = nd.maximum_filter(WL, 3)[a, b]; haut = nd.gaussian_filter1d(haut, 5, mode="nearest"); mouille = nd.maximum_filter1d((w > 0).astype(int), 9) > 0; niveau = np.where(w > 0, w+1.5, 0); niveau = nd.maximum_filter1d(niveau, 9); haut = np.where(mouille, np.maximum(haut, niveau), haut)
    hu, hl = haut.copy(), haut.copy(); p = .21   # au plus un demi-bloc par bloc et quelque
    for q in range(1, len(t)): hu[q] = max(hu[q], hu[q-1]-p); hl[q] = min(hl[q], hl[q-1]+p)
    for q in range(len(t)-2, -1, -1): hu[q] = max(hu[q], hu[q+1]-p); hl[q] = min(hl[q], hl[q+1]+p)
    haut = np.where(mouille, hu, (hu+hl)/2); pris = USED[a, b] & (H[a, b] >= 63) & ~sous; fixe = np.where(pris, H[a, b]+1+.5*DEMI[a, b], 0.)   # la ou le sentier touche une rue ou une place, il en prend la hauteur
    if pris.any():
        lo, hi = np.where(pris, fixe, -1e3), np.where(pris, fixe, 1e3)
        for q in range(1, len(t)): lo[q] = max(lo[q], lo[q-1]-p); hi[q] = min(hi[q], hi[q-1]+p)
        for q in range(len(t)-2, -1, -1): lo[q] = max(lo[q], lo[q+1]-p); hi[q] = min(hi[q], hi[q+1]+p)
        haut = np.clip(haut, np.minimum(lo, hi), np.maximum(lo, hi))
    k = cKDTree(C); s = np.zeros((N, N), bool); [s.__setitem__((slice(max(0, x-8), x+9), slice(max(0, z-8), z+9)), True) for x, z in zip(a[d_][::6], b[d_][::6])]; i, j = np.nonzero(s); d, q = k.query(np.stack([i+X0, j+Z0], 1)); w_ = large*(1+.26*noise((i+X0)/5, (j+Z0)/5, 1702)); m = d < w_+4.5; i, j, d, q, w_ = i[m], j[m], d[m], q[m], w_[m]
    libre = ~USED[i, j] & (WL[i, j] == 0) & ~plats_[i, j] & ~nd.maximum_filter(lit_, 3)[i, j]; f = np.clip((d-w_)/4., 0, 1); cur = H[i, j]+1+.5*DEMI[i, j]; but = haut[q]*(1-f)+cur*f; L = np.rint(but*2)/2; m = libre & (H[i, j] > 60); x, z = i[m], j[m]; ni = np.floor(L[m]).astype(int)-1; vieux = H[x, z].copy(); H[x, z] = ni; DEMI[x, z] = L[m]%1 > 0
    for x_, z_, n_, v_, dans in zip(x, z, ni, vieux, d[m] < w_[m]+1.2):
        c = V[x_, z_]
        if v_ > n_: c[n_+1-Y0:v_+1-Y0] = 0
        if dans: c[n_+1-Y0:n_+6-Y0] = 0
    if (SOUS[i, j] > 0).any(): galerie(i, j, d, haut[q])
    dans = libre & (d < w_); x, z = i[dans], j[dans]; tons = [pid(n) for n in ("o:terre_brune", "o:gravier_ely", "o:terre_brune", "o:terre_seche", "o:gravier_ely")]; v = np.clip((.5+.6*noise((x+X0)/3.6, (z+Z0)/3.6, 1703)+.25*(R3.random(len(x))-.5))*5, 0, 4).astype(int); T[x, z] = np.array(tons)[v]; u = R3.random(len(x)) < (.20 if nippon else .06); T[x[u], z[u]] = pid("o:roche_dallee"); USED[x, z] = True; SENTIER[x, z] = True
    m = (d < w_+1.4) & (WL[i, j] == 0); ABORDS[i[m], j[m]] = True
    m = (WL[i, j] > 0) & (d < large+.4); V[i[m], j[m], WL[i[m], j[m]]+1-Y0] = np.where(d[m] > large-.5, pid("dark_oak_slab[type=bottom]"), pid("spruce_slab[type=bottom]")); USED[i[m], j[m]] = True
    # des lanternes de pierre, tantot d'un cote, tantot de l'autre ; un banc de temps en temps
    for r_, u in enumerate(range(24, len(t)-20, 58)):
        e = C[min(u+2, len(C)-1)]-C[u-2]; e /= max(1e-6, np.hypot(*e)); c = 1 if r_ % 2 else -1; x, z = np.rint(C[u]+np.array((-e[1], e[0]))*c*(large+1.6)).astype(int); a_, b_ = x-X0, z-Z0
        if not (4 < a_ < N-4 and 4 < b_ < N-4) or USED[a_, b_] or WL[a_-1:a_+2, b_-1:b_+2].any() or V[a_, b_, H[a_, b_]+1-Y0] > 1: continue
        v = (e[1]*c, -e[0]*c); f = ("east" if v[0] > 0 else "west") if abs(v[0]) > abs(v[1]) else ("south" if v[1] > 0 else "north"); y = int(H[a_, b_]); DEMI[a_, b_] = False; USED[a_, b_] = True; T[a_, b_] = pid("o:roche_dallee")
        if r_ % 5 == 4: V[a_, b_, y+1-Y0] = pid(f"o:banc_dos[facing={f}]")
        else: V[a_, b_, y+1-Y0] = pid(f"o:lanterne_pierre[facing={f}]"); V[a_, b_, y+2-Y0] = pid(f"o:lanterne_pierre_haut[facing={f}]")
SENTIER, ABORDS = np.zeros((N, N), bool), np.zeros((N, N), bool)
def sentiers():
    if N > 1000 and (os.environ.get("ILE_SENTIERS") or not os.path.exists(FICHIER)): cherche_reseau()
    if os.path.exists(FICHIER): [creuse_sentier(p, 1.9 if n in ("bambous", "cerisiers", "pepiniere") else 1.6, n in ("bambous", "cerisiers", "pepiniere", "foret haute", "lac")) for n, p in json.load(open(FICHIER))]
    print("  sentiers", int(SENTIER.sum()), "cases")
