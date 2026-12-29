"""Les rues d'Elyshimasi et les parcelles : une rue suit une ligne, sa pente monte par demi-marches ; les maisons s'alignent de chaque cote, a la hauteur de leur porte."""
from monuments import *
MATS = {"pave": ("o:pave_gris", "o:pave_gris", "o:pave_clair", PD, "o:pave_clair"), "ruelle": ("o:pave_gris", PD, "o:pave_gris", "o:mousse_sol", "o:pave_gris"), "terre": ("o:terre_brune", "o:gravier_ely", "o:terre_seche", "o:terre_brune", PD), "sable": ("o:sable_ely", "o:sable_humide", "spruce_planks", "o:sable_ely", "o:gravier_ely"), "gravier": ("o:gravier_ely", "o:gravier_ratisse", "o:gravier_ely", PD, "o:mousse_sol")}
RUES, VIDES = [], []
def lisse_(P_, m):
    q = np.pad(P_, ((40, 40), (0, 0)), "reflect", reflect_type="odd"); return np.stack([nd.gaussian_filter1d(q[:, i], m) for i in range(2)], 1)[40:-40]
class Rue:
    def __init__(s, pts, w=2.6, mats="pave", niv=(), bord=True, lampes=15, pente_=.25):
        """niv : (rang du point, hauteur du dessus du sol) imposes ; ailleurs la rue suit le terrain."""
        from scipy.spatial import cKDTree
        P_ = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; t = np.arange(0, l[-1]+.01, .5); C = np.stack([np.interp(t, l, P_[:, i]) for i in range(2)], 1); C = lisse_(C, 7) if len(P_) > 2 else C; s.C, s.w, s.n = C, w, len(C); ii, kk = np.rint(C[:, 0]).astype(int)-X0, np.rint(C[:, 1]).astype(int)-Z0; s.ok = ii.min() > 24 and kk.min() > 24 and ii.max() < N-24 and kk.max() < N-24
        s.haut = np.zeros(len(C))
        if not s.ok: return
        h = nd.gaussian_filter1d(H[ii, kk]+1.+.5*DEMI[ii, kk], 11, mode="nearest"); h = np.maximum(h, 65.)
        fixe = [(int(np.argmin(np.hypot(C[:, 0]-P_[r, 0], C[:, 1]-P_[r, 1]))), y) for r, y in niv]
        for i, (a, b) in enumerate(zip(ii, kk)):   # une rue qui en croise une autre prend sa hauteur
            if RUE[a, b]: fixe.append((i, float(RL[a, b])))
        lo, hi = np.full(len(C), -1e3), np.full(len(C), 1e3)
        for r, y in fixe: d = np.abs(np.arange(len(C))-r)*pente_; lo = np.maximum(lo, y-d); hi = np.minimum(hi, y+d)
        h = np.clip(h, lo, np.maximum(lo, hi)); hu, hl = h.copy(), h.copy()
        for q in range(1, len(h)): hu[q] = max(hu[q], hu[q-1]-pente_); hl[q] = min(hl[q], hl[q-1]+pente_)
        for q in range(len(h)-2, -1, -1): hu[q] = max(hu[q], hu[q+1]-pente_); hl[q] = min(hl[q], hl[q+1]+pente_)
        s.haut = h = (hu+hl)/2; k = cKDTree(C); a0, a1, b0, b1 = ii.min()-12, ii.max()+13, kk.min()-12, kk.max()+13; sl = (slice(max(0, a0), a1), slice(max(0, b0), b1)); d, q = k.query(np.stack([X[sl], Z[sl]], -1)); w_ = w*(1+.10*noise(X[sl]/6, Z[sl]/6, 1802)); L = np.rint(h[q]*2)/2; lib = ~USED[sl] & (WL[sl] == 0); m = lib & (d < w_); b = lib & (d >= w_) & (d < w_+1.0) & bord; f = np.clip((d-w_-1)/5., 0, 1); cote = lib & (d >= w_+bord) & (d < w_+6)
        h2, dm = H[sl], DEMI[sl]; cur = h2+1+.5*dm; L2 = np.where(m | b, L, np.rint((h[q]*(1-f)+cur*f)*2)/2); a = m | b | cote; vieux = h2.copy(); h2[a] = (np.floor(L2[a])-1).astype(np.int16); dm[a] = L2[a] % 1 > 0
        for i, j in zip(*np.nonzero(a & (vieux > h2))): V[sl][i, j, h2[i, j]+1-Y0:vieux[i, j]+1-Y0] = 0
        for i, j in zip(*np.nonzero(m | b)): V[sl][i, j, h2[i, j]+1-Y0:h2[i, j]+6-Y0] = 0
        n_ = np.clip((.5+.55*noise(X[sl]/2.3, Z[sl]/2.3, 1803)+.5*(rnd[sl]-.5))*5, 0, 4).astype(int); M = np.array([pid(e) for e in MATS[mats]], np.uint16); T[sl][m] = M[n_[m]]; T[sl][b] = pid(PC) if mats == "pave" else pid(PD); U[sl][a] = pid(RG); USED[sl] |= m | b; RUE[sl] |= m | b; RL[sl] = np.where(m | b, L, RL[sl])
        if mats == "pave" and w > 2.8:   # un ruban de mosaique au milieu, des rosaces de loin en loin
            u = q*.5 % 17; T[sl][m & (d < 1.3) & (np.abs(u-8.5)+d < 2.3)] = pid("o:mosaique_turquoise"); T[sl][m & (np.abs(np.abs(u-8.5)+d-3) < .55)] = pid("o:mosaique_creme")
        s.b = w+(1 if bord else 0); RUES.append(s); s.lampes(lampes, mats) if lampes else None
    def dir(s, i): e = s.C[min(i+3, s.n-1)]-s.C[max(i-3, 0)]; return e/max(1e-6, np.hypot(*e))
    def cote(s, i, c): e = s.dir(i); return np.array((-e[1], e[0]))*c
    def lampes(s, pas, mats):
        for r, i in enumerate(range(8, s.n-6, int(pas*2))):
            c = 1 if r % 2 else -1; v = s.cote(i, c); x, z = np.rint(s.C[i]+v*(s.b+.9)).astype(int); a, b = I(x, z)
            if USED[a, b] or WL[a, b] or V[a, b, H[a, b]+1-Y0:H[a, b]+6-Y0].any(): continue
            f = ("west" if v[0] > 0 else "east") if abs(v[0]) > abs(v[1]) else ("north" if v[1] > 0 else "south"); H[a, b] = int(np.ceil(s.haut[i]))-1; DEMI[a, b] = False; T[a, b] = pid(PC); USED[a, b] = True; p = P(x, int(H[a, b]), z)
            if mats in ("pave", "ruelle"): p.set(0, 1, 0, SPI); p.set(0, 2, 0, N_("lampadaire_potence", f)); p.set(0, 3, 0, N_("lampadaire_potence", f)); p.set(0, 4, 0, N_("lampadaire_bras", f))
            else: p.set(0, 1, 0, N_("lanterne_pierre", f)); p.set(0, 2, 0, N_("lanterne_pierre_haut", f))
