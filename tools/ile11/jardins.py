"""Ce qui fait vivre la cite : les statues, les fontaines de bambou et les braseros sculptes (tools/vege/sculptures.py), les glycines aux treilles et aux avant-toits,
les bambous et les petits arbres des rues et des places."""
from embellir import *
from plantes import SCULPTURES, P as PL
import vegetation as VG
from relief import ZONE
from vegetation import arbre_ici
from arbres_poses import MODELES
FACES = ("north", "east", "south", "west"); POSES = []
def cases_de(nom, x, y, z, f):
    for dx, dy, dz, b in SCULPTURES["sc_"+nom]:
        for _ in range(FACES.index(f)): dx, dz = -dz, dx
        yield x+dx, y+dy, z+dz, b
def sculpture(nom, x, y, z, f="north", force=False):
    """Pose une sculpture dont le pied est en (x, y, z), tournee vers f ; refuse si la place est prise, ou si le sol manque dessous."""
    L = list(cases_de(nom, x, y, z, f))
    if not (8 < x-X0 < N-8 and 8 < z-Z0 < N-8): return False
    if not force:
        for a, h, c, b in L:
            if DEGAGE[a-X0, c-Z0] and h <= y+2: return False
            v = V[a-X0, c-Z0, h-Y0]
            if v > 1 and (PAL[v][2:5] == "sc_" or PAL[v][2:].split("[")[0] not in PL): return False
            if h == y and V[a-X0, c-Z0, y-1-Y0] <= 1 and H[a-X0, c-Z0] != y-1: return False
    for a, h, c, b in L: V[a-X0, c-Z0, h-Y0] = pid("o:"+b+("" if b == "tronc_corps" else f"[facing={f}]"))
    for a, h, c, b in L:
        if h <= y+1: USED[a-X0, c-Z0] = True
    POSES.append((nom, x, y, z)); print("  +", nom, x, y, z, f); return True
def autour(nom, x, y, z, f="north", r=3):
    """Comme sculpture, mais cherche la place libre la plus proche."""
    for d in sorted(((a, b) for a in range(-r, r+1) for b in range(-r, r+1)), key=lambda q: q[0]**2+q[1]**2):
        if sculpture(nom, x+d[0], y, z+d[1], f): return True
    print("  pas de place pour", nom, (x, y, z)); return False
DEGAGE = np.zeros((N, N), bool); CITE = (slice(max(4, 400-X0), min(N-4, 760-X0)), slice(max(4, -230-Z0), min(N-4, 225-Z0)))   # on ne fouille que la cite : l'ile entiere tiendrait mal en memoire
def ou(noms):
    """Les cases (i, k, j) de la cite qui portent l'un de ces blocs."""
    m = np.zeros(65536, bool); m[[i for i, q in enumerate(PAL) if q[2:].split('[')[0] in noms]] = True; return np.argwhere(m[V[CITE]])+(CITE[0].start, CITE[1].start, 0)
def degager(l=9):
    """Devant chaque escalier, en bas comme en haut, et sur ses marches : un couloir ou rien ne se pose. Devant les portes aussi."""
    for p, w, n in VOLEES: DEGAGE[p.rect(-1, -l, w, n+l-1)] = True
    X0 < 400 and DEGAGE.__setitem__((slice(480-X0, 509-X0), slice(66-Z0, 75-Z0)), True)   # la grande allee du palais reste ouverte
    por = np.zeros(65536, bool); por[[i for i, q in enumerate(PAL) if "door[" in q and "trapdoor" not in q]] = True; D = por[V[CITE]].any(2); DEGAGE[CITE] |= nd.binary_dilation(D, np.ones((5, 5), bool)) & USED[CITE]
def ote(x, z, y, r=1, h=6):
    """Libere un emplacement : on retire l'ancien objet pose la."""
    V[x-r-X0:x+r+1-X0, z-r-Z0:z+r+1-Z0, y-Y0:y+h-Y0] = 0
