"""Le vieux sang : sous les morts et autour d'eux, aux murs des cachots, et la trace de ceux qu'on a tires jusqu'a l'arene. Une tache par terre est une seule image de trois blocs sur trois (tools/ile23_sang.py) :
on ne la pose que la ou tout ce qu'elle couvre est un sol plat."""
import json, re; import numpy as np
from flore import *
OU = json.load(open("tools/ile23/sang.json")); RS_ = np.random.default_rng(2491); ha = lambda q: RS_.random() < q; tire = lambda L: L[int(RS_.integers(len(L)))]; POSES = []
TOUR = {"north": lambda a, b: (a, b), "east": lambda a, b: (-b, a), "south": lambda a, b: (-a, -b), "west": lambda a, b: (b, -a)}; DIR = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
SOL = re.compile("o:(dallage_fort|pierre_fort|pierre_fort_moussue|pierre_taillee|mosaique_\\w+|planches_miel|roc_gris|roc_moussu)$"); DESSUS = re.compile("o:(feuilles_tombees|squelette_|gravats|paillasse|caisse|tonneau|tabouret|banc|table|massette|epee|rai_|grille_|etendard|touffe)")
nom = lambda x, y, z: PAL[int(V[I(x, z)+(y,)])]
def sol_(x, y, z):
    i, k = I(x, z); v = int(V[i, k, y-1]); return bool(SOL.match(PAL[v])) or v == 0 and y-1 <= H[i, k]
def vide_(x, y, z): i, k = I(x, z); v = int(V[i, k, y]); return v == 1 or v == 0 and y > H[i, k] or "feuilles_tombees" in PAL[v]
def peut_(n, x, y, z, f):
    return vide_(x, y, z) and sol_(x, y, z) and all(sol_(x+a, y, z+b) and (vide_(x+a, y, z+b) or DESSUS.match(nom(x+a, y, z+b))) for a, b in (TOUR[f](a, b) for a, b in OU[n])) and not any(abs(x-p)+abs(z-r) < 2 and y == q for p, q, r in POSES)
def tache(n, x, y, z, f=None):
    """Essaie dans tous les sens ; vrai si elle est posee."""
    for f in ([f] if f else list(RS_.permutation(list(DIR)))):
        if peut_(n, x, y, z, f): V[I(x, z)+(y,)] = pid(f"o:{n}[facing={f}]"); POSES.append((x, y, z)); return True
    return False
def trainee(x, y, z, f, n, fin=None):
    """Un corps tire vers f, n morceaux de trois blocs ; elle s'arrete au premier obstacle. Elle part d'une flaque, et finit dans une autre."""
    dx, dz = DIR[f]; opp = {"north": "south", "south": "north", "east": "west", "west": "east"}[f]; fait = 0; best = (0, 0, 0)
    for a in range(-3, 4):   # le meilleur depart, a peu pres la
        for b in range(-3, 4):
            m = 0
            while m < n and peut_("sang_trainee", x+a+3*m*dx, y, z+b+3*m*dz, f): m += 1
            best = max(best, (m-.12*(abs(a)+abs(b)), a, b))
    x, z = x+best[1], z+best[2]
    for k in range(n):
        if not tache("sang_trainee_bout" if k == 0 else "sang_trainee", x+3*k*dx, y, z+3*k*dz, opp if k == 0 else f): break
        fait += 1
    if fin and fait: [tache(fin, x+(3*fait-1+q)*dx, y, z+(3*fait-1+q)*dz) for q in (0, 1) if not any(abs(p[0]-x-3*fait*dx)+abs(p[2]-z-3*fait*dz) < 2 for p in POSES[-1:])]
    return fait
MURS = {"sang_mur_a": (2, 2), "sang_mur_mains": (1, 2), "sang_mur_b": (1, 2)}
def mur(n, x, y, z, f, r=3):
    """Sur le pan de pierre le plus proche qui regarde vers f, a peu pres la ; (x, z) : une case devant ce mur."""
    dx, dz = DIR[f]; tx, tz = abs(dz), abs(dx); W, HH = MURS[n]; best = None
    for t in range(-r, r+1):
        for s in range(-r, r+1):
            for h in (0, 1, -1):
                x0, z0, y0 = x+tx*t+dx*s, z+tz*t+dz*s, y+h; c = [(x0+tx*i, y0+j, z0+tz*i) for i in range(W) for j in range(HH)]
                if all(vide_(*q) and SOL.match(nom(q[0]-dx, q[1], q[2]-dz)) for q in c): d = abs(t)+abs(s)*1.3+abs(h)*.6; best = (d, x0, y0, z0) if best is None or d < best[0] else best
    if best is None: return False
    _, x0, y0, z0 = best
    for i in range(W):
        for j in range(HH): k = W-1-i if f in ("north", "east") else i; V[I(x0+tx*k, z0+tz*k)+(y0+HH-1-j,)] = pid(f"o:{n}_{i}{j}[facing={f}]")
    return True
