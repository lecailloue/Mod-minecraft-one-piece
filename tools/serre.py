"""Serre les modeles animes (assets/onepiecemod/zoan/*.json) : le jar n'emporte que les .bin, rangees par colonnes, que ZoanModel relit a l'identique.
Les .json restent la source, dans le depot (build.gradle les laisse hors du jar). A relancer apres avoir touche un modele : python3 tools/serre.py [noms]

Un fichier : le nombre d'octets du texte (int), le texte (le json sans ses grandes suites de nombres), puis les colonnes.
Une colonne : la facon (0 : telle quelle, 1 : l'ecart avec la valeur d'avant), son nombre de valeurs (int), puis les octets forts, moyens, faibles, separes. Valeurs en dix-milliemes, pliees en zigzag."""
import glob, json, os, struct, sys, zlib
import numpy as np
D = "src/main/resources/assets/onepiecemod/zoan/"
def colonne(v):
    v = np.asarray(v, np.int64); best = None
    for f in (0, 1):
        w = np.diff(v, prepend=0) if f else v; z = np.where(w >= 0, 2*w, -2*w-1); assert z.max(initial=0) < 1 << 32; z = z.astype(np.uint32); o = b"".join(((z >> d) & 255).astype(np.uint8).tobytes() for d in (24, 16, 8, 0)); n = len(zlib.compress(o, 9))
        if best is None or n < best[0]: best = (n, struct.pack(">BI", f, len(v))+o)
    return best[1]
def dix(L):
    a = np.array(L, float)*1e4; r = np.rint(a); assert np.abs(a-r).max(initial=0) < 1e-3, np.abs(a-r).max(); return r.astype(np.int64)
def serre(p):
    d = json.load(open(p)); C = []; c = d.pop("cubes"); n = len(c); d["nc"] = n; col = lambda v: C.append(colonne(v))
    col([q["b"] for q in c]); drap = [("l" in q)+2*("v" in q)+4*("g" in q)+8*("m" in q)+16*("a" in q) for q in c]; col(drap); col([q["a"] for q in c if "a" in q])
    F, T, O, R = (dix([q[k] for q in c]).reshape(n, 3) for k in "ftor")
    for M in (F, T-F, 2*O-F-T, R): [col(M[:, a]) for a in range(3)]
    col([sum(1 << f for f in range(6) if q["uv"][f] is not None) for q in c])
    U = np.array([q["uv"][f] for q in c for f in range(6) if q["uv"][f] is not None], float).reshape(-1, 4); U = dix(U); [col(v) for v in (U[:, 0], U[:, 1], U[:, 2]-U[:, 0], U[:, 3]-U[:, 1])]
    for q in c:
        if "l" in q: assert all((q["l"][f] is None) == (q["uv"][f] is None) for f in range(6))
    L = np.array([q["l"][f] for q in c if "l" in q for f in range(6) if q["l"][f] is not None], np.int64).reshape(-1, 4); [col(L[:, a]) for a in range(4)]
    # les animations : chaque suite de nombres devient un numero de suite ; les suites se rangent bout a bout, par axe
    S = []
    for a in d.get("anims", {}).values():
        pas = 3 if a["n"] else 4
        for ch in a["ch"].values():
            for k, v in ch.items(): assert k in "rps" and len(v) % pas == 0; S.append((pas, v)); ch[k] = len(v)
    for pas in (3, 4):
        X = [np.asarray(v, float).reshape(-1, pas) for q, v in S if q == pas]; X = dix(np.concatenate(X)) if X else np.zeros((0, pas), np.int64); [col(X[:, a]) for a in range(pas)]
    t = json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode(); o = struct.pack(">I", len(t))+t+b"".join(C); open(p[:-5]+".bin", "wb").write(o); return len(zlib.compress(open(p, "rb").read(), 6)), len(zlib.compress(o, 6))
if __name__ == "__main__":
    a = b = 0
    for p in sorted(glob.glob(D+"*.json")):
        if len(sys.argv) > 1 and os.path.basename(p)[:-5] not in sys.argv[1:]: continue
        x, y = serre(p); a += x; b += y
    print("modeles serres :", round(a/1e6, 2), "->", round(b/1e6, 2), "Mo dans le jar")
