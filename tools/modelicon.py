"""Icone 20 x 20 tiree d'un modele de zoan/. Usage : python3 tools/modelicon.py <modele> <icone> <axe regarde : x, y (de dessus) ou z> <rotation en degres> [debut du nom des os a garder]"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
name, icon, axis, turn = sys.argv[1], sys.argv[2], sys.argv[3], math.radians(float(sys.argv[4])); RES = "src/main/resources/assets/onepiecemod/"
m = json.load(open(RES+"zoan/"+name+".json")); tex = np.array(Image.open(RES+"textures/entity/zoan_"+name+".png").convert("RGBA")).astype(float)
def rot(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
F = [((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)), ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), ((1, 1, 0), (1, 1, 1), (1, 0, 1), (1, 0, 0)), ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))]
polys = []
for c in m["cubes"]:
    if len(sys.argv) > 5 and not m["bones"][c["b"]]["n"].startswith(tuple(sys.argv[5].split(","))): continue
    a, b, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), rot(c["r"])
    for f, uv in zip(F, c["uv"]):
        if not uv: continue
        p = np.array([R@(a+(b-a)*np.array(q)-o)+o for q in f]); u0, u1, v0, v1 = min(uv[0], uv[2]), max(uv[0], uv[2]), min(uv[1], uv[3]), max(uv[1], uv[3])
        t = tex[int(v0):max(int(v0)+1, int(round(v1))), int(u0):max(int(u0)+1, int(round(u1)))].reshape(-1, 4); t = t[t[:, 3] > 60]
        if not len(t): continue
        q, depth = (np.stack([p[:, 2], p[:, 1]], 1), p[:, 0].mean()) if axis == "x" else (np.stack([p[:, 0], -p[:, 2]], 1), p[:, 1].mean()) if axis == "y" else (p[:, :2], -p[:, 2].mean())
        q = q@np.array([[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]]); polys.append((depth, q, tuple(int(v) for v in t[:, :3].mean(0))))
pts = np.concatenate([q for _, q, _ in polys]); lo, hi = pts.min(0), pts.max(0); s = 270/max(hi-lo); mid = (lo+hi)/2
im = Image.new("RGBA", (300, 300)); d = ImageDraw.Draw(im)
for _, q, col in sorted(polys, key=lambda k: k[0]): d.polygon([(150+(x-mid[0])*s, 150-(y-mid[1])*s) for x, y in q], fill=col+(255,))
im = im.resize((20, 20), Image.BOX); a = im.getchannel("A").point(lambda v: 255 if v > 110 else 0); im.putalpha(a)
base = Image.new("RGBA", (20, 20), (46, 24, 12, 255)); base.putalpha(a.filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(RES+"textures/gui/skill/"+icon+".png")
