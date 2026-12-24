"""Convertit le dragon des tempetes, le golem croustillant et son armure (.bbmodel de Blockbench, format Bedrock) en JSON lu par client/ZoanModel.

Usage : python3 -I tools/dragonconvert.py <modele.bbmodel> <texture.png> <glowmask.png> [nom] [part de lumiere du haut, si les ombres sont deja peintes] (storm_dragon, biscuit_golem, biscuit_armor, biscuit_lance ou biscuit_cookie ; sans lueur : un masque vide)
Le modele, la texture et les animations sont repris tels quels. Les images cles sont gardees (tout est lineaire) ; leurs signes sont ceux
que Blockbench applique lui-meme a l'affichage : rotation (-x, -y, z), deplacement (-x, y, z), verifies sur ses propres matrices.
"""
import json, sys
import numpy as np
from PIL import Image
FACES = ["north", "south", "east", "west", "up", "down"]; OPP = {"north": "south", "east": "west", "up": "down"}
src, png, mask = sys.argv[1:4]; NAME = sys.argv[4] if len(sys.argv) > 4 else "storm_dragon"; RES = "src/main/resources/assets/onepiecemod/"
d = json.load(open(src)); E = {e["uuid"]: e for e in d["elements"]}
CLAIR = [0]
lit = np.array(Image.open(mask).convert("RGBA"))[..., 3] > 0; tex = np.array(Image.open(png).convert("RGBA")); seen = tex[..., 3] > 25
r3 = lambda v: [round(float(x), 3) for x in v]
bones, cubes, stats = [], [], {"plein": 0, "partiel": 0, "doubles": 0}
def lumin(uv):
    u0, u1, v0, v1 = min(uv[0], uv[2]), max(uv[0], uv[2]), min(uv[1], uv[3]), max(uv[1], uv[3])
    a = lit[int(v0):int(v1), int(u0):int(u1)]; s = seen[int(v0):int(v1), int(u0):int(u1)]
    return 0 if not a.any() else 2 if (a | ~s).all() else 1
def walk(n, parent):
    if isinstance(n, str):
        e = E[n]; assert not e.get("inflate"); F = e["faces"]; uv = [F[f]["uv"] if F[f].get("texture") is not None else None for f in FACES]
        size = [abs(e["to"][k]-e["from"][k]) for k in range(3)]
        for a, b, k in (("north", "south", 2), ("east", "west", 0), ("up", "down", 1)):  # deux faces au meme endroit se battraient : une seule suffit, elle se voit des deux cotes
            if size[k] < .02 and uv[FACES.index(a)] and uv[FACES.index(b)]: uv[FACES.index(b)] = None; stats["doubles"] += 1
        voile = any(((a > 25) & (a < 250)).any() for u in uv if u for a in [tex[int(min(u[1], u[3])):int(max(u[1], u[3])), int(min(u[0], u[2])):int(max(u[0], u[2])), 3]])
        g = [lumin(u) for u in uv if u]; c = {"b": parent, "f": r3(e["from"]), "t": r3(e["to"]), "o": r3(e["origin"]), "r": r3(e["rotation"]), "uv": uv}
        if voile: c["v"] = 1; CLAIR[0] += 1
        elif g and min(g) == 2: c["g"] = 1; stats["plein"] += 1
        elif max(g, default=0): c["m"] = 1; stats["partiel"] += 1
        cubes.append(c); return
    i = len(bones); bones.append({"n": n["name"], "p": parent, "o": r3(n["origin"]), "r": r3(n.get("rotation", [0, 0, 0]))})
    for c in n["children"]: walk(c, i)
for n in d["outliner"]: walk(n, -1)
names = [b["n"] for b in bones]; anims = {}
SIGN = {"rotation": (-1, -1, 1), "position": (-1, 1, 1), "scale": (1, 1, 1)}
for a in d["animations"]:
    ch = {}
    for an in a["animators"].values():
        out = {}
        for kf in an["keyframes"]: assert kf["interpolation"] == "linear" and len(kf["data_points"]) == 1
        for name, short in (("rotation", "r"), ("position", "p"), ("scale", "s")):
            ks = sorted((k["time"], [float(k["data_points"][0][q])*s for q, s in zip("xyz", SIGN[name])]) for k in an["keyframes"] if k["channel"] == name)
            if ks: out[short] = [x for t, v in ks for x in (round(t, 4), *(round(y, 3)+0. for y in v))]
        if out: ch[str(names.index(an["name"]))] = out
    anims[a["name"].split(".")[-1]] = {"len": a["length"], "loop": a["loop"] == "loop", "n": 0, "ch": ch}
json.dump({**({"mist": 1} if CLAIR[0] else {}), **({"lift": float(sys.argv[5])} if len(sys.argv) > 5 else {}), "w": d["resolution"]["width"], "h": d["resolution"]["height"], "bones": bones, "cubes": cubes, "anims": anims}, open(RES+"zoan/"+NAME+".json", "w"), separators=(",", ":"))
Image.fromarray(tex).save(RES+"textures/entity/zoan_"+NAME+".png"); g = tex.copy(); g[~lit] = 0; Image.fromarray(g).save(RES+"textures/entity/zoan_"+NAME+"_glow.png")
print(len(bones), "os", len(cubes), "cubes", sum(1 for c in cubes for u in c["uv"] if u), "faces", stats)
