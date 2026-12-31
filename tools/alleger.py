"""Allege les textures des grandes creatures : 256 couleurs choisies au mieux (libimagequant), sans toucher a la taille. On ne garde le resultat que s'il est fidele et plus leger.
Usage : python3 tools/alleger.py [ecart moyen tolere, 0 a 255] (demande pip install libimagequant pyoxipng)."""
import glob, io, os, sys
import numpy as np, libimagequant as liq, oxipng
from PIL import Image
D = "src/main/resources/assets/onepiecemod/textures/entity/"
def reduire(a, d=.6):
    at = liq.Attr(); at.speed = 1; at.max_colors = 256; h, w = a.shape[:2]; im = at.create_rgba(a.tobytes(), w, h, 0); r = im.quantize(at); r.dithering_level = d
    ids = np.frombuffer(bytes(r.remap_image(im)), np.uint8).reshape(h, w); p = [(c.r, c.g, c.b, c.a) for c in r.get_palette()]; return ids, np.array(p+[(0, 0, 0, 0)]*(256-len(p)), np.uint8)
def ecart(a, b): A, B = (x[..., :3].astype(float)*(x[..., 3:]/255.) for x in (a, b)); v = a[..., 3] > 0; return float(np.sqrt(((A-B)**2).mean(-1)[v].mean())) if v.any() else 0.
if __name__ == "__main__":
    tol = float(sys.argv[1]) if len(sys.argv) > 1 else 3.; g = [0, 0, 0]
    for f in sorted(glob.glob(D+"*.png")):
        i = Image.open(f)
        if i.mode != "RGBA" or os.path.getsize(f) < 60000: continue
        a = np.array(i); a[a[..., 3] == 0] = 0; ids, p = reduire(a); e = ecart(a, p[ids]); s = io.BytesIO(); q = Image.fromarray(ids, "P"); q.putpalette(p[:, :3].tobytes()); q.save(s, "PNG", optimize=True, transparency=bytes(p[:, 3])); o = oxipng.optimize_from_memory(s.getvalue(), level=4); n0 = os.path.getsize(f)
        ok = e <= tol and len(o) < .9*n0; g[0] += n0; g[1] += len(o) if ok else n0; g[2] += ok; print(f"{os.path.basename(f):40s} {n0:8d} {len(o):8d} ecart {e:.2f} {'' if ok else 'garde tel quel'}")
        if ok and "essai" not in sys.argv: open(f, "wb").write(o)
    print("total", [round(x/1e6, 1) for x in g[:2]], g[2])
