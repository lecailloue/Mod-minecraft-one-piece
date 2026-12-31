"""Les ruines cachees d'Elyshimasi, a l'ecart des sentiers : le temple oublie et son cerisier geant, le temple de la falaise au-dessus de la grande chute,
le temple englouti dans une crique du sud-est, le dieu endormi dans l'oliveraie. Les pieces sont taillees en cubes (tools/vege/temples.py, colosse.py) ;
un vieux dallage mange par l'herbe part du sentier le plus proche : rien d'autre ne les annonce."""
import re
from plages import *
from hameaux import TRACES
RR = np.random.default_rng(2212); MA, MM = "o:pierre_temple", "o:pierre_temple_moussue"; LIEUX_R = {}
def rui(nom, x, y, z, t=0, force=True):
    """Pose une piece de temple (tools/vege/temples.py), son pied dans la case (x, y, z), apres t quarts de tour (x+ vers z+, z+ vers x-).
    Dans la terre, rien ; dans la mer, le morceau se remplit d'eau ; la pierre passe devant le lierre des pieces voisines."""
    from arbres_poses import MODELES; mo = MODELES["rui_"+nom]; c = mo.cases.copy(); t %= 4
    for _ in range(t): c = np.stack([-c[:, 2], c[:, 1], c[:, 0]], 1)
    i, k, h = c[:, 0]+x-X0, c[:, 2]+z-Z0, c[:, 1]+y
    if i.min() < 2 or k.min() < 2 or i.max() > N-3 or k.max() > N-3: return False
    for n in np.flatnonzero(h > H[i, k]):
        a, b, j = i[n], k[n], h[n]-Y0; v = int(V[a, b, j]); lisse_ = v in (0, 1, 2) or bool(re.search("arbre_(?!dieu)|branche_|lierre|mousse|sol_|herbe|fleur|petale", PAL[v])) and "rui_" not in PAL[v]
        if lisse_ or mo.dur[n] and not DURS.get((a, b, j)): V[a, b, j] = pid(mo.etat(int(n), t)[:-1]+(",waterlogged=true]" if h[n] <= 62 and H[a, b] < 62 and WL[a, b] == 0 else "]")); DURS[a, b, j] = bool(mo.dur[n])
        if h[n] <= H[a, b]+1 and mo.dur[n]: USED[a, b] = True
    return True
DURS = {}
def rl(p, nom, a, b, y=1, t=0): x, z = p.at(a, b); return rui(nom, x, p.y+y, z, t+p.r)
def au_sol(nom, x, z, t=0): i, k = I(x, z); return rui(nom, x, int(H[i, k])+1, z, t)
def creuse(x, z, y):
    """La case du sol cede la place a une piece qui affleure (les frises au sol)."""
    i, k = I(x, z); H[i, k] = y-1; T[i, k] = U[i, k] = pid(MA); DEMI[i, k] = False; V[i, k, y-Y0:y+8-Y0] = 0; USED[i, k] = NUL[i, k] = True
def tapis_grec(x0, z0, n, y):
    """Un carre de frise au sol, de n x n cases (n pair), le coin nord-ouest en (x0, z0) ; il manque des morceaux."""
    L = [("sol_coin", a, b, 0) for a in (0, n-2) for b in (0, n-2)]+[("sol_frise", a, b, t) for q in range(2, n-2, 2) for a, b, t in ((q, 0, 0), (q, n-2, 2), (0, q, 3), (n-2, q, 1))]
    for nom, a, b, t in L:
        if RR.random() < .10: continue
        [creuse(x0+a+u, z0+b+w, y) for u in (0, 1) for w in (0, 1)]; dx, dz = ((0, 0), (1, 0), (1, 1), (0, 1))[t]; rui(nom, x0+a+dx, y, z0+b+dz, t)
def fleurir(x, z, r, seuil=.10, pres=5.5, part=.60, FL=("o:lavande_ely", "o:campanules", "o:fougere_ely", "o:azalee_ely", "o:petite_fougere", "o:lys_ely", "o:marguerites_ely", "o:fougere_ely", "o:azalee_pale")):
    """Des touffes de fleurs et de fougeres serrees contre la pierre."""
    s = (slice(max(3, x-r-X0), x+r+1-X0), slice(max(3, z-r-Z0), z+r+1-Z0)); u = USED[s]
    if not u.any(): return
    pris = nd.distance_transform_edt(~u); to = noise(X[s]/3.4, Z[s]/3.4, 2212)
    for i, k in zip(*np.nonzero(~u & (WL[s] == 0) & (H[s] > 62) & ~DEMI[s] & (pris < pres) & (to > seuil) & (np.hypot(X[s]-x, Z[s]-z) < r))):
        y = int(H[s][i, k])+1-Y0
        if V[s][i, k, y] <= 1 and V[s][i, k, y+1] <= 1 and rnd[s][i, k] < part: V[s][i, k, y] = pid(FL[int((to[i, k]*9+rnd[s][i, k]*3) % len(FL))])
