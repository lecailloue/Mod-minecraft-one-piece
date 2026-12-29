"""Les baies : chaque groupe de « croisees » pose par les batiments devient une seule grande fenetre, decoupee en morceaux qui se raccordent (tools/ile11_vitres.py)."""
from cite import *
VITRAUX = {(8, 14): "palais", (8, 13): "savoir", (5, 8): "lune", (5, 5): "eventail"}
def _morceau(W, H, d, plein, u, l, r, deco):
    """Le nom du morceau en colonne u, ligne l (du haut)."""
    m = 1*(not plein(u-1, l))+2*(not plein(u+1, l))+4*(not plein(u, l-1))+8*(not plein(u, l+1)); return m
def vitres():
    ids = {i: re.search(r"facing=(\w+)", n)[1] for i, n in enumerate(PAL) if n.startswith("o:croisee[")}; n_, stat = 0, {}
    if not ids: return
    for i0, f in ids.items():
        ax = 0 if f in ("north", "south") else 1; c = np.argwhere(V == i0); par = {}
        for x, z, y in c: par.setdefault(int(z if ax == 0 else x), set()).add((int(x if ax == 0 else z), int(y)))
        for plan, cells in par.items():
            while cells:
                s = [cells.pop()]; g = set(s)
                while s:
                    a, y = s.pop()
                    for q in ((a+1, y), (a-1, y), (a, y+1), (a, y-1)):
                        if q in cells: cells.remove(q); g.add(q); s.append(q)
                a0, a1, y0, y1 = min(q[0] for q in g), max(q[0] for q in g), min(q[1] for q in g), max(q[1] for q in g); W, H = a1-a0+1, y1-y0+1; inv = f in ("south", "west"); col = lambda a: a1-a if inv else a-a0   # la colonne, vue dans le repere du bloc
                d = [min((y1-y for a, y in g if a == a0+i), default=99) for i in range(W)]; arc = W >= 3 and d == cintre(W) and max(d) > 0 and len(g) == sum(H-e for e in d); rr = np.random.default_rng(abs(a0*7919+y0*104729+plan*31+ids[i0].__len__())); pose = lambda a, y, n: V.__setitem__((a if ax == 0 else plan, plan if ax == 0 else a, y), pid(f"o:{n}[facing={f}]")); n_ += 1; stat[(W, H, arc)] = stat.get((W, H, arc), 0)+1
                vit = VITRAUX.get((W, H)) if arc else None; R_ = max(d)+1 if arc else 0; large = W >= 4
                deco = "" if W > 3 or arc or H > 3 else ("r0", "r1", "r2", "r0", "l", "p", "p", "", "", "")[int(rr.integers(10))]
                for a, y in g:
                    u, l = col(a), y1-y
                    if vit: pose(a, y, f"vitrail_{vit}_{u}_{l}"); continue
                    if arc and l < R_ and W <= 8: pose(a, y, f"vitre_a{W}_{u}_{l}"); continue
                    vo = lambda q, w: (q, w) in g; g_, d_ = (vo(a-1, y), vo(a+1, y)) if not inv else (vo(a+1, y), vo(a-1, y)); m = (0 if g_ else 1)+(0 if d_ else 2)+(0 if vo(a, y+1) else 4)+(0 if vo(a, y-1) else 8); nom = f"vitre_g_{m}" if large else f"vitre_{m}"
                    if deco and m & 3 and not large:
                        if deco[0] == "r": nom = f"vitre_{deco}_{m}"
                        elif deco == "l" and m & 4 and (m & 1 or W == 1): nom = f"vitre_l_{m}"
                        elif deco == "p" and m & 8 and (m & 2 or W == 1): nom = f"vitre_p_{m}"
                    pose(a, y, nom)
    print("fenetres", n_, dict(sorted(stat.items(), key=lambda q: -q[1])[:14]))
