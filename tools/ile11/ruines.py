"""Les trois ruines cachees d'Elyshimasi, a l'ecart des sentiers : le temple oublie dans les cerisiers, la rotonde perdue sous les pins de la montagne,
le dieu endormi dans l'oliveraie. Des vestiges sculptes (tools/vege/antiques.py) sur des soubassements de vieux marbre que l'herbe reprend.
Un vieux dallage mange par l'herbe part du sentier le plus proche : rien d'autre ne les annonce."""
from plages import *
from hameaux import TRACES
RR = np.random.default_rng(2212); MA, MM = "o:marbre_ancien", "o:marbre_moussu"; LIEUX_R = {}
def coin(nom, cx, cz, y, f):
    """Pose un vestige dont l'axe passe par le coin de quatre blocs (cx, cz)."""
    u, w = .5, .5
    for _ in range(FACES.index(f)): u, w = -w, u
    return sculpture(nom, int(round(cx-.5-u)), y, int(round(cz-.5-w)), f, True)
def vest(p, nom, a, b, y=1, f="north"):
    """Le meme, dans le repere du crayon p : (a, b) est une ligne de la grille, entre deux blocs."""
    (x0, z0), (x1, z1) = p.at(a-1, b-1), p.at(a, b); return coin(nom, (x0+x1+1)/2, (z0+z1+1)/2, p.y+y, FACES[(FACES.index(f)+p.r) % 4])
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
            if not USED[s].any() and not WL[s].any() and np.ptp(H[s]) == 0 and not DEMI[s].any(): coin(("colonne_souche", "tambour_tombe", "chapiteau_tombe")[int(t)//17 % 3], int(w[0]), int(w[1]), int(H[i, k])+1, "north")
# ------------------------------------------------------------------ 1. le temple oublie, sous les cerisiers
def temple_oublie(x=326, z=-205):
    q, r = approche(x, z); g = int(np.median(H[x-12-X0:x+13-X0, z-12-Z0:z+13-Z0])); rx, rz = (17, 24) if r % 2 == 0 else (24, 17); terre_plein(x, z, rx, rz, g); o = P(0, 0, 0, r).at(12, 18); p = P(x-o[0], g+3, z-o[1], r); crepis(p, 0, 0, 23, 35)
    for a in (22, 18, 14, 10, 6): vest(p, "colonne_lierre" if a in (22, 10) else "colonne_antique", a, 2, f=("north", "east", "south", "west")[a//4 % 4])
    vest(p, "colonne_rompue", 2, 2); vest(p, "entablement_angle", 22, 2, 10); vest(p, "entablement", 18, 2, 10); vest(p, "entablement", 14, 2, 10); vest(p, "entablement_rompu", 10, 2, 10); vest(p, "fronton_brise", 22, 2, 12)
    for b, n in ((6, "colonne_antique"), (10, "colonne_antique"), (14, "colonne_rompue"), (18, "colonne_basse"), (22, "colonne_souche"), (26, "colonne_basse"), (30, "colonne_souche")): vest(p, n, 22, b, f=FACES[b//4 % 4])
    vest(p, "entablement_rompu", 22, 6, 10, "west")
    for b, n in ((6, "colonne_basse"), (10, "colonne_souche"), (14, "colonne_rompue"), (18, "colonne_lierre"), (22, "colonne_basse"), (30, "colonne_rompue")): vest(p, n, 2, b, f=FACES[b//4 % 4])
    for a, n in ((22, "colonne_rompue"), (18, "colonne_souche"), (14, "colonne_antique"), (10, "colonne_lierre"), (6, "colonne_basse"), (2, "colonne_souche")): vest(p, n, a, 34, f=FACES[a//4 % 4])
    vest(p, "entablement", 14, 34, 10)
    c = [(a, 9) for a in range(6, 18)]; pan(p, c, 1, 5, 1, {(11, 9), (12, 9)}); pan(p, [(17, b) for b in range(10, 29)], 1, 5.5, 2); pan(p, [(6, b) for b in range(10, 29)], .5, 3.5, 3, {(6, 17), (6, 18)}); pan(p, [(a, 28) for a in range(7, 17)], 1.5, 6, 4)
    arbre_ici("cer_grand", *p.at(11, 22), p.y+1); vest(p, "chapiteau_tombe", 15, 13); vest(p, "tambour_tombe", 9, 15, f="east"); vest(p, "entablement_tombe", 13, 6, f="north") if 0 else None
    for a, b, n, f in ((-6, 26, "colonne_effondree", "east"), (30, 24, "colonne_effondree", "south"), (28, 12, "tambour_tombe", "north"), (-7, 8, "chapiteau_tombe", "west"), (4, -8, "entablement_tombe", "north"), (30, 33, "chapiteau_tombe", "south"), (-7, 14, "tambour_tombe", "south"), (9, 42, "tambour_tombe", "east")):   # ce qui a roule au pied des marches
        X_, Z_ = p.at(a, b); i, k = I(X_, Z_); H[i-2:i+3, k-2:k+3] = h = int(np.median(H[i-2:i+3, k-2:k+3])); DEMI[i-2:i+3, k-2:k+3] = False; V[i-2:i+3, k-2:k+3, h+1-Y0:h+9-Y0] = 0; vest(P(p.x, h, p.z, p.r), n, a, b, 1, f)
    for a, b, l, n in ((12, -7, 6, 16), (-6, 18, 5, 14), (30, 20, 5, 14), (12, 20, 5, 9), (12, 41, 5, 10)): gravats(*p.at(a, b), l, n)
    [arbre_ici(n, *p.at(a, b)) for n, a, b in (("cer_adulte", -9, 1), ("cer_grand", 33, 5), ("cer_large", 31, 40), ("cer_penche", -8, 37))]
    dallage(*p.at(12, -5), q, 1); LIEUX_R["le temple oublie"] = (*p.at(12, 7)[:1], p.y+1, p.at(12, 7)[1], 2); LIEUX_R["arrivee du temple"] = (p.at(12, -9)[0], g+1, p.at(12, -9)[1], 1); print("ruine : temple", p.at(12, -9), g+1, "cote", FACES[r])
# ------------------------------------------------------------------ 2. la rotonde perdue, sous les pins
def rotonde_perdue(x=-313, z=-314):
    q, r = approche(x, z); g = int(np.median(H[x-9-X0:x+10-X0, z-9-Z0:z+10-Z0])); terre_plein(x, z, 14, 14, g); y = g+2; p = P(x, y, z, r); f0 = FACES[r]
    # le milieu : une ligne de la grille en travers, le milieu d'un bloc en profondeur
    (xa, za), (xb, zb) = p.at(-1, 0), p.at(0, 0); cx, cz = (xa+xb+1)/2, (za+zb+1)/2; s = (slice(x-16-X0, x+17-X0), slice(z-16-Z0, z+17-Z0)); d = np.hypot(X[s]+.5-cx, Z[s]+.5-cz); an = np.degrees(np.arctan2(X[s]+.5-cx, -(Z[s]+.5-cz)))
    for i, k in zip(*np.nonzero(d < 12)):
        i_, k_, e = i+s[0].start, k+s[1].start, d[i, k]; X_, Z_ = i_+X0, k_+Z0
        if e < 8.8: dalle_(X_, Z_, y, .55); continue
        n, demi = (y-1, True) if e < 9.9 else (y-1, False) if e < 10.9 else (g, True); V[i_, k_, n+1-Y0:y+9-Y0] = 0; H[i_, k_] = n; DEMI[i_, k_] = False; WL[i_, k_] = 0; T[i_, k_] = pid(usee(i_, k_)); U[i_, k_] = pid(MA); USED[i_, k_] = NUL[i_, k_] = True
        if demi and RR.random() < .93: V[i_, k_, n+1-Y0] = pid(dal(usee(i_, k_, .1)))
        elif demi: T[i_, k_] = pid("o:mousse_sol"); USED[i_, k_] = False
    m = (d > 2.9) & (d < 5.4) & (T[s] == pid(MA)); w = np.abs((an+720) % 45-22.5); T[s][m & (np.abs(d-4.1-.8*np.cos(np.radians(an*8))) < .5) & (rnd[s] < .72)] = pid("o:mosaique_turquoise"); T[s][m & ((d > 4.9) | (d < 3.4)) & (rnd[s] < .60)] = pid("o:mosaique_creme")   # ce qu'il reste de la mosaique
    bas = d < 2.3; H[s][bas] = y-1; T[s][bas] = pid(MM); V[s][bas] = 0; V[s][..., y-Y0][bas] = pid("water"); USED[s] |= bas; bord = (d >= 2.3) & (d < 3.4); V[s][..., y+1-Y0][bord] = pid(dal(MA)); USED[s] |= bord   # la source, au milieu
    for i, k in np.argwhere(bas & (rnd[s] < .45)): V[i+s[0].start, k+s[1].start, y+1-Y0] = pid(("o:lotus_ely", "o:lotus_bouton", "o:nenuphars_ely")[int(RR.integers(3))])
    R_ = 6.5; av = np.array(D4[f0], float); dr = np.array((-av[1], av[0]))   # av : vers l'arrivee ; dr : a droite
    lieu = lambda t: np.array((cx, cz))+R_*(np.cos(np.radians(t))*av+np.sin(np.radians(t))*dr); c = lieu(180); ff = FACES[(r+2) % 4]; coin("tholos_arc", c[0], c[1], y+1, ff)   # l'arc debout ferme le fond ; on entre en face
    for t, n in ((36, "colonne_basse"), (-36, "colonne_souche"), (72, "colonne_rompue"), (-72, "colonne_basse"), (108, "colonne_souche"), (-108, "colonne_rompue")): c = np.round(lieu(t)); coin(n, int(c[0]), int(c[1]), y+1, FACES[int(RR.integers(4))])
    for t, l, n, f in ((-50, 13.5, "colonne_effondree", FACES[(r+1) % 4]), (62, 13.6, "chapiteau_tombe", f0), (150, 13.8, "tambour_tombe", f0), (24, 14, "entablement_tombe", f0), (-140, 13.6, "tambour_tombe", FACES[(r+3) % 4])):
        c = np.round(np.array((cx, cz))+l*(np.cos(np.radians(t))*av+np.sin(np.radians(t))*dr)).astype(int); i, k = I(*c); h = int(np.median(H[i-2:i+3, k-2:k+3])); H[i-2:i+3, k-2:k+3] = h; DEMI[i-2:i+3, k-2:k+3] = False; V[i-2:i+3, k-2:k+3, h+1-Y0:h+9-Y0] = 0; coin(n, int(c[0]), int(c[1]), h+1, f)
    for t in (40, -30, 130, -120): c = np.array((cx, cz))+13*(np.cos(np.radians(t))*av+np.sin(np.radians(t))*dr); gravats(c[0], c[1], 4, 7)
    for n, t, l in (("pin_sinueux", 200, 15), ("pin_adulte", 128, 17), ("pin_plat", -100, 17), ("pin_ouvert", 62, 19)): c = np.array((cx, cz))+l*(np.cos(np.radians(t))*av+np.sin(np.radians(t))*dr); arbre_ici(n, int(c[0]), int(c[1]))
    e = np.array((cx, cz))+av*13; dallage(e[0], e[1], q, 2); c = np.array((cx, cz))+av*4.6; LIEUX_R["la rotonde perdue"] = (int(c[0]), y+1, int(c[1]), 1); LIEUX_R["arrivee de la rotonde"] = (int(cx+av[0]*16), g+1, int(cz+av[1]*16), 1); print("ruine : rotonde", (np.array((cx, cz))+av*16).astype(int), g+1, "cote", f0)
# ------------------------------------------------------------------ 3. le dieu endormi, dans l'oliveraie (la statue : tools/vege/colosse.py)
def dieu_endormi(x=-446, z=160):
    """La statue regarde le sud, en pleine lumiere ; le sentier arrive du nord, par-derriere : on la decouvre en contournant la colline. X vers l'est, Z vers le sud."""
    from arbres_poses import MODELES; q, r = approche(x, z); g = int(np.median(H[x-15-X0:x+16-X0, z-5-Z0:z+26-Z0])); m = 52; s = (slice(x-m-X0, x+m+1-X0), slice(z-m-Z0, z+m+1-Z0)); riv = WL[s] > 0; dr, (ir, kr) = nd.distance_transform_edt(~riv, return_indices=True); av_ = [q_[s].copy() for q_ in (H, T, U, DEMI, V)]; terre_plein(x, z+6, 37, 30, g, 10); a, b = X[s]-x, Z[s]-z; h = H[s]; n1 = noise(X[s]/7, Z[s]/7, 2210)
    # la colline ou il est pris : une croupe herbue, une corniche pour le socle, des parois de roche claire
    e = np.maximum(0, 1-np.hypot((a+6)/40, (b+27)/21))**.6; but = g+np.rint(9.4*smooth(np.clip(e*2.1+.10*n1, 0, 1))+.9*n1*(e > 0)); soc = np.hypot(a+25, b+23); but = np.where(soc < 12, np.maximum(but, g+8), but); but = np.where(soc < 11, g+8, but); lib = ~USED[s] & (WL[s] == 0); c = lib & (e > 0) & (but > h) | lib & (soc < 11); h[c] = but[c].astype(np.int16); DEMI[s] &= ~c; NUL[s] |= c & (b > -30)
    U[s][c] = np.array([pid(o) for o in ("o:falaise_claire", "o:falaise_claire", "o:falaise_moussue", "o:falaise_grise")])[(rnd[s][c]*4).astype(int)]; T[s][c] = np.where(n1[c] > .25, pid("o:mousse_sol"), pid("o:gazon_frais")); pe = np.maximum.reduce([h-np.roll(h, d, k) for d in (-1, 1) for k in (0, 1)]); q_ = c & (pe >= 2) & (rnd[s] < .55); T[s][q_] = U[s][q_]
    # la riviere passe tout pres, plus haut : ses berges restent comme elles etaient, puis le terrain rejoint la clairiere
    k = (dr < 5) & ~riv; h[k] = av_[0][k]; T[s][k] = av_[1][k]; U[s][k] = av_[2][k]; DEMI[s][k] = av_[3][k]; V[s][k] = av_[4][k]; k = (dr >= 5) & (dr < 13) & ~USED[s]; bh = np.rint(av_[0][ir, kr]*0+av_[0]-(dr-5)*.95).astype(np.int16); c = k & (bh > h); h[c] = bh[c]; DEMI[s] &= ~c; T[s][c] = np.where(n1[c] > .1, pid("o:mousse_sol"), pid("o:gazon_frais")); U[s][c] = pid("o:falaise_claire")
    # le bassin turquoise au pied du visage : des galets blancs, quatre blocs d'eau
    d = np.hypot((a-11.2)/16.6, (b-18.5)/9.6)+.09*noise(X[s]/5, Z[s]/5, 2211)+.10*np.sin(np.arctan2(b-18.5, a-12.5)*3); d = np.where(dr < 8, np.maximum(d, 1.3), d); eau = d < 1; f = g-1-np.rint(3.2*smooth((1-d)/.45)+.3).astype(int); h[eau] = f[eau]; T[s][eau] = np.where(rnd[s][eau] < .62, pid("o:galets_blancs"), pid(MA)); U[s][eau] = pid("o:falaise_claire"); V[s][eau] = 0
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
    A_ = lambda n, u, v: arbre_ici(n, x+u, z+v, int(H[I(x+u, z+v)])+1); DEMI[s] &= ~(np.hypot(a, b) < 40); NUL[s] |= (np.abs(a-2) < 32) & (b > 20) & (b < 54)   # rien ne bouche la vue
    for n, u, v in (("pin_ancien", 4, -15), ("cer_adulte", -3, -19), ("pin_ouvert", 17, -17), ("cer_large", 29, -7), ("cer_jeune", 33, 9), ("pin_adulte", -9, -27), ("oli_ancien", -37, 19), ("oli_rond", -31, 28), ("oli_adulte", -40, 4), ("oli_jeune", -20, 32), ("oli_jeune2", -9, 35), ("cyp_haut", 27, -21), ("cyp_adulte", -42, -14), ("cyp_haut", -36, -33), ("oli_noueux", 38, 22)): A_(n, u, v) or print("  pas de place pour", n, u, v)
    for n, u, v, f in (("colonne_effondree", -15, 37, "north"), ("tambour_tombe", -14, 30, "north"), ("chapiteau_tombe", 33, 17, "north"), ("colonne_souche", -3, 32, "north")):
        i, k = I(x+u, z+v); t = (slice(i-1, i+2), slice(k-1, k+2)); WL[t].any() or USED[t].any() or (H.__setitem__(t, int(np.median(H[t]))), DEMI.__setitem__(t, False), coin(n, x+u, z+v, int(H[i, k])+1, f))
    for u, v, l, n in ((-12, 25, 5, 12), (30, 11, 4, 10), (12, 33, 5, 9), (-30, -8, 5, 12), (-16, -12, 4, 8), (-33, 12, 4, 6)): gravats(x+u, z+v, l, n)
    FL = ("o:lavande_ely", "o:lavande_ely", "o:campanules", "o:fougere_ely", "o:lavande_jeune", "o:petite_fougere", "o:lys_ely", "o:marguerites_ely")   # les fleurs mauves au pied du marbre
    pris = nd.distance_transform_edt(~(USED[s] & ~eau)); touffe = noise(X[s]/3.4, Z[s]/3.4, 2212)
    for i, k in zip(*np.nonzero(lib & ~eau & ~USED[s] & (pris < 5.5) & (touffe > .12) & (np.hypot(a, b) < 44))):
        y = int(H[s][i, k])+1-Y0
        if V[s][i, k, y] <= 1 and V[s][i, k, y+1] <= 1 and rnd[s][i, k] < .62: V[s][i, k, y] = pid(FL[int((touffe[i, k]*9+rnd[s][i, k]*3) % 8)])
    w = (x-47, z+2); dallage(*w, q, 3); dallage(x-4, z+37, w, 4); LIEUX_R["le dieu endormi"] = (x+3, g+1, z+30, 4); LIEUX_R["arrivee du dieu"] = (x+2, g+1, z+38, 2); print("ruine : dieu", (x+2, z+38), g+1, "cote sud")
def ruines():
    for f in (temple_oublie, rotonde_perdue, dieu_endormi): x, z = f.__defaults__; dedans_(x, z, 60) and f()