def assise(p, a0, b0, a1, b1, top="o:gazon_frais", bord=7):
    """Met une parcelle a niveau ; autour, le terrain la rejoint en talus, retenu par un muret quand la pente est forte."""
    s = p.rect(a0, b0, a1, b1); g = (slice(max(0, s[0].start-bord), s[0].stop+bord), slice(max(0, s[1].start-bord), s[1].stop+bord)); y = p.y; x0, x1, z0, z1 = s[0].start+X0, s[0].stop-1+X0, s[1].start+Z0, s[1].stop-1+Z0
    d = np.hypot(np.maximum(np.maximum(x0-X[g], X[g]-x1), 0), np.maximum(np.maximum(z0-Z[g], Z[g]-z1), 0)); lib = ~USED[g] & (WL[g] == 0); h = H[g]; v0 = h.copy(); m = lib & (d == 0); c = lib & (d > 0) & (d <= bord); h[m] = y; h[c] = np.rint(np.clip(h, y-1.1*d, y+1.1*d)[c]).astype(np.int16); DEMI[g] &= ~(m | (c & (h != v0)))
    for i, k in zip(*np.nonzero((m | c) & (v0 > h))): V[g][i, k, h[i, k]+1-Y0:v0[i, k]+1-Y0] = 0
    T[g][m] = pid(top); U[g][m] = pid("o:terre_profonde")
