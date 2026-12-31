"""Le partage des sculptures en cases de jeu : chaque case garde ses facettes, sa boite de choc et sa lumiere."""
import numpy as np
from atelier import ANIM; from formes import Forme
from sculptures import S, lire
D = lire()
MOU = ("sc_feu", "sc_chute", "sc_feuille", "sc_tige", "sc_mousse", "sc_etoffe", "sc_onde", "sc_toile", "sc_macrame", "sc_frange", "sc_filet", "sc_corde")
from textures import TEX
TEX.update({"ic_"+n: a for n, a in D.pop("_icones").items()})
def Morceau(q): f = Forme(); f.q = q; return f
SCULPTURES = {}   # nom -> [(dx, dy, dz, bloc)], pour une sculpture tournee vers le nord
def partage(nom, k=1., pas=1, dec=(0, 0)):
    """k : l'echelle ; pas : la taille des cases porteuses (les autres cases d'un colosse ne sont que pleines)."""
    F = D[nom.split("+")[0]]; col = S[nom.split("+")[0]].get("col"); C = {}; B = {}
    for p, uv, t, c, n, f in F:
        p = (p-(.5, 0, .5))*k+(.5+dec[0], 0, .5+dec[1]); m = p.mean(0)-np.asarray(n)*.02; a = (0, 0, 0) if S[nom.split("+")[0]].get("une") else (0, int(max(0, m[1])), 0) if col else tuple(int(v) for v in np.floor(m/pas)*pas); a = (a[0], max(0, a[1]), a[2]); C.setdefault(a, []).append((p-a, np.asarray(uv), t, c, np.broadcast_to(n, (4, 3)), f))
        if not t.startswith(MOU):
            lo, hi = np.floor(p.min(0)+.02).astype(int), np.floor(p.max(0)-.02).astype(int)
            for i in np.ndindex(*np.maximum(hi-lo+1, 1)):
                b = tuple(int(v) for v in lo+i); q = np.clip(np.stack([p.min(0), p.max(0)])-b, 0, 1)
                if (q[1]-q[0]).max() > .06: B.setdefault(b, []).append(q)
    if col: B = {b: l for b, l in B.items() if b[0] == b[2] == 0 and (b[1] == 0 or not S[nom.split("+")[0]].get("une"))}
    boites = {b: [[float(round(v*16, 1)) for v in np.r_[np.min([q[0] for q in l], 0), np.max([q[1] for q in l], 0)]]] for b, l in B.items() if b[1] >= 0}; return C, boites
def enregistre(P, nom, bloc, k=1., pas=1, fr=None, en=None, dec=None):
    """Range la sculpture dans la liste des plantes (P) : un bloc par case ; le premier, au pied, est celui qu'on tient en main."""
    d = S[nom]; C, B = partage(nom, k, pas, dec or d.get("dec", (0, 0))); fr, en = fr or d["fr"], en or d["en"]; L = []; cles = sorted(set(C) | {b for b, l in B.items() if pas == 1 and np.prod(np.array(l[0][3:])-l[0][:3]) > 1400}, key=lambda a: (a[1], a != (0, 0, 0), a)); assert cles[0] == (0, 0, 0) or (0, 0, 0) not in C, cles[0]
    if (0, 0, 0) not in C: cles = [(0, 0, 0)]+[c for c in cles if c != (0, 0, 0)]
    n = 0
    for a in cles:
        q = C.get(a, []); b = B.get(a, [[0, 0, 0, 16, 16, 16]] if not q else [])
        if not q and a != (0, 0, 0): L.append((*a, "tronc_corps")); continue
        nb = bloc+(f"_{n}" if n else ""); n += 1; feu = any(t.startswith("sc_feu") or t in ("sc_braise", "sc_braise_v", "sc_perle") or t == "sc_cristal" and d.get("lum") for _, _, t, *_ in q); L.append((*a, nb))
        P[nb] = dict(genre="sculpt", formes=[Morceau(q or C[min(C, key=lambda c: sum(abs(v) for v in c))][:1])], fr=fr, en=en, boite=b if pas == 1 or not b or np.prod(np.array(b[0][3:])-b[0][:3]) > 1400 else [], lum=d.get("lum", 0) if feu else 0, sculpture=bloc, case=list(a), icone="ic_"+nom, scelle=d.get("scelle"))
    if pas > 1:   # un colosse : ses cases pleines arretent le joueur
        pris = {l[:3] for l in L}
        for b, l in B.items():
            v = np.array(l[0]); 
            if b[1] >= 0 and b not in pris and np.prod(v[3:]-v[:3])/4096 > .3: L.append((*b, "tronc_corps"))
    SCULPTURES[bloc] = L
