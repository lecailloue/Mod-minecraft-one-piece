"""Construit l'ile d'automne (2.3) et ecrit src/main/resources/onepiece_ile23.bin.gz, lu par world/Town.java.
Usage : python3 tools/ile23/ile.py [--sans=foret,bati] [--vues '{nom: [[camera], [cible], l, h, angle]}']   (repere de l'ile, le milieu est 0 0)"""
import json, sys, time
from flore import *
sans = next((a[7:].split(",") for a in sys.argv if a.startswith("--sans=")), []); t0 = time.time()
sols(); eau()
if "bati" not in sans and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bati.py")): import bati; bati.tout()
if "foret" not in sans: foret()
demis(); "foret" not in sans and sousbois(); finir(); print("temps", round(time.time()-t0))
def oeil(x, z, u, v, d=20, h=2.7):
    """Une camera a hauteur d'yeux pres de (x, z), qui regarde vers (u, v), a un endroit degage."""
    i, j = I(x, z); best = (1e9, 0, 0)
    for a in range(-10, 11):
        for b in range(-10, 11):
            p, q = i+a, j+b; y = max(int(H[p, q]), int(WL[p, q])); c = .06*(a*a+b*b)+(9 if (V[p, q, y+1:y+5] > 2).any() else 0)+(9 if S[p, q] < 1 else 0)
            for t in (2, 4, 7, 10): e, f = int(p+u*t), int(q+v*t); c += 3*(V[e, f, y+2:y+4] > 2).any()+4*(H[e, f] > y+1)
            if c < best[0]: best = (c, p, q)
    _, p, q = best; y = max(int(H[p, q]), int(WL[p, q]))+h; return [p+X0+.5, y, q+Z0+.5], [p+X0+.5+u*d, y+d*.06, q+Z0+.5+v*d]
if "--oeil" in sys.argv:
    for n, q in json.loads(sys.argv[sys.argv.index("--oeil")+1]).items(): vue(f"/tmp/a/{n}.png", *oeil(*q), 900, 520, 78)
elif "--vues" in sys.argv:
    for n, (c, t, *k) in json.loads(sys.argv[sys.argv.index("--vues")+1]).items(): vue(f"/tmp/a/{n}.png", c, t, *k)
else: DENS = np.where(H+1. > F+.99, H+.9, np.where(H+1. < F-.01, H+.9, F)); ecrire("src/main/resources/onepiece_ile23.bin.gz", DENS, np.where(nd.maximum_filter(S, 5)[2::4, 2::4] > -20, 1, 0))
