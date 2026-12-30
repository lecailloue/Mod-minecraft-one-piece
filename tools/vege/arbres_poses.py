"""Les arbres sculptes, ranges en morceaux d'un bloc et prets a poser dans l'ile. MODELES : {nom: Modele}. poser(nom, x, y, z, tour) les met dans le volume."""
import os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculpte as S
import colosse; import temples; import tombeau; RUINES = {**colosse.TOUT, **temples.TOUT, **tombeau.TOUT}   # le dieu endormi : une statue, mais taillee et rangee comme un arbre
TRONC2 = lambda n: "ecorce_olivier" if n[:4] == "dieu" else temples.QUATRE(n) if n[:4] == "rui_" else "cube_glycine"   # la quatrieme matiere : une racine sur la statue, des fleurs ailleurs
TEINTES = {"cube_cerisier": ([(255, 240, 246), (255, 222, 236), (255, 204, 226), (252, 178, 210)], 13), "cube_olivier": ([(255, 255, 240), (240, 250, 224), (226, 238, 206)], 12), "cube_pin": ([(255, 255, 225), (236, 246, 206), (214, 230, 196)], 14), "cube_cypres": ([(255, 255, 225), (238, 246, 212), (218, 232, 202)], 9), "cube_erable": ([(246, 132, 64), (232, 92, 56), (214, 64, 50), (178, 42, 46)], 12),
    "cube_erable_vert": ([(190, 220, 104), (158, 208, 96), (132, 188, 88)], 12), "cube_figuier": ([(255, 255, 230), (232, 244, 210), (212, 230, 192)], 11), "cube_laurier": ([(255, 255, 235), (230, 242, 210), (206, 226, 190)], 10), "cube_bosquet": ([(255, 255, 215), (236, 246, 200), (212, 228, 184)], 13)}
NOMS = {"cer": ("Cerisier", "Cherry Tree"), "oli": ("Olivier", "Olive Tree"), "pin": ("Pin japonais", "Japanese Pine"), "parasol": ("Pin parasol", "Stone Pine"), "cyp": ("Cyprès", "Cypress"), "era": ("Érable rouge", "Red Maple"), "erv": ("Érable vert", "Green Maple"), "figuier": ("Figuier", "Fig Tree"), "laurier": ("Laurier", "Laurel"), "chene": ("Chêne vert", "Holm Oak"), "glycine": ("Glycine", "Wisteria"), "buis": ("Buis", "Boxwood"), "dieu": ("Dieu endormi", "Sleeping God"), "rui": ("Vestige", "Ruin")}
AGES = {"": ("adulte", "Adult"), "jeune": ("jeune", "Young"), "jeune2": ("jeune, penché", "Young, Leaning"), "vase": ("jeune, en vase", "Young, Vase-Shaped"), "penche": ("penché", "Leaning"), "boule": ("jeune, rond", "Young, Round"), "adulte": ("adulte", "Adult"), "large": ("large", "Broad"), "vent": ("sous le vent", "Windswept"), "haut": ("élancé", "Slender"), "grand": ("grand", "Large"), "couche": ("couché", "Reclining"), "double": ("à deux troncs", "Twin-Trunked"), "pleureur": ("pleureur", "Weeping"), "ancien": ("ancien", "Ancient"), "tordu": ("ancien, tordu", "Ancient, Twisted"), "geant": ("géant", "Giant"), "rond": ("rond", "Round"), "creux": ("ancien, creux", "Ancient, Hollow"), "noueux": ("ancien, noueux", "Ancient, Gnarled"),
    "compact": ("compact", "Compact"), "sinueux": ("sinueux", "Winding"), "droit": ("droit", "Upright"), "ouvert": ("ouvert", "Open"), "plat": ("étalé", "Spreading"), "falaise": ("de falaise", "Cliffside"), "drapeau": ("en drapeau", "Flag-Shaped"), "mince": ("mince", "Narrow"), "ventru": ("ventru", "Full"), "vieux": ("vieux", "Old"), "socle": ("socle", "Pedestal")}
