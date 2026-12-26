"""Les bateaux ou l'on marche : leur plan (onepiece_<nom>.txt, lu par ship/ShipPlan) et la lumiere de leur modele.

Usage : python3 tools/dragonconvert.py <modele.bbmodel> <texture> <glowmask> <nom>
        python3 tools/bateaux.py <nom> <points.json> [modele.bbmodel]          (nom : voilier, navire, crabe, tortue, hirondelle, raie, corbeau, ecarlate, radeau, loutre, cocotte ou espadon)
Le modele de depart sert a retrouver le nom des cubes : ce que montrent les vitrines du Corbeau et la capsule de la baie de la Raie deviennent des os a part.
Les parois, les portes, les coffres, les lits et les echelles sont repris tels quels du fichier du createur. La lumiere est calculee une fois pour
toutes : pour chaque coin de face, la part de ciel qu'il voit et ce que lui donnent les lanternes, a travers les parois.
"""
import ctypes, json, math, os, re, subprocess, sys, tempfile
import numpy as np
NAME = sys.argv[1]; P = json.load(open(sys.argv[2])); RES = "src/main/resources/"; MODEL = RES+f"assets/onepiecemod/zoan/{NAME}.json"
SMALL = NAME == "voilier"; m = json.load(open(MODEL)); BONES = [b["n"] for b in m["bones"]]
S = np.array(P["solides"], float)
n = lambda v: " ".join(("%.4f" % x).rstrip("0").rstrip(".") if abs(x) > 1e-9 else "0" for x in v)
FACES = [((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)), ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)),
         ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))]
