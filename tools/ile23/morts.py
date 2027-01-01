"""Les morts : les neuf squelettes de la planche du joueur, dans les cachots et dans le vieux chateau. On dit a peu pres ou ; la place exacte, sur un sol plat et libre, se trouve toute seule.
Ecrit aussi onepiece_morts.json (world/Morts.java), pour les mondes commences avant eux."""
import json, re; import numpy as np
from flore import *
# ce qu'il faut de place, dans le sens ou ils regardent : (largeur de chaque cote, derriere, devant) ; adosse : un mur juste derriere
PLACE = {"assis": (1, 0, 1, True), "heaume": (1, 0, 1, True), "accoude": (1, 1, 1, False), "sanglier": (1, 1, 1, False), "plastron": (1, 1, 1, False), "recroqueville": (1, 0, 1, False), "cotte": (1, 1, 1, False), "ossements": (1, 1, 1, False), "roi": (1, 1, 1, False)}
DIR = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}; MORTS_ = []
def plein_(i, k, y):
    v = int(V[i, k, y]); n = PAL[v]
    if v == 0: return y <= H[i, k]
    return v > 1 and not re.search("_dalle|_escalier|slab|stairs|tapis|water|feuille|lierre|loque|grille|gravats|rail|chain|lantern|lampe|garde|ladder|paillasse|caisse|tonneau|vasque|socle|pierre_tombee|banc|table|planche_", n)
OTE = [False]   # dans le vieux chateau, on ecarte ce qui traine sous lui : un bout de tapis, des gravats
SOUS = re.compile("o:tapis_fort"); ENCOMBRE = re.compile("o:(gravats|pierre_tombee|planche_cassee|pierre_fort_dalle|pierre_fort_moussue_dalle|dallage_fort_dalle)")
def libre_(i, k, y): v = int(V[i, k, y]); return OTE[0] and v > 1 and bool(ENCOMBRE.match(PAL[v]) or SOUS.match(PAL[v])) or v == 1 or v == 0 and y > H[i, k] or v > 1 and "feuilles_sol" in PAL[v]
def va(nom, x, y, z, f, serre=False):
    """Peut-il etre ici, tourne par la ? Une note : plus c'est bas, mieux c'est."""
    l, d, a, mur = PLACE[nom]; i, k = I(x, z); fx, fz = DIR[f]; sx, sz = -fz, fx; note = 0.
    if not libre_(i, k, y) or not plein_(i, k, y-1): return None
    for u in range(-d, a+1):
        for w in range(-l, l+1):
            p, q = i+u*fx+w*sx, k+u*fz+w*sz; ok = libre_(p, q, y) and plein_(p, q, y-1)
            if not ok:
                if w == 0 or (not serre and abs(w) == 1 and u == 0): return None
                note += 1.1
            elif not libre_(p, q, y+1): note += .4
    if any(abs(x-m[0])+abs(z-m[2]) < 4 and abs(y-m[1]) < 3 for m in MORTS_): return None
    derriere = plein_(i-fx, k-fz, y) and plein_(i-fx, k-fz, y+1)
    if mur and not derriere: return None
    return note-(.5 if derriere else 0)
def mort(nom, x, y, z, faces=None, r=3, serre=False, ote=False):
    best = None; OTE[0] = ote
    for dx in range(-r, r+1):
        for dz in range(-r, r+1):
            for dy in (0, -1, 1):
                for f in (faces.split() if faces else DIR):
                    n = va(nom, x+dx, y+dy, z+dz, f, serre)
                    if n is not None: n += .55*np.hypot(dx, dz)+.8*abs(dy)+.2*float(hsh(np.array(x+dx+len(f)*7), np.array(z+dz), 131)); best = (n, x+dx, y+dy, z+dz, f) if best is None or n < best[0] else best
    if best is None or best[0] > 3.4+(1.5 if serre else 0): print("PAS de place pour", nom, x, y, z, best); return
    _, x, y, z, f = best; i, k = I(x, z); l, d, a, _ = PLACE[nom]; fx, fz = DIR[f]
    if ote:
        for u in range(-d, a+1):
            for w in range(-l, l+1): p, q = i+u*fx-w*fz, k+u*fz+w*fx; v = int(V[p, q, y]); v > 1 and ENCOMBRE.match(PAL[v]) and V.__setitem__((p, q, y), 1)
    V[i, k, y] = pid(f"o:squelette_{nom}[facing={f},tapis=false]"); MORTS_.append((x, y, z, "squelette_"+nom, f))
