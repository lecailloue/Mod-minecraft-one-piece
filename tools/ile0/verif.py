"""Un parcours a pied de toute l'ile : escaliers, rues, pontons, remparts. Lance par ile.py apres finir()."""
import ctypes, re
from scipy import ndimage as nd
import moteur as M
from moteur import *
ESCALIERS, PONTONS, PASSAGES = [], [], []   # remplis pendant la construction : (nom, depart, arrivee) en coordonnees du monde
LIBRE = re.compile(r"air$|short_grass|tall_grass|fern|poppy|dandelion|tulip|daisy|bluet|cornflower|allium|orchid|lilac|peony|rose_bush|sunflower|lavande|tomates|vigne|ble_murs|wheat|carrots|potatoes\[|beetroots|stem|petals|lierre|etendard|filet|linge|fanions|ampoules|affiche|enseigne|_sign|torch|lever|_door|fence_gate|ladder|carpet|jardiniere_x|lily")
def hauteurs():
    t = np.zeros((len(PAL), 2), np.uint8)
    for i, n in enumerate(PAL):
        if i < 2: continue
        b = n.split("[")[0]
        if n == "water" or b == "water" : t[i] = 0; continue
        if LIBRE.search(b) and "trapdoor" not in b and "leaves" not in b and b != "flowering_azalea_leaves": continue
        if ("stairs" in b or "escalier" in b): t[i] = (8, 16) if "half=bottom" in n else (16, 16); continue
        if re.search(r"_fence$|_wall$", b): t[i] = 24; continue
        if "trapdoor" in b: t[i] = 16 if "half=top" in n else 3 if "open=false" in n else 0; continue
        t[i] = max(q[4] for q in modele(n)[0]); 
        if min(q[1] for q in modele(n)[0]) >= 9 and t[i][0] < 16: t[i] = 0
    return t
def tetes():
    """Chaque marche suivie d'une autre marche demande trois blocs de vide au-dessus d'elle : sinon on se cogne en montant."""
    hts = hauteurs().max(1); d = {}; mauvais = []; total = 0
    for i, n in enumerate(PAL):
        if n and not re.search("tuile|chaume", n) and re.search("stairs|escalier", n.split("[")[0]) and "half=bottom" in n: d.setdefault(re.search(r"facing=(\w+)", n)[1], []).append(i)
    for f, ids in d.items():
        dx, dz = D4[f]; m = np.isin(V, ids); suite = np.zeros_like(m); u = np.roll(m, (-dx, -dz, -1), (0, 1, 2)); suite = m & u; x, z, y = np.nonzero(suite); total += len(x)
        libre2 = (hts[V[x, z, y+1]] == 0) & (hts[V[x, z, y+2]] == 0)   # sinon c'est un toit ou un decor, personne n'y monte
        b = libre2 & (hts[V[x, z, np.minimum(y+3, NY-1)]] > 0); mauvais += [(int(i)+X0, int(k)+Y0, int(j)+Z0, PAL[V[i, j, k+3]].split("[")[0]) for i, j, k in zip(x[b], z[b], y[b])]
    for q in mauvais:  # un parapet pose trop bas au-dessus d'une marche : on l'ote
        if "_wall" in q[3] or "_fence" in q[3]: V[q[0]-X0, q[2]-Z0, q[1]+3-Y0] = 1
    print("marches sous plafond bas :", len(mauvais), "sur", total); [print("  ", q) for q in mauvais[:40]]
