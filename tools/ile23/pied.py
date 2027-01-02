"""Verifie l'ile a pied, sans sauter, echelles comprises : chaque piece, chaque lieu, chaque bout de chemin est-il atteint ?"""
from moteur import *
import moteur as M, ctypes
def lieux(co, points, dep):
    lib = M._so or ctypes.CDLL("/tmp/ile/rendu.so"); lib.marche.restype = ctypes.c_long; hts = co.hauteurs_(); q = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for i, n in enumerate(PAL):
        if n.startswith(("o:feuilles_tombees", "o:lierre", "o:liane", "o:pavillon", "o:petit_pavillon", "o:grappe", "o:tapis_fort", "o:tapis_use", "o:tertre_gland", "o:racines_pendantes", "o:cocon_", "o:champi_mural", "o:guirlande_gl", "o:petite_porte", "o:petite_fen", "o:offrandes_arbre", "o:cascade_seve", "o:etagere_fioles_seve", "o:rouleaux_ecorce", "o:squelette_", "o:rai_lumiere", "o:lierre_relief", "o:drap_rambarde", "o:chaine_anneau")): hts[i] = 0
        if n.startswith("o:marche_tapis"): hts[i] = hts[next(j for j, m in enumerate(PAL) if m.startswith("o:pierre_fort_escalier") and "half=bottom" in m)]
        if n[:6] == "light[" or n.startswith("o:voie_mine"): hts[i] = 0
        if n[:9] == "@tonneau" or n == "@chest" or n[:5] in ("@mine", "@chat", "@arbr"): hts[i] = 15
    bits = np.zeros(N*N*NY//8+1, np.uint8); b = np.array([1, 1, N-2, N-2], np.int32); go = lambda x, y, z: lib.marche(q(V), q(H), N, NY, Y0, q(hts), q(np.array([x, y, z], np.int32)), ctypes.c_double(.6), ctypes.c_double(1.2), q(b), q(bits))
    vu = lambda x, z, y: 0 <= y < NY and bits[((x*N+z)*NY+y) >> 3] >> (((x*N+z)*NY+y) & 7) & 1; n = go(dep[0]-X0, dep[1], dep[2]-Z0); lad = {i for i, m in enumerate(PAL) if m.startswith("ladder")}; m = np.zeros(65536, bool); m[list(lad)] = True; col = []
    for x in range(1, N-1):
        if not V[x].any(): continue
        for z, y in np.argwhere(m[V[x]]):
            if not m[V[x, z, y-1]]: t = y; col.append((x, int(z), int(y), int(y+next(k for k in range(200) if not m[V[x, z, y+k]])-1)))
    mou = lambda v: v <= 1 or hts[v].max() == 0
    for _ in range(6):
        av = n
        for x, z, y0, y1 in col:
            pr = [(x+a, z+c) for a in (-1, 0, 1) for c in (-1, 0, 1)]
            if any(vu(a, c, y) for a, c in pr for y in range(y0-2, y0+1)):
                for a, c in pr:
                    for y in (y1, y1-1, y1+1):
                        if V[a, c, y] > 1 and hts[V[a, c, y]].max() == 16 and mou(V[a, c, y+1]) and mou(V[a, c, y+2]): n += go(a, y, c); break
        if n == av: break
    print("cases atteintes a pied :", n, "echelles", len(col)); bon = 0; rate = {}
    for nom, x, y, z, r in points:
        ok = any(vu(a-X0, c-Z0, y+j) for a in range(x-r, x+r+1) for c in range(z-r, z+r+1) if 0 < a-X0 < N-1 and 0 < c-Z0 < N-1 for j in (-1, 0, 1)); bon += ok; k = nom if not nom.startswith("chemin") else " ".join(nom.split()[:-1]); ok or rate.setdefault(k, []).append((x, y, z))
    for k, v in rate.items(): print("  PAS ATTEINT :", k, len(v), v[0])
    print("lieux atteints :", bon, "sur", len(points)); return bits
def plan(bits, co, x0, z0, x1, z1, y):
    """Une coupe : . atteint, # bouche (plus d'un demi-bloc), s un sol libre jamais atteint, espace le vide."""
    h = co.hauteurs_().max(1); print("plan y", y, "x", x0, "a", x1)
    def H_(x, z, q): v = int(V[x-X0, z-Z0, q]); return h[v] if v > 1 else 16 if v == 0 and q <= H[x-X0, z-Z0] else 0
    for z in range(z0, z1+1):
        print(f"{z:5d} "+"".join(("." if any(bits[k >> 3] >> (k & 7) & 1 for q in (y-1, y, y+1) for k in (((x-X0)*N+z-Z0)*NY+q,)) else "#" if H_(x, z, y+1) > 8 or H_(x, z, y+2) > 0 else "s" if H_(x, z, y) or H_(x, z, y+1) else " ") for x in range(x0, x1+1)))
