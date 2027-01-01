"""Le vieux tapis rouge des ruines : use, tache, dechire pour de vrai (des bords qui s'effilochent, pas des trous carres). Charge a la fin de ile23_squelettes.py ; pose par tools/ile23/tapis.py.
Un morceau se choisit d'apres ses voisins : « c » au milieu, « b » au bord (la bande ecrue est du cote ou il regarde) ; les chiffres disent quels voisins lui manquent."""
RGT, ECT = np.array((168, 24, 36.)), np.array((222, 194, 148.))
def effiloche(r, n, fond=6, amp=3.4):
    """Jusqu'ou le tissu s'arrete, point par point, et quelques fils qui depassent."""
    m = np.cumsum(r.normal(0, 1.15, n)); m = m-np.linspace(m[0], m[-1], n); m = np.clip(fond+m*amp/max(1e-6, np.abs(m).max()), 1, 13).round(); f = m.copy(); q = r.random(n) < .26; f[q] = np.maximum(0, m[q]-r.integers(2, 6, n)[q]); return m, f
def vieux_tapis(r, H=32, bord="", manque="", trous=0):
    """Une image de 32 de large ; bord : les cotes a bande ecrue (n, e, w) ; manque : les cotes dechires (n, e, s, w) ; trous : les accrocs au milieu."""
    W = 32; y, x = np.mgrid[0:H, 0:W]; d = {"n": y, "s": H-1-y, "w": x, "e": W-1-x}; L = max(H, W); k = .90+.10*dou(r, 8, 64)[:H, :W]+.10*dou(r, 16, 64)[:H, :W]+.05*((x+y) % 2)+.04*(y % 4 < 2)+.07*(r.random((H, W))-.5); o = np.zeros((H, W, 4)); o[..., :3] = RGT*k[..., None]; o[..., 3] = 255
    for c in bord: q = d[c]; m = (q >= 5) & (q < 11); o[m, :3] = (ECT*(k*.98)[..., None])[m]; o[(q == 4) | (q == 11), :3] *= .74; o[q < 1, :3] *= .8
    t = dou(r, 8, 64)[:H, :W]*.6+dou(r, 4, 64)[:H, :W]*.4; q = t > .70; o[q, :3] = o[q, :3]*.66+np.array((86, 62, 44))*.28; q = t < .24; o[q, :3] = o[q, :3]*.84+np.array((150, 104, 96))*.22   # la terre, et l'usure qui palit
    tenu, fil = np.ones((H, W), bool), np.ones((H, W), bool)
    for c in manque:
        m, f = effiloche(r, W if c in "ns" else H); a = x if c in "ns" else y; tenu &= d[c] >= m[a]; fil &= d[c] >= f[a]
    for _ in range(trous):   # un accroc : une tache aux bords ronges
        cx, cy, ra, rb = r.uniform(9, W-9), r.uniform(9, H-9), r.uniform(4, 8.5), r.uniform(3, 6); an = np.arctan2(y-cy, x-cx); rr = np.hypot((x-cx)/ra, (y-cy)/rb); w = 1+.22*np.sin(3*an+r.random()*6)+.14*np.sin(7*an+r.random()*6)+.10*(r.random((H, W))-.5); tenu &= rr > w; fil &= (rr > w) | ((r.random(64)[((an+3.15)*9).astype(int) % 64] < .28) & (rr > w*.62))
    b = nd_bord(tenu); o[tenu & b, :3] *= .62; o[~tenu & fil, :3] = RGT*.80; o[..., 3] = np.where(tenu | fil, 255, 0); return np.clip(o, 0, 255)