def prison_():
    X, Z = lambda a: -316-a, lambda b: -112-b
    # les cachots du couloir : certains attendent encore derriere leurs barreaux
    for s, b, n, f in ((-1, 9, "assis", None), (1, 9, "ossements", None), (-1, 16, "cotte", "east west"), (1, 16, "heaume", None), (1, 23, "recroqueville", None), (-1, 23, "assis", None), (-1, 30, "ossements", None), (1, 30, "accoude", None), (-1, 36, "sanglier", None), (1, 37, "assis", None)): mort(n, X(s*9), 85, Z(b), f, 2, True)
    mort("plastron", X(0), 85, Z(42), None, 3); mort("ossements", X(0), 79, Z(25), None, 3, True)
    # les galeries du puits, leurs cachots
    for s, b, y, n in ((-1, 53, 85, "recroqueville"), (1, 53, 85, "assis"), (1, 73, 85, "cotte"), (-1, 73, 85, "ossements"), (-1, 53, 78, "heaume"), (1, 63, 78, "ossements"), (-1, 73, 78, "assis"), (1, 53, 71, "accoude"), (-1, 63, 71, "assis"), (1, 73, 71, "ossements"), (-1, 73, 71, "recroqueville")): mort(n, X(s*21), y, Z(b), None, 2, True)
    mort("sanglier", X(15), 85, Z(68), None, 3, True); mort("plastron", X(13), 71, Z(57), None, 3); mort("cotte", X(-9), 71, Z(74), "south north", 4); mort("ossements", X(11), 71, Z(70), None, 3); mort("heaume", X(15), 71, Z(64), None, 4)
    # l'arene : ceux qui ont perdu, le long des murs
    for a, b, n in ((-17, 101, "plastron"), (16, 101, "sanglier"), (-16, 113, "ossements"), (16, 114, "cotte"), (-11, 122, "recroqueville"), (11, 121, "plastron"), (-9, 91, "ossements"), (9, 92, "accoude"), (-6, 123, "heaume"), (5, 123, "assis")): mort(n, X(a), 76 if b == 123 else 71, Z(b), None, 4, True)
def chateau_():
    """Le vieux chateau : le roi au pied de son trone, sa garde autour de lui, les autres la ou ils sont tombes."""
    c = dict(ote=True); mort("roi", 357, 109, -366, "south", 2, True, **c); mort("sanglier", 363, 109, -366, None, 3, True, **c); mort("plastron", 364, 103, -350, None, 5, **c); mort("recroqueville", 347, 103, -346, None, 5, **c); mort("accoude", 362, 103, -333, None, 7, True, **c); mort("cotte", 356, 103, -338, "south north", 4, **c); mort("ossements", 369, 103, -355, None, 5, True, **c); mort("sanglier", 345, 103, -333, None, 5, True, **c); mort("heaume", 370, 103, -342, None, 5, True, **c); mort("ossements", 349, 103, -357, None, 5, True, **c); mort("plastron", 352, 103, -329, None, 4, True, **c)
    mort("plastron", 318, 99, -346, None, 7); mort("ossements", 306, 99, -330, None, 7); mort("sanglier", 326, 99, -328, None, 8, True, **c); mort("accoude", 300, 99, -349, None, 7); mort("cotte", 285, 99, -339, "east west", 7, True, **c); mort("assis", 378, 99, -296, None, 4, True); mort("ossements", 378, 127, -296, None, 4, True); mort("heaume", 312, 99, -360, None, 8, True)
def vieillir_():
    """Dans la prison, plus rien de neuf : chaque piece de bois miel devient vieille (tools/ile23_vieux.py)."""
    q = (slice(-346-X0, -286-X0+1), slice(-246-Z0, -92-Z0+1), slice(60, 110)); Z = V[q]; n = 0
    for v in np.unique(Z[Z > 1]):
        m = re.match("o:(planches|poutre|garde_corps|garde_poteau|contrefiche|poutre_ferree)_miel", PAL[v])
        if m: k = Z == v; n += int(k.sum()); Z[k] = pid(PAL[v].replace("_miel", "_vieux", 1))
    print("vieux bois", n)
def tout():
    """Ce qui change, case par case, entre l'ile d'avant et celle-ci : world/Morts.java le refait dans les mondes deja commences."""
    import garnit, tapis, murs, sang; ZONES = [(slice(-346-X0, -286-X0+1), slice(-246-Z0, -92-Z0+1), slice(60, 110)), (slice(250-X0, 396-X0+1), slice(-398-Z0, -280-Z0+1), slice(90, 140))]; avant = [V[q].copy() for q in ZONES]
    garnit.tout(); prison_(); n = len(MORTS_); chateau_(); print("morts : prison", n, "chateau", len(MORTS_)-n); tapis.tout(); murs.tout(); sang.tout(MORTS_); vieillir_(); J = lambda v: re.sub("^o:", "onepiecemod:", PAL[v]) if v > 0 else "air"; L = []
    for q, v0 in zip(ZONES, avant):
        for i, k, y in np.argwhere(V[q] != v0): L.append((int(i)+q[0].start+X0, int(y)+q[2].start, int(k)+q[1].start+Z0, int(v0[i, k, y]), int(V[q][i, k, y])))
    L.sort(key=lambda c: (c[1], c[4] <= 1)); noms = sorted({J(v) for c in L for v in c[3:]}); R = {n: i for i, n in enumerate(noms)}; json.dump(dict(noms=noms, retouches=[[x, y, z, R[J(a)], R[J(b)]] for x, y, z, a, b in L], morts=len(MORTS_)), open("src/main/resources/onepiece_morts.json", "w"), separators=(",", ":")); print("retouches", len(L))
