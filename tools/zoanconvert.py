"""Convertit un modele Blockbench anime (.bbmodel) en JSON lu par client/ZoanModel.

Usage : python3 tools/zoanconvert.py <modele.bbmodel> <animations.json> <nom>
Les animations sont echantillonnees a 24 images par seconde par Blockbench lui-meme (valeurs deja dans son repere d'affichage).
"""
import base64, io, json, re, sys
import numpy as np
from PIL import Image
FACES = ["north", "south", "east", "west", "up", "down"]
GLOW = re.compile("fire|spark|flame|scarf")
src, anims, name = sys.argv[1:4]
d = json.load(open(src)); A = json.load(open(anims))["anims"]; E = {e["uuid"]: e for e in d["elements"]}
bones, cubes = [], []
r3 = lambda v: [round(float(x), 3) for x in v]
def walk(n, parent):
    if isinstance(n, str):
        e = E[n]; i = e.get("inflate", 0); size = [e["to"][k]-e["from"][k] for k in range(3)]
        # une plaque sans epaisseur n'a qu'une face (dessinee des deux cotes), sinon les deux se battent
        flat = next((k for k in range(3) if size[k] < .01), None); skip = {0: "west", 1: "down", 2: "south"}.get(flat)
        grow = [0 if k == flat else i for k in range(3)]
        uv = [None if f == skip or e["faces"][f].get("texture") is None or e["faces"][f]["uv"][0] == e["faces"][f]["uv"][2] or e["faces"][f]["uv"][1] == e["faces"][f]["uv"][3]
              else r3(e["faces"][f]["uv"]) for f in FACES]
        c = {"b": parent, "f": r3(e["from"][k]-grow[k] for k in range(3)), "t": r3(e["to"][k]+grow[k] for k in range(3)),
             "o": r3(e.get("origin", [0, 0, 0])), "r": r3(e.get("rotation", [0, 0, 0])), "uv": uv}
        if GLOW.search(e["name"]): c["g"] = 1
        cubes.append(c); return
    i = len(bones); bones.append({"n": n["name"], "p": parent, "o": r3(n["origin"]), "r": r3(n.get("rotation", [0, 0, 0]))})
    for c in n.get("children", []): walk(c, i)
for n in d["outliner"]: walk(n, -1)
names = [b["n"] for b in bones]
out = {"w": d["resolution"]["width"], "h": d["resolution"]["height"], "bones": bones, "cubes": cubes,
       "anims": {k: {"len": a["len"], "loop": a["loop"], "n": a["n"], "ch": {str(names.index(b)): {c: [round(x, 2) for x in v] for c, v in ch.items()} for b, ch in a["ch"].items()}} for k, a in A.items()}}
json.dump(out, open("src/main/resources/assets/onepiecemod/zoan/"+name+".json", "w"), separators=(",", ":"))
im = Image.open(io.BytesIO(base64.b64decode(d["textures"][0]["source"].split(",", 1)[1]))).convert("RGBA")
im.save("src/main/resources/assets/onepiecemod/textures/entity/zoan_"+name+".png")
al = np.array(im)[..., 3]; print(len(bones), "os", len(cubes), "cubes ; alpha", {int(v): int((al == v).sum()) for v in np.unique(al)[:12]})