def tout(MORTS_):
    n = dict(morts=0, murs=0, traces=0, autres=0)
    for x, y, z, s, f in MORTS_:   # sous les morts et a cote d'eux
        prison = x < 0
        if not ha(.86 if prison else .55): continue
        dx, dz = DIR[f]; L = [(x+dx, z+dz), (x-dx, z-dz), (x+dz, z+dx), (x-dz, z-dx), (x+dx+dz, z+dz+dx), (x+dx-dz, z+dz-dx)]; L = L[:1]+[L[1:][int(i)] for i in RS_.permutation(5)]
        for q in (tire(["sang_flaque_a", "sang_flaque_c", "sang_eclats"]), "sang_flaque_c", "sang_flaque_b"):
            if any(tache(q, a, y, b) for a, b in L): n["morts"] += 1; break
        if prison and ha(.5): any(tache(tire(["sang_gouttes", "sang_eclats", "sang_flaque_b"]), x+int(a), y, z+int(b)) for a, b in RS_.integers(-3, 4, (6, 2)))
    # les fers des cachots : ceux qu'on y a battus
    for v, p in enumerate(list(PAL)):
        if "fers_mur" in p:
            f = p.split("facing=")[1][:-1].split(",")[0]
            for i, k, y in np.argwhere(V[-346-X0:-286-X0+1, -246-Z0:-92-Z0+1, 60:110] == v):
                x, z, y = int(i)-346, int(k)-246, int(y)+60
                if ha(.75): n["murs"] += mur(tire(["sang_mur_a", "sang_mur_b", "sang_mur_mains"]), x+(1 if DIR[f][1] else 0), y-1, z+(1 if DIR[f][0] else 0), f, 2)
                ha(.6) and tache(tire(["sang_flaque_b", "sang_eclats", "sang_gouttes"]), x+DIR[f][0], y-2, z+DIR[f][1])
    # ceux qu'on a tires : le long du couloir, au fond du puits jusque dans l'arene, et sur les galeries
    for a in ((-314, 85, -118, "north", 5, None), (-318, 85, -147, "south", 3, "sang_flaque_b"), (-315, 71, -187, "north", 7, "sang_flaque_a"), (-318, 71, -200, "north", 3, None), (-326, 71, -213, "south", 3, "sang_flaque_b"), (-304, 71, -222, "west", 2, None), (-324, 71, -172, "south", 2, None), (-305, 71, -170, "west", 2, "sang_flaque_c"), (-337, 85, -178, "south", 3, None), (-295, 78, -182, "south", 3, None)):
        t = trainee(*a); n["traces"] += t; t or print("sang : pas de trainee", a)
    for x, y, z, f in ((-313, 85, -140, "north"), (-317, 85, -150, "north"), (-318, 71, -190, "north"), (-310, 71, -210, "west"), (-338, 78, -170, "north"), (-294, 85, -172, "south"), (-320, 71, -224, "south")): n["autres"] += any(tache("sang_pas", x+a, y, z+b, f) for a in (0, 1, -1, 2, -2) for b in (0, 1, -1, 2))
    for x, y, z, f in ((-300, 73, -211, "west"), (-332, 73, -211, "east"), (-298, 73, -226, "west"), (-334, 73, -226, "east"), (-322, 86, -125, "east"), (-310, 86, -133, "west"), (-322, 86, -139, "east"), (-310, 86, -146, "west")): n["murs"] += mur(tire(["sang_mur_a", "sang_mur_mains", "sang_mur_b"]), x, y, z, f, 4)
    for a, b in RS_.integers(-11, 12, (26, 2)): n["autres"] += tache(tire(["sang_eclats", "sang_gouttes", "sang_flaque_b", "sang_flaque_c", "sang_flaque_a"]), -316+int(a), 71, -219+int(b)) if np.hypot(a, b) > 5 and n["autres"] < 15 else 0
    # le vieux chateau : la derniere bataille, au pied du trone
    for a in ((356, 103, -343, "north", 3, None), (364, 103, -347, "north", 2, "sang_flaque_b"), (310, 99, -338, "west", 3, "sang_flaque_c")): n["traces"] += trainee(*a)
    for x, y, z in ((353, 109, -365), (347, 103, -352), (366, 103, -338), (350, 103, -334), (300, 99, -336), (322, 99, -338)): n["autres"] += any(tache(tire(["sang_eclats", "sang_flaque_c", "sang_gouttes"]), x+int(a), y, z+int(b)) for a, b in RS_.integers(-2, 3, (8, 2)))
    print("sang :", n, "taches au sol", len(POSES))
