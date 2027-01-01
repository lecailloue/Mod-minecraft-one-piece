"""Construit l'ile d'automne (2.3) et ecrit src/main/resources/onepiece_ile23.bin.lz, lu par world/Town.java.
Usage : python3 tools/ile23/ile.py [--sans=foret,bati] [--vues '{nom: [[camera], [cible], l, h, angle]}']   (repere de l'ile, le milieu est 0 0)"""
import json, sys, time
from flore import *
sans = next((a[7:].split(",") for a in sys.argv if a.startswith("--sans=")), []); t0 = time.time()
sols(); eau()
if "bati" not in sans and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bati.py")): import bati; bati.tout()
if "foret" not in sans: mares(); foret(); tapis_du_bois()
demis(); "foret" not in sans and (sousbois(), lierre_couche())
if "bati" not in sans and "SANS_LABY" not in os.environ: import labyrinthe; labyrinthe.tout(); import ajouts; ajouts.tout()   # en dernier : pas un arbre de l'ile ne bouge
KIND = {"o:"+q["name"]: q["kind"] for q in json.load(open("src/main/resources/onepiece_ville.json"))}   # les blocs qui n'ont pas de cote
for i, n in enumerate(PAL):
    if n[:2] == "o:" and "[facing=" in n and KIND.get(n.split("[")[0]) in ("table", "tabouret", "tonneau", "sac", "plante", "plein", "cube", "caisse"): PAL[i] = n.split("[")[0]
import eaux; eaux.cascades(); eaux.ecume(); finir(); print("temps", round(time.time()-t0))
if "bati" not in sans and ("--vues" not in sys.argv and "--oeil" not in sys.argv or "--pied" in sys.argv):   # on parcourt l'ile a pied : chaque piece, chaque lieu, chaque chemin
    import importlib.util as iu; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vege")); sp = iu.spec_from_file_location("controle", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ile11", "controle.py")); co = iu.module_from_spec(sp); sp.loader.exec_module(co)
    pts = list(bati.LOGIS)+[("entree "+n, int(x), int(H[I(x, z)])+1, int(z), 3) for n, (x, z) in bati.ENTREES.items()]+[(f"chemin {n} {i}", int(q[0]), max(int(H[I(*q)]), int(WL[I(*q)]))+1, int(q[1]), 3) for n, L in bati.TRACES.items() for i, q in enumerate(L) if i % 24 == 0]; import pied; BITS = pied.lieux(co, pts, (0, 80, 72)); "--vues" in sys.argv or sys.modules["vie"].ecrire_postes(BITS); os.environ.get("PLAN") and [pied.plan(BITS, co, *map(int, w.split())) for w in os.environ["PLAN"].split(";")]
if os.environ.get("APRES"): exec(open(os.environ["APRES"]).read())   # pour chercher des points de vue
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
else:
    loin = (S < -62) & ~USED & (H < 60); T[loin] = 0; U[loin] = 0; json.dump(eaux.CHUTES, open("src/main/resources/onepiece_chutes23.json", "w"), separators=(",", ":")); print("lieux", {n: (int(x), int(H[I(x, z)])+1+int(DEMI[I(x, z)]), int(z)) for n, (x, z) in bati.ENTREES.items()})
    DENS = np.where(H+1. > F+.99, H+.9, np.where(H+1. < F-.01, H+.9, F)); ecrire("src/main/resources/onepiece_ile23.bin.lz", DENS, (nd.maximum_filter(np.where((S > -20) | USED, 1, 0), 9)[2::4, 2::4] > 0).astype(np.uint8)); import retouches; retouches.ecrire()   # ce qu'il faut reprendre dans les mondes d'avant
