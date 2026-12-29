"""Verifie la cite et les hameaux a pied : depuis la grande place, sans sauter, atteint-on chaque maison et chaque lieu ? Et les marches sous un plafond trop bas."""
from moteur import *
import moteur as M, verif, ctypes
def hauteurs_():
    """Comme verif.hauteurs, mais les plantes et les feuillages se traversent."""
    from plantes import P as PL; h = verif.hauteurs()
    for i, n in enumerate(PAL):
        b = n[2:].split("[")[0]
        if n[:2] == "o:" and b in PL and PL[b]["genre"] == "sculpt": h[i] = max([q[4] for q in PL[b]["boite"]] or [0]); continue
        if n[:2] == "o:" and (b in PL and PL[b]["genre"] != "pierre" or b.startswith(("arbre_", "branche_", "ecume"))): h[i] = 0
    return h
def marche_(dep, bb=None):
    lib = M._so or ctypes.CDLL("/tmp/ile/rendu.so"); lib.marche.restype = ctypes.c_long; hts = hauteurs_(); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); bits = np.zeros(N*N*NY//8+1, np.uint8); d = np.array([dep[0]-X0, dep[1], dep[2]-Z0], np.int32); bb = bb or (X0, Z0, X0+N, Z0+N); b = np.array([max(1, bb[0]-X0), max(1, bb[1]-Z0), min(N-2, bb[2]-X0), min(N-2, bb[3]-Z0)], np.int32)
    n = lib.marche(q(V), q(H), N, NY, Y0, q(hts), q(d), ctypes.c_double(.6), ctypes.c_double(1.2), q(b), q(bits)); return bits, n
def lieux(points, dep):
    """points : (nom, x, y, z, rayon)."""
    bits, n = marche_(dep); print("cases atteintes a pied :", n); bon = 0
    for nom, x, y, z, r in points:
        ok = False
        for a in range(x-r, x+r+1):
            for b in range(z-r, z+r+1):
                if 0 < a-X0 < N-1 and 0 < b-Z0 < N-1:
                    k = ((a-X0)*N+b-Z0)*NY+y-Y0
                    if any(bits[(k+j) >> 3] >> ((k+j) & 7) & 1 for j in (-1, 0, 1)): ok = True
        bon += ok; ok or print("  PAS ATTEINT :", nom, (x, y, z))
    print("lieux atteints :", bon, "sur", len(points)); return bits
def carte(bits, chemin="/tmp/ile/pied.png", e=3):
    """Une carte : en vert les cases atteintes, en rouge le pave qu'on n'atteint pas."""
    from PIL import Image
    col = np.unpackbits(bits, bitorder="little")[:N*N*NY].reshape(N, N, NY); at = np.zeros((N, N), bool); y = np.clip(H-Y0, 0, NY-2)[..., None]
    for j in (0, 1): at |= np.take_along_axis(col, y+j, 2)[..., 0] > 0
    haut = col.any(2); del col; import rues; pav = USED.copy(); im = np.full((N, N, 3), 235, np.uint8); g = np.clip(90+(H-60)*1.4, 60, 235).astype(np.uint8); im[...] = g[..., None]; b = (V[..., ] > 1).any(2) & ~(np.take_along_axis(V, y+1, 2)[..., 0] <= 1); im[pav] = (230, 120, 110); im[b] = (60, 60, 70); im[haut & ~at] = (120, 160, 240); im[at] = (110, 200, 110); im[at & pav] = (30, 150, 60)
    np.savez('/tmp/ile/pied.npz', at=at, H=H, haut=haut, D=np.take_along_axis(V, y+1, 2)[..., 0], D2=np.take_along_axis(V, np.minimum(y+2, NY-1), 2)[..., 0], T=T, X0=X0, Z0=Z0, pal=np.array(PAL))
    Image.fromarray(im.transpose(1, 0, 2)).resize((N*e, N*e), 0).save(chemin)
