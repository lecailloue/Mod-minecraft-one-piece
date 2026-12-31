"""Construit Elyshimasi (ile 1.1) et ecrit src/main/resources/onepiece_ile11.bin.gz, lu par world/Town.java.

relief.py : le terrain ; flore.py : les sols, l'eau, les grottes, la vegetation ; quartier.py : les batiments ; ici : l'assemblage.
Usage : python3 tools/ile11/ile.py [--vues '{nom: [[camera], [cible], l, h, angle]}'] [--sans=quartier,flore]   (repere de l'ile, le milieu est 0 0)"""
import json, sys
from flore import *
sans = next((a[7:].split(",") for a in sys.argv if a.startswith("--sans=")), [])
if "quartier" not in sans and os.path.exists(os.path.join(os.path.dirname(__file__), "quartier.py")): from ville import batir_ville; batir_ville()
c_ = np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)]); q_ = (c_ >= 3) & (U == pid("o:terre_profonde")); U[q_] = fac[q_]; q_ &= (c_ >= 4) & (rnd < .5) & ~USED; T[q_] = fac[q_]   # plus de terre nue dans les parois
if "quartier" not in sans: import plages; plages.structures(); from ruines import ruines, LIEUX_R; ruines(); from grottes import grottes, LIEUX_G; grottes(); LIEUX_R.update(LIEUX_G); from abysses import abysses; abysses()
if "flore" not in sans: planter()
if "quartier" not in sans: plages.finitions(); import abysses as AB; AB.rends()
if "quartier" not in sans: from vitres import vitres; vitres(); plages.feux()
finir()
if "quartier" not in sans and ("--vues" not in sys.argv or "--pied" in sys.argv):
    import controle, verif
    from hameaux import LOGIS, LIEUX_
    L_ = {"salle de l'auberge": (628, 66, -31, 3), "galerie de l'auberge": (628, 73, -35, 3), "chambre de l'aile": (630, 73, -18, 3), "cuisine": (633, 66, -20, 3), "salle a manger": (631, 66, -40, 3), "clocher": (633, 88, -48, 3), "ponton": (660, 66, -33, 3), "quai": (646, 66, -50, 3),
        "rue": (570, 75, 0, 2), "galerie des bains": (562, 87, -62, 3), "pavillon des bains": (575, 87, -83, 3), "salle haute des bains": (562, 99, -67, 4), "bibliotheque": (544, 91, 72, 3), "galerie de la bibliotheque": (544, 98, 77, 4), "aile des rayons": (542, 91, 54, 4), "aile du copiste": (540, 91, 89, 4), "jardin haut": (572, 84, 60, 3),
        "boutique": (557, 75, -10, 4), "maison a la tour": (556, 75, 21, 4), "etage de la tour": (556, 80, 21, 4), "maison haute": (608, 67, 49, 3), "maison haute 1": (608, 72, 49, 3), "maison haute 2": (608, 77, 49, 3), "plage": (640, int(H[I(640, 40)])+1, 40, 5), "ponton de la plage": (672, 64, 24, 3), "kiosque de l'ilot": (697, 68, 45, 3),
        "palier du grand escalier": (537, 102, 106, 2), "haut du grand escalier": (505, 125, 105, 3), "petit escalier du jardin": (561, 91, 97, 2), "place haute": (485, 119, 12, 3), "pont": (484, 119, -19, 3), "promenade du pont": (484, 128, -19, 3), "parterre du palais": (495, 125, 62, 3), "salle du trone": (463, 133, 70, 4), "trone": (450, 135, 70, 4), "haute tour du palais": (470, 153, 80, 4), "aile sud du palais": (462, 133, 89, 4), "etage sud du palais": (462, 139, 89, 4), "aile nord du palais": (462, 133, 49, 4), "etage nord du palais": (462, 139, 49, 4), "cour du palais": (438, 133, 80, 6), "observatoire": (436, 141, -60, 5), "coupole": (436, 150, -60, 7), "terrasse ronde": (456, 141, -52, 4),
        "marche": (634, 68, -118, 3), "temple": (572, 87, -133, 4), "quai": (647, 66, 100, 2), "ponton du port": (680, 66, 102, 3), "digue": (690, 66, 138, 2), "haut du phare": (709, 91, 138, 4), "scene": (646, 72, 172, 4), "orchestre": (620, 71, 172, 4), "haut du theatre": (589, 82, 172, 3)}
    pts = [(n, *q) for n, q in L_.items()]+LOGIS+[("hameau "+n, *q[:1], q[1]+1, q[2], 7) for n, q in LIEUX_.items()]+[(n, *q) for n, q in LIEUX_R.items()]
    from hameaux import TRACES; routes_ = [(f"sentier {n} {i}", int(q[0]), max(int(H[I(int(q[0]), int(q[1]))]), int(WL[I(int(q[0]), int(q[1]))]))+1, int(q[1]), 3) for n, L in TRACES.items() for i, q in enumerate(L) if i % 6 == 0]; pts += routes_
    import cite_eteinte as ce; porte_ = [((x-X0, z-Z0, y-Y0), V[x-X0, z-Z0, y-Y0]) for x, y, z in ce.FEUX.get("porte", ())]; [V.__setitem__(c, 1) for c, _ in porte_]   # la porte du roi levee, pour verifier qu'on y va a pied
    bits_ = controle.lieux([q for q in pts if X0+20 < q[1] < X0+N-20 and Z0+20 < q[3] < Z0+N-20], (624, 66, 24)); N < 1000 and controle.carte(bits_); N > 1000 and __import__('postes').place(bits_); del bits_; [V.__setitem__(c, v) for c, v in porte_]; verif.tetes((slice(400-X0, 720-X0), slice(-215-Z0, 225-Z0)))