def verifier():
    tetes()
    lib = M._so or ctypes.CDLL("/tmp/ile/rendu.so"); lib.marche.restype = ctypes.c_long; hts = hauteurs(); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); bad = 0
    def va(dep, pas, chute, bb):
        bits = np.zeros(N*N*NY//8+1, np.uint8); d = np.array([dep[0]-X0, dep[1], dep[2]-Z0], np.int32); b = np.array([max(1, bb[0]-X0), max(1, bb[1]-Z0), min(N-2, bb[2]-X0), min(N-2, bb[3]-Z0)], np.int32); n = lib.marche(q(V), q(H), N, NY, Y0, q(hts), q(d), ctypes.c_double(pas), ctypes.c_double(chute), q(b), q(bits)); return bits, n
    def vu(bits, x, y, z): k = ((x-X0)*N+z-Z0)*NY+y-Y0; return bool(bits[k >> 3] >> (k & 7) & 1)
    for nom, a, b in ESCALIERS+PONTONS+PASSAGES:
        m = 14; bits, n = va(a, .6, .6, (min(a[0], b[0])-m, min(a[2], b[2])-m, max(a[0], b[0])+m, max(a[2], b[2])+m))
        if not any(vu(bits, b[0]+i, b[1]+j, b[2]+k) for i in (-1, 0, 1) for k in (-1, 0, 1) for j in (-1, 0, 1)): bad += 1; print("BLOQUE", nom, a, b, n)
    print("verifies :", len(ESCALIERS), "escaliers", len(PONTONS), "pontons", len(PASSAGES), "passages ;", bad, "bloques")
    g = (0+8, int(H[8-X0, 0-Z0]), 0); bits, n = va(g, .6, .6, (X0, Z0, X0+N, Z0+N)); col = np.unpackbits(bits, bitorder="little")[:N*N*NY].reshape(N, N, NY); at = np.zeros((N, N), bool); y = np.clip(H-Y0, 0, NY-2)[..., None]
    for j in (0, 1): at |= np.take_along_axis(col, y+j, 2)[..., 0] > 0
    del col; pave = np.isin(T, [i for i, n_ in enumerate(PAL) if re.search("pave_|polished_andesite$|dirt_path|spruce_planks", n_)]); o = np.take_along_axis(V, y+1, 2)[..., 0]; ouvert = pave & (hts[o][..., 0] <= 8); lb, c = nd.label(ouvert & ~at); sz = np.bincount(lb.ravel()); print("rues atteintes sans sauter :", int((ouvert & at).sum()), "sur", int(ouvert.sum()))
    for j in np.argsort(-sz[1:])[:14]:
        if sz[j+1] >= 12: i, k = np.nonzero(lb == j+1); print("  isole", int(sz[j+1]), "vers", int(np.median(i))+X0, int(np.median(H[i, k])), int(np.median(k))+Z0, "x", i.min()+X0, i.max()+X0, "z", k.min()+Z0, k.max()+Z0)
    if os.environ.get("COL"):
        for x, z in json.loads(os.environ["COL"]): h = int(H[x-X0, z-Z0]); print("col", x, z, h, [PAL[v] for v in V[x-X0, z-Z0, h-1-Y0:h+6-Y0]])
    if os.environ.get("CARTE"):
        for x0, x1, z0, z1 in json.loads(os.environ["CARTE"]):
            print("carte", x0, z0)
            for z in range(z0, z1): print("%5d " % z + "".join((lambda i, k: "." if at[i, k] else "#" if hts[V[i, k, H[i, k]+1-Y0]][0] > 8 else str(H[i, k] % 10))(x-X0, z-Z0) for x in range(x0, x1)))
    # le rempart : aucune colonne ouverte sur le tour, sauf les deux portes
    mur = lambda x0, x1, z0, z1, ax: (V[x0-X0:x1-X0, z0-Z0:z1-Z0, 87-Y0] > 1).any(ax)
    tr = [("nord", int(i)-645) for i in np.flatnonzero(~mur(-645, -354, -580, -569, 1))]+[("sud", int(i)-645) for i in np.flatnonzero(~mur(-645, -354, -311, -300, 1))]+[("est", int(i)-575) for i in np.flatnonzero(~mur(-362, -350, -575, -304, 0)) if not -446 < i-575 < -434]+[("ouest", int(i)-575) for i in np.flatnonzero(~mur(-650, -640, -575, -304, 0)) if not -405 < i-575 < -395]; print("trous dans le rempart :", len(tr), tr[:8])
