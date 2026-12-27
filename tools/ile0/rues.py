"""Les details de la rue : devantures, terrasses, enseignes, cordes tendues d'une facade a l'autre, caniveaux, grilles, mousse dans les joints."""
from maisons import *
FACADES = []            # (x, z, r, longueur) : remplies par rangee() dans ile.py
CLOTURES = None
ETROIT = [False]
def B(p, a, y, b, st):
    if not (ETROIT[0] and b < -1): p.libre(a, y, b, st)
# Chaque scene : largeur, profondeur ; b = -1 contre la facade, puis vers la rue.
def s_etalage(p):
    c = pick("rouge", "bleue", "jaune"); g = pick(("pomme", "legume"), ("pain", "fromage"), ("poisson", "poisson"), ("legume", "pomme", "pain"))
    for a in range(-1, 5): t = "o:toile_"+(c if a % 2 else "blanche"); B(p, a, 4, -1, dal(t)); B(p, a, 3, -2, dal(t, True)); B(p, a, 3, -3, dal(t))
    for a in range(4): B(p, a, 1, -2, "o:caisse_"+pick(*g)); R.random() < .6 and B(p, a, 1, -1, "o:caisse_"+pick(*g)); p.get(a, 1, -1) > 3 and R.random() < .6 and B(p, a, 2, -1, "o:caisse_"+pick(*g))
    [B(p, a, y, -2, "spruce_fence") for a in (-1, 4) for y in (1, 2)]; B(p, 1, 3, -1, "lantern[hanging=true]")
def s_cafe(p):
    c = pick("rouge", "bleue", "jaune"); p.box(1, 1, -2, 1, 3, -2, "spruce_fence")
    for a in range(0, 3):
        for b in range(-3, 0): B(p, a, 4, b, dal("o:toile_"+(c if (a+b) % 2 else "blanche")))
    [B(p, a, 1, -2, "o:table_bois") for a in (0, 2)]; [B(p, a, 1, b, "o:tabouret") for a in (0, 2) for b in (-1, -3)]; B(p, 0, 2, -2, "candle[candles=2,lit=true]"); B(p, 2, 2, -2, "flower_pot"); B(p, 3, 1, -1, "o:ardoise[facing=north]")
def s_banc(p): [B(p, a, 1, -1, esc(BOIS, "south")) for a in (1, 2)]; B(p, 0, 1, -1, "o:tonneau_rouge"); B(p, 3, 1, -1, "o:tonneau_violet")
def s_caisses(p): [B(p, a, y, b, pick("o:caisse", "barrel[facing=up]", "barrel[facing=north]", "o:sac", "o:caisse_pomme")) for a in range(3) for b in (-1, -2) for y in range(1, 1+int(R.integers(0, 4 if b == -1 else 2)))]; B(p, 0, 1, -2, "o:seau")
def s_poteries(p): [B(p, a, 1, -1, "o:poteries") for a in range(3)]; B(p, 1, 1, -2, "o:poteries"); B(p, 0, 1, -2, "o:tonneau_violet")
def s_vin(p): [B(p, a, y, -1, "barrel[facing=north]") for a in range(3) for y in ((1, 2) if a != 2 else (1,))]; B(p, 2, 2, -1, "o:tonneau_rouge"); B(p, 0, 1, -2, "o:seau"); B(p, 2, 1, -2, "o:tabouret")
def s_bac(p):
    p.box(0, 1, -2, 2, 1, -1, LIS); B(p, 1, 2, -1, "oak_log[axis=y]"); B(p, 1, 3, -1, "oak_log[axis=y]"); boule(p, 1, 4, -1, 1.7, pick("oak_leaves", "flowering_azalea_leaves", "o:feuilles_pommier")+"[persistent=true,distance=7]", 1.5, .05); [B(p, a, 2, b, pick("allium", "pink_tulip", "poppy", "oxeye_daisy", "o:lavande")) if 0 else B(p, a, 2, b, "moss_carpet") for a in (0, 2) for b in (-1, -2)]; [B(p, a, 1, -3, "o:jardiniere_violette[facing=north]") for a in range(3)]