def massif(x0, z0, x1, z1, y, trou=.62, haut=8):
    """Une terrasse pleine : son dessus a la hauteur y ; ses flancs en pierre du temple sur « haut » blocs, puis la roche de la falaise, avec des contreforts et un pied d'eboulis : aucun mur nu ni droit."""
    ROC = [pid(o) for o in ("o:falaise_claire", "o:falaise_claire", "o:falaise_grise", "o:falaise_moussue")]
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            i, k = I(x, z); g = int(H[i, k]); dalle_(x, z, y, trou)
            if x in (x0, x1) or z in (z0, z1):
                l = y-haut+int(round(2.4*float(noise(np.array((x+z)/5.), np.array(y/7.), 2230))))
                for j in range(min(g-3, y), y): V[i, k, j-Y0] = pid(MM if rnd[i, k]*(j % 5+3) % 1 < .14 else MA) if j >= l else ROC[int(rnd[i, k]*97+(j//2)*31+x//2*7) % 4]
    for x in range(x0-3, x1+4):   # le pied : des blocs de roche en gradins, plus epais en bas ; des contreforts de pierre taillee tous les sept blocs
        for z in range(z0, z1+4):
            e = max(x0-x, x-x1, z-z1)
            if e < 1: continue
            i, k = I(x, z)
            if USED[i, k] or WL[i, k] > 0 and e > 1: continue
            g = int(H[i, k]); u = x if z > z1 else z; pile = e == 1 and (u-(x0 if z > z1 else z0)) % 7 in (3, 4); t = y-haut-1-4.5*(e-1)+4.5*float(noise(np.array(x/2.6), np.array(z/2.6), 2231)); t = int(max(t, y-3) if pile else t)
            if t <= g+1: continue
            V[i, k, max(0, g-Y0):t-Y0] = [ROC[int(rnd[i, k]*97+(j//2)*31+x//2*7) % 4] if j < y-haut else pid(MA) for j in range(max(g, Y0), t)]; H[i, k] = t; T[i, k] = pid(MA) if pile else pid("o:mousse_sol") if rnd[i, k] < .5 else ROC[3]; U[i, k] = ROC[0]; DEMI[i, k] = False; WL[i, k] = 0
def rampe(pts, w=2.2):
    """Un chemin de vieilles dalles qui monte par demi-marches le long de points (x, z, y)."""
    Q = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]; t = np.arange(0, l[-1]+.01, .4); C = np.stack([np.interp(t, l, Q[:, i]) for i in range(3)], 1); vu = {}
    for x, z, y in C:
        for a in range(int(x-w-1), int(x+w+2)):
            for b in range(int(z-w-1), int(z+w+2)): d = np.hypot(a-x, b-z); d < w+.35*(rnd[I(a, b)]*2-1) and d < vu.get((a, b), (9, 0))[0] and vu.__setitem__((a, b), (d, y))
    for (a, b), (d, y) in vu.items():
        i, k = I(a, b); h = np.floor(y*2)/2; g = int(np.floor(h)); demi = h % 1 > 0
        if USED[i, k] and "eau" in PAL[T[i, k]]: continue
        [V.__setitem__((i, k, j-Y0), pid(MA)) for j in range(min(int(H[i, k]), g), g)]; dalle_(a, b, g, .75); demi and USED[i, k] and V.__setitem__((i, k, g+1-Y0), pid(dal(usee(i, k)))); USED[i, k] = True
def dedans_(x, z, m): return X0+m < x < X0+N-m and Z0+m < z < Z0+N-m
def approche(x, z):
    """Le point de sentier le plus proche, et le cote du monde d'ou l'on arrive (0 nord, 1 est, 2 sud, 3 ouest)."""
    Q = np.concatenate([np.stack([np.interp(np.linspace(0, 1, 40*len(L)), np.linspace(0, 1, len(L)), np.array(L)[:, i]) for i in (0, 1)], 1) for L in TRACES.values()]); q = Q[np.argmin(np.hypot(Q[:, 0]-x, Q[:, 1]-z))]; a, b = q[0]-x, q[1]-z; return q, (1 if a > 0 else 3) if abs(a) > abs(b) else (2 if b > 0 else 0)
def terre_plein(x, z, rx, rz, y, bord=9):
    """Une clairiere presque plate autour de (x, z), a la hauteur y ; le terrain la rejoint en pente douce, son bord n'est jamais droit."""
    m = int(max(rx, rz)+bord+4); s = (slice(x-m-X0, x+m+1-X0), slice(z-m-Z0, z+m+1-Z0)); e = np.maximum(np.abs(X[s]-x)/rx, np.abs(Z[s]-z)/rz)*.55+np.hypot((X[s]-x)/rx, (Z[s]-z)/rz)*.45; d = (e-1)*min(rx, rz)+1.6*noise(X[s]/9, Z[s]/9, 2200); lib = ~USED[s] & (WL[s] == 0); h = H[s].copy(); g = lib & (d < bord)
    but = y+.8*noise(X[s]/11, Z[s]/11, 2201)*(d > 1); f = smooth(np.clip(d/bord, 0, 1)); n = np.rint(np.where(d <= 0, y, but*(1-f)+h*f)).astype(np.int16); H[s] = np.where(g, n, h); DEMI[s] &= ~g; NUL[s] |= lib & (d < 2.5)
    for i, k in zip(*np.nonzero(g & (n < h))): V[s][i, k, n[i, k]+1-Y0:h[i, k]+1-Y0] = 0
    q = g & (d < 3) & np.isin(T[s], [pid(o) for o in ("o:falaise_claire", "o:falaise_grise", "o:falaise_moussue")]); T[s][q] = pid("o:gazon_frais"); U[s][q] = pid("o:terre_profonde")
def usee(i, k, seuil=0.): return MM if noise(X[i, k]/5, Z[i, k]/5, 2202)+.5*(rnd[i, k]-.5) > .18-seuil else MA
def dalle_(x, z, y, trou=.62):
    """Une case de sol : vieux marbre, marbre moussu, ou l'herbe qui a perce."""
    i, k = I(x, z); n = noise(x/4.2, z/4.2, 2203)+.35*(rnd[i, k]-.5); V[i, k, y+1-Y0:y+9-Y0] = 0; H[i, k] = y; DEMI[i, k] = False; U[i, k] = pid(MA); WL[i, k] = 0
    if n > trou: T[i, k] = pid("o:gazon_frais" if n > trou+.12 else "o:mousse_sol"); USED[i, k] = False; NUL[i, k] = True
    else: T[i, k] = pid(usee(i, k)); USED[i, k] = True
def crepis(p, a0, b0, a1, b1, n=3):
    """Le soubassement : n marches tout autour, ebrechees ; le dessus est a la hauteur de p."""
    for a in range(a0-n, a1+n+1):
        for b in range(b0-n, b1+n+1):
            d = max(a0-a, a-a1, b0-b, b-b1, 0); x, z = p.at(a, b); i, k = I(x, z)
            if d == 0: dalle_(x, z, p.y); continue
            y = p.y-d; V[i, k, y+1-Y0:p.y+9-Y0] = 0; H[i, k] = y; DEMI[i, k] = False; T[i, k] = pid(usee(i, k)); U[i, k] = pid(MA); WL[i, k] = 0; u = RR.random(); USED[i, k] = True; NUL[i, k] = True
            da, db = max(a0-a, a-a1), max(b0-b, b-b1); f = ("east" if a < a0 else "west") if da >= db else ("south" if b < b0 else "north")
            if da == db: f = "south" if b < b0 else "north"
            ang = da == db
            if u < .90 or ang: p.set(a, 1-d, b, esc(usee(i, k, .1), f))
            elif u < .96: p.set(a, 1-d, b, dal(usee(i, k)))
            else: T[i, k] = pid("o:mousse_sol"); USED[i, k] = False
def pan(p, cases, hmin, hmax, g, trous=()):
    """Un mur ecroule : la crete monte et descend par blocs, demi-blocs et marches ; du lierre des deux cotes."""
    h = (hmin+hmax)/2; L = []
    for j in range(len(cases)): h = np.clip(h+RR.choice((-1.5, -1, -.5, 0, 0, .5, 1, 1.5)), hmin, hmax); L.append(h)
    for (a, b), h in zip(cases, L):
        if (a, b) in trous: continue
        x, z = p.at(a, b); i, k = I(x, z); e = int(h)
        for y in range(1, e+1): p.set(a, y, b, MM if y <= 1 and RR.random() < .7 or y == e and RR.random() < .5 or RR.random() < .16 else MA)
        if h-e >= .5: p.set(a, e+1, b, dal(usee(i, k, .2)) if RR.random() < .6 else esc(usee(i, k, .2), ("north", "south", "east", "west")[int(RR.integers(4))]))
        elif e and RR.random() < .4: p.set(a, e+1, b, ("o:sol_mousse", "o:tapis_mousse")[int(RR.integers(2))])
        USED[i, k] = True
    for (a, b), h in zip(cases, L):
        for f, (dx, dz) in D4.items():
            if (a, b) not in trous and RR.random() < .34:
                for y in range(int(h), max(0, int(h)-int(RR.integers(1, 5))), -1): p.get(a, y, b) > 1 and p.libre(a+dx, y, b+dz, N_("lierre_ely" if RR.random() < .75 else "mousse_mur", {"north": "north", "south": "south", "east": "east", "west": "west"}[f]))
def gravats(x, z, r, n):
    """Des pierres tombees : dalles, marches et blocs du monument, epars dans l'herbe."""
    for _ in range(n*3):
        a, q = RR.random()*6.28, r*RR.random()**.6; i, k = I(int(round(x+q*np.cos(a))), int(round(z+q*np.sin(a))))
        if n <= 0: break
        y = int(H[i, k])+1-Y0
        if WL[i, k] or DEMI[i, k] or V[i, k, y] > 1 or V[i, k, y+1] > 1: continue
        m = MM if RR.random() < .5 else MA; u = RR.random(); V[i, k, y] = pid(dal(m) if u < .5 else esc(m, FACES[int(RR.integers(4))]) if u < .78 else m); USED[i, k] = True; n -= 1
def dallage(x, z, q, g):
    """Le vieux chemin : du sentier a la ruine, des dalles disjointes que l'herbe recouvre."""
    A, B = np.array(q, float), np.array((x, z), float); L = np.hypot(*(B-A)); u = (B-A)/L; v = np.array((-u[1], u[0]))
    for t in np.arange(2, L, 1.):
        c = A+u*t+v*(2.6*np.sin(t/9.+g)+1.2*np.sin(t/4.1))*min(1, min(t, L-t)/8); fort = .30+.45*float(noise(np.array(t/6.), np.array(g*3.1), 2204)); 
        for e in (-1, 0, 1):
            i, k = I(*[int(round(w)) for w in c+v*e])
            if RR.random() > fort or USED[i, k] or WL[i, k] or V[i, k, H[i, k]+1-Y0] > 1: continue
            T[i, k] = pid(usee(i, k, .25)); DEMI[i, k] = False; USED[i, k] = RR.random() < .75
        if int(t) % 17 == 9 and t < L-14:   # une pierre taillee au bord, de loin en loin
            w = c+v*(3 if int(t) % 2 else -3); i, k = I(int(w[0]), int(w[1])); s = (slice(i-1, i+2), slice(k-1, k+2))
            if not USED[s].any() and not WL[s].any() and np.ptp(H[s]) == 0 and not DEMI[s].any(): au_sol(("souche", "tambour", "tas_c")[int(t)//17 % 3], int(w[0]), int(w[1]), int(t) % 4)
# ------------------------------------------------------------------ 1. le temple oublie, sous les cerisiers
def temple_oublie(x=326, z=-205):
    """La facade au fronton brise a gauche, la colonnade qui file a droite, un cerisier geant au milieu : ses racines ont souleve le dallage. La facade regarde le sud."""
    q, r = approche(x, z)[0], 2; g = int(np.median(H[x-12-X0:x+13-X0, z-12-Z0:z+13-Z0])); rx, rz = (20, 28) if r % 2 == 0 else (28, 20); terre_plein(x, z, rx, rz, g); o = P(0, 0, 0, r).at(12, 16); p = P(x-o[0], g+2, z-o[1], r); crepis(p, 0, 0, 24, 36, 2)
    x_, z_ = p.at(12, 20); s = (slice(x_-9-X0, x_+10-X0), slice(z_-9-Z0, z_+10-Z0)); d = np.hypot(X[s]-x_, Z[s]-z_)+1.6*noise(X[s]/4, Z[s]/4, 2213); m = d < 7.5; T[s][m] = np.where(d[m] < 5, pid("o:herbe_petales"), pid("o:mousse_sol")); USED[s][m] = False   # la terre a repris le coeur du temple
    m = d < 4.2; H[s][m] = p.y+1; V[s][..., p.y+1-Y0][m] = 0; U[s][m] = pid("o:terre_profonde"); arbre_ici("cer_geant", x_, z_, p.y+2)
    # la facade : t = 2, la piece file vers la droite de celui qui arrive
    for a, n in ((22, "debout_lierre2"), (18, "debout_a"), (14, "debout_b"), (10, "debout_lierre"), (6, "basse"), (2, "rompue_lierre")): rl(p, n, a, 2, 1, 2 if n != "debout_lierre2" else 1)
    rl(p, "angle", 22, 2, 10, 1); rl(p, "poutre_a", 18, 2, 10, 2); rl(p, "poutre_c", 14, 2, 10, 2); rl(p, "poutre_bout", 10, 2, 10, 2); rl(p, "fronton", 22, 2, 13, 2)
    for b, n in ((6, "debout_a"), (10, "debout_b"), (14, "rompue"), (18, "basse"), (22, "souche"), (26, "rompue_lierre"), (30, "basse"), (34, "souche")): rl(p, n, 22, b, 1, b//4)
    rl(p, "poutre_b", 22, 6, 10, 1); rl(p, "poutre_bout", 22, 10, 10, 1)
    for b, n in ((6, "souche"), (10, "debout_b"), (14, "debout_lierre"), (18, "debout_a"), (22, "debout_lierre2"), (26, "debout_a"), (30, "rompue"), (34, "basse")): rl(p, n, 2, b, 1, (b//4+1) % 4 if "lierre" not in n else 0 if n == "debout_lierre" else 3)
    rl(p, "poutre_debut", 2, 10, 10, 1); rl(p, "poutre_c", 2, 14, 10, 1); rl(p, "poutre_b", 2, 18, 10, 1); rl(p, "poutre_bout", 2, 22, 10, 1); rl(p, "poutre_bout", 2, 26, 10, 1)
    for a, n in ((18, "debout_b"), (14, "debout_a"), (10, "debout_b"), (6, "souche")): rl(p, n, a, 34, 1, a//4)
    rl(p, "poutre_a", 18, 34, 10, 2); rl(p, "poutre_bout", 14, 34, 10, 2)
    # ce qui est tombe, devant et dedans
    for a, b, n, t in ((31, -6, "tombee_a", 2), (-1, -9, "tombee_a", 1), (31, 6, "tambour", 1), (-7, 12, "tombee_b", 1), (30, 28, "tombee_b", 3), (17, 8, "tombee_b", 2)):
        X_, Z_ = p.at(a, b); i, k = I(X_, Z_); h = int(np.median(H[i-1:i+2, k-1:k+2])); H[i-1:i+2, k-1:k+2] = np.minimum(H[i-1:i+2, k-1:k+2], h); DEMI[i-1:i+2, k-1:k+2] = False; rui(n, X_, h+1, Z_, t+r)
    for a, b, n, t in ((20, -5, "tas_c", 1), (4, -5, "tas_a", 0), (27, -10, "tas_b", 0), (6, 4, "tas_d", 2), (18, 5, "tas_c", 0), (8, 28, "tas_a", 1), (29, 16, "tas_a", 3), (-6, 1, "tas_c", 0), (-6, 24, "tas_d", 0), (13, 41, "tas_a", 2), (16, 13, "tas_b", 1), (9, -13, "tas_b", 3)): au_sol(n, *p.at(a, b), t)
    # l'allee : deux tapis de frise grecque que l'herbe disjoint
    xs, zs = zip(p.at(8, -14), p.at(15, -7)); tapis_grec(min(xs), min(zs), 8, g)
    for a in range(7, 17):
        for b in range(-17, 0): i, k = I(*p.at(a, b)); (USED[i, k] or H[i, k] != g or rnd[i, k] > .64) or dalle_(*p.at(a, b), g, .30)
    [arbre_ici(n, *p.at(a, b)) for n, a, b in (("oli_ancien", 33, -14), ("cer_large", 34, 36), ("cer_penche", -11, 38), ("chene_large", -14, -10), ("cer_adulte", 35, 12), ("oli_adulte", -13, 5))]
    for a, b, l, n in ((12, -9, 7, 10), (-5, 18, 5, 8), (29, 20, 5, 8)): gravats(*p.at(a, b), l, n)
    fleurir(x, z, 34, .02, 6.5, .72); dallage(*p.at(12, -18), q, 1); a = p.at(12, -20); LIEUX_R["le temple oublie"] = (*p.at(12, 5)[:1], p.y+1, p.at(12, 5)[1], 2); LIEUX_R["arrivee du temple"] = (a[0], int(H[I(*a)])+1, a[1], 3); print("ruine : temple", a, g+1, "cote", FACES[r])
# ------------------------------------------------------------------ 2. le temple de la falaise, a l'ouest de la grande chute
PEGASE = {}
def parvis_vent(cx=-34, cz=-243, y=140, rx=20, rz=17):
    """Le parvis du vent, devant le bastion : une grande terrasse ronde au-dessus du vide, portee par deux ou trois etages d'arcades ; quatre braseros, le losange au sol, des colonnes pour s'abriter. C'est l'arene de l'homme pegase."""
    m = 6; s = (slice(cx-rx-m-X0, cx+rx+m+1-X0), slice(cz-rz-m-Z0, cz+rz+m+1-Z0)); a, b = X[s]-cx, Z[s]-cz; rr = ((np.abs(a)/rx)**2.5+(np.abs(b)/rz)**2.5)**.4; d = (1-rr)*18.5; an = np.arctan2(b*rx/rz, a); g = H[s].copy(); nord = Z[s] <= -258
    u = ((an/(2*np.pi)+.5)*13) % 1-.5; pas = 2*np.pi*18.5/13; u = np.abs(u)*pas; pile = u > pas/2-1.45   # treize travees ; u : la distance au milieu de l'arche
    dedans = (d >= 0) & ~nord; A, M_ = pid(MA), pid(MM); ROC = [pid(o) for o in ("o:falaise_grise", "o:falaise_moussue", "o:falaise_claire")]; n1 = noise(X[s]/5, Z[s]/5, 2241); lib = ~nord & (WL[s] == 0)
    for j in range(92, y):
        e = y-j; k = (e-1) % 12; et = (e-1)//12; de = d+max(0, e-13)*.05   # chaque etage : une corniche, dix blocs d'arche, un socle ; le bas s'evase
        plein = de >= 0
        if e >= 1:
            plein |= pile & (de >= -1.1) & (k > 0)          # les piles, en avant
            plein |= (de >= -1.6) & (k == 0)     # la corniche
            arche = ~pile & (de < 2.4) & (k >= 1) & (k <= 9) & (u < pas/2-1.45) & ((k >= 5) | (u**2+((5-k)*.86)**2 < (pas/2-1.3)**2)); plein &= ~arche
        c = V[s][..., j-Y0]; sur = (j > g) & lib; mat = np.where(n1+.55*(rnd[s]*(j % 5+3) % 1-.5) > .16, M_, A); bas_ = (j < g+4+3*n1) & (rnd[s]*(j % 7+2) % 1 < .7); mat = np.where(bas_, np.array(ROC)[(rnd[s]*97+j).astype(int) % 3], mat)
        q = sur & plein & (dedans | (d < 0)); c[q] = mat[q]; q = sur & dedans & ~plein; c[q] = 1; V[s][..., j-Y0] = c
    from sentiers import SOUS; q = (d > -3) & ~nord; SOUS[s][q] = g[q]   # le sentier de la grande chute passe dessous (sentiers.py y perce sa galerie)
    H[s][dedans] = y; WL[s][dedans] = 0; DEMI[s][dedans] = False
    for i_, k_ in np.argwhere(dedans): dalle_(int(X[s][i_, k_]), int(Z[s][i_, k_]), y, .62 if 2.4 < d[i_, k_] else 2.)
    t = T[s]; D_ = np.abs(a)+np.abs(b); f = dedans & (d >= 1.2); bras = f & ((np.abs(a) <= 1) & (np.abs(b) <= 13) | (np.abs(b) <= 1) & (np.abs(a) <= 14))
    for q, o in ((dedans & (d < 1.2), MA), (f & (d < 2.2), "o:dallage_antique"), (bras, "o:dallage_antique"), (bras & (np.minimum(np.abs(a), np.abs(b)) == 0) & (D_ % 3 == 0), "o:mosaique_turquoise"), (D_ <= 3, "o:mosaique_creme"), (D_ == 3, "o:mosaique_turquoise"), (D_ == 0, "o:mosaique_turquoise")):
        q = q & (rnd[s] < (.95 if o != MA else .8)); t[q] = pid(o); USED[s][q] = True; NUL[s][q] = True
    for q, (mx, mz) in enumerate(((7, -7), (-7, -7), (7, 7), (-7, 7))):   # quatre mosaiques racontent le pegase : A et B pres du bastion, puis G et D
        for i_ in range(11):
            for k_ in range(11):
                if np.hypot(i_-5, k_-5) < 6.1: x_, z_ = cx+mx-5+i_, cz+mz-5+k_; dalle_(x_, z_, y, 2.); g_ = (int(x_-X[s][0, 0]), int(z_-Z[s][0, 0])); t[g_] = pid(f"o:rond_pegase_{q}{i_:02d}{k_:02d}"); USED[s][g_] = NUL[s][g_] = True
    T[s] = t; USED[s][(d > -3) & ~nord] = True; NUL[s][(d > -3) & ~nord] = True
    # le lierre pend des corniches
    for i_, k_ in np.argwhere((d < 0) & (d > -3.4) & ~nord):
        x_, z_ = int(X[s][i_, k_]), int(Z[s][i_, k_]); I_ = I(x_, z_)
        if rnd[I_] > .72: continue
        for dx, dz, fa in ((0, -1, "north"), (0, 1, "south"), (1, 0, "east"), (-1, 0, "west")):
            v = V[I(x_+dx, z_+dz)]; h0 = [j for j in (y-1, y-13) if v[j-Y0] > 1 and V[(*I_, j-Y0)] <= 1 and j > H[I_]]
            if not h0: continue
            j = h0[int(RR.integers(len(h0)))]; L = int(RR.integers(3, 10))
            for q in range(L):
                if j-q <= H[I_] or v[j-q-Y0] <= 1 or V[(*I_, j-q-Y0)] > 1: break
                V[(*I_, j-q-Y0)] = pid(N_("lierre_ely" if rnd[I_] < .52 else "glycine_mur", fa))
            break
    PEGASE.update(centre=[cx, y+1, cz], rayon=17, feux=[]); fx, fz = 13, 11
    for sx in (-1, 1):
        for sz in (-1, 1):
            x_, z_ = cx+sx*fx, cz+sz*fz; [dalle_(x_+q, z_+w, y, 2.) for q in (-1, 0, 1) for w in (-1, 0, 1)]; V[(*I(x_, z_), y+1-Y0)] = pid(MA); V[(*I(x_, z_), y+2-Y0)] = pid("o:brasero_vent[facing=north]"); PEGASE["feux"].append([x_, y+2, z_])
            for q, w in ((-1, 0), (1, 0), (0, -1), (0, 1)): V[(*I(x_+q, z_+w), y+1-Y0)] = pid(dal(MA))
    for n, x_, z_, t_ in (("debout_a", cx-4, cz+rz-4, 1), ("debout_lierre", cx, cz+rz-4, 0), ("debout_b", cx+4, cz+rz-4, 2), ("rompue_lierre", cx-rx+3, cz-2, 0), ("rompue", cx+rx-3, cz+2, 1), ("souche", cx-rx+3, cz+5, 0), ("basse", cx+rx-3, cz-5, 1)): rui(n, x_, y+1, z_, t_)
    rui("poutre_debut", cx-4, y+10, cz+rz-4); rui("poutre_a", cx, y+10, cz+rz-4); rui("poutre_bout", cx+4, y+10, cz+rz-4)
    LIEUX_R["le parvis du vent"] = (cx, y+1, cz+1, 3)
def temple_falaise(x=-14, z=-262):
    """Deux terrasses accrochees a la corniche : a gauche le bastion et son portique au toit turquoise, a droite la colonnade au bord de la chute ; un escalier les relie, et la moitie du temple a devale la pente. La vue est au sud."""
    yb, yh = 140, 147; massif(-46, -272, -24, -258, yb, .50); massif(-13, -277, 9, -266, yh, .55)
    for i0, i1, z0, y in ((-46, -24, -258, yb), (-13, 9, -266, yh)):   # la frise court en haut des murs
        for a in range(i0, i1, 2): rnd[I(a, z0)] < .94 and ([V.__setitem__((*I(a+u, z0), slice(y-2-Y0, y-Y0)), 0) for u in (0, 1)], [H.__setitem__(I(a+u, z0), y-3) for u in (0, 1)], rui("frise", a, y-2, z0, 0), [H.__setitem__(I(a+u, z0), y) for u in (0, 1)])
    volee_r = [(-27+a, -271+b, a) for a in range(14) for b in range(4)]   # l'escalier : une demi-marche par pas
    for X_, Z_, a in volee_r:
        h = yb+(a+1)*.5; dem = np.floor(h*2)/2; c = int(np.floor(dem)); i, k = I(X_, Z_); g = int(H[i, k]); [V.__setitem__((i, k, j-Y0), pid(MA)) for j in range(min(g-2, c), c)]; dalle_(X_, Z_, c, 2.); dem % 1 and V.__setitem__((i, k, c+1-Y0), pid(dal(usee(i, k))))
    for X_ in range(-13, -11): [dalle_(X_, Z_, yh, 2.) for Z_ in range(-272, -266)]
    # la colonnade du haut : deux rangs, le fronton n'est plus la
    for a, n, t in ((-10, "debout_b", 0), (-6, "debout_lierre", 0), (-2, "debout_a", 1), (2, "debout_b", 2), (6, "debout_lierre2", 1)): rui(n, a, yh+1, -268, t)
    rui("poutre_debut", -10, yh+10, -268); rui("poutre_a", -6, yh+10, -268); rui("poutre_c", -2, yh+10, -268); rui("poutre_b", 2, yh+10, -268); rui("poutre_bout", 6, yh+10, -268)
    for a, n, t in ((-10, "rompue", 0), (-6, "basse", 1), (-2, "debout_b", 0), (2, "debout_a", 0), (6, "debout_b", 3)): rui(n, a, yh+1, -274, t)
    rui("poutre_a", -2, yh+10, -274); rui("poutre_bout", 2, yh+10, -274); rui("tas_a", -8, yh+1, -271, 1); rui("tas_c", 4, yh+1, -271)
    parvis_vent(); parvis = lambda a, b: np.hypot((a+34)/22., (b+243)/19.) < 1.12 and b > -258
    # le bastion : le portique, un petit sanctuaire, un cerisier, des colonnes rompues
    rui("portique", -45, yb+1, -264); s_sanctuaire(P(-34, yb, -271)); USED[I(-34, -271)[0]-1:I(-34, -271)[0]+6, I(-34, -271)[1]-1:I(-34, -271)[1]+6] = True; i, k = I(-29, -262); H[i-1:i+2, k-1:k+2] = yb; T[i-1:i+2, k-1:k+2] = pid("o:herbe_petales"); arbre_ici("cer_adulte", -29, -262, yb+1)
    for a, b, n, t in ((-44, -260, "souche", 0), (-37, -260, "basse", 0), (-25, -260, "rompue_lierre", 0), (-44, -270, "rompue", 1), (-40, -261, "tas_c", 0), (-34, -265, "tas_b", 1)): rui(n, a, yb+1, b, t)
    for a, n in ((-22, "debout_a"), (-18, "rompue")): i, k = I(a, -274); s = (slice(i-2, i+3), slice(k-2, k+3)); h = int(np.median(H[s])); H[s] = np.minimum(H[s], h); [V[s].__setitem__((..., slice(h+1-Y0, h+12-Y0)), 0)]; H[s] = h; rui(n, a, h+1, -274, a % 4)
    # l'eboulement : des colonnes entieres ont glisse jusqu'au bas de la pente
    for a, b, n, t in ((-22, -257, "penchee", 1), (-13, -259, "penchee", 0), (-17, -250, "penchee", 1), (-8, -252, "tombee_a", 1), (-24, -246, "tombee_b", 0), (-30, -252, "tas_d", 0), (-19, -254, "tas_a", 2), (-11, -246, "tas_d", 1), (-14, -243, "tas_a", 0), (-27, -255, "tas_b", 1), (-9, -262, "tas_a", 1), (10, -262, "tas_c", 0), (-35, -254, "tas_d", 2), (-42, -254, "tas_a", 0)): parvis(a, b) or au_sol(n, a, b, t)
    # le chemin : du bout du sentier a l'arche, puis a flanc de corniche jusqu'au bastion
    # un gue de vieilles pierres traverse le bassin (l'eau est a 130), passe sous l'arche et grimpe jusqu'au bastion
    rampe([(-1, -227, 123), (6, -223.5, 124.4), (12, -221.6, 126), (18, -220, 127.5)], 1.7)   # le sentier de la grande chute avait ici deux marches trop hautes
    rampe([(41, -232, 131), (30, -236, 131), (16, -240, 131), (4, -244, 131), (0, -251, 131.5), (-5, -258, 133), (-14, -262, 137), (-23, -263, 141), (-26, -264, 141)], 2.2)
    for X_ in (-5, -4, -3, -2, 3, 4, 5, 6):
        for Z_ in range(-249, -245): i, k = I(X_, Z_); g = int(H[i, k]); [V.__setitem__((i, k, j-Y0), pid(MA)) for j in range(min(g-1, 131), 132)]; H[i, k] = 131; USED[i, k] = True; DEMI[i, k] = False; T[i, k] = U[i, k] = pid(MA); WL[i, k] = 0
    rui("arche", -4, 132, -248); [rui(n, u, 125, w, t) for u, w, n, t in ((20, -246, "tombee_b", 0), (30, -243, "rompue", 1), (14, -252, "basse", 2))]
    for a, b in ((-8, -265), (-3, -265), (3, -265), (7, -265), (9, -265)):   # le lierre et la glycine devant les murs
        y = yb-3 if b < -260 and 0 or b == -257 else yh-3
        for u in range(-1, 2):
            L = int(RR.integers(3, 9)); [V[(*I(a+u, b), j-Y0)] <= 1 and j > H[I(a+u, b)] and V.__setitem__((*I(a+u, b), j-Y0), pid(N_("lierre_ely" if RR.random() < .8 else "glycine_mur", "north"))) for j in range(y, y-L, -1)]
    [arbre_ici(n, a, b) for n, a, b in (("pin_ancien", -52, -266), ("pin_plat", -30, -280), ("pin_ouvert", 1, -283), ("cer_large", 12, -281), ("pin_adulte", -20, -240), ("cer_jeune", -4, -254), ("pin_compact", -47, -252), ("cer_adulte", 46, -262)) if not parvis(a, b)]
    fleurir(-16, -258, 38, .05, 5., .6); LIEUX_R["le bastion de la falaise"] = (-30, yb+1, -266, 2); LIEUX_R["la colonnade de la falaise"] = (0, yh+1, -271, 2); LIEUX_R["arrivee de la falaise"] = (22, 132, -238, 2); print("ruine : falaise (22, -238)", int(H[I(22, -238)])+1)
# ------------------------------------------------------------------ 3. le temple englouti, dans une crique du sud-est
def temple_englouti(x=546, z=486):
    """La mer a pris le temple : le dallage est sous quatre blocs d'eau, une rangee de colonnes tient encore, une arche la relie a la rive nord. La vue est a l'est, sur la rive."""
    s = (slice(x-44-X0, x+34-X0), slice(z-36-Z0, z+36-Z0)); a, b = X[s], Z[s]; h = H[s]; d = np.maximum(np.maximum(530-a, a-560), np.maximum(476-b, b-502)); mer = (h < 62) & (WL[s] == 0); f = np.where(d <= 0, 58-(noise(a/4, b/4, 2220) > .35), 57-np.maximum(0, d)*.95+1.4*noise(a/5, b/5, 2221)); q = mer & (f > h); h[q] = np.minimum(61, f[q]).astype(np.int16); DEMI[s] &= ~q; V[s][q] = 0
    pav = q & (d <= 0); T[s][q] = np.where(rnd[s][q] < .5, pid("o:sable_humide"), pid("o:galets_blancs")); T[s][pav] = np.where(noise(a/5, b/5, 2202)[pav]+.4*(rnd[s][pav]-.5) > .12, pid(MM), pid(MA)); U[s][q] = pid(MA); USED[s] |= pav & (rnd[s] < .66)
    tapis_grec(543, 482, 12, 58); tapis_grec(547, 486, 4, 58) if 0 else None
    # le podium des colonnes, a fleur d'eau, et les gradins qui descendent de la rive nord
    for X_ in range(529, 535):
        for Z_ in range(470, 497):
            if noise(np.array(X_/3.), np.array(Z_/3.), 2222) > .42 and X_ not in (531, 532): continue
            i, k = I(X_, Z_)
            if H[i, k] < 62: V[i, k, H[i, k]-Y0:62-Y0] = pid(MA); dalle_(X_, Z_, 62 if X_ in (530, 531, 532, 533) else 61, 2.)
    for q_, Z_ in enumerate(range(472, 480)):
        for X_ in range(537, 562):
            i, k = I(X_, Z_); n_ = float(noise(np.array(X_/2.6), np.array(Z_/2.), 2223)); y = 65-q_-(n_ > .08)-(n_ > .42)+(n_ < -.55)
            if H[i, k] < y: V[i, k, H[i, k]-Y0:y-Y0] = pid(MA); dalle_(X_, Z_, y, 2.)
    massif(536, 464, 562, 471, 66, .45)
    for a_ in range(536, 562, 2): i, k = I(a_, 471); [H.__setitem__((i+u, k), 63) for u in (0, 1)]; V[i:i+2, k, 64-Y0:66-Y0] = 0; rui("frise", a_, 64, 471); [H.__setitem__((i+u, k), 66) for u in (0, 1)]
    # t = 3 : la piece file vers le nord, sa face regarde l'est
    for Z_, n, t in ((492, "debout_lierre", 3), (488, "debout_a", 0), (484, "debout_lierre2", 2)): rui(n, 531, 63, Z_, t)
    rui("poutre_c", 531, 72, 492, 3); rui("poutre_a", 531, 72, 488, 3); rui("poutre_bout", 531, 72, 484, 3); rui("arche", 531, 63, 480, 3)
    for X_, Z_, n, t in ((532, 500, "debout_b", 0), (541, 497, "rompue", 1), (549, 500, "basse", 0), (556, 496, "souche", 0), (540, 480, "basse", 2), (560, 486, "rompue", 0), (536, 490, "tas_b", 1), (546, 494, "tambour", 1), (553, 484, "tas_a", 0), (536, 503, "tas_d", 0), (527, 497, "tas_a", 1), (526, 489, "tas_d", 2), (558, 500, "tas_d", 1), (562, 480, "tas_d", 0), (561, 492, "tas_a", 3), (565, 474, "tas_a", 0), (550, 479, "tombee_b", 0), (545, 503, "tombee_a", 0)): au_sol(n, X_, Z_, t)
    for X_, Z_, n, t in ((539, 466, "rompue_lierre", 0), (546, 467, "tas_a", 0), (558, 467, "basse", 0), (534, 466, "tas_d", 1)): au_sol(n, X_, Z_, t)
    [arbre_ici(n, u, w) for n, u, w in (("oli_ancien", 552, 462), ("cer_adulte", 536, 456), ("cyp_haut", 562, 458), ("cyp_adulte", 526, 460), ("cer_jeune", 566, 466))]; NUL[I(556, 0)[0]:I(588, 0)[0], I(0, 472)[1]:I(0, 516)[1]] = True
    rampe([(594, 462, int(H[I(594, 462)])), (584, 472, (int(H[I(594, 462)])+66)/2), (574, 485, 64)], 1.8); rampe([(545, 451, int(H[I(545, 451)])), (545, 465, 66)], 1.8)   # deux descentes : vers la rive ou l'on voit tout, et vers la terrasse
    fleurir(548, 468, 26, -.05, 5., .7); fleurir(570, 486, 14, .05, 9., .5); y = int(H[I(574, 486)])+1; LIEUX_R["arrivee de la crique"] = (574, y, 485, 3); print("ruine : englouti (574, 486)", y)
# ------------------------------------------------------------------ 4. le dieu endormi, dans l'oliveraie (la statue : tools/vege/colosse.py)
COL = {}   # le bassin et les yeux du dieu, lus par world/Offrande.java
def dieu_endormi(x=-446, z=160):
    """La statue regarde le sud, en pleine lumiere ; le sentier arrive du nord, par-derriere : on la decouvre en contournant la colline. X vers l'est, Z vers le sud."""
    from arbres_poses import MODELES; q, r = approche(x, z); g = int(np.median(H[x-15-X0:x+16-X0, z-5-Z0:z+26-Z0])); m = 52; s = (slice(x-m-X0, x+m+1-X0), slice(z-m-Z0, z+m+1-Z0)); riv = WL[s] > 0; dr, (ir, kr) = nd.distance_transform_edt(~riv, return_indices=True); av_ = [q_[s].copy() for q_ in (H, T, U, DEMI, V)]; terre_plein(x, z+6, 37, 30, g, 10); a, b = X[s]-x, Z[s]-z; h = H[s]; n1 = noise(X[s]/7, Z[s]/7, 2210)
    # la colline ou il est pris : une croupe herbue, une corniche pour le socle, des parois de roche claire
    e = np.maximum(0, 1-np.hypot((a+6)/40, (b+27)/21))**.6; but = g+np.rint(9.4*smooth(np.clip(e*2.1+.10*n1, 0, 1))+.9*n1*(e > 0)); soc = np.hypot(a+25, b+23); but = np.where(soc < 12, np.maximum(but, g+8), but); but = np.where(soc < 11, g+8, but); lib = ~USED[s] & (WL[s] == 0); c = lib & (e > 0) & (but > h) | lib & (soc < 11); h[c] = but[c].astype(np.int16); DEMI[s] &= ~c; NUL[s] |= c & (b > -30)
    U[s][c] = np.array([pid(o) for o in ("o:falaise_claire", "o:falaise_claire", "o:falaise_moussue", "o:falaise_grise")])[(rnd[s][c]*4).astype(int)]; T[s][c] = np.where(n1[c] > .25, pid("o:mousse_sol"), pid("o:gazon_frais")); pe = np.maximum.reduce([h-np.roll(h, d, k) for d in (-1, 1) for k in (0, 1)]); q_ = c & (pe >= 2) & (rnd[s] < .55); T[s][q_] = U[s][q_]
    # la riviere passe tout pres, plus haut : ses berges restent comme elles etaient, puis le terrain rejoint la clairiere
    k = (dr < 5) & ~riv; h[k] = av_[0][k]; T[s][k] = av_[1][k]; U[s][k] = av_[2][k]; DEMI[s][k] = av_[3][k]; V[s][k] = av_[4][k]; k = (dr >= 5) & (dr < 13) & ~USED[s]; bh = np.rint(av_[0][ir, kr]*0+av_[0]-(dr-5)*.95).astype(np.int16); c = k & (bh > h); h[c] = bh[c]; DEMI[s] &= ~c; T[s][c] = np.where(n1[c] > .1, pid("o:mousse_sol"), pid("o:gazon_frais")); U[s][c] = pid("o:falaise_claire")
    # le bassin turquoise au pied du visage : des galets blancs, quatre blocs d'eau
    d = np.hypot((a-11.2)/16.6, (b-18.5)/9.6)+.09*noise(X[s]/5, Z[s]/5, 2211)+.10*np.sin(np.arctan2(b-18.5, a-12.5)*3); d = np.where(dr < 8, np.maximum(d, 1.3), d); eau = d < 1; f = g-1-np.rint(3.2*smooth((1-d)/.45)+.3).astype(int); ro = np.hypot(a-8, b-22)+.35*(rnd[s]-.5); dalle = eau & (ro < 4.6); f[dalle] = g-1; h[eau] = f[eau]; T[s][eau] = np.where(rnd[s][eau] < .62, pid("o:galets_blancs"), pid(MA)); T[s][dalle] = np.select([ro[dalle] < 1.3, ro[dalle] < 2.4, ro[dalle] < 3.5, rnd[s][dalle] < .3], [pid("o:mosaique_creme"), pid("o:mosaique_turquoise"), pid("o:dallage_antique"), pid(MM)], pid(MA));   # la dalle aux offrandes, a fleur d'eau : c'est de la que monte le colosse
    U[s][eau] = pid("o:falaise_claire"); V[s][eau] = 0
    for i, k in zip(*np.nonzero(eau)): V[s][i, k, f[i, k]+1-Y0:g+1-Y0] = 2
    WL[s][eau] = g; DEMI[s] &= ~(d < 1.12); USED[s] |= eau; rive = (d >= 1) & (d < 1.13) & lib; T[s][rive] = np.where(rnd[s][rive] < .5, pid("o:galets_blancs"), np.where(rnd[s][rive] < .75, pid(MM), pid("o:mousse_sol")))
    if eau.any(): i4, k4 = np.nonzero(eau); BIO4[np.unique(np.stack([(i4+s[0].start)//4, (k4+s[1].start)//4]), axis=1).tolist()[0], np.unique(np.stack([(i4+s[0].start)//4, (k4+s[1].start)//4]), axis=1).tolist()[1]] = 6
    def pose(nom, px, py, pz):
        """Pose la statue : dans la terre, rien ; dans l'eau, un bloc plein ou de l'eau ; ailleurs, le morceau taille."""
        mo = MODELES[nom]; c = mo.cases; i, k, y = c[:, 0]+px-X0, c[:, 2]+pz-Z0, c[:, 1]+py; hs = H[i, k]; mouille = (WL[i, k] > 0) & (y <= WL[i, k]); sec = (y > hs) & ~mouille
        for n in np.flatnonzero(sec): V[i[n], k[n], y[n]-Y0] = pid(mo.etat(int(n), 0)); y[n] <= hs[n]+1 and mo.dur[n] and USED.__setitem__((i[n], k[n]), True)
        for n in np.flatnonzero(mouille & (mo.dur > 0)): V[i[n], k[n], max(0, H[i[n], k[n]]+1-Y0):WL[i[n], k[n]]+1-Y0] = pid(MM if rnd[i[n], k[n]] < .4 else MA)
        print("  statue", nom, len(c), "morceaux, poses", int(sec.sum()))
    pose("dieu", x, g+1, z); pose("dieu_socle", x-25, g+9, z-23)
    v_ = np.array((.80, .60, -.06)); v_ /= np.linalg.norm(v_); w_ = np.array((.14, .10, .98)); w_ = w_-v_*(w_@v_); w_ /= np.linalg.norm(w_); A3 = np.stack([np.cross(v_, w_), v_, w_])   # les axes de sa tete : tools/vege/colosse.py
    COL.update(yeux=[[round(float(q), 3) for q in np.array((x, g+1, z))+np.array((12.4, 8.4, -1.))+1.34*(np.array((u, .75, 8.05))@A3)] for u in (3.4, -3.4)], cote=[round(float(q), 4) for q in A3[0]], face=[round(float(q), 4) for q in w_], bassin=[x+11, g, z+18], rx=16.6, rz=9.6, dalle=[x+8, g, z+22], arene=[x+3, g+1, z+28], rayon=30)
    A_ = lambda n, u, v: arbre_ici(n, x+u, z+v, int(H[I(x+u, z+v)])+1); DEMI[s] &= ~(np.hypot(a, b) < 40); NUL[s] |= (np.abs(a-2) < 32) & (b > 20) & (b < 54)   # rien ne bouche la vue
    for n, u, v in (("pin_ancien", 4, -15), ("cer_adulte", -3, -19), ("pin_ouvert", 17, -17), ("cer_large", 29, -7), ("cer_jeune", 33, 9), ("pin_adulte", -9, -27), ("oli_ancien", -37, 19), ("oli_rond", -31, 28), ("oli_adulte", -40, 4), ("oli_jeune", -20, 32), ("oli_jeune2", -9, 35), ("cyp_haut", 27, -21), ("cyp_adulte", -42, -14), ("cyp_haut", -36, -33), ("oli_noueux", 38, 22)): A_(n, u, v) or print("  pas de place pour", n, u, v)
    for n, u, v, t in (("tombee_a", -15, 38, 2), ("tambour", -14, 30, 0), ("tas_a", 33, 17, 0), ("souche", -3, 32, 0), ("tas_d", 26, 9, 1)): i, k = I(x+u, z+v); WL[i-2:i+3, k-2:k+3].any() or au_sol(n, x+u, z+v, t)
    for u, v, l, n in ((-12, 25, 5, 12), (30, 11, 4, 10), (12, 33, 5, 9), (-30, -8, 5, 12), (-16, -12, 4, 8), (-33, 12, 4, 6)): gravats(x+u, z+v, l, n)
    FL = ("o:lavande_ely", "o:lavande_ely", "o:campanules", "o:fougere_ely", "o:lavande_jeune", "o:petite_fougere", "o:lys_ely", "o:marguerites_ely")   # les fleurs mauves au pied du marbre
    pris = nd.distance_transform_edt(~(USED[s] & ~eau)); touffe = noise(X[s]/3.4, Z[s]/3.4, 2212)
    for i, k in zip(*np.nonzero(lib & ~eau & ~USED[s] & (pris < 5.5) & (touffe > .12) & (np.hypot(a, b) < 44))):
        y = int(H[s][i, k])+1-Y0
        if V[s][i, k, y] <= 1 and V[s][i, k, y+1] <= 1 and rnd[s][i, k] < .62: V[s][i, k, y] = pid(FL[int((touffe[i, k]*9+rnd[s][i, k]*3) % 8)])
    w = (x-47, z+2); dallage(*w, q, 3); dallage(x-4, z+37, w, 4); LIEUX_R["le dieu endormi"] = (x+3, g+1, z+30, 4); LIEUX_R["arrivee du dieu"] = (x+2, g+1, z+38, 2); print("ruine : dieu", (x+2, z+38), g+1, "cote sud")
def cacher(x, z, r, butin="ruine"):
    """Un coffre des anciens dans le recoin le plus abrite autour de (x, z) : des pierres sur deux ou trois cotes, l'ouverture vers le vide."""
    mieux = None; plein_ = lambda i, k, y: V[i, k, y-Y0] > 2 and re.search("rui_|pierre_temple|pierre_antique|falaise", PAL[V[i, k, y-Y0]]) is not None or V[i, k, y-Y0] == 0 and H[i, k] >= y
    for a in range(-r, r+1):
        for b in range(-r, r+1):
            i, k = I(x+a, z+b); y = int(H[i, k])+1
            if V[i, k, y-Y0] > 1 or V[i, k, y+1-Y0] > 1 or DEMI[i, k] or WL[i, k] > 0 and y <= WL[i, k]: continue
            m = {f: plein_(i+dx, k+dz, y) for f, (dx, dz) in D4.items()}; libres = [f for f in m if not m[f] and V[i+D4[f][0], k+D4[f][1], y-Y0] <= 2 and abs(int(H[i+D4[f][0], k+D4[f][1]])+1-y) <= 1]
            if not libres or sum(m.values()) < 1: continue
            autour = sum(plein_(i+u, k+w, y) for u in (-1, 0, 1) for w in (-1, 0, 1) if u and w); dessus = sum(plein_(i+u, k+w, y+1) for u in (-1, 0, 1) for w in (-1, 0, 1)); opp = {"north": "south", "south": "north", "east": "west", "west": "east"}; f = max(libres, key=lambda q: m[opp[q]]*2+(rnd[i, k]*7+NSEW.index(q)) % 1)
            note = 2.5*sum(m.values())+autour+.5*dessus-.05*np.hypot(a, b)+(1.5 if m[opp[f]] else 0)
            if mieux is None or note > mieux[0]: mieux = (note, i, k, y, f)
    if mieux is None: print("  PAS DE CACHETTE pres de", x, z); return
    _, i, k, y, f = mieux; V[i, k, y-Y0] = pid(f"@coffre|{butin}|{f}"+("|eau" if y < 63 and WL[i, k] == 0 else "")); USED[i, k] = True; print("  coffre cache", (i+X0, y, k+Z0), f)
def ruines():
    for f in (temple_oublie, temple_falaise, temple_englouti, dieu_endormi): x, z = f.__defaults__; dedans_(x, z, 62) and (f(), cacher(x, z, 20))
    c_ = np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); q_ = (c_ >= 2) & (U == pid("o:terre_profonde")); U[q_] = fac[q_]   # pas de terre nue dans les parois