OUTER = [(2, 0), (2, 1), (0, 1), (0, 0), (1, 1), (1, 0)]  # l'axe et le cote de chaque face
# pour les bateaux recents : flottaison, pont principal, allure, sillage, vue (voir ship/ShipPlan), bouts ; les echelles (axe qui leur fait face, cote ou l'on monte, plancher
# d'en haut, puis ou monter et l'etat du bateau dont elles dependent) ; les niveaux de la coque ou l'on cherche la rive ; les os de la figure de proue ; les mats et les vergues
FLEET = {
    "navire": dict(eau=6, pont=14.25, allure="1.1 0.12 0.2 0.8 0.02", sillage="2 13 3.7 5.8 9", vue="58 1", demi="37 28", bouts=(-29, 27.4), niveaux=(-.3, .6, 1.5, 2.4, 3.3, 4.2, 5.1, 5.95, 7.2, 9, 11, 13), pas=.85, tete=(["lion"], -26),
                   mats=((0, 16, 47, 4.4), (0, 16, 38, -13.9), (0, 24, 34, 18)), vergues=((35, 4.5, 12), (34, -13.5, 11)), echelles={
                       "toit du poste de pilotage": (2, 1, 20.6875, 2.0775), "terrasse du manoir": (2, 1, 23.25), "passerelle des machines": (2, 1, 3.75), "échelle de bord tribord": (0, 1, 6.25), "échelle de bord bâbord": (0, -1, 6.25)}),
    "crabe": dict(eau=1, pont=6, allure="0.8 0.12 0.35 0.95 0.025", sillage="1.5 11.3 3 5 5", vue="36 1", demi="23.4 21.8", bouts=(-19, 19), niveaux=(-.3, .5, 1.3, 2.2, 3.2, 4.4, 5.6, 6.6), pas=.8, tete=(["crabe", "pince_t_haut", "pince_b_haut"], -16),
                  mats=((0, 9.6, 21.5, -11.9), (0, 9.6, 21.5, 7)), vergues=((17.3, -12.4, 6), (17.3, 6.5, 6)), echelles={
                      "toit": (2, 1, 9.5), "échelle de la terrasse": (0, -1, 2, -1000, 20), "échelle de bord tribord": (0, 1, 2)}),
    "tortue": dict(eau=3.25, pont=9.25, allure="0.7 0.12 0.3 0.85 0.022", sillage="1.5 12.8 3.3 5.4 6", vue="40 1", demi="24.9 22.2", bouts=(-20, 20.3), niveaux=(-.3, .6, 1.5, 2.4, 3.2, 4.4, 6, 8, 10), pas=.8, tete=(["tete"], -18),
                   mats=((0, 9.3, 25.5, -5.8), (0, 9.3, 26, 8.2)), vergues=((20.4, -6.7, 7.4), (21, 7.3, 7.4)), echelles={"échelle de bord tribord": (0, 1, 9.75), "échelle de bord bâbord": (0, -1, 9.75)}),
    "hirondelle": dict(eau=1.125, pont=4.75, allure="1.25 0.12 0.45 1.15 0.034", sillage="1.25 10.7 2.5 4.6 4", vue="30 1", demi="20.4 19.2", bouts=(-15.2, 15.2), niveaux=(-.3, .5, 1.3, 2.2, 3.2, 4.4, 6), pas=.75, tete=(["tete"], -13.5),
                       mats=((0, 8, 20.5, 8), (0, 10.7, 16, 12.2)), vergues=(), echelles={"échelle de bord tribord": (0, 1, 5.25), "échelle de bord bâbord": (0, -1, 5.25)}),
    "raie": dict(eau=4.125, pont=9.25, allure="1.2 0.12 0.35 1 0.028", sillage="2 12.5 3.4 5.4 8.5", vue="52 1", demi="31 27.5", bouts=(-26, 26.6), niveaux=(-.3, .6, 1.5, 2.4, 3.3, 4.2, 5.1, 6.4, 7.8, 9.2, 10.8, 12.4), pas=.85, tete=(["raie"], -17),
                 mats=((0, 10, 29.5, -10.5), (0, 10, 31, 2.25), (0, 16, 26, 16.4)), vergues=((26.5, -11.4, 4.8), (23.6, -11.5, 6.6), (27, 1.25, 7.2)), echelles={"échelle de bord tribord": (0, 1, 9.75), "échelle de bord bâbord": (0, -1, 9.75)}),
    "corbeau": dict(eau=3.75, pont=9.25, allure="1.15 0.12 0.32 0.95 0.026", sillage="2 13 3.2 5.2 9", vue="56 1", demi="35.5 30", bouts=(-26, 27.4), niveaux=(-.3, .6, 1.5, 2.4, 3.3, 4.2, 5.1, 6.4, 7.8, 9.2, 10.8, 12.4), pas=.85, tete=(["corbeau"], -17),
                    mats=((0, 10, 28.5, -16.4), (0, 10, 33.5, -3.6), (0, 10, 31.5, 11.4)), vergues=((22.9, -17.3, 6), (29.9, -4.5, 3.8), (25.75, -4.6, 8), (28, 10.5, 3.3), (24.25, 10.4, 6)), echelles={"échelle de bord tribord": (0, 1, 9.75), "échelle de bord bâbord": (0, -1, 9.75)}),
    # les vigies : leur plancher est perce devant l'echelle ; on y prend pied a cote du mat
    "ecarlate": dict(eau=4.375, pont=15, allure="0.9 0.12 0.18 0.7 0.018", sillage="2 13.5 4 6.2 9.5", vue="68 1", demi="36 30", bouts=(-27.6, 28.2), niveaux=(-.3, .6, 1.5, 2.4, 3.3, 4.3, 5.4, 6.8, 8.4, 10, 12, 14, 16.5), pas=.9, tete=(["tete_dragon", "machoire"], -25),
                     mats=((0, 16, 36, -18.1), (0, 16, 46.5, -7), (0, 16, 44.5, 7), (0, 24, 36.5, 19.5)), vergues=((30, -19.1, 7), (39.1, -8.1, 7), (32.4, -8.1, 7.9), (25.25, -8.1, 8.7), (37.4, 5.9, 6.8), (30.75, 5.9, 7.7), (23.9, 5.9, 8.4)), echelles={
                         "échelle de bord tribord": (0, 1, 15.625), "échelle de bord bâbord": (0, -1, 15.625), "vigie misaine": (2, 1, 30.875, -1000, 31, 1.05, -17.95), "vigie grand": (2, 1, 40.625, -1000, 31, 1.16, -6.9), "vigie second": (2, 1, 38.875, -1000, 31, 1.15, 7.1)}),
    # les petits bateaux de tools/petits.py ("petit" : leur coque se mesure au quart de bloc ; "barre" : l'os du radeau est un aviron)
    "radeau": dict(petit=1, eau=.45, pont=.76, allure="0.6 0.1 0.6 1.2 0.03", sillage="0.75 4.4 2.9 4.7 2", vue="8.5 1", demi="4.2 6.6", bouts=(-3.9, 3.9), niveaux=(.1, .5, .8), pas=.6, tete=(["tete"], -3), mats=((0, 1.2, 6.2, -.5),), vergues=((5.24, -.64, 2),),
                   echelles={"échelle de bord": (0, 1, .8)}, barre="timon"),
    "loutre": dict(petit=1, eau=.55, pont=.9, allure="0.95 0.12 0.6 1.5 0.035", sillage="0.75 6.3 2 3.9 2.6", vue="10 1", demi="6.8 7.2", bouts=(-5.4, 5.3), niveaux=(.1, .6, 1.1, 1.7, 2.2), pas=.6, tete=(["tete"], -5), mats=((0, 1.4, 8.4, -1.55),), vergues=(), echelles={"échelle de bord": (0, -1, 1.9)}),
    "cocotte": dict(petit=1, eau=.6, pont=.95, allure="0.85 0.14 0.7 1.4 0.032", sillage="0.75 5 2.6 4.4 2.2", vue="9.5 1", demi="5.4 5.3", bouts=(-4.7, 4.5), niveaux=(.1, .6, 1.1, 1.7), pas=.6, tete=(["tete"], -3.6), flancs=["ailes"], mats=((0, 2.4, 5, -2.2),), vergues=(), echelles={"échelle de bord": (0, 1, 1.86)}),
    "espadon": dict(petit=1, eau=.6, pont=.95, allure="1.05 0.12 0.5 1.5 0.04", sillage="0.75 7.2 1.9 3.8 3.2", vue="12 1", demi="9.4 8.3", bouts=(-9.35, 7.4), niveaux=(.1, .6, 1.1, 1.7, 2.3, 2.55), pas=.6, tete=([], -9), flancs=["nageoires"], mats=((0, 2, 10.9, -1.2),), vergues=(), echelles={"échelle de bord": (0, -1, 1.92)}),
}
# les engins : leur nom dans ShipGear, d'apres celui du fichier de points
GEAR = {"terrasse depliante": "terrasse", "four": "four", "ilot de cuisine": "ilot", "grue": "grue", "etal 1": "etal_1", "etal 2": "etal_2", "comptoir": "comptoir", "canne a peche": "canne", "treuil et ancre": "ancre", "canot": "canot", "longue-vue": "longue_vue", "table des cartes": "carte",
        "potence et capsule": "capsule", "capsule de la baie": "baie", "enclume": "enclume", "telescope": "telescope", "table d'enchantements": "enchantement", "coeur de brume": "brume", "cabestan": "cabestan", "nid": "nid",
        **{f"vitrine {i}": f"vitrine_{i}" for i in range(1, 6)}, **{f"canon {i} {side}": f"canon_{i}" for i in range(1, 23) for side in ("tribord", "babord")}}
