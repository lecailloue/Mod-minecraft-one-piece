"""L'interieur des maisons : quatre sortes de maisons, cinq interieurs chacune, d'apres les images de reference.
Un Etage connait ses cases libres ; chaque meuble cherche sa place contre un mur (ou au milieu) sans jamais couper le passage, ni boucher porte ou fenetre."""
from batiments import *
DIRS = {0: (0, 1), 1: (-1, 0), 2: (0, -1), 3: (1, 0)}      # ou est le mur, pour chaque quart de tour du meuble
def tour4(r, i, j): return (i, -j) if r == 0 else (j, i) if r == 1 else (-i, j) if r == 2 else (-j, -i)
def m(n, f="north"): return f"o:{n}[facing={f}]"
STATS = {}; VUES = {}   # pour les photos : une case libre dans un coin, et le milieu de la piece
class Etage:
    def __init__(s, p, y, cells, entrees=(), haut=3):
        s.p, s.y, s.haut = p, y, haut; V_ = lambda a, b, k: p.get(a, y+k, b); s.tout = set(cells); s.libres = {c for c in s.tout if V_(*c, 1) <= 1 and V_(*c, 2) <= 1}; s.tabou = set(); s.entrees = [e for e in entrees if e in s.libres]
        for (a, b) in list(s.tout)+[(a+i, b+k) for a, b in s.tout for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))]:
            if "_door" in PAL[V_(a, b, 1)]:
                d = (0, 1) if (a, b+1) in s.libres else (0, -1); e = (a+d[0], b+d[1])
                if e in s.libres: s.entrees.append(e) if e not in s.entrees else None; s.tabou |= {e, (e[0]+d[0], e[1]+d[1])}
    def plein(s, a, b, k): v = s.p.get(a, s.y+k, b); return v > 3 and not OPAQUE_NO.search(PAL[v]) and "fenetre" not in PAL[v] and "door" not in PAL[v]
    def relie(s, libres):
        if not s.entrees: return True
        r = [e for e in s.entrees if e in libres][:1]
        if not r: return False
        vu = set(r)
        while r:
            a, b = r.pop()
            for c in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                if c in libres and c not in vu: vu.add(c); r.append(c)
        return len(libres)-len(vu) <= 1 and all(e in vu for e in s.entrees if e in s.libres) and all(e in vu for e in s.tabou if e in libres)   # le pied de l'escalier reste accessible
    def essai(s, cs, front):
        if any(c not in s.libres or c in s.tabou for c in cs): return False
        reste = s.libres-set(cs); return (not front or any(c in reste for c in front)) and s.relie(reste)
    def mur(s, fn, w=1, d=1, h=1, *k, **kw):
        """Contre un mur : w de large, d de profond, h de haut."""
        c = [(a, b, r) for a, b in s.libres for r in range(4)]; R.shuffle(c); best = None
        for a, b, r in c:
            a, b, r = int(a), int(b), int(r); at = lambda i, j: (a+tour4(r, i, j)[0], b+tour4(r, i, j)[1])
            if any(at(i, -1) in s.tout for i in range(w)) or not all(s.plein(*at(i, -1), 1) and (h < 2 or s.plein(*at(i, -1), 2)) and (h < 3 or s.plein(*at(i, -1), 3)) for i in range(w)): continue
            if h > 2 and any(s.p.get(*(lambda q: (q[0], s.y+3, q[1]))(at(i, j))) > 1 for i in range(w) for j in range(d)): continue
            coin = sum(at(i, 0) not in s.tout for i in (-1, w))+R.random()  # de preference dans un angle
            if best and coin <= best[0]: continue
            cs = [at(i, j) for i in range(w) for j in range(d)]
            if s.essai(cs, [at(i, d) for i in range(w)]): best = (coin, a, b, r, cs)
            if best and best[0] >= 1: break
        if not best: return None
        _, a, b, r, cs = best; s.libres -= set(cs); q = s.p.sub(a, s.y, b, -r if s.p.m else r); fn(q, *k, **kw); return q
    def centre(s, fn, w, d, *k, **kw):
        """Au milieu de la piece."""
        n = max(1, len(s.tout)); ca, cb = sum(a for a, _ in s.tout)/n, sum(b for _, b in s.tout)/n; best = None
        for a, b in s.libres:
            for r in (0, 1, 2, 3):
                at = lambda i, j: (a+tour4(r, i, j)[0], b+tour4(r, i, j)[1]); ma, mb = at((w-1)/2, (d-1)/2); note = -np.hypot(ma-ca, mb-cb)+.8*R.random()
                if best and note <= best[0]: continue
                cs = [at(i, j) for i in range(w) for j in range(d)]
                if s.essai(cs, None): best = (note, a, b, r, cs)
        if not best: return None
        _, a, b, r, cs = best; s.libres -= set(cs); q = s.p.sub(a, s.y, b, -r if s.p.m else r); fn(q, *k, **kw); return q
    def paroi(s, k, *etats, tout=False):
        """Accroche au mur a la hauteur k, un bloc par etat, cote a cote."""
        w = len(etats); c = [(a, b, r) for a, b in s.tout for r in range(4)]; R.shuffle(c)
        for a, b, r in c:
            a, b, r = int(a), int(b), int(r); at = lambda i, j: (a+tour4(r, i, j)[0], b+tour4(r, i, j)[1])
            if all(at(i, 0) in s.tout and at(i, -1) not in s.tout and s.plein(*at(i, -1), k) and s.p.get(at(i, 0)[0], s.y+k, at(i, 0)[1]) <= 1 and "escalier" not in PAL[s.p.get(at(i, 0)[0], s.y+k-1, at(i, 0)[1])] for i in range(w)):
                q = s.p.sub(a, s.y, b, -r if s.p.m else r); [q.set(i, k, 0, e) for i, e in enumerate(etats)]; return q
    def lanternes(s, n=None):
        n = n or max(1, len(s.tout)//14); c = sorted(s.tout, key=lambda _: R.random()); pris = []
        for a, b in c:
            if len(pris) >= n: break
            if s.p.get(a, s.y+s.haut+1, b) <= 3 or s.p.get(a, s.y+s.haut, b) > 1 or any(abs(a-x)+abs(b-z) < 4 for x, z in pris) or not all((a+i, b+k) in s.tout for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue
            s.p.set(a, s.y+s.haut, b, "lantern[hanging=true]"); pris.append((a, b))
        if not pris and c: a, b = c[0]; s.p.libre(a, s.y+s.haut, b, "lantern[hanging=true]") if s.p.get(a, s.y+s.haut+1, b) > 3 else None
    def tapis(s, w, d, c1, c2=None):
        """Un tapis borde sur le plus grand espace libre."""
        best = None
        for a, b in s.tout:
            for W_, D_ in ((w, d), (d, w)):
                cs = [(a+i, b+k) for i in range(W_) for k in range(D_)]; n = sum(c in s.tout and s.p.get(c[0], s.y+1, c[1]) <= 1 for c in cs)
                if n >= .7*len(cs) and all(c in s.tout for c in cs) and (not best or n+R.random() > best[0]): best = (n+R.random(), a, b, W_, D_)
        if best: _, a, b, W_, D_ = best; [s.p.libre(a+i, s.y+1, b+k, (c2 if c2 and (i in (0, W_-1) or k in (0, D_-1)) else c1)+"_carpet") for i in range(W_) for k in range(D_)]
# ------------------------------------------------------------------ les meubles
FL = lambda: pick("potted_poppy", "potted_allium", "o:vase_fleurs[facing=north]", "o:vase_fleurs[facing=east]", "potted_blue_orchid")
def bibli(q, w=2, bas=False):
    for i in range(w): q.set(i, 1, 0, pick("bookshelf", m("etagere_livres"))); q.set(i, 2, 0, m("etagere_livres")); bas or q.set(i, 3, 0, pick("bookshelf", m("etagere_livres")))
def rayon(q, w, kind, bas="barrel[facing=north]", h=3): [(q.set(i, 1, 0, bas), [q.set(i, y, 0, m("etagere_"+(kind if isinstance(kind, str) else pick(*kind)))) for y in range(2, h+1)]) for i in range(w)]
def lit1(q, c="red"): lit(q, 0, 1, -1, "south", c)
def lit2(q, c="red"): lit(q, 0, 1, -1, "south", c); lit(q, 1, 1, -1, "south", c)
def chambre(q, c="red", w=4):
    a = (w-2)//2 if w > 3 else 1; [q.set(i, 1, 0, m("chevet")) for i in (0, w-1)]; q.set(0, 2, 0, "lantern[hanging=false]"); q.set(w-1, 2, 0, FL()); lit(q, 1, 1, -1, "south", c); w > 3 and lit(q, 2, 1, -1, "south", c)
def armoire(q): q.set(0, 1, 0, m("armoire"))
def commode(q, w=2):
    [q.set(i, 1, 0, m("commode")) for i in range(w)]; q.set(0, 2, 0, FL()); w > 1 and q.set(w-1, 2, 0, pick("lantern[hanging=false]", m("pile_livres"), "candle[candles=3,lit=true]"))
def cuisine(q, w=4):
    s = [m("plan_travail"), "smoker[facing=north,lit=true]", m("evier"), m("plan_travail"), "furnace[facing=north,lit=true]", m("plan_travail")][:w]
    for i, e in enumerate(s): q.set(i, 1, 0, e); q.set(i, 3, 0, m("placard_mural"))
    q.set(0, 2, 0, m("plateau_pain")); w > 3 and q.set(3, 2, 0, pick(m("assiettes"), "o:poteries", "o:seau"))
def foyer3(q, bri=False):
    M_ = "bricks" if bri else "stone_bricks"; q.box(0, 1, 0, 2, 3, 0, M_); q.set(1, 1, 0, "campfire[lit=true,facing=north]"); q.set(1, 2, 0, esc(M_, "south", True)); q.set(0, 3, 0, esc(M_, "south")) if 0 else None; q.set(0, 2, 0, pick(M_, "mossy_stone_bricks" if not bri else M_))
def salon(q, c="blanc"): [q.set(i, 1, 0, m(f"canape_{c}_{s}")) for i, s in enumerate("amb")]; q.set(1, 1, -2, m("table_basse")); q.set(1, 2, -2, FL()) if 0 else None; k = "white" if c == "blanc" else "red"; [q.set(i, 1, j, k+"_carpet") for i in range(3) for j in (-1, -2) if (i, j) != (1, -2)]
def lecture(q): q.set(0, 1, 0, m("fauteuil")); q.set(1, 1, 0, m("chevet")); q.set(1, 2, 0, "lantern[hanging=false]")
def table(q, n=2, nappe=True, chaises=True, dessus=("vase_fleurs", "assiettes"), bancs=False):
    for i in range(n): q.set(i, 1, -1, m("table_nappe", "east") if nappe else "o:table_bois"); e = dessus[i % len(dessus)]; e and q.set(i, 2, -1, m(e) if "[" not in e else e); [q.set(i, 1, j, m("banc_bois" if bancs else "chaise", f)) for j, f in ((0, "north"), (-2, "south"))]
def petite_table(q): q.set(0, 1, -1, "o:table_bois"); q.set(0, 2, -1, FL()); q.set(0, 1, 0, m("chaise")); q.set(0, 1, -2, m("chaise", "south"))
def comptoir(q, n, dessus): [(q.set(i, 1, 0, m("comptoir")), dessus[i % len(dessus)] and q.set(i, 2, 0, dessus[i % len(dessus)] if "[" in dessus[i % len(dessus)] else m(dessus[i % len(dessus)]))) for i in range(n)]
def presentoirs(q, w, *k): [q.set(i, 1, 0, m("presentoir_"+k[i % len(k)])) for i in range(w)]
def secretaire(q): q.set(0, 1, 0, m("bureau")); q.set(1, 1, 0, m("bureau")); q.set(0, 2, 0, m("livre_ouvert")); q.set(1, 2, 0, pick("lantern[hanging=false]", m("pile_livres"))); q.set(0, 1, -1, m("chaise", "south"))
def coffre(q, w=1): [q.set(i, 1, 0, "@chest" if R.random() < .1 else "chest[facing=north,type=single]") for i in range(w)]
def tonneaux(q, w=2): [q.set(i, y, 0, pick("barrel[facing=north]", "barrel[facing=up]", "barrel[facing=north]")) for i in range(w) for y in range(1, 1+pick(1, 2, 2))]
def pile(q, w=2, h=3): [q.set(i, y, 0, pick("o:caisse", m("colis"), "barrel[facing=up]", "o:caisse") if y == n else pick("o:caisse", "barrel[facing=north]")) for i in range(w) for n in (int(R.integers(1, h+1)),) for y in range(1, n+1)]
def un(q, e, dessus=None): q.set(0, 1, 0, e); dessus and q.set(0, 2, 0, dessus)
def grande_carte(q, n=2, dessus=()): [(q.set(i, 1, -j, "o:table_bois"), q.set(i, 2, -j, m("carte_posee", pick("north", "south", "east")))) for i in range(n) for j in range(2)]
def etabli2(q): q.set(0, 1, 0, m("etabli")); q.set(1, 1, 0, m("etabli")); q.set(2, 1, 0, "crafting_table")
def chaudron(q): q.set(0, 1, 0, "water_cauldron[level=3]"); q.set(1, 1, 0, m("commode")); q.set(1, 2, 0, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]")
TAB = ("o:tableau_paysage[facing=north]", "o:tableau_marine[facing=north]", "o:tableau_bouquet[facing=north]"); CARTE = ("o:carte_g[facing=north]", "o:carte_d[facing=north]")
def deco(t, n=1): [t.paroi(2 if R.random() < .4 else 3, pick(*TAB)) for _ in range(n)]
# ------------------------------------------------------------------ l'etage
def dortoir(t, c="red", tap="pink", extra=()):
    n = len(t.libres); (t.mur(chambre, 4, 2, 1, c, 4) if n > 16 else None) or t.mur(chambre, 3, 2, 1, c, 3) or t.mur(lit1, 1, 2, 1, c)
    for e in extra: e(t)
    n > 12 and t.mur(armoire, 1, 1, 2); t.mur(bibli, 2 if n > 20 else 1, 1, 3, 2 if n > 20 else 1); n > 14 and t.mur(commode, 2, 1, 1); t.mur(coffre); n > 24 and t.mur(lecture, 2, 1); t.tapis(*((4, 3) if n > 20 else (3, 2)), "white" if tap == "pink" else tap, tap); deco(t, 2); t.lanternes()
def plusieurs_lits(t, cs, tap="white"):
    for c in cs: t.mur(lit1, 1, 2, 1, c); t.mur(un, 1, 1, 1, m("chevet"), pick("lantern[hanging=false]", "candle[candles=2,lit=true]"))
    t.mur(coffre, 1); t.mur(armoire, 1, 1, 2); t.mur(bibli, 1, 1, 3, 1); t.tapis(3, 2, tap); deco(t, 1); t.lanternes()
plante = lambda t: t.mur(un, 1, 1, 2, m("plante_haute"))
# ------------------------------------------------------------------ cinq maisons de ville mitoyennes
def v_epicerie(t):
    t.centre(presentoirs, 2, 1, 2, "pomme", "citron") if len(t.libres) > 22 else None; t.mur(presentoirs, 3, 1, 1, 3, "pomme", "citron", "legume") or t.mur(presentoirs, 2, 1, 1, 2, "pomme", "legume"); t.mur(comptoir, 2, 1, 1, 2, ("balance", "pile_linge")); [t.mur(rayon, 2, 1, 3, 2, k) for k in ("fruits", "pots", "fruits")]; t.mur(tonneaux, 2, 1, 2); t.mur(un, 1, 1, 1, "o:sac"); t.lanternes()
def v_logis(t):
    t.mur(foyer3, 3, 1, 3); t.mur(cuisine, 4, 1, 3, 4) or t.mur(cuisine, 3, 1, 3, 3); t.mur(salon, 3, 3, 1, pick("blanc", "rouge")) or t.mur(lecture, 2, 1); len(t.libres) > 18 and t.centre(petite_table, 1, 3); plante(t); t.mur(bibli, 1, 1, 3, 1); deco(t, 2); t.lanternes()
def v_librairie(t):
    [t.mur(bibli, w, 1, 3, w) for w in (3, 3, 2, 2, 1)]; t.centre(comptoir, 2, 1, 2, ("pile_livres", "livre_ouvert")); t.mur(lecture, 2, 1); t.tapis(3, 2, "red", "orange"); t.lanternes()
def v_cafe(t):
    t.mur(cuisine, 4, 1, 3, 4) or t.mur(cuisine, 3, 1, 3, 3); t.mur(comptoir, 3, 1, 1, 3, ("cake[bites=0]", "plateau_pain", "chopes")) or t.mur(comptoir, 2, 1, 1, 2, ("cake[bites=0]", "plateau_pain")); [t.centre(petite_table, 1, 3) for _ in range(3)]; t.mur(rayon, 1, 1, 3, 1, "pain"); plante(t); deco(t, 2); t.paroi(3, m("suspension")); t.lanternes()
def v_transit(t):
    [t.mur(pile, 2, 1, 3, 2) for _ in range(2)]; t.mur(rayon, 2, 1, 3, 2, "colis"); t.mur(secretaire, 2, 2, 1); t.mur(salon, 3, 3, 1, "blanc") if len(t.libres) > 24 else t.mur(lecture, 2, 1); t.mur(bibli, 1, 1, 3, 1); t.paroi(2, *CARTE); t.tapis(2, 4, "red"); t.lanternes()
VILLE5 = ((v_epicerie, lambda t: dortoir(t, "red", "pink"), "fleur"), (v_logis, lambda t: dortoir(t, "blue", "white"), None), (v_librairie, lambda t: dortoir(t, "red", "white", (lambda q: q.mur(secretaire, 2, 2),)), "livre"), (v_cafe, lambda t: dortoir(t, "blue", "white", (plante,)), "pain"), (v_transit, lambda t: dortoir(t, "red", "red", (plante, plante)), "ancre"))
# ------------------------------------------------------------------ cinq grandes maisons de la cite
def c_diner(t):
    t.centre(table, 3, 3, 3, True, True, ("assiettes", "vase_fleurs", "chopes")); t.mur(cuisine, 4, 1, 3, 4); t.mur(foyer3, 3, 1, 3); t.mur(secretaire, 2, 2); [t.mur(commode, 2, 1) for _ in range(2)]; t.mur(bibli, 2, 1, 3, 2); plante(t); t.paroi(2, *CARTE); t.tapis(5, 5, "red", "orange"); deco(t, 2); t.lanternes()
def c_notable(t):
    t.centre(grande_carte, 3, 2, 3); t.mur(bibli, 3, 1, 3, 3); t.mur(secretaire, 2, 2); t.mur(salon, 3, 3, 1, "rouge"); [t.mur(commode, 2, 1) for _ in range(2)]; t.mur(bibli, 2, 1, 3, 2); t.mur(un, 1, 1, 1, m("commode"), m("globe")); plante(t); [t.paroi(3, m("tenture_laurier")) for _ in range(2)]; t.tapis(5, 4, "blue", "yellow"); deco(t, 1); t.lanternes()
def c_cartographe(t):
    t.centre(grande_carte, 2, 2, 2); t.mur(un, 1, 1, 2, m("telescope")); t.mur(un, 1, 1, 1, m("commode"), m("globe")); t.mur(un, 1, 1, 1, "cartography_table"); [t.mur(rayon, 2, 1, 3, 2, "colis") for _ in range(2)]; t.mur(bibli, 2, 1, 3, 2); t.mur(secretaire, 2, 2); t.paroi(2, *CARTE); t.paroi(2, *CARTE); t.mur(pile, 2, 1, 2, 2, 2); t.tapis(4, 3, "white", "light_blue"); t.lanternes()
def c_tailleur(t):
    t.centre(un, 1, 1, m("metier")); t.centre(comptoir, 3, 1, 3, ("pile_linge", None, "livre_ouvert")); [t.mur(un, 1, 1, 2, m("mannequin")) for _ in range(2)]; [t.mur(rayon, 2, 1, 3, 2, "tissus", m("rouleaux")) for _ in range(3)]; t.mur(un, 1, 1, 1, "loom[facing=north]"); t.mur(un, 1, 1, 1, m("rouleaux")); t.mur(salon, 3, 3, 1, "blanc"); t.mur(un, 1, 1, 1, "crafting_table"); plante(t); t.paroi(3, "o:etendard_rouge[facing=north]"); t.tapis(4, 3, "white", "pink"); deco(t, 1); t.lanternes()
def c_auberge(t):
    [t.centre(table, 2, 3, 2, True, True, ("vase_fleurs", "chopes"), True) for _ in range(2)]; t.mur(comptoir, 3, 1, 1, 3, ("livre_ouvert", None, "chopes")); t.mur(cuisine, 4, 1, 3, 4); t.mur(rayon, 2, 1, 3, 2, "pots"); t.mur(tonneaux, 2, 1, 2); t.mur(foyer3, 3, 1, 3); plante(t); t.paroi(3, m("tenture_chope")); t.tapis(2, 4, "red"); deco(t, 1); t.lanternes()
CITE5 = ((c_diner, lambda t: dortoir(t, "red", "pink"), None), (c_notable, lambda t: dortoir(t, "blue", "white", (plante,)), None), (c_cartographe, lambda t: dortoir(t, "blue", "white", (lambda q: q.mur(un, 1, 1, 2, m("telescope")), lambda q: q.paroi(2, *CARTE))), "livre"), (c_tailleur, lambda t: dortoir(t, "green", "white", (plante, lambda q: q.mur(lecture, 2, 1))), "fleur"), (c_auberge, lambda t: plusieurs_lits(t, ("red", "white", "red")), "chope"))
# ------------------------------------------------------------------ cinq petites maisons de campagne
def p_foyer(t): t.mur(foyer3, 3, 1, 3); t.centre(table, 2, 3, 2, True, True, ("vase_fleurs", None), True) or t.centre(petite_table, 1, 3); t.mur(commode, 2, 1); t.mur(tonneaux, 1, 1, 2, 1); t.mur(coffre); t.lanternes(2)
def p_pecheur(t): t.centre(table, 1, 3, 1, False, True, ("carte_posee",)); [t.mur(un, 1, 1, 1, "barrel[facing=up]", "o:caisse_poisson") for _ in range(2)]; t.mur(rayon, 1, 1, 3, 1, "pots"); t.mur(un, 1, 1, 1, "o:caisse_poisson"); t.paroi(2, m("cannes")); t.paroi(2, m("cannes")); t.paroi(3, "o:filet[facing=north]", "o:filet[facing=north]"); t.tapis(3, 2, "white", "light_blue"); t.lanternes(1)
def p_herboriste(t): t.mur(chaudron, 2, 1, 2); t.mur(rayon, 2, 1, 3, 2, "potions", m("commode")); t.mur(un, 1, 1, 1, m("commode"), "potted_allium"); t.mur(rayon, 1, 1, 3, 1, "pots"); plante(t); [t.paroi(3, m("herbes"), m("herbes")) for _ in range(2)]; t.paroi(3, m("suspension")); t.tapis(3, 2, "green"); t.lanternes(1)
def p_menuisier(t): t.mur(etabli2, 3, 1); t.centre(un, 1, 1, m("etabli")); t.mur(rayon, 2, 1, 3, 2, "colis", "stripped_oak_log[axis=x]"); t.mur(un, 1, 1, 1, "anvil[facing=east]"); t.mur(un, 1, 1, 1, "stonecutter[facing=north]"); t.mur(un, 1, 1, 1, "oak_log[axis=x]", "oak_log[axis=x]"); t.paroi(2, m("cadre_hache"), m("cadre_hache")); t.lanternes(1)
def p_famille(t): t.mur(cuisine, 3, 1, 3, 3) or t.mur(cuisine, 2, 1, 3, 2); t.centre(petite_table, 1, 3); t.mur(salon, 3, 3, 1, "rouge") or t.mur(lecture, 2, 1); t.mur(bibli, 1, 1, 3, 1); t.mur(coffre); deco(t, 1); t.lanternes(1)
def grenier(t, *f):
    for g in f: g(t)
    t.mur(coffre); deco(t, 1)
L_ = lambda c: (lambda t: (t.mur(lit1, 1, 2, 1, c), t.mur(un, 1, 1, 1, m("chevet"), "lantern[hanging=false]")))
B_ = lambda t: t.mur(bibli, 1, 1, 2, 1, True)
CAMP5 = ((p_foyer, lambda t: grenier(t, L_("red"), B_)), (p_pecheur, lambda t: grenier(t, L_("blue"), lambda q: q.paroi(2, m("tenture_ancre")), lambda q: q.mur(tonneaux, 1, 1, 1, 1))), (p_herboriste, lambda t: grenier(t, L_("green"), plante, B_)), (p_menuisier, lambda t: grenier(t, L_("white"), lambda q: q.mur(commode, 1, 1, 1, 1))), (p_famille, lambda t: grenier(t, L_("red"), L_("blue"), B_)))
# ------------------------------------------------------------------ cinq grandes maisons rurales
def r_ferme(t): t.mur(foyer3, 3, 1, 3); t.centre(table, 4, 3, 4, True, True, ("vase_fleurs", "assiettes", "plateau_pain", "assiettes"), True) or t.centre(table, 2, 3, 2); t.mur(cuisine, 4, 1, 3, 4); t.mur(rayon, 2, 1, 3, 2, "pots"); t.mur(tonneaux, 3, 1, 2, 3); t.mur(coffre, 2, 1, 1, 2); t.mur(un, 1, 1, 1, m("panier_ble")); t.mur(salon, 3, 3, 1, "blanc"); deco(t, 2); t.lanternes(3)
def r_auberge(t): t.mur(comptoir, 4, 1, 1, 4, ("chopes", None, "plateau_pain", "chopes")); t.mur(rayon, 3, 1, 3, 3, ("pots", "pots", "pain")); [t.centre(table, 2, 3, 2, True, True, ("vase_fleurs", "chopes"), True) for _ in range(3)]; t.mur(cuisine, 3, 1, 3, 3); t.mur(tonneaux, 2, 1, 2); t.mur(foyer3, 3, 1, 3); [t.paroi(3, m("tenture_chope")) for _ in range(2)]; t.tapis(2, 5, "red"); t.lanternes(3)
def r_boulangerie(t): t.mur(foyer3, 3, 1, 3, True); t.centre(comptoir, 4, 1, 4, ("plateau_pain", "plateau_pain", "cake[bites=0]", "balance")) or t.centre(comptoir, 3, 1, 3, ("plateau_pain", "cake[bites=0]", "plateau_pain")); [t.mur(rayon, 2, 1, 3, 2, "pain") for _ in range(2)]; t.mur(foyer3, 3, 1, 3, True); [t.mur(un, 1, 1, 1, e) for e in (m("panier_ble"), m("panier_ble"), "o:sac", "o:sac")]; t.mur(presentoirs, 2, 1, 1, 2, "pain"); t.mur(cuisine, 3, 1, 3, 3); t.centre(petite_table, 1, 3); t.paroi(3, "o:etendard_rouge[facing=north]"); t.lanternes(3)
def r_tisserand(t): t.centre(table, 3, 3, 3, True, True, ("pile_linge", "vase_fleurs", "livre_ouvert")); [t.mur(un, 1, 1, 2, m("metier")) for _ in range(2)]; [t.mur(un, 1, 1, 2, m("mannequin")) for _ in range(2)]; [t.mur(rayon, 2, 1, 3, 2, "tissus", m("commode")) for _ in range(2)]; t.mur(foyer3, 3, 1, 3); t.mur(un, 1, 1, 1, m("commode"), m("pile_linge")); t.mur(un, 1, 1, 1, m("rouleaux")); t.mur(salon, 3, 3, 1, "blanc"); [t.paroi(2, f"o:etendard_{c}[facing=north]") for c in ("rouge", "violet")]; t.tapis(4, 3, "white", "light_gray"); t.lanternes(3)
def r_aventurier(t): t.mur(foyer3, 3, 1, 3); t.centre(grande_carte, 2, 2, 2); [t.mur(un, 1, 1, 2, m("armure")) for _ in range(2)]; [t.mur(bibli, 2, 1, 3, 2) for _ in range(2)]; t.mur(un, 1, 1, 1, m("commode"), m("globe")); t.mur(tonneaux, 2, 1, 2); t.mur(coffre, 2, 1, 1, 2); plante(t); t.mur(salon, 3, 3, 1, "rouge"); t.paroi(2, *CARTE); [t.paroi(3, m("tenture_epees")) for _ in range(2)]; t.mur(un, 1, 1, 1, "smithing_table"); t.tapis(4, 4, "red", "black"); t.lanternes(3)
RURAL5 = ((r_ferme, lambda t: grenier(t, L_("red"), L_("red"), B_, B_, lambda q: q.mur(commode, 2, 1), lambda q: q.tapis(3, 2, "white"))), (r_auberge, lambda t: grenier(t, L_("red"), L_("blue"), L_("red"), B_, B_)), (r_boulangerie, lambda t: grenier(t, L_("green"), plante, B_, lambda q: q.mur(commode, 2, 1), lambda q: q.tapis(3, 2, "white"))), (r_tisserand, lambda t: grenier(t, L_("blue"), B_, lambda q: q.mur(commode, 2, 1), lambda q: q.tapis(3, 2, "light_blue"))), (r_aventurier, lambda t: grenier(t, L_("red"), plante, B_, B_, lambda q: q.mur(tonneaux, 2, 1, 1, 1))))
# ------------------------------------------------------------------ l'escalier
NOM = {(0, 1): "south", (0, -1): "north", (1, 0): "east", (-1, 0): "west"}; OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
def escalier(t, haut, n, bois="spruce_planks"):
    """Monte de n blocs, d'une case libre du bas jusqu'au plancher du dessus (haut : ses cases). Rend l'entree du haut et les cases ouvertes, ou None."""
    p, y = t.p, t.y; best = None; vide = lambda a, b, k: p.get(a, y+k, b) <= 1; dal_ = lambda k: k == n
    for c0 in t.libres:
        for d in NOM:
            c = [(c0[0]+d[0]*i, c0[1]+d[1]*i) for i in range(1, n+1)]
            if any(q not in t.libres or q in t.tabou for q in c): continue
            if not all(vide(*q, k) or dal_(k) for i, q in enumerate([c0]+c) for k in range(max(i, 1), i+(4 if i < n else 3))): continue  # 3 blocs de vide au-dessus de chaque marche : on saute d'une demi-marche a l'autre
            cote = [s for s in ((d[1], d[0]), (-d[1], -d[0])) if all((q[0]+s[0], q[1]+s[1]) not in t.tout for q in c)]
            sort = [q for s in NOM if s != (-d[0], -d[1]) for q in ((c[-1][0]+s[0], c[-1][1]+s[1]),) if q in haut and q not in c and vide(*q, n+1) and vide(*q, n+2)]
            if not sort or not t.essai(c, [c0]): continue
            reste = {q for q in haut if q not in ([c0]+c)[-4:] and vide(*q, n+1) and vide(*q, n+2)}; vu = {sort[0]}; r = [sort[0]]
            while r:
                a, b = r.pop()
                for q in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                    if q in reste and q not in vu: vu.add(q); r.append(q)
            note = 3*bool(cote)-1.5*((0, -1) in cote)+R.random()-4*(len(reste)-len(vu) > 2)-(c0 in t.tabou)
            if best is None or note > best[0]: best = (note, c0, d, c, cote, sort)
    if not best: return None
    _, c0, d, c, cote, sort = best; f = NOM[d]
    for i, (a, b) in enumerate(c, 1):
        i > 1 and p.box(a, y+1, b, a, y+i-1, b, bois); p.set(a, y+i, b, esc(bois, f))
    rails = set()
    for i, (a, b) in enumerate([c0]+c):
        if n-3 <= i < n:
            p.set(a, y+n, b, "air")
            s = next((s for s in ((d[1], d[0]), (-d[1], -d[0])) if s not in cote and (a+s[0], b+s[1]) in haut), None)
            if s and (a+s[0], b+s[1]) not in c+[c0] and (a+s[0], b+s[1]) not in sort and vide(a+s[0], b+s[1], n+1): p.set(a+s[0], y+n+1, b+s[1], f"spruce_trapdoor[facing={NOM[s]},half=bottom,open=true]"); rails.add((a+s[0], b+s[1]))  # le garde-corps est sur le plancher, pas dans le passage
    t.libres -= set(c); t.tabou.add(c0); ouvert = {q for i, q in enumerate([c0]+c) if i >= n-3}; bord = ([c0]+c)[n-4] if n >= 4 else None
    if bord in haut and bord not in sort: p.libre(*(lambda q: (q[0], y+n+1, q[1]))(bord), "spruce_fence")
    return sort[0], ouvert, rails
SUITE = {}
def tirage(genre):
    """Les cinq modeles reviennent aussi souvent les uns que les autres, dans le desordre."""
    q = SUITE.setdefault(id(genre), [])
    if not q: q += [int(v) for v in R.permutation(5)]
    return q.pop()
def remplir(t, genre):
    """De petites choses le long des murs, tant que la piece parait vide."""
    ch = genre is CAMP5 or genre is RURAL5; petits = [lambda: t.mur(tonneaux, 1, 1, 2, 1), lambda: t.mur(un, 1, 1, 1, "o:sac"), lambda: t.mur(commode, 2, 1), lambda: t.mur(rayon, 1, 1, 3, 1, ("pots", "colis", "livres")), lambda: plante(t), lambda: t.mur(un, 1, 1, 1, m("chevet"), pick("lantern[hanging=false]", m("vase_fleurs"))), lambda: t.mur(un, 1, 1, 1, m("fauteuil")), lambda: t.mur(armoire, 1, 1, 2), lambda: t.mur(coffre), lambda: t.mur(un, 1, 1, 1, "o:poteries"), lambda: t.paroi(3, m("suspension")), lambda: t.paroi(3, m("herbes")) if ch else deco(t), lambda: t.mur(un, 1, 1, 1, m("panier_ble")) if ch else t.mur(bibli, 1, 1, 3, 1)]
    R.shuffle(petits)
    for f in petits:
        if len(t.libres) < .5*len(t.tout): break
        f()
def meubler(p, bas, hauts, genre, porte_a=None, sol="o:pave_clair", h=4, theme=None):
    """bas : cases du rez-de-chaussee ; hauts : [(hauteur du plancher, cases)] ; genre : une des quatre listes."""
    k = tirage(genre) if theme is None else theme; th = genre[k]
    for a, b in bas: p.sol(a, b, a, b, sol if (a+b) % 7 or "dallage" in sol or "planks" in sol else pick(sol, "polished_andesite" if "pave" in sol else "cobblestone"), "stone_bricks")
    for a, b in bas: x, z = p.at(a, b); DEDANS[x-X0, z-Z0] = True
    t = Etage(p, 0, bas, haut=h-1); etages = [t]; y0 = 0
    for (y, cs) in hauts:
        t0 = etages[-1]; cs = {c for c in cs}; e = escalier(t0, cs, y-y0) if t0.entrees else None
        if not e: STATS["sans escalier"] = STATS.get("sans escalier", 0)+1; break
        s, ouvert, rails = e; t2 = Etage(p, y, cs-ouvert, [s], haut=3); t2.entrees = [s]; t2.tabou |= {s} | rails; etages.append(t2); y0 = y
    if not hauts and genre is VILLE5: t.mur(chambre, 3, 2, 1, pick("red", "blue"), 3) or t.mur(lit1, 1, 2, 1, "red"); t.mur(armoire, 1, 1, 2)
    th[0](t); remplir(t, genre)
    for i, t2 in enumerate(etages[1:]): (th[1] if i == 0 else lambda q: dortoir(q, pick("red", "blue", "white"), "white"))(t2)
    for (y, cs) in hauts:  # les poutres du plafond
        for a, b in cs: (a % 3 == 2) and PAL[p.get(a, y, b)] == "spruce_planks" and p.set(a, y, b, "stripped_spruce_log[axis=z]")
    if t.libres:
        ca, cb = sum(a for a, _ in t.tout)/len(t.tout), sum(b for _, b in t.tout)/len(t.tout); a, b = t.entrees[0] if t.entrees else max(t.libres, key=lambda c: np.hypot(c[0]-ca, c[1]-cb)); VUES.setdefault(th[0].__name__, []).append([*p.at(a, b), p.y, *p.at(int(ca), int(cb))])
    STATS[th[0].__name__] = STATS.get(th[0].__name__, 0)+1; return th
