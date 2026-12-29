"""Verifie le quartier a pied : depuis la place, sans sauter, quelles pieces et quels lieux peut-on atteindre ? Et les marches sous un plafond trop bas."""
from moteur import *
import verif
def marche(x0, z0, x1, z1, y0, ny, depart):
    hts = verif.hauteurs().astype(int); v = V[x0-X0:x1-X0, z0-Z0:z1-Z0, y0-Y0:y0-Y0+ny].copy(); g = H[x0-X0:x1-X0, z0-Z0:z1-Z0]; t = T[x0-X0:x1-X0, z0-Z0:z1-Z0]
    for k in range(ny): m = (v[..., k] == 0) & (g >= y0+k); v[..., k][m] = np.where(t[m] > 0, t[m], 3)
    h = hts[v]; nx, nz, _ = v.shape; S = {}
    for x in range(nx):
        for z in range(nz):
            l = []
            for y in range(ny-4):
                for q in {int(k) for k in h[x, z, y]}:
                    if 0 < q <= 16 and all(h[x, z, y+k].max() == 0 for k in ((1, 2) if q > 2 else (1,))) and v[x, z, y+1] != 2: l.append(y+q/16)
            S[x, z] = l
    d = (depart[0]-x0, depart[2]-z0); f = [(*d, s) for s in S[d] if abs(s-(depart[1]-y0)) < 1.2]; vu = set(f)
    while f:
        x, z, s = f.pop()
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            for w in S.get((x+a, z+b), ()):
                if w-s <= .6 and s-w < 2 and (x+a, z+b, w) not in vu: vu.add((x+a, z+b, w)); f.append((x+a, z+b, w))
    return {(x+x0, z+z0, s+y0) for x, z, s in vu}
def quartier(lieux):
    verif.tetes((slice(520-X0, 700-X0), slice(-104-Z0, 106-Z0))); at = marche(500, -104, 700, 116, 58, 56, (624, 67, 24)); print("cases atteintes", len(at)); np.save("/tmp/ile/at.npy", np.array(sorted(at)))
    for n, (x, y, z, r) in lieux.items():
        if not any(abs(a-x) <= r and abs(b-z) <= r and abs(s-y) < 1.2 for a, b, s in at): print("  PAS ATTEINT :", n, (x, y, z))