# ce qui doit pouvoir disparaitre et n'a pas d'os a lui : d'apres le nom des cubes
def apart(path):
    d = json.load(open(path)); E = {e["uuid"]: e["name"] for e in d["elements"]}; names = []
    def walk(x): [names.append(E[c]) if isinstance(c, str) else walk(c) for c in x["children"]]
    for x in d["outliner"]: walk(x)
    if len(names) != len(m["cubes"]): return  # deja coupe et eclaire
    root = BONES.index("coque")
    for c, name in zip(m["cubes"], names):
        part = name.split("_"); bone = None
        if "capsule" in part and BONES[c["b"]].startswith("int_"): bone = "capsule_baie"
        elif "vitrine" in part and not re.fullmatch("[sft]|[mg][0-9]|h2?", part[-1]):
            at = (np.array(c["f"])+np.array(c["t"]))/32
            for g in P["mecanismes"]:
                z = g.get("zone_clic")
                if g["nom"].startswith("vitrine") and all(z[k]-.1 < at[k] < z[k+3]+.1 for k in range(3)): bone = "relique_"+g["nom"].split()[-1]
        if not bone: continue
        if bone not in BONES: BONES.append(bone); m["bones"].append({"n": bone, "p": root, "o": m["bones"][root]["o"], "r": [0, 0, 0]})
        c["b"] = BONES.index(bone)
    print("a part :", {b: sum(BONES[c["b"]] == b for c in m["cubes"]) for b in BONES if b.startswith("relique_") or b == "capsule_baie"})
def rot(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def faces(keep):
    out = []
    for c in m["cubes"]:
        if not keep(c): continue
        a, b, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), rot(c["r"])
        for f, uv in zip(FACES, c["uv"]):
            if uv is not None: out.append(np.array([R@(a+(b-a)*np.array(q)-o)+o for q in f])/16)
    return np.array(out)

def flights(solids):
    """Les escaliers : des marches de meme largeur qui se suivent et montent d'un demi-bloc. Rend (axe de la largeur, bords, marches de bas en haut)."""
    found = []
    for axis in (0, 2):
        run = 2-axis; same = {}
        for b in solids: same.setdefault((round(b[axis], 2), round(b[axis+3], 2)), []).append(b)
        for edges, steps in same.items():
            for way in (1, -1) if edges[1]-edges[0] > .9 else ():
                for b in steps:
                    line = [b]
                    while True:
                        c = line[-1]; up = [d for d in steps if abs(d[run]-c[run+3] if way > 0 else c[run]-d[run+3]) < .02 and .25 < d[4]-c[4] < .63 and .15 < d[run+3]-d[run] < 1]
                        if not up: break
                        line.append(up[0])
                    if len(line) > 4: found.append((axis, edges, line))
    found.sort(key=lambda f: -len(f[2])); keep = []; seen = set()
    for f in found:
        own = {tuple(c) for c in f[2][1:]}
        if not own & seen: seen |= own; keep.append(f)
    return keep
# de combien les poteaux des rampes depassent sur les marches
POST = {"navire": .125}
# ce qui bouche le chemin des escaliers (une plante, au pied de celui qui monte au jardin) : ses parois s'en vont, et son dessin avec
CLOG = {"navire": [(1.875, 10.9, 18.125)]}
def unclog(name, model):
    at = [(np.array(c["f"])+np.array(c["t"]))/32 for c in model["cubes"]]; full = len(at)
    model["cubes"] = [c for c, q in zip(model["cubes"], at) if not any(abs(q[0]-x) < .4 and abs(q[2]-z) < .4 and abs(q[1]-y) < .62 for x, y, z in CLOG.get(name, []))]
    return full-len(model["cubes"])
def carve(b, hole):
    """Ce qui reste d'une boite quand on y creuse ce trou."""
    if any(b[k] >= hole[k+3]-1e-6 or b[k+3] <= hole[k]+1e-6 for k in range(3)): return [b]
    out = []; b = list(b)
    for k in range(3):
        if b[k] < hole[k]-.02: c = list(b); c[k+3] = hole[k]; out.append(c); b[k] = hole[k]
        if b[k+3] > hole[k+3]+.02: c = list(b); c[k] = hole[k+3]; out.append(c); b[k+3] = hole[k+3]
    return out
