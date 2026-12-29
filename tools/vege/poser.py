"""Plante un arbre de la bibliotheque dans l'ile : quart de tour, miroir, racines qui suivent le sol et descendent les a-pics."""
import numpy as np
import moteur as M
from arbres import RAD, code
def tour(c, r, m):
    x, y, z = c; x = -x if m else x
    for _ in range(r): x, z = -z, x
    return x, y, z
def br(ess, d, k): return M.pid(f"o:branche_{ess}[parent={13 if d is None else code(d)},rayon={k}]")
def planter(t, x, y, z, r=0, m=False, libre=None, rac=True):
    """(x, y, z) : la case du pied. libre(i, k) dit si une colonne accepte des feuilles. Rend le nombre de cases posees."""
    V, H, Y0, NY, N = M.V, M.H, M.Y0, M.NY, M.N; i0, k0 = x-M.X0, z-M.Z0; n = 0
    def pose(c, v, force=False):
        i, j, k = i0+c[0], y+c[1]-Y0, k0+c[2]
        if not (0 <= i < N and 0 <= k < N and 1 < j < NY): return False
        if j+Y0 <= H[i, k] and V[i, k, j] != 1 or V[i, k, j] > 1 and not (force and (V[i, k, j] in FEU or V[i, k, j] == CORPS())): return False
        if libre is not None and not libre(i, k): return False
        V[i, k, j] = v; return True
    for c, (p, k) in t.cell.items():
        c2 = tour(c, r, m); d = None if p is None else tuple(int(np.sign(a-b)) for a, b in zip(tour(p, r, m), c2)); n += pose(c2, br(t.ess, d, k), True)
    for c in t.corps: pose(tour(c, r, m), M.pid("o:tronc_corps"))
    for c, f in t.F.items(): v = M.pid(f if "[" in f and f[:2] != "fe" else "o:"+f) if not f.startswith("feuilles_") else M.pid("o:"+f); n += pose(tour(c, r, m), v); FEU.add(v)
    if rac:
        for C, r0 in t.rac:
            prev = (0, 0, 0); vus = 0; L = len(C)
            for q in range(1, L):
                a = tour((int(np.floor(C[q][0]+.5)), 0, int(np.floor(C[q][1]+.5))), r, m); i, k = i0+a[0], k0+a[2]
                if not (0 <= i < N and 0 <= k < N): break
                but = int(H[i, k])+1-y; fin = False
                while (a[0], a[2]) != (prev[0], prev[2]) and not fin:
                    c = (prev[0]+int(np.sign(a[0]-prev[0])), 0, prev[2]+int(np.sign(a[2]-prev[2]))); b2 = int(H[i0+c[0], k0+c[2]])+1-y; dy = int(np.clip(b2-prev[1], -1, 1)); c = (c[0], prev[1]+dy, c[2])
                    if b2 > c[1]: fin = True; break
                    k_ = int(np.abs(RAD-max(.08, r0*(1-.8*q/L))).argmin()); d = tuple(u-w for u, w in zip(prev, c))
                    if pose(c, br(t.ess, d, k_), True): vus += 1
                    elif V[i0+c[0], k0+c[2], y+c[1]-Y0] <= 1 or M.PAL[V[i0+c[0], k0+c[2], y+c[1]-Y0]][:10] != "o:branche_": fin = True; break
                    prev = c
                    while b2 < prev[1]-0 and vus < 14 and b2 < c[1]:   # le vide : la racine pend le long de la paroi
                        e = (prev[0], prev[1]-1, prev[2])
                        if e[1] < b2-0 or not pose(e, br(t.ess, (0, 1, 0), max(0, k_-1))): break
                        prev = e; vus += 1
                if fin: break
    return n
FEU = set(); CORPS = lambda: M.pid("o:tronc_corps")
