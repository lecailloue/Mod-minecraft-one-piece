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
def bout(r, fn, w, d, sens=1, top="o:gazon_frais", ailes=0):
    """Une construction au bout d'une ruelle, tournee vers elle : le regard s'y arrete. ailes : la largeur a laisser libre devant (les ailes d'un moulin)."""
    if not r.ok: return False
    e = r.C[-1] if sens > 0 else r.C[0]; v = r.dir(r.n-1 if sens > 0 else 0)*sens; f = -v; rot = (1 if f[0] > 0 else 3) if abs(f[0]) > abs(f[1]) else (2 if f[1] > 0 else 0); o = P(0, 0, 0, rot).at((w-1)//2, 0); yr = r.haut[-1 if sens > 0 else 0]
    for g in range(3, 26):
        for c in (0, 2, -2, 4, -4, 7, -7):
            q = e+v*g+np.array((-v[1], v[0]))*c; x, z = int(round(q[0]))-o[0], int(round(q[1]))-o[1]; p = P(x, 0, z, rot); s = p.rect(-1, -2, w, d)
            if s[0].stop > N-10 or s[1].stop > N-10 or min(s[0].start, s[1].start) < 10 or USED[s].any() or WL[s].any() or S[s].min() < 4: continue
            y = int(np.clip(np.median(H[s]), np.ceil(yr)-1-g*.4, np.ceil(yr)-1+g*.4))
            if np.abs(H[s]-y).mean() > 6: continue
            if ailes:
                t = p.rect(-ailes+(w-1)//2, -3, ailes+(w-1)//2, -1)
                if min(t[0].start, t[1].start) < 6 or t[0].stop > N-6 or t[1].stop > N-6 or (V[t][..., y+4-Y0:y+30-Y0] > 1).any() or H[t].max() > y+4: continue
            p.y = y; assise(p, -1, -2, w, d, top); fn(p); USED[p.rect(-1, -1, w, d)] = True
            if ailes: USED[t] = True; NUL[p.rect(-ailes+(w-1)//2, -7, ailes+(w-1)//2, 0)] = True
            x, z = p.at((w-1)//2, -2); d_ = np.hypot(x-e[0], z-e[1]); Rue([tuple(e), ((x+e[0])/2, (z+e[1])/2), (x, z)], 1.6, r.mats, niv=((0, yr), (2, y+1)), bord=False, lampes=0) if d_ > 2 else None; return True
    return False
def moulin_ely(p, h=20):
    """Le moulin blanc du pays : une tour ronde a la chaux qui se resserre, un collier de pierre, une coiffe de tuiles turquoise ; ses ailes tournent."""
    q = p.sub(6, 0, 6); CH, m_ = "o:crepi_blanc", lambda y: 5.3 if y <= 7 else 4.6 if y <= 14 else 3.9
    for a in range(-6, 7):
        for b in range(-6, 7):
            d = np.hypot(a, b); x, z = q.at(a, b); i, k = I(x, z)
            if d < 6.6: T[i, k] = pid(PD if rnd[i, k] < .6 else "o:pave_gris"); q.box(a, 1, b, a, h+9, b, "air")
            for y in range(1, h+1):
                r = m_(y)
                if d < r: q.set(a, y, b, "o:falaise_grise" if y <= 2 and d >= r-1.15 else CH if d >= r-1.15 else "spruce_planks" if y in (7, 14) else "air")
                if y in (7, 14) and r <= d < r+.75: q.set(a, y, b, PC)
            if m_(h)-.2 <= d < m_(h)+1.1: q.set(a, h, b, PC); q.libre(a, h-1, b, dal(PC, True))
            for j in range(6):   # la coiffe
                r = m_(h)+1.1-j*.86
                if d < r and r > 0: q.set(a, h+1+j, b, TT if d < r-.9 or j < 5 else TT); d >= r-.9 and q.libre(a, h+2+j, b, dal(TT))
    q.set(0, h+7, 0, TT); q.set(0, h+8, 0, PIL)
    # la porte, sous un petit auvent ; les fenetres ; le lierre
    q.box(-1, 1, -5, 0, 3, -4, "air"); q.box(-1, 4, -5, 0, 4, -5, DO); [q.box(a, 1, -5, a, 4, -5, PC) for a in (-2, 1)]; [q.set(a, 1, -5, f"o:ely_door[facing=south,half=lower,hinge={c},open=false]") or q.set(a, 2, -5, f"o:ely_door[facing=south,half=upper,hinge={c},open=false]") for a, c in ((-1, "right"), (0, "left"))] if "ely_door" in PORTE_ else None; [q.set(a, 5, -6, dal(TT)) for a in range(-2, 2)]
    for y in (9, 16):
        for f, (dx, dz) in D4.items():
            r = int(m_(y)-.2); y == 16 and f == "north" or [q.set(dx*r, y+j, dz*r, f"o:fenetre[facing={f}]") for j in (0, 1)]
    for f, (dx, dz) in D4.items():
        for c in range(-3, 4):
            for y in range(3, 8+int(rnd[I(*q.at(c, 3))]*7)):
                for r in (4, 5, 6):
                    a, b = dx*r+(c if dz else 0), dz*r+(c if dx else 0)
                    if q.get(a, y, b) <= 1 and "crepi" in PAL[q.get(a-dx, y, b-dz)] and rnd[I(*q.at(a, b))] < .42 and not (f == "north" and -3 < c < 2): q.set(a, y, b, N_("lierre_long" if c % 2 else "lierre_ely", f)); break
    # dedans : l'echelle, les meules, les sacs
    q.box(0, 1, 2, 0, 15, 2, "ladder[facing=north]"); q.box(0, 1, 3, 0, 15, 3, f"{POU}[axis=y]"); q.box(-2, 1, -1, -1, 1, 0, "smooth_stone"); q.box(-2, 2, -1, -1, 2, 0, "smooth_stone_slab[type=bottom]"); q.box(-1, 8, -1, -1, h, -1, f"{POU}[axis=y]"); [q.libre(a, 1, b, o) for a, b, o in ((2, 1, "o:sac"), (3, 0, "o:sac"), (2, 2, "barrel[facing=up]"), (3, -1, "hay_block[axis=x]"), (-3, 1, "o:sac"), (-2, 2, "@barrel"))]; q.libre(1, 6, 0, LPD); q.libre(1, 13, 0, LPD)
    k = int(m_(h-2)); q.box(0, h-2, -k-1, 0, h-2, -1, f"{POU}[axis=z]"); q.set(0, h-2, -k-2, "o:moyeu_moulin[facing=north]"); x, z = q.at(0, -k-2); SAILS.append([x, q.y+h-2, z])
    for a, b, o in ((-5, -5, "hay_block[axis=x]"), (5, -5, "barrel[facing=up]"), (-6, 0, N_("caisse_fleurie")), (4, -6, "o:sac"), (5, -4, "o:sac")): q.libre(a, 1, b, o)
def champs(p, w=19, d=13, sortes=("o:ble_murs",)):
    """Un champ en planches entre deux allees, une cloture basse ouverte devant, un epouvantail, des bottes de paille."""
    for a in range(w):
        for b in range(d):
            x, z = p.at(a, b); i, k = x-X0, z-Z0; bord_ = a in (0, w-1) or b in (0, d-1); al = b == d//2 or a == w//2; T[i, k] = pid("o:terre_seche" if al or bord_ else "o:terre_brune"); USED[i, k] = True
            if bord_: p.set(a, 1, b, FO) if not (b == 0 and abs(a-w//2) < 2) else None
            elif not al: p.set(a, 1, b, sortes[(a//4+(b > d//2)) % len(sortes)])
    p.set(w//2, 1, d//2, FO); p.set(w//2, 2, d//2, "hay_block[axis=y]"); p.set(w//2, 3, d//2, "carved_pumpkin[facing=north]"); [p.set(a, y, b, "hay_block[axis=x]") for a, y, b in ((1, 1, 1), (2, 1, 1), (1, 2, 1), (w-2, 1, d-2))]; p.set(w-2, 1, 1, N_("panier_osier"))
def lavoir(p):
    """Le lavoir : un bassin sous un toit, des dalles tout autour, du linge et des paniers."""
    p.box(0, 0, 0, 8, 0, 6, PD); p.box(2, 0, 2, 6, 0, 4, "water[level=0]"); p.box(2, -1, 2, 6, -1, 4, "o:galets_ely"); [p.box(a, 1, b, a, 4, b, PC) for a in (0, 8) for b in (0, 6)]; [p.set(a, y, b, MO) for a in (0, 8) for b in (0, 6) for y in (1, 4)]; croupe(p, 0, 0, 8, 6, 5, 1); [p.box(a, 5, 1, a, 5, 5, DO) for a in range(1, 8)]
    for a in range(2, 7): x, z = p.at(a, 3); [T.__setitem__(I(*p.at(a, b)), pid("water")) for b in (2, 3, 4)]
    [p.libre(a, 1, b, N_(o)) for a, b, o in ((1, 5, "panier_osier"), (7, 5, "jarre"), (1, 1, "caisse_fleurie"), (7, 1, "tonneau_ferre"))]; p.set(4, 4, 1, LPD); [p.libre(a, 3, 6, "o:linge[facing=south]") for a in (2, 3, 5, 6)]
PORTE_ = "ely_door" if os.path.exists("src/main/resources/assets/onepiecemod/blockstates/ely_door.json") else ""
def hameau(nom, x, z, trace, noms, themes, mats="terre", centre="puits", petits=(), long=54, bouts=(), place=7, ruelles=3):
    """Un hameau sur le sentier « trace », au plus pres de (x, z) : la rue du sentier, des ruelles qui en partent, une construction qui ferme chaque ruelle."""
    if not (X0+90 < x < X0+N-90 and Z0+90 < z < Z0+N-90): return
    L = np.array(TRACES[trace]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; t = np.arange(0, l[-1], 1.); C = np.stack([np.interp(t, l, L[:, i]) for i in range(2)], 1); i = int(np.argmin(np.hypot(C[:, 0]-x, C[:, 1]-z))); a, b = max(0, i-long), min(len(C)-1, i+long); n0 = len(PORTES)
    cx, cz = C[i]; y = int(np.median(H[int(cx)-X0-4:int(cx)-X0+5, int(cz)-Z0-4:int(cz)-Z0+5])); ronde(int(round(cx)), int(round(cz)), place, y, centre); r1 = Rue(C[a:b:6], 2.0, mats, bord=False, lampes=17); r1.mats = mats
    if not r1.ok: return
    # les ruelles : elles partent de la place ou de la rue, la ou la pente est la plus douce, et s'ecartent les unes des autres
    cand = []
    for dep in (0, -24, 24, -40, 40):
        j = int(np.clip((i-a+dep)*2, 4, r1.n-5)); o_ = r1.C[j]; e = r1.dir(j)
        for ang in range(55, 126, 10):
            for s in (1, -1):
                u = np.radians(ang*s); v = np.array((e[0]*np.cos(u)-e[1]*np.sin(u), e[0]*np.sin(u)+e[1]*np.cos(u))); w_ = -.35*s*(1 if ang <= 90 else -1); pts = np.array([o_+v*k+np.array((-v[1], v[0]))*w_*(k/40)**2*18 for k in np.arange(place+1 if dep == 0 else 3, 47, 5)]); q = [(int(p_[0])-X0, int(p_[1])-Z0) for p_ in pts]
                if any(not (20 < q_[0] < N-20 and 20 < q_[1] < N-20) for q_ in q): continue
                h = np.array([H[q_] for q_ in q]); mauvais = sum(WL[q_] > 0 or S[q_] < 6 or USED[max(0, q_[0]-3):q_[0]+4, max(0, q_[1]-3):q_[1]+4].any() for q_ in q[2:]); cand.append((np.abs(np.diff(h)).sum()+30*mauvais+abs(dep)*.08, pts))
    cand.sort(key=lambda c: c[0]); rs, pris = [r1], []
    for note, pts in cand:
        if len(rs) > ruelles or note > 40: break
        if any(np.hypot(pts[None, 2:, 0]-o_[2:, None, 0], pts[None, 2:, 1]-o_[2:, None, 1]).min() < 25 for o_ in pris): continue
        r = Rue(pts, 1.8, mats, bord=False, lampes=17); r.mats = mats
        if r.ok: rs.append(r); pris.append(pts)
    faits = sum(bout(r, *b_) for r, b_ in zip(rs[1:], bouts)); k = 0; reste = list(range(len(noms)))
    for q, r in enumerate(rs):
        part = -(-len(reste)//(len(rs)-q)) if q else -(-len(reste)*(2 if len(rs) > 1 else 5)//5); l_ = reste[:part]; m = borde(r, [noms[u] for u in l_], 4, themes=[themes[u % len(themes)] for u in l_], gap=5); reste = l_[m:]+reste[part:]
    if reste and len(rs) > 1: borde(r1, [noms[u] for u in reste], 4, themes=[themes[u % len(themes)] for u in reste], gap=5)
    for j, (fn, w, d) in enumerate(petits):   # les petites constructions, la ou il reste de la place
        for r in (rs[j % len(rs):]+rs[:j % len(rs)]):
            if any(petit(r, q, c, fn, w, d) for q in range(12+j % 4*9, r.n-8, 9) for c in ((1, -1) if j % 2 else (-1, 1))): break
    print("  hameau", nom, (int(cx), y, int(cz)), "maisons", len(PORTES)-n0, "sur", len(noms), "rues", len(rs), "bouts", faits); LIEUX_[nom] = (int(cx), y, int(cz))
LIEUX_ = {}
PUI, SAN, GLO, ABR, THE_, ETA, KIO, FON, TOU, GAR = (s_puits, 5, 5), (s_sanctuaire, 5, 5), (s_gloriette, 7, 7), (s_abri, 9, 5), (s_the, 9, 7), (s_etal, 7, 5), (kiosque, 7, 7), (s_fontaine, 9, 7), (s_tour, 7, 7), (s_garde, 7, 7); POTA, LIN, BUC, PRE, SEC = (potager, 9, 6), (linge_, 6, 3), (bois_, 6, 4), (pressoir, 9, 7), (sechoir, 11, 2)
BLE, LAV, LEG, VER, LVR, MOU = (lambda p: champs(p, 19, 13), 19, 13), (lambda p: champs(p, 17, 11, ("o:lavande",)), 17, 11), (lambda p: champs(p, 15, 11, ("o:tomates", "o:vigne", "o:ble_murs")), 15, 11), (lambda p: champs(p, 17, 11, ("o:vigne",)), 17, 11), (lavoir, 9, 7), (moulin_ely, 13, 13, 1, "o:gazon_frais", 16)
def hameaux():
    hameau("bambous", 236, 96, "bambous", ("japon_h", "japon", "japon_z", "japon", "japon_h", "japon_z", "japon", "japon_h", "japon_z", "japon", "japon_h", "japon", "japon_z", "japon"), (THE, LOG, LOG, POT, AUB, LOG, LOG, LIB, LOG, LOG, TAI, LOG, LOG, LOG), "gravier", "kiosque", (THE_, SAN, POTA, BUC, FON, LIN, LEG, SAN), bouts=(KIO, (s_portique, 9, 5) if 0 else TOU, SAN))
    hameau("cerisiers", 218, 306, "cerisiers", ("treille", "japon_h", "petite", "pignon", "japon", "oriel", "petite", "croupe", "japon_z", "treille", "japon", "pignon", "petite", "japon_h"), (LOG, THE, LOG, HER, LOG, LOG, LOG, LIB, LOG, PAIN, LOG, LOG, LOG, AUB), "gravier", "cer_grand", (GLO, POTA, PUI, LIN, SAN, LVR, ABR, BUC), bouts=(KIO, GLO, SAN))
    hameau("oliviers", -404, 60, "oliviers", ("mas", "mas_b", "petite", "mas", "treille", "mas_b", "pignon", "mas", "petite", "treille", "mas_b", "croupe", "mas", "petite"), (LOG, POT, LOG, AUB, LOG, LOG, LOG, FOR, LOG, LOG, LOG, LOG, EQU, LOG), "terre", "puits", (PRE, POTA, ABR, LIN, BUC, VER, LVR, LEG), bouts=(PRE, LAV, GLO))
    hameau("lac", -276, -140, "lac", ("japon_h", "pecheur", "japon", "pecheur_h", "japon_z", "bois", "japon", "pecheur", "japon_z", "bois", "japon_h", "pecheur_h"), (AUB, PEC, LOG, LOG, LOG, LOG, THE, PEC, LOG, FOR, LOG, LOG), "gravier", "kiosque", (THE_, SEC, SAN, POTA, KIO, BUC, LIN, LVR), bouts=(KIO, TOU, SAN))
    hameau("prairie", -70, 340, "prairie", ("mas", "treille", "mas_b", "petite", "croupe", "pignon", "bois", "mas", "oriel", "petite", "mas_b", "treille", "boutique", "croupe", "bois", "petite"), (LOG, PAIN, LOG, LOG, FOR, LOG, LOG, EQU, LOG, LOG, LOG, TAI, PAIN, LOG, LOG, LOG), "terre", "oli_rond", (POTA, POTA, PUI, BUC, LIN, ETA, LVR, LEG), bouts=(MOU, BLE, BLE))
    hameau("crique", -628, 90, "crique", ("pecheur", "pecheur_h", "pecheur", "mas_b", "pecheur_h", "petite", "pecheur", "mas", "pecheur_h", "petite"), (PEC, PEC, PEC, LOG, LOG, LOG, PEC, AUB, LOG, LOG), "sable", "puits", (SEC, SEC, ABR, BUC, LIN, POTA), 46, bouts=(TOU, GLO, SAN)); debarcadere(-655, 92)
    hameau("plage sud", 330, 512, "plage sud", ("pecheur_h", "pecheur", "treille", "pecheur", "pecheur_h", "petite", "pecheur", "treille", "pecheur_h", "petite"), (AUB, PEC, LOG, PEC, LOG, LOG, PEC, THE, LOG, LOG), "sable", "puits", (SEC, ABR, ETA, LIN, SEC, POTA), 46, bouts=(KIO, TOU, GLO)); debarcadere(352, 520)
    hameau("plage ouest", -250, 488, "plage ouest", ("pecheur", "pecheur_h", "petite", "pecheur", "mas_b", "pecheur_h", "pecheur", "petite", "mas", "pecheur_h"), (PEC, LOG, LOG, PEC, LOG, AUB, PEC, LOG, LOG, LOG), "sable", "puits", (SEC, ABR, BUC, LIN, SEC, POTA), 46, bouts=(TOU, KIO, SAN)); debarcadere(-266, 512)
    hameau("lande nord", 455, -300, "lande nord", ("mas_b", "bois", "mas", "petite", "haute", "bois", "mas_b", "petite", "mas", "haute"), (LOG, FOR, AUB, LOG, LOG, LOG, LOG, LOG, EQU, LOG), "terre", "puits", (TOU, SAN, POTA, BUC, LIN, ABR), 46, bouts=(MOU, GLO, BLE))
    hameau("cap nord", -268, -470, "cap nord", ("mas_b", "petite", "bois", "mas", "pecheur_h", "petite", "bois", "mas_b"), (LOG, PEC, LOG, AUB, PEC, LOG, FOR, LOG), "terre", None, (TOU, SAN, ABR, BUC, POTA), 42, place=6, bouts=(TOU, GLO, SAN))
    # au bord des sentiers, loin des maisons : des haltes