def comfort(name, solids):
    """Ce qu'il faut changer aux parois du createur pour qu'on circule sans se cogner a l'invisible : les plantes arretent par leur pot et non par leurs feuilles ; les
    escaliers sont degages sur toute leur largeur ; et leurs rampes arretent pour de bon. Sans elles on passe a travers en montant de biais, et l'on tombe ou l'on se cogne au
    plafond. La rampe va jusqu'au nu de ses poteaux, pour qu'on glisse le long sans s'y accrocher."""
    solids = [list(b) for b in solids if not any(all(b[k]-.01 <= p[k] <= b[k+3]+.01 for k in range(3)) for p in CLOG.get(name, []))]
    for b in solids:
        if abs(b[3]-b[0]-1.035) < .03 and abs(b[5]-b[2]-1.03) < .03 and abs(b[4]-b[1]-1.333) < .03:
            for k in (0, 2): c = (b[k]+b[k+3])/2; b[k], b[k+3] = c-.33, c+.33
    post = POST.get(name, .0625); rails = []
    for axis, edges, line in flights(solids):
        # le bord commun des marches, puis la rampe de chaque cote
        run = 2-axis; e0, e1 = line[1][axis], line[1][axis+3]; way = 1 if line[2][run] > line[1][run] else -1; rise = line[2][4]-line[1][4]; own = {tuple(c) for c in line}
        foot = line[0][run] if way > 0 else line[0][run+3]; head = line[-1][run+3] if way > 0 else line[-1][run]
        # rien ne depasse des marches de plus d'un rien : de la marche d'avant, ce serait deja trop haut
        # (et pour la tete : le dos de celui qui est deja une marche ou deux plus haut)
        steps = [(min(foot, foot-way*.6), max(foot, foot-way*.6), line[0][4], .6, 1.87)]+[(min(head, head+way*.4), max(head, head+way*.4), line[-1][4]+rise, .6, 1.87)]
        for c in line:
            back = max(.02, .62-(c[run+3]-c[run])); steps += [(c[run], c[run+3], c[4], .1, rise+1.83), (c[run+3]-back, c[run+3], c[4], .1, 2*rise+1.83) if way > 0 else (c[run], c[run]+back, c[4], .1, 2*rise+1.83)]
        for z0, z1, y, bump, tall in steps:
            hole = [0, y+.02, 0, 0, y+tall, 0]; hole[axis], hole[axis+3], hole[run], hole[run+3] = e0+post, e1-post, z0, z1
            solids = [c for b in solids for c in (carve(b, hole) if tuple(b) not in own and b[4] > y+bump else [b])]
        for c in line[1:]:  # le premier pas est au niveau du plancher : on y entre par les cotes
            z0, z1 = c[run], c[run+3]
            for lo, hi in ((e0-.2, e0+post), (e1-post, e1+.2)): b = [0, c[4], 0, 0, c[4]+1.75, 0]; b[axis], b[axis+3], b[run], b[run+3] = lo, hi, z0, z1; rails.append(b)
    return solids+rails

TINY = "petit" in FLEET.get(NAME, {})
# ------------------------------------------------------------------ les reglages de chaque bateau
if SMALL:
    out = ["eau 0.625", "pont 3.25", "allure 1 0.12 0.45 1.15 0.028", "sillage 1 7 2.1 4.4 2.5", "vue 17 1", "demi 12.2 9.2"]
    door, hatch = P["mobiles"]["porte"]["boite"], P["mobiles"]["trappe"]["boite"]
    out += ["porte "+n(door+[1.85, 2.25, 2.55, 2.15, 4.1875, 3.7])+" door", "porte "+n(hatch+[-.5625, 3.3, -1.95, .5625, 4.6, -1.3])+" hatch"]
    LADDER = {"echelle_cale": (2, -1, 3.25), "echelle_bord": (0, 1, 3.25)}; HELMS = [(P["barre"], "barre")]; GANG = [P["embarquement"]["pont"]]; LAMPS = P["lanternes"]
    key = lambda e: e.get("nom", "")
else:
    C = FLEET[NAME]; out = [f"eau {C['eau']}", f"pont {C['pont']}", "allure "+C["allure"], "sillage "+C["sillage"], "vue "+C["vue"], "demi "+C["demi"]]
    def swung(d):  # la porte tournee de tout son angle autour de son gond
        i = BONES.index(d["os"]); piv = np.array(m["bones"][i]["o"])/16; R = rot(m["anims"][d["ouvrir"]]["ch"][str(i)]["r"][-3:]); b = np.array(d["boite_fermee"])
        q = [R@(np.array([b[3*(k & 1)], b[1+3*(k >> 1 & 1)], b[2+3*(k >> 2)]])-piv)+piv for k in range(8)]
        return np.concatenate([np.min(q, 0)-.04, np.max(q, 0)+.04]).tolist()
    for d in P["portes"]: out.append("porte "+n(d["boite_fermee"]+swung(d))+" "+d["ouvrir"][:-5])
    LADDER = C["echelles"]
    HELMS = [(P["barre"], C.get("barre", "barre"))]+([(P["barre_interieure"], "barre_int")] if "barre_interieure" in P else []); GANG = [e["entree"] for e in P["embarquement"]]
    key = lambda e: e["nom"]
    # les lampes : le milieu de chaque groupe de cubes qui brillent
    c = np.array([rot(c["r"])@((np.array(c["f"])+np.array(c["t"]))/2-np.array(c["o"]))+np.array(c["o"]) for c in m["cubes"] if "g" in c])/16; LAMPS = []; left = list(range(len(c)))
    while left:
        group = [left.pop(0)]
        for i in group: near = [j for j in left if np.linalg.norm(c[j]-c[i]) < .9]; group += near; left = [j for j in left if j not in near]
        LAMPS.append(c[group].mean(0).tolist())
if len(sys.argv) > 3: apart(sys.argv[3])
BAY = [b for b in P["solides"] if NAME == "raie" and abs(b[0]+1.9375) < .01 and abs(b[1]-1.75) < .01 and abs(b[3]-1.9375) < .01]  # la capsule de la baie, tant qu'elle y est
FOLD = [b for g in P.get("mecanismes", []) for b in g.get("solides_ouverte", [])+g.get("solides_capsule_sur_le_pont", [])]+BAY; out += ["volet "+n(b+[30, 0]) for b in BAY]
out += ["paroi "+n(b) for b in comfort(NAME, [b for b in P["solides"] if b not in FOLD])]+["coffre "+n(c["zone_clic"]) for c in P["coffres"]]
for b in P["lits"]: out += ["couchette "+n(b["zone_clic"]), "dormeur "+n(b["tete"]+b["pieds"]+b["reveil"])]
for i, e in enumerate(P["echelles"]):
    if "boite" in e:  # elle depasse un peu du plancher d'en haut : on l'agrippe encore en mettant le pied dessus
        side = list(LADDER.get(key(e)) or list(LADDER.values())[i]); box = list(e["boite"]); box[4] = max(box[4], side[2]+.45)
        if key(e).startswith("vigie"): box[5] -= .1  # le trou est etroit : on se tient un peu plus pres des barreaux
        out.append("echelle "+n(box+side))
    else: out.append("haubans "+n(e["bas"]+e["haut"]+[e.get("largeur", .875)]+e["arrivee"]))