RATES = {}
def lot(r, i, c, nom, theme=LOG, recul=1, essais=5, dims=None, **k):
    """Pose une maison du cote c de la rue r, a l'echantillon i. Rend sa largeur, ou 0 si la place est prise."""
    v = r.cote(i, c); f = -v; rot = (1 if f[0] > 0 else 3) if abs(f[0]) > abs(f[1]) else (2 if f[1] > 0 else 0); w, d = dims or MODELES_[nom][:2]; mir = bool(rnd[I(*r.C[i])] < .5) if "boutique" not in nom else False; por = MODELES_[nom][7] == "porche" or "treille" in MODELES_[nom][8] or "tourelle" in MODELES_[nom][8]; recul = max(recul, 3 if por else 1); opt = MODELES_[nom][8]; larg = w-1+(4 if "appentis" in opt else 0)+(2 if "tourelle" in opt else 0)
    for e in range(essais):
        q = r.C[i]+v*(r.b+recul+e+.6); o = P(0, 0, 0, rot, mir).at((w-1)//2, 0); x, z = int(round(q[0]))-o[0], int(round(q[1]))-o[1]; p = P(x, 0, z, rot, mir); s = p.rect(-1, -recul+(1 if recul > 1 else 0), larg+1, d); 
        if s[0].stop > N-6 or s[1].stop > N-6 or min(s[0].start, s[1].start) < 6 or USED[s].any() or WL[s].any() or S[s].min() < 3: RATES["pris" if USED[s].any() else "eau"] = RATES.get("pris" if USED[s].any() else "eau", 0)+1; continue
        da = 2 if "boutique" in opt or "tourelle" in opt else (w-1)//2; X_, Z_ = p.at(da, -recul); j = int(np.argmin(np.hypot(r.C[:, 0]-X_, r.C[:, 1]-Z_))); y = int(np.ceil(np.rint(r.haut[j]*2)/2))-1; h = H[s]
        if np.abs(h-y).mean() > 8.5: RATES['pente'] = RATES.get('pente', 0)+1; continue
        p.y = y; assise(p, -1, -recul+1, larg+1, d); f_ = pose_maison(p, nom, theme, recul, **({"d": d} if 0 else {}), **k); reserve(p, larg, d); chemin_porte(p, r); r0 = np.random.default_rng(abs(x*7+z*3)); cour_(p, w, recul, PORTES[-1][0], r0); return w+(4 if "appentis" in opt else 0)
    return 0
def reserve(p, w, d): USED[p.rect(0, 0, w, d-1)] = True
PORTES = []
def chemin_porte(p, r, larg=2):
    """Le pas de la porte jusqu'a la rue."""
    a0 = next((a for a in range(0, 24) if "ely_door" in PAL[p.get(a, 1, 0)] or "ely_door" in PAL[p.get(a, 1, 3)]), 3); PORTES.append((a0, p.x, p.y, p.z))
    n, L = 0, None
    for b in range(-1, -14, -1):
        q = [(x-X0, z-Z0) for x, z in (p.at(a, b) for a in range(a0, a0+larg))]
        if all(RUE[k] for k in q): L = float(np.mean([RL[k] for k in q])); break
        n += 1
    for b in range(-1, -n-1, -1):
        v = p.y+1 if L is None else float(np.clip(p.y+1, np.rint(L*2)/2-.5*(n+b+1), np.rint(L*2)/2+.5*(n+b+1)))
        for a in range(a0, a0+larg):
            x, z = p.at(a, b); i, k = x-X0, z-Z0
            if RUE[i, k] or WL[i, k]: continue
            v_ = int(H[i, k]); H[i, k] = int(np.floor(v))-1; DEMI[i, k] = v % 1 > 0; V[i, k, H[i, k]+1-Y0:max(p.y+4, v_+1)-Y0] = 0; T[i, k] = pid("o:pave_clair" if (a+b) % 3 else PD); U[i, k] = pid(RG); USED[i, k] = True; PAS[i, k] = True
PAS = np.zeros((N, N), bool)     # les pas de porte : ils gardent leurs demi-marches
def borde(r, noms, t0=6, t1=None, cotes=(1, -1), gap=2, themes=(), recul=1):
    """Aligne des maisons le long d'une rue, des deux cotes, dans l'ordre donne."""
    if not r.ok: return 0
    t1 = t1 or r.n/2-6; pos = {c: t0+(0 if c == cotes[0] else 5) for c in cotes}; k = 0; th = list(themes)
    while k < len(noms):
        c = min(pos, key=pos.get)
        if pos[c] > t1: break
        nom = noms[k]; w = MODELES_[nom][0]+(4 if "appentis" in MODELES_[nom][8] else 0); i = int((pos[c]+w/2)*2)
        if i >= r.n-4:
            pos[c] = 1e9
            if min(pos.values()) > 1e8: break
            continue
        g = lot(r, i, c, nom, (themes[k] if k < len(themes) and themes[k] is not None else LOG), recul)
        if g: pos[c] += g+gap; k += 1
        else: pos[c] += 3
    if k < len(noms): print("   rue pleine :", k, "maisons sur", len(noms), RATES)
    return k
def ronde(x, z, r, y, centre="fontaine"):
    """Une place ronde : pave, anneaux de mosaique, bordure creme."""
    d = np.hypot(X-x, Z-z)*(1+.03*noise(X/9, Z/9, 1291)); m = (d < r+.5) & ~USED; H[m] = y; DEMI[m] = False; V[m] = 0; WL[m] = 0; pave(m, "o:pave_gris", "o:pave_gris", "o:pave_clair", PD); a = np.arctan2(Z-z, X-x); RUE[m] = True; RL[m] = y+1
    c = r*.5; T[m & (np.abs(d-c-1.3*np.cos(6*a)) < 1.0)] = pid("o:mosaique_turquoise"); T[m & (np.abs(d-c+1.6-1.3*np.cos(6*a)) < .6)] = pid("o:mosaique_creme"); T[m & (np.abs(d-r*.8) < .55)] = pid("o:mosaique_creme"); T[m & (d > r-.6)] = pid(PC); e = ~m & (d >= r+.5) & (d < r+7) & ~USED & (WL == 0); v0 = H.copy(); H[e] = np.rint(np.clip(H, y-1.1*(d-r), y+1.1*(d-r))[e]).astype(np.int16); DEMI[e & (H != v0)] = False
    for i, k in zip(*np.nonzero(e & (v0 > H))): V[i, k, H[i, k]+1-Y0:v0[i, k]+1-Y0] = 0
    if centre == "fontaine": fontaine_place(P(x, y, z))
    elif centre == "puits": s_puits(P(x-2, y, z-2))
    elif centre == "kiosque": kiosque(P(x-3, y, z-3))
    elif centre: arbre_place(x, z, y, centre)
def arbre_place(x, z, y, nom):
    p = P(x, y, z); [p.set(i, 1, j, MO if abs(i)+abs(j) == 4 else PC) for i in range(-2, 3) for j in range(-2, 3) if max(abs(i), abs(j)) == 2]; [(p.set(i, 1, j, "o:gazon_frais"), (i or j) and p.set(i, 2, j, N_("buisson_rose" if (i+j) % 2 else "buisson_blanc"))) for i in (-1, 0, 1) for j in (-1, 0, 1)]; USED[p.rect(-2, -2, 2, 2)] = True; arbre_ici(nom, x, z, y+2)
    for a, b, f in ((-3, 0, "west"), (3, 0, "east"), (0, -3, "north"), (0, 3, "south")): [p.libre(a+(k if a == 0 else 0), 1, b+(k if b == 0 else 0), N_("banc_dos", f)) for k in (0, 1)]