def remplace():
    """Les anciens objets de la cite cedent la place aux nouveaux : braseros, statues assises, fontaines."""
    n = {}
    for vieux, neuf in (("grand_brasero", "brasero_ely"),):
        for i, k, j in ou((vieux,)):
            f = PAL[V[i, k, j]].split("facing=")[-1][:-1]; f = f if f in FACES else "north"
            if (V[i, k, j+1:j+3] > 1).any(): continue
            V[i, k, j] = 0; ok = sculpture(neuf, int(i)+X0, int(j)+Y0, int(k)+Z0, f); n[neuf] = n.get(neuf, 0)+ok
    print("remplaces", n)
PORTE = lambda: np.isin(V, [i for i, q in enumerate(PAL) if "door[" in q or "escalier" in q])
def plat_libre(i, k, r, h=5, demi=False):
    """Le carre de rayon r autour de (i, k) est-il plat, sec et vide sur h blocs ?"""
    s = (slice(i-r, i+r+1), slice(k-r, k+r+1)); y = int(H[i, k])
    return not DEGAGE[s].any() and (H[s] == y).all() and not (WL[s] > 0).any() and not DEMI[s].any() and (V[s][..., y+1-Y0:y+1+h-Y0] <= 1).all()
def pres_porte(i, k, r=3): y = int(H[i, k])+1-Y0; w = V[i-r:i+r+1, k-r:k+r+1, y:y+2]; return any("door[" in PAL[v] for v in np.unique(w))
ARB = ("cer_jeune", "era_jeune", "oli_jeune2", "cer_boule", "erv_jeune", "laurier_haut", "cer_vase", "oli_jeune", "cer_penche", "laurier")
def bambou_(x, z, y, petit=True):
    from arbres import bibliotheque; from poser import planter; global BAM
    BAM = BAM or bibliotheque(("bam", "bam_p")); l = BAM["bam_p" if petit else "bam"]; return planter(l[int(R.integers(len(l)))], x, y, z, int(R.integers(4)), False, None, False)
BAM = None
def bac(x, z, y, quoi):
    """Un bac de pierre claire de 3 x 3 et son petit arbre, ou sa touffe de bambou."""
    p = P(x, y, z); [p.set(a, 0, b, MO if a and b else PC) for a in (-1, 0, 1) for b in (-1, 0, 1)]; p.set(0, 0, 0, "o:gazon_frais" if quoi != "bambou" else "o:litiere_bambou"); USED[p.rect(-1, -1, 1, 1)] = True
    ok = bambou_(x, z, y+1) if quoi == "bambou" else arbre_ici(quoi, x, z, y+1)
    if quoi != "bambou": [p.libre(a, 1, b, "o:"+pick("petite_fougere", "campanules", "marguerites_ely", "lavande_ely")) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)) if 0]
    return ok
def arbres_des_rues():
    """De petits arbres dans un carre de terre, au bord des rues, un cote apres l'autre."""
    n = 0
    for r, s in enumerate(RUES):
        if not s.ok: continue
        d = 0
        for i in range(12, s.n-8, 3):
            if i-d < 20: continue
            for c in ((1, -1) if n % 2 else (-1, 1)):
                v = s.cote(i, c); x, z = np.rint(s.C[i]+v*(s.b-.7)).astype(int); a, b = I(x, z)
                if not plat_libre(a, b, 1) or pres_porte(a, b) or PIED[a-3:a+4, b-3:b+4].any() or s.w < 2.1: continue
                T[a, b] = pid("o:gazon_frais"); nom = ARB[int(R.integers(len(ARB)))]
                if arbre_ici(nom, x, z): n += 1; d = i; break
    print("arbres des rues", n)