def nd_bord(m): q = np.pad(m, 1, constant_values=True); return ~(q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:])
def plan_(y, t="t"): return {"from": [0, y, 0], "to": [16, y, 16], "faces": {"up": {"texture": "#"+t, "uv": [0, 0, 16, 16]}}}
def tapis_(suf, bord, manque, trous, fr, en): n = "tapis_use_"+suf; add(n, "draperie", None, f"Vieux tapis rouge ({fr})", f"Old Red Rug ({en})", "wool", .2, tool="hoe", png={n: vieux_tapis(rng(n), 32, bord, manque, trous)}, tx={"t": ID+"block/ville/"+n, "particle": ID+"block/ville/"+n}, els=[plan_(y) for y in (.25, .5, .75, 1.)], bx=[[0, 0, 0, 16, 1, 16]], rendu="minecraft:cutout")
for suf, q, tr, fr, en in (("c", "", 0, "milieu", "Middle"), ("ct", "", 1, "troué", "Holed"), ("ctt", "", 2, "mité", "Moth-eaten"), ("c1", "n", 0, "un bord déchiré", "One Torn Side"), ("c2", "ne", 0, "angle déchiré", "Torn Corner"), ("c2o", "ns", 0, "bande déchirée", "Torn Strip"), ("c3", "new", 0, "bout déchiré", "Torn End"), ("c4", "nesw", 0, "lambeau", "Scrap")): tapis_(suf, "", q, tr, fr, en)
for i in range(8): q = "".join(c for c, b in zip("esw", (1, 2, 4)) if i & b); tapis_(f"b{i}", "n", q, 0, f"bord, {i}", f"Edge, {i}")
# ------------------------------------------------------------------ les marches : la meme etoffe, d'un seul tenant, qui descend de la marche au sol
def marche_(n, bord, trous, fr, en):
    a = vieux_tapis(rng("marche_"+n), 64, bord, "", trous); v = lambda s: round(s/33.8*16, 3); F = lambda lo, hi, f, s0, s1: {"from": lo, "to": hi, "faces": {f: {"texture": "#t", "uv": [0, v(s0), 16, v(s1)] if f == "up" else [16, v(s1), 0, v(s0)]}}}
    E = [{"from": [0, 0, 0], "to": [16, 8, 16], "faces": {f: {"texture": "#p", "uv": [0, 8, 16, 16] if f not in ("up", "down") else [0, 0, 16, 16], **({"cullface": f} if f != "up" else {})} for f in ALLF}}, {"from": [0, 8, 8], "to": [16, 16, 16], "faces": {f: {"texture": "#p", "uv": [0, 0, 16, 8] if f in ("north", "south") else [0, 8, 16, 16] if f == "up" else [0, 0, 8, 8], **({"cullface": f} if f not in ("north", "up") else {"cullface": "up"} if f == "up" and 0 else {})} for f in ALLF if f != "down"}}]
    for e in (.35, .9): E += [F([0, 0, -e], [16, 8+e, -e], "north", 0, 8.9), F([0, 8+e, -e], [16, 8+e, 8-e], "up", 8.9, 16.9), F([0, 8+e, 8-e], [16, 16+e, 8-e], "north", 16.9, 24.9), F([0, 16+e, 8-e], [16, 16+e, 16], "up", 24.9, 33.8)]
    for c, x in (("w", 0), ("e", 16)):   # la tranche du tapis, du cote ou il finit
        if c in bord: E += [{"from": [x, y0, z0], "to": [x, y1, z1], "faces": {{"w": "west", "e": "east"}[c]: {"texture": "#t", "uv": [0, 0, .5, 4]}}} for y0, z0, y1, z1 in ((0, -.9, 8.9, 0), (8, 0, 8.9, 7.1), (8.9, 7.1, 16.9, 8), (16, 8, 16.9, 16))]
    q = "marche_tapis_"+n; add(q, "verriere", None, f"Marche au tapis ({fr})", f"Carpeted Step ({en})", "stone", .8, tool="pickaxe", png={q: a}, tx={"t": ID+"block/ville/"+q, "p": ID+"block/ville/pierre_fort", "particle": ID+"block/ville/pierre_fort"}, els=E, bx=[[0, 0, 0, 16, 8, 16], [0, 8, 8, 16, 16, 16]], rendu="minecraft:cutout", ao=True)
for n, b, t, fr, en in (("milieu", "", 0, "milieu", "Middle"), ("gauche", "w", 0, "bord gauche", "Left Edge"), ("droite", "e", 0, "bord droit", "Right Edge"), ("trouee", "", 2, "trouée", "Torn"), ("trouee_b", "", 1, "trouée (b)", "Torn (b)"), ("gauche_t", "w", 1, "bord gauche troué", "Torn Left Edge"), ("droite_t", "e", 1, "bord droit troué", "Torn Right Edge")): C.pop("marche_tapis_"+n, None); marche_(n, b, t, fr, en)
exec(open("tools/ile23_chateau.py", encoding="utf-8").read())   # ce qui traine au vieux chateau
