"""Construit Elyshimasi (ile 1.1) et ecrit src/main/resources/onepiece_ile11.bin.gz, lu par world/Town.java.

relief.py : le terrain ; flore.py : les sols, l'eau, les grottes, la vegetation ; quartier.py : les batiments ; ici : l'assemblage.
Usage : python3 tools/ile11/ile.py [--vues '{nom: [[camera], [cible], l, h, angle]}'] [--sans=quartier,flore]   (repere de l'ile, le milieu est 0 0)"""
import json, sys
from flore import *
sans = next((a[7:].split(",") for a in sys.argv if a.startswith("--sans=")), [])
if "quartier" not in sans and os.path.exists(os.path.join(os.path.dirname(__file__), "quartier.py")): from quartier import batir; batir()
if "flore" not in sans: planter()
finir()
if "quartier" not in sans:
    import controle
    A, B, C = 66, 71, 76
    controle.quartier({"auberge": (633, A, -21, 3), "mezzanine de l'auberge": (630, A+5, -20, 3), "cellier": (634, A, -13, 3), "clocher": (635, A, -31, 2), "boutique": (615, A, -23, 4), "etage boutique": (615, A+5, -23, 4), "maison de the": (622, A, 57, 5), "pecheur": (620, A, 78, 4), "etage pecheur": (620, A+5, 78, 4), "cabane": (647, A, 89, 3), "ponton": (670, A, 30, 2), "pavillon du ponton": (689, A, 46, 2),
        "logis 1": (591, B, -13, 4), "etage logis 1": (591, B+5, -13, 4), "logis 2": (591, B, 8, 4), "logis 3": (591, B, 53, 4), "etage logis 3": (591, B+5, 53, 4), "gloriette": (580, B+1, 91, 2), "tour": (579, B+1, -29, 2), "abri": (575, B+1, 2, 2), "sanctuaire": (577, B+1, -14, 2), "pont": (588, B+3, 79, 2), "treille": (598, B, 92, 3), "temple": (553, C, 30, 3), "statue": (549, C, 33, 3), "marches dans l'eau": (652, 63, 77, 2), "etal rose": (638, A+1, 76, 2), "puits": (612, A+1, -8, 3), "portique": (623, A, 10, 1)})
if "--vues" in sys.argv:
    for n, (c, t, *k) in json.loads(sys.argv[sys.argv.index("--vues")+1]).items(): vue(f"/tmp/ile/{n}.png", c, t, *k)
else: DENS[:] = np.where(H+1. > DENS+.99, H+.9, np.where(H+1. < DENS-.01, H+.9, DENS)); ecrire("src/main/resources/onepiece_ile11.bin.gz", DENS, BIO4)
