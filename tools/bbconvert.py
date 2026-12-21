"""Convertit les modeles Blockbench (.bbmodel) des leopards en un JSON compact lu par le mod (client/LeoModel.java).

Usage : python3 tools/bbconvert.py <dossier des modeles Blockbench>
La pose de depart est celle du fichier ; on y ajoute la hauteur qui pose les pieds sur le sol (champ "yoff").
"""
import base64, json, math, os, sys
import numpy as np

SRC = sys.argv[1]
OUT_JSON = "src/main/resources/assets/onepiecemod/neko/"
OUT_TEX = "src/main/resources/assets/onepiecemod/textures/entity/"
FACES = ["north", "south", "east", "west", "up", "down"]

JOBS = [
    ("1_humanoide/leopard_humanoide.bbmodel", "leo_humanoid", {"head": (None, 0.0, None)}),
    ("2_humanoide_fumee/leopard_humanoide_fumee.bbmodel", "leo_smoke", {"head": (None, 0.0, None)}),
    ("3_quadrupede/leopard_quadrupede_pose_neutre.bbmodel", "leo_quad", {}),
]


def rot(r):
    rx, ry, rz = [math.radians(a) for a in r]
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


def convert(path, name, override):
    d = json.load(open(os.path.join(SRC, path)))
    cubes_by_id = {e["uuid"]: e for e in d["elements"]}
    bones, cubes = [], []

    def walk(node, parent):
        if isinstance(node, str):
            e = cubes_by_id[node]
            size = [e["to"][i] - e["from"][i] for i in range(3)]
            cubes.append({
                "b": parent, "f": e["from"], "t": e["to"],
                "o": e.get("origin", [0, 0, 0]), "r": e.get("rotation", [0, 0, 0]),
                "uv": [e["faces"][f]["uv"] for f in FACES]})
            return
        r = list(node.get("rotation", [0, 0, 0]))
        for k, (rx, ry, rz) in override.items():
            if node["name"] == k:
                r = [r[0] if rx is None else rx, r[1] if ry is None else ry, r[2] if rz is None else rz]
        idx = len(bones)
        bones.append({"n": node["name"], "p": parent, "o": node["origin"], "r": r})
        for c in node.get("children", []):
            walk(c, idx)

    for n in d["outliner"]:
        walk(n, -1)

    # cinematique directe pour trouver le point le plus bas (les pieds posent sur le sol)
    world = []
    for b in bones:
        chain = []
        i = bones.index(b)
        while i >= 0:
            chain.append(i)
            i = bones[i]["p"]
        world.append(chain[::-1])

    def to_world(point, bone):
        p = np.array(point, float)
        for i in reversed(world[bone]):
            o = np.array(bones[i]["o"], float)
            p = rot(bones[i]["r"]) @ (p - o) + o
        return p

    low = 1e9
    hi = -1e9
    zlo, zhi = 1e9, -1e9
    for c in cubes:
        for x in (c["f"][0], c["t"][0]):
            for y in (c["f"][1], c["t"][1]):
                for z in (c["f"][2], c["t"][2]):
                    p = np.array([x, y, z], float)
                    if any(c["r"]):
                        o = np.array(c["o"], float)
                        p = rot(c["r"]) @ (p - o) + o
                    w = to_world(p, c["b"])
                    low = min(low, w[1])
                    hi = max(hi, w[1])
                    zlo, zhi = min(zlo, w[2]), max(zhi, w[2])
    out = {"top": round(hi - low, 2), "len": round(zhi - zlo, 2), "w": d["resolution"]["width"], "h": d["resolution"]["height"], "yoff": round(-low, 3), "bones": bones, "cubes": cubes}
    os.makedirs(OUT_JSON, exist_ok=True)
    os.makedirs(OUT_TEX, exist_ok=True)
    json.dump(out, open(OUT_JSON + name + ".json", "w"), separators=(",", ":"))
    src = d["textures"][0]["source"].split(",", 1)[1]
    open(OUT_TEX + name + ".png", "wb").write(base64.b64decode(src))
    print(name, "haut", round(hi - low, 2), "long", round(zhi - zlo, 2), len(bones), "os", len(cubes), "cubes, yoff", out["yoff"])


for job in JOBS:
    convert(*job)
