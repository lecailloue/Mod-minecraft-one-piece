"""Les finitions de la cite : aucun mur de soutenement nu (piliers, arcs, corniche, verdure), des pelouses fleuries, et le grand escalier sur arcades de la bibliotheque au palais."""
from hameaux import *
def arcs_mur(q, a0, a1, prof, tiers=9):
    """Habille le mur du crayon q de a0 a a1 : des arcs en relief de largeur egale, sur plusieurs etages si le mur est haut."""
    L = a1-a0+1; n = max(1, round(L/8)); bords = [a0+round(i*L/n) for i in range(n+1)]
    for i in range(n):
        s, e = bords[i], bords[i+1]-1; w = e-s-1; d = cintre(w)
        for a in range(s, e+1):
            bas = max(q.h(a, -1)+1, -prof); top = -1
            while top-3 >= bas:
                pied = max(bas, top-tiers+1); q.box(a, pied, -1, a, top, -1, PC)
                if s < a < e: k = d[a-s-1]; q.box(a, pied, -1, a, top-2-k, -1, "air") if top-2-k >= pied else None; [q.set(a, y, 0, RM if (a+y) % 4 == 0 else "o:falaise_claire" if (a*3+y) % 5 < 2 else RG) for y in range(pied, top-1-k)]
                else: q.set(a, pied, -1, MO); q.set(a, top-1-(d[0] if d else 0), -1, MO)
                top = pied-1
        m = (s+e)//2; q.h(m, -1) <= -5 and (q.libre(m, -2, -2, N_("clef_voute")), (i % 2 == 0) and w >= 5 and q.get(m, -4, -1) <= 1 and q.get(m, -6, -1) <= 1 and banniere(q, m, -4, "rose" if i % 4 == 2 else "turquoise"))
    verdure(q, a0, a1, 0, .55, 5, .6)
def habille_murs():
    n = 0
    for x0, z0, x1, z1, y in TERRASSES:
        for f in NSEW:
            q = F(P(x0, y, z0), f, 0, 0, x1-x0, z1-z0); L = (x1-x0 if f in ("north", "south") else z1-z0)+1; ok = []
            for a in range(L):
                X_, Z_ = q.at(a, -1); i, k = X_-X0, Z_-Z0; g = q.h(a, -1); X2, Z2 = q.at(a, 0)
                ok.append(g <= -4 and WL[i, k] == 0 and H[X2-X0, Z2-Z0] == y and all(q.get(a, j, -1) <= 1 or "verdure" in PAL[q.get(a, j, -1)] or "glycine" in PAL[q.get(a, j, -1)] or "moulure_escalier" in PAL[q.get(a, j, -1)] for j in range(-1, max(g, -10), -1)))
            a = 0
            while a < L:
                if not ok[a]: a += 1; continue
                b = a
                while b+1 < L and ok[b+1]: b += 1
                if b-a+1 >= 7: arcs_mur(q, a, b, 30); n += 1
                a = b+1
    print("murs habilles", n)
