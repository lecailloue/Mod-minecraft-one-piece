"""Ce qui a change dans l'ile d'automne depuis la version 0.143.0 (base143.xz) : pour chaque case, ce qu'il y avait et ce qu'il y a. world/Retouches.java l'applique aux mondes deja crees, la ou personne n'a rien touche.
Ecrit src/main/resources/onepiece_retouches23.bin.lz : la palette (json), puis, chunk par chunk, les cases (x 4 bits, z 4 bits, y 8 bits), l'ancien bloc et le nouveau."""
import json, lzma, os, struct, sys
import numpy as np
from flore import *
def ecrire():
    b = lzma.decompress(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "base143.xz"), "rb").read()); n = int.from_bytes(b[:4], "big"); P0 = json.loads(b[4:4+n]); V0 = np.frombuffer(b[4+n:], "<u2").reshape(V.shape)
    num = {m: i for i, m in enumerate(PAL)}; L = list(PAL); tr = np.zeros(len(P0), np.int32)
    for i, m in enumerate(P0):
        if m not in num: num[m] = len(L); L.append(m)
        tr[i] = num[m]
    can = np.array([num[m] for m in L], np.int32); A = can[tr][V0]; B = can[V];   # deux numeros peuvent porter le meme nom
    Q = np.argwhere(A != B); noms, out, garde = {}, {}, 0
    nom = lambda i: noms.setdefault("onepiecemod:"+L[i][2:] if L[i][:2] == "o:" else "minecraft:"+L[i] if L[i] and L[i][0] != "@" else L[i], len(noms))
    for x, z, y in Q:
        a, c = int(A[x, z, y]), int(B[x, z, y]); a = can[T[x, z]] if a == 0 and y+Y0 == H[x, z] else a;   # le dessus du terrain : on sait ce qu'il y avait
        out.setdefault((int(x) >> 4, int(z) >> 4), []).append((int(x) & 15, int(z) & 15, int(y)+Y0, nom(a), nom(c))); garde += 1
    o = bytearray(); h = json.dumps({"x0": X0, "z0": Z0, "palette": list(noms)}, ensure_ascii=False, separators=(",", ":")).encode(); o += struct.pack(">I", len(h))+h+struct.pack(">I", len(out))
    for (cx, cz), C in sorted(out.items()): o += struct.pack(">3H", cx, cz, len(C))+b"".join(struct.pack(">BBHH", x << 4 | z, y, a, c) for x, z, y, a, c in sorted(C, key=lambda q: q[2]))
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from serre import serre; p = "src/main/resources/onepiece_retouches23.bin.lz"; open(p, "wb").write(serre(bytes(o))); q = Q.min(0) if len(Q) else 0, Q.max(0) if len(Q) else 0
    print("retouches :", garde, "cases,", len(out), "chunks,", os.path.getsize(p)//1024, "Ko ; de", (q[0]+(X0, Z0, Y0)).tolist() if garde else "", "a", (q[1]+(X0, Z0, Y0)).tolist() if garde else "")