def s_fontaine(p):
    p.box(0, 1, -1, 2, 3, -1, CAL); p.box(0, 4, -1, 2, 4, -1, dal("o:tuile_rouge")); p.set(1, 2, -1, "o:calcaire_lisse"); p.set(1, 3, -1, esc(LIS, "south", True)); p.box(0, 1, -2, 2, 1, -2, LIS); p.set(1, 1, -2, "water_cauldron[level=3]"); B(p, 1, 2, -2, "lever[face=wall,facing=north]"); B(p, 0, 2, -2, "o:tonneau_rouge"); B(p, 2, 2, -2, "o:seau")
def s_livres(p): [B(p, a, y, -1, "bookshelf" if a != 1 else "chiseled_bookshelf[facing=north]") for a in range(3) for y in (1, 2)]; [B(p, a, 3, -1, dal("spruce_planks")) for a in range(3)]; B(p, 0, 1, -2, "o:table_bois"); B(p, 2, 1, -2, "lectern[facing=north]"); B(p, 0, 2, -2, "candle[candles=3,lit=true]")
def s_forge(p): B(p, 0, 1, -1, "blast_furnace[facing=north,lit=true]"); B(p, 0, 2, -1, "bricks"); B(p, 0, 3, -1, "brick_wall"); B(p, 1, 1, -1, "water_cauldron[level=3]"); B(p, 2, 1, -1, "grindstone[face=floor,facing=north]"); B(p, 1, 1, -2, "anvil[facing=west]"); B(p, 3, 1, -1, "barrel[facing=up]"); B(p, 3, 2, -1, "chain[axis=x]")
def s_fleuriste(p): [B(p, a, 1, b, pick("o:tonneau_rouge", "o:tonneau_violet")) if b == -2 else B(p, a, 1, b, dal(BOIS, True)) for a in range(4) for b in (-1, -2)]; [B(p, a, 2, -1, pick("o:tonneau_rouge", "o:tonneau_violet", "potted_poppy", "potted_allium", "potted_blue_orchid")) for a in range(4)]
def s_annonces(p): [p.box(a, 1, -1, a, 3, -1, "spruce_log[axis=y]") for a in (0, 3)]; p.box(1, 2, -1, 2, 3, -1, BOIS); p.box(0, 4, -1, 3, 4, -1, dal("o:tuile_rouge")); [B(p, a, y, -2, "o:affiche[facing=north]") for a in (1, 2) for y in (2, 3)]
def s_charrette(p):
    [B(p, a, 1, -1, dal(BOIS, True)) for a in range(1, 4)]; [B(p, a, 1, -2, dal(BOIS, True)) for a in range(1, 4)]; [B(p, a, 1, -3, "spruce_trapdoor[facing=north,half=bottom,open=true]") for a in (1, 3)]; t = pick("o:tonneau_rouge", "o:caisse_pomme", "hay_block[axis=x]", "o:sac", "o:tonneau_violet", "o:caisse_legume"); [B(p, a, 2, b, t) for a in range(1, 4) for b in (-1, -2) if R.random() < .85]; [B(p, 0, 1, b, "spruce_fence") for b in (-1, -2)]
