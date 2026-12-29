"""Les hameaux d'Elyshimasi : ils s'alignent le long des sentiers, chacun avec sa placette, ses maisons selon le coin et ses petites constructions."""
from rues import *
import json
TRACES = dict(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sentiers.json"))))
def petit(r, i, c, fn, w, d, recul=2, essais=7, top="o:gazon_frais"):
    """Une petite construction au bord de la rue, tournee vers elle."""
    v = r.cote(i, c); f = -v; rot = (1 if f[0] > 0 else 3) if abs(f[0]) > abs(f[1]) else (2 if f[1] > 0 else 0); o = P(0, 0, 0, rot).at((w-1)//2, 0)
    for e in range(essais):
        q = r.C[i]+v*(r.b+recul+e+.6); x, z = int(round(q[0]))-o[0], int(round(q[1]))-o[1]; p = P(x, 0, z, rot); s = p.rect(-1, -2, w, d)
        if s[0].stop > N-6 or s[1].stop > N-6 or min(s[0].start, s[1].start) < 6 or USED[s].any() or WL[s].any() or S[s].min() < 2: continue
        j = int(np.argmin(np.hypot(r.C[:, 0]-q[0], r.C[:, 1]-q[1]))); p.y = int(np.ceil(r.haut[j]))-1
        if np.abs(H[s]-p.y).mean() > 5: continue
        assise(p, -1, -2, w, d, top); fn(p); USED[p.rect(-1, -1, w, d)] = True
        for b in range(-1, -9, -1):   # un pas japonais jusqu'a la rue
            x, z = p.at(w//2, b); a_, b_ = x-X0, z-Z0
            if RUE[a_, b_]: break
            if not WL[a_, b_] and V[a_, b_, H[a_, b_]+1-Y0] <= 1: T[a_, b_] = pid(PD); USED[a_, b_] = True
        return True
    return False
def potager(p, w=9, d=6):
    """Des planches de legumes entre des allees de terre, une cloture basse, un epouvantail de paille et un arrosoir."""
    for a in range(w):
        for b in range(d):
            bord = a in (0, w-1) or b in (0, d-1); x, z = p.at(a, b); i, k = x-X0, z-Z0; T[i, k] = pid("o:terre_brune" if a % 2 else "o:terre_seche"); USED[i, k] = True
            if bord: p.set(a, 1, b, FO) if not (b == 0 and a == w//2) else None
            elif a % 2: p.set(a, 1, b, ("o:tomates", "o:lavande", "o:vigne", "o:ble_murs")[(a//2) % 4])
    p.libre(w-2, 1, 1, N_("tonneau_ferre")); p.libre(w-2, 1, d-2, N_("panier_osier")); p.set(w//2, 1, d-2, FO); p.set(w//2, 2, d-2, "hay_block[axis=y]"); p.set(w//2, 3, d-2, "carved_pumpkin[facing=north]")
def linge_(p):
    """Deux poteaux et du linge qui seche."""
    [p.box(a, 1, 1, a, 3, 1, f"{POU}[axis=y]") for a in (0, 5)]; [p.set(a, 3, 1, "o:linge[facing=north]" if a % 2 else FO) for a in range(1, 5)]; p.libre(5, 1, 0, N_("panier_osier")); p.libre(0, 1, 0, N_("caisse_fleurie"))
def bois_(p):
    """Un bucher sous un petit toit."""
    [p.box(a, 1, b, a, 3, b, f"{POU}[axis=y]") for a in (0, 5) for b in (0, 2)]; [p.box(a, 1, b, a, 1+(a+b) % 2, b, "stripped_oak_log[axis=z]") for a in range(1, 5) for b in (1, 2)]; [p.set(a, 4, b, dal(TT, b == 3)) for a in range(-1, 7) for b in range(-1, 4)]; p.set(2, 1, 0, "oak_log[axis=y]"); p.libre(3, 1, 0, N_("tonneau_ferre"))
def pressoir(p):
    """Le pressoir a olives : une meule de pierre dans sa cuve, sous un toit porte par quatre piliers."""
    s_abri(p) if 0 else None; p.box(0, 0, 0, 8, 0, 6, PD); [p.box(a, 1, b, a, 4, b, PC) for a in (0, 8) for b in (0, 6)]; [p.set(a, y, b, MO) for a in (0, 8) for b in (0, 6) for y in (1, 4)]; croupe(p, 0, 0, 8, 6, 5, 1); [p.box(a, 5, 1, a, 5, 5, DO) for a in range(1, 8)]
    for a in range(-2, 3):
        for b in range(-2, 3): d = np.hypot(a, b); 1.6 < d < 2.6 and p.set(4+a, 1, 3+b, dal(RG)); d <= 1.6 and p.set(4+a, 1, 3+b, dal("o:marbre"))
    p.box(4, 1, 3, 4, 4, 3, f"{POU}[axis=y]"); p.box(5, 2, 3, 5, 3, 3, "o:marbre"); p.box(6, 2, 3, 7, 2, 3, f"{POU}[axis=x]"); [p.libre(a, 1, b, N_(e)) for a, b, e in ((1, 5, "jarre"), (2, 5, "amphore"), (7, 5, "trio_amphores"), (7, 1, "panier_osier"), (1, 1, "jarre"))]; p.set(4, 4, 1, LPD)
def rive(x, z, r=60):
    """Le point de rivage le plus proche et la direction de la mer (un des quatre cotes)."""
    i, k = I(x, z)
    if not (60 < i < N-60 and 60 < k < N-60): return None
    s = (slice(max(3, i-r), min(N-3, i+r)), slice(max(3, k-r), min(N-3, k+r))); m = (np.abs(S[s]) < 1.2); d = np.where(m, np.hypot(X[s]-x, Z[s]-z), 1e9); a, b = np.unravel_index(np.argmin(d), d.shape); a += s[0].start; b += s[1].start
    if d.min() > 1e8: return None
    n_ = {f: S[min(N-1, max(0, a+16*D4[f][0])), min(N-1, max(0, b+16*D4[f][1]))] for f in NSEW}; f = min(n_, key=n_.get); return a+X0, b+Z0, f
def debarcadere(x, z, L=18, bateaux=1):
    """Un ponton de peche au plus pres : il part de la greve et avance dans l'eau ; des barques et un bateau a l'attache."""
    q = rive(x, z)
    if not q: return
    a, b, f = q; r = NSEW.index(f); p = P(a, 64, b, r); p0 = P(*p.at(-2, 0)[:1], 64, p.at(-2, 0)[1], r)
    creux = 0   # assez long pour atteindre l'eau profonde
    for k in range(-1, -44, -1):
        u, w = p0.at(2, k); i, j = u-X0, w-Z0; creux += 2 < i < N-2 and 2 < j < N-2 and H[i, j] < 60 and not WL[i, j]; L = -k
        if creux >= 12: break
    for k in range(-L, 7):   # le tablier, puis la rampe sur le sable
        for e in range(5):
            u, w = p0.at(e, k); i, j = u-X0, w-Z0
            if not (2 < i < N-2 and 2 < j < N-2): return
            if k > 0 and H[i, j] >= 64: USED[i, j] = True; T[i, j] = pid("spruce_planks"); continue
            p0.set(e, 0, k, "spruce_planks"); p0.box(e, 1, k, e, 4, k, "air"); USED[i, j] = True
            if e in (0, 4) and k <= 0: (k % 6 == 0) and (p0.box(e, int(H[i, j])+1-64, k, e, 1, k, f"{POU}[axis=y]"), p0.set(e, 2, k, LD)); k % 6 and p0.set(e, 1, k, N_("cordage", "east"))
    [p0.set(e, 0, -L-1, "spruce_planks") for e in range(5)]; [p0.libre(e, 1, -L-1, N_("cordage")) for e in (0, 1, 3, 4)]
    [p0.libre(e, 1, k, N_(n)) for e, k, n in ((1, -L+3, "caisse_croix"), (3, -L+7, "tonneau_ferre"), (1, -4, "rouleau_corde"), (3, -5, "panier_osier"))]
    for e, k, t in ((-4, -8, 0), (8, -12, 1), (-5, -15, 2)): u, w = p0.at(e, k); i, j = I(u, w); 0 < i < N and 0 < j < N and H[i, j] < 60 and barque(u, w, t)
    if bateaux: u, w = p0.at(11, -14); i, j = I(u, w); 12 < i < N-12 and 12 < j < N-12 and H[i-8:i+9, j-8:j+9].max() < 60 and bateau(*p0.at(10, -20), r, 17)
def hameau(nom, x, z, trace, noms, themes, mats="terre", centre="puits", petits=(), long=46, cote2=None, place=6):
    """Un hameau sur le sentier « trace », au plus pres de (x, z)."""
    if not (X0+90 < x < X0+N-90 and Z0+90 < z < Z0+N-90): return
    L = np.array(TRACES[trace]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; t = np.arange(0, l[-1], 1.); C = np.stack([np.interp(t, l, L[:, i]) for i in range(2)], 1); i = int(np.argmin(np.hypot(C[:, 0]-x, C[:, 1]-z))); a, b = max(0, i-long), min(len(C)-1, i+long); n0 = len(PORTES)
    cx, cz = C[i]; y = int(np.median(H[int(cx)-X0-4:int(cx)-X0+5, int(cz)-Z0-4:int(cz)-Z0+5])); ronde(int(round(cx)), int(round(cz)), place, y, centre); r1 = Rue(C[a:b:6], 2.0, mats, bord=False, lampes=17)
    if not r1.ok: return
    # une ruelle en travers, dans le sens ou la pente est la plus douce
    e = r1.dir(min(r1.n-1, (i-a)*2)); best = None
    for ang in range(50, 131, 10):
        for s in (1, -1):
            u = np.radians(ang*s); v = np.array((e[0]*np.cos(u)-e[1]*np.sin(u), e[0]*np.sin(u)+e[1]*np.cos(u))); pts = np.array([(cx, cz)+v*k for k in np.arange(place+1, long*.9, 5)]); q = [(int(p_[0])-X0, int(p_[1])-Z0) for p_ in pts]; h = np.array([H[q_] for q_ in q]); mauvais = sum(WL[q_] > 0 or S[q_] < 5 or USED[q_] for q_ in q); note = np.abs(np.diff(h)).sum()+30*mauvais
            if best is None or note < best[0]: best = (note, pts)
    rs = [r1]
    if best[0] < 45: r2 = Rue(best[1], 1.8, mats, bord=False, lampes=17); r2.ok and rs.append(r2)
    m = len(noms)*3//5 if len(rs) > 1 else len(noms); k = borde(r1, noms[:m], 4, themes=themes[:m], gap=5); len(rs) > 1 and borde(rs[1], noms[k:], 3, themes=themes[k:], gap=5)
    for j, (fn, w, d) in enumerate(petits):   # les petites constructions, la ou il reste de la place
        for r in rs[::1 if j % 2 else -1]:
            if any(petit(r, q, c, fn, w, d) for q in range(12+j*9, r.n-8, 9) for c in ((1, -1) if j % 2 else (-1, 1))): break
    print("  hameau", nom, (int(cx), y, int(cz)), "maisons", len(PORTES)-n0, "rues", len(rs)); LIEUX_[nom] = (int(cx), y, int(cz))
LIEUX_ = {}
PUI, SAN, GLO, ABR, THE_, ETA, KIO, FON, TOU, GAR = (s_puits, 5, 5), (s_sanctuaire, 5, 5), (s_gloriette, 7, 7), (s_abri, 9, 5), (s_the, 9, 7), (s_etal, 7, 5), (kiosque, 7, 7), (s_fontaine, 9, 7), (s_tour, 7, 7), (s_garde, 7, 7); POTA, LIN, BUC, PRE, SEC = (potager, 9, 6), (linge_, 6, 3), (bois_, 6, 4), (pressoir, 9, 7), (sechoir, 11, 2)
def hameaux():
    hameau("bambous", 236, 96, "bambous", ("japon_h", "japon", "japon_z", "japon", "japon_h", "japon_z", "japon"), (THE, LOG, LOG, POT, AUB, LOG, LOG), "gravier", "kiosque", (THE_, SAN, POTA, BUC, FON))
    hameau("cerisiers", 218, 306, "cerisiers", ("treille", "japon_h", "petite", "pignon", "japon", "oriel", "petite", "croupe"), (LOG, THE, LOG, HER, LOG, LOG, LOG, LOG), "gravier", "cer_grand", (GLO, POTA, PUI, LIN, SAN))
    hameau("oliviers", -404, 60, "oliviers", ("mas", "mas_b", "petite", "mas", "treille", "mas_b", "pignon"), (LOG, POT, LOG, AUB, LOG, LOG, LOG), "terre", "puits", (PRE, POTA, ABR, LIN, BUC))
    hameau("lac", -276, -140, "lac", ("japon_h", "pecheur", "japon", "pecheur_h", "japon_z", "bois"), (AUB, PEC, LOG, LOG, LOG, LOG), "gravier", "kiosque", (THE_, SEC, SAN, POTA, KIO))
    hameau("prairie", -70, 340, "prairie", ("mas", "treille", "mas_b", "petite", "croupe", "pignon", "bois"), (LOG, PAIN, LOG, LOG, FOR, LOG, LOG), "terre", "oli_rond", (POTA, POTA, PUI, BUC, LIN, ETA))
    hameau("crique", -628, 90, "crique", ("pecheur", "pecheur_h", "pecheur", "mas_b", "pecheur_h", "petite"), (PEC, PEC, PEC, LOG, LOG, LOG), "sable", "puits", (SEC, SEC, ABR, BUC), 40); debarcadere(-655, 92)
    hameau("plage sud", 330, 512, "plage sud", ("pecheur_h", "pecheur", "treille", "pecheur", "pecheur_h"), (AUB, PEC, LOG, PEC, LOG), "sable", "puits", (SEC, ABR, ETA, LIN), 40); debarcadere(352, 520)
    hameau("plage ouest", -250, 488, "plage ouest", ("pecheur", "pecheur_h", "petite", "pecheur", "mas_b"), (PEC, LOG, LOG, PEC, LOG), "sable", "puits", (SEC, ABR, BUC, LIN), 40); debarcadere(-266, 512)
    hameau("lande nord", 455, -300, "lande nord", ("mas_b", "bois", "mas", "petite", "haute"), (LOG, FOR, AUB, LOG, LOG), "terre", "puits", (TOU, SAN, POTA, BUC), 40)
    hameau("cap nord", -268, -470, "cap nord", ("mas_b", "petite", "bois"), (LOG, PEC, LOG), "terre", None, (TOU, SAN, ABR), 34, place=5)
    # au bord des sentiers, loin des maisons : des haltes