for h, bone in HELMS:  # sur un petit bateau, la boite a cliquer ne doit pas cacher les coffres d'a cote
    c = h["centre"]; u, v, w0, w1 = (.6, .62, .15, .2) if TINY else (.75, .8, .3, .35); out.append("barre "+n([c[0]-u, c[1]-v, c[2]-w0, c[0]+u, c[1]+v, c[2]+w1]+h["pilote"])+" "+bone)
out += ["coupee "+n(g) for g in GANG]+["lanterne "+n(p) for p in LAMPS]
for g in P.get("mecanismes", []):
    if g["nom"] not in GEAR: continue
    out.append("engin "+n(g["zone_clic"])+" "+GEAR[g["nom"]])
    if g["nom"] == "canot": out.append("engin "+n([-1.4, 10.6, 14.45, 1.4, 11.75, 14.95])+" canot")  # du toit, on ne voit que la balustrade
    # une terrasse qui se replie : ses planches n'existent que deployee, sa face que repliee ; et l'on y est a bord
    for k, bit, when in (("solides_ouverte", 20, 0), ("solides_fermee", 20, 1), ("solides_capsule_sur_le_pont", 28, 0)): out += ["volet "+n(b+[bit, when]) for b in g.get(k, [])]
    if "bouche" in g: out.append("bouche "+n([v/16 for v in g["bouche"]]+g["direction"]))
    if "solides_ouverte" in g: q = np.array(g["solides_ouverte"]); out.append("annexe "+n([q[:, 0].min(), q[:, 1].min(), q[:, 2].min(), q[:, 3].max(), 4.6, q[:, 5].max()]))

# ------------------------------------------------------------------ la peau de la coque : ce qui bute contre la terre ; le contour a fleur d'eau
if SMALL:
    def half(y, z):
        k = (S[:, 1] <= y) & (S[:, 4] >= y) & (S[:, 2] <= z) & (S[:, 5] >= z); return float(np.abs(S[k][:, [0, 3]]).max()) if k.any() else 0
    Z0, Z1, LEVELS, STEP = -9.2, 8.6, (.1, .9, 1.7, 2.5, 3.3, 4.1), .7
else:
    hull = faces(lambda c: BONES[c["b"]] == "bordes"); W = {}; LOW = {}
    fine = 4 if TINY else 2
    for q in hull:
        a, b = max(1, int(np.linalg.norm(q[1]-q[0])/.4*fine)), max(1, int(np.linalg.norm(q[3]-q[0])/.4*fine))
        for i in range(a+1):
            for j in range(b+1):
                p = q[0]+(q[1]-q[0])*i/a+(q[3]-q[0])*j/b; k = (round(p[1]*fine), round(p[2]*fine)); W[k] = max(W.get(k, 0), abs(p[0])); k = (round(p[0]), round(p[2])); LOW[k] = min(LOW.get(k, 99), p[1])
    half = lambda y, z: max(W.get((round(y*fine)+d, round(z*fine)), 0) for d in ((0,) if TINY else (0, 1)))
    (Z0, Z1), LEVELS, STEP = C["bouts"], C["niveaux"], C["pas"]
skin = set(); r2 = lambda x: round(float(x), 2)
for y in LEVELS:
    zs = [z for z in np.arange(Z0, Z1, .15) if half(y, z) > 0]
    if not zs: continue
    for z in np.arange(zs[0], zs[-1]+.01, STEP):
        w = half(y, z)
        if w: skin |= {(r2(w-.05), y, r2(z)), (r2(.05-w), y, r2(z))}
    for z in (zs[0], zs[-1]):
        for x in np.arange(-half(y, z)+.1, half(y, z), .8 if not SMALL else .7): skin.add((r2(x), y, r2(z)))
if SMALL:
    for z in np.arange(-6, 7.6, .9): skin |= {(0, .02, r2(z)), (.8, .02, r2(z)), (-.8, .02, r2(z))}
    for y in (3.4, 4.2, 5): skin |= {(.5, y, -11.3), (-.5, y, -11.3), (.5, y, -10.4), (-.5, y, -10.4)}
    for y in np.arange(5, 15.3, .9): skin.add((0, r2(y), 0))
    for y in np.arange(5, 10, .9): skin.add((0, r2(y), 6.5))
else:
    for (x, z), y in LOW.items():
        if y < 2 and (x+z) % 2 == 0: skin.add((x, r2(y+.05), z))
    figure = faces(lambda c: BONES[c["b"]] in C["tete"][0]).reshape(-1, 3); seen = set()
    for p in figure:
        k = tuple(np.round(p/1.6).astype(int))
        if k not in seen and p[2] < C["tete"][1]: seen.add(k); skin.add((r2(p[0]*.96), r2(p[1]), r2(p[2]+.1)))
    for p in faces(lambda c: BONES[c["b"]] in C.get("flancs", [])).reshape(-1, 3):  # ce qui depasse sur les cotes
        k = tuple(np.round(p/.7).astype(int))
        if k not in seen: seen.add(k); skin.add((r2(p[0]*.97), r2(max(.1, p[1])), r2(p[2])))
    for x, y0, y1, z in C["mats"]:
        for y in np.arange(y0, y1, 1.3): skin.add((x, r2(y), z))
    for y, z, w in C["vergues"]:
        for x in np.arange(-w, w+.1, 1.5): skin.add((r2(x), y, z))