def s_metier(p): B(p, 0, 1, -1, "loom[facing=north]"); B(p, 1, 1, -1, pick("red_wool", "blue_wool", "yellow_wool", "white_wool")); B(p, 1, 2, -1, pick("light_blue_wool", "pink_wool", "white_wool")); B(p, 2, 1, -1, pick("purple_wool", "green_wool")); B(p, 2, 2, -1, "red_carpet"); B(p, 0, 1, -2, "o:tabouret")
def s_echelle(p): p.get(0, 5, 0) > 3 and [B(p, 0, y, -1, "ladder[facing=north]") for y in range(1, 6)]; B(p, 1, 1, -1, "o:seau"); B(p, 2, 1, -1, "o:sac")
def s_poisson(p): [B(p, a, 1, -1, "o:caisse_poisson" if a % 2 else "packed_ice") for a in range(4)]; [B(p, a, 1, -2, "o:caisse_poisson") for a in (0, 1, 3)]; B(p, 2, 1, -2, "o:seau"); [B(p, a, 3, -1, "o:filet[facing=north]") for a in range(4)]
VILLE = ((s_etalage, 5, 3, 7), (s_cafe, 4, 3, 7), (s_banc, 4, 1, 3), (s_caisses, 3, 2, 3), (s_poteries, 3, 2, 3), (s_vin, 3, 2, 3), (s_bac, 3, 3, 4), (s_fontaine, 3, 2, 2), (s_livres, 3, 2, 2), (s_forge, 4, 2, 2), (s_fleuriste, 4, 2, 4), (s_annonces, 4, 2, 2), (s_charrette, 4, 3, 3), (s_metier, 3, 2, 2), (s_echelle, 3, 1, 2))
PORT = VILLE+((s_poisson, 4, 2, 9), (s_caisses, 3, 2, 4))
LARGES = (s_etalage, s_cafe, s_bac, s_fontaine, s_annonces, s_charrette)
def tirage(t): q = np.array([v[3] for v in t], float); return t[int(R.choice(len(t), p=q/q.sum()))]
def devantures(zone, table, dens=.9):
    """Longe chaque facade et y pose des scenes, en laissant toujours trois blocs de passage et les portes libres."""
    plein = lambda v: v > 3 and not OPAQUE_NO.search(PAL[v]); porte_ = lambda v: "_door" in PAL[v]; n = e = 0
    for x, z, r, L in FACADES:
        if not (zone[0] <= x <= zone[2] and zone[1] <= z <= zone[3]): continue
        a = 1; since = 9
        while a < L-1:
            q = P(x, 0, z, r).sub(a, 0, 0); g = q.at(0, -1); i, k = g[0]-X0, g[1]-Z0; q.y = int(H[i, k]); since += 1
            if H[q.at(0, 0)[0]-X0, q.at(0, 0)[1]-Z0] != q.y or q.get(0, 3, 0) <= 1: a += 1; continue
            if since > 6 and not any("enseigne" in PAL[q.get(t_, 3, -1)] for t_ in range(-5, 6)) and plein(q.get(0, 3, 0)) and q.get(0, 3, -1) <= 1 and q.get(0, 4, -1) <= 1 and q.get(0, 3, -2) <= 1 and R.random() < .55: q.set(0, 3, -1, "o:enseigne_%s[facing=north]" % pick(*(("pain", "epee", "potion", "chope", "livre", "fleur") if table is VILLE else ("poisson", "ancre", "chope", "pain", "poisson", "ancre")))); since = 0; e += 1
            elif plein(q.get(0, 2, 0)) and q.get(0, 2, -1) <= 1 and R.random() < .05: q.set(0, 2, -1, "o:affiche[facing=north]")
            fait = False
            for essai in range(7 if R.random() < dens else 0):
                fn, w, d, _ = tirage(table); ETROIT[0] = essai > 2 and fn not in LARGES; d = 1 if ETROIT[0] else d
                def bon():
                    if any(porte_(q.get(aa, 1, b)) for aa in range(0, w) for b in (0, 1)): return False
                    for aa in range(w):
                        if q.get(aa, 1, 0) <= 1: return False
                        for b in range(1, d+3):
                            gx, gz = q.at(aa, -b)
                            if H[gx-X0, gz-Z0] != q.y or q.get(aa, 1, -b) > 1 or q.get(aa, 2, -b) > 1 or not re.search("pave|stone|andesite|cobble|gravel", PAL[T[gx-X0, gz-Z0]]): return False
                    return True
                if bon(): fn(q); n += 1; a += w+pick(0, 0, 1, 2); fait = True; break
            ETROIT[0] = False
            if not fait: a += 1
    print("devantures", n, "enseignes", e)
def cordes(zone, pas=3, hauts=(6, 7, 5, 8, 4, 9)):
    """Tend du linge, des fanions, des lanternes d'une facade a l'autre."""
    n = 0
    for x, z, r, L in FACADES:
        if not (zone[0] <= x <= zone[2] and zone[1] <= z <= zone[3]): continue
        for a in range(int(R.integers(2, 6)), L-2, pas):
            q = P(x, 0, z, r).sub(a, 0, 0); g = q.at(0, -1); q.y = int(H[g[0]-X0, g[1]-Z0])
            for y in hauts:
                if q.get(0, y, 0) <= 3: continue
                m = 1
                while m < 14 and q.get(0, y, -m) <= 1: m += 1
                if m < 4 or m >= 14 or any(q.get(s, y+t, -b) > 1 for s in (-2, -1, 1, 2) for t in (0, 1, -1) for b in range(1, m)): continue
                t = pick("o:linge", "o:fanions", "o:ampoules", "o:ampoules") if m < 8 else pick("o:fanions", "o:ampoules"); [q.set(0, y, -b, t+"[facing=east]") for b in range(1, m)]; n += 1; break
    print("cordes", n)