def pelouses():
    """Des fleurs, des herbes et des touffes sur les pelouses des jardins, par taches ; des massifs au pied des murs."""
    r = np.random.default_rng(77); ids = [pid(q) for q in ("grass_block", "moss_block", "o:gazon_frais", "o:mousse_sol")]; m = np.isin(T, ids) & USED & ~RUE & ~PAS; z = np.zeros((N, N), bool)
    for x0, z0, x1, z1 in ((482, 40, 507, 100), (430, 38, 481, 102), (559, 46, 584, 94)): z[max(0, x0-X0):x1+1-X0, max(0, z0-Z0):z1+1-Z0] = True
    m &= z; taches = noise(X/5, Z/5, 1951); choix = (("marguerites_ely", "campanules", "oeillets", "sol_fleurs_blanc"), ("sol_trefles", "sol_fleurs_rose", "oeillets", "thym"), ("gazon_touffe", "herbe_ely", "sol_brins", "petite_fougere"), ("sol_petales", "petales_ely", "sol_fleurs_mauve", "campanules")); n = 0
    for i, k in zip(*np.nonzero(m)):
        y = int(H[i, k])+1-Y0
        if V[i, k, y] > 1 or V[i, k, y+1] > 1 and "arbre" not in PAL[V[i, k, y+1]]: continue
        mur = any((V[i+a, k+b, y] > 1 and re.search("pierre_creme$|moulure$|falaise", PAL[V[i+a, k+b, y]])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 < i+a < N-1 and 0 < k+b < N-1); u = r.random()
        if mur and u < .62: V[i, k, y] = pid(N_(("buisson_rose", "buisson_ely", "buisson_blanc", "buisson_rose")[int(r.integers(4))])); n += 1
        elif u < .30+.32*taches[i, k]: g = choix[int(np.clip((noise(X[i, k]/9, Z[i, k]/9, 1952)+1)*2, 0, 3))]; V[i, k, y] = pid("o:"+g[int(r.integers(4))]); n += 1
    print("pelouses", n)
def escalier_arcades(x0, z0, w, y0, plan):
    """Une suite de volees et de paliers qui monte vers l'ouest sur des arches de pierre ; plan : (longueur, montee)."""
    p = P(x0, 0, z0, 1); b, y = 0, y0; ys, vol = [], []
    for n, dy in plan:
        for i in range(n): v = y+int((i+1)*dy/n+1e-6); vol.append((v > (ys[-1] if ys else y0), dy > 0, i in (0, n-1))); ys.append(v)
        y += dy
    LB = len(ys); VOLEES.append((p, w, LB))
    for b in range(LB):
        yb = ys[b]; t = b % 8; s = b-t; bas = min(ys[s:min(LB, s+8)]); d = cintre(6)
        for a in range(-1, w+1):
            X_, Z_ = p.at(a, b); i, k = X_-X0, Z_-Z0; g = int(H[i, k]); USED[i, k] = True; WL[i, k] = 0
            if g >= yb: V[i, k, yb+1-Y0:g+2-Y0] = 0; H[i, k] = g = yb-1; U[i, k] = pid(RG); T[i, k] = pid(PC)
            vide = bas-4-d[t-2] if t >= 2 else g; p.box(a, max(g, vide)+1, b, a, yb, b, PC); p.box(a, yb+1, b, a, yb+7, b, "air")
            if 0 <= a < w: p.set(a, yb, b, esc("o:marbre", "south") if vol[b][0] else (PD if (a+b) % 3 else "o:pave_clair"))
            else:
                if vol[b][1]: p.set(a, yb+1, b, PC); vol[b][2] and (p.set(a, yb+2, b, PIL), p.set(a, yb+3, b, LD))
                else: p.set(a, yb+1, b, RAM.replace("north", "east") if b % 4 else PIL); b % 4 or p.set(a, yb+2, b, LD)
        for a, f in ((-2, "east"), (w+1, "west")):   # les flancs : piliers en saillie, corniche rampante, plantes
            X_, Z_ = p.at(a, b); i, k = X_-X0, Z_-Z0; g = int(H[i, k]); USED[i, k] = True
            if t < 2 and g < yb-3: p.box(a, g+1, b, a, bas-3, b, PC); p.set(a, g+1, b, MO); p.set(a, bas-3, b, MO); p.set(a, bas-2, b, esc(PC, f, False))
            g < yb-1 and p.libre(a, yb, b, esc(MO, f, True))
            if g < yb-6 and rnd[i, k] < .4: [p.libre(a, yb-1-j, b, N_("glycine_cascade" if j == 3 and rnd[i, k] < .15 else "verdure_fleurie" if j % 2 else "verdure_a", f)) for j in range(2+int(rnd[i, k]*9))]
    return LB
def montee():
    """Du jardin haut a la bibliotheque, puis au parterre du palais : le grand escalier, a gauche de la bibliotheque."""
    y = 90; V[559-X0:564-X0, 84-Z0:95-Z0, 84-Y0:92-Y0] = 0; volee(P(560, 83, 85, 0), 3, 9, 7); plat(559, 94, 563, 102, 90, PAV, RG, 0)
    for z in range(94, 103): V[558-X0, z-Z0, 91-Y0:94-Y0] = 0
    for z in range(94, 103): P(563, 90, z).set(0, 1, 0, PIL if z in (94, 98, 102) else N_("rambarde", "east")); z in (94, 98, 102) and P(563, 90, z).set(0, 2, 0, LD)
    for x in range(551, 563): P(x, 90, 102).set(0, 1, 0, "air"); P(x, 90, 102).set(0, 2, 0, "air")
    n = escalier_arcades(562, 104, 5, 90, ((12, 0), (11, 11), (4, 0), (11, 11), (4, 0), (12, 12), (9, 0))); print("escalier", 562-n+1)
    for x in range(552, 562): [P(x, 90, 103).set(0, j, 0, "air") for j in (1, 2, 3)]; P(x, 90, 103).set(0, 0, 0, PD); USED[I(x, 103)] = True
    # en haut : le palier rejoint le parterre
    for x in range(500, 509):
        for z in range(101, 104): i, k = I(x, z); g = int(H[i, k]); V[i, k, max(0, min(g, 123)+1-Y0):124-Y0] = pid(PC); V[i, k, 124-Y0] = pid(PD if (x+z) % 3 else "o:pave_clair"); V[i, k, 125-Y0:131-Y0] = 0; USED[i, k] = True; H[i, k] = min(g, 123)
def nettoie(x0=400, x1=720, z0=-215, z1=225):
    """Retire ce qui flotte (eclats de roche dont le sol a ete aplani, lampes sans mur) et prolonge les chaines des lustres jusqu'au plafond."""
    from plantes import P as PL; mou = np.array([i <= 2 or n[2:].split("[")[0] in PL or n[:8] == "o:arbre_" or n[:10] == "o:branche_" or "level=8" in n for i, n in enumerate(PAL)]); s = (slice(max(4, x0-X0), min(N-4, x1-X0)), slice(max(4, z0-Z0), min(N-4, z1-Z0))); W = V[s]; h = H[s]; v = ~mou[W]; v |= (np.arange(NY)+Y0)[None, None, :] <= h[..., None]
    l, n = nd.label(v, structure=np.ones((3, 3, 3))); c = np.bincount(l.ravel()); g = int(np.argmax(c[1:]))+1; ob = nd.find_objects(l); ote = 0
    for i in range(1, n+1):
        if i == g or c[i] > 60: continue
        o = ob[i-1]; q = l[o] == i; noms = [PAL[k] for k in np.unique(W[o][q])]
        if any(re.search("lotus|lily|nenuphar|barque", e) for e in noms): continue
        ch = [e for e in noms if e.startswith("chain")]
        if ch:
            a, b, y = (int(t.start) for t in o); y = int(o[2].stop)
            for j in range(y, min(NY, y+16)):
                if W[a, b, j] > 1: W[a, b, y:j] = pid(ch[0]); break
            continue
        W[o][q] = 0; ote += 1
    print("flottants otes", ote)
def embellir(): montee(); habille_murs(); nettoie(); pelouses()