if os.environ.get("ILE_H"): np.save(os.environ["ILE_H"], H)   # les hauteurs, pour placer les photos
if "--sol" in sys.argv:   # --sol "nom x z" : deux vues a hauteur d'yeux et une d'en haut
    n, x, z = sys.argv[sys.argv.index("--sol")+1].split(); x, z = int(x), int(z)
    def oeil(a, b, u, v, d=22): y = int(H[I(a, b)])+2.7; c = I(a, b); i, k = c; best = min(((abs(int(H[i+e, k+f])-int(np.median(H[i-9:i+10, k-9:k+10])))+(V[i+e, k+f, H[i+e, k+f]+2-Y0] > 1)*9+.05*(e*e+f*f), e, f) for e in range(-9, 10) for f in range(-9, 10))); a, b = a+best[1], b+best[2]; y = int(H[I(a, b)])+2.7; return [a+.5, y, b+.5], [a+.5+u*d, y+2.2, b+.5+v*d]
    vue(f"/tmp/ile/{n}1.png", *oeil(x, z, .6, -.8), 1300, 800, 80); vue(f"/tmp/ile/{n}2.png", *oeil(x-15, z+20, -.8, .6), 1300, 800, 80); vue(f"/tmp/ile/{n}3.png", [x-N*.30, H[I(x, z)]+42, z+N*.36], [x, H[I(x, z)]-2, z-8], 1300, 800, 66); sys.exit()
if "--vues" in sys.argv:
    if os.environ.get("VUE_FEUX"): import cite_eteinte as ce; ce.allumer_tout()
    for n, (c, t, *k) in json.loads(sys.argv[sys.argv.index("--vues")+1]).items(): vue(f"/tmp/ile/{n}.png", c, t, *k)
else: import cite_eteinte as ce; ce.releve(ce.GROTTE[0]); DENS[:] = np.where(H+1. > DENS+.99, H+.9, np.where(H+1. < DENS-.01, H+.9, DENS)); json.dump(__import__("abysses").SIB, open("src/main/resources/onepiece_sibylle.json", "w"), separators=(",", ":")); json.dump(__import__("ruines").PEGASE, open("src/main/resources/onepiece_pegase.json", "w"), separators=(",", ":")); json.dump(__import__("ruines").COL, open("src/main/resources/onepiece_colosse.json", "w"), separators=(",", ":")); ecrire("src/main/resources/onepiece_ile11.bin.gz", DENS, BIO4); json.dump(plages.CHUTES_SON, open("src/main/resources/onepiece_chutes.json", "w")); json.dump(ce.FEUX, open("src/main/resources/onepiece_feux.json", "w"), separators=(",", ":"))