def paves(x0, z0, x1, z1):
    """Le sol : caniveaux au pied des murs, grilles, dalles usees, mousse et petales."""
    s = (slice(x0-X0, x1-X0), slice(z0-Z0, z1-Z0)); t = T[s]; h = H[s]; v = V[s]; ii, kk = np.mgrid[0:t.shape[0], 0:t.shape[1]]; y = np.clip(h-Y0+1, 0, NY-1); over = v[ii, kk, y]; ru = np.isin(t, [pid(m) for m in ("o:pave_gris", "o:pave_clair", "cobblestone", "andesite", "stone_bricks")]) & ~DEDANS[s]; lp = np.array([not OPAQUE_NO.search(n) for n in PAL]); mur = lp[over] & (over > 3); libre = ru & (over <= 1); d1 = nd.binary_dilation(mur, iterations=1) & libre; d2 = nd.binary_dilation(mur, iterations=2) & libre & ~d1; r = R.random(t.shape)
    t[d1 & (r < .8)] = pid("stone_bricks"); t[d1 & (r < .15)] = pid("mossy_stone_bricks"); t[d2 & (r < .85)] = pid("polished_andesite"); t[d2 & (r < .028)] = pid("iron_trapdoor[facing=north,half=top,open=false]"); c = libre & ~d1 & ~d2; t[c & (r < .035)] = pid("cracked_stone_bricks"); t[c & (r > .965)] = pid("mossy_cobblestone")
    r = R.random(t.shape); o = np.zeros(t.shape, np.uint16); o[d1 & (r < .05)] = pid("moss_carpet"); fl = nd.binary_dilation(np.isin(over, [i for i, n in enumerate(PAL) if "tonneau_" in n or "jardiniere" in n]), iterations=2); o[libre & fl & (r > .88)] = pid("pink_petals[facing=north,flower_amount=2]"); o[libre & fl & (r > .96)] = pid("pink_petals[facing=east,flower_amount=4]"); o[d1 & (r > .97)] = pid("short_grass"); grille = t == pid("iron_trapdoor[facing=north,half=top,open=false]"); o[grille] = 0; m = o > 0; v[ii[m], kk[m], y[m]] = o[m]; T[s] = t
def medaillon(x, z, r=4):
    """Une rosace de pierre dans le pavage."""
    for i in range(-r, r+1):
        for k in range(-r, r+1):
            q = np.hypot(i, k); a = np.arctan2(k, i)
            if q <= r+.3: T[x+i-X0, z+k-Z0] = pid(LIS if q > r-.7 else "o:tuile_rouge" if q < 1.2 else CAL if int((a+3.1416)/.7854) % 2 else "polished_andesite")
def lampadaire(p):
    p.set(0, 1, 0, "stone_brick_wall"); p.box(0, 2, 0, 0, 4, 0, "dark_oak_fence"); [B(p, a, 5, 0, "dark_oak_fence") for a in (-1, 0, 1)]; [B(p, a, 4, 0, "lantern[hanging=true]") for a in (-1, 1)]; B(p, 0, 6, 0, "lantern[hanging=false]"); B(p, 0, 3, -1, "o:etendard_rouge_bas[facing=north]")