out += ["peau "+n(p) for p in sorted(skin)]
D = .625 if SMALL else C["eau"] if TINY else C["eau"]-.1
out += ["flottaison "+n([z, half(D, z)]) for z in np.arange(-6.5 if SMALL else math.ceil(Z0)+(NAME == "navire"), 8.01 if SMALL else Z1, .5 if SMALL or TINY else 1) if half(D, z)]
open(RES+f"onepiece_{NAME}.txt", "w").write("\n".join(out)+"\n"); print(NAME, len(P["solides"]), "parois", len(skin), "points de coque", len(LAMPS), "lampes")

# ------------------------------------------------------------------ les longues planches se coupent en morceaux, pour que la lumiere y varie
CUT = 32 if SMALL or TINY else 48
def cut(c, axis):
    size = c["t"][axis]-c["f"][axis]; k = math.ceil(size/CUT-1e-6)
    if k <= 1 or "g" in c: return [c]
    parts = []
    for i in range(k):
        a, b = i/k, (i+1)/k; d = dict(c); d["f"], d["t"] = list(c["f"]), list(c["t"]); d["f"][axis] = round(c["f"][axis]+size*a, 4); d["t"][axis] = round(c["f"][axis]+size*b, 4); d["uv"] = []
        for f, uv in enumerate(c["uv"]):
            if uv is None or OUTER[f][0] == axis and not (i == 0 if OUTER[f][1] == 0 else i == k-1): d["uv"].append(None); continue
            uv = list(uv)
            if OUTER[f][0] != axis:
                for q, (lo, hi) in ((1, (0, 2)), (3, (1, 3))):  # le bord p0-p1 porte u, le bord p0-p3 porte v
                    c0, c1 = FACES[f][0][axis], FACES[f][q][axis]
                    if c0 == c1: continue
                    s, e = (a, b) if c0 == 0 else (1-b, 1-a); u0, u1 = uv[lo], uv[hi]; uv[lo], uv[hi] = round(u0+(u1-u0)*s, 4), round(u0+(u1-u0)*e, 4)
            d["uv"].append(uv)
        parts.append(d)
    return parts
if unclog(NAME, m): json.dump(m, open(MODEL, "w"), separators=(",", ":"))
if any("l" in c for c in m["cubes"]): print("lumiere deja faite"); sys.exit()
m["cubes"] = [e for c in m["cubes"] for x in cut(c, 0) for y in cut(x, 1) for e in cut(y, 2)]
points, normals, where = [], [], []
for i, c in enumerate(m["cubes"]):
    a, b, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), rot(c["r"])
    for f, uv in enumerate(c["uv"]):
        if uv is None: continue
        N = np.zeros(3); N[OUTER[f][0]] = 1 if OUTER[f][1] else -1; N = R@N; p = np.array([R@(a+(b-a)*np.array(q)-o)+o for q in FACES[f]])/16; mid = p.mean(0)
        for v in p: points.append(v+(mid-v)*.06+N*.05); normals.append(N)
        where.append((i, f))
