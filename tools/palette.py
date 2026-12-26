"""Ramene la texture d'un bateau a 256 couleurs choisies pour elle : le fichier pese trois fois moins et l'oeil n'y voit rien (ecart moyen de 3 sur 255).

Usage : python3 -I tools/palette.py <nom> [nom...]   (zoan/<nom>.json et textures/entity/zoan_<nom>.png ; ce qu'aucune face ne montre est vide)
Demande numpy, Pillow et pyoxipng.
"""
import io, json, sys
import numpy as np, oxipng
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; RES = "src/main/resources/assets/onepiecemod/"
def lab(rgb):
    c = np.asarray(rgb, np.float32)/255; c = np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92)
    l = np.cbrt(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], np.float32).T)
    return (l @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]], np.float32).T).astype(np.float32)
def near(X, C):
    out, d, c2 = np.empty(len(X), np.int32), np.empty(len(X), np.float32), (C*C).sum(1)
    for i in range(0, len(X), 20000):
        x = X[i:i+20000]; D = (x*x).sum(1)[:, None]+c2-2*x @ C.T; a = D.argmin(1); out[i:i+20000] = a; d[i:i+20000] = D[np.arange(len(x)), a]
    return out, np.maximum(d, 0)
def run(name, K=255):
    path = RES+"textures/entity/zoan_"+name+".png"; im = np.array(Image.open(path).convert("RGBA")); H, W = im.shape[:2]; used = np.zeros((H, W), bool)
    for c in json.load(open(RES+"zoan/"+name+".json"))["cubes"]:
        for u in c["uv"]:
            if u: used[max(0, int(np.floor(min(u[1], u[3])))-1):int(np.ceil(max(u[1], u[3])))+1, max(0, int(np.floor(min(u[0], u[2])))-1):int(np.ceil(max(u[0], u[2])))+1] = True
    used &= im[..., 3] > 127; v = im[used][:, :3].astype(np.int32); u, cnt = np.unique(v[:, 0] << 16 | v[:, 1] << 8 | v[:, 2], return_counts=True); rgb = np.stack([u >> 16, u >> 8 & 255, u & 255], 1)
    X = lab(rgb)*np.array([1, 1.3, 1.3], np.float32); w = cnt**.7; rng = np.random.default_rng(1); C = X[[w.argmax()]]; _, d = near(X, C)
    for _ in range(K-1):  # k-moyennes++ : les couleurs rares et lointaines ont aussi leur place
        p = w*d; C = np.vstack([C, X[rng.choice(len(X), p=p/p.sum())]]); d = np.minimum(d, ((X-C[-1])**2).sum(1))
    for _ in range(25):
        a, d = near(X, C); s = np.bincount(a, w, K)
        for j in range(3): C[:, j] = np.where(s > 0, np.bincount(a, w*X[:, j], K)/np.maximum(s, 1e-9), C[:, j])
    a, d = near(X, C); s = np.bincount(a, cnt, K); pal = np.stack([np.bincount(a, cnt*rgb[:, j], K)/np.maximum(s, 1) for j in range(3)], 1).round().astype(np.uint8)
    lut = np.zeros(1 << 24, np.uint8); lut[u] = a+1; q = im.astype(np.int32); idx = lut[q[..., 0] << 16 | q[..., 1] << 8 | q[..., 2]]; idx[~used] = 0
    P = Image.fromarray(idx, "P"); P.putpalette(b"\0\0\0"+pal.tobytes()); b = io.BytesIO(); P.save(b, "PNG", transparency=0, compress_level=1); open(path, "wb").write(oxipng.optimize_from_memory(b.getvalue(), level=2))
    e = np.abs(np.vstack([[[0, 0, 0]], pal])[idx[used]]-im[used][:, :3].astype(int)).max(1); print(name, len(u), "couleurs, ecart moyen %.2f, 99 %% sous %d" % (e.mean(), np.percentile(e, 99)))
for n in sys.argv[1:]: run(n)