def chemin(pts, w, trace, dens=1.):
    """Les bords d'un chemin de terre : bouts de cloture et de muret, massifs, bornes, lanternes, bancs, tonneaux."""
    c = trace(pts); n = 0; i = 4
    while i < len(c)-8:
        i += int(R.integers(2, 6)/dens)
        if i >= len(c)-8: break
        for sd in (-1, 1):
            if R.random() < .2: continue
            k = pick("cloture", "cloture", "muret", "fleurs", "fleurs", "fleurs", "tonneau", "lanterne", "buisson", "rocher", "sacs", "banc")
            for j in range(1 if k in ("tonneau", "lanterne", "rocher", "sacs", "banc", "buisson") else int(R.integers(4, 9))):
                q = min(len(c)-3, i+j); dx, dz = c[q+2]-c[q-2]; l = max(.1, np.hypot(dx, dz)); e = w/2+1.3+(R.random()*1.6 if k == "fleurs" else 0); x, z = int(c[q][0]-dz/l*e*sd), int(c[q][1]+dx/l*e*sd); g = (x-X0, z-Z0)
                if USED[g] or H[g] < 64 or V[g][int(H[g])+1-Y0] > 1 or "path" in PAL[T[g]]: continue
                p = P(x, int(H[g]), z); n += 1
                if k == "cloture": p.set(0, 1, 0, "oak_fence"); j % 5 == 4 and R.random() < .4 and p.set(0, 2, 0, "lantern[hanging=false]")
                elif k == "muret": p.set(0, 1, 0, pick("cobblestone", "mossy_cobblestone", "cobblestone_wall", "mossy_cobblestone_wall", "stone_brick_wall", "cobblestone_slab[type=bottom]"))
                elif k == "fleurs": fleur_sol(p, 0, 0); continue
                elif k == "tonneau": p.set(0, 1, 0, pick("o:tonneau_rouge", "o:tonneau_violet", "barrel[facing=up]"))
                elif k == "lanterne": p.box(0, 1, 0, 0, 3, 0, "spruce_log[axis=y]"); a = -sd if abs(dz) > abs(dx) else 0; B(p, 1 if a else 0, 3, 0 if a else 1, "spruce_fence"); B(p, 1 if a else 0, 2, 0 if a else 1, "lantern[hanging=true]")
                elif k == "buisson": boule(p, 0, 1, 0, 1.6, pick("oak_leaves", "flowering_azalea_leaves")+"[persistent=true,distance=7]", 1.4)
                elif k == "rocher": rocher(p)
                elif k == "sacs": p.set(0, 1, 0, pick("o:sac", "o:caisse_legume", "hay_block[axis=x]", "o:caisse_pomme"))
                else: p.set(0, 1, 0, esc(BOIS, "south"))
                USED[g] = True
    return n
def terrasses_port():
    """Les rues en terrasse : parapet fleuri, bancs qui regardent la mer, ampoules tendues entre les lampes."""
    n = 0
    for i in range(4):
        y = 66+6*(i+1); z = -296+26*i; x0 = 400-26*min(2, i+1); x = x0+5
        while x < 692:
            p = P(x, y, z+1); k = pick("tonneau", "tonneau", "banc", "caisses", "poteries", "seau", "rien"); w = 3 if k == "banc" else 2 if k == "caisses" else 1
            if all(p.get(a, 1, -1) > 1 for a in range(-1, w+1)) and all(p.get(a, 1, b) <= 1 and H[p.at(a, b)[0]-X0, p.at(a, b)[1]-Z0] == y for a in range(-1, w+1) for b in range(0, 3)):
                if k == "banc": [p.set(a, 1, 0, esc(BOIS, "south")) for a in range(3)]
                elif k == "caisses": [p.set(a, 1, 0, pick("o:caisse", "barrel[facing=up]", "o:caisse_poisson")) for a in (0, 1)]; p.set(0, 2, 0, "o:tonneau_rouge")
                elif k != "rien": p.set(0, 1, 0, {"tonneau": pick("o:tonneau_rouge", "o:tonneau_violet"), "poteries": "o:poteries", "seau": "o:seau"}[k])
                R.random() < .35 and p.libre(0, 2, -1, "lantern[hanging=false]"); n += 1
            x += w+int(R.integers(2, 7))
        for x in range(x0+4, 690): x not in range(550, 568) and P(x, y, z+2).libre(0, 4, 0, "o:ampoules[facing=north]")
    for x in range(456, 640): P(x, 66, -312).libre(0, 6 if 0 else 5, 0, "o:"+("ampoules" if (x-456)//14 % 2 else "fanions")+"[facing=north]") if (x-456) % 14 else None
    print("parapets", n)
