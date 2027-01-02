"""L'interieur de l'arbre colossal : la ou pousse le vieil arbre (VieilArbre.java, world/CoeurArbre.java). Pose par ajouts.py, une fois l'ile finie.
En bas, le creux : des racines d'or partent du tertre et grimpent aux parois ; un bassin de seve ; les maisons du petit peuple. Une racine monte a la galerie, une autre a la chambre des vieux livres ;
un escalier tourne dans la cheminee de lumiere, autour du coeur de seve, jusqu'a la branche ou l'on marche, puis jusqu'au nid, tout en haut, ou pousse le gland d'or.
Repere : a vers l'est, b vers le sud, y = 0 le sol (bloc 87) ; le milieu est (444, -132)."""
import numpy as np
from flore import *
from kit import ob, po, PS, PM, LAN, LAP, drap
CX, CY, CZ = 444, 87, -132; R, HAUT = 30, 64; EC, BC, BL = "o:ecorce_colosse", "o:bois_coeur", "o:bois_coeur_lisse"; r = np.random.default_rng(145)
NSEW_ = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}; PORTES = (np.pi, np.pi/2, .10)
def ang(t, q): return (t-q+np.pi) % (2*np.pi)-np.pi
def arbre():
    i0, k0 = I(CX-R, CZ-R); W = V[i0:i0+2*R+1, k0:k0+2*R+1, CY-1:CY-1+HAUT]; ax = np.arange(-R, R+1); A, B, Y = np.meshgrid(ax, ax, np.arange(-1, HAUT-1), indexing="ij"); A2, B2 = A[..., 0], B[..., 0]; th = np.arctan2(B, A); rr = np.hypot(A, B); t2, r2 = th[..., 0], rr[..., 0]
    dedans = lambda a, y, b: -R <= a <= R and -R <= b <= R and -1 <= y < HAUT-1
    def get(a, y, b): return int(W[a+R, b+R, y+1]) if dedans(a, y, b) else 0
    def met(a, y, b, n): W[a+R, b+R, y+1] = pid(n) if isinstance(n, str) else n
    DECOR = np.array([i <= 1 or m.startswith(("o:feuilles_tombees", "o:lierre", "o:liane", "o:grappe", "o:rai_", "o:champi", "o:grand_champi", "o:fougere", "o:touffe", "o:lanterne_fort", "light[")) for i, m in enumerate(PAL)]+[False]*4000); vide = lambda a, y, b: bool(DECOR[get(a, y, b)]); plein = lambda a, y, b: get(a, y, b) > 1 and not DECOR[get(a, y, b)]
    Rb = lambda y: 10.6+20.5*np.exp(-np.maximum(y, 0)/10.5); lob = lambda t, y: (.17*np.exp(-np.maximum(y, 0)/13)+.045)*(.55*np.cos(6*t+.6+y*.02)+.35*np.cos(11*t+2+y*.03)+.30*np.cos(17*t+1))
    creux = lambda t, y: np.minimum(21.5, Rb(y)*(1+.6*lob(t, y))-3.8)*np.where(y > 20, np.sqrt(np.maximum(0, 1-((y-20)/8.)**2)), 1)   # la paroi, comme dans repaires.colosse
    bois = lambda a, b: EC+("_x" if abs(a) > abs(b) else "_z")
    # ------------------------------------------------------------ on debarrasse : les pierres, les feux et les herbes d'avant
    q = (rr < 22.5) & (Y >= 1) & (Y <= 3) & ~np.isin(W, [i for i, m in enumerate(PAL) if m.startswith(("o:ecorce", "o:lierre", "o:liane", "o:grappe", "o:rai_"))]); W[q & (W > 1)] = 1
    # le bois du dedans est plus clair que l'ecorce
    EQ = {pid(EC+q): pid(BC+q) for q in ("", "_x", "_z")}; m = (Y >= 1) & (Y <= 28) & (rr < creux(th, np.minimum(Y, 20.))+2.3) & (rr < Rb(Y)*(1+lob(th, Y))-1.2) | (Y >= 19) & (Y <= 46) & (np.hypot(A-3, B-2) < 8.6) & (rr < Rb(Y)*(1+lob(th, Y))-1.2)
    AIR = ((W <= 1) | DECOR[np.minimum(W, len(DECOR)-1)]) & ((Y >= 1) & (Y <= 28) & (rr < creux(th, np.minimum(Y, 20.))+.8) | (np.hypot(A-3, B-2) < 6) & (Y > 20) & (Y < 47)); m |= nd.binary_dilation(AIR, np.ones((3, 3, 3)))
    for e_, b_ in EQ.items(): W[m & (W == e_)] = b_
    # ------------------------------------------------------------ le sol : dix racines partent du tertre, la seve court dedans
    RAC = [-2.72, -2.30, -1.90, -1.30, -.88, -.42, .52, .98, 2.06, 2.58]; cote = np.full(A2.shape, 99.); quel = np.zeros(A2.shape, int)
    for k, t0 in enumerate(RAC):
        tk = t0+.16*np.sin(r2*.34+k*1.7)*np.minimum(1, r2/8); d = np.abs(ang(t2, tk))*r2; d = np.where(np.abs(ang(t2, tk)) < 1.4, d, 99)
        if k % 2: d = np.minimum(d, np.where(r2 > 9, np.abs(ang(t2, tk+.021*(r2-9)))*r2, 99)+.25)   # une sur deux se partage
        quel = np.where(d < cote, k, quel); cote = np.minimum(cote, d)
    n1 = noise(A2/3.1+7, B2/3.1, 1451); n2 = noise(A2/7., B2/7.+3, 1452); sol = W[:, :, 1].copy(); larg = 1.75-.035*r2; cor = (r2 <= 21.8) & (H[i0:i0+2*R+1, k0:k0+2*R+1] == CY)
    sr, rs = pid("o:sol_racines"), pid("o:racine_seve"); terre = cor & ((r2 < 11.5+3.2*n2) | (n1 > .18)); sol[terre] = sr; q = cor & (cote < larg); sol[q] = sr; sol[cor & (cote < .95)] = rs
    an = np.abs(r2-8.2+.5*n1); sol[cor & (an < .62) & (hsh(np.floor(t2*9), np.zeros_like(t2), 1453) < .80)] = rs; sol[r2 < 3.4] = np.where(r.random((r2 < 3.4).sum()) < .55, rs, sr); W[:, :, 1] = sol
    # ------------------------------------------------------------ les memes racines grimpent aux parois, gonflees de seve
    for k, t0 in enumerate(RAC):
        for y in range(1, 27):
            c = creux(t0, y); pr = 1.3+4.6*np.exp(-(y-1)/1.7) if y < 10 else 1.2; tk = t0+.16*np.sin(c*.34+k*1.7)+.05*np.sin(y*.5+k); d = np.abs(ang(t2, tk))*np.maximum(r2, 1); m = (d < (1.5 if y < 4 else 1.15)) & (r2 > c-pr) & (r2 < c+1.5) & (r2 > 4); L = W[:, :, y+1]
            m &= (L <= 1) | DECOR[L]; L[m] = pid(EC); s = (d < .6) & (r2 > c-pr) & (r2 < c-pr+1.3) & m; L[s] = rs if (y*7+k*3) % 11 < 8 else pid(EC)
    # ------------------------------------------------------------ un escalier de racine, qui tourne : h monte d'un demi-bloc a la fois
    def vis(cx, cy, t0, sens, h0, h1, rin, rout, bord=True, paroi=False, palier=(), pied=1.9):
        """rin(h), rout(h) : ses deux bords. Rend ou il finit (l'angle)."""
        hs, ts, h, t = [], [], h0, t0
        while h < h1-1e-6:
            hs.append(h); ts.append(t); dt = .02; t += dt; g = rin(h); h += 0 if any(p0 <= t-t0 <= p0+l for p0, l in palier) else dt*g/2.04
            if h >= h1: hs.append(h1); ts.append(t)
        hs, ts = np.array(hs), np.array(ts); dx, dz = A2-cx, B2-cy; rs_ = np.hypot(dx, dz); ph = (np.arctan2(dz, dx)-t0)*sens % (2*np.pi); cel = {}
        for tour in range(int((ts[-1]-t0)/6.283)+1):
            for i, k in np.argwhere(rs_ < 26):
                u = ph[i, k]+6.28318*tour
                if u > ts[-1]-t0: continue
                h = float(np.interp(u+t0, ts, hs)); g, o_ = rin(h), rout(h, u*sens+t0)
                if g-.55 <= rs_[i, k] <= o_: cel.setdefault((int(i), int(k)), []).append((np.floor(h*2+.5)/2, rs_[i, k]-g, o_-rs_[i, k]))
        for (i, k), L in cel.items():   # d'abord on creuse
            for h, w, v in L: j = int(np.ceil(h)); W[i, k, j+1:j+5] = 1
        for (i, k), L in cel.items():
            for h, w, v in L:
                a, b = i-R, k-R; j = int(np.ceil(h)); demi = h % 1 > .2; haut = j-1   # le dessus de la marche est a h
                W[i, k, haut+1] = pid(dal(BL)) if demi else pid(BL); ep = pied+(1.4 if paroi and v < 1.6 else 0)+.5*float(noise(np.array(a/2.3), np.array(b/2.3+h), 1460))
                for q in range(1, int(round(ep))+(1 if demi else 0)+1):
                    y = haut-q
                    if y < 1: break
                    if W[i, k, y+1] <= 1 or DECOR[W[i, k, y+1]]: W[i, k, y+1] = pid(BC)
                if bord and w < .5: W[i, k, haut+1] = pid(bois(b, a)); W[i, k, haut+2] = pid(dal(EC)) if demi else pid(bois(b, a))
        return ts[-1]*sens if sens > 0 else t0-(ts[-1]-t0)
    G1, G2, CREUSE = 10, 18, 1.15   # les planchers de la galerie et de la chambre des livres
    # la galerie : un anneau de planches, son rebord de racine, ses consoles
    m = (Y >= 11) & (Y <= 16) & (rr < creux(th, Y.astype(float))+CREUSE) & (rr < Rb(Y)*(1+lob(th, Y))-2.2) & np.isin(W, [pid(BC+q) for q in ("", "_x", "_z")]); W[m] = 1   # la galerie mord un peu dans la paroi
    c11 = creux(t2, 11.)+1; rim = 8.7+.45*n1; L = W[:, :, G1+1]; an = (r2 >= rim) & (r2 <= c11+1.2); m = an & ((L <= 1) | DECOR[L]); u_ = np.floor(t2*12).astype(int); pl = hsh(u_, np.floor(r2/3.+u_*.37).astype(int), 1454) < .20; L[m] = np.where(pl, pid(BL), pid(PM))[m]; e = m & (r2 < rim+1.2); L[e] = np.where(np.abs(A2) > np.abs(B2), pid(EC+"_z"), pid(EC+"_x"))[e]
    L = W[:, :, G1]; m = (r2 >= rim-.1) & (r2 < rim+1.5) & ((L <= 1) | DECOR[L]); L[m] = pid(EC)
    for k in range(11):
        t = k/11*6.283+.28
        for y in range(4, G1): g = creux(t, y)-(y-3.6)**1.55*.36; d = np.abs(ang(t2, t))*np.maximum(r2, 1); L = W[:, :, y+1]; m = (d < .8) & (r2 > max(rim.min(), g-.4)) & (r2 < creux(t, y)+1) & ((L <= 1) | DECOR[L]); L[m] = pid(EC)
    # la chambre des livres : un plancher perce autour de la cheminee
    sx, sz = 3, 2; rs2 = np.hypot(A2-sx, B2-sz); c19 = creux(t2, 19.); L = W[:, :, G2+1]; m = (r2 <= c19+1.2) & (rs2 > 3.45) & ((L <= 1) | DECOR[L]); pl = hsh(A2, np.floor(B2/4.+A2*.37).astype(int), 1455) < .20; L[m] = np.where(pl, pid(BL), pid(PM))[m]; L = W[:, :, G2]; m = (r2 <= c19+1) & (rs2 > 3.45) & (rs2 < 4.7) & ((L <= 1) | DECOR[L]); L[m] = pid(EC)
    # la cheminee : on l'elargit, on referme sa paroi tout en haut
    m = (np.hypot(A-sx, B-sz) < 6.5) & (Y >= 19) & (Y <= 46) & (Y > 18); dur = m & (W > 1); W[dur] = 1; RS = np.hypot(A-sx, B-sz); m = (RS >= 6.5) & (RS < 8.0) & (Y >= 27) & (Y <= 45) & ((W <= 1) | DECOR[np.minimum(W, len(DECOR)-1)]); W[m & ~((Y >= 34) & (Y <= 37) & (np.abs(ang(np.arctan2(B-sz, A-sx), np.pi-.1)) < .9))] = pid(EC)
    # la chambre du coeur : a l'ouest, elle donne sur la branche
    TW = np.pi-.42; S_ = A*np.cos(TW)+B*np.sin(TW); W_ = -A*np.sin(TW)+B*np.cos(TW); m = (rr < 9.3) & (Y >= 34) & (Y <= 38) & (RS >= 6.0) & (A < 1); W[m] = 1; L = W[:, :, 34]; m = (r2 < 10.4) & (rs2 > 3.45) & ((L <= 1) | DECOR[L]); L[m] = pid(BL); m = (r2 < 9.3) & (A2 < 1) & (rs2 > 6.); L[m] = np.where(hsh(B2, np.floor(A2/4.+B2*.37).astype(int), 1456) < .20, pid(BL), pid(PM))[m]
    m = (S_ > 5) & (S_ < 15) & (np.abs(W_) < 2.6) & (Y >= 34) & (Y <= 37+(np.abs(W_) < 1.4)); W[m] = 1; L = W[:, :, 34]; m = (S_[..., 0] > 5) & (S_[..., 0] < 15) & (np.abs(W_[..., 0]) < 3) & (L <= 1); L[m] = pid(EC+"_x"); m = (rr < 10.6) & (Y == 39) & (RS > 3.4) & (W <= 1); W[m] = pid(EC)
    # le nid : un plancher pose dans la fourche des grandes branches
    N4 = 46; L = W[:, :, N4+1]; d = np.hypot(A2+.5, B2-.5)+1.0*n1; m = (d < 9.4) & (rs2 > 3.45) & ((L <= 1) | DECOR[np.minimum(L, len(DECOR)-1)] | np.array([x.startswith("o:feuilles_") for x in PAL]+[False]*4000)[L]); L[m] = np.where(hsh(A2, np.floor(B2/4.+A2*.37).astype(int), 1457) < .20, pid(BL), pid(PM))[m]; nid = m.copy(); L = W[:, :, N4]; e = m & (d > 7.2) | m & (rs2 < 4.7); L[e & (L <= 1)] = pid(EC+"_x")
    for y in range(N4+1, N4+6): L = W[:, :, y+1]; q = nid & (L > 1); L[q & np.array([x.startswith("o:feuilles_") for x in PAL]+[False]*4000)[L]] = 1
    f1 = vis(0, 0, -.40, -1, 1., 11., lambda h: float(np.minimum(21.5, Rb(h+2.5)-3.8))-3.5, lambda h, t: float(creux(np.array(t), np.array(h+2.)))+.5, paroi=True)
    f2 = vis(0, 0, .42, -1, 11., 19., lambda h: float(np.minimum(21.5, Rb(h+2.5)-3.8))*(1 if h < 17.6 else .97)-3.0, lambda h, t: float(creux(np.array(t), np.array(min(h+1.5, 20.))))+.5, paroi=True)
    F0 = .55; u34 = 15*2.04/3.9; f3 = vis(sx, sz, F0, 1, 19., 47., lambda h: 3.9, lambda h, t: 6.5, palier=((u34, .5),)); print("  escaliers : ils finissent a", [round(float(ang(f, 0)), 2) for f in (f1, f2, f3)], "palier a", round(float(ang(F0+u34, 0)), 2))
    # ------------------------------------------------------------ les balustrades, la ou l'on tomberait
    def rampes(y, zone):
        for i, k in np.argwhere(zone):
            a, b = int(i)-R, int(k)-R
            if not plein(a, y-1, b) or not vide(a, y, b) or not vide(a, y+1, b): continue
            S4 = [f for f, (u, v) in NSEW_.items() if all(vide(a+u, y-q, b+v) for q in range(0, 3))]
            if not S4: continue
            tour_ = ["north", "east", "south", "west"]; paire = next((f for n_, f in enumerate(tour_) if f in S4 and tour_[(n_+1) % 4] in S4), None); met(a, y, b, ob("balustrade_racine_coin", paire) if paire else ob("balustrade_racine", S4[0]))
    rampes(G1+1, r2 < 15); rampes(G2+1, r2 < 11); rampes(34, (r2 < 11) & (A2 < 1)); rampes(N4+1, r2 < 13)
    # ------------------------------------------------------------ de quoi poser : contre un mur, sur un sol, sous un plafond
    def face_(a, b): return ("west" if a > 0 else "east") if abs(a) > abs(b) else ("north" if b > 0 else "south")
    def sol_(t, q, y, n, f=None, tol=3):
        """Sur le sol, au plus pres de la. q < 0 : a cette distance de la paroi."""
        q = q if q > 0 else float(creux(np.array(t), np.array(y+1.)))+(CREUSE if y == 11 else 0)+q
        a0, b0 = np.cos(t)*q, np.sin(t)*q; L = sorted(((a-a0)**2+(b-b0)**2, a, b) for a in range(int(a0)-tol-1, int(a0)+tol+2) for b in range(int(b0)-tol-1, int(b0)+tol+2))
        for d, a, b in L:
            if d <= (tol+.5)**2 and plein(a, y-1, b) and "dalle" not in PAL[get(a, y-1, b)] and get(a, y, b) <= 1 and get(a, y+1, b) <= 1: met(a, y, b, n if "[" in n or n[0] == "@" else ob(n, f or face_(a, b))); return a, b
        print("    pas de place :", n, round(t, 2), q, y)
    def mur_(t, y, n, dy=0, tol=3, sol=True):
        """Contre la paroi, a cet angle ; dy : plus haut que le sol."""
        q = float(creux(np.array(t), np.array(float(y+dy))))-.6+(CREUSE if 11 <= y+dy <= 16 else 0); a0, b0 = np.cos(t)*q, np.sin(t)*q; L = []
        for a in range(int(a0)-tol-1, int(a0)+tol+2):
            for b in range(int(b0)-tol-1, int(b0)+tol+2):
                if get(a, y+dy, b) > 1 and not PAL[get(a, y+dy, b)].startswith(("o:lierre", "o:liane", "o:feuilles_t")) or sol and not plein(a, y-1, b): continue
                for f, (u, v) in NSEW_.items():
                    if plein(a-u, y+dy, b-v) and get(a+u, y+dy, b+v) <= 1 and (u*a+v*b) < 0 and "dalle" not in PAL[get(a-u, y+dy, b-v)] and "balus" not in PAL[get(a-u, y+dy, b-v)]: L.append(((a-a0)**2+(b-b0)**2-abs(u*np.cos(t)+v*np.sin(t))*2, a, b, f))
        if not L: print("    pas de mur :", n, round(t, 2), y); return
        _, a, b, f = min(L); met(a, y+dy, b, f"{n}[facing={f}]" if n[0] == "@" else ob(n, f)); return a, b, f
    # ------------------------------------------------------------ en bas : le tertre, la grotte de seve, les maisons
    met(0, 1, 0, ob("tertre_gland")); SE = pid("o:seve")
    for a in range(-6, 7):
        for b in range(-24, -12):
            e = (a/4.6)**2+((b+18.0)/3.0)**2
            if e < 1 and (plein(a, 0, b) or r2[a+R, b+R] < 21.5):
                met(a, 0, b, SE)
                for y in range(1, 4): PAL[get(a, y, b)].startswith(("o:ecorce", "o:racine_seve", "o:bois")) and b > -20 and met(a, y, b, 1)
            elif e < 1.75 and get(a, 1, b) <= 1 and plein(a, 0, b) | (r2[a+R, b+R] < 21.5): u = r.random(); u < .22 and met(a, 1, b, ob("champi_ambre", "south")); .22 < u < .34 and met(a, 1, b, "o:fougere_or_a[facing=south]"); .34 < u < .46 and met(a, 1, b, ob("offrandes_arbre", ("south", "east", "west")[int(r.integers(3))]))
    for a in range(-3, 4):   # la seve tombe du plafond de la grotte, en deux rideaux
        for b in (-18, -19) if abs(a) < 3 else (-18,):
            if not PAL[get(a, 0, b)].startswith("o:seve"): continue
            h = next((y for y in range(1, 12) if plein(a, y, b) and not PAL[get(a, y, b)].startswith(("o:champi", "o:offr", "o:foug"))), None)
            if h and h > 2: met(a, h, b, SE); [met(a, y, b, ob("cascade_seve", "south")) for y in range(1, h)]
    for t, q, n in ((.75, 18.4, "maison_champi"), (1.24, 18.2, "maison_gland"), (1.86, 18.6, "maison_souche"), (2.32, 18.2, "maison_champi"), (2.84, 18.4, "maison_gland"), (.34, 17.6, "maison_souche"), (-2.90, 18.0, "maison_champi")): sol_(t, q, 1, n)
    for t, q, n in ((-2.50, 18.6, "totem_ancetre"), (-2.08, 17.6, "stele_ancetre"), (-2.20, 15.4, "autel_seve"), (-2.44, 15.6, "offrandes_arbre"), (-2.36, 16.6, "offrandes_arbre"), (-1.02, 16.0, "totem_ancetre"),
                    (.75, 15.0, "table_souche"), (.67, 15.8, "tabouret_champi"), (.84, 15.6, "tabouret_champi"), (.72, 13.8, "tabouret_champi"), (2.34, 14.8, "table_souche"), (2.25, 15.6, "tabouret_champi"), (2.43, 15.6, "tabouret_champi"), (2.33, 13.6, "tabouret_champi"), (1.14, 16.2, "panier_glands"), (1.34, 16.4, "jarre_seve"), (1.96, 16.4, "panier_glands"), (1.78, 16.0, "pousse_endormie"), (2.70, 16.6, "pousse_endormie"), (2.94, 16.4, "panier_glands"), (.44, 15.8, "panier_glands"),
                    (.62, 17.6, "champi_ambre"), (1.08, 19.2, "grand_champi_ambre"), (1.38, 19.4, "champi_ambre"), (1.74, 19.6, "grand_champi_ambre"), (2.18, 19.4, "grand_champi_ambre"), (2.46, 19.4, "champi_ambre"), (2.70, 19.6, "grand_champi_ambre"), (-2.96, 20.0, "champi_ambre"), (-2.58, 20.2, "grand_champi_ambre"), (-2.02, 20.2, "grand_champi_ambre"), (-2.28, 20.0, "champi_ambre"), (.90, 19.6, "grand_champi_ambre"), (-1.12, 18.6, "champi_ambre"), (-.66, 18.6, "grand_champi_ambre")): sol_(t, q, 1, n)
    for t, q in ((.50, 13.6), (1.20, 14.4), (2.02, 14.6), (2.66, 14.2), (-2.66, 14.4)): c = sol_(t, q, 1, "o:tronc_coupe[facing=north]" if "o:tronc_coupe[facing=north]" in PAL else "table_souche"); c and met(c[0], 2, c[1], LAN)   # de petits feux, sur des souches
    for t, y, n in ((.62, 1, "petite_porte"), (1.06, 1, "petite_porte"), (2.14, 1, "petite_porte"), (2.50, 1, "petite_porte"), (-2.62, 1, "petite_porte"), (-2.24, 1, "petite_porte")): mur_(t, y, n)
    for t, y in ((.62, 4), (.80, 5), (1.10, 4), (1.28, 6), (1.92, 5), (2.16, 4), (2.34, 6), (2.52, 4), (2.76, 5), (-2.80, 6), (-2.62, 4), (-2.44, 6), (-2.22, 4), (-2.06, 6), (.36, 6), (-1.14, 4), (-.9, 3)): mur_(t, y, "petite_fenetre", sol=False)
    # ------------------------------------------------------------ la galerie : la cuisine aux fioles, l'atelier, les lits
    g = G1+1
    for t, n in ((2.94, "etagere_fioles_seve"), (2.80, "etagere_fioles_seve"), (2.62, "rouleaux_ecorce"), (2.48, "etagere_fioles_seve"), (1.90, "metier_feuilles"), (1.72, "rouleaux_ecorce"), (1.50, "petite_porte"), (1.34, "petite_porte"), (.72, "etagere_fioles_seve"), (.58, "rouleaux_ecorce"), (-2.62, "petite_porte"), (-2.84, "petite_porte"), (-.62, "petite_porte"), (-.86, "etagere_fioles_seve")): mur_(t, g, n)
    for t, n in ((2.94, "etagere_fioles_seve"), (2.80, "rouleaux_ecorce"), (2.48, "etagere_fioles_seve"), (1.50, "petite_fenetre"), (1.34, "petite_fenetre"), (-2.62, "petite_fenetre"), (-2.84, "petite_fenetre"), (1.72, "etagere_fioles_seve"), (.72, "etagere_fioles_seve"), (-.62, "petite_fenetre")): mur_(t, g, n, 2 if "fenetre" in n else 1, sol=False)
    for t, q, n in ((2.80, -1.8, "chaudron_seve"), (2.98, -1.4, "jarre_seve"), (2.60, -1.8, "table_souche"), (2.50, -2.2, "tabouret_champi"), (2.28, -1.2, "jarre_seve"), (2.16, -1.4, "panier_glands"), (1.98, -1.8, "metier_feuilles"), (1.84, -2.0, "tabouret_champi"), (1.62, -1.5, "lit_feuilles"), (1.42, -1.4, "lit_feuilles"), (1.24, -1.2, "pousse_endormie"), (1.02, -1.0, "banc_dos"), (.84, -1.4, "panier_glands"), (.68, -1.7, "table_souche"), (.58, -2.0, "tabouret_champi"),
                    (-2.30, -1.0, "banc_dos"), (-2.48, -1.5, "lit_feuilles"), (-2.74, -1.7, "table_souche"), (-2.84, -2.0, "tabouret_champi"), (-3.02, -1.2, "champi_ambre"), (-1.02, -1.2, "banc_dos"), (-.74, -1.4, "grand_champi_ambre"), (2.38, -1.2, "grand_champi_ambre"), (1.14, -1.4, "champi_ambre")): sol_(t, q, g, n)
    # ------------------------------------------------------------ la chambre des vieux livres, puis celle du coeur
    g = G2+1
    for t in (2.5, 2.72, 2.94, -3.0, -2.78, -2.56, 2.28, -2.34): mur_(t, g, "rouleaux_ecorce"); mur_(t, g, "rouleaux_ecorce" if t not in (2.94, -2.56) else "etagere_fioles_seve", 1, sol=False)
    for t, q, n in ((3.10, 6.4, "pupitre_ancetre"), (2.70, 6.0, "table_souche"), (2.46, 5.6, "tabouret_champi"), (-2.72, 6.2, "table_souche"), (-2.48, 5.6, "tabouret_champi"), (-2.14, 7.8, "lit_feuilles"), (-1.92, 7.6, "pousse_endormie"), (2.04, 7.8, "champi_ambre"), (-2.98, 7.8, "jarre_seve"), (1.84, 7.2, "jarre_seve"), (2.14, 6.4, "carillon_bois" if 0 else "panier_glands"), (-1.70, 7.6, "grand_champi_ambre")): sol_(t, q, g, n)
    c = mur_(2.2, g, "@arbre"); g = 34
    for t, q, n, f in ((-2.5, 7.4, "stele_ancetre", "south"), (-2.84, 6.6, "offrandes_arbre", None), (-2.30, 6.4, "offrandes_arbre", None), (2.20, 7.6, "autel_seve", None), (2.02, 7.0, "jarre_seve", None), (2.40, 6.6, "offrandes_arbre", None), (-2.10, 7.4, "grand_champi_ambre", None), (1.80, 7.8, "champi_ambre", None)): sol_(t, q, g, n, f)
    mur_(-2.0, g, "@arbre", tol=4)
    for w in (-3.2, 3.2): a, b = np.cos(TW)*12.6-np.sin(TW)*w, np.sin(TW)*12.6+np.cos(TW)*w; a, b = int(round(a)), int(round(b)); plein(a, 33, b) and get(a, 34, b) <= 1 and met(a, 34, b, ob("totem_ancetre", "west"))
    # ------------------------------------------------------------ le coeur de seve, pendu dans la cheminee
    for a in range(-2, 9):
        for b in range(-3, 8):
            for y in range(37, 46):
                e = ((a-sx)/1.75)**2+((b-sz)/1.75)**2+((y-41)/(3.1 if y > 41 else 3.6))**2
                if e < 1.0: met(a, y, b, pid("o:racine_seve") if e > .5 and int(np.floor((np.arctan2(b-sz, a-sx)+y*.45)/1.05)) % 3 == 0 else SE)
    for k in range(5):   # cinq racines le tiennent
        t = k*1.257+.4; y0, y1 = 42+(k % 2)*1.5, 45.6
        for u in np.linspace(0, 1, 9): a, b, y = int(round(sx+np.cos(t+u*.5)*(1.4+2.6*u))), int(round(sz+np.sin(t+u*.5)*(1.4+2.6*u))), int(round(y0+(y1-y0)*u**1.6)); rs2[a+R, b+R] < 3.9 and vide(a, y, b) and met(a, y, b, pid(EC))
    # ------------------------------------------------------------ le nid
    g = N4+1; NX, NZ = -6, 0
    for u in (-1, 0, 1):
        for v in (-1, 0, 1): plein(NX+u, N4, NZ+v) and [met(NX+u, y, NZ+v, 1) for y in (g, g+1, g+2)]
    met(NX, g, NZ, "o:nid_gland[facing=east,lit=true]")
    for a, b, n, f in ((-3, -4, "totem_ancetre", "south"), (-3, 5, "totem_ancetre", "north"), (-7, -4, "champi_ambre", "south"), (-7, 4, "grand_champi_ambre", "north"), (-5, 5, "offrandes_arbre", "north"), (-4, -5, "offrandes_arbre", "south"), (1, 7, "banc_dos", "north"), (2, -5, "champi_ambre", "south"), (8, 5, "panier_glands", "west"), (7, 7, "lit_feuilles", "west"), (0, -6, "jarre_seve", "south")): plein(a, N4, b) and get(a, g, b) <= 1 and get(a, g+1, b) <= 1 and met(a, g, b, ob(n, f))
    # ------------------------------------------------------------ ce qui pend, ce qui pousse aux murs, les feuilles mortes
    ins = (rr < creux(th, np.minimum(Y, 20.))+.5) & (Y <= 27) & (Y >= 1) | (RS < 6.6) & (Y >= 19) & (Y <= 46); n_ = dict(racines=0, cocons=0, guirlandes=0, champis=0, feuilles=0)
    for i, k, j in np.argwhere(ins & (W <= 1)):
        a, b, y = int(i)-R, int(k)-R, int(j)-1; h = get(a, y+1, b); u = r.random()
        if y > 5 and plein(a, y+1, b) and PAL[h].startswith((EC, BC, BL, PM, PS, "o:racine")) and "type=top" not in PAL[h] and "half" not in PAL[h] and all(get(a, y-q, b) <= 1 for q in (1, 2)):
            libre4 = all(get(a, y-q, b) <= 1 for q in range(1, 5)); rim_ = y == G1-2 and r2[a+R, b+R] < 11
            if rim_ and libre4 and u < .13 and n_["cocons"] < 11 and all(get(a+p, y-1, b+q) <= 1 for p in (-1, 0, 1) for q in (-1, 0, 1)) and not any(PAL[get(a+p, y, b+q)].startswith("o:cocon") for p in (-2, -1, 0, 1, 2) for q in (-2, -1, 0, 1, 2)): met(a, y, b, ob("cocon_feuilles", ("north", "south", "east", "west")[int(r.integers(4))])); n_["cocons"] += 1
            elif u < (.10 if y < 18 else .14): met(a, y, b, ob(f"racines_pendantes_{'abc'[int(r.integers(3))]}", ("north", "south", "east", "west")[int(r.integers(4))])); n_["racines"] += 1
        elif y == G1-1 and r2[a+R, b+R] < 10.4:
            f = next((f for f, (p, q) in NSEW_.items() if PAL[get(a-p, y, b-q)].startswith((EC, BC)) and (p*a+q*b) < 0), None); f and u < .62 and (met(a, y, b, ob("guirlande_glands", f)), n_.__setitem__("guirlandes", n_["guirlandes"]+1))
        elif u < (.030 if y < 10 else .045) and y > 1:
            f = next((f for f, (p, q) in NSEW_.items() if plein(a-p, y, b-q) and PAL[get(a-p, y, b-q)].startswith((EC, BC)) and "dalle" not in PAL[get(a-p, y, b-q)]), None); f and (met(a, y, b, ob("champi_mural_ambre", f)), n_.__setitem__("champis", n_["champis"]+1))
        elif u < .10 and plein(a, y-1, b) and "dalle" not in PAL[get(a, y-1, b)] and not PAL[get(a, y-1, b)].startswith(("o:seve", "o:balus", "o:table", "o:lit")) and PAL[get(a, y-1, b)].startswith((EC, BC, BL, PM, PS, "o:sol", "o:racine", "o:lit", "o:pave")) and r2[a+R, b+R] > 6: met(a, y, b, f"o:feuilles_tombees_{int(r.integers(1, 4))}[facing={('north', 'east', 'south', 'west')[int(r.integers(4))]}]"); n_["feuilles"] += 1
    print("  dans l'arbre :", n_)
    return locals()
def tout():
    Q = arbre(); import bati
    for n, a, y, b, q in (("galerie", -9, 11, 6, 2), ("livres", -6, 19, 0, 2), ("coeur", -6, 34, 1, 2), ("nid", -5, 47, 0, 2)): bati.LOGIS.append(("arbre "+n, CX+a, CY+y, CZ+b, q))