class Modele:
    """cases : la place de chaque morceau ; faces : le maillage, range par morceau (debut[i]:debut[i+1])."""
    def __init__(s, nom, a):
        F = a.blocs(); k = F["x"].astype(np.int64)*1000003+F["y"]*1009+F["z"]; o = np.argsort(k, kind="stable"); F, k = F[o], k[o]; d = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); s.nom, s.tb, s.tf, s.faces, s.debut = nom, a.tb, a.tf, F, np.r_[d, len(F)]; s.cases = np.stack([F["x"][d], F["y"][d], F["z"][d]], 1); n = len(d)
        s.boite, s.dur, s.octets, s.bois = [], np.zeros(n, np.uint8), [], np.zeros(n, bool); L = a.lo
        for i, c in enumerate(s.cases):
            q = (c-L)*4; m = a.M[q[0]:q[0]+4, q[1]:q[1]+4, q[2]:q[2]+4]; w = (m == S.BOIS) | (m == S.MOUSSE); s.dur[i] = w.sum() >= 14; s.bois[i] = w.any(); e = np.argwhere(w if s.dur[i] else m > 0); a0, b0 = e.min(0), e.max(0)+1; s.boite.append([a0[0], b0[0], a0[1], b0[1], a0[2], b0[2]])
        f = F; o1 = f["d"] | f["plan"] << 3; o2 = f["u0"] | (f["u1"]-f["u0"]-1) << 2 | f["v0"] << 4 | (f["v1"]-f["v0"]-1) << 6; o3 = f["tex"] << 4 | f["ton"]; o = np.stack([o1, o2, o3], 1).astype(np.uint8); s.octets = [o[s.debut[i]:s.debut[i+1]].tobytes() for i in range(n)]
        s.tours = 1 if n > 1500 else 2 if n > 330 and nom[:8] != 'rui_roi_' else 4; s.blocs = (n+255)//256; h = s.cases; s.r = float(np.hypot(h[:, 0], h[:, 2]).max()); s.h = int(h[:, 1].max())+1
        haut = h[h[:, 1] >= 0]; s.rc = float(np.percentile(np.hypot(haut[:, 0], haut[:, 2]), 88)); p = h[(h[:, 1] == 0) & s.bois]; s.rp = float(np.hypot(p[:, 0], p[:, 2]).max()) if len(p) else 0.; s._v = {}
    def etat(s, i, t): k = i//256; j = i-256*k; return f"o:arbre_{s.nom}"+(f"_{k}" if k else "")+f"[a={j % 16},b={j//16}"+(f",tour={t}]" if s.tours > 1 else "]")
    def tourne(s, t):
        """Les cases apres t quarts de tour, et leurs numeros de bloc."""
        t %= s.tours
        if t not in s._v:
            import moteur as M
            c = s.cases.copy()
            for _ in range(t): c = np.stack([-c[:, 2], c[:, 1], c[:, 0]], 1)
            s._v[t] = c, np.array([M.pid(s.etat(i, t)) for i in range(len(c))], np.uint16)
        return s._v[t]
def ranges(chemin, sources, tout):
    """Les modeles tailles, gardes d'une fois sur l'autre tant que leurs sources ne changent pas."""
    cle = str([os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)), f)) for f in sources])
    try: k_, m = pickle.load(open(chemin, "rb")); assert k_ == cle
    except Exception: m = {n: Modele(n, f()) for n, f in tout.items()}; __name__ != "__main__" and pickle.dump((cle, m), open(chemin, "wb"))
    return m
MODELES = ranges("/tmp/ile/modeles.pkl", ("sculpte.py",), S.TOUT) if "temples" not in sys.argv[0] else {}; "temples" in sys.argv[0] or MODELES.update(ranges("/tmp/ile/ruines.pkl", ("sculpte.py", "colosse.py", "temples.py", "tombeau.py"), RUINES))
def poser(nom, x, y, z, t=0, gene=.03, libre=None, force=False, chemin=None):
    """Pose l'arbre, le pied en (x, y, z). Refuse s'il mord trop sur ce qui est deja la (gene : la part des morceaux perdus). libre(i, k) : les colonnes permises."""
    import moteur as M
    m = MODELES[nom]; c, v = m.tourne(t); i, k, j = c[:, 0]+x-M.X0, c[:, 2]+z-M.Z0, c[:, 1]+y-M.Y0
    if i.min() < 0 or k.min() < 0 or i.max() >= M.N or k.max() >= M.N or j.max() >= M.NY: return False
    air = (M.V[i, k, j] <= 1) & ((j+M.Y0 > M.H[i, k]) | (M.V[i, k, j] == 1)); haut = c[:, 1] >= 0
    if not force and (~air & haut & (j+M.Y0 > M.H[i, k]+(0 if gene else 0)) & (M.V[i, k, j] > 1)).sum() > gene*haut.sum(): return False
    if chemin is not None and (chemin[i, k] & (j+M.Y0 <= M.H[i, k]+4)).any(): return False   # rien ne barre un sentier
    if libre is not None: air &= libre[i, k]
    M.V[i[air], k[air], j[air]] = v[air]; return True