CODE = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* un arbre de boites : on ne regarde que celles que le rayon peut toucher */
typedef struct{double b[6];int l,r,s,n;}Node;static Node T[20000];static int nt,*ID;static const double*Q;static int AX;
static int cmp(const void*a,const void*b){double x=Q[6**(int*)a+AX]+Q[6**(int*)a+AX+3],y=Q[6**(int*)b+AX]+Q[6**(int*)b+AX+3];return x<y?-1:x>y;}
static int build(int s,int n){int me=nt++;Node*t=T+me;for(int k=0;k<3;k++)t->b[k]=1e9,t->b[k+3]=-1e9;for(int i=s;i<s+n;i++)for(int k=0;k<3;k++){double*b=t->b;const double*q=Q+6*ID[i];if(q[k]<b[k])b[k]=q[k];if(q[k+3]>b[k+3])b[k+3]=q[k+3];}
t->s=s;t->n=n;t->l=-1;if(n>4){double w=0;int ax=0;for(int k=0;k<3;k++)if(t->b[k+3]-t->b[k]>w)w=t->b[k+3]-t->b[k],ax=k;AX=ax;qsort(ID+s,n,sizeof(int),cmp);int h=n/2;int l=build(s,h);int r=build(s+h,n-h);T[me].l=l;T[me].r=r;}return me;}
static int box(const double*s,const double*o,const double*d,double max){double a=1e-4,b=max;for(int k=0;k<3;k++){if(fabs(d[k])<1e-9){if(o[k]<s[k]||o[k]>s[k+3])return 0;continue;}double t0=(s[k]-o[k])/d[k],t1=(s[k+3]-o[k])/d[k];if(t0>t1){double t=t0;t0=t1;t1=t;}if(t0>a)a=t0;if(t1<b)b=t1;if(a>b)return 0;}return 1;}
static int hit(const double*o,const double*d,double max){int st[64],sp=0;st[sp++]=0;while(sp){Node*t=T+st[--sp];if(!box(t->b,o,d,max))continue;if(t->l<0){for(int i=t->s;i<t->s+t->n;i++)if(box(Q+6*ID[i],o,d,max))return 1;}else{st[sp++]=t->l;st[sp++]=t->r;}}return 0;}
static int in(const double*S,int n,const double*o){for(int i=0;i<n;i++){const double*s=S+6*i;if(o[0]>s[0]&&o[0]<s[3]&&o[1]>s[1]&&o[1]<s[4]&&o[2]>s[2]&&o[2]<s[5])return 1;}return 0;}
void bake(const double*S,int n,const double*P,const double*N,int np,const double*L,int nl,const double*D,int nd,unsigned char*out){Q=S;ID=malloc(n*sizeof(int));for(int i=0;i<n;i++)ID[i]=i;nt=0;build(0,n);
#pragma omp parallel for schedule(dynamic,256)
for(int i=0;i<np;i++){const double*q=N+3*i;double p[3]={P[3*i],P[3*i+1],P[3*i+2]};/* une paroi deborde souvent un peu du dessin : on en sort par le devant de la face */for(int k=0;k<14&&in(S,n,p);k++)for(int a=0;a<3;a++)p[a]+=q[a]*.05;double sky=0,all=0;for(int k=0;k<nd;k++){const double*d=D+3*k;double w=.35+.65*fmax(0,d[0]*q[0]+d[1]*q[1]+d[2]*q[2]);all+=w;if(!hit(p,d,90))sky+=w;}
double best=0;for(int l=0;l<nl;l++){double d[3]={L[3*l]-p[0],L[3*l+1]-p[1],L[3*l+2]-p[2]};double r=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);if(r>13)continue;double e[3]={d[0]/r,d[1]/r,d[2]/r};double v=15-1.25*r;if(e[0]*q[0]+e[1]*q[1]+e[2]*q[2]<-.15)v-=2;if(v<=best)continue;if(r>.5&&hit(p,e,r-.35))v-=5;if(v>best)best=v;}
double s=sky/all;out[2*i]=(unsigned char)(best+.5);out[2*i+1]=(unsigned char)(5+10*fmin(1,pow(s*1.35,.6))+.5);}}
'''
tmp = tempfile.mkdtemp(); open(tmp+"/b.c", "w").write(CODE); subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", tmp+"/b.c", "-o", tmp+"/b.so", "-lm"])
lib = ctypes.CDLL(tmp+"/b.so"); D = []; ND = 160 if SMALL or TINY else 96
for k in range(ND):  # une demi-sphere de directions vers le ciel
    y = (k+.5)/ND; r = math.sqrt(1-y*y); a = k*math.pi*(3-math.sqrt(5)); D.append((r*math.cos(a), y, r*math.sin(a)))
arr = lambda x: np.ascontiguousarray(np.array(x, float)); ptr = lambda x: x.ctypes.data_as(ctypes.c_void_p)
Sc, Pt, No, La, Di = arr(S), arr(points), arr(normals), arr(LAMPS), arr(D); res = np.zeros((len(points), 2), np.uint8)
lib.bake(ptr(Sc), len(Sc), ptr(Pt), ptr(No), len(Pt), ptr(La), len(La), ptr(Di), len(Di), ptr(res))
for c in m["cubes"]: c["l"] = [None]*6
for (i, f), v in zip(where, res.reshape(-1, 4, 2)): m["cubes"][i]["l"][f] = [int(b)*16+int(s) for b, s in v]
for c in m["cubes"]:  # une vitre dont une partie brille : on la voit eclairee du dedans
    if c.pop("m", None): c["l"] = [None if l is None else [max(v >> 4, 13)*16+(v & 15) for v in l] for l in c["l"]]
if not SMALL:  # un pixel de texture sur seize suffit pour placer un bord : les nombres se raccourcissent
    for c in m["cubes"]:
        for k in "fto": c[k] = [round(x, 2) for x in c[k]]
        c["r"] = [round(x, 2) for x in c["r"]]; c["uv"] = [None if u is None else [round(x, 2) for x in u] for u in c["uv"]]
json.dump(m, open(MODEL, "w"), separators=(",", ":"))
print(len(m["cubes"]), "cubes", len(where), "faces ; ciel", np.bincount(res[:, 1], minlength=16).tolist(), "lanternes", np.bincount(res[:, 0], minlength=16).tolist(), os.path.getsize(MODEL)//1024, "Ko")

# ------------------------------------------------------------------ l'image de l'objet, dans la poche
ICONS = {"navire": """...b.....bb.....
...o.....obb....
..www....o......
.wwwwws.wwwws...
.wrrrws.wwwwws..
.wwwwws.wrrrws..
.sssss..wwwwws..
...o....sssss.d.
...o.....o..ddd.
g..o.....o..drd.
gyyo.....o..dddd
.yyeeeeeeeeeeeeo
..hbbhbbhbbhbbho
..orrrrrrrrrrro.
...ohhhhhhhhho..
....ooooooooo...""", "crabe": """...c........c...
...occ......occ.
.wwo......wwo...
.wrwo..t..wrwo..
.wwwo..tt.www...
.sso..crcr.so...
...o.crwcwro....
.c.o.yyyyyyo..c.
c..ocwcwcwcwco..
cc.oylylyylyyo..
.cceeeeeeeeeeeeo
c.cmmmmmmmmmmmoo
cccmyyymmyyymmo.
.c.omymmmmymmo..
...ommmmmmmmo...
....oooooooo....""", "tortue": """...n.......n....
...onn.....onn..
..noo.....noo...
.nwwo....nwwwo..
.wnwwo..nwwnwo..
.wnnwo..nwnnwo..
.wwnno..nwwnno..
..nno....nnno.y.
...o.......o.yll
.a.o.......o.bll
aaayyyyyyyyyybbb
akannnnynnnynnno
.yyynnnnnnnnnnyo
..ohhbhhbhhbhho.
...ohhhhhhhhho..
....ooooooooo...""", "hirondelle": """.............ob.
............obo.
...........obo..
..........obo...
..wwwwwwwobo....
...wwuuwobwo..u.
....wwuobuwo.uu.
.....wobuwwo.o..
.....obwwwwouuo.
.uu.ob..wwwuylu.
uku.o.bbbbouuuuo
quuueeeeeeeeuuuo
..uuuuewuuuuuuo.
...euuuweuuuuo..
...obhhbhhbho...
....oooooooo....""", "raie": """......ii....ii..
....o.o...o.oii.
..jjo.o.iio.o...
.jiio.oiiio.o...
.jijo..iljo.ojj.
.jiio.iilio.oii.
.jijo.ijiio.oii.
..ooo.ooooo.ooo.
....o.....o.o..y
a...o..l..o.oyyo
.jjoyyyyyyyyybyo
aljjiiiiliiiilio
.ajjjiiliiiiiiio
..ajbbbbbbbbbbo.
....ohhhhhhhho..
.....oooooooo...""", "corbeau": """......vv...vv...
.vv..of...ofv...
.of.ffof.ffof..v
fffo.fffo.ffo.vv
fjfo.fjffoffo.fv
fffo.fjffoffo.ff
.ffo.ffjfoffoqff
..fo..fffo.foqpf
f.fo...fo..fofff
.ff.lffffffffvvf
kfffffpffpffpfff
.kffvvffvvffvvfo
..kvvvffvvvffpo.
...offffffffffo.
....ofoffofffo..
.....oooooooo...""", "ecarlate": """....o......o....
....oxxx...oxxx.
..jjojj..jjojj..
..jjojj..jjojj..
....o......o....
.jjjojjjjjjojjj.
.jjjojjjjjjojjj.
....o......o..u.
.jjjojjjjjjojjuu
.jjjojjjjjjojjoz
zz..o......o.zxz
xxzzzzzzzzzzzxxo
.xxwxxwxxwxxwxxo
..eakaakaakaeeo.
...xeeeeeeeeeo..
....ooooooooo...""", "radeau": """.......okk......
.......o........
..ooooooooooooo.
..wwwwwwwwwwwww.
..wrrwwrrrwwrrw.
..wrwwwrwrwwrww.
..wwrwwrwrwwwrw.
..wrrwwrrrwwrrw.
..swwswswwswsww.
.n.....o..aa....
hhh....o.aaaaa..
hkh....o.a.o.aa.
.h..z..o...o....
bbbbbbbbbbbbbbbb
hoohhoohhoohhooh
hoohhoohhoohhooh""", "loutre": """......ott.......
......o....o....
.....wo..oow....
....wwoouwwu....
....wwouuwwuu...
...wwwouuwwuu...
...wwwouuwwuuw..
..wwwwouuwwuuw..
..wwwwouuwwuuw..
.hh...oooooooo..
hkhh..o.........
nhhh..o.......l.
.hhheeeeeeeeeeee
.shhuuuuuuuuuuuu
...hbbbbbbbbbbb.
....oooooooooo..""", "cocotte": """....ww..........
.....ww......y..
.....pp....rrrr.
.r...oo..rrrwrrr
rrr..oo..eeeeeee
eee..oo...b...b.
eke..oo...b...bh
yeee.oo...b...hh
reee.oo...b.b.bh
wrwroooo..b.b.ee
eeeeeeeeeeeeeeee
eerrrrrreehhrrr.
.erwrwrreeehhrr.
..rrrrrroehorr..
...mmmmmooommm..
....mmmmmmmmm...""", "espadon": """.......ouu......
.......o........
......woi.......
.....wwoii......
.....wwoiii.....
....wwwoipi.....
...wwwwoippi....
...wwwwoippi....
..wwwwwoipppi..u
..wwwwwoipppi.uu
.......oooooo.u.
qqqqq..o.....uu.
...uuueeeeeeeuu.
..uzkuuuuuuuuuu.
...uuiiuiiuiiu.u
....wwwwwwww...."""}
INK = {"w": (252, 232, 190), "s": (222, 196, 156), "r": (140, 38, 42), "o": (52, 30, 18), "e": (232, 226, 210), "b": (156, 92, 48), "h": (110, 62, 36), "g": (250, 214, 110), "y": (226, 158, 56), "d": (208, 180, 148),
       "c": (214, 62, 44), "m": (150, 30, 40), "t": (120, 120, 128), "l": (255, 222, 120), "n": (66, 124, 62), "a": (92, 160, 92), "k": (24, 22, 26), "u": (22, 92, 118), "q": (190, 196, 204),
       "i": (44, 62, 148), "j": (238, 238, 240), "v": (122, 72, 172), "f": (48, 46, 58), "p": (96, 222, 214), "x": (176, 32, 40), "z": (218, 172, 72)}
if NAME == "ecarlate": INK |= {"e": (196, 160, 112), "a": (170, 134, 90), "u": (70, 150, 70)}
if NAME == "raie": INK |= {"a": (120, 130, 150)}
if NAME == "radeau": INK |= {"h": (122, 86, 56), "b": (170, 126, 82), "w": (228, 206, 164), "s": (228, 206, 164), "z": (250, 150, 44), "r": (176, 44, 36), "o": (78, 52, 34), "n": (108, 150, 60)}
if NAME == "loutre": INK |= {"u": (48, 126, 122), "w": (240, 214, 180), "h": (122, 78, 50), "s": (240, 170, 150), "n": (236, 206, 166)}
if NAME == "cocotte": INK |= {"r": (212, 66, 36), "m": (130, 36, 30), "h": (206, 112, 52), "p": (212, 66, 36), "e": (248, 236, 214), "w": (255, 250, 240), "o": (60, 56, 64)}
if NAME == "espadon": INK |= {"u": (30, 62, 110), "i": (44, 96, 168), "p": (88, 170, 204), "w": (240, 222, 192), "q": (160, 172, 186), "z": (232, 176, 62)}
if NAME in ICONS:
    from PIL import Image
    im = np.zeros((16, 16, 4), np.uint8)
    for y, row in enumerate(ICONS[NAME].split("\n")):
        for x, k in enumerate(row):
            if k != ".": im[y, x] = ((30, 38, 92) if NAME == "navire" and k == "b" and y < 2 else INK[k])+(255,)
    Image.fromarray(im).save(RES+f"assets/onepiecemod/textures/item/{NAME}.png")