def bacs():
    """Des bacs sur les terrasses et les places : un petit arbre ou une touffe de bambou, la ou il reste cinq cases de large."""
    n = 0; b_ = 0
    for x0, z0, x1, z1, y in TERRASSES+[(596, 8, 628, 40, 66), (618, -144, 650, -112, 67), (614, 64, 650, 140, 65)]:
        surf = (x1-x0+1)*(z1-z0+1); veut = max(1, min(9, surf//170)); c = [(x, z) for x in range(x0+3, x1-2) for z in range(z0+3, z1-2)]; R.shuffle(c); mis = []
        for x, z in c:
            if len(mis) >= veut: break
            i, k = I(x, z)
            if H[i, k] != y or any(abs(x-a)+abs(z-b) < 9 for a, b in mis) or not plat_libre(i, k, 2, 6) or pres_porte(i, k, 4) or PIED[i-3:i+4, k-3:k+4].any(): continue
            if T[i, k] in GAZON_ or not (V[i-4:i+5, k-4:k+5, y+1-Y0] > 1).any(): continue   # contre quelque chose, jamais au beau milieu
            q = "bambou" if (len(mis)+n) % 3 == 1 else ARB[int(R.integers(len(ARB)))]
            if bac(x, z, y+1, q): mis.append((x, z)); b_ += q == "bambou"
        n += len(mis)
    print("bacs", n, "dont bambous", b_)
GAZON_ = [pid(q) for q in ("grass_block", "moss_block", "o:gazon_frais", "o:mousse_sol")]
def bosquets_bambou():
    """Des bambous dans les jardins de la cite, au pied des murs et des haies."""
    s = (slice(max(8, 420-X0), min(N-8, 700-X0)), slice(max(8, -210-Z0), min(N-8, 215-Z0))); m = np.isin(T[s], GAZON_) & USED[s] & ~RUE[s] & ~PAS[s] & (WL[s] == 0); c = np.argwhere(m); c = c[R.permutation(len(c))]; n = 0; mis = []
    for i, k in c:
        if n >= 46: break
        i, k = int(i)+s[0].start, int(k)+s[1].start; y = int(H[i, k])+1-Y0
        if DEGAGE[i-1:i+2, k-1:k+2].any() or ZONE[i-2:i+3, k-2:k+3].any() or any(abs(i-a)+abs(k-b) < 7 for a, b in mis) or PIED[i-2:i+3, k-2:k+3].any() or pres_porte(i, k, 3): continue
        w = V[i-1:i+2, k-1:k+2, y:y+8]
        if any(PAL[v][2:].split("[")[0] not in PL for v in np.unique(w[w > 1])) or (H[i-1:i+2, k-1:k+2] != H[i, k]).any(): continue
        mur = (V[i-3:i+4, k-3:k+4, y+1] > 1); 
        if not mur.any(): continue
        V[i, k, y] = 0; T[i-1:i+2, k-1:k+2][m[i-s[0].start-1:i-s[0].start+2, k-s[1].start-1:k-s[1].start+2]] = pid("o:litiere_bambou")
        if bambou_(i+X0, k+Z0, y+Y0, R.random() < .6): n += 1; mis.append((i, k))
    print("bambous des jardins", n)
def portique(x, z, y, axe, larg, prof=2):
    """Un portique de marbre par-dessus une rue, coiffe de poutres sombres d'ou pendent les glycines. axe : le sens de la rue."""
    g = larg//2+1; p = P(x, y, z, 0 if axe == "z" else 1); t = lambda st: st
    for a in (-g, g):
        for b in (0, prof): p.set(a, 0, b, SPI); p.box(a, 1, b, a, 3, b, COL); p.set(a, 4, b, MO)
    p.box(-g-1, 5, 0, g+1, 5, 0, bis("x")); p.box(-g-1, 5, prof, g+1, 5, prof, bis("x"))
    for a in range(-g-1, g+2, 2): p.box(a, 6, -1, a, 6, prof+1, bis("z"))
    for a in range(-g-1, g+2):
        for b in range(-1, prof+2):
            if p.get(a, 6, b) <= 1 and R.random() < .75: p.set(a, 6, b, "o:lierre_libre" if R.random() < .25 else "o:glycine_royale_libre")
            if p.get(a, 5, b) <= 1 and (abs(a) >= g-1 or R.random() < .5): p.set(a, 5, b, "o:glycine_royale_libre")
    for a in (-g, g):   # le long des colonnes
        for f, b in (("north", -1), ("south", prof+1)): p.get(a, 3, b) <= 1 and p.set(a, 3, b, f"o:glycine_royale[facing={f}]"); R.random() < .6 and p.get(a, 1, b) <= 1 and p.set(a, 1, b, f"o:lierre_ely[facing={f}]")
def portiques():
    n = 0
    for s in RUES:
        d = -60
        for i in range(16, s.n-14, 2):
            if i-d < 56 or n >= 18: continue
            e = s.dir(i)
            if max(abs(e)) < .95: continue
            axe = "x" if abs(e[0]) > abs(e[1]) else "z"; x, z = np.rint(s.C[i]).astype(int); a, b = I(x, z); y = int(H[a, b])+1; g = int(np.rint(s.b)); l = 2*(g-1); o = P(int(x), y, int(z), 0 if axe == "z" else 1); q = o.rect(-g, -1, g, 3)
            if q[0].start < 8 or q[1].start < 8 or (V[q][..., y+3-Y0:y+7-Y0] > 1).any(): continue
            pieds = [o.at(sg*g, c) for sg in (-1, 1) for c in (0, 2)]; bon = True
            for u, w in pieds:
                i_, k_ = I(u, w); h = int(H[i_, k_])
                if not (y-4 <= h <= y) or (V[i_, k_, y-Y0:y+7-Y0] > 1).any() or WL[i_, k_]: bon = False
            if not bon or (np.abs(H[o.rect(-g+1, 0, g-1, 2)]-(y-1)) > 1).any() or pres_porte(a, b, 4): continue
            for u, w in pieds: i_, k_ = I(u, w); V[i_, k_, H[i_, k_]+1-Y0:y-Y0] = pid(PC); USED[i_, k_] = True
            portique(int(x), int(z), y, axe, l); n += 1; d = i; print("  portique", int(x), y, int(z), axe, l)
    print("portiques", n)
def glycines():
    """Les anciennes grappes deviennent des glycines serrees, et de nouvelles pendent sous les avant-toits et les corniches."""
    n = 0; W0 = V[CITE]; F4 = {"north": (0, 1), "south": (0, -1), "east": (-1, 0), "west": (1, 0)}   # vers le mur
    for i, q in list(enumerate(PAL)):
        b = q[2:].split("[")[0]
        if b == "glycine_cascade": f = q.split("facing=")[-1][:-1] if "facing=" in q else "north"; m = W0 == i; n += int(m.sum()); W0[m] = pid(f"o:glycine_royale[facing={f}]")
        elif b.startswith("grappes_"): m = W0 == i; n += int(m.sum()); W0[m] = pid("o:glycine_royale_libre")
    s = (slice(max(4, 420-X0), min(N-4, 720-X0)), slice(max(4, -215-Z0), min(N-4, 215-Z0))); W = V[s]; h = (H[s]-Y0)[..., None]; J = np.arange(NY)[None, None]
    nom = [q[2:].split("[")[0] if q[:2] == "o:" else q for q in PAL]; plein = np.array([i > 2 and bool(re.search("pierre_creme|falaise|marbre|moulure|crepi|enduit|pan_|bois|planks|bricks|briques|colombage|mur_", q)) and not re.search("dalle|escalier|vitr|croisee|door|slab|stairs|fence|trap|bannier", q) for i, q in enumerate(nom)]); toit = np.array([i > 2 and bool(re.search("tuile|poutre|biseau|dalle|escalier|moulure|corniche|slab|stairs", q)) and "vitr" not in q for i, q in enumerate(nom)])
    vide = W <= 1; A = toit[W]; haut = np.zeros_like(vide); haut[..., :-1] = A[..., 1:]; ok = vide & haut & (J >= h+4) & (J <= h+22); ok[..., 1:] &= vide[..., :-1]; ok[..., 2:] &= vide[..., :-2]; touffe = noise(X[s]/7, Z[s]/7, 2101); pose_ = 0
    for f, (dx, dz) in F4.items():
        mur = np.roll(plein[W], (-dx, -dz), (0, 1)); bas = np.zeros_like(mur); bas[..., 1:] = mur[..., :-1]; c = np.argwhere(ok & mur & bas & (touffe[..., None] > .16))
        for a, b, j in c:
            if W[a, b, j] > 1 or R.random() < .22: continue
            W[a, b, j] = pid(f"o:glycine_royale[facing={f}]"); pose_ += 1
    print("glycines", n, "+", pose_)
def ilot(x, z, y, r=6.6):
    """Une plate-forme ronde de marbre dans l'eau, au flanc de la digue : le socle du colosse, un tour de promenade et sa rambarde."""
    for a in range(x-8, x+9):
        for b in range(z-8, z+9):
            d = np.hypot(a-x, b-z); i, k = I(a, b)
            if d > r+1.2 or b <= 140: continue
            g = min(int(H[i, k]), y)
            if d > r: rnd[i, k] < .7 and V.__setitem__((i, k, slice(max(0, g+1-Y0), int(60+4*rnd[i, k])-Y0)), pid(RM)); continue
            V[i, k, max(0, g+1-Y0):y-Y0] = pid((PC, PC, RG)[int(rnd[i, k]*3)]); V[i, k, y-Y0] = pid(PC if d > r-1 else "o:mosaique_turquoise" if 4.6 < d < 5.4 else PD); V[i, k, y+1-Y0:y+14-Y0] = 0; USED[i, k] = True
            if d > r-1 and b > 141: V[i, k, y+1-Y0] = pid(PIL if (a+b) % 4 == 0 else PC); (a+b) % 4 == 0 and V.__setitem__((i, k, y+2-Y0), pid(LD))
    for a in range(x-3, x+4): V[(*I(a, 140), slice(y+1-Y0, y+4-Y0))] = 0; V[(*I(a, 141), slice(y+1-Y0, y+4-Y0))] = 0; V[(*I(a, 141), y-Y0)] = pid(PD)
def statues():
    """Les emplacements choisis : (sculpture, x, y, z, orientation, rayon de recherche)."""
    ilot(672, 148, 65); sculpture("colosse", 672, 66, 148, "north", True)
    n = 0
    for q in LIEUX_: n += autour(*q)
    for vieux in ("statue_assise", "fontaine_bambou"):   # les anciennes, partout ailleurs
        for i, k, j in ou((vieux,)):
            f = PAL[V[i, k, j]].split("facing=")[-1][:-1]; f = f if f in FACES else "north"; anc = V[i, k, j]; V[i, k, j] = 0; ok = any(sculpture(c, int(i)+X0+a, int(j)+Y0, int(k)+Z0+b, f) for c in (("deesse", "porteuse", "buste_ely") if vieux == "statue_assise" else ("fontaine_ely",)) for a in (0, -1, 1) for b in (0, -1, 1)); n += ok
            if not ok: V[i, k, j] = anc
    print("statues et fontaines", n)
LIEUX_ = [("deesse", 485, 119, 9, "south", 4), ("porteuse", 600, 67, 16, "east", 3), ("porteuse", 600, 67, 32, "east", 3), ("fontaine_ely", 622, 67, 20, "west", 4), ("deesse", 612, 67, 40, "north", 4), ("porteuse", 488, 125, 62, "east", 3), ("porteuse", 488, 125, 78, "east", 3), ("buste_ely", 500, 125, 65, "east", 3), ("buste_ely", 500, 125, 75, "east", 3), ("buste_ely", 505, 125, 65, "east", 3), ("buste_ely", 505, 125, 75, "east", 3),
    ("deesse", 571, 84, 70, "west", 6), ("fontaine_ely", 566, 84, 84, "west", 6), ("buste_ely", 562, 84, 60, "east", 5), ("buste_ely", 562, 84, 90, "east", 5), ("fontaine_ely", 545, 84, 12, "east", 6), ("fontaine_ely", 519, 102, 24, "east", 6), ("porteuse", 625, 68, -138, "south", 4), ("fontaine_ely", 645, 68, -120, "west", 5), ("deesse", 584, 87, -143, "east", 4), ("porteuse", 584, 87, -122, "east", 4), ("porteuse", 646, 66, 70, "east", 4), ("porteuse", 646, 66, 134, "east", 4), ("fontaine_ely", 638, 66, 106, "east", 6), ("fontaine_ely", 436, 133, 90, "east", 6), ("porteuse", 480, 119, -56, "east", 5), ("fontaine_ely", 577, 75, 8, "west", 5), ("deesse", 632, 71, 152, "north", 7)]
def jardins(): degager(); remplace(); statues(); portiques(); arbres_des_rues(); bacs(); bosquets_bambou(); glycines()
