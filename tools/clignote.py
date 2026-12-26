"""Deux faces d'un modele de bateau posees au meme endroit clignotent l'une a travers l'autre : la plus petite sort de quatre millimetres.

Usage : python3 -I tools/clignote.py <nom> [nom...]   (retouche zoan/<nom>.json sur place ; relance sans effet)
"""
import json, math, sys
from collections import defaultdict
import numpy as np
RES = "src/main/resources/assets/onepiecemod/zoan/"; PAS = 0.0625  # un seizieme de pixel : 4 millimetres de bloc
N = np.array([(0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]); BORD = [("f", 2, -1), ("t", 2, 1), ("t", 0, 1), ("f", 0, -1), ("t", 1, 1), ("f", 1, -1)]
def turn(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def faces(cubes):
    """Les faces droites, rangees par plan : (cube, face, coin bas, coin haut) dans les deux axes du plan."""
    out = defaultdict(list)
    for i, c in enumerate(cubes):
        f, t, o, M = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), turn(c["r"])
        if (np.abs(np.abs(M).max(0)-1) > 1e-4).any(): continue
        k = np.array([M @ (np.array([x, y, z])-o)+o for x in (f[0], t[0]) for y in (f[1], t[1]) for z in (f[2], t[2])]); lo, hi = k.min(0), k.max(0)
        for q, uv in enumerate(c["uv"]):
            if uv is None: continue
            w = np.rint(M @ N[q]).astype(int); a = int(np.abs(w).argmax()); s = int(w[a]); across = [x for x in range(3) if x != a]
            out[(a, s)].append((float((hi if s > 0 else lo)[a]), i, q, lo[across], hi[across]))
    return out
def run(name):
    model = json.load(open(RES+name+".json")); cubes = model["cubes"]; moved = 0
    for (a, s), list_ in faces(cubes).items():
        list_.sort(key=lambda e: -float(np.prod(e[4]-e[3])))  # les grandes faces d'abord : ce sont les petites qui bougent
        at = np.array([e[0] for e in list_]); lo = np.array([e[3] for e in list_]); hi = np.array([e[4] for e in list_])
        for i, (_, c, q, _, _) in enumerate(list_):
            if i == 0: continue
            over = ((np.minimum(hi[i], hi[:i])-np.maximum(lo[i], lo[:i])) > .3).all(1); near = at[:i][over]; put = at[i]
            for _ in range(6):
                if not (np.abs(near-put) < PAS*.8).any(): break
                put += s*PAS
            if put == at[i]: continue
            side, axis, way = BORD[q]; cubes[c][side][axis] = round(cubes[c][side][axis]+way*abs(put-at[i]), 4); at[i] = put; moved += 1
    json.dump(model, open(RES+name+".json", "w"), separators=(",", ":")); print(name, moved, "faces ecartees")
for n in sys.argv[1:]: run(n)
